"""Videos that really play, without LaTeX: a PDF cannot play a video
(tectonic drops beamer's \\movie), so the slide stays the compiled PDF page
and a Qt video player sits exactly on the video's box — in the Slideshow
(:class:`VideoOverlay`) and on the Visual canvas (:func:`canvas_player`).

QtMultimedia is imported lazily: without it (a stripped Qt) the poster and
the PDF's click-to-open link still work.
"""
from __future__ import annotations

import os

from PySide6.QtCore import QRect, Qt, QTimer, QUrl
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (QHBoxLayout, QSlider, QToolButton,
                               QVBoxLayout, QWidget)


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
                        "loop": bool(getattr(o, "loop", False))})
    return out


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


class VideoOverlay(QWidget):
    """A player over a video's box on a slideshow screen: click to play /
    pause; a slim bar (play, position) shows while the mouse is over it.
    Keys go on to the slideshow (no focus taken)."""

    def __init__(self, info: dict, parent: QWidget) -> None:
        super().__init__(parent)
        from PySide6.QtMultimedia import QMediaPlayer
        from PySide6.QtMultimediaWidgets import QVideoWidget
        self.setFocusPolicy(Qt.NoFocus)
        self.setMouseTracking(True)
        self.info = info
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        self.video = QVideoWidget(self)
        self.video.setFocusPolicy(Qt.NoFocus)
        self.video.setAttribute(Qt.WA_TransparentForMouseEvents, True)
        self.video.setAspectRatioMode(Qt.KeepAspectRatio)
        lay.addWidget(self.video, 1)
        self.player = _make_player(self, info["path"], info.get("loop"))
        self.player.setVideoOutput(self.video)
        # The control bar, over the bottom of the video.
        self.bar = QWidget(self)
        self.bar.setStyleSheet("background: rgba(0,0,0,150); color: white;")
        bl = QHBoxLayout(self.bar)
        bl.setContentsMargins(6, 2, 6, 2)
        self.btn = QToolButton(self.bar)
        self.btn.setFocusPolicy(Qt.NoFocus)
        self.btn.setAutoRaise(True)
        self.btn.setStyleSheet("color: white; font-size: 14px;")
        self.btn.clicked.connect(self.toggle)
        bl.addWidget(self.btn)
        self.seek = QSlider(Qt.Horizontal, self.bar)
        self.seek.setFocusPolicy(Qt.NoFocus)
        self.seek.sliderMoved.connect(self.player.setPosition)
        bl.addWidget(self.seek, 1)
        self.player.durationChanged.connect(
            lambda d: self.seek.setRange(0, int(d)))
        self.player.positionChanged.connect(self._pos)
        self.player.playbackStateChanged.connect(lambda *_: self._sync())
        self.bar.hide()
        self._hide = QTimer(self)
        self._hide.setSingleShot(True)
        self._hide.timeout.connect(self.bar.hide)
        self._sync()
        if info.get("autoplay"):
            self.player.play()
        else:
            # Show the first frame rather than a black box.
            self.player.play()
            QTimer.singleShot(60, self.player.pause)
        self._qm = QMediaPlayer

    def _pos(self, ms: int) -> None:
        if not self.seek.isSliderDown():
            self.seek.setValue(int(ms))

    def _sync(self) -> None:
        playing = self.player.playbackState() == self._qm_state("Playing")
        self.btn.setText("❚❚" if playing else "▶")
        self.btn.setToolTip("Pause" if playing else "Play")

    @staticmethod
    def _qm_state(name: str):
        from PySide6.QtMultimedia import QMediaPlayer
        return getattr(QMediaPlayer.PlaybackState, name + "State")

    def playing(self) -> bool:
        return self.player.playbackState() == self._qm_state("Playing")

    def toggle(self) -> None:
        if self.playing():
            self.player.pause()
        else:
            self.player.play()

    def stop(self) -> None:
        self.player.stop()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        h = 28
        self.bar.setGeometry(0, self.height() - h, self.width(), h)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle()
        event.accept()                 # a click on a video never advances

    def mouseMoveEvent(self, event):
        self.bar.show()
        self.bar.raise_()
        self._hide.start(2500)
        super().mouseMoveEvent(event)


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
    from PySide6.QtMultimediaWidgets import QGraphicsVideoItem
    p = getattr(item, "_player", None)
    if p is not None:
        stop_canvas_player(item)
        return False
    path = item.obj.path
    if not path or not os.path.isfile(path):
        return False
    vi = QGraphicsVideoItem(item)
    vi.setAcceptedMouseButtons(Qt.NoButton)
    vi.setAspectRatioMode(Qt.KeepAspectRatio)
    vi.setPos(item._rect.topLeft())
    vi.setSize(item._rect.size())
    player = _make_player(None, path, bool(getattr(item.obj, "loop", False)))
    player.setVideoOutput(vi)
    player.play()
    item._player, item._video_item = player, vi
    player.mediaStatusChanged.connect(
        lambda st, it=item: _ended(it, st))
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
