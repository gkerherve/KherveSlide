"""The grey "desks" the white pages lie on, so each frame reads apart.

* The slide area (Visual): PowerPoint's light cool grey #D1D4D8 with a
  soft shadow round the slide.
* The PDF frame at the left: a darker grey #777777 with a shadow below
  and to the right of each page, as kTeX's PDF panel — so the PDF and
  the slide being edited never look like one surface.

Both go near-black on the dark app theme, as PowerPoint.
"""
from __future__ import annotations

from PySide6.QtCore import QRectF
from PySide6.QtGui import QColor, QPainter, QPainterPath

DESK_LIGHT = "#D1D4D8"
DESK_DARK = "#1E1E1E"
PDF_DESK_LIGHT = "#777777"
PDF_DESK_DARK = "#2B2B2B"


def is_dark() -> bool:
    from PySide6.QtGui import QPalette
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance()
    return bool(app) and \
        app.palette().color(QPalette.Window).lightness() < 128


def desk_color() -> QColor:
    return QColor(DESK_DARK if is_dark() else DESK_LIGHT)


def pdf_desk_color() -> QColor:
    return QColor(PDF_DESK_DARK if is_dark() else PDF_DESK_LIGHT)


def paint_pdf_shadow(p: QPainter, page: QRectF) -> None:
    """kTeX's PDF-panel shadow: a few pixels below and to the right of
    the page, darkest next to it."""
    page = QRectF(page)
    p.save()
    clip = QPainterPath()
    clip.addRect(page.adjusted(-2, -2, 12, 12))
    hole = QPainterPath()
    hole.addRect(page)
    p.setClipPath(clip.subtracted(hole))
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setPen(QColor(0, 0, 0, 0))
    for i, a in ((6, 14), (5, 22), (4, 32), (3, 46), (2, 64), (1, 80)):
        p.setBrush(QColor(0, 0, 0, a))
        p.drawRoundedRect(page.adjusted(i * 0.3, i * 0.3, i, i), 1.5, 1.5)
    p.restore()


def paint_shadow(p: QPainter, page: QRectF, scale: float = 1.0) -> None:
    """A soft shadow round *page* (outside it only, so the page itself is
    never darkened), heavier below as if lit from above. *scale* is the
    painter's units per screen pixel (a zoomed scene passes 1/zoom)."""
    page = QRectF(page)
    s = max(scale, 1e-6)
    p.save()
    clip = QPainterPath()
    clip.addRect(page.adjusted(-40 * s, -40 * s, 40 * s, 40 * s))
    hole = QPainterPath()
    hole.addRect(page)
    p.setClipPath(clip.subtracted(hole))
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setPen(QColor(0, 0, 0, 0))
    steps = 8
    for i in range(steps, 0, -1):
        grow = i * s
        a = int(30 * (1 - (i - 1) / steps) ** 2) + 2
        p.setBrush(QColor(0, 0, 0, a))
        p.drawRoundedRect(page.adjusted(-grow, -grow * 0.4,
                                        grow, grow * 1.5 + 1.5 * s),
                          grow, grow)
    # The thin edge that separates a white page from a light desk.
    p.setBrush(QColor(0, 0, 0, 0))
    p.setPen(QColor(0, 0, 0, 46))
    p.drawRect(page.adjusted(-0.5 * s, -0.5 * s, 0.5 * s, 0.5 * s))
    p.restore()
