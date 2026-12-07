"""Smooth, gentle wheel scrolling for the left frame (the PDF pages and
the slide list), as PowerPoint's thumbnail pane.

Qt's own wheel handling jumps several lines per notch (QPdfView by whole
chunks of a page), which reads as fast and jerky. Here a mouse-wheel
notch glides a fixed distance with an eased animation, and notches in a
row add up; a trackpad's pixel deltas move the view one-for-one.
"""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QEvent, QObject, QVariantAnimation
from PySide6.QtWidgets import QAbstractScrollArea

NOTCH_PX = 70          # distance one wheel notch scrolls
DURATION_MS = 220


class SmoothScroller(QObject):
    def __init__(self, area: QAbstractScrollArea):
        super().__init__(area)
        self._area = area
        self._bar = area.verticalScrollBar()
        self._target = None
        self._anim = QVariantAnimation(self)
        self._anim.setDuration(DURATION_MS)
        self._anim.setEasingCurve(QEasingCurve.OutCubic)
        self._anim.valueChanged.connect(
            lambda v: self._bar.setValue(int(round(v))))
        self._anim.finished.connect(self._done)
        area.viewport().installEventFilter(self)

    def _done(self):
        self._target = None

    def _clamp(self, v: float) -> float:
        return max(self._bar.minimum(), min(self._bar.maximum(), v))

    def scroll_by(self, dy: float, animate: bool = True) -> None:
        if not animate:
            self._anim.stop()
            self._target = None
            self._bar.setValue(int(round(self._clamp(self._bar.value()
                                                     + dy))))
            return
        start = self._bar.value()
        base = self._target if self._target is not None else start
        self._target = self._clamp(base + dy)
        self._anim.stop()
        self._anim.setStartValue(float(start))
        self._anim.setEndValue(float(self._target))
        self._anim.start()

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Wheel and not (
                ev.modifiers() & ~ev.modifiers().KeypadModifier):
            pix = ev.pixelDelta().y()
            ang = ev.angleDelta().y()
            if ang == 0 and pix == 0:
                return False            # horizontal: leave it to Qt
            if pix:                     # trackpad: follow the fingers
                self.scroll_by(-pix, animate=False)
            else:
                self.scroll_by(-ang / 120.0 * NOTCH_PX)
            ev.accept()
            return True
        return False


def install(area: QAbstractScrollArea) -> SmoothScroller:
    """Give *area* smooth wheel scrolling (kept alive as its child)."""
    return SmoothScroller(area)
