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
        from PySide6.QtMultimediaWidgets import QGraphicsVideoItem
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
        self.item = QGraphicsVideoItem()
        self.item.setAspectRatioMode(Qt.KeepAspectRatio)
        self.scene.addItem(self.item)
        self.player = _make_player(self, info["path"], info.get("loop"))
        self.player.setVideoOutput(self.item)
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

    def _dur(self, d: int) -> None:
        self.seek.setRange(0, int(d))
        self._pos(self.player.position())

    def _pos(self, ms: int) -> None:
        if not self.seek.isSliderDown():
            self.seek.setValue(int(ms))
        d = self.player.duration()
        self.time.setText(f"{_clock(ms)} / −{_clock(max(0, d - ms))}")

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
        if ns.width() > 0 and ns.height() > 0:
            k = min(w / ns.width(), vh / ns.height())
            fw, fh = ns.width() * k, ns.height() * k
        else:
            fw, fh = w, vh
        self.item.setSize(QSizeF(fw, fh))
        self.item.setPos((w - fw) / 2, (vh - fh) / 2)
        self.bar.setGeometry(0, h - self.BAR, w, self.BAR)
        self.view.setGeometry(0, 0, w, vh)
        self.big.move((w - self.big.width()) // 2,
                      (vh - self.big.height()) // 2)
        self.bar.raise_()
        self.big.raise_()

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
