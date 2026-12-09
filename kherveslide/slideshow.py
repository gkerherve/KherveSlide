"""Slideshow — present the compiled PDF, full screen.

What the audience sees is the real beamer PDF (not the Visual canvas),
one page per slide. Four ways to present, like PowerPoint:

* **Full screen** — the slides on this screen.
* **In a window** — a normal, resizable window (F toggles full screen).
* **Presenter view** — the slides full screen on the other screen; this
  screen shows the current slide, the next one, the slide count, an
  elapsed timer and the clock.
* **Current + next** — two screens: the current slide on one, the next
  slide on the other.

Keys (in any slideshow window): → ↓ Space PageDown Enter N or a click go
forward; ← ↑ Backspace PageUp P or a right-click go back; Home / End;
type a number then Enter to jump; B / W black / white screen; Esc ends.

An **automatic** show (:class:`AutoPlay`) advances by itself every few
seconds — once through, looping for ever (a kiosk), or looping for a set
time. S pauses / resumes it; going back or forward by hand gives the new
slide its full time again; a blanked screen holds the countdown.
"""
from __future__ import annotations

import math
import time
from dataclasses import dataclass, replace

from PySide6.QtCore import QEvent, QObject, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter, \
    QPixmap
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
    QDoubleSpinBox, QFormLayout, QHBoxLayout, QLabel, QPushButton,
    QRadioButton, QToolButton, QVBoxLayout, QWidget,
)


class PdfPages:
    """The compiled PDF, rendered page by page at whatever size a view
    needs (cached per page and size)."""

    def __init__(self, pdf_bytes: bytes):
        import pymupdf
        self._doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
        self._cache: dict = {}

    def __len__(self) -> int:
        return self._doc.page_count

    def aspect(self) -> float:
        r = self._doc[0].rect
        return r.width / r.height if r.height else 16 / 9

    def pixmap(self, index: int, size: QSize, dpr: float = 1.0) -> QPixmap:
        """Page *index* fitted inside *size* (device pixels × dpr)."""
        import pymupdf
        key = (index, size.width(), size.height(), dpr)
        pm = self._cache.get(key)
        if pm is not None:
            return pm
        page = self._doc[index]
        zoom = min(size.width() / page.rect.width,
                   size.height() / page.rect.height) * dpr
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
        img = QImage(pix.samples, pix.width, pix.height, pix.stride,
                     QImage.Format_RGB888).copy()
        pm = QPixmap.fromImage(img)
        pm.setDevicePixelRatio(dpr)
        if len(self._cache) > 60:
            self._cache.clear()
        self._cache[key] = pm
        return pm


REPEATS = {"once": "Once through, then end",
           "loop": "Loop continuously (until Esc)",
           "for": "Loop for a set time"}


@dataclass
class AutoPlay:
    """An automatic show: each slide stays *seconds*; *repeat* is "once",
    "loop" or "for" (loop until *minutes* have passed)."""
    seconds: float = 10.0
    repeat: str = "once"
    minutes: float = 30.0


class Slideshow(QObject):
    """Where the show is (slide index, blanking) — the views follow it."""

    changed = Signal()
    finished = Signal()

    def __init__(self, pages: PdfPages, start: int = 0, parent=None,
                 auto: AutoPlay | None = None):
        super().__init__(parent)
        self.auto = auto
        self.auto_paused = False
        self._auto_started = time.monotonic()
        self._auto_timer = QTimer(self)
        self._auto_timer.setSingleShot(True)
        self._auto_timer.timeout.connect(self._auto_next)
        self.changed.connect(self._arm)
        self.pages = pages
        self.index = max(0, min(start, len(pages) - 1))
        self.blank: str | None = None        # None | "black" | "white"
        self.started = time.monotonic()
        self._paused_at: float | None = None
        self._typed = ""
        self._ending = False
        self.views: list[QWidget] = []
        # Settings Play uses when a show started by hand goes automatic
        # (None: S does nothing, as in a full-screen manual show).
        self.auto_defaults: AutoPlay | None = None
        # Window shows don't close when a "once" automatic run ends.
        self.keep_open = False

    # ---- navigation ----
    def go(self, index: int) -> None:
        index = max(0, min(index, len(self.pages) - 1))
        if index != self.index or self.blank:
            self.index = index
            self.blank = None
            self.changed.emit()

    def next(self) -> None:
        if self.blank:
            self.blank = None
            self.changed.emit()
        else:
            self.go(self.index + 1)

    def prev(self) -> None:
        self.go(self.index - 1)

    def toggle_blank(self, colour: str) -> None:
        self.blank = None if self.blank == colour else colour
        self.changed.emit()

    # ---- automatic advance ----
    def _arm(self) -> None:
        """(Re)start the countdown for the slide now showing."""
        if (self.auto is not None and not self.auto_paused
                and not self.blank and not self._ending):
            self._auto_timer.start(int(max(0.2, self.auto.seconds) * 1000))
            return
        self._auto_timer.stop()
        t = self.transition(self.index)
        if (t and t.get("after", 0) > 0 and not self.blank
                and not self._ending
                and self.index < len(self.pages) - 1):
            # Transitions ▸ Advance Slide ▸ After: this slide moves on by
            # itself (after its transition has played).
            self._auto_timer.start(int((t["after"] + t.get("seconds", 0))
                                       * 1000))

    def transition(self, page: int) -> dict | None:
        """The transition page *page* comes in with (window.py's
        per-page dicts), or None."""
        ts = getattr(self, "transitions", [])
        return ts[page] if 0 <= page < len(ts) else None

    def click_advances(self) -> bool:
        t = self.transition(self.index)
        return t is None or t.get("click", True)

    def _auto_next(self) -> None:
        a = self.auto
        if self._ending:
            return
        if a is None:                     # a slide's own Advance After
            self.go(self.index + 1)
            return
        if a.repeat == "for" and \
                time.monotonic() - self._auto_started >= a.minutes * 60:
            self.end()
            return
        if self.index < len(self.pages) - 1:
            self.go(self.index + 1)
        elif a.repeat in ("loop", "for"):
            if self.index == 0:          # a one-slide show: just re-arm
                self._arm()
            else:
                self.go(0)
        elif self.keep_open:
            # A window show stays up at its last slide, ready to replay.
            self.auto_paused = True
            self._arm()
            self.changed.emit()
        else:
            self.end()

    def toggle_auto(self) -> None:
        """S / the Play button: pause or resume — or, in a show started by
        hand, switch automatic advance on with :attr:`auto_defaults`."""
        if self.auto is None:
            if self.auto_defaults is None:
                return
            self.start_auto(replace(self.auto_defaults))
            return
        self.auto_paused = not self.auto_paused
        if not self.auto_paused and self.auto.repeat == "for":
            self._auto_started = time.monotonic()
        self._arm()
        self.changed.emit()

    def start_auto(self, auto: AutoPlay) -> None:
        """Advance by itself from now on (restarting the countdown)."""
        self.auto = auto
        self.auto_paused = False
        self._auto_started = time.monotonic()
        self._arm()
        self.changed.emit()

    def set_auto_seconds(self, seconds: float) -> None:
        """Change the time per slide; a running countdown restarts."""
        if self.auto_defaults is not None:
            self.auto_defaults.seconds = seconds
        if self.auto is not None:
            self.auto.seconds = seconds
            self._arm()

    def set_auto_repeat(self, repeat: str, minutes: float | None = None):
        for a in (self.auto, self.auto_defaults):
            if a is not None:
                a.repeat = repeat
                if minutes is not None:
                    a.minutes = minutes
        if self.auto is not None:
            self._auto_started = time.monotonic()

    @property
    def auto_running(self) -> bool:
        return self.auto is not None and not self.auto_paused

    def auto_remaining(self) -> float | None:
        """Seconds until the next automatic advance (None when off)."""
        if self.auto is None or self.auto_paused or self.blank:
            return None
        return max(0.0, self._auto_timer.remainingTime() / 1000)

    def end(self) -> None:
        """Close every slideshow window (closing any one ends the show)."""
        if self._ending:
            return
        self._ending = True
        self._auto_timer.stop()
        views, self.views = list(self.views), []
        for v in views:
            v.close()
        self.finished.emit()

    # ---- timer ----
    def elapsed(self) -> float:
        now = self._paused_at if self._paused_at is not None \
            else time.monotonic()
        return max(0.0, now - self.started)

    def pause(self, on: bool) -> None:
        if on and self._paused_at is None:
            self._paused_at = time.monotonic()
        elif not on and self._paused_at is not None:
            self.started += time.monotonic() - self._paused_at
            self._paused_at = None

    @property
    def paused(self) -> bool:
        return self._paused_at is not None

    def reset_timer(self) -> None:
        self.started = time.monotonic()
        if self._paused_at is not None:
            self._paused_at = self.started

    # ---- keys shared by every view ----
    def handle_key(self, event) -> bool:
        k = event.key()
        text = event.text()
        if text.isdigit():
            self._typed += text
            return True
        if k in (Qt.Key_Return, Qt.Key_Enter) and self._typed:
            self.go(int(self._typed) - 1)
            self._typed = ""
            return True
        self._typed = ""
        if k in (Qt.Key_Right, Qt.Key_Down, Qt.Key_Space, Qt.Key_PageDown,
                 Qt.Key_Return, Qt.Key_Enter, Qt.Key_N):
            self.next()
        elif k in (Qt.Key_Left, Qt.Key_Up, Qt.Key_Backspace, Qt.Key_PageUp,
                   Qt.Key_P):
            self.prev()
        elif k == Qt.Key_Home:
            self.go(0)
        elif k == Qt.Key_End:
            self.go(len(self.pages) - 1)
        elif k in (Qt.Key_B, Qt.Key_Period):
            self.toggle_blank("black")
        elif k in (Qt.Key_W, Qt.Key_Comma):
            self.toggle_blank("white")
        elif k == Qt.Key_S:
            self.toggle_auto()
        elif k == Qt.Key_Escape:
            self.end()
        else:
            return False
        return True


class _ControlBar(QWidget):
    """The player bar under a slideshow in a window: move by hand, or
    Play to advance automatically (time per slide, once / loop / for a
    while), with a countdown; full screen and end."""

    HEIGHT = 40

    def __init__(self, screen: "SlideScreen"):
        super().__init__(screen)
        from . import icons
        self.screen_ = screen
        show = screen.show_
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(
            "QWidget#bar{background:#1e1e1e;}"
            "QLabel{color:#dddddd;}"
            "QToolButton{border:none;padding:3px;border-radius:4px;}"
            "QToolButton:hover{background:#3a3a3a;}"
            "QDoubleSpinBox, QComboBox{background:#2d2d2d;color:#eeeeee;"
            "border:1px solid #444;border-radius:3px;padding:1px 4px;}")
        self.setObjectName("bar")
        row = QHBoxLayout(self)
        row.setContentsMargins(8, 4, 8, 4)
        row.setSpacing(4)

        def button(kind, tip, slot):
            b = QToolButton(self)
            b.setIcon(icons.media(kind))
            b.setIconSize(QSize(20, 20))
            b.setToolTip(tip)
            b.setFocusPolicy(Qt.NoFocus)
            b.clicked.connect(slot)
            row.addWidget(b)
            return b

        button("first", "First slide (Home)", lambda: show.go(0))
        button("prev", "Previous slide (←)", show.prev)
        self.play = button("play", "Play automatically (S)",
                           show.toggle_auto)
        button("next", "Next slide (→)", show.next)
        row.addSpacing(10)
        row.addWidget(QLabel("Each slide"))
        self.seconds = QDoubleSpinBox(self)
        self.seconds.setRange(1, 3600)
        self.seconds.setDecimals(0)
        self.seconds.setSuffix(" s")
        self.seconds.setFocusPolicy(Qt.ClickFocus)
        defaults = show.auto or show.auto_defaults or AutoPlay()
        self.seconds.setValue(defaults.seconds)
        self.seconds.valueChanged.connect(show.set_auto_seconds)
        self.seconds.editingFinished.connect(screen.setFocus)
        row.addWidget(self.seconds)
        self.repeat = QComboBox(self)
        self.repeat.setFocusPolicy(Qt.NoFocus)
        self.repeat.addItem("Once", "once")
        self.repeat.addItem("Loop", "loop")
        self.repeat.addItem("Loop for…", "for")
        self.repeat.setCurrentIndex(
            max(0, self.repeat.findData(defaults.repeat)))
        self.repeat.currentIndexChanged.connect(self._repeat_changed)
        row.addWidget(self.repeat)
        self.minutes = QDoubleSpinBox(self)
        self.minutes.setRange(1, 24 * 60)
        self.minutes.setDecimals(0)
        self.minutes.setSuffix(" min")
        self.minutes.setFocusPolicy(Qt.ClickFocus)
        self.minutes.setValue(defaults.minutes)
        self.minutes.valueChanged.connect(
            lambda v: show.set_auto_repeat("for", v))
        self.minutes.editingFinished.connect(screen.setFocus)
        row.addWidget(self.minutes)
        self.countdown = QLabel(self)
        self.countdown.setMinimumWidth(80)
        row.addWidget(self.countdown)
        row.addStretch(1)
        self.where = QLabel(self)
        row.addWidget(self.where)
        row.addSpacing(6)
        button("fullscreen", "Full screen (F)", screen.toggle_full_screen)
        button("stop", "End the slideshow (Esc)", show.end)
        self.setFixedHeight(self.HEIGHT)
        self._tick = QTimer(self)
        self._tick.timeout.connect(self.refresh)
        self._tick.start(250)
        show.changed.connect(self.refresh)
        self.refresh()

    def mousePressEvent(self, event):
        event.accept()            # a click on the bar never turns the slide

    def _repeat_changed(self):
        key = self.repeat.currentData()
        self.minutes.setVisible(key == "for")
        self.screen_.show_.set_auto_repeat(key, self.minutes.value())

    def refresh(self):
        from . import icons
        show = self.screen_.show_
        running = show.auto_running
        self.play.setIcon(icons.media("pause" if running else "play"))
        self.play.setToolTip("Pause (S)" if running
                             else "Play automatically (S)")
        self.minutes.setVisible(self.repeat.currentData() == "for")
        left = show.auto_remaining()
        self.countdown.setText(f"next in {int(math.ceil(left))} s"
                               if running and left is not None else "")
        self.where.setText(f"{show.index + 1} / {len(show.pages)}")


def paint_transition(p, kind: str, option: str, t: float, old, new,
                     rect) -> None:
    """One frame of a slide transition at *t* (0..1): *old* and *new*
    page pixmaps drawn into *rect* (QRect), as PowerPoint plays them."""
    from PySide6.QtCore import QRectF
    import random
    t = max(0.0, min(1.0, t))
    e = t * t * (3 - 2 * t)                  # ease in and out
    r = QRectF(rect)
    W, H = r.width(), r.height()
    dirs = {"From Right": (-1, 0), "From Left": (1, 0),
            "From Bottom": (0, -1), "From Top": (0, 1)}
    dx, dy = dirs.get(option, (-1, 0))       # where the new slide moves
    p.save()
    p.setClipRect(r)                         # moving slides stay on the page
    try:
        _paint_transition(p, kind, option, e, old, new, r, W, H, dx, dy)
    finally:
        p.restore()


def _paint_transition(p, kind, option, e, old, new, r, W, H, dx, dy):
    from PySide6.QtCore import QRectF
    import random

    def draw(pm, at=None, opacity=1.0, src=None):
        p.save()
        p.setOpacity(opacity)
        target = at or r
        if src is None:
            p.drawPixmap(target, pm, QRectF(pm.rect()))
        else:
            k = pm.width() / W
            p.drawPixmap(target, pm, QRectF((src.x() - r.x()) * k,
                                            (src.y() - r.y()) * k,
                                            src.width() * k,
                                            src.height() * k))
        p.restore()

    def part(pm, q):                         # a piece of a page, in place
        if q.width() > 0 and q.height() > 0:
            draw(pm, q, src=q)

    if kind == "fade" and option == "Through Black":
        if e < 0.5:
            draw(old, opacity=1 - e * 2)
        else:
            draw(new, opacity=e * 2 - 1)
    elif kind == "fade":
        draw(old)
        draw(new, opacity=e)
    elif kind == "push":
        draw(old, r.translated(dx * W * e, dy * H * e))
        draw(new, r.translated(dx * W * (e - 1), dy * H * (e - 1)))
    elif kind == "cover":
        draw(old)
        draw(new, r.translated(dx * W * (e - 1), dy * H * (e - 1)))
    elif kind == "reveal":
        draw(new)
        draw(old, r.translated(dx * W * e, dy * H * e))
    elif kind == "wipe":
        draw(old)
        if dx < 0:
            q = QRectF(r.right() - W * e, r.top(), W * e, H)
        elif dx > 0:
            q = QRectF(r.left(), r.top(), W * e, H)
        elif dy < 0:
            q = QRectF(r.left(), r.bottom() - H * e, W, H * e)
        else:
            q = QRectF(r.left(), r.top(), W, H * e)
        part(new, q)
    elif kind == "split":
        vertical = option.startswith("Vertical")
        out = not option.endswith("In")
        if out:
            draw(old)
            q = (QRectF(r.center().x() - W * e / 2, r.top(), W * e, H)
                 if vertical else
                 QRectF(r.left(), r.center().y() - H * e / 2, W, H * e))
            part(new, q)
        else:
            draw(old)
            h = e / 2
            if vertical:
                part(new, QRectF(r.left(), r.top(), W * h, H))
                part(new, QRectF(r.right() - W * h, r.top(), W * h, H))
            else:
                part(new, QRectF(r.left(), r.top(), W, H * h))
                part(new, QRectF(r.left(), r.bottom() - H * h, W, H * h))
    elif kind == "shape":
        if option == "In":
            draw(new)
            k = 1 - e
            part(old, QRectF(r.center().x() - W * k / 2,
                             r.center().y() - H * k / 2, W * k, H * k))
        else:
            draw(old)
            part(new, QRectF(r.center().x() - W * e / 2,
                             r.center().y() - H * e / 2, W * e, H * e))
    elif kind == "zoom":
        draw(old, opacity=1 - e)
        k = 0.3 + 0.7 * e if option != "Out" else 1.6 - 0.6 * e
        q = QRectF(0, 0, W * k, H * k)
        q.moveCenter(r.center())
        p.save()
        p.setClipRect(r)
        draw(new, q, opacity=e)
        p.restore()
    elif kind == "blinds":
        draw(old)
        n = 8
        for i in range(n):
            if option == "Vertical":
                part(new, QRectF(r.left() + W * i / n, r.top(),
                                 W / n * e, H))
            else:
                part(new, QRectF(r.left(), r.top() + H * i / n, W,
                                 H / n * e))
    elif kind in ("dissolve", "glitter"):
        draw(old)
        cols = 32 if kind == "dissolve" else 16
        rows = max(1, round(cols * H / W))
        cells = [(i, j) for i in range(cols) for j in range(rows)]
        rng = random.Random(7)
        keys = {c: rng.random() for c in cells}
        if kind == "glitter":            # sweeps across in its direction
            for (i, j) in cells:
                f = (i / cols if dx > 0 else 1 - i / cols if dx < 0
                     else j / rows if dy > 0 else 1 - j / rows)
                keys[(i, j)] = 0.6 * f + 0.4 * keys[(i, j)]
        cw, ch = W / cols, H / rows
        for (i, j) in cells:
            if keys[(i, j)] < e:
                part(new, QRectF(r.left() + i * cw, r.top() + j * ch,
                                 cw + 0.5, ch + 0.5))
    else:
        draw(new)


class SlideScreen(QWidget):
    """One full-screen slide: the current page (or, with offset=1, the
    next one), letterboxed on black."""

    def __init__(self, show: Slideshow, offset: int = 0, parent=None,
                 windowed: bool = False):
        self.bar = None              # the window-mode player bar
        super().__init__(parent, Qt.Window)
        self.bar = None
        self.show_ = show
        self.offset = offset
        self.windowed = windowed
        self.setWindowTitle("Slideshow")
        if not windowed:
            # The mouse stays visible: to point, and to play videos.
            self.setCursor(Qt.ArrowCursor)
        else:
            self.setMinimumSize(560, 260)
            show.changed.connect(self._title)
            self._title()
        self.setFocusPolicy(Qt.StrongFocus)
        show.changed.connect(self.update)
        # The current slide's videos play over the page (video_player.py).
        self._videos: list = []
        self._video_page = None
        self._shown = show.index      # the page on screen (transitions)
        self._anim = None
        if offset == 0:
            show.changed.connect(self._start_transition)
            show.changed.connect(self._place_videos)
            QTimer.singleShot(0, self._place_videos)
        if windowed:
            self.bar = _ControlBar(self)
            # In full screen the bar hides, and comes back when the mouse
            # moves (then fades out again after a few idle seconds).
            self.setMouseTracking(True)
            self._bar_hide = QTimer(self)
            self._bar_hide.setSingleShot(True)
            self._bar_hide.timeout.connect(self._hide_bar)

    # ---- window mode: the control bar --------------------------------
    def _bar_docked(self) -> bool:
        """Below the slide (normal window) rather than over it."""
        return self.bar is not None and not self.isFullScreen()

    def _slide_rect(self):
        r = self.rect()
        if self._bar_docked():
            r.setBottom(r.bottom() - _ControlBar.HEIGHT)
        return r

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if getattr(self, "_videos", None):
            self._place_videos()
        if self.bar is not None:
            self.bar.setGeometry(0, self.height() - _ControlBar.HEIGHT,
                                 self.width(), _ControlBar.HEIGHT)

    def changeEvent(self, event):
        super().changeEvent(event)
        if self.bar is not None and event.type() == QEvent.WindowStateChange:
            if self.isFullScreen():
                self._hide_bar()
            else:
                self.bar.show()
                self.setCursor(Qt.ArrowCursor)
            self.update()

    def _hide_bar(self):
        if self.bar is not None and self.isFullScreen():
            if self.bar.underMouse() or self.bar.seconds.hasFocus() or \
                    self.bar.minutes.hasFocus():
                self._bar_hide.start(2500)
                return
            self.bar.hide()

    def mouseMoveEvent(self, event):
        if self.bar is not None and self.isFullScreen():
            self.bar.show()
            self.bar.raise_()
            self.setCursor(Qt.ArrowCursor)
            self._bar_hide.start(2500)
        super().mouseMoveEvent(event)

    def toggle_full_screen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()
        self.setFocus()

    def _start_transition(self) -> None:
        """Play the new slide's transition from the page shown until now
        (only going forward, as PowerPoint)."""
        show = self.show_
        old, new = self._shown, show.index
        self._shown = new
        t = show.transition(new)
        if (show.blank or not t or not t.get("kind") or new != old + 1
                or not 0 <= old < len(show.pages)):
            self._anim = None
            return
        from PySide6.QtCore import QVariantAnimation
        area = self._page_rect()
        dpr = self.devicePixelRatioF()
        a = QVariantAnimation(self)
        a.setStartValue(0.0)
        a.setEndValue(1.0)
        a.setDuration(int(t["seconds"] * 1000))
        self._anim = {"kind": t["kind"], "option": t["option"], "t": 0.0,
                      "old": show.pages.pixmap(old, area.size(), dpr),
                      "new": show.pages.pixmap(new, area.size(), dpr),
                      "a": a}
        a.valueChanged.connect(self._anim_step)
        a.finished.connect(self._anim_done)
        a.start()

    def _anim_step(self, v) -> None:
        if self._anim is not None:
            self._anim["t"] = float(v)
            self.update()

    def _anim_done(self) -> None:
        self._anim = None
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        show = self.show_
        if self._anim is not None and self.offset == 0 and not show.blank:
            area = self._slide_rect() if self.bar is not None else self.rect()
            p.fillRect(area, Qt.black)
            an = self._anim
            paint_transition(p, an["kind"], an["option"], an["t"],
                             an["old"], an["new"], self._page_rect())
            return
        area = self._slide_rect() if self.bar is not None else self.rect()
        if show.blank and self.offset == 0:
            p.fillRect(area, QColor(show.blank))
            return
        p.fillRect(area, Qt.black)
        i = show.index + self.offset
        if not 0 <= i < len(show.pages):
            p.setPen(QColor("#888888"))
            p.drawText(area, Qt.AlignCenter,
                       "End of slideshow" if self.offset == 0
                       else "— end —")
            return
        pm = show.pages.pixmap(i, area.size(), self.devicePixelRatioF())
        w = pm.width() / pm.devicePixelRatio()
        h = pm.height() / pm.devicePixelRatio()
        p.drawPixmap(int(area.x() + (area.width() - w) / 2),
                     int(area.y() + (area.height() - h) / 2), pm)

    def _page_rect(self):
        """Where the page is drawn (letterboxed in the slide area)."""
        from PySide6.QtCore import QRect
        area = self._slide_rect() if self.bar is not None else self.rect()
        a = self.show_.pages.aspect() if len(self.show_.pages) else 16 / 9
        w = min(area.width(), area.height() * a)
        h = w / a
        return QRect(round(area.x() + (area.width() - w) / 2),
                     round(area.y() + (area.height() - h) / 2),
                     round(w), round(h))

    def _place_videos(self):
        """Players for this page's videos, over their boxes; the last
        page's stop."""
        from . import video_player
        show = self.show_
        page = None if show.blank else show.index
        vids = getattr(show, "videos", [])
        if page != self._video_page:
            for v in self._videos:
                v.stop()
                v.deleteLater()
            self._videos = []
            self._video_page = page
            if page is not None and 0 <= page < len(vids) and vids[page] \
                    and video_player.available():
                for info in vids[page]:
                    try:
                        ov = video_player.VideoOverlay(info, self)
                    except Exception:
                        continue
                    ov.show()
                    ov.player.playbackStateChanged.connect(
                        lambda *_: QTimer.singleShot(0, self._place_videos))
                    self._videos.append(ov)
        pr = self._page_rect()
        for ov in self._videos:
            # The media bar sits under the video's box, as PowerPoint's.
            if ov.look.full_screen and ov.playing():
                ov.setGeometry(self._page_rect())     # Play Full Screen
            else:
                ov.setGeometry(video_player.place(ov.info["rect"], pr)
                               .adjusted(0, 0, 0, ov.BAR + 4))
            ov.setVisible(not ov.look.hide or ov.playing())
            ov.raise_()
        if self.bar is not None:
            self.bar.raise_()

    def _title(self):
        s = self.show_
        self.setWindowTitle(f"Slideshow — slide {s.index + 1} of "
                            f"{len(s.pages)}  (F: full screen · Esc: end)")

    def keyPressEvent(self, event):
        if self.windowed and event.key() == Qt.Key_F:
            self.toggle_full_screen()
            return
        if (self.windowed and event.key() == Qt.Key_Escape
                and self.isFullScreen()):
            self.showNormal()          # Esc leaves full screen first
            return
        if not self.show_.handle_key(event):
            super().keyPressEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.show_.prev()
        elif self.show_.click_advances() or self.show_.blank:
            self.show_.next()

    def wheelEvent(self, event):
        if event.angleDelta().y() < 0:
            self.show_.next()
        elif event.angleDelta().y() > 0:
            self.show_.prev()

    def closeEvent(self, event):
        for v in getattr(self, "_videos", []):
            v.stop()
        super().closeEvent(event)
        if self in self.show_.views:
            self.show_.end()


class _Preview(QWidget):
    """A slide picture inside the presenter console."""

    def __init__(self, show: Slideshow, offset: int, parent=None):
        super().__init__(parent)
        self.show_ = show
        self.offset = offset
        self.setMinimumSize(160, 90)
        show.changed.connect(self.update)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#202020"))
        i = self.show_.index + self.offset
        if not 0 <= i < len(self.show_.pages):
            p.setPen(QColor("#888888"))
            p.drawText(self.rect(), Qt.AlignCenter, "End of slideshow")
            return
        pm = self.show_.pages.pixmap(i, self.size(),
                                     self.devicePixelRatioF())
        w = pm.width() / pm.devicePixelRatio()
        h = pm.height() / pm.devicePixelRatio()
        x, y = (self.width() - w) / 2, (self.height() - h) / 2
        p.drawPixmap(int(x), int(y), pm)
        if self.offset == 0 and self.show_.blank:
            p.fillRect(QRectF(x, y, w, h), QColor(0, 0, 0, 170))
            p.setPen(QColor("#FFFFFF"))
            p.drawText(QRectF(x, y, w, h), Qt.AlignCenter,
                       f"Audience sees a {self.show_.blank} screen (press "
                       f"{'B' if self.show_.blank == 'black' else 'W'})")


class PresenterConsole(QWidget):
    """The speaker's screen: current slide, next slide, count, timers."""

    def __init__(self, show: Slideshow, parent=None):
        super().__init__(parent, Qt.Window)
        self.show_ = show
        self.setWindowTitle("Presenter view")
        self.setStyleSheet("PresenterConsole, QWidget#bg { background:"
                           " #111111; } QLabel { color: #EEEEEE; }"
                           " QPushButton { color: #EEEEEE; background:"
                           " #2A2A2A; border: 1px solid #444; padding: 6px"
                           " 14px; border-radius: 4px; }"
                           " QPushButton:hover { background: #3A3A3A; }")
        self.setAutoFillBackground(True)
        pal = self.palette()
        pal.setColor(self.backgroundRole(), QColor("#111111"))
        self.setPalette(pal)
        self.setFocusPolicy(Qt.StrongFocus)
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(18)

        left = QVBoxLayout()
        self._now_label = QLabel()
        left.addWidget(self._now_label)
        left.addWidget(_Preview(show, 0), 1)
        nav = QHBoxLayout()
        for text, slot in (("◀  Previous", show.prev),
                           ("Next  ▶", show.next),
                           ("Black screen", lambda: show.toggle_blank(
                               "black")),
                           ("End show", show.end)):
            b = QPushButton(text)
            b.setFocusPolicy(Qt.NoFocus)
            b.clicked.connect(slot)
            nav.addWidget(b)
        nav.addStretch(1)
        left.addLayout(nav)
        root.addLayout(left, 3)

        right = QVBoxLayout()
        nxt = QLabel("Next")
        f = nxt.font()
        f.setPointSizeF(f.pointSizeF() + 2)
        nxt.setFont(f)
        right.addWidget(nxt)
        right.addWidget(_Preview(show, 1), 1)
        big = QFont()
        big.setPointSize(34)
        big.setBold(True)
        self._timer_label = QLabel()
        self._timer_label.setFont(big)
        right.addWidget(self._timer_label)
        row = QHBoxLayout()
        self._pause = QPushButton("Pause")
        self._pause.setFocusPolicy(Qt.NoFocus)
        self._pause.clicked.connect(self._toggle_pause)
        reset = QPushButton("Reset")
        reset.setFocusPolicy(Qt.NoFocus)
        reset.clicked.connect(lambda: (show.reset_timer(), self._tick()))
        row.addWidget(self._pause)
        row.addWidget(reset)
        row.addStretch(1)
        right.addLayout(row)
        self._clock = QLabel()
        right.addWidget(self._clock)
        self._auto_label = QLabel()
        self._auto_label.setStyleSheet("color:#F2C14E;")
        right.addWidget(self._auto_label)
        # The speaker notes of the slide on screen, as PowerPoint.
        from PySide6.QtWidgets import QTextBrowser
        self._notes = QTextBrowser()
        self._notes.setFocusPolicy(Qt.NoFocus)
        self._notes.setStyleSheet("QTextBrowser { background:#1C1C1C;"
                                  " color:#F0F0F0; border:1px solid #333;"
                                  " font-size:16pt; padding:6px; }")
        right.addWidget(self._notes, 1)
        hint = QLabel("→ / Space next · ← back · number + Enter jump · "
                      "B / W blank · Esc end")
        hint.setStyleSheet("color:#888888;")
        hint.setWordWrap(True)
        right.addWidget(hint)
        root.addLayout(right, 2)

        show.changed.connect(self._refresh)
        self._ticker = QTimer(self)
        self._ticker.timeout.connect(self._tick)
        self._ticker.start(500)
        self._refresh()
        self._tick()

    def _toggle_pause(self):
        self.show_.pause(not self.show_.paused)
        self._pause.setText("Resume" if self.show_.paused else "Pause")
        self._tick()

    def _refresh(self):
        s = self.show_
        self._now_label.setText(
            f"<span style='font-size:15pt'>Slide <b>{s.index + 1}</b> of "
            f"{len(s.pages)}</span>")
        notes = getattr(s, "notes", [])
        text = notes[s.index] if s.index < len(notes) else ""
        self._notes.setPlainText(text or "No notes for this slide.")

    def _tick(self):
        t = int(self.show_.elapsed())
        self._timer_label.setText(
            f"{t // 3600:d}:{t // 60 % 60:02d}:{t % 60:02d}")
        self._clock.setText(time.strftime("Clock  %H:%M"))
        s = self.show_
        if s.auto is None:
            self._auto_label.setText("")
        elif s.auto_paused:
            self._auto_label.setText("Automatic: paused (S resumes)")
        else:
            left = s.auto_remaining()
            self._auto_label.setText(
                "Automatic: next slide in "
                f"{int(round(left)) if left is not None else '—'} s "
                "(S pauses)")

    def keyPressEvent(self, event):
        if not self.show_.handle_key(event):
            super().keyPressEvent(event)

    def closeEvent(self, event):
        self._ticker.stop()
        super().closeEvent(event)
        if self in self.show_.views:
            self.show_.end()


# ------------------------------------------------------------------ launch
MODES = {
    "full": "Full screen",
    "window": "In a window",
    "presenter": "Presenter view",
    "next": "Current + next slide",
}


def _put_on(widget: QWidget, screen, full: bool = True) -> None:
    widget.show()
    handle = widget.windowHandle()
    if handle is not None and screen is not None:
        handle.setScreen(screen)
    if screen is not None:
        widget.setGeometry(screen.geometry() if full
                           else screen.availableGeometry())
    if full:
        widget.showFullScreen()
    else:
        widget.showMaximized()
    widget.raise_()
    widget.activateWindow()


def screens_for(window) -> tuple:
    """(this screen, the other screen or None)."""
    here = window.screen() or QGuiApplication.primaryScreen()
    others = [s for s in QGuiApplication.screens() if s is not here]
    return here, (others[0] if others else None)


def start(pages: PdfPages, mode: str, start_index: int, window,
          audience_screen=None, auto: AutoPlay | None = None,
          notes: list | None = None,
          videos: list | None = None,
          transitions: list | None = None) -> Slideshow:
    """Open the slideshow windows for *mode*; returns the controller.
    *auto* makes it advance by itself; *notes* are the speaker notes of
    each page, shown in the presenter view."""
    show = Slideshow(pages, start_index, window, auto=auto)
    show.notes = list(notes or [])
    show.videos = list(videos or [])
    show.transitions = list(transitions or [])
    show._arm()
    here, other = screens_for(window)
    audience = audience_screen or other
    if mode == "presenter":
        console = PresenterConsole(show)
        slides = SlideScreen(show)
        show.views += [slides, console]
        if audience is not None and audience is not here:
            _put_on(slides, audience)
            _put_on(console, here, full=False)
        else:
            # One screen: rehearse — console maximized, slides windowed.
            _put_on(console, here, full=False)
            slides.resize(960, int(960 / pages.aspect()))
            slides.setCursor(Qt.ArrowCursor)
            slides.show()
        console.setFocus()
    elif mode == "next":
        current = SlideScreen(show, 0)
        following = SlideScreen(show, 1)
        show.views += [current, following]
        _put_on(current, audience or here)
        if other is not None:
            _put_on(following, here if audience is other else other)
        else:
            following.resize(640, int(640 / pages.aspect()))
            following.show()
        current.setFocus()
    elif mode == "window":
        # A normal, resizable window (e.g. beside other work, or shared
        # in a video call); F switches it to full screen and back.
        show.keep_open = True
        show.auto_defaults = replace(auto) if auto else AutoPlay(repeat="loop")
        slides = SlideScreen(show, windowed=True)
        show.views.append(slides)
        screen = audience_screen or here
        avail = screen.availableGeometry() if screen else None
        w = int(min(1280, (avail.width() if avail else 1280) * 0.7))
        slides.resize(w, int(w / pages.aspect()) + _ControlBar.HEIGHT)
        if avail is not None:
            slides.move(avail.center().x() - slides.width() // 2,
                        avail.center().y() - slides.height() // 2)
        slides.show()
        slides.raise_()
        slides.activateWindow()
        slides.setFocus()
    else:
        slides = SlideScreen(show)
        show.views.append(slides)
        _put_on(slides, here if audience_screen is None else audience)
        slides.setFocus()
    show._arm()
    return show


class AutoSlideshowDialog(QDialog):
    """Slideshow ▸ Automatic slideshow… — how long each slide shows and
    how the show repeats."""

    def __init__(self, auto: AutoPlay, mode: str = "full",
                 from_current: bool = False, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Automatic slideshow")
        form = QFormLayout(self)
        self.seconds = QDoubleSpinBox()
        self.seconds.setRange(1, 3600)
        self.seconds.setDecimals(0)
        self.seconds.setSuffix(" s")
        self.seconds.setValue(auto.seconds)
        form.addRow("Each slide shows for", self.seconds)
        self._repeat = QButtonGroup(self)
        box = QVBoxLayout()
        self._repeat_buttons = {}
        for key, text in REPEATS.items():
            rb = QRadioButton(text)
            rb.setChecked(key == auto.repeat)
            self._repeat.addButton(rb)
            self._repeat_buttons[key] = rb
            if key == "for":
                row = QHBoxLayout()
                row.addWidget(rb)
                self.minutes = QDoubleSpinBox()
                self.minutes.setRange(1, 24 * 60)
                self.minutes.setDecimals(0)
                self.minutes.setSuffix(" min")
                self.minutes.setValue(auto.minutes)
                row.addWidget(self.minutes)
                row.addStretch(1)
                box.addLayout(row)
            else:
                box.addWidget(rb)
        form.addRow("Repeat", box)
        self.mode = QComboBox()
        self.mode.addItem("Full screen", "full")
        self.mode.addItem("In a window", "window")
        self.mode.addItem("Presenter view", "presenter")
        self.mode.setCurrentIndex(max(0, self.mode.findData(mode)))
        form.addRow("Show as", self.mode)
        self.from_current = QCheckBox("Start from the current slide")
        self.from_current.setChecked(from_current)
        form.addRow("", self.from_current)
        hint = QLabel("During the show: S pauses / resumes, the arrow "
                      "keys still move by hand, Esc ends.")
        hint.setStyleSheet("color:#666;")
        hint.setWordWrap(True)
        form.addRow(hint)
        buttons = QDialogButtonBox(QDialogButtonBox.Cancel)
        go = buttons.addButton("Start", QDialogButtonBox.AcceptRole)
        go.setDefault(True)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def result_auto(self) -> AutoPlay:
        repeat = next(k for k, rb in self._repeat_buttons.items()
                      if rb.isChecked())
        return AutoPlay(seconds=self.seconds.value(), repeat=repeat,
                        minutes=self.minutes.value())
