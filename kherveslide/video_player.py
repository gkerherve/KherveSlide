"""Videos that really play, without LaTeX: a PDF cannot play a video
(tectonic drops beamer's \\movie), so the slide stays the compiled PDF page
and a Qt video player sits exactly on the video's box — in the Slideshow
(:class:`VideoOverlay`) and on the Visual canvas (:func:`canvas_player`).

QtMultimedia is imported lazily: without it (a stripped Qt) the poster and
the PDF's click-to-open link still work.
"""
from __future__ import annotations

import os

from PySide6.QtCore import QRect, QRectF, Qt, QTimer, QUrl
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (QHBoxLayout, QSlider, QToolButton,
                               QVBoxLayout, QWidget)

from .model import video_crop, video_trim_ms


def available() -> bool:
    try:
        from PySide6.QtMultimedia import QMediaPlayer  # noqa: F401
        from PySide6.QtMultimediaWidgets import QVideoWidget  # noqa: F401
        return True
    except Exception:
        return False


def page_videos(slide) -> list[dict]:
    """The videos of *slide* the slideshow plays: box (page fractions),
    file, start automatically, loop. Files that are missing are left out
    (the PDF's poster shows instead)."""
    from .model import SlideVideo
    out = []
    for o in getattr(slide, "objects", []):
        if isinstance(o, SlideVideo) and o.path and os.path.isfile(o.path):
            out.append({"rect": (o.x, o.y, o.w, o.h), "path": o.path,
                        "autoplay": bool(getattr(o, "autoplay", False)),
                        "loop": bool(getattr(o, "loop", False)),
                        "trim": (o.trim_start, o.trim_end),
                        "crop": video_crop(o),
                        "brightness": o.brightness,
                        "contrast": o.contrast,
                        "fade_in": o.fade_in, "fade_out": o.fade_out,
                        "volume": o.volume,
                        "full_screen": o.full_screen, "hide": o.hide,
                        "rewind": o.rewind,
                        "bookmarks": list(o.bookmarks),
                        "captions": o.captions})
    return out


class _Look:
    """The look fields of a video, from a SlideVideo or a slideshow info
    dict alike."""

    def __init__(self, src) -> None:
        g = (src.get if isinstance(src, dict)
             else lambda k, d=None: getattr(src, k, d))
        if isinstance(src, dict):
            self.trim_start, self.trim_end = src.get("trim", (0.0, 0.0))
            self.crop = tuple(src.get("crop", (0.0, 0.0, 0.0, 0.0)))
        else:
            self.trim_start = float(g("trim_start", 0.0) or 0.0)
            self.trim_end = float(g("trim_end", 0.0) or 0.0)
            self.crop = video_crop(src)
        self.brightness = float(g("brightness", 0.0) or 0.0)
        self.contrast = float(g("contrast", 0.0) or 0.0)
        self.loop = bool(g("loop", False))
        self.fade_in = float(g("fade_in", 0.0) or 0.0)
        self.fade_out = float(g("fade_out", 0.0) or 0.0)
        self.volume = g("volume", "high") or "high"
        self.full_screen = bool(g("full_screen", False))
        self.hide = bool(g("hide", False))
        self.rewind = bool(g("rewind", False))
        self.bookmarks = list(g("bookmarks", []) or [])
        self.captions = str(g("captions", "") or "")
        self.cues = []
        if self.captions and os.path.isfile(self.captions):
            try:
                from .model import parse_captions
                with open(self.captions, encoding="utf-8-sig") as f:
                    self.cues = parse_captions(f.read())
            except Exception:
                self.cues = []


def adjust_image(img, brightness: float, contrast: float):
    """*img* (QImage or QPixmap) with PowerPoint-style corrections: more
    contrast blends the picture over itself in Overlay mode, less fades it
    to grey; brightness lays white or black over it."""
    from PySide6.QtGui import QImage, QPixmap
    if not brightness and not contrast:
        return img
    was_pm = isinstance(img, QPixmap)
    out = (img.toImage() if was_pm else QImage(img)).convertToFormat(
        QImage.Format_ARGB32_Premultiplied)
    src = QImage(out)
    p = QPainter(out)
    if contrast > 0:
        p.setOpacity(min(1.0, contrast))
        p.setCompositionMode(QPainter.CompositionMode_Overlay)
        p.drawImage(0, 0, src)
        p.setCompositionMode(QPainter.CompositionMode_SourceAtop)
    elif contrast < 0:
        p.setCompositionMode(QPainter.CompositionMode_SourceAtop)
        p.setOpacity(min(1.0, -contrast) * 0.85)
        p.fillRect(out.rect(), QColor(128, 128, 128))
    p.setCompositionMode(QPainter.CompositionMode_SourceAtop)
    if brightness:
        p.setOpacity(min(1.0, abs(brightness)) * 0.8)
        p.fillRect(out.rect(), QColor(255, 255, 255) if brightness > 0
                   else QColor(0, 0, 0))
    p.end()
    return QPixmap.fromImage(out) if was_pm else out


def _look_effect(look):
    """A graphics effect giving a video item its corrections, or None."""
    if not look.brightness and not look.contrast:
        return None
    from PySide6.QtWidgets import QGraphicsEffect

    class LookEffect(QGraphicsEffect):
        def draw(self, painter):
            r = self.sourceBoundingRect(Qt.LogicalCoordinates)
            pm = self.sourcePixmap(Qt.LogicalCoordinates)
            if isinstance(pm, tuple):
                pm = pm[0]
            if pm.isNull():
                self.drawSource(painter)
                return
            painter.drawPixmap(r, adjust_image(pm, look.brightness,
                                               look.contrast),
                               QRectF(pm.rect()))
    return LookEffect()


def frame_items(look, rect, parent=None):
    """(clip item, video item) showing a video cropped by *look* in
    *rect* (QRectF): the video is drawn larger inside a clipping frame
    so only the kept part shows, stretched to the frame."""
    from PySide6.QtCore import QRectF, QSizeF
    from PySide6.QtWidgets import QGraphicsItem, QGraphicsRectItem
    from PySide6.QtMultimediaWidgets import QGraphicsVideoItem
    clip = QGraphicsRectItem(QRectF(0, 0, rect.width(), rect.height()),
                             parent)
    clip.setPen(Qt.NoPen)
    clip.setFlag(QGraphicsItem.ItemClipsChildrenToShape, True)
    clip.setAcceptedMouseButtons(Qt.NoButton)
    clip.setPos(rect.topLeft())
    vi = QGraphicsVideoItem(clip)
    vi.setAcceptedMouseButtons(Qt.NoButton)
    l, t, r, b = look.crop
    if any(look.crop):
        vi.setAspectRatioMode(Qt.IgnoreAspectRatio)
    else:
        vi.setAspectRatioMode(Qt.KeepAspectRatio)
    W = rect.width() / max(0.1, 1 - l - r)
    H = rect.height() / max(0.1, 1 - t - b)
    vi.setSize(QSizeF(W, H))
    vi.setPos(-l * W, -t * H)
    eff = _look_effect(look)
    if eff is not None:
        vi.setGraphicsEffect(eff)
    clip._video = vi             # keep the wrapper (and its sink) alive
    return clip, vi


def apply_trim(player, look, on_end=None) -> None:
    """Make *player* play only the trimmed part: start at trim_start, and
    at trim_end go back to the start (loop) or stop there (on_end)."""
    def start_ms():
        return video_trim_ms(look, int(player.duration() or 0))[0]

    def seek_start(*_):
        if start_ms() and player.position() < start_ms():
            player.setPosition(start_ms())
    player.durationChanged.connect(seek_start)

    def check(pos):
        s, e = video_trim_ms(look, int(player.duration() or 0))
        if s and pos < s - 150:
            player.setPosition(s)      # never before the trimmed start
            return
        if e and pos >= e and (look.trim_end or look.loop):
            if look.loop:
                player.setPosition(s)
            else:
                player.pause()
                player.setPosition(s if look.rewind else e)
                if on_end:
                    on_end()
    player.positionChanged.connect(check)

    def ended(status):
        from PySide6.QtMultimedia import QMediaPlayer
        if status == QMediaPlayer.MediaStatus.EndOfMedia \
                and not look.loop and look.rewind:
            player.setPosition(start_ms())     # Rewind after Playing
            player.pause()
    player.mediaStatusChanged.connect(ended)
    player._look = look


def apply_sound_and_fades(player, look, clip=None) -> None:
    """Volume (Playback ▸ Volume) and Fade In / Fade Out: the picture
    (*clip*) and the sound rise from and sink to nothing."""
    from .model import VIDEO_VOLUMES, video_fade
    vol = VIDEO_VOLUMES.get(look.volume, 1.0)
    audio = getattr(player, "_audio", None)

    def at(pos):
        d = int(player.duration() or 0)
        s, e = video_trim_ms(look, d)
        f = video_fade(look, pos, s, e or d)
        if clip is not None:
            clip.setOpacity(f)
        if audio is not None:
            audio.setVolume(vol * f)
    if audio is not None:
        audio.setVolume(vol)
        audio.setMuted(look.volume == "mute")
    if look.fade_in or look.fade_out:
        player.positionChanged.connect(at)
        at(0)


def first_frame(path: str, timeout_ms: int = 4000):
    """(PNG bytes of *path*'s first frame or None, duration in ms), read
    with QtMultimedia (a poster for the PowerPoint export)."""
    from PySide6.QtCore import QBuffer, QEventLoop, QIODevice
    from PySide6.QtMultimedia import QMediaPlayer, QVideoSink
    player = QMediaPlayer()
    sink = QVideoSink()
    player.setVideoSink(sink)
    got = {}
    loop = QEventLoop()

    def frame(f):
        if f.isValid() and "img" not in got:
            img = f.toImage()
            if not img.isNull():
                got["img"] = img
                loop.quit()
    sink.videoFrameChanged.connect(frame)
    player.setSource(QUrl.fromLocalFile(os.path.abspath(path)))
    player.play()
    QTimer.singleShot(timeout_ms, loop.quit)
    loop.exec()
    dur = int(player.duration() or 0)
    player.stop()
    img = got.get("img")
    if img is None:
        return None, dur
    buf = QBuffer()
    buf.open(QIODevice.WriteOnly)
    img.save(buf, "PNG")
    return bytes(buf.data()), dur


def _make_player(parent, path: str, loop: bool):
    from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
    player = QMediaPlayer(parent)
    audio = QAudioOutput(parent)
    player.setAudioOutput(audio)
    player.setSource(QUrl.fromLocalFile(os.path.abspath(path)))
    if loop:
        player.setLoops(QMediaPlayer.Infinite)
    player._audio = audio                # keep it alive
    return player


def _clock(ms: int) -> str:
    sec = max(0, int(ms) // 1000)
    h, m, s_ = sec // 3600, sec // 60 % 60, sec % 60
    return f"{h}:{m:02d}:{s_:02d}" if h else f"{m}:{s_:02d}"


class _Scrubber(QSlider):
    """The position bar: drag the knob, or click anywhere to jump there."""

    from PySide6.QtCore import Signal as _Signal
    jumped = _Signal(int)

    def __init__(self, parent=None) -> None:
        super().__init__(Qt.Horizontal, parent)

    def mousePressEvent(self, event):
        from PySide6.QtWidgets import QStyle
        if event.button() == Qt.LeftButton and self.maximum() > 0:
            v = QStyle.sliderValueFromPosition(
                self.minimum(), self.maximum(),
                int(event.position().x()), max(1, self.width()))
            self.setValue(v)
            self.jumped.emit(v)
        super().mousePressEvent(event)


class VideoOverlay(QWidget):
    """A player over a video's box on a slideshow screen, as PowerPoint's:
    the whole video (letterboxed, never cropped), a big play button while
    it is paused, and a bar with play / pause, the position and the time
    left. Click the video to play / pause; keys go on to the slideshow."""

    BAR = 48

    def __init__(self, info: dict, parent: QWidget) -> None:
        super().__init__(parent)
        from PySide6.QtWidgets import (QGraphicsScene, QGraphicsView,
                                       QLabel)
        from PySide6.QtCore import QRectF
        self.setFocusPolicy(Qt.NoFocus)
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)
        self.info = info
        # A graphics view, so the play button can sit over the picture
        # (a native video widget would hide anything on top of it).
        self.scene = QGraphicsScene(self)
        self.view = QGraphicsView(self.scene, self)
        self.view.setFrameShape(QGraphicsView.NoFrame)
        self.view.setBackgroundBrush(QColor("black"))
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.view.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.view.setFocusPolicy(Qt.NoFocus)
        self.view.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.look = _Look(info)
        self.clip, self.item = frame_items(self.look, QRectF(0, 0, 10, 10))
        self.scene.addItem(self.clip)
        # trimmed videos loop by hand (apply_trim), not with setLoops
        trimmed = bool(self.look.trim_start or self.look.trim_end)
        self.player = _make_player(self, info["path"],
                                   info.get("loop") and not trimmed)
        self.player.setVideoOutput(self.item)
        apply_trim(self.player, self.look)
        apply_sound_and_fades(self.player, self.look, self.clip)
        self.cap = QLabel(self)               # captions, over the picture
        self.cap.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.cap.setAlignment(Qt.AlignCenter)
        self.cap.setWordWrap(True)
        self.cap.setStyleSheet("background: rgba(0,0,0,170); color: white;"
                               "font-size: 22px; padding: 4px 10px;"
                               "border-radius: 4px;")
        self.cap.hide()
        self.big = QLabel(self)               # the big play button
        self.big.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.big.setAlignment(Qt.AlignCenter)
        self.big.setStyleSheet(
            "background: rgba(0,0,0,140); color: white; border-radius: 52px;"
            "font-size: 46px; padding-left: 8px;")
        self.big.setText("▶")
        self.big.resize(104, 104)
        # The bar: play / pause, position, time played / left.
        # PowerPoint's media bar, UNDER the video: play / pause, a scrubber
        # to drag or click, the time played and left, sound on / off.
        self.bar = QWidget(self)
        self.bar.setObjectName("mediabar")
        self.bar.setStyleSheet(
            "#mediabar { background: rgba(30,30,30,225); border-radius: 4px; }"
            "QToolButton { color: white; border: 0; font-size: 26px;"
            " min-width: 40px; min-height: 40px; }"
            "QSlider::groove:horizontal { height: 8px; background: #6b6b6b;"
            " border-radius: 4px; }"
            "QSlider::sub-page:horizontal { background: #ffffff;"
            " border-radius: 2px; }"
            "QSlider::handle:horizontal { background: white; width: 20px;"
            " height: 20px; margin: -6px 0; border-radius: 10px; }")
        bl = QHBoxLayout(self.bar)
        bl.setContentsMargins(8, 4, 10, 4)
        bl.setSpacing(12)
        self.btn = QToolButton(self.bar)
        self.btn.setFocusPolicy(Qt.NoFocus)
        self.btn.setAutoRaise(True)
        self.btn.setStyleSheet("color: white; font-size: 26px; border: 0;")
        self.btn.clicked.connect(self.toggle)
        bl.addWidget(self.btn)
        self.seek = _Scrubber(self.bar)
        self.seek.setFocusPolicy(Qt.NoFocus)
        self.seek.sliderMoved.connect(self.player.setPosition)
        self.seek.jumped.connect(self.player.setPosition)
        bl.addWidget(self.seek, 1)
        self.time = QLabel("0:00 / −0:00", self.bar)
        self.time.setStyleSheet("background: transparent; color: white;"
                                "font-size: 18px;")
        bl.addWidget(self.time)
        self.mute = QToolButton(self.bar)
        self.mute.setFocusPolicy(Qt.NoFocus)
        self.mute.setText("🔊")
        self.mute.setToolTip("Mute / unmute")
        self.mute.clicked.connect(self._toggle_mute)
        bl.addWidget(self.mute)
        self.player.durationChanged.connect(self._dur)
        self.player.positionChanged.connect(self._pos)
        self.player.playbackStateChanged.connect(lambda *_: self._sync())
        self.item.nativeSizeChanged.connect(lambda *_: self._layout())
        self._sync()
        if info.get("autoplay"):
            self.player.play()
        else:
            # Show the first frame rather than a black box.
            self.player.play()
            QTimer.singleShot(80, self.player.pause)

    def _toggle_mute(self) -> None:
        a = self.player._audio
        a.setMuted(not a.isMuted())
        self.mute.setText("🔇" if a.isMuted() else "🔊")

    def _span(self) -> tuple[int, int]:
        d = int(self.player.duration() or 0)
        s, e = video_trim_ms(self.look, d)
        return s, (e or d)

    def _dur(self, d: int) -> None:
        s, e = self._span()
        self.seek.setRange(s, e)
        self._pos(self.player.position())

    def _pos(self, ms: int) -> None:
        if self.look.cues:
            from .model import caption_at
            t = caption_at(self.look.cues, int(ms))
            if t != self.cap.text():
                self.cap.setText(t)
                self._place_cap()
            self.cap.setVisible(bool(t))
        if not self.seek.isSliderDown():
            self.seek.setValue(int(ms))
        s, e = self._span()
        self.time.setText(f"{_clock(ms - s)} / −{_clock(max(0, e - ms))}")

    def _sync(self) -> None:
        playing = self.playing()
        self.btn.setText("❚❚" if playing else "▶")
        self.btn.setToolTip("Pause" if playing else "Play")
        self.big.setVisible(not playing)
        self.big.raise_()

    def playing(self) -> bool:
        from PySide6.QtMultimedia import QMediaPlayer
        return self.player.playbackState() == \
            QMediaPlayer.PlaybackState.PlayingState

    def toggle(self) -> None:
        if self.playing():
            self.player.pause()
        else:
            self.player.play()

    def stop(self) -> None:
        self.player.stop()

    def _layout(self) -> None:
        w, h = self.width(), self.height()
        from PySide6.QtCore import QRectF, QSizeF
        # The whole video above the bar, letterboxed and centred.
        vh = max(1, h - self.BAR - 4)
        self.scene.setSceneRect(QRectF(0, 0, w, vh))
        self.view.setSceneRect(QRectF(0, 0, w, vh))
        ns = self.item.nativeSize()
        l, t, r, b = self.look.crop
        if ns.width() > 0 and ns.height() > 0:
            nw = ns.width() * (1 - l - r)
            nh = ns.height() * (1 - t - b)
            k = min(w / nw, vh / nh)
            fw, fh = nw * k, nh * k
        else:
            fw, fh = w, vh
        self.clip.setRect(QRectF(0, 0, fw, fh))
        self.clip.setPos((w - fw) / 2, (vh - fh) / 2)
        if any(self.look.crop) or ns.width() <= 0:
            W, H = fw / max(0.1, 1 - l - r), fh / max(0.1, 1 - t - b)
            self.item.setSize(QSizeF(W, H))
            self.item.setPos(-l * W, -t * H)
        else:
            self.item.setSize(QSizeF(fw, fh))
            self.item.setPos(0, 0)
        self.bar.setGeometry(0, h - self.BAR, w, self.BAR)
        self.view.setGeometry(0, 0, w, vh)
        self.big.move((w - self.big.width()) // 2,
                      (vh - self.big.height()) // 2)
        self.bar.raise_()
        self.big.raise_()
        self._place_cap()

    def _place_cap(self) -> None:
        if not hasattr(self, "cap"):
            return
        w = self.width()
        vh = max(1, self.height() - self.BAR - 4)
        self.cap.setMaximumWidth(int(w * 0.9))
        self.cap.adjustSize()
        self.cap.move((w - self.cap.width()) // 2,
                      vh - self.cap.height() - 10)
        self.cap.raise_()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._layout()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle()
        event.accept()                 # a click on a video never advances


def place(rect_frac, page: QRect) -> QRect:
    """*rect_frac* (x, y, w, h page fractions) inside the drawn *page*."""
    x, y, w, h = rect_frac
    return QRect(round(page.x() + x * page.width()),
                 round(page.y() + y * page.height()),
                 max(1, round(w * page.width())),
                 max(1, round(h * page.height())))


# ── The Visual canvas: play the video in its box ───────────────────────
def canvas_player(item):
    """Start (or stop) playing *item*'s video in place on the canvas: a
    QGraphicsVideoItem over the box. Returns True if it is now playing."""
    p = getattr(item, "_player", None)
    if p is not None:
        stop_canvas_player(item)
        return False
    path = item.obj.path
    if not path or not os.path.isfile(path):
        return False
    look = _Look(item.obj)
    clip, vi = frame_items(look, item._rect, item)
    # under the box's own painting: its bar and big button go on top
    clip.setFlag(clip.GraphicsItemFlag.ItemStacksBehindParent, True)
    trimmed = bool(look.trim_start or look.trim_end)
    player = _make_player(None, path, look.loop and not trimmed)
    player.setVideoOutput(vi)
    apply_trim(player, look, on_end=lambda it=item: QTimer.singleShot(
        0, lambda: stop_canvas_player(it)))
    apply_sound_and_fades(player, look, clip)
    item._look = look
    player.play()
    item._player, item._video_item = player, clip
    player.mediaStatusChanged.connect(
        lambda st, it=item: _ended(it, st))
    item.prepareGeometryChange()
    player.positionChanged.connect(lambda *_: item.update())
    player.durationChanged.connect(lambda *_: item.update())
    player.playbackStateChanged.connect(lambda *_: item.update())
    item.update()
    return True


def _ended(item, status) -> None:
    from PySide6.QtMultimedia import QMediaPlayer
    if status == QMediaPlayer.MediaStatus.EndOfMedia and \
            not getattr(item.obj, "loop", False):
        stop_canvas_player(item)


def stop_canvas_player(item) -> None:
    p = getattr(item, "_player", None)
    if p is None:
        return
    p.stop()
    vi = getattr(item, "_video_item", None)
    if vi is not None and vi.scene() is not None:
        vi.scene().removeItem(vi)
    item._player = item._video_item = None
    p.deleteLater()
    item.update()


def paint_playing_hint(painter: QPainter, rect) -> None:
    painter.fillRect(rect, QColor(0, 0, 0))
