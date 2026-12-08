"""PowerPoint's Shapes gallery: every shape as a small drawing in a grid,
grouped under a heading (Lines, Rectangles, Basic Shapes…). No text in
the grid — the name shows as a tooltip."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, \
    QPixmap, QPolygonF
from PySide6.QtWidgets import (QGridLayout, QLabel, QToolButton,
                               QVBoxLayout, QWidget)

from . import shapes

ICON = 22                 # drawing size (logical px)
COLS = 10
STROKE = QColor("#505050")
FILL = QColor("#DCE6F2")  # Office blue's light fill, as the ribbon icons

# The gallery: (heading, [(key, tooltip)]); lines first, as PowerPoint.
GALLERY = [("Lines", [("line", "Line"), ("arrow", "Arrow"),
                      ("double_line_arrow", "Double arrow line"),
                      ("elbow_connector", "Elbow connector: glue its ends "
                       "to shapes"),
                      ("freeform", "Freeform: drag round a shape"),
                      ("scribble", "Scribble: draw with the mouse")])] + [
    ({"Basic": "Basic Shapes", "Arrows": "Block Arrows"}.get(g, g), items)
    for g, items in shapes.GROUPS]


def _arrow_head(p: QPainter, tip: QPointF, back: QPointF) -> None:
    d = tip - back
    n = max(1e-6, (d.x() ** 2 + d.y() ** 2) ** 0.5)
    ux, uy = d.x() / n, d.y() / n
    s = 5.0
    a = QPointF(tip.x() - ux * s - uy * s * 0.6, tip.y() - uy * s + ux * s * 0.6)
    b = QPointF(tip.x() - ux * s + uy * s * 0.6, tip.y() - uy * s - ux * s * 0.6)
    p.setBrush(STROKE)
    p.drawPolygon(QPolygonF([tip, a, b]))


def shape_icon(key: str, size: int = ICON, dpr: float = 2.0) -> QPixmap:
    """*key* drawn as a small picture."""
    pm = QPixmap(round(size * dpr), round(size * dpr))
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(STROKE, 1.3)
    pen.setJoinStyle(Qt.MiterJoin)
    p.setPen(pen)
    m = 2.5
    r = QRectF(m, m, size - 2 * m, size - 2 * m)
    if key in ("line", "arrow", "double_line_arrow"):
        a, b = r.bottomLeft(), r.topRight()
        p.drawLine(a, b)
        if key != "line":
            _arrow_head(p, b, a)
        if key == "double_line_arrow":
            _arrow_head(p, a, b)
    elif key == "elbow_connector":
        a, b = r.bottomLeft(), r.topRight()
        mx = r.center().x()
        p.drawPolyline(QPolygonF([a, QPointF(mx, a.y()), QPointF(mx, b.y()),
                                  b]))
        _arrow_head(p, b, QPointF(mx, b.y()))
    elif key in ("scribble", "freeform"):
        path = QPainterPath(QPointF(r.left(), r.bottom() - 3))
        path.cubicTo(QPointF(r.left() + 4, r.top()),
                     QPointF(r.center().x(), r.bottom() + 2),
                     QPointF(r.right() - 3, r.top() + 2))
        if key == "freeform":
            path.lineTo(r.right(), r.bottom())
            path.closeSubpath()
            p.setBrush(FILL)
        p.drawPath(path)
    elif key.startswith("card_"):
        side = key[5:]
        tall = side in ("top", "bottom")
        box = r.adjusted(3, 0, -3, 0) if tall else r.adjusted(0, 3, 0, -3)
        path = QPainterPath()
        path.addRoundedRect(box, 2.5, 2.5)
        p.setBrush(QColor("white"))
        p.drawPath(path)
        band = {"top": QRectF(box.x(), box.y(), box.width(), 4),
                "bottom": QRectF(box.x(), box.bottom() - 4, box.width(), 4),
                "left": QRectF(box.x(), box.y(), 4, box.height()),
                "right": QRectF(box.right() - 4, box.y(), 4, box.height())}
        p.save()
        p.setClipPath(path)
        p.fillRect(band[side], QColor("#FFB000"))
        p.restore()
        p.setBrush(Qt.NoBrush)
        p.drawPath(path)
    else:
        if key == "circle":
            s = min(r.width(), r.height())
            r = QRectF(r.center().x() - s / 2, r.center().y() - s / 2, s, s)
        elif key == "ellipse":
            r = r.adjusted(0, 3, 0, -3)
        p.setBrush(FILL)
        p.drawPath(shapes.qt_path(key, r))
    p.end()
    return pm


class ShapeGallery(QWidget):
    """The grid; ``picked(key)`` when one is clicked."""

    picked = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 6, 8, 8)
        lay.setSpacing(2)
        self.buttons: dict[str, QToolButton] = {}
        for heading, items in GALLERY:
            h = QLabel(heading)
            h.setStyleSheet("font-weight: 600; color: #404040; "
                            "background: #F0F0F0; padding: 2px 4px;")
            lay.addWidget(h)
            grid = QGridLayout()
            grid.setContentsMargins(2, 2, 2, 6)
            grid.setSpacing(1)
            for i, (key, tip) in enumerate(items):
                b = QToolButton()
                b.setAutoRaise(True)
                b.setIcon(QIcon(shape_icon(key)))
                b.setIconSize(QSize(ICON, ICON))
                b.setToolTip(tip)
                b.setFixedSize(ICON + 8, ICON + 8)
                b.clicked.connect(lambda _c=False, k=key: self.picked.emit(k))
                grid.addWidget(b, i // COLS, i % COLS)
                self.buttons[key] = b
            grid.setColumnStretch(COLS, 1)
            lay.addLayout(grid)
