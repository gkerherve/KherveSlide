"""Slide Master view's left frame, as PowerPoint: the main master on top,
then every layout's master under it, smaller and indented. Click one to
edit it."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QListWidget, QListWidgetItem

MAIN_W = 170          # the main master's thumbnail width
LAYOUT_W = 130        # a layout's, indented by the difference
INDENT = 26


def _framed(pm: QPixmap, width: int, indent: int) -> QPixmap:
    """*pm* scaled to *width* (logical px), with a thin border, pushed
    right by *indent* — one fixed-size icon per row so the list lines up.
    Sharp on high-resolution screens (kept at *pm*'s pixel ratio)."""
    dpr = max(1.0, pm.devicePixelRatio())
    pm = pm.scaledToWidth(round(width * dpr), Qt.SmoothTransformation)
    pm.setDevicePixelRatio(dpr)
    h = round(pm.height() / dpr)
    out = QPixmap(round((MAIN_W + 4) * dpr), round((h + 4) * dpr))
    out.setDevicePixelRatio(dpr)
    out.fill(Qt.transparent)
    p = QPainter(out)
    p.drawPixmap(indent + 2, 2, pm)
    p.setPen(QPen(QColor("#9a9a9a"), 1))
    p.drawRect(indent + 1, 1, width + 1, h + 1)
    p.end()
    return out


class MasterList(QListWidget):
    """The main master and the layouts' masters; ``picked(name)`` with ""
    for the main master."""

    picked = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setIconSize(QSize(MAIN_W + 4, 120))
        self.setSpacing(4)
        self.setVerticalScrollMode(QListWidget.ScrollPerPixel)
        self.setStyleSheet(
            "QListWidget { background: #777777; border: none; color: white; }"
            "QListWidget::item { padding: 2px; }"
            "QListWidget::item:selected { background: #C55A11; }")
        self.currentItemChanged.connect(self._on_current)
        self._filling = False

    def fill(self, entries, current: str) -> None:
        """*entries*: (name, label, pixmap), the main master first with
        name ""."""
        self._filling = True
        self.clear()
        for name, label, pm in entries:
            main = name == ""
            it = QListWidgetItem(QIcon(_framed(
                pm, MAIN_W if main else LAYOUT_W, 0 if main else INDENT)),
                "")
            it.setData(Qt.UserRole, name)
            it.setToolTip(label)
            self.addItem(it)
            if name == (current or ""):
                self.setCurrentItem(it)
        self._filling = False

    def names(self) -> list[str]:
        return [self.item(i).data(Qt.UserRole) for i in range(self.count())]

    def _on_current(self, cur, _prev) -> None:
        if cur is not None and not self._filling:
            self.picked.emit(cur.data(Qt.UserRole) or "")
