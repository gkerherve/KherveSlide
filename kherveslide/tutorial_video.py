"""Narrated videos made by kSlide itself (2026-12-13, the user: "with the
others, above all KCAD, we made videos to present the application — make
one that explains how it works: the advantages, how it looks like
PowerPoint, that it is LaTeX").

Ported from KherveCAD's ``tutorial_video.Recorder`` (PyQt5) to PySide6 and
cut down to what a presentation film needs. A ``Recorder`` films the real
window: every frame is the window grabbed, a drawn mouse pointer that
GLIDES to each target, a ripple where it clicks (the click is a real
mouse event), and the narration as a caption bar under the window.
``say`` speaks a line with the macOS voice (``say``) and lays it on the
sound track at that moment; the next line waits for it to end. ``finish``
writes the MP4 (ffmpeg), an .srt of the captions and a .txt narration.

The video's clock is the FRAME count, not the wall clock, so a slow grab
never makes the film stutter.
"""

from __future__ import annotations

import math
import os
import shutil
import subprocess
import tempfile
import wave

from PySide6.QtCore import QEvent, QPoint, QPointF, QRectF, Qt
from PySide6.QtGui import (QColor, QFont, QImage, QLinearGradient,
                           QMouseEvent, QPainter, QPainterPath, QPen)
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QToolButton, QWidget

FPS = 20
VOICE = "Jamie (Premium)"
RATE = 165                  # words a minute
SAMPLE_RATE = 22050
W, H = 1920, 1080
CAPTION_BAND = 110
MARGIN = 48             # wallpaper round the whole window (as kCAD)
GAP_AFTER_LINE = 0.35
ORANGE = QColor("#C43E1C")  # PowerPoint's title-bar orange


def ffmpeg():
    return shutil.which("ffmpeg") or next(
        (p for p in ("/opt/homebrew/bin/ffmpeg", "/usr/local/bin/ffmpeg")
         if os.path.exists(p)), None)


def speak_to_wav(text, path, voice=VOICE, rate=RATE):
    """*text* spoken into *path* (mono 16-bit); its length in seconds.
    Silence of a matching length where there is no ``say``."""
    # the voice cannot say "LaTeX": it reads the plain word "latex"
    text = text.replace("LaTeX", "latex")
    say = shutil.which("say")
    if say:
        try:
            subprocess.run([say, "-v", voice, "-r", str(rate), "-o", path,
                            "--data-format=LEI16@%d" % SAMPLE_RATE, text],
                           check=True, capture_output=True, timeout=60)
            with wave.open(path) as w:
                return w.getnframes() / float(w.getframerate())
        except (OSError, subprocess.SubprocessError, wave.Error):
            pass
    seconds = max(1.0, len(text.split()) / (rate / 60.0))
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(b"\0\0" * int(seconds * SAMPLE_RATE))
    return seconds


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def wrap(text, n=95):
    """At most two caption lines of about *n* characters."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return "\n".join(lines)


def pointer_path():
    p = QPainterPath()
    for i, (x, y) in enumerate(((0, 0), (0, 17), (4.5, 13), (7.5, 20),
                                (10, 19), (7, 12), (12.5, 12))):
        (p.moveTo if i == 0 else p.lineTo)(x, y)
    p.closeSubpath()
    return p


class Recorder:
    """Films *win* into *out_path* (an .mp4)."""

    def __init__(self, win, out_path, fps=FPS, voice=VOICE, rate=RATE):
        self.win, self.out, self.fps = win, str(out_path), fps
        self.voice, self.rate = voice, rate
        self.tmp = tempfile.mkdtemp(prefix="kslide_film_")
        self.silent = os.path.join(self.tmp, "silent.mp4")
        self.n = 0
        self.lines = []          # (start, end, text, wav)
        self.caption = ""
        self.talk_until = 0.0
        self.chapter = ""
        self.pointer = QPointF(W / 2, H / 2)
        self.ripple = None       # (centre, frames left)
        self.highlight = None    # QRectF in frame coordinates
        self.card = None         # a function painting a full-frame card
        self._img = None
        self.proc = subprocess.Popen(
            [ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo",
             "-pix_fmt", "bgra", "-s", "%dx%d" % (W, H), "-r", str(fps),
             "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-crf", "20", "-preset", "medium", self.silent],
            stdin=subprocess.PIPE)

    # ------------------------------------------------------------ frames
    @property
    def t(self):
        return self.n / float(self.fps)

    def _geometry(self):
        """Where the window lands in the frame: (x, y, scale)."""
        ww, wh = self.win.width(), self.win.height()
        avail_w, avail_h = W - 2 * MARGIN, H - CAPTION_BAND - 2 * MARGIN
        s = min(avail_w / ww, avail_h / wh)
        return ((W - ww * s) / 2, MARGIN + (avail_h - wh * s) / 2, s)

    def grab(self):
        QApplication.processEvents()
        img = self.win.grab().toImage()
        # a popup / dialog over the window is a top-level of its own
        for top in QApplication.topLevelWidgets():
            if top is self.win or not top.isVisible() or not (
                    top.isWindow() and top.windowType() in (
                        Qt.Popup, Qt.Dialog, Qt.Tool, Qt.ToolTip)):
                continue
            p = QPainter(img)
            o = self.win.mapFromGlobal(top.mapToGlobal(QPoint(0, 0)))
            p.drawPixmap(o, top.grab())
            p.end()
        self._img = img

    def to_frame(self, widget, point=None):
        """A point of *widget* (its centre by default) in frame px."""
        if point is None:
            point = widget.rect().center()
        g = widget.mapTo(self.win, QPoint(int(point.x()), int(point.y())))
        x, y, s = self._geometry()
        return QPointF(x + g.x() * s, y + g.y() * s)

    def widget_rect(self, widget):
        x, y, s = self._geometry()
        tl = widget.mapTo(self.win, QPoint(0, 0))
        return QRectF(x + tl.x() * s, y + tl.y() * s,
                      widget.width() * s, widget.height() * s)

    def _compose(self):
        frame = QImage(W, H, QImage.Format_ARGB32)
        p = QPainter(frame)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        g = QLinearGradient(0, 0, 0, H)
        g.setColorAt(0, QColor(78, 82, 88))     # dark grey wallpaper
        g.setColorAt(1, QColor(52, 55, 60))
        p.fillRect(frame.rect(), g)
        if self.card is not None:
            self.card(p)
        else:
            if self._img is None:
                self.grab()
            x, y, s = self._geometry()
            r = QRectF(x, y, self._img.width() * s, self._img.height() * s)
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(0, 0, 0, 80))                  # shadow
            p.drawRoundedRect(r.adjusted(-2, 3, 2, 9), 12, 12)
            clip = QPainterPath()
            clip.addRoundedRect(r, 10, 10)
            p.save()
            p.setClipPath(clip)
            p.drawImage(r, self._img)
            p.restore()
            # the window's close / minimise / zoom buttons
            for i, c in enumerate(("#FF5F57", "#FEBC2E", "#28C840")):
                p.setBrush(QColor(c))
                p.drawEllipse(QPointF(r.x() + 18 + 20 * i, r.y() + 16), 6, 6)
            if self.highlight is not None:
                p.setPen(QPen(QColor(255, 170, 0, 230), 3))
                p.setBrush(Qt.NoBrush)
                p.drawRoundedRect(self.highlight.adjusted(-4, -4, 4, 4), 6, 6)
            if self.ripple is not None:
                c, left = self.ripple
                k = 1 - left / 8.0
                p.setPen(QPen(QColor(255, 170, 0, int(230 * (1 - k))), 3))
                p.drawEllipse(c, 8 + 26 * k, 8 + 26 * k)
                self.ripple = (c, left - 1) if left > 1 else None
            p.save()
            p.translate(self.pointer)
            p.scale(1.6, 1.6)
            p.setPen(QPen(Qt.black, 1.2))
            p.setBrush(Qt.white)
            p.drawPath(pointer_path())
            p.restore()
        if self.chapter:
            f = QFont("Helvetica Neue", 15, QFont.Bold)
            p.setFont(f)
            tw = p.fontMetrics().horizontalAdvance(self.chapter) + 28
            r = QRectF(W - tw - 26, 26, tw, 36)
            p.setPen(Qt.NoPen)
            p.setBrush(ORANGE)
            p.drawRoundedRect(r, 8, 8)
            p.setPen(Qt.white)
            p.drawText(r, Qt.AlignCenter, self.chapter)
        if self.caption:
            band = QRectF(0, H - CAPTION_BAND, W, CAPTION_BAND)
            p.setFont(QFont("Helvetica Neue", 26))
            p.setPen(Qt.white)
            p.drawText(band.adjusted(60, 0, -60, 0),
                       Qt.AlignCenter | Qt.TextWordWrap,
                       wrap(self.caption))
        p.end()
        return frame

    def frame(self, n=1, regrab=True):
        for _ in range(n):
            if regrab and self.card is None:
                self.grab()
            if self.caption and self.t > self.talk_until + 0.6:
                self.caption = ""
            img = self._compose()
            self.proc.stdin.write(bytes(img.constBits())[:W * H * 4])
            self.n += 1

    def wait(self, seconds):
        """*seconds* of film, the event loop pumped all along."""
        frames = max(1, int(round(seconds * self.fps)))
        for i in range(frames):
            QApplication.processEvents()
            self.frame(regrab=(i % 2 == 0))

    # ------------------------------------------------------------- voice
    def say(self, text, wait=False):
        """Speak *text* from now; the previous line ends first."""
        self.done_talking()
        wav = os.path.join(self.tmp, "line%03d.wav" % len(self.lines))
        secs = speak_to_wav(text, wav, self.voice, self.rate)
        start = self.t
        self.lines.append((start, start + secs, text, wav))
        self.caption = text
        self.talk_until = start + secs + GAP_AFTER_LINE
        if wait:
            self.done_talking()

    def done_talking(self):
        if self.t < self.talk_until:
            self.wait(self.talk_until - self.t)

    # ------------------------------------------------------------- cards
    def title(self, text, sub="", seconds=3.0, kicker=""):
        """A full-frame title card (the window hidden behind it)."""
        def paint(p):
            g = QLinearGradient(0, 0, W, H)
            g.setColorAt(0, QColor("#D35230"))
            g.setColorAt(1, QColor("#8E2A12"))
            p.fillRect(0, 0, W, H - CAPTION_BAND, g)
            p.setPen(Qt.white)
            if kicker:
                p.setFont(QFont("Helvetica Neue", 30))
                p.drawText(QRectF(0, 250, W, 60), Qt.AlignCenter, kicker)
            p.setFont(QFont("Helvetica Neue", 84, QFont.Bold))
            p.drawText(QRectF(80, 320, W - 160, 200),
                       Qt.AlignCenter | Qt.TextWordWrap, text)
            if sub:
                p.setFont(QFont("Helvetica Neue", 36))
                p.drawText(QRectF(120, 540, W - 240, 240),
                           Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap,
                           sub)
        self.card = paint
        self.wait(seconds)
        self.done_talking()     # the card stays while its line is spoken
        self.card = None

    def bullets(self, heading, items, seconds_each=None):
        """A card whose points appear one by one, each spoken."""
        shown = []

        def paint(p):
            p.fillRect(0, 0, W, H - CAPTION_BAND, QColor("#FFFFFF"))
            p.fillRect(0, 0, W, 14, ORANGE)
            p.setPen(QColor("#1A1A1A"))
            p.setFont(QFont("Helvetica Neue", 60, QFont.Bold))
            p.drawText(QRectF(140, 90, W - 280, 110),
                       Qt.AlignLeft | Qt.AlignVCenter, heading)
            p.setFont(QFont("Helvetica Neue", 36))
            for i, (head, _line) in enumerate(shown):
                y = 250 + i * 112
                p.setPen(Qt.NoPen)
                p.setBrush(ORANGE)
                p.drawEllipse(QPointF(160, y + 40), 12, 12)
                p.setPen(QColor("#1A1A1A"))
                p.drawText(QRectF(200, y, W - 340, 80),
                           Qt.AlignLeft | Qt.AlignVCenter, head)
        self.card = paint
        for head, line in items:
            shown.append((head, line))
            self.say(line)
            if seconds_each:
                self.wait(seconds_each)
        self.done_talking()
        self.wait(0.8)
        self.card = None

    # ------------------------------------------------------------- mouse
    def move_to(self, target, seconds=0.7):
        """Glide the pointer to *target* (frame px)."""
        a = QPointF(self.pointer)
        frames = max(1, int(seconds * self.fps))
        for i in range(1, frames + 1):
            k = i / frames
            k = 0.5 - 0.5 * math.cos(math.pi * k)
            self.pointer = a + (target - a) * k
            self.frame(regrab=(i % 3 == 0))

    def point_at(self, widget, point=None, seconds=0.7, outline=True):
        self.highlight = self.widget_rect(widget) if outline else None
        self.move_to(self.to_frame(widget, point), seconds)

    def click(self, widget, point=None, seconds=0.7, pause=0.5,
              outline=True, double=False):
        """Glide to *widget* and click it for real."""
        self.point_at(widget, point, seconds, outline)
        pt = widget.rect().center() if point is None else QPoint(
            int(point.x()), int(point.y()))
        self.ripple = (QPointF(self.pointer), 8)
        if double:
            QTest.mouseDClick(widget, Qt.LeftButton, Qt.NoModifier, pt)
        else:
            QTest.mouseClick(widget, Qt.LeftButton, Qt.NoModifier, pt)
        QApplication.processEvents()
        self.highlight = None
        self.wait(pause)

    def drag(self, widget, a, b, seconds=1.2):
        """A real press at *a*, moves, release at *b* (widget px)."""
        self.highlight = None
        self.move_to(self.to_frame(widget, a))
        self._send(widget, QEvent.MouseButtonPress, a, Qt.LeftButton)
        frames = max(2, int(seconds * self.fps))
        for i in range(1, frames + 1):
            k = 0.5 - 0.5 * math.cos(math.pi * i / frames)
            pt = a + (b - a) * k
            self._send(widget, QEvent.MouseMove, pt, Qt.LeftButton)
            self.pointer = self.to_frame(widget, pt)
            self.frame()
        self._send(widget, QEvent.MouseButtonRelease, b, Qt.NoButton)
        self.wait(0.4)

    @staticmethod
    def _send(widget, kind, pt, buttons):
        gp = widget.mapToGlobal(pt.toPoint())
        btn = Qt.LeftButton if kind != QEvent.MouseMove else Qt.NoButton
        ev = QMouseEvent(kind, QPointF(pt), QPointF(gp), btn, buttons,
                         Qt.NoModifier)
        QApplication.sendEvent(widget, ev)
        QApplication.processEvents()

    # ----------------------------------------------------------- finding
    def button_for(self, action):
        """The tool button showing *action* in the window."""
        for b in self.win.findChildren(QToolButton):
            if b.defaultAction() is action and b.isVisible():
                return b
        return None

    def tab_point(self, tabwidget, name):
        """(the tab bar, the centre of the tab called *name*)."""
        bar = tabwidget.tabBar()
        for i in range(bar.count()):
            if bar.tabText(i).replace("&", "") == name:
                return bar, QPointF(bar.tabRect(i).center())
        raise KeyError(name)

    # -------------------------------------------------------------- end
    def finish(self, tail=1.5):
        self.done_talking()
        self.wait(tail)
        self.proc.stdin.close()
        self.proc.wait()
        total = self.t
        track = os.path.join(self.tmp, "voice.wav")
        self._write_track(track, total)
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i",
                        self.silent, "-i", track, "-c:v", "copy", "-c:a",
                        "aac", "-b:a", "160k", "-shortest", self.out],
                       check=True)
        stem = os.path.splitext(self.out)[0]
        with open(stem + ".srt", "w", encoding="utf-8") as f:
            for i, (a, b, text, _w) in enumerate(self.lines, 1):
                f.write("%d\n%s --> %s\n%s\n\n" % (i, srt_time(a),
                                                   srt_time(b), text))
        with open(stem + " narration.txt", "w", encoding="utf-8") as f:
            for a, _b, text, _w in self.lines:
                f.write("[%s] %s\n" % (srt_time(a)[:8], text))
        shutil.rmtree(self.tmp, ignore_errors=True)
        return {"video": self.out, "seconds": round(total, 1),
                "lines": len(self.lines)}

    def _write_track(self, path, total):
        n = int(total * SAMPLE_RATE) + SAMPLE_RATE
        buf = bytearray(n * 2)
        for start, _end, _text, wav in self.lines:
            with wave.open(wav) as w:
                data = w.readframes(w.getnframes())
            o = int(start * SAMPLE_RATE) * 2
            data = data[:max(0, len(buf) - o)]
            buf[o:o + len(data)] = data
        with wave.open(path, "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SAMPLE_RATE)
            w.writeframes(bytes(buf))
