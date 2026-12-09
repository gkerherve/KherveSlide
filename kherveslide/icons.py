"""Programmatically-drawn toolbar icons.

QPainter draws each icon onto a transparent QPixmap so we never ship binary
image files. Every icon function returns a QIcon.
"""
from __future__ import annotations

from PySide6.QtCore import QPoint, QPointF, QRect, QRectF, Qt
from PySide6.QtGui import (
    QBrush, QColor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap,
    QPolygonF,
)

_SIZE = 24
_LINE_W = 2.0

# Mutable theme state — call set_dark() to switch.
_dark = False

def _fg() -> QColor:
    return QColor("#ddd") if _dark else QColor("#222")

# PowerPoint's own colours: its orange-red, and the darker title-bar red.
def _accent() -> QColor:
    return QColor("#ed6c47") if _dark else QColor("#c43e1c")

def _accent2() -> QColor:
    return QColor("#f08a6c") if _dark else QColor("#b7472a")

def set_dark(dark: bool) -> None:
    global _dark
    _dark = dark


def _new_canvas() -> tuple[QPixmap, QPainter]:
    px = QPixmap(_SIZE, _SIZE)
    px.fill(Qt.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setRenderHint(QPainter.TextAntialiasing, True)
    return px, p


def _glyph_icon(letter: str, *, bold=False, italic=False, underline=False,
                strike=False, color: QColor | None = None) -> QIcon:
    px, p = _new_canvas()
    f = QFont("Georgia")
    f.setPointSize(15)
    f.setBold(bold)
    f.setItalic(italic)
    f.setUnderline(underline)
    f.setStrikeOut(strike)
    p.setFont(f)
    p.setPen(color if color is not None else _fg())
    p.drawText(QRect(0, 0, _SIZE, _SIZE), Qt.AlignCenter, letter)
    p.end()
    return QIcon(px)


def app_icon_pixmap(sz: int) -> QPixmap:
    """One square of the application icon at *sz* px: app_icon.png
    (1024 px), the Kherve family icon kCAD set — a steel-grey presentation
    screen with a pie chart and bars on kSlide's orange, the name in bold
    white beneath. packaging/make_icons.py builds the .ico / .icns from it.
    Should the picture be missing, the older vector mark in ``kmark``."""
    import os
    image = QPixmap(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "app_icon.png"))
    if image.isNull():
        from .kmark import paint
        return paint(sz, "slide")
    return image.scaled(sz, sz, Qt.KeepAspectRatio, Qt.SmoothTransformation)


def app_icon() -> QIcon:
    """Application icon, rendered at several sizes for crisp scaling."""
    icon = QIcon()
    for sz in (16, 24, 32, 48, 64, 128, 256):
        icon.addPixmap(app_icon_pixmap(sz))
    return icon


# ----- text formatting -----

def bold() -> QIcon:       return _glyph_icon("B", bold=True)
def italic() -> QIcon:     return _glyph_icon("I", italic=True)


def _script_icon(sup: bool) -> QIcon:
    """An 'x' with a small raised (super) or lowered (sub) '2'."""
    px, p = _new_canvas()
    p.setPen(_fg())
    fx = QFont("Georgia"); fx.setPixelSize(14)
    p.setFont(fx)
    p.drawText(QRect(2, 2, 14, 20), Qt.AlignVCenter | Qt.AlignLeft, "x")
    fs = QFont("Georgia"); fs.setPixelSize(9); fs.setBold(True)
    p.setFont(fs)
    y = 1 if sup else 9
    p.drawText(QRect(13, y, 10, 14), Qt.AlignTop | Qt.AlignLeft, "2")
    p.end()
    return QIcon(px)


def superscript() -> QIcon:  return _script_icon(True)
def subscript() -> QIcon:    return _script_icon(False)
def underline() -> QIcon:  return _glyph_icon("U", underline=True)
def strike() -> QIcon:     return _glyph_icon("S", strike=True)
def code() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), _LINE_W, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(9, 6), QPointF(4, 12), QPointF(9, 18)])
    p.drawPolyline([QPointF(15, 6), QPointF(20, 12), QPointF(15, 18)])
    p.end()
    return QIcon(px)
def smallcaps() -> QIcon:
    px, p = _new_canvas()
    f1 = QFont("Georgia"); f1.setPointSize(15); f1.setBold(True)
    f2 = QFont("Georgia"); f2.setPointSize(11); f2.setBold(True)
    p.setPen(_fg())
    p.setFont(f1)
    p.drawText(QRect(2, 0, 12, _SIZE), Qt.AlignCenter, "A")
    p.setFont(f2)
    p.drawText(QRect(12, 0, 12, _SIZE), Qt.AlignCenter, "A")
    p.end()
    return QIcon(px)
def superscript() -> QIcon:
    px, p = _new_canvas()
    p.setPen(_fg())
    f1 = QFont("Georgia"); f1.setPointSize(13); f1.setBold(True)
    p.setFont(f1)
    p.drawText(QRect(0, 4, 16, 20), Qt.AlignCenter, "X")
    f2 = QFont("Georgia"); f2.setPointSize(10); f2.setBold(True)
    p.setFont(f2)
    p.drawText(QRect(12, 0, 12, 12), Qt.AlignLeft | Qt.AlignTop, "2")
    p.end()
    return QIcon(px)


def subscript() -> QIcon:
    px, p = _new_canvas()
    p.setPen(_fg())
    f1 = QFont("Georgia"); f1.setPointSize(13); f1.setBold(True)
    p.setFont(f1)
    p.drawText(QRect(0, 0, 16, 20), Qt.AlignCenter, "X")
    f2 = QFont("Georgia"); f2.setPointSize(10); f2.setBold(True)
    p.setFont(f2)
    p.drawText(QRect(12, 12, 12, 12), Qt.AlignLeft | Qt.AlignTop, "2")
    p.end()
    return QIcon(px)


# ----- headings -----

def heading(level: int) -> QIcon:
    px, p = _new_canvas()
    f = QFont("Georgia"); f.setBold(True)
    f.setPointSize({1: 14, 2: 13, 3: 12, 4: 11, 5: 10}.get(level, 12))
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(0, 0, _SIZE, _SIZE), Qt.AlignCenter, f"H{level}")
    p.end()
    return QIcon(px)


# ----- math -----

def math_inline() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math"); f.setPointSize(15); f.setItalic(True)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRect(0, 0, _SIZE, _SIZE), Qt.AlignCenter, "ƒx")
    p.end()
    return QIcon(px)


def math_block() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math"); f.setPointSize(13); f.setItalic(True)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRect(0, 0, _SIZE, _SIZE), Qt.AlignCenter, "Σxᵢ")
    p.end()
    return QIcon(px)


# ----- structure -----

def bullet_list() -> QIcon:
    px, p = _new_canvas()
    p.setBrush(QBrush(_fg())); p.setPen(Qt.NoPen)
    for y in (6, 12, 18):
        p.drawEllipse(QRect(4, y - 2, 4, 4))
    p.setPen(QPen(_fg(), _LINE_W, Qt.SolidLine, Qt.RoundCap))
    for y in (6, 12, 18):
        p.drawLine(11, y, 21, y)
    p.end()
    return QIcon(px)


def numbered_list() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Arial"); f.setPointSize(7); f.setBold(True)
    p.setFont(f); p.setPen(_fg())
    for i, y in enumerate((6, 12, 18), start=1):
        p.drawText(QRect(2, y - 6, 8, 12), Qt.AlignCenter, f"{i}.")
    p.setPen(QPen(_fg(), _LINE_W, Qt.SolidLine, Qt.RoundCap))
    for y in (6, 12, 18):
        p.drawLine(11, y, 21, y)
    p.end()
    return QIcon(px)


def link() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_accent(), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawArc(3, 8, 10, 10, 90 * 16, 180 * 16)
    p.drawArc(11, 6, 10, 10, -90 * 16, 180 * 16)
    p.drawLine(9, 12, 15, 12)
    p.end()
    return QIcon(px)


def footnote() -> QIcon:
    px, p = _new_canvas()
    f1 = QFont("Georgia"); f1.setPointSize(14)
    f2 = QFont("Georgia"); f2.setPointSize(9); f2.setBold(True)
    p.setPen(_fg())
    p.setFont(f1); p.drawText(QRect(0, 4, 14, _SIZE), Qt.AlignLeft | Qt.AlignVCenter, "T")
    p.setFont(f2); p.drawText(QRect(12, 0, 10, _SIZE), Qt.AlignLeft | Qt.AlignTop, "1")
    p.end()
    return QIcon(px)


def citation() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Arial"); f.setPointSize(11); f.setBold(True)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(0, 0, _SIZE, _SIZE), Qt.AlignCenter, "[1]")
    p.end()
    return QIcon(px)


def cross_ref() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_accent2(), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(5, 14, 19, 14)
    p.drawPolyline([QPointF(15, 10), QPointF(19, 14), QPointF(15, 18)])
    f = QFont("Georgia"); f.setPointSize(8); f.setBold(True)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(0, 0, _SIZE, 10), Qt.AlignCenter, "ref")
    p.end()
    return QIcon(px)


def figure() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.6))
    p.setBrush(QBrush(QColor("#3a3a3a") if _dark else QColor("#f4f4f4")))
    p.drawRect(3, 5, 18, 14)
    p.setBrush(QBrush(_accent2())); p.setPen(Qt.NoPen)
    p.drawEllipse(QRect(15, 8, 4, 4))
    p.setBrush(QBrush(_accent())); p.setPen(Qt.NoPen)
    p.drawPolygon([QPointF(4, 18), QPointF(10, 11), QPointF(14, 15), QPointF(20, 18)])
    p.end()
    return QIcon(px)


def table() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.4))
    p.setBrush(Qt.NoBrush)
    rect = QRect(3, 5, 18, 14)
    p.drawRect(rect)
    p.drawLine(3, 10, 21, 10)
    p.drawLine(3, 14, 21, 14)
    p.drawLine(9, 5, 9, 19)
    p.drawLine(15, 5, 15, 19)
    header_bg = QColor("#2a3a5a") if _dark else QColor("#e8efff")
    p.setBrush(QBrush(header_bg)); p.setPen(Qt.NoPen)
    p.drawRect(QRect(4, 6, 16, 3))
    p.end()
    return QIcon(px)


def drawing() -> QIcon:
    """Pencil over a small wavy line — "freehand drawing"."""
    px, p = _new_canvas()
    # Wavy line below to suggest a sketch.
    p.setPen(QPen(_accent(), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    path = QPainterPath()
    path.moveTo(3, 18)
    path.cubicTo(QPointF(7, 14), QPointF(11, 22), QPointF(15, 18))
    path.cubicTo(QPointF(18, 16), QPointF(20, 20), QPointF(22, 18))
    p.drawPath(path)
    # Pencil — angled rectangle + triangular tip.
    p.setPen(QPen(_fg(), 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(QBrush(_accent2()))
    pencil = QPolygonF([
        QPointF(15, 3), QPointF(19, 7), QPointF(9, 17),
        QPointF(5, 13),
    ])
    p.drawPolygon(pencil)
    # Pencil tip
    p.setBrush(QBrush(_fg()))
    p.drawPolygon(QPolygonF([
        QPointF(5, 13), QPointF(9, 17), QPointF(4, 18),
    ]))
    p.end()
    return QIcon(px)


# ----- file ops + history -----

def file_new() -> QIcon:
    px, p = _new_canvas()
    page_bg = QColor("#2d2d2d") if _dark else Qt.white
    p.setPen(QPen(_fg(), 1.6)); p.setBrush(QBrush(page_bg))
    p.drawPolygon([QPointF(5, 3), QPointF(15, 3), QPointF(19, 7),
                   QPointF(19, 21), QPointF(5, 21)])
    p.drawPolyline([QPointF(15, 3), QPointF(15, 7), QPointF(19, 7)])
    p.setPen(QPen(_accent(), 2)); p.drawLine(12, 11, 12, 17); p.drawLine(9, 14, 15, 14)
    p.end()
    return QIcon(px)


def project_open() -> QIcon:
    """Folder with stacked pages — represents a multi-chapter project."""
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(_fg(), 1.4)
    p.setPen(pen)
    # Back page
    p.setBrush(QBrush(QColor("#c8daf0") if not _dark else QColor("#3a4a60")))
    p.drawRect(QRect(7, 4, 13, 16))
    # Front page
    p.setBrush(QBrush(QColor("#e8f0fe") if not _dark else QColor("#4a5a70")))
    p.drawRect(QRect(4, 6, 13, 16))
    # Lines on front page
    p.setPen(QPen(_fg(), 0.8))
    for y in (10, 13, 16, 19):
        p.drawLine(6, y, 15, y)
    p.end()
    return QIcon(px)


def file_open() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.6)); p.setBrush(QBrush(QColor("#ffd073")))
    p.drawPolygon([QPointF(3, 8), QPointF(9, 8), QPointF(11, 6),
                   QPointF(20, 6), QPointF(20, 19), QPointF(3, 19)])
    p.end()
    return QIcon(px)


def file_save() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.6)); p.setBrush(QBrush(_accent()))
    p.drawPolygon([QPointF(4, 4), QPointF(17, 4), QPointF(20, 7),
                   QPointF(20, 20), QPointF(4, 20)])
    p.setBrush(QBrush(Qt.white)); p.setPen(Qt.NoPen)
    p.drawRect(QRect(7, 4, 8, 5))
    p.drawRect(QRect(7, 13, 10, 7))
    p.end()
    return QIcon(px)


def _turn_arrow(mirror: bool) -> QIcon:
    """The classic undo arrow, ↶: an arc over the top that comes down on
    the left into an arrowhead (mirrored for redo, ↷). kSlide draws
    it arching upward; KherveTeX's hooks downward (intentional
    divergence)."""
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    if mirror:
        p.translate(24, 0)
        p.scale(-1, 1)
    p.setPen(QPen(_fg(), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    path = QPainterPath()
    path.moveTo(19, 18)
    path.cubicTo(20, 9, 13, 5.5, 7.5, 9.5)
    p.drawPath(path)
    p.setBrush(QBrush(_fg())); p.setPen(Qt.NoPen)
    p.drawPolygon([QPointF(3.5, 14.5), QPointF(4.5, 6.5), QPointF(11, 11.5)])
    p.end()
    return QIcon(px)


def undo() -> QIcon:
    return _turn_arrow(False)


def redo() -> QIcon:
    return _turn_arrow(True)


def export_pdf() -> QIcon:
    px, p = _new_canvas()
    page_bg = QColor("#2d2d2d") if _dark else Qt.white
    p.setPen(QPen(_fg(), 1.6)); p.setBrush(QBrush(page_bg))
    p.drawPolygon([QPointF(5, 3), QPointF(15, 3), QPointF(19, 7),
                   QPointF(19, 21), QPointF(5, 21)])
    f = QFont("Arial"); f.setPointSize(7); f.setBold(True)
    p.setFont(f); p.setPen(QColor("#ff5555") if _dark else QColor("#c00"))
    p.drawText(QRect(5, 10, 14, 10), Qt.AlignCenter, "PDF")
    p.end()
    return QIcon(px)


def history() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2, Qt.SolidLine, Qt.RoundCap)); p.setBrush(Qt.NoBrush)
    p.drawEllipse(QRect(4, 4, 16, 16))
    p.drawLine(12, 8, 12, 12)
    p.drawLine(12, 12, 16, 14)
    p.end()
    return QIcon(px)


def commit() -> QIcon:
    px, p = _new_canvas()
    dot_bg = QColor("#2d2d2d") if _dark else Qt.white
    p.setPen(QPen(_fg(), 2)); p.setBrush(QBrush(dot_bg))
    p.drawLine(12, 3, 12, 8); p.drawLine(12, 16, 12, 21)
    p.drawEllipse(QRect(7, 8, 10, 10))
    p.end()
    return QIcon(px)


def branch() -> QIcon:
    """Git branch icon — a forking line with two dots."""
    px, p = _new_canvas()
    col = _accent()
    p.setPen(QPen(col, 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    # Main trunk
    p.drawLine(8, 4, 8, 20)
    # Fork line
    p.drawLine(8, 12, 16, 6)
    # Dots
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(col))
    p.drawEllipse(QRect(5, 17, 6, 6))  # trunk tip
    p.drawEllipse(QRect(13, 3, 6, 6))  # fork tip
    p.end()
    return QIcon(px)


def spell_check() -> QIcon:
    """ABC with a red wavy underline — the universal "spell check"
    toolbar glyph. Renders cleanly at 24×24 in both light and dark
    themes; the underline is the same red the highlighter uses."""
    px, p = _new_canvas()
    f = QFont("Arial"); f.setPointSize(11); f.setBold(True)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(0, 0, _SIZE, 18), Qt.AlignCenter, "ABC")
    # Wavy red underline: a three-bump zigzag, hand-drawn so it
    # reads as the same squiggle Qt's SpellCheckUnderline produces.
    p.setPen(QPen(QColor("#d8000c"), 1.4, Qt.SolidLine, Qt.RoundCap,
                  Qt.RoundJoin))
    y_top = 18
    y_bot = 21
    xs = [4, 7, 10, 13, 16, 19]
    pts: list[QPointF] = []
    for i, x in enumerate(xs):
        pts.append(QPointF(x, y_bot if i % 2 == 0 else y_top))
    p.drawPolyline(pts)
    p.end()
    return QIcon(px)


def page_break() -> QIcon:
    px, p = _new_canvas()
    page_bg = QColor("#2d2d2d") if _dark else Qt.white
    p.setPen(QPen(_fg(), 1.6)); p.setBrush(QBrush(page_bg))
    p.drawRect(QRect(4, 3, 16, 7))
    p.drawRect(QRect(4, 14, 16, 7))
    p.setPen(QPen(_accent(), 2, Qt.DashLine))
    p.drawLine(2, 12, 22, 12)
    p.end()
    return QIcon(px)


def horizontal_rule() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.5, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(3, 12, 21, 12)
    p.end()
    return QIcon(px)


# ----- alignment -----

def _alignment_icon(lines: list[tuple[int, int, int]]) -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.0, Qt.SolidLine, Qt.RoundCap))
    for y, x1, x2 in lines:
        p.drawLine(x1, y, x2, y)
    p.end()
    return QIcon(px)


def align_left() -> QIcon:
    return _alignment_icon([(6, 3, 21), (11, 3, 16), (16, 3, 19), (21, 3, 14)])


def align_center() -> QIcon:
    return _alignment_icon([(6, 3, 21), (11, 7, 17), (16, 5, 19), (21, 6, 18)])


def align_right() -> QIcon:
    return _alignment_icon([(6, 3, 21), (11, 8, 21), (16, 5, 21), (21, 10, 21)])


def align_justify() -> QIcon:
    return _alignment_icon([(6, 3, 21), (11, 3, 21), (16, 3, 21), (21, 3, 21)])


def _columns_icon(n: int) -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    outer = QRect(3, 3, 18, 18)
    p.drawRect(outer)
    if n >= 2:
        col_w = outer.width() / n
        p.setPen(QPen(_accent(), 1.4, Qt.SolidLine, Qt.RoundCap))
        for c in range(n):
            x0 = outer.left() + int(col_w * c) + 2
            x1 = outer.left() + int(col_w * (c + 1)) - 2
            for dy in (7, 11, 15, 19):
                p.drawLine(x0, dy - 1, x1, dy - 1)
        p.setPen(QPen(_fg(), 1.2, Qt.DashLine))
        for c in range(1, n):
            x = outer.left() + int(col_w * c)
            p.drawLine(x, outer.top() + 2, x, outer.bottom() - 2)
    else:
        p.setPen(QPen(_accent(), 1.4, Qt.SolidLine, Qt.RoundCap))
        for dy in (7, 11, 15, 19):
            p.drawLine(outer.left() + 2, dy - 1, outer.right() - 2, dy - 1)
    p.end()
    return QIcon(px)


def one_column() -> QIcon:   return _columns_icon(1)
def two_columns() -> QIcon:  return _columns_icon(2)
def three_columns() -> QIcon: return _columns_icon(3)


def zoom_in() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.drawEllipse(QRect(4, 4, 12, 12))
    p.drawLine(15, 15, 20, 20)
    p.drawLine(7, 10, 13, 10); p.drawLine(10, 7, 10, 13)
    p.end()
    return QIcon(px)


def symbol() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math")
    f.setPointSize(17); f.setItalic(True)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRect(0, 0, _SIZE, _SIZE), Qt.AlignCenter, "\u03b1")
    p.end()
    return QIcon(px)


def equation_builder() -> QIcon:
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setPen(QPen(_accent(), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(4, 5, 4, 19); p.drawLine(4, 5, 6, 5); p.drawLine(4, 19, 6, 19)
    p.drawLine(20, 5, 20, 19); p.drawLine(20, 5, 18, 5); p.drawLine(20, 19, 18, 19)
    f = QFont("Cambria Math"); f.setPointSize(8); f.setItalic(True)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(6, 3, 12, 10), Qt.AlignCenter, "x")
    p.drawText(QRect(6, 13, 12, 10), Qt.AlignCenter, "y")
    p.setPen(QPen(_fg(), 1.4)); p.drawLine(7, 12, 17, 12)
    p.end()
    return QIcon(px)


def flowchart_builder() -> QIcon:
    """A tiny flowchart: a rounded start box, an arrow, a decision diamond,
    an arrow, a process box — the flowchart builder (kSlide)."""
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    line = QPen(_fg(), 1.3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(line)
    p.setBrush(QBrush(_accent()))
    p.drawRoundedRect(QRectF(7, 1.5, 10, 4.5), 2.2, 2.2)
    p.drawLine(QPointF(12, 6), QPointF(12, 8))
    p.setBrush(Qt.NoBrush)
    p.drawPolygon(QPolygonF([QPointF(12, 8), QPointF(17, 11.5),
                             QPointF(12, 15), QPointF(7, 11.5)]))
    p.drawLine(QPointF(12, 15), QPointF(12, 17.5))
    p.drawLine(QPointF(17, 11.5), QPointF(21, 11.5))
    p.drawLine(QPointF(21, 11.5), QPointF(21, 19.5))
    p.setBrush(QBrush(_accent2()))
    p.drawRect(QRectF(7, 17.5, 10, 4.5))
    p.setBrush(QBrush(_fg()))
    p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([QPointF(12, 17.5), QPointF(10.6, 15.9),
                             QPointF(13.4, 15.9)]))
    p.end()
    return QIcon(px)


def zoom_out() -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.drawEllipse(QRect(4, 4, 12, 12))
    p.drawLine(15, 15, 20, 20)
    p.drawLine(7, 10, 13, 10)
    p.end()
    return QIcon(px)


def fit_width() -> QIcon:
    """Double-headed horizontal arrow between two vertical bars."""
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(_fg(), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)
    p.setPen(pen)
    # Left bar
    p.drawLine(4, 5, 4, 19)
    # Right bar
    p.drawLine(20, 5, 20, 19)
    # Horizontal arrow shaft
    p.drawLine(6, 12, 18, 12)
    # Left arrowhead
    p.drawLine(6, 12, 9, 9); p.drawLine(6, 12, 9, 15)
    # Right arrowhead
    p.drawLine(18, 12, 15, 9); p.drawLine(18, 12, 15, 15)
    p.end()
    return QIcon(px)


# ---- equation builder category icons ----

def eq_fractions() -> QIcon:
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    f = QFont("Cambria Math"); f.setPointSize(7); f.setItalic(True)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(4, 2, 16, 10), Qt.AlignCenter, "a+b")
    p.setPen(QPen(_fg(), 1.4)); p.drawLine(5, 12, 19, 12)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(4, 12, 16, 10), Qt.AlignCenter, "c")
    p.end()
    return QIcon(px)


def eq_sums() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math"); f.setPointSize(16)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRect(0, 0, _SIZE, _SIZE), Qt.AlignCenter, "\u03a3")
    p.end()
    return QIcon(px)


def eq_integrals() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math"); f.setPointSize(18)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRect(0, -1, _SIZE, _SIZE), Qt.AlignCenter, "\u222b")
    p.end()
    return QIcon(px)


def eq_scripts() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math"); f.setPointSize(12); f.setItalic(True)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(2, 4, 14, 16), Qt.AlignCenter, "x")
    f2 = QFont("Cambria Math"); f2.setPointSize(7); f2.setItalic(True)
    p.setFont(f2); p.setPen(_accent())
    p.drawText(QRect(13, 2, 10, 10), Qt.AlignLeft | Qt.AlignTop, "2")
    p.drawText(QRect(13, 12, 10, 10), Qt.AlignLeft | Qt.AlignTop, "i")
    p.end()
    return QIcon(px)


def eq_derivatives() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math"); f.setPointSize(8); f.setItalic(True)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(2, 2, 20, 10), Qt.AlignCenter, "dy")
    p.setPen(QPen(_fg(), 1.2)); p.drawLine(5, 12, 19, 12)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(2, 12, 20, 10), Qt.AlignCenter, "dx")
    p.end()
    return QIcon(px)


def eq_greek() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math"); f.setPointSize(11); f.setItalic(True)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRect(-2, 0, _SIZE, _SIZE), Qt.AlignCenter, "\u03b1\u03b2")
    p.end()
    return QIcon(px)


def eq_vectors() -> QIcon:
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    # Arrow over x
    p.setPen(QPen(_accent(), 1.4, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(6, 7, 18, 7)
    p.drawLine(15, 4, 18, 7); p.drawLine(15, 10, 18, 7)
    f = QFont("Cambria Math"); f.setPointSize(11); f.setItalic(True)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(0, 6, _SIZE, 16), Qt.AlignCenter, "x")
    p.end()
    return QIcon(px)


def eq_brackets() -> QIcon:
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    pen = QPen(_accent(), 1.6, Qt.SolidLine, Qt.RoundCap)
    p.setPen(pen)
    # Left parenthesis arc
    p.drawArc(4, 3, 8, 18, 110 * 16, 140 * 16)
    # Right parenthesis arc
    p.drawArc(12, 3, 8, 18, -70 * 16, 140 * 16)
    p.end()
    return QIcon(px)


def eq_relations() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math"); f.setPointSize(12)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRect(0, 0, _SIZE, _SIZE), Qt.AlignCenter, "\u2264\u2265")
    p.end()
    return QIcon(px)


def eq_functions() -> QIcon:
    px, p = _new_canvas()
    f = QFont("Cambria Math"); f.setPointSize(10)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRect(0, 0, _SIZE, _SIZE), Qt.AlignCenter, "sin")
    p.end()
    return QIcon(px)


def eq_environments() -> QIcon:
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    # Left brace
    p.setPen(QPen(_accent(), 1.6, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(8, 4, 6, 4); p.drawLine(6, 4, 6, 10)
    p.drawLine(6, 10, 4, 12); p.drawLine(4, 12, 6, 14)
    p.drawLine(6, 14, 6, 20); p.drawLine(6, 20, 8, 20)
    # Lines representing equation rows
    p.setPen(QPen(_fg(), 1.2, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(10, 8, 20, 8)
    p.drawLine(10, 12, 18, 12)
    p.drawLine(10, 16, 20, 16)
    p.end()
    return QIcon(px)


# ----- review -----

def highlight(color: str = "#FFFF00") -> QIcon:
    """Marker pen icon filled with the given highlight colour."""
    px, p = _new_canvas()
    # Marker pen body (tilted rectangle)
    pen_path = QPainterPath()
    pen_path.moveTo(6, 18)
    pen_path.lineTo(10, 4)
    pen_path.lineTo(18, 6)
    pen_path.lineTo(14, 20)
    pen_path.closeSubpath()
    p.setBrush(QBrush(QColor(color)))
    p.setPen(QPen(_fg(), 1.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPath(pen_path)
    # Tip
    p.setPen(QPen(_fg(), 1.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(QPointF(6, 18), QPointF(4, 22))
    p.end()
    return QIcon(px)


def comment() -> QIcon:
    """Speech bubble icon for reviewer comments."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(QBrush(QColor("#e0ecff") if not _dark else QColor("#2a4060")))
    # Bubble body
    bubble = QPainterPath()
    bubble.addRoundedRect(QRectF(2, 3, 20, 14), 3, 3)
    p.drawPath(bubble)
    # Tail
    tail = QPolygonF([QPointF(6, 17), QPointF(10, 17), QPointF(5, 22)])
    p.drawPolygon(tail)
    # Lines inside bubble
    p.setPen(QPen(_fg(), 1.0, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(6, 8, 18, 8)
    p.drawLine(6, 12, 15, 12)
    p.end()
    return QIcon(px)


def accept_change() -> QIcon:
    """Green checkmark for accepting a comment/change."""
    px, p = _new_canvas()
    p.setPen(QPen(QColor("#2e7d32"), 2.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(5, 13), QPointF(10, 18), QPointF(19, 6)])
    p.end()
    return QIcon(px)


def reject_change() -> QIcon:
    """Red X for rejecting a comment/change."""
    px, p = _new_canvas()
    p.setPen(QPen(QColor("#c62828"), 2.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(QPointF(6, 6), QPointF(18, 18))
    p.drawLine(QPointF(18, 6), QPointF(6, 18))
    p.end()
    return QIcon(px)


def prev_comment() -> QIcon:
    """Left arrow for navigating to previous comment."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(14, 6), QPointF(7, 12), QPointF(14, 18)])
    p.drawLine(QPointF(7, 12), QPointF(20, 12))
    p.end()
    return QIcon(px)


def next_comment() -> QIcon:
    """Right arrow for navigating to next comment."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(10, 6), QPointF(17, 12), QPointF(10, 18)])
    p.drawLine(QPointF(4, 12), QPointF(17, 12))
    p.end()
    return QIcon(px)


# ----- compile / auto-compile -----

def compile_pdf() -> QIcon:
    """Play-triangle over a small PDF page — "compile now" button."""
    px, p = _new_canvas()
    page_bg = QColor("#2d2d2d") if _dark else Qt.white
    p.setPen(QPen(_fg(), 1.2)); p.setBrush(QBrush(page_bg))
    p.drawPolygon([QPointF(3, 2), QPointF(13, 2), QPointF(16, 5),
                   QPointF(16, 18), QPointF(3, 18)])
    green = QColor("#5fba7d") if _dark else QColor("#2a8c4a")
    p.setPen(Qt.NoPen); p.setBrush(QBrush(green))
    p.drawPolygon([QPointF(13, 8), QPointF(13, 20), QPointF(22, 14)])
    p.end()
    return QIcon(px)


def auto_compile_on() -> QIcon:
    """Circular arrow (sync) — auto-compile is ON."""
    px, p = _new_canvas()
    green = QColor("#5fba7d") if _dark else QColor("#2a8c4a")
    p.setPen(QPen(green, 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    path = QPainterPath()
    path.arcMoveTo(QRectF(4, 4, 16, 16), 60)
    path.arcTo(QRectF(4, 4, 16, 16), 60, -300)
    p.drawPath(path)
    tip = path.currentPosition()
    p.setPen(Qt.NoPen); p.setBrush(QBrush(green))
    p.drawPolygon([QPointF(tip.x() - 4, tip.y() - 1),
                   QPointF(tip.x() + 1, tip.y() - 5),
                   QPointF(tip.x() + 1, tip.y() + 3)])
    p.end()
    return QIcon(px)


def play() -> QIcon:
    """Green play triangle — force / compile now."""
    px, p = _new_canvas()
    green = QColor("#5fba7d") if _dark else QColor("#2a8c4a")
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(green))
    p.drawPolygon([QPointF(6, 4), QPointF(6, 20), QPointF(20, 12)])
    p.end()
    return QIcon(px)


def grid() -> QIcon:
    """A small 3x3 grid — snap-to-grid toggle."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.3, Qt.SolidLine, Qt.RoundCap))
    p.setBrush(Qt.NoBrush)
    p.drawRect(4, 4, 15, 15)
    for i in (1, 2):
        v = 4 + i * 5
        p.drawLine(QPointF(v, 4), QPointF(v, 19))
        p.drawLine(QPointF(4, v), QPointF(19, v))
    p.end()
    return QIcon(px)


def refresh() -> QIcon:
    """Green circular arrow — refresh / compile now."""
    px, p = _new_canvas()
    green = QColor("#5fba7d") if _dark else QColor("#2a8c4a")
    p.setPen(QPen(green, 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    path = QPainterPath()
    path.arcMoveTo(QRectF(4, 4, 16, 16), 60)
    path.arcTo(QRectF(4, 4, 16, 16), 60, -300)
    p.drawPath(path)
    tip = path.currentPosition()
    p.setPen(Qt.NoPen); p.setBrush(QBrush(green))
    p.drawPolygon([QPointF(tip.x() - 4, tip.y() - 1),
                   QPointF(tip.x() + 1, tip.y() - 5),
                   QPointF(tip.x() + 1, tip.y() + 3)])
    p.end()
    return QIcon(px)


def auto_compile_off() -> QIcon:
    """Circular arrow (sync) with a diagonal strike — auto-compile is OFF."""
    px, p = _new_canvas()
    grey = QColor("#888") if _dark else QColor("#999")
    p.setPen(QPen(grey, 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    path = QPainterPath()
    path.arcMoveTo(QRectF(4, 4, 16, 16), 60)
    path.arcTo(QRectF(4, 4, 16, 16), 60, -300)
    p.drawPath(path)
    tip = path.currentPosition()
    p.setPen(Qt.NoPen); p.setBrush(QBrush(grey))
    p.drawPolygon([QPointF(tip.x() - 4, tip.y() - 1),
                   QPointF(tip.x() + 1, tip.y() - 5),
                   QPointF(tip.x() + 1, tip.y() + 3)])
    red = QColor("#ff5555") if _dark else QColor("#c00")
    p.setPen(QPen(red, 2.4, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(5, 5), QPointF(19, 19))
    p.end()
    return QIcon(px)


def compile_no_images() -> QIcon:
    """Page with a crossed-out image icon — compile without images."""
    px, p = _new_canvas()
    page_bg = QColor("#2d2d2d") if _dark else Qt.white
    p.setPen(QPen(_fg(), 1.2)); p.setBrush(QBrush(page_bg))
    p.drawPolygon([QPointF(3, 2), QPointF(13, 2), QPointF(16, 5),
                   QPointF(16, 18), QPointF(3, 18)])
    # Small "mountain + sun" image icon on the page
    grey = QColor("#999") if _dark else QColor("#888")
    p.setPen(QPen(grey, 1.0)); p.setBrush(Qt.NoBrush)
    p.drawRect(5, 7, 8, 6)
    # Diagonal cross-out
    red = QColor("#ff5555") if _dark else QColor("#c00")
    p.setPen(QPen(red, 2.0, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(4, 6), QPointF(14, 14))
    p.end()
    return QIcon(px)


def compile_range() -> QIcon:
    """Page with two horizontal bracket lines — compile-range toggle."""
    px, p = _new_canvas()
    page_bg = QColor("#2d2d2d") if _dark else Qt.white
    p.setPen(QPen(_fg(), 1.2)); p.setBrush(QBrush(page_bg))
    p.drawPolygon([QPointF(3, 2), QPointF(13, 2), QPointF(16, 5),
                   QPointF(16, 18), QPointF(3, 18)])
    green = QColor("#5fba7d") if _dark else QColor("#2a8c4a")
    p.setPen(QPen(green, 1.8, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(5, 8), QPointF(14, 8))
    red = QColor("#ff5555") if _dark else QColor("#c00")
    p.setPen(QPen(red, 1.8, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(5, 14), QPointF(14, 14))
    p.end()
    return QIcon(px)


# ----- kherveSlide: slide-designer icons -----

def slide_add() -> QIcon:
    """Slide rectangle with a plus — add a new slide."""
    px, p = _new_canvas()
    page_bg = QColor("#2d2d2d") if _dark else Qt.white
    p.setPen(QPen(_fg(), 1.6)); p.setBrush(QBrush(page_bg))
    p.drawRect(3, 6, 18, 12)
    p.setPen(QPen(_accent(), 2))
    p.drawLine(12, 9, 12, 15); p.drawLine(9, 12, 15, 12)
    p.end()
    return QIcon(px)


def text_box() -> QIcon:
    """Dashed box with a serif "T" — add a text box."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.2, Qt.DashLine)); p.setBrush(Qt.NoBrush)
    p.drawRect(3, 4, 18, 16)
    f = QFont("Georgia"); f.setPointSize(12); f.setBold(True)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRect(3, 4, 18, 16), Qt.AlignCenter, "T")
    p.end()
    return QIcon(px)


def image_box() -> QIcon:
    """Picture frame with hill + sun — add an image box."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.6))
    p.setBrush(QBrush(QColor("#3a3a3a") if _dark else QColor("#f4f4f4")))
    p.drawRect(3, 5, 18, 14)
    p.setBrush(QBrush(_accent2())); p.setPen(Qt.NoPen)
    p.drawEllipse(QRect(15, 8, 4, 4))
    p.setBrush(QBrush(_accent()))
    p.drawPolygon([QPointF(4, 18), QPointF(10, 11), QPointF(14, 15),
                   QPointF(20, 18)])
    p.end()
    return QIcon(px)


def video_box() -> QIcon:
    """Film frame with a play triangle — add a video box."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.6))
    p.setBrush(QBrush(QColor("#3a3a3a") if _dark else QColor("#f4f4f4")))
    p.drawRect(3, 5, 18, 14)
    # Sprocket holes down the left/right edges make it read as film.
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(_fg()))
    for y in (7, 11, 15):
        p.drawRect(QRect(4, y, 2, 2))
        p.drawRect(QRect(18, y, 2, 2))
    p.setBrush(QBrush(_accent()))
    p.drawPolygon([QPointF(10, 8.5), QPointF(10, 15.5), QPointF(16, 12)])
    p.end()
    return QIcon(px)


def _stack_icon(front: bool) -> QIcon:
    """Two overlapping squares; the highlighted one is the moved layer."""
    px, p = _new_canvas()
    back = QColor("#555") if _dark else QColor("#bbb")
    p.setPen(QPen(_fg(), 1.2))
    if front:
        p.setBrush(QBrush(back)); p.drawRect(6, 6, 10, 10)
        p.setBrush(QBrush(_accent())); p.drawRect(10, 10, 10, 10)
    else:
        p.setBrush(QBrush(_accent())); p.drawRect(4, 4, 10, 10)
        p.setBrush(QBrush(back)); p.drawRect(8, 8, 10, 10)
    p.end()
    return QIcon(px)


def raise_box() -> QIcon:   return _stack_icon(front=True)
def lower_box() -> QIcon:   return _stack_icon(front=False)


def _stack_extreme_icon(front: bool) -> QIcon:
    """Like _stack_icon but with a double chevron meaning 'all the way'."""
    px, p = _new_canvas()
    back = QColor("#555") if _dark else QColor("#bbb")
    p.setPen(QPen(_fg(), 1.2))
    if front:
        p.setBrush(QBrush(back)); p.drawRect(5, 7, 9, 9)
        p.setBrush(QBrush(_accent())); p.drawRect(9, 11, 9, 9)
    else:
        p.setBrush(QBrush(_accent())); p.drawRect(5, 4, 9, 9)
        p.setBrush(QBrush(back)); p.drawRect(9, 8, 9, 9)
    p.setPen(QPen(_accent2(), 1.8))
    p.setBrush(Qt.NoBrush)
    if front:                       # chevrons pointing up
        for dy in (0, 4):
            p.drawPolyline([QPointF(15, 8 + dy), QPointF(18, 5 + dy),
                            QPointF(21, 8 + dy)])
    else:                           # chevrons pointing down
        for dy in (0, 4):
            p.drawPolyline([QPointF(15, 14 + dy), QPointF(18, 17 + dy),
                            QPointF(21, 14 + dy)])
    p.end()
    return QIcon(px)


def to_front() -> QIcon:    return _stack_extreme_icon(front=True)
def to_back() -> QIcon:     return _stack_extreme_icon(front=False)


def delete_box() -> QIcon:
    """Trash-can outline — delete the selected object."""
    px, p = _new_canvas()
    red = QColor("#ff5555") if _dark else QColor("#c00")
    p.setPen(QPen(red, 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(5, 7, 19, 7)
    p.drawLine(9, 7, 9, 4); p.drawLine(15, 7, 15, 4)
    p.drawPolyline([QPointF(6, 7), QPointF(7, 20), QPointF(17, 20),
                    QPointF(18, 7)])
    p.drawLine(10, 10, 10, 17); p.drawLine(14, 10, 14, 17)
    p.end()
    return QIcon(px)


def video_trim() -> QIcon:
    """Trim Video: a film strip with its two trim markers."""
    c = _W(); c.rect(2.5, 7, 19, 10, fill=_paper(), r=1)
    c.fillrect(7, 7, 10, 10, _blue())
    c.line(7, 4, 7, 20, color=_blue(), w=2)
    c.line(17, 4, 17, 20, color=_blue(), w=2)
    return c.done()


def video_poster() -> QIcon:
    """Poster Frame: a picture frame with a small play triangle."""
    c = _W(); c.rect(2.5, 4.5, 19, 15, fill=_paper(), r=1.5)
    c.poly([(5, 17), (10, 11), (14, 15), (16, 13), (19, 17)],
           color=_blue(), fill=_blue(), lw=1)
    c.dot(16.5, 8.5, r=1.6, color=_blue())
    return c.done()


def video_start() -> QIcon:
    """Start: a play triangle with a clock hand."""
    c = _W(); c.rect(3, 3, 18, 18, fill=_paper(), r=9)
    c.poly([(10, 8), (16, 12), (10, 16)], color=_blue(), fill=_blue(),
           lw=1)
    return c.done()


def video_loop() -> QIcon:
    """Loop until Stopped: two arrows in a circle."""
    c = _W()
    c.rect(4, 6, 16, 12, r=6)
    c.poly([(15, 3.5), (18.5, 6), (15, 8.5)], color=_blue(), fill=_blue(),
           lw=1)
    c.poly([(9, 15.5), (5.5, 18), (9, 20.5)], color=_blue(), fill=_blue(),
           lw=1)
    return c.done()


def templates_icon() -> QIcon:
    """Grid of small slides — template gallery."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.2))
    p.setBrush(QBrush(_accent()))
    p.drawRect(3, 4, 7, 6)
    p.setBrush(QBrush(QColor("#555") if _dark else QColor("#ccc")))
    p.drawRect(13, 4, 7, 6); p.drawRect(3, 14, 7, 6); p.drawRect(13, 14, 7, 6)
    p.end()
    return QIcon(px)


def slide_remove() -> QIcon:
    """Slide rectangle with a minus — remove the active slide."""
    px, p = _new_canvas()
    page_bg = QColor("#2d2d2d") if _dark else Qt.white
    p.setPen(QPen(_fg(), 1.6)); p.setBrush(QBrush(page_bg))
    p.drawRect(3, 6, 18, 12)
    red = QColor("#ff5555") if _dark else QColor("#c00")
    p.setPen(QPen(red, 2)); p.drawLine(9, 12, 15, 12)
    p.end()
    return QIcon(px)


def move_up() -> QIcon:
    """Upward chevron — move the active slide up."""
    px, p = _new_canvas()
    p.setPen(QPen(_accent(), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(6, 15), QPointF(12, 8), QPointF(18, 15)])
    p.end()
    return QIcon(px)


def move_down() -> QIcon:
    """Downward chevron — move the active slide down."""
    px, p = _new_canvas()
    p.setPen(QPen(_accent(), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(6, 9), QPointF(12, 16), QPointF(18, 9)])
    p.end()
    return QIcon(px)


def prev_slide() -> QIcon:
    """Filled up-triangle — go to the previous slide."""
    px, p = _new_canvas()
    p.setBrush(QBrush(_accent())); p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([QPointF(12, 6), QPointF(19, 17), QPointF(5, 17)]))
    p.end()
    return QIcon(px)


def next_slide() -> QIcon:
    """Filled down-triangle — go to the next slide."""
    px, p = _new_canvas()
    p.setBrush(QBrush(_accent())); p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([QPointF(5, 7), QPointF(19, 7), QPointF(12, 18)]))
    p.end()
    return QIcon(px)


def toggle_navigator() -> QIcon:
    """A panel with a highlighted left column — show / hide the navigator."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.drawRoundedRect(QRectF(4, 5, 16, 14), 2, 2)
    p.setBrush(QBrush(_accent())); p.setPen(Qt.NoPen)
    p.drawRect(QRectF(5, 6, 5, 12))
    p.end()
    return QIcon(px)


def pdf_side_panel() -> QIcon:
    """A window split in two, the right half a red-tagged PDF page — show
    the compiled PDF beside the slide (off = Visual only)."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.drawRoundedRect(QRectF(2.5, 4.5, 19, 15), 2, 2)
    p.drawLine(QPointF(12, 5), QPointF(12, 19))
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(_accent()))
    p.drawRect(QRectF(4.5, 7, 5.5, 3))          # slide title bar (left)
    p.setBrush(QBrush(QColor("#c62828")))
    p.drawRect(QRectF(14, 7, 6, 3.2))            # PDF tag (right)
    p.setBrush(QBrush(_fg()))
    for i in range(3):
        p.drawRect(QRectF(14, 12 + i * 2.4, 6 - (2 if i == 2 else 0), 1.1))
    p.end()
    return QIcon(px)


def line_tool() -> QIcon:
    """A plain diagonal line."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.0, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(4, 20, 20, 4)
    p.end()
    return QIcon(px)


def arrow_tool() -> QIcon:
    """A diagonal line with an arrowhead."""
    px, p = _new_canvas()
    p.setPen(QPen(_accent(), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(4, 20, 17, 7)
    p.setBrush(QBrush(_accent())); p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([QPointF(19, 5), QPointF(11, 7),
                             QPointF(17, 13)]))
    p.end()
    return QIcon(px)


def rect_tool() -> QIcon:
    """A hollow rounded rectangle."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.drawRoundedRect(QRectF(4, 7, 16, 10), 2.5, 2.5)
    p.end()
    return QIcon(px)


def ellipse_tool() -> QIcon:
    """A hollow circle / ellipse."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.0, Qt.SolidLine))
    p.setBrush(Qt.NoBrush)
    p.drawEllipse(QRectF(4, 5, 16, 14))
    p.end()
    return QIcon(px)


def select_cursor() -> QIcon:
    """A mouse-pointer arrow — the Select tool."""
    px, p = _new_canvas()
    p.setBrush(QBrush(_fg())); p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([
        QPointF(6, 4), QPointF(6, 18), QPointF(10, 14), QPointF(13, 20),
        QPointF(15, 19), QPointF(12, 13), QPointF(17, 13)]))
    p.end()
    return QIcon(px)


def pen() -> QIcon:
    """A pen / nib — the freehand Pen tool."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.4, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(6, 18, 14, 10)
    p.setBrush(QBrush(_accent())); p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([QPointF(14, 10), QPointF(18, 6), QPointF(19, 11),
                             QPointF(15, 14)]))
    p.setBrush(QBrush(_fg()))
    p.drawPolygon(QPolygonF([QPointF(5, 19), QPointF(7, 17), QPointF(8, 20)]))
    p.end()
    return QIcon(px)


def text_tool() -> QIcon:
    """A capital T — the Text tool."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.4, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(6, 7, 18, 7)
    p.drawLine(12, 7, 12, 18)
    p.end()
    return QIcon(px)


def eraser() -> QIcon:
    """A tilted eraser block."""
    px, p = _new_canvas()
    p.save()
    p.translate(12, 13); p.rotate(-32)
    p.setPen(QPen(_fg(), 1.4)); p.setBrush(QBrush(QColor("#f4b183")))
    p.drawRoundedRect(QRectF(-7, -4.5, 14, 9), 1.5, 1.5)
    p.drawLine(QPointF(0, -4.5), QPointF(0, 4.5))
    p.restore()
    p.end()
    return QIcon(px)


def clear_all() -> QIcon:
    """A waste-bin — clear the drawing."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.drawLine(5, 8, 19, 8)
    p.drawLine(10, 6, 14, 6)
    p.drawPolyline([QPointF(7, 8), QPointF(8, 19), QPointF(16, 19),
                    QPointF(17, 8)])
    p.drawLine(10, 10, 10, 17)
    p.drawLine(14, 10, 14, 17)
    p.end()
    return QIcon(px)


def grid_icon() -> QIcon:
    """A hash grid — toggle the drawing grid."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.3))
    for i in (8, 12, 16):
        p.drawLine(i, 5, i, 19)
        p.drawLine(5, i, 19, i)
    p.end()
    return QIcon(px)


def snap_icon() -> QIcon:
    """A grid with a highlighted node — toggle snapping."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.1))
    for i in (7, 12, 17):
        p.drawLine(i, 6, i, 18)
        p.drawLine(6, i, 18, i)
    p.setBrush(QBrush(_accent())); p.setPen(Qt.NoPen)
    p.drawEllipse(QPointF(12, 12), 3.0, 3.0)
    p.end()
    return QIcon(px)


def _rotate_icon(cw: bool) -> QIcon:
    """A circular arrow — rotate clockwise or counter-clockwise."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.0, Qt.SolidLine, Qt.RoundCap))
    p.setBrush(Qt.NoBrush)
    # 270° arc leaving a gap at the top where the arrowhead sits.
    p.drawArc(QRectF(5, 5, 14, 14), 120 * 16, 300 * 16)
    p.setBrush(QBrush(_fg())); p.setPen(Qt.NoPen)
    if cw:
        p.drawPolygon(QPolygonF([QPointF(18, 4), QPointF(19, 11),
                                 QPointF(13, 8)]))
    else:
        p.drawPolygon(QPolygonF([QPointF(6, 4), QPointF(5, 11),
                                 QPointF(11, 8)]))
    p.end()
    return QIcon(px)


def rotate_left() -> QIcon:   return _rotate_icon(cw=False)
def rotate_right() -> QIcon:  return _rotate_icon(cw=True)


def crop_reset() -> QIcon:
    """Two overlapping crop corners — reset the crop to the full image."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 2.0, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(8, 3), QPointF(8, 16), QPointF(21, 16)])
    p.drawPolyline([QPointF(3, 8), QPointF(16, 8), QPointF(16, 21)])
    p.end()
    return QIcon(px)


def paste() -> QIcon:
    """Clipboard with a sheet — paste from clipboard."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.6)); p.setBrush(QBrush(_accent()))
    p.drawRoundedRect(QRectF(5, 4, 14, 17), 2, 2)
    p.setBrush(QBrush(_fg() if not _dark else QColor("#222")))
    p.setPen(Qt.NoPen)
    p.drawRoundedRect(QRectF(9, 2.5, 6, 3.5), 1, 1)   # the clip
    p.setBrush(QBrush(QColor("#fff")))
    p.setPen(QPen(QColor("#bbb"), 1))
    p.drawRect(QRectF(8, 9, 8, 9))                    # sheet
    p.end()
    return QIcon(px)


def remove_bg() -> QIcon:
    """A checkerboard (transparency) with a wand — make background clear."""
    px, p = _new_canvas()
    p.setPen(Qt.NoPen)
    light = QColor("#888") if _dark else QColor("#ccc")
    p.setBrush(QBrush(light))
    for r in range(3):
        for c in range(3):
            if (r + c) % 2 == 0:
                p.drawRect(4 + c * 5, 4 + r * 5, 5, 5)
    p.setPen(QPen(_accent2(), 2.2, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(11, 18, 20, 9)                         # wand
    p.setBrush(QBrush(_accent2())); p.setPen(Qt.NoPen)
    p.drawEllipse(QRectF(18, 6, 5, 5))                # wand tip
    p.end()
    return QIcon(px)


# ----- drawing dialog (paint tools) -----
# Drawn on a 24-unit grid but rendered at 2x so the larger palette buttons
# stay crisp on hi-DPI screens.

def _paint_canvas() -> tuple[QPixmap, QPainter]:
    px = QPixmap(_SIZE * 2, _SIZE * 2)
    px.fill(Qt.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.setRenderHint(QPainter.TextAntialiasing, True)
    p.scale(2, 2)
    return px, p


def _pen(color, w=1.6) -> QPen:
    return QPen(color, w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)


def _fill_soft() -> QColor:
    c = QColor(_accent())
    c.setAlpha(60)
    return c


def _pt_pointer(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(QBrush(_fg()))
    p.drawPolygon(QPolygonF([QPointF(6, 3), QPointF(6, 19), QPointF(10, 15),
                             QPointF(13, 21), QPointF(15.5, 20),
                             QPointF(12.5, 14), QPointF(18, 14)]))


def _pt_pencil(p):
    p.setPen(_pen(_fg(), 1.3)); p.setBrush(QBrush(_accent2()))
    p.drawPolygon(QPolygonF([QPointF(16, 3), QPointF(21, 8), QPointF(9, 20),
                             QPointF(4, 15)]))
    p.setBrush(QBrush(_fg()))
    p.drawPolygon(QPolygonF([QPointF(4, 15), QPointF(9, 20), QPointF(3, 21)]))
    p.setPen(_pen(_fg(), 1.1))
    p.drawLine(QPointF(14, 5), QPointF(19, 10))


def _pt_eraser(p):
    p.setPen(_pen(_fg(), 1.3))
    p.setBrush(QBrush(QColor("#f28b9b")))
    p.drawPolygon(QPolygonF([QPointF(13, 3), QPointF(21, 11), QPointF(14, 18),
                             QPointF(6, 10)]))
    p.setBrush(QBrush(QColor("#ffffff") if not _dark else QColor("#666")))
    p.drawPolygon(QPolygonF([QPointF(6, 10), QPointF(14, 18), QPointF(11, 21),
                             QPointF(7, 21), QPointF(3, 17), QPointF(3, 13)]))
    p.drawLine(QPointF(11, 21), QPointF(21, 21))


def _pt_bucket(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(QBrush(_fill_soft()))
    p.drawPolygon(QPolygonF([QPointF(10, 3), QPointF(18, 11), QPointF(11, 18),
                             QPointF(3, 10)]))
    p.drawLine(QPointF(10, 3), QPointF(8, 1.5))
    p.setPen(Qt.NoPen); p.setBrush(QBrush(_accent()))
    path = QPainterPath(QPointF(19.5, 13))
    path.cubicTo(QPointF(22, 17), QPointF(22.5, 20), QPointF(19.5, 20.5))
    path.cubicTo(QPointF(16.5, 20), QPointF(17, 17), QPointF(19.5, 13))
    p.drawPath(path)


def _pt_picker(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(QBrush(_fg()))
    p.drawEllipse(QPointF(18, 6), 3.2, 3.2)
    p.setBrush(Qt.NoBrush)
    p.drawLine(QPointF(15, 7), QPointF(17, 9))
    p.setPen(_pen(_fg(), 2.2))
    p.drawLine(QPointF(15.5, 8.5), QPointF(6, 18))
    p.setPen(_pen(_accent(), 2.2))
    p.drawLine(QPointF(6, 18), QPointF(4, 20))


def _pt_line(p):
    p.setPen(_pen(_fg(), 2.0))
    p.drawLine(QPointF(4, 20), QPointF(20, 4))
    p.setBrush(QBrush(_accent())); p.setPen(Qt.NoPen)
    p.drawEllipse(QPointF(4, 20), 2, 2); p.drawEllipse(QPointF(20, 4), 2, 2)


def _pt_arrow(p):
    p.setPen(_pen(_fg(), 2.0))
    p.drawLine(QPointF(4, 20), QPointF(17, 7))
    p.setBrush(QBrush(_fg()))
    p.drawPolygon(QPolygonF([QPointF(21, 3), QPointF(19.5, 12),
                             QPointF(12, 4.5)]))


def _pt_dimension(p):
    p.setPen(_pen(_fg(), 1.3))
    p.drawLine(QPointF(3, 7), QPointF(3, 19)); p.drawLine(QPointF(21, 7), QPointF(21, 19))
    p.drawLine(QPointF(4, 13), QPointF(20, 13))
    p.setBrush(QBrush(_fg()))
    p.drawPolygon(QPolygonF([QPointF(4, 13), QPointF(8, 11), QPointF(8, 15)]))
    p.drawPolygon(QPolygonF([QPointF(20, 13), QPointF(16, 11), QPointF(16, 15)]))
    f = QFont(); f.setPixelSize(7); f.setBold(True); p.setFont(f)
    p.setPen(_accent())
    p.drawText(QRectF(4, 3, 16, 9), Qt.AlignCenter, "mm")


def _pt_protractor(p):
    p.setPen(_pen(_fg(), 1.5)); p.setBrush(QBrush(_fill_soft()))
    path = QPainterPath(QPointF(3, 19))
    path.arcTo(QRectF(3, 5, 18, 28), 180, -180)
    path.closeSubpath()
    p.drawPath(path)
    p.setPen(_pen(_accent(), 1.5))
    p.drawLine(QPointF(12, 19), QPointF(17, 9))


def _pt_shape(p, kind):
    p.setPen(_pen(_fg(), 1.7)); p.setBrush(QBrush(_fill_soft()))
    box = QRectF(3.5, 5.5, 17, 13)
    if kind == "rect":
        p.drawRect(box)
    elif kind == "roundrect":
        p.drawRoundedRect(box, 4, 4)
    elif kind == "circle":
        p.drawEllipse(QRectF(4, 4, 16, 16))
    elif kind == "ellipse":
        p.drawEllipse(QRectF(2.5, 6.5, 19, 11))
    else:
        from .paint import canvas
        r = QRectF(3.5, 3.5, 17, 17)
        if kind in canvas.ARC_KINDS:
            p.drawPath(canvas.arc_path(kind, r))
        else:
            p.drawPolygon(canvas.polygon_for_kind(kind, r))


def _pt_text(p):
    f = QFont("Georgia"); f.setPixelSize(19); f.setBold(True)
    p.setFont(f); p.setPen(_fg())
    p.drawText(QRectF(0, 0, 24, 24), Qt.AlignCenter, "T")
    p.setPen(_pen(_accent(), 1.2))
    p.drawLine(QPointF(19, 5), QPointF(19, 19))


def _pt_image(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(Qt.NoBrush)
    p.drawRoundedRect(QRectF(3, 4, 18, 16), 2, 2)
    p.setBrush(QBrush(_accent())); p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([QPointF(4.5, 18.5), QPointF(10, 11),
                             QPointF(14, 15.5), QPointF(16, 13.5),
                             QPointF(19.5, 18.5)]))
    p.setBrush(QBrush(_accent2()))
    p.drawEllipse(QPointF(16, 8.5), 2, 2)


def _pt_group(p, ungroup=False):
    p.setPen(QPen(_accent(), 1.2, Qt.DashLine)); p.setBrush(Qt.NoBrush)
    if not ungroup:
        p.drawRect(QRectF(2.5, 2.5, 19, 19))
    p.setPen(_pen(_fg(), 1.5)); p.setBrush(QBrush(_fill_soft()))
    d = 1.5 if ungroup else 0
    p.drawRect(QRectF(5 - d, 5 - d, 8, 8))
    p.drawEllipse(QRectF(11 + d, 11 + d, 8, 8))


def _pt_zorder(p, up: bool, full: bool):
    back = QColor("#b9c3cf") if not _dark else QColor("#666")
    front = _accent()
    p.setPen(_pen(_fg(), 1.2))
    lo, hi = (QRectF(3, 9, 11, 11), QRectF(10, 4, 11, 11))
    p.setBrush(QBrush(back if up else front)); p.drawRect(lo if up else hi)
    p.setBrush(QBrush(front if up else back)); p.drawRect(hi if up else lo)
    if full:
        p.setPen(_pen(_fg(), 1.6))
        y = 2 if up else 22
        p.drawLine(QPointF(3, y), QPointF(8, y))


def _pt_copy(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(Qt.NoBrush)
    p.drawRoundedRect(QRectF(4, 3, 11, 13), 1.5, 1.5)
    p.setBrush(QBrush(QColor("#ffffff") if not _dark else QColor("#333")))
    p.drawRoundedRect(QRectF(9, 8, 11, 13), 1.5, 1.5)


def _pt_paste(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(QBrush(_fill_soft()))
    p.drawRoundedRect(QRectF(4, 4, 16, 18), 2, 2)
    p.setBrush(QBrush(_fg()))
    p.drawRoundedRect(QRectF(8.5, 2, 7, 4), 1, 1)


def _pt_duplicate(p):
    _pt_copy(p)
    p.setPen(_pen(_accent(), 1.6))
    p.drawLine(QPointF(14.5, 11.5), QPointF(14.5, 17.5))
    p.drawLine(QPointF(11.5, 14.5), QPointF(17.5, 14.5))


def _pt_delete(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(Qt.NoBrush)
    p.drawLine(QPointF(4, 6), QPointF(20, 6))
    p.drawRect(QRectF(9.5, 3, 5, 3))
    p.drawPolygon(QPolygonF([QPointF(6, 6), QPointF(18, 6), QPointF(17, 21),
                             QPointF(7, 21)]))
    p.drawLine(QPointF(10, 9.5), QPointF(10, 18))
    p.drawLine(QPointF(14, 9.5), QPointF(14, 18))


def _pt_grid(p):
    p.setPen(_pen(_fg(), 1.0))
    for v in (4, 10, 16, 22):
        p.drawLine(QPointF(v - 1, 3), QPointF(v - 1, 21))
        p.drawLine(QPointF(3, v - 1), QPointF(21, v - 1))


def _pt_snap(p):
    _pt_grid(p)
    p.setPen(Qt.NoPen); p.setBrush(QBrush(_accent()))
    p.drawEllipse(QPointF(9, 9), 3, 3)


def _pt_fit(p):
    p.setPen(QPen(_accent(), 1.2, Qt.DashLine)); p.setBrush(Qt.NoBrush)
    p.drawRect(QRectF(6, 6, 12, 12))
    p.setPen(_pen(_fg(), 1.6))
    for (x, y, dx, dy) in ((3, 3, 1, 1), (21, 3, -1, 1), (3, 21, 1, -1),
                           (21, 21, -1, -1)):
        p.drawLine(QPointF(x, y), QPointF(x + 4 * dx, y))
        p.drawLine(QPointF(x, y), QPointF(x, y + 4 * dy))


def _pt_flip(p, vertical=False):
    if vertical:
        p.translate(24, 0); p.rotate(90)
    p.setPen(QPen(_fg(), 1.1, Qt.DashLine))
    p.drawLine(QPointF(12, 2), QPointF(12, 22))
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(QBrush(_fg()))
    p.drawPolygon(QPolygonF([QPointF(10, 5), QPointF(10, 19), QPointF(3, 19)]))
    p.setBrush(QBrush(_fill_soft()))
    p.drawPolygon(QPolygonF([QPointF(14, 5), QPointF(14, 19), QPointF(21, 19)]))


def _pt_rotate(p):
    p.setPen(_pen(_fg(), 1.8)); p.setBrush(Qt.NoBrush)
    path = QPainterPath(QPointF(19, 12))
    path.arcTo(QRectF(5, 5, 14, 14), 0, 270)
    p.drawPath(path)
    p.setBrush(QBrush(_fg())); p.setPen(Qt.NoPen)
    p.drawPolygon(QPolygonF([QPointF(15.5, 2), QPointF(15.5, 10),
                             QPointF(9.5, 5.5)]))


def _pt_explode(p):
    p.setPen(_pen(_fg(), 1.6))
    p.drawLine(QPointF(3, 8), QPointF(10, 3))
    p.drawLine(QPointF(14, 3), QPointF(21, 8))
    p.drawLine(QPointF(21, 13), QPointF(21, 21))
    p.drawLine(QPointF(3, 13), QPointF(3, 21))
    p.drawLine(QPointF(7, 21), QPointF(17, 21))


def _pt_flowchart(p):
    p.setPen(_pen(_fg(), 1.3)); p.setBrush(QBrush(_fill_soft()))
    p.drawRoundedRect(QRectF(7, 1.5, 10, 5), 2.5, 2.5)
    p.drawPolygon(QPolygonF([QPointF(12, 9), QPointF(17, 12.5),
                             QPointF(12, 16), QPointF(7, 12.5)]))
    p.drawRect(QRectF(7, 18.5, 10, 4.5))
    p.drawLine(QPointF(12, 6.5), QPointF(12, 9))
    p.drawLine(QPointF(12, 16), QPointF(12, 18.5))


def _pt_electrical(p):
    p.setPen(_pen(_fg(), 1.5)); p.setBrush(Qt.NoBrush)
    p.drawLine(QPointF(2, 12), QPointF(6, 12))
    p.drawPolyline(QPolygonF([QPointF(6, 12), QPointF(7.5, 8), QPointF(10, 16),
                              QPointF(12.5, 8), QPointF(15, 16),
                              QPointF(17.5, 8), QPointF(18.5, 12)]))
    p.drawLine(QPointF(18.5, 12), QPointF(22, 12))


def _pt_optics(p):
    p.setPen(_pen(QColor("#d8000c"), 1.4))
    p.drawLine(QPointF(2, 8), QPointF(12, 12)); p.drawLine(QPointF(2, 16), QPointF(12, 12))
    p.drawLine(QPointF(12, 12), QPointF(22, 12))
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(QBrush(_fill_soft()))
    path = QPainterPath(QPointF(9, 3))
    path.quadTo(QPointF(14, 12), QPointF(9, 21))
    path.quadTo(QPointF(4, 12), QPointF(9, 3))
    p.drawPath(path)


def _pt_maths(p):
    p.setPen(_pen(_fg(), 1.3))
    p.drawLine(QPointF(3, 21), QPointF(21, 21)); p.drawLine(QPointF(3, 21), QPointF(3, 3))
    p.setPen(_pen(_accent(), 1.6)); p.setBrush(Qt.NoBrush)
    path = QPainterPath(QPointF(4, 19))
    path.cubicTo(QPointF(9, 19), QPointF(10, 4), QPointF(13, 4))
    path.cubicTo(QPointF(16, 4), QPointF(17, 17), QPointF(21, 17))
    p.drawPath(path)


def _pt_callout(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(QBrush(_fill_soft()))
    path = QPainterPath()
    path.addRoundedRect(QRectF(2.5, 3, 19, 12), 3, 3)
    tail = QPainterPath()
    tail.addPolygon(QPolygonF([QPointF(7, 14), QPointF(6, 21), QPointF(12, 14)]))
    p.drawPath(path.united(tail))


def _pt_labware(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(Qt.NoBrush)
    outline = QPolygonF([QPointF(9, 2.5), QPointF(9, 9), QPointF(3.5, 20),
                         QPointF(4.5, 21.5), QPointF(19.5, 21.5),
                         QPointF(20.5, 20), QPointF(15, 9), QPointF(15, 2.5)])
    p.setBrush(QBrush(_fill_soft()))
    p.drawPolygon(outline)
    p.setPen(_pen(_accent(), 1.2))
    p.drawLine(QPointF(6.5, 15.5), QPointF(17.5, 15.5))


def _pt_chemistry(p):
    import math
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(Qt.NoBrush)
    pts = [QPointF(12 + 8.5 * math.cos(math.radians(90 + 60 * k)),
                   12 + 8.5 * math.sin(math.radians(90 + 60 * k)))
           for k in range(6)]
    p.drawPolygon(QPolygonF(pts))
    p.setPen(_pen(_accent(), 1.3))
    p.drawEllipse(QPointF(12, 12), 4.8, 4.8)


def _pt_canvas(p):
    p.setPen(_pen(_fg(), 1.4)); p.setBrush(QBrush(QColor("#ffffff")))
    p.drawRect(QRectF(5, 5, 14, 14))
    p.setPen(_pen(_accent(), 1.4))
    p.drawLine(QPointF(2, 5), QPointF(2, 19)); p.drawLine(QPointF(5, 22), QPointF(19, 22))


_PAINT_TOOLS = {
    "pointer": _pt_pointer, "pencil": _pt_pencil, "eraser": _pt_eraser,
    "bucket": _pt_bucket, "picker": _pt_picker, "line": _pt_line,
    "arrow": _pt_arrow, "dimension": _pt_dimension,
    "protractor": _pt_protractor, "text": _pt_text, "image": _pt_image,
    "group": _pt_group, "ungroup": lambda p: _pt_group(p, True),
    "front": lambda p: _pt_zorder(p, True, True),
    "forward": lambda p: _pt_zorder(p, True, False),
    "backward": lambda p: _pt_zorder(p, False, False),
    "back": lambda p: _pt_zorder(p, False, True),
    "copy": _pt_copy, "paste": _pt_paste, "duplicate": _pt_duplicate,
    "delete": _pt_delete, "grid": _pt_grid, "snap": _pt_snap, "fit": _pt_fit,
    "flip_h": _pt_flip, "flip_v": lambda p: _pt_flip(p, True),
    "rotate": _pt_rotate, "explode": _pt_explode,
    "flowchart": _pt_flowchart, "electrical": _pt_electrical,
    "optics": _pt_optics, "maths": _pt_maths, "arrows": _pt_callout,
    "labware": _pt_labware, "chemistry": _pt_chemistry, "canvas": _pt_canvas,
}


def paint_tool(name: str) -> QIcon:
    """Icon for a drawing-dialog tool or action. Shape tools (rect, circle,
    polygons, arcs…) are drawn from the shape's own geometry."""
    px, p = _paint_canvas()
    fn = _PAINT_TOOLS.get(name)
    if fn is not None:
        fn(p)
    else:
        _pt_shape(p, name)
    p.end()
    return QIcon(px)


def color_swatch(color: str, size: int = 16, *, none: bool = False) -> QIcon:
    """A rounded colour chip; *none* draws the "no colour" red slash."""
    px = QPixmap(size * 2, size * 2)
    px.fill(Qt.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.scale(2, 2)
    r = QRectF(1, 1, size - 2, size - 2)
    p.setPen(QPen(QColor("#777"), 1))
    p.setBrush(QBrush(QColor("#ffffff") if none else QColor(color)))
    p.drawRoundedRect(r, 3, 3)
    if none:
        p.setPen(QPen(QColor("#d8000c"), 1.6))
        p.drawLine(r.bottomLeft() + QPointF(2, -2), r.topRight() + QPointF(-2, 2))
    p.end()
    return QIcon(px)


def pen_preview(width: float = 2.0, dash: str = "solid", head: str = "",
                length: int = 44) -> QIcon:
    """A short stroke sample for the width / dash / arrowhead pickers."""
    h = 16
    px = QPixmap(length * 2, h * 2)
    px.fill(Qt.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.Antialiasing, True)
    p.scale(2, 2)
    styles = {"solid": Qt.SolidLine, "dash": Qt.DashLine, "dot": Qt.DotLine,
              "dashdot": Qt.DashDotLine}
    pen = QPen(_fg(), min(width, h - 4), styles.get(dash, Qt.SolidLine),
               Qt.FlatCap if dash != "dot" else Qt.RoundCap)
    p.setPen(pen)
    x0, x1 = 3.0, length - 3.0
    if head:
        x1 -= 4
        if head == "double":
            x0 += 4
    p.drawLine(QPointF(x0, h / 2), QPointF(x1, h / 2))
    if head:
        p.setPen(_pen(_fg(), 1.3))

        def tip(x, sign):
            a, b = QPointF(x - sign * 8, h / 2 - 4.5), QPointF(x - sign * 8, h / 2 + 4.5)
            if head == "open":
                p.setBrush(Qt.NoBrush)
                p.drawPolyline(QPolygonF([a, QPointF(x, h / 2), b]))
            elif head == "stealth":
                p.setBrush(QBrush(_fg()))
                p.drawPolygon(QPolygonF([QPointF(x, h / 2), a,
                                         QPointF(x - sign * 5, h / 2), b]))
            else:
                p.setBrush(QBrush(_fg()))
                p.drawPolygon(QPolygonF([QPointF(x, h / 2), a, b]))
        tip(length - 2.0, 1)
        if head == "double":
            tip(2.0, -1)
    p.end()
    return QIcon(px)


def chemistry() -> QIcon:
    """Erlenmeyer flask with an accent-coloured liquid."""
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)

    body = QPainterPath()
    body.moveTo(9.5, 4)
    body.lineTo(9.5, 9.5)
    body.lineTo(4, 19.5)
    body.lineTo(20, 19.5)
    body.lineTo(14.5, 9.5)
    body.lineTo(14.5, 4)

    liquid = QPainterPath()
    liquid.moveTo(6.9, 14.5)
    liquid.lineTo(4, 19.5)
    liquid.lineTo(20, 19.5)
    liquid.lineTo(17.1, 14.5)
    liquid.closeSubpath()
    p.setPen(Qt.NoPen)
    p.setBrush(_accent())
    p.drawPath(liquid)

    p.setBrush(Qt.NoBrush)
    p.setPen(QPen(_fg(), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPath(body)
    p.drawLine(8, 4, 16, 4)  # lip
    p.end()
    return QIcon(px)


def chemfig_structure() -> QIcon:
    """A benzene hexagon with the accent-coloured aromatic ring inside —
    the chemical-structure editor."""
    import math as _math
    px, p = _new_canvas()
    p.setRenderHint(QPainter.Antialiasing, True)
    cx, cy, r = 12.0, 12.0, 8.0
    pts = [QPointF(cx + r * _math.cos(_math.radians(60 * i - 90)),
                   cy + r * _math.sin(_math.radians(60 * i - 90)))
           for i in range(6)]
    hexagon = QPolygonF(pts)
    p.setPen(QPen(_fg(), 1.7, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.drawPolygon(hexagon)
    # inner aromatic ring
    p.setPen(QPen(_accent(), 1.4))
    p.drawEllipse(QPointF(cx, cy), r * 0.5, r * 0.5)
    p.end()
    return QIcon(px)




# ---- bottom view bar (kSlide): Normal / Overview / Master / show ----

def _slide_frame(p, r: QRectF, fill=None) -> None:
    p.setPen(QPen(_fg(), 1.3, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(QBrush(fill) if fill is not None else Qt.NoBrush)
    p.drawRoundedRect(r, 1.2, 1.2)


def view_normal() -> QIcon:
    """A small slide list on the left and one big slide — Normal view."""
    px, p = _new_canvas()
    _slide_frame(p, QRectF(2.5, 5, 19, 14))
    p.drawLine(QPointF(8, 5), QPointF(8, 19))
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(_accent()))
    for y in (7, 11, 15):
        p.drawRect(QRectF(3.8, y, 3, 2.2))
    p.setBrush(QBrush(_fg()))
    p.drawRect(QRectF(10, 7.5, 9.5, 1.8))
    p.end()
    return QIcon(px)


def view_overview() -> QIcon:
    """Four little slides in a grid — the overview of all the slides."""
    px, p = _new_canvas()
    for x in (2.5, 13):
        for y in (4, 13.5):
            _slide_frame(p, QRectF(x, y, 8.5, 6.5))
            p.setPen(Qt.NoPen)
            p.setBrush(QBrush(_accent()))
            p.drawRect(QRectF(x, y, 8.5, 1.8))
    p.end()
    return QIcon(px)


def view_master() -> QIcon:
    """A slide with a stacked one behind and a logo mark — the master."""
    px, p = _new_canvas()
    _slide_frame(p, QRectF(5.5, 3, 16, 12), QColor(Qt.transparent))
    page = QColor("#2d2d2d") if _dark else QColor(Qt.white)
    _slide_frame(p, QRectF(2.5, 8, 16, 12), page)
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(_accent()))
    p.drawRect(QRectF(2.5, 8, 16, 2.6))
    p.setBrush(QBrush(_accent2()))
    p.drawEllipse(QRectF(14, 16, 3.2, 3.2))
    p.end()
    return QIcon(px)


def slideshow() -> QIcon:
    """A screen on a stand with a play mark — start the slideshow."""
    px, p = _new_canvas()
    _slide_frame(p, QRectF(2.5, 3.5, 19, 13))
    p.drawLine(QPointF(12, 16.5), QPointF(12, 20))
    p.drawLine(QPointF(8, 20.5), QPointF(16, 20.5))
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(_accent()))
    p.drawPolygon(QPolygonF([QPointF(10, 6.5), QPointF(10, 13.5),
                             QPointF(15.5, 10)]))
    p.end()
    return QIcon(px)


def media(kind: str, colour: str = "#FFFFFF") -> QIcon:
    """Player controls for the slideshow window, drawn light for its dark
    bar: first | prev | play | pause | next | fullscreen | stop."""
    px, p = _new_canvas()
    c = QColor(colour)
    p.setPen(Qt.NoPen)
    p.setBrush(QBrush(c))

    def tri(x0, x1):                   # a triangle pointing from x0 to x1
        p.drawPolygon(QPolygonF([QPointF(x0, 6), QPointF(x0, 18),
                                 QPointF(x1, 12)]))

    if kind == "play":
        tri(7, 19)
    elif kind == "pause":
        p.drawRect(QRectF(7, 6, 3.5, 12))
        p.drawRect(QRectF(13.5, 6, 3.5, 12))
    elif kind == "next":
        tri(6, 15)
        p.drawRect(QRectF(15.5, 6, 2.5, 12))
    elif kind == "prev":
        tri(18, 9)
        p.drawRect(QRectF(6, 6, 2.5, 12))
    elif kind == "first":
        tri(19, 12)
        tri(12, 5)
    elif kind == "stop":
        p.drawRect(QRectF(7, 7, 10, 10))
    elif kind == "fullscreen":
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(c, 1.8, Qt.SolidLine, Qt.SquareCap))
        for x, y, dx, dy in ((5, 5, 1, 1), (19, 5, -1, 1), (5, 19, 1, -1),
                             (19, 19, -1, -1)):
            p.drawLine(QPointF(x, y), QPointF(x + 4.5 * dx, y))
            p.drawLine(QPointF(x, y), QPointF(x, y + 4.5 * dy))
    p.end()
    return QIcon(px)


def theme_palette() -> QIcon:
    """A painter's palette — the slide theme."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.3))
    p.setBrush(Qt.NoBrush)
    path = QPainterPath()
    path.addEllipse(QRectF(2.5, 3.5, 19, 17))
    hole = QPainterPath()
    hole.addEllipse(QRectF(13.5, 13, 4, 4))
    p.drawPath(path.subtracted(hole))
    p.setPen(Qt.NoPen)
    for (x, y), c in (((6, 7.5), _accent()), ((11, 6), _accent2()),
                      ((6.5, 12.5), QColor("#2a8c4a")),
                      ((16, 8.5), QColor("#c0392b"))):
        p.setBrush(QBrush(c))
        p.drawEllipse(QRectF(x, y, 3.2, 3.2))
    p.end()
    return QIcon(px)


# ----- KherveTeX's view / compile / help icons, drawn for kSlide -----

def _paper_bg():
    return QBrush(QColor("#2d2d2d") if _dark else Qt.white)


def _green() -> QColor:
    return QColor("#5fba7d") if _dark else QColor("#107c10")


def page_view() -> QIcon:
    """The Visual view: a slide with a title bar and two text lines."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.4)); p.setBrush(_paper_bg())
    p.drawRoundedRect(QRectF(2.5, 5, 19, 14), 1.2, 1.2)
    p.setPen(Qt.NoPen); p.setBrush(QBrush(_accent()))
    p.drawRect(QRectF(3.2, 5.7, 17.6, 3.3))
    p.setPen(QPen(_fg(), 1.2, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(5.5, 12.5), QPointF(16, 12.5))
    p.drawLine(QPointF(5.5, 15.5), QPointF(13, 15.5))
    p.end()
    return QIcon(px)


def console_view() -> QIcon:
    """The compiler Console: a dark terminal with a prompt."""
    px, p = _new_canvas()
    p.setPen(Qt.NoPen); p.setBrush(QBrush(QColor("#1e1e1e")))
    p.drawRoundedRect(QRectF(2.5, 4, 19, 16), 1.5, 1.5)
    p.setPen(QPen(QColor("#7ec27e"), 1.5, Qt.SolidLine, Qt.RoundCap,
                  Qt.RoundJoin))
    p.drawPolyline([QPointF(6, 9), QPointF(9, 12), QPointF(6, 15)])
    p.setPen(QPen(QColor("#d4d4d4"), 1.4, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(11, 15), QPointF(17, 15))
    p.end()
    return QIcon(px)


def pdf_detach() -> QIcon:
    """The PDF in its own window: a page with a window popping out."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.2)); p.setBrush(_paper_bg())
    p.drawRoundedRect(QRectF(2.5, 6, 13, 15), 1, 1)
    tint = QColor(_accent()); tint.setAlpha(50)
    p.setPen(QPen(_accent(), 1.2)); p.setBrush(QBrush(tint))
    p.drawRoundedRect(QRectF(9, 3, 12.5, 10), 1, 1)
    p.setPen(QPen(_accent(), 1.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawLine(QPointF(13, 11), QPointF(19, 5))
    p.drawPolyline([QPointF(15.5, 5), QPointF(19, 5), QPointF(19, 8.5)])
    p.end()
    return QIcon(px)


def compile_pdf() -> QIcon:
    """KherveTeX's Compile PDF: a page with a green play arrow."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.2)); p.setBrush(_paper_bg())
    p.drawPolygon([QPointF(3, 2.5), QPointF(13, 2.5), QPointF(16, 5.5),
                   QPointF(16, 20.5), QPointF(3, 20.5)])
    p.setPen(Qt.NoPen); p.setBrush(QBrush(_green()))
    p.drawPolygon([QPointF(13, 11), QPointF(21.5, 16), QPointF(13, 21)])
    p.end()
    return QIcon(px)


def help_icon() -> QIcon:
    """A ? in a circle — the user guide."""
    px, p = _new_canvas()
    p.setPen(QPen(_accent(), 1.6)); p.setBrush(_paper_bg())
    p.drawEllipse(QPointF(12, 12), 9, 9)
    f = QFont(); f.setPointSizeF(11); f.setBold(True)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRectF(3, 3, 18, 18), Qt.AlignCenter, "?")
    p.end()
    return QIcon(px)


def about_icon() -> QIcon:
    """An i in a circle — About."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.5)); p.setBrush(_paper_bg())
    p.drawEllipse(QPointF(12, 12), 9, 9)
    p.setPen(Qt.NoPen); p.setBrush(QBrush(_accent()))
    p.drawEllipse(QPointF(12, 7.5), 1.3, 1.3)
    p.setPen(QPen(_accent(), 2, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(12, 11), QPointF(12, 17))
    p.end()
    return QIcon(px)


def welcome_icon() -> QIcon:
    """A small house — the Welcome page."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.drawPolyline([QPointF(3, 11.5), QPointF(12, 3.5), QPointF(21, 11.5)])
    p.setBrush(_paper_bg())
    p.drawPolyline([QPointF(5.5, 10), QPointF(5.5, 20.5),
                    QPointF(18.5, 20.5), QPointF(18.5, 10)])
    tint = QColor(_accent()); tint.setAlpha(50)
    p.setPen(QPen(_accent(), 1.2)); p.setBrush(QBrush(tint))
    p.drawRect(QRectF(10, 14, 4, 6.5))
    p.end()
    return QIcon(px)


def _slide_with_foot(marks) -> QIcon:
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.4)); p.setBrush(_paper_bg())
    p.drawRoundedRect(QRectF(2.5, 4.5, 19, 15), 1.2, 1.2)
    p.setPen(Qt.NoPen)
    for x, w, on in marks:
        p.setBrush(QBrush(_accent() if on else QColor("#a6a6a6")))
        p.drawRect(QRectF(x, 15.5, w, 2))
    p.end()
    return QIcon(px)


def header_footer() -> QIcon:
    """PowerPoint's Header & Footer: date, footer and number boxes."""
    return _slide_with_foot([(4.5, 4, True), (9.5, 5, True),
                             (16, 3.5, True)])


def date_time() -> QIcon:
    """Date & Time: a small calendar."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.3)); p.setBrush(_paper_bg())
    p.drawRoundedRect(QRectF(3.5, 5, 17, 15), 1.5, 1.5)
    p.setPen(Qt.NoPen); p.setBrush(QBrush(_accent()))
    p.drawRect(QRectF(4.1, 5.6, 15.8, 3.6))
    p.setBrush(QBrush(_fg()))
    for y in (12, 15.5):
        for x in (6.5, 10.5, 14.5):
            p.drawRect(QRectF(x, y, 2.2, 2))
    p.end()
    return QIcon(px)


def slide_number() -> QIcon:
    """Slide Number: a slide with # at its bottom-right."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.4)); p.setBrush(_paper_bg())
    p.drawRoundedRect(QRectF(2.5, 4.5, 19, 15), 1.2, 1.2)
    f = QFont(); f.setPointSizeF(8); f.setBold(True)
    p.setFont(f); p.setPen(_accent())
    p.drawText(QRectF(11, 10.5, 9.5, 8.5), Qt.AlignRight | Qt.AlignBottom,
               "#")
    p.end()
    return QIcon(px)


# ----- PowerPoint's title bar: white line icons on the coloured band -----

def _title_canvas():
    px, p = _new_canvas()
    p.setPen(QPen(QColor("#ffffff"), 1.6, Qt.SolidLine, Qt.RoundCap,
                  Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    return px, p


def title_home() -> QIcon:
    px, p = _title_canvas()
    p.drawPolyline([QPointF(4, 11.5), QPointF(12, 4.5), QPointF(20, 11.5)])
    p.drawPolyline([QPointF(6.5, 10), QPointF(6.5, 19.5), QPointF(17.5, 19.5),
                    QPointF(17.5, 10)])
    p.drawPolyline([QPointF(10.5, 19.5), QPointF(10.5, 14.5),
                    QPointF(13.5, 14.5), QPointF(13.5, 19.5)])
    p.end()
    return QIcon(px)


def title_save() -> QIcon:
    px, p = _title_canvas()
    p.drawRoundedRect(QRectF(4.5, 4.5, 15, 15), 2, 2)
    p.drawRect(QRectF(8, 4.5, 8, 5))
    p.drawRect(QRectF(7.5, 13, 9, 6.5))
    p.end()
    return QIcon(px)


def _title_arc(mirror: bool) -> QIcon:
    px, p = _title_canvas()
    if mirror:
        p.translate(24, 0)
        p.scale(-1, 1)
    path = QPainterPath()
    path.moveTo(QPointF(6, 10))
    path.cubicTo(QPointF(10, 5), QPointF(19, 6), QPointF(19, 13))
    path.cubicTo(QPointF(19, 17), QPointF(16, 19.5), QPointF(12, 19.5))
    p.drawPath(path)
    p.drawPolyline([QPointF(5.5, 5), QPointF(5.5, 10.5), QPointF(11, 10.5)])
    p.end()
    return QIcon(px)


def title_undo() -> QIcon:
    return _title_arc(False)


def title_redo() -> QIcon:
    return _title_arc(True)


def title_comments() -> QIcon:
    px, p = _title_canvas()
    path = QPainterPath()
    path.addRoundedRect(QRectF(3.5, 4.5, 17, 12), 2.5, 2.5)
    p.drawPath(path)
    p.drawPolyline([QPointF(8, 16.5), QPointF(8, 20.5), QPointF(12.5, 16.5)])
    p.end()
    return QIcon(px)


def title_search() -> QIcon:
    px, p = _title_canvas()
    p.drawEllipse(QPointF(10.5, 10.5), 5.5, 5.5)
    p.drawLine(QPointF(14.5, 14.5), QPointF(19.5, 19.5))
    p.end()
    return QIcon(px)


def share_icon() -> QIcon:
    """Share: a box with an arrow leaving it (dark, on the light pill)."""
    px, p = _new_canvas()
    p.setPen(QPen(QColor("#242424"), 1.5, Qt.SolidLine, Qt.RoundCap,
                  Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    p.drawPolyline([QPointF(9, 8), QPointF(5, 8), QPointF(5, 19),
                    QPointF(19, 19), QPointF(19, 15)])
    p.drawLine(QPointF(10, 14), QPointF(19, 5))
    p.drawPolyline([QPointF(13.5, 5), QPointF(19, 5), QPointF(19, 10.5)])
    p.end()
    return QIcon(px)


def comment_icon() -> QIcon:
    """New Comment (ribbon): a speech bubble with a plus."""
    px, p = _new_canvas()
    p.setPen(QPen(_fg(), 1.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(_paper_bg())
    path = QPainterPath()
    path.addRoundedRect(QRectF(3, 4, 18, 12.5), 2.5, 2.5)
    p.drawPath(path)
    p.drawPolyline([QPointF(7.5, 16.5), QPointF(7.5, 20.5),
                    QPointF(12, 16.5)])
    p.setPen(QPen(_accent(), 1.8, Qt.SolidLine, Qt.RoundCap))
    p.drawLine(QPointF(12, 7), QPointF(12, 13.5))
    p.drawLine(QPointF(8.75, 10.25), QPointF(15.25, 10.25))
    p.end()
    return QIcon(px)


# =====================================================================
# Office (Fluent) toolbar icons — ported from KherveTeX so the two apps
# share one look; PowerPoint uses the same Fluent set as Word.
# ---------------------------------------------------------------------
# Drawn in the look of Office's Fluent icons so Word users recognise
# them: thin grey outlines, Word blue for the meaningful part, a single
# light fill. Painted at 2x so they stay crisp on high-DPI screens.
# =====================================================================

_WORD_BLUE = "#2b579a"


def _ink() -> QColor:
    return QColor("#d6d6d6") if _dark else QColor("#424242")


def _blue() -> QColor:
    return QColor("#7aa7e8") if _dark else QColor(_WORD_BLUE)


def _paper() -> QColor:
    return QColor("#3a3a3a") if _dark else QColor("#ffffff")


def _tint() -> QColor:
    return QColor("#2f4a70") if _dark else QColor("#dce8f7")


class _W:
    """A 24-unit canvas with Fluent-style strokes, drawn at 4x so the big
    32 px ribbon buttons stay sharp on a Retina screen."""

    def __init__(self) -> None:
        self.px = QPixmap(_SIZE * 4, _SIZE * 4)
        self.px.setDevicePixelRatio(4.0)
        self.px.fill(Qt.transparent)
        self.p = QPainter(self.px)
        self.p.setRenderHint(QPainter.Antialiasing, True)
        self.p.setRenderHint(QPainter.TextAntialiasing, True)

    def pen(self, color=None, w: float = 1.5) -> "_W":
        self.p.setPen(QPen(color or _ink(), w, Qt.SolidLine, Qt.RoundCap,
                           Qt.RoundJoin))
        return self

    def brush(self, color=None) -> "_W":
        self.p.setBrush(color if color is not None else Qt.NoBrush)
        return self

    def line(self, x1, y1, x2, y2, color=None, w: float = 1.5) -> None:
        self.pen(color, w)
        self.p.drawLine(QPointF(x1, y1), QPointF(x2, y2))

    def rect(self, x, y, w, h, color=None, fill=None, r: float = 1.5,
             lw: float = 1.5) -> None:
        self.pen(color, lw).brush(fill)
        self.p.drawRoundedRect(QRectF(x, y, w, h), r, r)

    def fillrect(self, x, y, w, h, color) -> None:
        self.p.setPen(Qt.NoPen); self.p.setBrush(color)
        self.p.drawRect(QRectF(x, y, w, h))

    def poly(self, pts, color=None, fill=None, lw: float = 1.5,
             closed: bool = True) -> None:
        self.pen(color, lw).brush(fill)
        poly = QPolygonF([QPointF(x, y) for x, y in pts])
        if closed:
            self.p.drawPolygon(poly)
        else:
            self.p.drawPolyline(poly)

    def dot(self, x, y, r=1.4, color=None) -> None:
        self.p.setPen(Qt.NoPen); self.p.setBrush(color or _ink())
        self.p.drawEllipse(QPointF(x, y), r, r)

    def text(self, rect, s: str, *, size: float = 15, bold=False,
             italic=False, color=None, family=None,
             align=Qt.AlignCenter) -> None:
        f = QFont()
        f.setFamilies([family] if family
                      else ["Segoe UI", "Helvetica Neue", "Arial"])
        f.setStyleHint(QFont.SansSerif)
        f.setPixelSize(int(size)); f.setBold(bold); f.setItalic(italic)
        self.p.setFont(f); self.p.setPen(color or _ink())
        self.p.drawText(QRectF(*rect), align, s)

    def page(self, x=5, y=2.5, w=14, h=19, fold: float = 4) -> None:
        """Document sheet with a folded corner."""
        self.poly([(x, y), (x + w - fold, y), (x + w, y + fold),
                   (x + w, y + h), (x, y + h)], fill=_paper())
        self.poly([(x + w - fold, y), (x + w - fold, y + fold),
                   (x + w, y + fold)], closed=False)

    def done(self) -> QIcon:
        self.p.end()
        return QIcon(self.px)


# ----- file -----

def file_new() -> QIcon:
    c = _W(); c.page()
    c.line(16, 15, 16, 21, _blue(), 1.8); c.line(13, 18, 19, 18, _blue(), 1.8)
    return c.done()


def file_open() -> QIcon:
    c = _W()
    c.poly([(2.5, 6), (8.5, 6), (10.5, 8), (20, 8), (20, 19.5), (2.5, 19.5)],
           fill=QColor("#f6c85f") if not _dark else QColor("#a8862e"))
    c.poly([(2.5, 19.5), (5.5, 11.5), (22, 11.5), (19.5, 19.5)],
           fill=QColor("#ffdd80") if not _dark else QColor("#c9a040"))
    return c.done()


def file_save() -> QIcon:
    c = _W()
    c.poly([(3.5, 3.5), (17, 3.5), (20.5, 7), (20.5, 20.5), (3.5, 20.5)],
           fill=_blue(), color=_blue())
    c.fillrect(7, 4.5, 9, 5.5, _paper())
    c.fillrect(13, 5.3, 1.8, 3.6, _blue())
    c.rect(6.5, 13, 11, 7, color=_paper(), fill=_paper(), r=0.6, lw=0.8)
    return c.done()


def export_pdf() -> QIcon:
    c = _W(); c.page(4, 2.5, 14, 19)
    c.rect(9, 11, 13, 8, color=QColor("#c43e1c"), fill=QColor("#c43e1c"),
           r=1.2, lw=1)
    c.text((9, 11, 13, 8), "PDF", size=6.5, bold=True, color=QColor("white"))
    return c.done()


def _printer(c: _W) -> None:
    c.rect(6.5, 3, 11, 6, fill=_paper())
    c.rect(2.5, 8.5, 19, 9, fill=_tint())
    c.rect(6.5, 14, 11, 7, fill=_paper())
    c.line(8.5, 17, 15.5, 17, w=1); c.line(8.5, 19, 13.5, 19, w=1)
    c.dot(18.3, 11.3, 0.9, _blue())


def printer() -> QIcon:
    c = _W(); _printer(c)
    return c.done()


def print_preview() -> QIcon:
    c = _W(); c.page(3, 2.5, 13, 18)
    c.pen(_blue(), 1.6).brush(_paper())
    c.p.drawEllipse(QPointF(15, 15), 4, 4)
    c.line(18, 18, 21.5, 21.5, _blue(), 2)
    return c.done()


def project_open() -> QIcon:
    c = _W()
    c.page(8, 2.5, 12, 15, 3)
    c.page(4, 6, 12, 15.5, 3)
    for y in (12, 14.5, 17):
        c.line(6.5, y, 13, y, _blue(), 1)
    return c.done()


def split_documents() -> QIcon:
    """One long document split into several: a page, an arrow, three
    small pages."""
    c = _W()
    c.page(2, 3, 9, 18, 2.5)
    for y in (8, 10.5, 13, 15.5):
        c.line(4, y, 9, y, _blue(), 1)
    c.line(12, 12, 15, 12, _blue(), 1.4)
    c.poly([(14, 10), (16.5, 12), (14, 14)], color=_blue(), fill=_blue(), lw=1)
    for y in (2.5, 9.5, 16.5):
        c.page(17, y, 5.5, 5.5, 1.5)
    return c.done()


def _undo_arrow(mirror: bool) -> QIcon:
    """Word's curved arrow with a solid head."""
    x = (lambda v: 24 - v) if mirror else (lambda v: v)
    c = _W(); c.pen(_blue(), 2)
    path = QPainterPath(); path.moveTo(x(9), 9.5)
    path.lineTo(x(13), 9.5); path.cubicTo(x(21.5), 9.5, x(21.5), 20, x(13), 20)
    path.lineTo(x(10), 20)
    c.p.drawPath(path)
    c.poly([(x(9.5), 4), (x(3.5), 9.5), (x(9.5), 15)], color=_blue(),
           fill=_blue(), lw=1)
    return c.done()


def undo() -> QIcon:
    return _undo_arrow(False)


def redo() -> QIcon:
    return _undo_arrow(True)


# ----- font group: Office draws letters in a plain sans -----

def _letter(s: str, **kw) -> QIcon:
    c = _W(); c.text((0, 0, 24, 23), s, size=kw.pop("size", 19), **kw)
    return c.done()


def bold() -> QIcon:
    return _letter("B", bold=True)


def italic() -> QIcon:
    return _letter("I", italic=True)


def underline() -> QIcon:
    c = _W(); c.text((0, 0, 24, 20), "U", size=18)
    c.line(5.5, 21, 18.5, 21, w=1.6)
    return c.done()


def strike() -> QIcon:
    c = _W(); c.text((0, 0, 24, 24), "ab", size=17)
    c.line(2.5, 13, 21.5, 13, w=1.4)
    return c.done()


def subscript() -> QIcon:
    c = _W(); c.text((0, 0, 17, 22), "x", size=19)
    c.text((13, 11, 10, 13), "2", size=11, bold=True, color=_blue())
    return c.done()


def superscript() -> QIcon:
    c = _W(); c.text((0, 2, 17, 22), "x", size=19)
    c.text((13, 0, 10, 13), "2", size=11, bold=True, color=_blue())
    return c.done()


def smallcaps() -> QIcon:
    c = _W(); c.text((0, 0, 15, 23), "A", size=18)
    c.text((12, 4, 12, 19), "A", size=12)
    return c.done()


def code() -> QIcon:
    c = _W()
    c.poly([(8.5, 6), (3.5, 12), (8.5, 18)], closed=False, lw=1.6)
    c.poly([(15.5, 6), (20.5, 12), (15.5, 18)], closed=False, lw=1.6)
    c.line(13.3, 5, 10.7, 19, _blue(), 1.6)
    return c.done()


def highlight() -> QIcon:
    """Word's marker over a bar of the highlight colour."""
    yellow = QColor("#ffe600")
    c = _W()
    c.poly([(15, 2.5), (20, 7.5), (11.5, 16), (6.5, 11)], fill=_paper(), lw=1.3)
    c.poly([(6.5, 11), (11.5, 16), (9, 17.5), (5, 13.5)], fill=_ink(), lw=1)
    c.poly([(5, 13.5), (9, 17.5), (3.5, 17.5)], color=yellow, fill=yellow, lw=0.5)
    c.fillrect(2.5, 19.5, 19, 3, yellow)
    return c.done()


# ----- paragraph group -----

def bullet_list() -> QIcon:
    c = _W()
    for y in (6, 12, 18):
        c.dot(4.5, y, 1.8, _blue()); c.line(9, y, 21, y, w=1.4)
    return c.done()


def numbered_list() -> QIcon:
    c = _W()
    for k, y in enumerate((5.5, 12, 18.5), 1):
        c.text((0, y - 5, 8, 10), str(k), size=8, bold=True, color=_blue())
        c.line(9, y, 21, y, w=1.4)
    return c.done()


def _align(widths) -> QIcon:
    c = _W()
    for k, (x1, x2) in enumerate(widths):
        c.line(x1, 5 + k * 4.6, x2, 5 + k * 4.6, w=1.4)
    return c.done()


def align_left() -> QIcon:
    return _align([(3, 21), (3, 14), (3, 21), (3, 12)])


def align_center() -> QIcon:
    return _align([(3, 21), (7, 17), (3, 21), (8, 16)])


def align_right() -> QIcon:
    return _align([(3, 21), (10, 21), (3, 21), (12, 21)])


def align_justify() -> QIcon:
    return _align([(3, 21)] * 4)


def formatting_marks() -> QIcon:
    return _letter("¶")


def gallery_more() -> QIcon:
    """The chevron that opens the rest of a gallery."""
    c = _W()
    c.poly([(5, 9), (12, 16), (19, 9)], closed=False, lw=2)
    return c.done()


def spell_check() -> QIcon:
    c = _W(); c.text((0, 0, 24, 15), "ABC", size=8.5, bold=True)
    c.poly([(5, 16.5), (9.5, 20.5), (19, 11.5)], color=_blue(), closed=False,
           lw=2)
    return c.done()


def spelling_list() -> QIcon:
    """The Spelling panel: a word underlined in red, then the list of
    the others."""
    c = _W(); c.text((0, 0, 24, 12), "abc", size=8, bold=True)
    c.poly([(4, 13.5), (6, 12), (8, 13.5), (10, 12), (12, 13.5), (14, 12),
            (16, 13.5), (18, 12), (20, 13.5)], color=QColor("#d8000c"),
           closed=False, lw=1.2)
    c.line(4, 17, 20, 17, _blue(), 1.4)
    c.line(4, 20.5, 15, 20.5, _blue(), 1.4)
    return c.done()


# ----- review -----

def comment() -> QIcon:
    c = _W()
    c.poly([(3, 4), (21, 4), (21, 16), (11, 16), (6.5, 20.5), (6.5, 16),
            (3, 16)], fill=_paper())
    c.line(6.5, 8.5, 17.5, 8.5, _blue(), 1.2)
    c.line(6.5, 11.8, 14, 11.8, _blue(), 1.2)
    return c.done()


def accept_change() -> QIcon:
    c = _W()
    c.poly([(4.5, 12.5), (9.5, 17.5), (19.5, 6.5)], closed=False,
           color=QColor("#107c10"), lw=2.4)
    return c.done()


def reject_change() -> QIcon:
    c = _W()
    c.line(6, 6, 18, 18, QColor("#c42b1c"), 2.4)
    c.line(18, 6, 6, 18, QColor("#c42b1c"), 2.4)
    return c.done()


def prev_comment() -> QIcon:
    c = _W()
    c.poly([(5, 4), (19, 4), (19, 13), (5, 13)], fill=_paper(), lw=1.2)
    c.poly([(7, 21), (12, 16), (17, 21)], color=_blue(), closed=False, lw=1.8)
    return c.done()


def next_comment() -> QIcon:
    c = _W()
    c.poly([(5, 11), (19, 11), (19, 20), (5, 20)], fill=_paper(), lw=1.2)
    c.poly([(7, 3), (12, 8), (17, 3)], color=_blue(), closed=False, lw=1.8)
    return c.done()


def history() -> QIcon:
    c = _W(); c.pen(_ink(), 1.5).brush(_paper())
    c.p.drawEllipse(QPointF(12.5, 12.5), 8.5, 8.5)
    c.line(12.5, 7.5, 12.5, 12.5, _blue(), 1.7)
    c.line(12.5, 12.5, 16, 14.5, _blue(), 1.7)
    return c.done()


def commit() -> QIcon:
    """Snapshot uploaded: a cloud with an up arrow."""
    return _cloud(up=True, arrow=_blue())


def overleaf_send() -> QIcon:
    return _cloud(up=True, arrow=_OVERLEAF_GREEN)


def overleaf_get() -> QIcon:
    return _cloud(up=False, arrow=_OVERLEAF_GREEN)


def overleaf_zip() -> QIcon:
    c = _W(); c.page(4, 2.5, 14, 19)
    for y in (5, 8, 11, 14):
        c.line(11, y, 13, y, _ink(), 1.4)
    c.line(19, 9, 19, 20, _OVERLEAF_GREEN, 1.8)
    c.poly([(16, 17), (19, 20), (22, 17)], color=_OVERLEAF_GREEN,
           closed=False, lw=1.8)
    return c.done()


_OVERLEAF_GREEN = QColor("#138a36")


def _cloud(up: bool, arrow: QColor) -> QIcon:
    c = _W(); c.pen(_ink(), 1.5).brush(_paper())
    path = QPainterPath(); path.moveTo(6.5, 18.5)
    path.cubicTo(1.5, 18.5, 1.5, 11, 6.5, 11)
    path.cubicTo(7.5, 5, 16.5, 5, 17.5, 10)
    path.cubicTo(22.5, 10, 22.5, 18.5, 17.5, 18.5)
    path.closeSubpath()
    c.p.drawPath(path)
    c.line(12, 20.5, 12, 11.5, arrow, 1.8)
    tip, back = (11.5, 14.5) if up else (20.5, 17.5)
    c.poly([(9, back), (12, tip), (15, back)], color=arrow, closed=False,
           lw=1.8)
    return c.done()


def _sync_arrows(p, colour: QColor, cx: float, cy: float, r: float,
                 w: float) -> None:
    """Two round arrows chasing each other (sync)."""
    p.setPen(QPen(colour, w, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.setBrush(Qt.NoBrush)
    box = QRectF(cx - r, cy - r, 2 * r, 2 * r)
    p.drawArc(box, 20 * 16, 140 * 16)
    p.drawArc(box, 200 * 16, 140 * 16)
    import math
    for ang, sgn in ((20, 1), (200, 1)):
        a = math.radians(ang)
        x, y = cx + r * math.cos(a), cy - r * math.sin(a)
        # the arrow head at the arc's start, pointing along the turn
        tx, ty = -math.sin(a), -math.cos(a)
        nx, ny = math.cos(a), -math.sin(a)
        s = 2.6
        p.drawPolyline([QPointF(x - tx * s + nx * s, y - ty * s + ny * s),
                        QPointF(x, y),
                        QPointF(x - tx * s - nx * s, y - ty * s - ny * s)])


def overleaf_sync() -> QIcon:
    """Sync with Overleaf: a cloud with two green round arrows."""
    c = _W(); c.pen(_ink(), 1.5).brush(_paper())
    path = QPainterPath(); path.moveTo(6.5, 19.5)
    path.cubicTo(1.5, 19.5, 1.5, 11, 6.5, 11)
    path.cubicTo(7.5, 4.5, 16.5, 4.5, 17.5, 10)
    path.cubicTo(22.5, 10, 22.5, 19.5, 17.5, 19.5)
    path.closeSubpath()
    c.p.drawPath(path)
    _sync_arrows(c.p, _OVERLEAF_GREEN, 12, 14.5, 3.6, 1.6)
    return c.done()


def overleaf_open() -> QIcon:
    """Open in Overleaf: a browser window with Overleaf's green leaf."""
    c = _W()
    c.rect(3, 5, 18, 15, fill=_paper())
    c.line(3, 8.5, 21, 8.5)
    path = QPainterPath(); path.moveTo(8, 18)
    path.cubicTo(8, 12, 12, 10, 17, 10.5)
    path.cubicTo(17, 15, 14, 18, 8, 18)
    c.p.setPen(Qt.NoPen); c.p.setBrush(_OVERLEAF_GREEN)
    c.p.drawPath(path)
    return c.done()


def overleaf_setup() -> QIcon:
    """Set up Overleaf: the account's key (its Git token)."""
    c = _W(); c.pen(_ink(), 1.5).brush(_paper())
    c.p.drawEllipse(QPointF(8, 12), 4.5, 4.5)
    c.line(12.5, 12, 21, 12, _OVERLEAF_GREEN, 1.8)
    c.line(18, 12, 18, 15.5, _OVERLEAF_GREEN, 1.8)
    c.line(21, 12, 21, 15, _OVERLEAF_GREEN, 1.8)
    c.dot(8, 12, 1.3, _ink())
    return c.done()


def overleaf_link() -> QIcon:
    """Link to an Overleaf project: two chain links, one green."""
    c = _W()
    c.pen(_ink(), 1.7)
    c.p.setBrush(Qt.NoBrush)
    c.p.drawRoundedRect(QRectF(2.5, 9, 11, 6), 3, 3)
    c.pen(_OVERLEAF_GREEN, 1.7)
    c.p.drawRoundedRect(QRectF(10.5, 9, 11, 6), 3, 3)
    return c.done()


def title_pdf() -> QIcon:
    """The title bar's Export PDF: a white page marked PDF."""
    px, p = _title_canvas()
    path = QPainterPath()
    path.moveTo(6, 3.5); path.lineTo(14.5, 3.5); path.lineTo(18.5, 7.5)
    path.lineTo(18.5, 20.5); path.lineTo(6, 20.5); path.closeSubpath()
    p.drawPath(path)
    f = p.font(); f.setPixelSize(6); f.setBold(True); p.setFont(f)
    p.drawText(QRectF(4, 10, 16, 8), Qt.AlignCenter, "PDF")
    p.end()
    return QIcon(px)


def title_zip() -> QIcon:
    """The title bar's Export as .zip: a white page with a zipper."""
    px, p = _title_canvas()
    path = QPainterPath()
    path.moveTo(6, 3.5); path.lineTo(14.5, 3.5); path.lineTo(18.5, 7.5)
    path.lineTo(18.5, 20.5); path.lineTo(6, 20.5); path.closeSubpath()
    p.drawPath(path)
    for y in (5.5, 8, 10.5, 13):
        p.drawLine(QPointF(11, y), QPointF(13, y))
    p.drawRect(QRectF(10.5, 14.5, 3, 3.5))
    p.end()
    return QIcon(px)


def export_zip() -> QIcon:
    """Export as .zip: a page with a zipper (Office style)."""
    c = _W(); c.page(4, 2.5, 14, 19)
    for y in (5, 8, 11, 14):
        c.line(10, y, 12, y, _ink(), 1.4)
    c.pen(_blue(), 1.4).brush(_paper())
    c.p.drawRect(QRectF(9.5, 15.5, 3, 3.5))
    return c.done()


def title_sync() -> QIcon:
    """The title bar's Sync (with Overleaf): white round arrows."""
    px, p = _title_canvas()
    _sync_arrows(p, QColor("#ffffff"), 12, 12, 6.5, 1.6)
    p.end()
    return QIcon(px)


def branch() -> QIcon:
    c = _W()
    c.line(7, 5, 7, 19, w=1.5)
    c.pen(_ink(), 1.5)
    path = QPainterPath(); path.moveTo(17, 8); path.cubicTo(17, 14, 7, 12, 7, 17)
    c.p.drawPath(path)
    for x, y in ((7, 5), (7, 19), (17, 7)):
        c.pen(_blue(), 1.5).brush(_paper())
        c.p.drawEllipse(QPointF(x, y), 2.2, 2.2)
    return c.done()


# ----- compile -----

def compile_pdf() -> QIcon:
    c = _W(); c.page(3, 2.5, 13, 18)
    c.poly([(13, 11), (21.5, 16), (13, 21)], color=QColor("#107c10"),
           fill=QColor("#107c10"), lw=1)
    return c.done()


def auto_compile_on() -> QIcon:
    c = _W(); c.pen(QColor("#107c10"), 1.8)
    c.p.drawArc(QRectF(4, 4, 16, 16), 60 * 16, 290 * 16)
    c.poly([(16, 2.5), (19.5, 6), (15, 8)], color=QColor("#107c10"),
           fill=QColor("#107c10"), lw=1)
    c.dot(12, 12, 2, QColor("#107c10"))
    return c.done()


def auto_compile_off() -> QIcon:
    c = _W(); c.pen(_ink(), 1.8)
    c.p.drawArc(QRectF(4, 4, 16, 16), 60 * 16, 290 * 16)
    c.line(4, 20, 20, 4, QColor("#c42b1c"), 1.8)
    return c.done()


def compile_no_images() -> QIcon:
    c = _W(); _picture(c)
    c.line(3, 21, 21, 3, QColor("#c42b1c"), 1.8)
    return c.done()


def compile_range() -> QIcon:
    c = _W(); c.page(5, 2.5, 14, 19)
    c.fillrect(6, 8, 12, 7, _tint())
    c.line(3, 8, 21, 8, _blue(), 1.4); c.line(3, 15, 21, 15, _blue(), 1.4)
    return c.done()


# ----- insert -----

def _picture(c: _W) -> None:
    c.rect(3, 4.5, 18, 15, fill=_paper())
    c.poly([(4.5, 18), (10, 11), (14, 15.5), (16.5, 13), (19.5, 18)],
           color=_blue(), fill=_tint(), lw=1.2)
    c.dot(16, 8.5, 1.8, QColor("#f2b01e"))


def figure() -> QIcon:
    c = _W(); _picture(c)
    return c.done()


def table() -> QIcon:
    c = _W()
    c.rect(3, 4, 18, 16, fill=_paper(), r=1)
    c.fillrect(3.8, 4.8, 16.4, 4, _tint())
    c.line(3, 9, 21, 9, w=1); c.line(3, 14.5, 21, 14.5, w=1)
    c.line(9, 4, 9, 20, w=1); c.line(15, 4, 15, 20, w=1)
    return c.done()


def drawing() -> QIcon:
    c = _W()
    c.pen(_blue(), 1.5).brush(_tint())
    c.p.drawEllipse(QRectF(3, 3, 9, 9))
    c.rect(11, 11, 10, 9, color=_ink(), fill=_paper(), r=0.8)
    c.poly([(5, 21), (9, 14), (13, 21)], color=_ink(), fill=_paper())
    return c.done()


def flowchart_builder() -> QIcon:
    c = _W()
    c.rect(7, 2.5, 10, 5, fill=_tint(), color=_blue(), r=1)
    c.line(12, 7.5, 12, 10.5, w=1.2)
    c.poly([(12, 10.5), (16.5, 13.5), (12, 16.5), (7.5, 13.5)], fill=_paper())
    c.line(12, 16.5, 12, 18.5, w=1.2)
    c.rect(7, 18.5, 10, 3.5, fill=_tint(), color=_blue(), r=1)
    return c.done()


def link() -> QIcon:
    c = _W(); c.pen(_blue(), 1.8).brush(Qt.NoBrush)
    c.p.drawRoundedRect(QRectF(2.5, 8.5, 11, 7), 3.5, 3.5)
    c.pen(_ink(), 1.8)
    c.p.drawRoundedRect(QRectF(10.5, 8.5, 11, 7), 3.5, 3.5)
    return c.done()


def footnote() -> QIcon:
    c = _W(); c.text((0, 0, 17, 15), "ab", size=11)
    c.text((14, 0, 9, 9), "1", size=7.5, bold=True, color=_blue())
    c.line(3, 17, 11, 17, w=1)
    c.line(3, 20.5, 20, 20.5, _blue(), 1.2)
    return c.done()


def citation() -> QIcon:
    c = _W()
    c.rect(4, 3, 15, 18, fill=_tint(), color=_blue(), r=1)
    c.line(7, 3, 7, 21, _blue(), 1.2)
    c.text((7, 4, 12, 15), "“”", size=13, bold=True, color=_blue(),
           family="Georgia")
    return c.done()


def manage_references() -> QIcon:
    """The document's references: a list of entries and a magnifier."""
    c = _W()
    c.rect(3, 3, 14, 18, fill=_tint(), color=_blue(), r=1)
    for y in (7.5, 11, 14.5):
        c.line(6, y, 14, y, _blue(), 1.2)
    c.rect(13.5, 12.5, 7.5, 7.5, color=_fg(), fill=_paper(), r=3.75, lw=1.3)
    c.line(19.8, 19.6, 22.5, 22.3, _fg(), 1.8)
    return c.done()


def cross_ref() -> QIcon:
    c = _W()
    c.poly([(6, 3), (18, 3), (18, 21), (12, 16.5), (6, 21)], fill=_tint(),
           color=_blue())
    c.line(9, 8, 15, 8, w=1)
    return c.done()


def math_inline() -> QIcon:
    c = _W(); c.text((0, 0, 24, 22), "π", size=17, color=_blue(),
                     family="Georgia")
    return c.done()


def math_block() -> QIcon:
    c = _W()
    c.rect(2.5, 4.5, 19, 15, fill=_paper())
    c.text((2.5, 4.5, 19, 14), "π", size=13, color=_blue(),
           family="Georgia")
    return c.done()


def symbol() -> QIcon:
    return _letter("Ω", size=17, family="Georgia")


def equation_builder() -> QIcon:
    c = _W()
    c.text((1, 0, 22, 13), "x", size=10, italic=True, family="Georgia",
           color=_blue())
    c.line(5, 12, 19, 12, w=1.3)
    c.text((1, 12, 22, 12), "y", size=10, italic=True, family="Georgia",
           color=_blue())
    c.rect(2, 2, 20, 20, color=_ink(), r=2, lw=1)
    return c.done()


def chemistry() -> QIcon:
    c = _W()
    c.poly([(9, 3), (15, 3)], closed=False, lw=1.5)
    c.poly([(10, 3), (10, 9), (4.5, 19.5), (5.5, 21), (18.5, 21),
            (19.5, 19.5), (14, 9), (14, 3)], fill=_paper(), closed=False)
    c.poly([(7, 15), (17, 15), (19, 19.5), (5, 19.5)], color=_blue(),
           fill=_tint(), lw=0.8)
    return c.done()


def chemfig_structure() -> QIcon:
    import math
    c = _W()
    pts = [(12 + 8 * math.cos(math.radians(90 + 60 * k)),
            12 + 8 * math.sin(math.radians(90 + 60 * k))) for k in range(6)]
    c.poly(pts, fill=_paper())
    inner = [(12 + 5 * math.cos(math.radians(90 + 60 * k)),
              12 + 5 * math.sin(math.radians(90 + 60 * k))) for k in range(6)]
    for k in (0, 2, 4):
        c.line(*inner[k], *inner[k + 1], _blue(), 1.3)
    return c.done()


def _columns(n: int) -> QIcon:
    c = _W(); c.rect(3, 3, 18, 18, fill=_paper(), r=1, lw=1.2)
    gap = 1.8
    w = (14 - gap * (n - 1)) / n
    for k in range(n):
        x = 5 + k * (w + gap)
        for y in (6.5, 9.5, 12.5, 15.5, 18.5):
            c.line(x, y, x + w, y, _blue(), 1)
    return c.done()


def one_column() -> QIcon:
    return _columns(1)


def two_columns() -> QIcon:
    return _columns(2)


def three_columns() -> QIcon:
    return _columns(3)


def page_break() -> QIcon:
    c = _W()
    c.poly([(5, 2.5), (19, 2.5), (19, 9), (5, 9)], fill=_paper(), closed=False)
    c.poly([(5, 21.5), (5, 15), (19, 15), (19, 21.5)], fill=_paper(),
           closed=False)
    c.pen(_blue(), 1.3)
    c.p.setPen(QPen(_blue(), 1.3, Qt.DashLine))
    c.p.drawLine(QPointF(2, 12), QPointF(22, 12))
    return c.done()


def horizontal_rule() -> QIcon:
    c = _W()
    c.line(4, 6, 20, 6, w=1); c.line(4, 18, 20, 18, w=1)
    c.line(2.5, 12, 21.5, 12, _blue(), 2)
    return c.done()


# ----- view -----

def zoom_in() -> QIcon:
    c = _W(); c.pen(_ink(), 1.6).brush(_paper())
    c.p.drawEllipse(QPointF(10, 10), 6.5, 6.5)
    c.line(15, 15, 21, 21, w=2)
    c.line(7, 10, 13, 10, _blue(), 1.6); c.line(10, 7, 10, 13, _blue(), 1.6)
    return c.done()


def zoom_out() -> QIcon:
    c = _W(); c.pen(_ink(), 1.6).brush(_paper())
    c.p.drawEllipse(QPointF(10, 10), 6.5, 6.5)
    c.line(15, 15, 21, 21, w=2)
    c.line(7, 10, 13, 10, _blue(), 1.6)
    return c.done()


def fit_width() -> QIcon:
    c = _W(); c.rect(6, 3, 12, 18, fill=_paper(), r=1, lw=1.2)
    c.line(2, 12, 22, 12, _blue(), 1.5)
    c.poly([(5, 9.5), (2, 12), (5, 14.5)], color=_blue(), closed=False)
    c.poly([(19, 9.5), (22, 12), (19, 14.5)], color=_blue(), closed=False)
    return c.done()


def heading(level: int) -> QIcon:
    c = _W()
    c.text((0, 0, 24, 23), f"H{level}", size={1: 14, 2: 13, 3: 12}.get(level, 11),
           bold=True, color=_blue())
    return c.done()


# ----- clipboard -----

def paste() -> QIcon:
    c = _W()
    c.rect(4, 4.5, 14, 17, fill=QColor("#c8a76a") if not _dark else QColor("#8a7040"), r=1.5)
    c.rect(8, 2.5, 6, 4, fill=_paper(), r=1)
    c.page(10, 9, 11, 13, 3)
    c.line(12, 15, 18, 15, _blue(), 1); c.line(12, 17.5, 16.5, 17.5, _blue(), 1)
    return c.done()


def cut() -> QIcon:
    c = _W()
    c.line(8, 3, 15.5, 15, w=1.6); c.line(16, 3, 8.5, 15, w=1.6)
    c.pen(_blue(), 1.6).brush(_paper())
    c.p.drawEllipse(QPointF(7, 18), 3, 3)
    c.p.drawEllipse(QPointF(17, 18), 3, 3)
    return c.done()


def copy() -> QIcon:
    c = _W()
    c.page(8, 2.5, 12, 15, 3)
    c.page(4, 6.5, 12, 15, 3)
    return c.done()


# ----- contextual tabs: table, picture, equation, page setup -----

def _grid(c: _W, x=3, y=7, w=14, h=14) -> None:
    c.rect(x, y, w, h, fill=_paper(), r=0.8, lw=1.2)
    c.line(x, y + h / 2, x + w, y + h / 2, w=0.9)
    c.line(x + w / 2, y, x + w / 2, y + h, w=0.9)


def _plus(c: _W, x, y) -> None:
    c.line(x - 3, y, x + 3, y, _blue(), 1.8); c.line(x, y - 3, x, y + 3, _blue(), 1.8)


def _cross(c: _W, x, y) -> None:
    red = QColor("#c42b1c")
    c.line(x - 2.8, y - 2.8, x + 2.8, y + 2.8, red, 1.8)
    c.line(x + 2.8, y - 2.8, x - 2.8, y + 2.8, red, 1.8)


def table_row_above() -> QIcon:
    c = _W(); _grid(c, 3, 9, 18, 12)
    c.fillrect(3.8, 9.8, 16.4, 5, _tint()); _plus(c, 12, 4.5)
    return c.done()


def table_row_below() -> QIcon:
    c = _W(); _grid(c, 3, 3, 18, 12)
    c.fillrect(3.8, 9.5, 16.4, 4.8, _tint()); _plus(c, 12, 19.5)
    return c.done()


def table_col_left() -> QIcon:
    c = _W(); _grid(c, 9, 3, 12, 18)
    c.fillrect(9.8, 3.8, 5, 16.4, _tint()); _plus(c, 4.5, 12)
    return c.done()


def table_col_right() -> QIcon:
    c = _W(); _grid(c, 3, 3, 12, 18)
    c.fillrect(9.5, 3.8, 4.8, 16.4, _tint()); _plus(c, 19.5, 12)
    return c.done()


def table_delete_row() -> QIcon:
    c = _W(); _grid(c, 3, 3, 14, 14)
    c.fillrect(3.8, 3.8, 12.4, 6.4, QColor("#f6d5d1")); _cross(c, 19, 19)
    return c.done()


def table_delete_col() -> QIcon:
    c = _W(); _grid(c, 3, 3, 14, 14)
    c.fillrect(3.8, 3.8, 6.4, 12.4, QColor("#f6d5d1")); _cross(c, 19, 19)
    return c.done()


def table_delete() -> QIcon:
    c = _W(); _grid(c, 3, 3, 14, 14); _cross(c, 19, 19)
    return c.done()


def table_style_plain() -> QIcon:
    c = _W(); c.rect(3, 4, 18, 16, fill=_paper(), r=0.5, lw=1.2)
    for y in (9, 14.5):
        c.line(3, y, 21, y, w=1)
    c.line(9, 4, 9, 20, w=1); c.line(15, 4, 15, 20, w=1)
    return c.done()


def table_style_booktabs() -> QIcon:
    c = _W()
    c.line(3, 4.5, 21, 4.5, w=2); c.line(3, 9, 21, 9, w=1)
    c.line(3, 19.5, 21, 19.5, w=2)
    for y in (12, 15.5):
        c.line(5, y, 10, y, _blue(), 1); c.line(14, y, 19, y, _blue(), 1)
    return c.done()


def picture_delete() -> QIcon:
    c = _W()
    c.rect(2.5, 3.5, 15, 12.5, fill=_paper())
    c.poly([(4, 14.5), (8.5, 9), (12, 12.5), (16, 14.5)], color=_blue(),
           fill=_tint(), lw=1)
    _cross(c, 19, 19)
    return c.done()


def picture_edit() -> QIcon:
    c = _W()
    c.rect(2.5, 3.5, 15, 12.5, fill=_paper())
    c.poly([(19.5, 9.5), (22, 12), (13, 21), (10, 21.5), (10.5, 18.5)],
           color=_blue(), fill=_tint(), lw=1.3)
    return c.done()


def picture_width(frac: float) -> QIcon:
    c = _W()
    c.rect(2, 5, 20, 14, color=QColor("#999"), r=0.5, lw=0.8)
    w = 18 * frac
    c.rect(12 - w / 2, 8, w, 8, color=_blue(), fill=_tint(), r=0.5, lw=1)
    return c.done()


def equation_numbered() -> QIcon:
    c = _W(); c.text((0, 0, 15, 24), "π", size=13, color=_blue(),
                     family="Georgia")
    c.text((12, 0, 12, 24), "(1)", size=7.5)
    return c.done()


def equation_delete() -> QIcon:
    c = _W(); c.text((0, 0, 17, 22), "π", size=15, color=_blue(),
                     family="Georgia")
    _cross(c, 19, 19)
    return c.done()


def page_size() -> QIcon:
    c = _W(); c.page(6, 2.5, 12, 18, 3.5)
    c.line(3.5, 3, 3.5, 20.5, _blue(), 1); c.line(8, 22.5, 16, 22.5, _blue(), 1)
    return c.done()


def page_margins() -> QIcon:
    c = _W(); c.rect(4, 2.5, 16, 19.5, fill=_paper(), r=0.5, lw=1.2)
    c.p.setPen(QPen(_blue(), 1, Qt.DashLine)); c.p.setBrush(Qt.NoBrush)
    c.p.drawRect(QRectF(7, 5.5, 10, 13.5))
    return c.done()


def paper_thumb(w_in: float, h_in: float) -> QIcon:
    """A sheet drawn to the paper's real proportions."""
    c = _W()
    s = 19 / max(w_in, h_in)
    w, h = w_in * s, h_in * s
    c.page(12 - w / 2, 12 - h / 2, w, h, 3)
    return c.done()


# ----- view tab -----

def page_view() -> QIcon:
    c = _W(); c.page(5, 2.5, 14, 19)
    c.text((5, 5, 14, 9), "Aa", size=7.5, bold=True, color=_blue())
    for y in (15, 17.5):
        c.line(7.5, y, 16.5, y, w=1)
    return c.done()


def console_view() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, fill=QColor("#1e1e1e"), r=1.5)
    c.poly([(6, 9), (9, 12), (6, 15)], color=QColor("#7ec27e"),
           closed=False, lw=1.5)
    c.line(11, 15, 17, 15, QColor("#d4d4d4"), 1.4)
    return c.done()


def pdf_detach() -> QIcon:
    c = _W()
    c.rect(2.5, 6, 13, 15, fill=_paper(), r=1)
    c.rect(9, 3, 12.5, 10, color=_blue(), fill=_tint(), r=1)
    c.line(13, 11, 19, 5, _blue(), 1.5)
    c.poly([(15.5, 5), (19, 5), (19, 8.5)], color=_blue(), closed=False)
    return c.done()


def theorem() -> QIcon:
    c = _W(); c.rect(3, 3.5, 18, 17, fill=_paper(), r=1.2)
    c.text((5, 4.5, 15, 8), "Thm", size=6.5, bold=True, color=_blue(),
           align=Qt.AlignLeft | Qt.AlignVCenter)
    for y in (14, 17):
        c.line(5.5, y, 18.5, y, w=1)
    return c.done()


def caption() -> QIcon:
    c = _W()
    c.rect(4, 3, 16, 11, fill=_paper(), r=0.8)
    c.poly([(5.5, 12.5), (10, 7.5), (13, 10.5), (18.5, 12.5)],
           color=_blue(), fill=_tint(), lw=1)
    c.line(4, 17.5, 20, 17.5, _blue(), 1.6)
    c.line(6.5, 20.5, 17.5, 20.5, w=1.1)
    return c.done()


# ----- Table Design / Table Layout -----

def _mini_table(c: _W, rows=4, cols=3, x=2.5, y=3.5, w=19, h=17,
                lines="h", header=True, stripes=False) -> None:
    rh, cw = h / rows, w / cols
    if header:
        c.fillrect(x, y, w, rh, _tint())
    if stripes:
        for r in range(2, rows, 2):
            c.fillrect(x, y + r * rh, w, rh, QColor("#e9eef7"))
    if lines in ("h", "grid", "book"):
        for r in range(rows + 1):
            heavy = lines == "book" and r in (0, rows)
            if lines == "book" and 1 < r < rows:
                continue
            c.line(x, y + r * rh, x + w, y + r * rh,
                   w=1.6 if heavy else 0.9)
    if lines == "grid":
        for k in range(cols + 1):
            c.line(x + k * cw, y, x + k * cw, y + h, w=0.9)
    for r in range(rows):
        for k in range(cols):
            c.line(x + k * cw + 1.5, y + r * rh + rh / 2,
                   x + (k + 1) * cw - 1.5, y + r * rh + rh / 2,
                   _blue() if (header and r == 0) else QColor("#9a9a9a"), 0.8)


def table_style_icon(style: str) -> QIcon:
    c = _W()
    _mini_table(c, lines={"": "h", "grid": "grid", "plain": "none",
                          "booktabs": "book", "striped": "book"}[style],
                stripes=style == "striped")
    return c.done()


def table_merge() -> QIcon:
    c = _W(); c.rect(2.5, 5, 19, 14, fill=_paper(), r=0.6, lw=1.2)
    c.poly([(5, 12), (8, 9.5), (8, 14.5)], color=_blue(), fill=_blue(), lw=1)
    c.poly([(19, 12), (16, 9.5), (16, 14.5)], color=_blue(), fill=_blue(), lw=1)
    c.line(8, 12, 16, 12, _blue(), 1.4)
    return c.done()


def table_split() -> QIcon:
    c = _W(); c.rect(2.5, 5, 19, 14, fill=_paper(), r=0.6, lw=1.2)
    c.line(12, 5, 12, 19, w=1.2)
    c.poly([(4.5, 12), (8, 9.5), (8, 14.5)], color=_blue(), fill=_blue(), lw=1)
    c.poly([(19.5, 12), (16, 9.5), (16, 14.5)], color=_blue(), fill=_blue(), lw=1)
    return c.done()


def sort_icon(descending: bool = False) -> QIcon:
    c = _W()
    top, bottom = ("Z", "A") if descending else ("A", "Z")
    c.text((2, 1, 10, 11), top, size=9, bold=True, color=_blue())
    c.text((2, 12, 10, 11), bottom, size=9, bold=True)
    c.line(16, 4, 16, 20, w=1.5)
    c.poly([(12.5, 16.5), (16, 20.5), (19.5, 16.5)], closed=False, lw=1.5)
    return c.done()


def shading_icon(color: str = "#ffeb3b") -> QIcon:
    c = _W()
    c.poly([(9, 3), (19, 13), (12, 20), (2, 10)], fill=_paper(), lw=1.3)
    c.p.setPen(Qt.NoPen); c.p.setBrush(QColor("#3aa0ff"))
    c.p.drawEllipse(QPointF(20, 17), 2, 2.5)
    c.fillrect(2, 21, 20, 2.5, QColor(color))
    return c.done()


def header_row() -> QIcon:
    c = _W(); _mini_table(c, rows=4, cols=3)
    return c.done()


def repeat_header() -> QIcon:
    c = _W()
    _mini_table(c, rows=2, cols=3, x=2.5, y=2, w=19, h=8)
    _mini_table(c, rows=2, cols=3, x=2.5, y=13.5, w=19, h=8)
    return c.done()


# ----- help tab -----

def help_icon() -> QIcon:
    c = _W(); c.pen(_blue(), 1.6).brush(_paper())
    c.p.drawEllipse(QPointF(12, 12), 9, 9)
    c.text((3, 3, 18, 18), "?", size=13, bold=True, color=_blue())
    return c.done()


def keyboard_icon() -> QIcon:
    c = _W(); c.rect(2, 6, 20, 12, fill=_paper(), r=2)
    for y in (9.5, 12.5):
        for x in range(5, 20, 3):
            c.fillrect(x - 0.9, y - 0.9, 1.8, 1.8, _ink())
    c.line(8, 15.5, 16, 15.5, _blue(), 1.6)
    return c.done()


def welcome_icon() -> QIcon:
    c = _W()
    c.poly([(3, 11.5), (12, 3.5), (21, 11.5)], closed=False, lw=1.6)
    c.poly([(5.5, 10), (5.5, 20.5), (18.5, 20.5), (18.5, 10)],
           fill=_paper(), closed=False)
    c.rect(10, 14, 4, 6.5, color=_blue(), fill=_tint(), r=0.5, lw=1.2)
    return c.done()


def update_icon() -> QIcon:
    c = _W(); c.pen(_blue(), 1.8)
    c.p.drawArc(QRectF(4, 4, 16, 16), 100 * 16, 300 * 16)
    c.line(12, 7.5, 12, 15.5, _ink(), 1.6)
    c.poly([(9, 12.5), (12, 15.5), (15, 12.5)], closed=False, lw=1.6)
    return c.done()


def about_icon() -> QIcon:
    c = _W(); c.pen(_ink(), 1.5).brush(_paper())
    c.p.drawEllipse(QPointF(12, 12), 9, 9)
    c.dot(12, 7.5, 1.3, _blue())
    c.line(12, 11, 12, 17, _blue(), 2)
    return c.done()


# =====================================================================
# PowerPoint's own ribbon icons, in the same Fluent style as above
# ---------------------------------------------------------------------
# These are the slide-specific commands KherveTeX has no icon for (New
# Slide, Arrange, Shapes, Slide Show, the views…). They replace the
# older thin drawings earlier in this file, so every ribbon button reads
# as one set: grey outlines, the Office blue for the meaningful part, a
# single light fill and PowerPoint's green "+" for "new".
# =====================================================================

def _green() -> QColor:
    return QColor("#5fc35f") if _dark else QColor("#3a9a3a")


def _red() -> QColor:
    return QColor("#ff6b5b") if _dark else QColor("#c42b1c")


def _slide(c: _W, x=2.5, y=5, w=19, h=14, layout: bool = True) -> None:
    """A landscape slide, with a title line and two body lines."""
    c.rect(x, y, w, h, fill=_paper(), r=1)
    if layout:
        c.line(x + 3.5, y + 4, x + w - 3.5, y + 4, _blue(), 1.6)
        c.line(x + 3.5, y + 7.5, x + w - 6, y + 7.5, w=1)
        c.line(x + 3.5, y + 10, x + w - 8, y + 10, w=1)


def _plus_badge(c: _W, x, y, color=None) -> None:
    col = color or _green()
    c.line(x - 3, y, x + 3, y, col, 1.8)
    c.line(x, y - 3, x, y + 3, col, 1.8)


def slide_add() -> QIcon:
    c = _W(); _slide(c, 4.5, 7, 17, 13)
    _plus_badge(c, 5, 5)
    return c.done()


def slide_remove() -> QIcon:
    c = _W(); _slide(c, 2.5, 4, 17, 13)
    c.line(15, 15, 21, 21, _red(), 1.8); c.line(21, 15, 15, 21, _red(), 1.8)
    return c.done()


def slide_number() -> QIcon:
    c = _W(); _slide(c, layout=False)
    c.line(6, 9, 15, 9, w=1); c.line(6, 12, 12, 12, w=1)
    c.text((13, 12.5, 8, 6.5), "#", size=7, bold=True, color=_blue())
    return c.done()


def header_footer() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, fill=_paper(), r=1)
    c.fillrect(3.3, 4.8, 17.4, 2.6, _tint())
    c.fillrect(3.3, 16.6, 17.4, 2.6, _tint())
    c.line(5, 18, 9, 18, _blue(), 1.2); c.line(10.5, 18, 13.5, 18, _blue(), 1.2)
    c.line(17, 18, 19, 18, _blue(), 1.2)
    c.line(6, 11, 18, 11, w=1); c.line(6, 13.5, 14, 13.5, w=1)
    return c.done()


def date_time() -> QIcon:
    c = _W(); c.rect(3, 4.5, 18, 16, fill=_paper(), r=1.5)
    c.fillrect(3.8, 5.3, 16.4, 3.7, _blue())
    c.line(7.5, 3, 7.5, 6.5, w=1.6); c.line(16.5, 3, 16.5, 6.5, w=1.6)
    for yy in (12, 16):
        for xx in (7, 10.5, 14, 17.5):
            c.dot(xx, yy, 1.0)
    return c.done()


def text_box() -> QIcon:
    c = _W()
    c.pen(_ink(), 1.1).brush(_paper())
    c.p.setPen(QPen(_ink(), 1.1, Qt.DashLine))
    c.p.drawRect(QRectF(2.5, 3.5, 19, 17))
    c.text((3.5, 4, 9, 11), "A", size=11, bold=True, color=_blue())
    c.line(12.5, 8, 19, 8, w=1); c.line(12.5, 11.5, 19, 11.5, w=1)
    c.line(5, 15.5, 19, 15.5, w=1)
    return c.done()


def text_tool() -> QIcon:
    c = _W()
    c.text((2, 1, 20, 21), "A", size=20, color=_blue())
    return c.done()


def image_box() -> QIcon:
    c = _W(); _picture(c)
    return c.done()


def video_box() -> QIcon:
    c = _W(); c.rect(2.5, 5, 19, 14, fill=_paper(), r=1.5)
    c.poly([(10, 8.5), (16, 12), (10, 15.5)], color=_blue(), fill=_blue(),
           lw=1)
    return c.done()


def templates_icon() -> QIcon:
    c = _W()
    c.rect(2.5, 4, 8.5, 6.5, color=_blue(), fill=_tint(), r=0.8, lw=1.2)
    c.rect(13, 4, 8.5, 6.5, fill=_paper(), r=0.8, lw=1.2)
    c.rect(2.5, 13.5, 8.5, 6.5, fill=_paper(), r=0.8, lw=1.2)
    c.rect(13, 13.5, 8.5, 6.5, fill=_paper(), r=0.8, lw=1.2)
    return c.done()


def theme_palette() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, fill=_paper(), r=1)
    c.text((3.5, 4.5, 17, 10), "Aa", size=9.5, bold=True, color=_ink())
    for i, col in enumerate(("#156082", "#E97132", "#196B24", "#0F9ED5")):
        c.fillrect(4.5 + i * 3.9, 15, 3.4, 2.8, QColor(col))
    return c.done()


def delete_box() -> QIcon:
    c = _W()
    c.line(4, 6.5, 20, 6.5); c.poly([(9.5, 6.5), (10, 3.5), (14, 3.5),
                                       (14.5, 6.5)], closed=False)
    c.poly([(6, 6.5), (7.2, 20.5), (16.8, 20.5), (18, 6.5)], fill=_paper(),
           closed=False)
    c.line(6, 6.5, 18, 6.5)
    c.line(10, 10, 10.3, 17, _red(), 1.2); c.line(14, 10, 13.7, 17, _red(), 1.2)
    return c.done()


def clear_all() -> QIcon:
    c = _W()
    c.poly([(4, 15), (12.5, 6.5), (19, 13), (13, 19), (8, 19)],
           fill=_paper())
    c.poly([(4, 15), (8.5, 10.5), (15, 17), (13, 19), (8, 19)],
           color=_ink(), fill=QColor("#f4b6c2"))
    c.line(13, 20.5, 21, 20.5, w=1.2)
    return c.done()


eraser = clear_all


def prev_slide() -> QIcon:
    c = _W(); c.poly([(6, 15), (12, 9), (18, 15)], closed=False, lw=1.8)
    return c.done()


def next_slide() -> QIcon:
    c = _W(); c.poly([(6, 9), (12, 15), (18, 9)], closed=False, lw=1.8)
    return c.done()


def toggle_navigator() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, fill=_paper(), r=1.5)
    c.fillrect(3.3, 4.8, 5.7, 14.4, _tint())
    c.line(9, 4, 9, 20, w=1.2)
    for yy in (7.5, 11.5, 15.5):
        c.rect(4.5, yy, 3.2, 2.4, color=_blue(), r=0.3, lw=0.9)
    return c.done()


def pdf_side_panel() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, fill=_paper(), r=1.5)
    c.fillrect(15, 4.8, 5.7, 14.4, _tint())
    c.line(15, 4, 15, 20, w=1.2)
    c.text((14.5, 9, 7, 6), "PDF", size=4.5, bold=True, color=_red())
    return c.done()


def select_cursor() -> QIcon:
    c = _W()
    c.poly([(7, 3.5), (7, 18.5), (10.5, 15), (13, 20.5), (15.5, 19.5),
            (13, 14), (18, 14)], fill=_paper(), lw=1.3)
    return c.done()


def arrow_tool() -> QIcon:
    c = _W(); c.line(4.5, 19.5, 18, 6, w=1.6)
    c.poly([(19.5, 4.5), (12.5, 6.5), (17.5, 11.5)], fill=_ink(), lw=1)
    return c.done()


def line_tool() -> QIcon:
    c = _W(); c.line(4.5, 19.5, 19.5, 4.5, w=1.6)
    return c.done()


def rect_tool() -> QIcon:
    c = _W(); c.rect(3, 6, 18, 12, color=_blue(), fill=_tint(), r=1)
    return c.done()


def ellipse_tool() -> QIcon:
    c = _W(); c.pen(_blue(), 1.5).brush(_tint())
    c.p.drawEllipse(QRectF(3, 5, 18, 14))
    return c.done()


def pen() -> QIcon:
    c = _W()
    c.poly([(5, 19), (6, 15), (16.5, 4.5), (19.5, 7.5), (9, 18)],
           fill=_paper(), lw=1.3)
    c.line(14.5, 6.5, 17.5, 9.5, _blue(), 1.4)
    c.poly([(5, 19), (6, 15), (9, 18)], fill=_ink(), lw=1)
    return c.done()


def grid() -> QIcon:
    c = _W(); c.rect(3, 3, 18, 18, fill=_paper(), r=1)
    for k in (7.5, 12, 16.5):
        c.line(k, 3, k, 21, _blue(), 0.9); c.line(3, k, 21, k, _blue(), 0.9)
    return c.done()


grid_icon = grid


def snap_icon() -> QIcon:
    c = _W()
    for k in (5, 12, 19):
        c.line(k, 3, k, 21, _ink(), 0.8); c.line(3, k, 21, k, _ink(), 0.8)
    c.rect(8.5, 8.5, 7, 7, color=_blue(), fill=_tint(), r=0.5, lw=1.4)
    c.dot(12, 12, 1.6, _blue())
    return c.done()


def crop_reset() -> QIcon:
    c = _W()
    c.poly([(7, 2.5), (7, 17), (21.5, 17)], closed=False, lw=1.6)
    c.poly([(2.5, 7), (17, 7), (17, 21.5)], closed=False, lw=1.6)
    c.fillrect(7.8, 7.8, 8.4, 8.4, _tint())
    return c.done()


def remove_bg() -> QIcon:
    c = _W(); c.rect(3, 4.5, 18, 15, fill=_paper())
    for i in range(4):
        for j in range(3):
            if (i + j) % 2 == 0:
                c.fillrect(4 + i * 4.2, 5.5 + j * 4.5, 4.2, 4.5,
                           QColor("#d0d0d0"))
    c.poly([(9, 18.5), (12, 10.5), (15, 18.5)], color=_blue(), fill=_tint(),
           lw=1.2)
    c.p.setPen(Qt.NoPen); c.p.setBrush(_tint())
    c.dot(12, 9, 2.3, _blue())
    return c.done()


def _turn(c: _W, cw: bool) -> None:
    path = QPainterPath()
    rect = QRectF(5, 5, 14, 14)
    if cw:
        path.arcMoveTo(rect, 150); path.arcTo(rect, 150, -270)
    else:
        path.arcMoveTo(rect, 30); path.arcTo(rect, 30, 270)
    c.pen(_ink(), 1.6).brush(None); c.p.drawPath(path)
    end = path.currentPosition()
    sx = -1 if cw else 1
    c.poly([(end.x() - 3.5 * sx, end.y() - 2.5), (end.x() + 0.5 * sx,
            end.y() + 0.5), (end.x() - 3.5 * sx, end.y() + 3.5)],
           closed=False, color=_blue(), lw=1.6)


def rotate_left() -> QIcon:
    c = _W(); _turn(c, cw=False)
    return c.done()


def rotate_right() -> QIcon:
    c = _W(); _turn(c, cw=True)
    return c.done()


def refresh() -> QIcon:
    c = _W()
    path = QPainterPath(); rect = QRectF(4.5, 4.5, 15, 15)
    path.arcMoveTo(rect, 60); path.arcTo(rect, 60, 300)
    c.pen(_blue(), 1.8).brush(None); c.p.drawPath(path)
    c.poly([(16, 3), (19.5, 6), (15.5, 8.5)], closed=False, color=_blue(),
           lw=1.8)
    return c.done()


def _stack(c: _W, blue_front: bool) -> None:
    back, front = (_paper(), _tint()) if blue_front else (_tint(), _paper())
    c.rect(3, 3, 11, 11, color=_blue() if not blue_front else _ink(),
           fill=back, r=1)
    c.rect(10, 10, 11, 11, color=_blue() if blue_front else _ink(),
           fill=front, r=1)


def raise_box() -> QIcon:
    c = _W(); _stack(c, True)
    return c.done()


def lower_box() -> QIcon:
    c = _W()
    c.rect(10, 10, 11, 11, color=_blue(), fill=_tint(), r=1)
    c.rect(3, 3, 11, 11, fill=_paper(), r=1)
    return c.done()


def to_front() -> QIcon:
    c = _W()
    c.rect(2.5, 2.5, 9, 9, fill=_paper(), r=1)
    c.rect(12.5, 12.5, 9, 9, fill=_paper(), r=1)
    c.rect(7, 7, 10, 10, color=_blue(), fill=_tint(), r=1)
    return c.done()


def to_back() -> QIcon:
    c = _W()
    c.rect(7, 7, 10, 10, color=_blue(), fill=_tint(), r=1)
    c.rect(2.5, 2.5, 9, 9, fill=_paper(), r=1)
    c.rect(12.5, 12.5, 9, 9, fill=_paper(), r=1)
    return c.done()


def play() -> QIcon:
    c = _W(); _slide(c, 2.5, 4, 19, 14, layout=False)
    c.poly([(10, 7.5), (15.5, 11), (10, 14.5)], color=_blue(), fill=_blue(),
           lw=1)
    c.line(12, 18, 12, 21); c.line(8.5, 21, 15.5, 21)
    return c.done()


def slideshow() -> QIcon:
    c = _W()
    c.line(2.5, 4, 21.5, 4, w=1.6)
    c.rect(4, 4, 16, 11.5, fill=_paper(), r=0.5)
    c.poly([(10, 7), (14.5, 9.75), (10, 12.5)], color=_blue(), fill=_blue(),
           lw=1)
    c.line(12, 15.5, 12, 18); c.line(12, 18, 8.5, 21.5); c.line(12, 18, 15.5, 21.5)
    return c.done()


def view_normal() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, fill=_paper(), r=1.5)
    c.line(8, 4, 8, 20, w=1.2)
    for yy in (6.5, 10.5, 14.5):
        c.rect(3.8, yy, 2.9, 2.4, r=0.3, lw=0.9)
    c.rect(10, 7.5, 9.5, 7.5, color=_blue(), fill=_tint(), r=0.5, lw=1.1)
    return c.done()


def view_overview() -> QIcon:
    c = _W()
    for i in range(3):
        for j in range(2):
            c.rect(2.5 + i * 6.7, 5 + j * 7.5, 5.5, 5.5,
                   color=_blue() if (i, j) == (0, 0) else _ink(),
                   fill=_tint() if (i, j) == (0, 0) else _paper(),
                   r=0.6, lw=1.1)
    return c.done()


def view_master() -> QIcon:
    c = _W()
    c.rect(6.5, 3, 15, 11, fill=_paper(), r=1, lw=1.2)
    c.rect(2.5, 9, 15, 11.5, fill=_paper(), r=1)
    c.fillrect(3.3, 9.8, 13.4, 3, _blue())
    c.line(5, 15.5, 14, 15.5, w=1); c.line(5, 18, 11, 18, w=1)
    return c.done()


def comment_icon() -> QIcon:
    c = _W()
    c.poly([(5, 6), (21, 6), (21, 17), (12, 17), (8, 21), (8, 17),
            (5, 17)], fill=_paper())
    c.line(8.5, 10.5, 17.5, 10.5, _blue(), 1.2)
    c.line(8.5, 13.5, 15, 13.5, _blue(), 1.2)
    _plus_badge(c, 5, 5)
    return c.done()


def duplicate() -> QIcon:
    c = _W()
    c.rect(2.5, 3, 13, 10, fill=_paper(), r=1, lw=1.2)
    c.rect(8.5, 9.5, 13, 10, color=_blue(), fill=_tint(), r=1, lw=1.2)
    return c.done()


def find_icon() -> QIcon:
    c = _W(); c.pen(_ink(), 1.6).brush(_paper())
    c.p.drawEllipse(QRectF(3.5, 3.5, 11, 11))
    c.line(13, 13, 20, 20, _blue(), 2.2)
    return c.done()


def slide_layout() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, fill=_paper(), r=1)
    c.rect(5, 6.5, 14, 3, color=_blue(), fill=_tint(), r=0.4, lw=1)
    c.rect(5, 11.5, 6.3, 6, r=0.4, lw=1)
    c.rect(12.7, 11.5, 6.3, 6, r=0.4, lw=1)
    return c.done()


def frame_title() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, fill=_paper(), r=1)
    c.fillrect(3.3, 4.8, 17.4, 4.2, _blue())
    c.line(6, 13, 18, 13, w=1); c.line(6, 16, 14, 16, w=1)
    return c.done()


def format_background() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, color=_ink(), fill=_tint(), r=1)
    c.poly([(8, 9), (13, 6.5), (17, 11.5), (12, 14)], fill=_paper(), lw=1.2)
    c.p.setPen(Qt.NoPen); c.p.setBrush(_blue())
    c.p.drawEllipse(QRectF(16.5, 13.5, 2.6, 3.4))
    return c.done()


def slide_theme(dark: bool = False) -> QIcon:
    """Design > Themes: a slide, white with dark lines (Light) or dark
    with white lines (Dark) — a title, then three bullet lines."""
    c = _W()
    page = QColor("#262626") if dark else QColor("#FFFFFF")
    ink = QColor("#FFFFFF") if dark else QColor("#262626")
    c.rect(2.5, 4, 19, 16, color=_ink(), fill=page, r=1)
    c.line(5.5, 8, 15, 8, ink, 1.8)
    for y in (12, 14.6, 17.2):
        c.p.setPen(Qt.NoPen); c.p.setBrush(ink)
        c.p.drawEllipse(QRectF(5.6, y - 0.7, 1.4, 1.4))
        c.line(8.5, y, 18 if y < 17 else 15, y, ink, 1)
    return c.done()


def theme_card(t: dict) -> QIcon:
    """Design > Themes: the theme as a small slide — its background, its
    decoration in the accent, a title and bullet lines in its text
    colour."""
    c = _W()
    page = QColor(t["bg"])
    ink = QColor(t["text"])
    acc = QColor(t["accent"])
    c.rect(2.5, 4, 19, 16, color=_ink(), fill=page, r=1)
    p = c.p
    p.setPen(Qt.NoPen)
    p.setBrush(acc)
    deco = t.get("deco", "")
    if deco == "left":
        p.drawRect(QRectF(3, 4.5, 1.6, 15))
    elif deco == "split":
        p.drawRect(QRectF(3, 4.5, 2.4, 15))
    elif deco == "right":
        p.drawRect(QRectF(19.4, 4.5, 1.6, 15))
    elif deco == "top":
        p.drawRect(QRectF(3, 4.5, 18, 1.2))
    elif deco == "bottom":
        p.drawRect(QRectF(3, 18.3, 18, 1.2))
    elif deco == "corner":
        from PySide6.QtGui import QPolygonF
        p.drawPolygon(QPolygonF([QPointF(21, 19.5), QPointF(15.5, 19.5),
                                 QPointF(21, 14)]))
    elif deco == "frame":
        p.setBrush(Qt.NoBrush)
        p.setPen(acc)
        p.drawRect(QRectF(4, 5.5, 16, 13))
    elif deco == "band":
        p.drawRect(QRectF(3, 17, 18, 2.5))
    elif deco == "double":
        p.drawRect(QRectF(3, 4.5, 18, 0.8))
        p.drawRect(QRectF(3, 18.7, 18, 0.8))
    elif deco == "circle":
        p.save()
        p.setClipRect(QRectF(3, 4.5, 18, 15))
        light = QColor(acc)
        light.setAlpha(80)
        p.setBrush(light)
        p.drawEllipse(QPointF(21, 4.5), 6, 6)
        p.setBrush(acc)
        p.drawEllipse(QPointF(21, 4.5), 3, 3)
        p.restore()
    elif deco == "diagonal":
        from PySide6.QtGui import QPolygonF
        p.drawPolygon(QPolygonF([QPointF(3, 19.5), QPointF(9, 19.5),
                                 QPointF(3, 16)]))
    elif deco == "dots":
        for i in range(3):
            p.drawEllipse(QPointF(19 - i * 1.6, 6.5), 0.6, 0.6)
    elif deco == "bracket":
        p.drawRect(QRectF(4, 5.5, 5, 0.8))
        p.drawRect(QRectF(4, 5.5, 0.8, 5))
    x0 = 7.5 if deco in ("left", "split") else 5.5
    c.line(x0, 8.5, 15, 8.5, ink, 1.8)
    for y in (12, 14.4):
        p.setPen(Qt.NoPen); p.setBrush(acc)
        p.drawEllipse(QRectF(x0, y - 0.7, 1.4, 1.4))
        c.line(x0 + 2.8, y, 17, y, ink, 1)
    return c.done()


def clear_background() -> QIcon:
    c = _W(); c.rect(2.5, 4, 19, 16, fill=_paper(), r=1)
    c.line(8, 8, 16, 16, _red(), 1.8); c.line(16, 8, 8, 16, _red(), 1.8)
    return c.done()


# ----- PowerPoint Home: the rest of Clipboard, Slides, Font, Paragraph and
# Drawing, in the same Fluent style -----

def format_painter() -> QIcon:
    c = _W()
    c.rect(3, 3, 15, 6.5, fill=_tint(), r=1.5)
    c.line(18, 6.2, 20.5, 6.2, w=1.4)
    c.poly([(20.5, 6.2), (20.5, 12), (12, 12), (12, 14.5)], closed=False, lw=1.4)
    c.rect(10, 14.5, 4, 7, fill=_blue(), color=_blue(), r=1)
    return c.done()


def slide_reset() -> QIcon:
    c = _W(); _slide(c, 2.5, 3, 15, 11)
    c.pen(_blue(), 1.6).brush(None)
    path = QPainterPath(); path.moveTo(20, 15.5)
    path.cubicTo(20, 22, 11, 22, 11, 16.5)
    c.p.drawPath(path)
    c.poly([(8.5, 17.5), (11, 14), (13.5, 17.5)], color=_blue(), fill=_blue(), lw=1)
    return c.done()


def latex_layout() -> QIcon:
    """A slide whose title bar and lines LaTeX lays out (Home ▸ Slides ▸
    LaTeX Layout)."""
    c = _W(); _slide(c, 2.5, 3, 19, 15)
    c.fillrect(5, 5.5, 14, 2.6, _blue())
    for y in (11, 13.5, 16):
        c.line(6, y, 17, y, w=1.3)
    return c.done()


def section_icon() -> QIcon:
    c = _W()
    c.rect(2.5, 3, 19, 4.5, fill=_blue(), color=_blue(), r=1)
    for y in (10.5, 16):
        c.rect(6, y, 15.5, 4, fill=_paper(), r=0.8)
    c.line(4, 7.5, 4, 18, w=1.2)
    c.line(4, 12.5, 6, 12.5, w=1.2); c.line(4, 18, 6, 18, w=1.2)
    return c.done()


def _font_step(up: bool) -> QIcon:
    c = _W()
    c.text((0, 3, 16, 21), "A", size=18 if up else 15)
    if up:
        c.poly([(16, 10), (19, 6), (22, 10)], color=_blue(), fill=_blue(), lw=1)
    else:
        c.poly([(16, 6), (19, 10), (22, 6)], color=_blue(), fill=_blue(), lw=1)
    return c.done()


def font_grow() -> QIcon:
    return _font_step(True)


def font_shrink() -> QIcon:
    return _font_step(False)


def clear_format() -> QIcon:
    c = _W()
    c.text((0, 0, 17, 20), "A", size=17)
    c.poly([(14, 13), (19, 13), (22.5, 17), (19, 21.5), (14, 21.5), (11.5, 17)],
           fill=QColor("#f2b8c6"), color=QColor("#c4314b"), lw=1.2)
    c.line(17, 13.5, 13.5, 21, QColor("#c4314b"), 1)
    return c.done()


def char_spacing() -> QIcon:
    c = _W()
    c.text((2, 0, 20, 16), "AV", size=13)
    c.line(3, 19, 21, 19, _blue(), 1.4)
    c.poly([(5.5, 16.5), (3, 19), (5.5, 21.5)], closed=False, color=_blue(), lw=1.4)
    c.poly([(18.5, 16.5), (21, 19), (18.5, 21.5)], closed=False, color=_blue(), lw=1.4)
    return c.done()


def change_case() -> QIcon:
    c = _W()
    c.text((0, 2, 13, 20), "A", size=17)
    c.text((11, 6, 13, 16), "a", size=14, color=_blue())
    return c.done()


def font_color(color: str = "#C00000") -> QIcon:
    c = _W()
    c.text((0, 0, 24, 18), "A", size=17)
    c.fillrect(3, 18.5, 18, 3.5, QColor(color))
    return c.done()


def shape_fill(color: str = "#FFC000") -> QIcon:
    c = _W()
    c.poly([(11, 2.5), (19, 10.5), (12, 17.5), (4, 9.5)], fill=_paper(), lw=1.3)
    c.poly([(4, 9.5), (19, 10.5), (12, 17.5)], fill=_tint(), lw=1.3)
    c.dot(20.5, 14.5, 1.6, _blue())
    c.fillrect(3, 19, 18, 3, QColor(color))
    return c.done()


def shape_outline(color: str = "#2b579a") -> QIcon:
    c = _W()
    c.poly([(16, 2.5), (20, 6.5), (9, 17.5), (4.5, 18.5), (5.5, 14)],
           fill=_paper(), lw=1.3)
    c.line(14, 4.5, 18, 8.5, w=1.2)
    c.fillrect(3, 20, 18, 2.5, QColor(color))
    return c.done()


def quick_styles() -> QIcon:
    c = _W()
    for i, fill in enumerate((_blue(), _tint(), _paper())):
        x = 2.5 + i * 3.2; y = 2.5 + i * 3.2
        c.rect(x, y, 12.5, 12.5, fill=fill, color=_blue() if i == 0 else None, r=2)
    return c.done()


def _lines_with(c: _W, x1=10, rows=(5, 9.7, 14.3, 19)) -> None:
    for y in rows:
        c.line(x1, y, 21, y, w=1.4)


def indent_more() -> QIcon:
    c = _W(); _lines_with(c)
    c.poly([(3, 8.5), (7, 12), (3, 15.5)], color=_blue(), fill=_blue(), lw=1)
    return c.done()


def indent_less() -> QIcon:
    c = _W(); _lines_with(c)
    c.poly([(7, 8.5), (3, 12), (7, 15.5)], color=_blue(), fill=_blue(), lw=1)
    return c.done()


def line_spacing() -> QIcon:
    c = _W(); _lines_with(c, 10, (6, 12, 18))
    c.line(4.5, 4, 4.5, 20, _blue(), 1.4)
    c.poly([(2, 7), (4.5, 3.5), (7, 7)], closed=False, color=_blue(), lw=1.4)
    c.poly([(2, 17), (4.5, 20.5), (7, 17)], closed=False, color=_blue(), lw=1.4)
    return c.done()


def text_columns() -> QIcon:
    c = _W()
    for x in (3, 13):
        for k in range(4):
            c.line(x, 5 + k * 4.6, x + 8, 5 + k * 4.6, w=1.4)
    c.line(12, 3.5, 12, 20.5, _blue(), 1)
    return c.done()


def text_direction() -> QIcon:
    c = _W()
    c.text((1, 0, 14, 24), "A", size=14)
    c.p.save(); c.p.translate(17, 12); c.p.rotate(-90)
    c.text((-9, -6, 18, 12), "abc", size=9, color=_blue())
    c.p.restore()
    c.line(21.5, 4, 21.5, 20, _blue(), 1.2)
    c.poly([(19.5, 6.5), (21.5, 3.5), (23.5, 6.5)], closed=False, color=_blue(), lw=1.2)
    return c.done()


def align_text() -> QIcon:
    c = _W()
    c.rect(3, 2.5, 18, 19, fill=_paper(), r=1)
    c.line(6.5, 10.5, 17.5, 10.5, w=1.3); c.line(6.5, 13.5, 14.5, 13.5, w=1.3)
    c.line(12, 4.5, 12, 7.5, _blue(), 1.2); c.line(12, 16.5, 12, 19.5, _blue(), 1.2)
    return c.done()


def smartart() -> QIcon:
    c = _W()
    c.rect(8, 2.5, 8, 6, fill=_blue(), color=_blue(), r=1)
    c.rect(2.5, 15, 8, 6, fill=_tint(), r=1)
    c.rect(13.5, 15, 8, 6, fill=_tint(), r=1)
    c.line(12, 8.5, 12, 12, w=1.2); c.line(6.5, 12, 17.5, 12, w=1.2)
    c.line(6.5, 12, 6.5, 15, w=1.2); c.line(17.5, 12, 17.5, 15, w=1.2)
    _plus_badge(c, 20, 4)
    return c.done()


def shapes_icon() -> QIcon:
    c = _W()
    c.rect(2.5, 9, 11, 11, fill=_tint(), r=1)
    c.pen(_blue(), 1.5).brush(_paper())
    c.p.drawEllipse(QPointF(15.5, 8.5), 6, 6)
    c.poly([(5, 2.5), (9, 8), (1, 8)], fill=_blue(), color=_blue(), lw=1)
    return c.done()


def arrange_icon() -> QIcon:
    c = _W()
    c.rect(2.5, 2.5, 11, 11, fill=_tint(), r=1)
    c.rect(10.5, 10.5, 11, 11, fill=_blue(), color=_blue(), r=1)
    return c.done()


# ---------------------------------------------------------------------
# kTeX's top-right corner: the coffee mug, Settings, and Word's mode menu
# (Editing / Reviewing / Viewing) — drawn from kTeX's icons.tsx.

def coffee_icon() -> QIcon:
    """Buy me a coffee: a yellow takeaway cup with a lid and steam."""
    c = _W()
    c.poly([(6, 9), (18, 9), (16.5, 21), (7.5, 21)], fill=QColor("#ffdd00"),
           lw=1.4)
    c.rect(5, 6.5, 14, 2.5, fill=_paper(), r=1, lw=1.3)
    c.pen(_ink(), 1.0).brush(None)
    for x in (9.5, 13.5):
        path = QPainterPath(QPointF(x, 5))
        path.cubicTo(QPointF(x - 1, 3.8), QPointF(x + 1, 3), QPointF(x, 1.5))
        c.p.drawPath(path)
    c.line(7.8, 13, 16.2, 13, _ink(), 1.0)
    c.line(7.5, 16.5, 16.5, 16.5, _ink(), 1.0)
    return c.done()


def settings_icon() -> QIcon:
    """Settings: kTeX's blue gear (eight teeth, a ring, a hub)."""
    import math
    c = _W()
    c.p.setPen(Qt.NoPen)
    c.p.setBrush(_blue())
    for i in range(8):
        a = i * math.pi / 4
        co, si = math.cos(a), math.sin(a)
        c.p.drawPolygon(QPolygonF([
            QPointF(12 + 6.2 * co - 1.4 * si, 12 + 6.2 * si + 1.4 * co),
            QPointF(12 + 9 * co - 1.2 * si, 12 + 9 * si + 1.2 * co),
            QPointF(12 + 9 * co + 1.2 * si, 12 + 9 * si - 1.2 * co),
            QPointF(12 + 6.2 * co + 1.4 * si, 12 + 6.2 * si - 1.4 * co)]))
    c.pen(_blue(), 1.6).brush(_paper())
    c.p.drawEllipse(QPointF(12, 12), 6.6, 6.6)
    c.pen(_blue(), 1.4).brush(_paper())
    c.p.drawEllipse(QPointF(12, 12), 2.4, 2.4)
    return c.done()


def _mode_pen(c: "_W", color) -> None:
    c.pen(color, 1.6).brush(None)


def mode_editing(color=None) -> QIcon:
    """Editing: a pencil."""
    c = _W()
    col = QColor(color) if color else _ink()
    c.poly([(5, 19), (6, 15), (15.5, 5.5), (18.5, 8.5), (9, 18)],
           color=col, lw=1.6)
    c.line(13.5, 7.5, 16.5, 10.5, col, 1.6)
    return c.done()


def mode_reviewing(color=None) -> QIcon:
    """Reviewing: a pencil over a red mark."""
    c = _W()
    col = QColor(color) if color else _ink()
    c.poly([(4, 17), (5, 13.5), (13, 5.5), (15.5, 8), (7.5, 16)],
           color=col, lw=1.5)
    red = QColor("#c43e1c")
    c.line(12, 19.5, 20, 19.5, red, 1.8)
    c.line(16, 15.5, 16, 19.5, red, 1.8)
    return c.done()


def mode_viewing(color=None) -> QIcon:
    """Viewing: an eye."""
    c = _W()
    col = QColor(color) if color else _ink()
    _mode_pen(c, col)
    path = QPainterPath(QPointF(2.5, 12))
    path.cubicTo(QPointF(6, 6), QPointF(18, 6), QPointF(21.5, 12))
    path.cubicTo(QPointF(18, 18), QPointF(6, 18), QPointF(2.5, 12))
    c.p.drawPath(path)
    c.p.drawEllipse(QPointF(12, 12), 3.2, 3.2)
    return c.done()


def search_glass() -> QIcon:
    """Search tools: kTeX's grey magnifier, inside the box."""
    c = _W()
    c.pen(QColor("#666666"), 1.8).brush(None)
    c.p.drawEllipse(QPointF(10, 10), 5.6, 5.6)
    c.line(14.2, 14.2, 19.5, 19.5, QColor("#666666"), 2.0)
    return c.done()


def user_info_icon() -> QIcon:
    """Preferences ▸ User Information: an ID card with a person."""
    c = _W()
    c.rect(3, 5, 18, 14, fill=_paper(), r=2)
    c.fillrect(3.8, 5.8, 16.4, 3, _blue())
    c.pen(_ink(), 1.3).brush(_tint())
    c.p.drawEllipse(QPointF(8.5, 12.5), 2.2, 2.2)
    path = QPainterPath(QPointF(5, 18))
    path.cubicTo(QPointF(5.5, 14.5), QPointF(11.5, 14.5), QPointF(12, 18))
    c.p.drawPath(path)
    c.line(14, 12, 18.5, 12, _ink(), 1.2)
    c.line(14, 15, 18.5, 15, _ink(), 1.2)
    return c.done()



# ----- Draw tab: Group / Ungroup / Shape Text -----

def group_objects() -> QIcon:
    """Group: two shapes inside one dashed selection frame."""
    c = _W()
    c.rect(4, 6, 9, 7, color=_ink(), fill=_blue(), r=1)
    c.rect(10, 11, 9, 7, color=_ink(), fill=_paper(), r=1)
    c.p.setBrush(Qt.NoBrush)
    pen = QPen(_ink(), 1.0, Qt.DashLine)
    c.p.setPen(pen)
    c.p.drawRect(QRectF(2, 4, 19, 16))
    return c.done()


def ungroup_objects() -> QIcon:
    """Ungroup: the same two shapes, apart, each with its own frame."""
    c = _W()
    c.rect(2.5, 4, 8, 7, color=_ink(), fill=_blue(), r=1)
    c.rect(13, 13, 8, 7, color=_ink(), fill=_paper(), r=1)
    c.line(11.5, 11.5, 13, 13, _ink(), 1)
    return c.done()


def shape_text() -> QIcon:
    """Edit Shape Text: a shape with an A inside it."""
    c = _W()
    c.p.setPen(QPen(_ink(), 1.5))
    c.p.setBrush(_paper())
    c.p.drawEllipse(QRectF(2.5, 4, 19, 16))
    c.line(9, 16, 12, 8, _blue(), 1.6)
    c.line(12, 8, 15, 16, _blue(), 1.6)
    c.line(10.2, 13, 13.8, 13, _blue(), 1.4)
    return c.done()


# ── Picture Format (as kTeX's Picture tab) ─────────────────────────

def _photo(c: _W, x=2.5, y=4, w=15, h=12) -> None:
    """A small picture: frame, sun and hills."""
    c.rect(x, y, w, h, fill=_paper())
    c.dot(x + w * 0.72, y + h * 0.3, 1.5, _blue())
    c.poly([(x + 1, y + h - 1), (x + w * 0.38, y + h * 0.45),
            (x + w * 0.62, y + h * 0.75), (x + w - 1, y + h - 1)],
           color=_blue(), fill=_tint(), lw=1)


def pic_change() -> QIcon:
    c = _W(); _photo(c)
    c.p.setPen(QPen(_green(), 1.8, Qt.SolidLine, Qt.RoundCap))
    c.p.setBrush(Qt.NoBrush)
    c.p.drawArc(QRectF(13, 13, 9, 9), 30 * 16, 260 * 16)
    c.poly([(21.5, 12.5), (22.5, 16.5), (18.5, 15.5)], color=_green(),
           fill=_green(), lw=0.8)
    return c.done()


def pic_reset() -> QIcon:
    c = _W(); _photo(c)
    c.p.setPen(QPen(_ink(), 1.6, Qt.SolidLine, Qt.RoundCap))
    c.p.setBrush(Qt.NoBrush)
    c.p.drawArc(QRectF(12.5, 12.5, 10, 10), 90 * 16, 270 * 16)
    c.poly([(17.5, 10.5), (17.5, 14.5), (14, 12.5)], fill=_ink(), lw=0.8)
    return c.done()


def pic_corrections() -> QIcon:
    c = _W(); _photo(c)
    c.p.setPen(Qt.NoPen); c.p.setBrush(QColor("#FFC83D"))
    c.p.drawEllipse(QPointF(18, 18), 4, 4)
    c.p.setBrush(_paper()); c.p.drawPie(QRectF(14, 14, 8, 8), 90 * 16, 180 * 16)
    c.p.setPen(QPen(_ink(), 1)); c.p.setBrush(Qt.NoBrush)
    c.p.drawEllipse(QPointF(18, 18), 4, 4)
    return c.done()


def pic_color() -> QIcon:
    c = _W(); _photo(c)
    for i, col in enumerate(("#E74856", "#FFC83D", "#16C60C", "#0078D4")):
        c.fillrect(12 + i * 2.6, 17, 2.6, 5, QColor(col))
    return c.done()


def pic_artistic() -> QIcon:
    c = _W(); _photo(c)
    c.poly([(21.5, 11), (23, 12.5), (16, 19.5), (14.5, 18)], color=_ink(),
           fill=QColor("#C8A165"), lw=1)
    c.poly([(14.5, 18), (16, 19.5), (13, 22)], color=_ink(),
           fill=QColor("#E74856"), lw=1)
    return c.done()


def pic_transparency() -> QIcon:
    c = _W()
    c.rect(3, 3, 18, 18, fill=_paper())
    for i in range(4):
        for j in range(4):
            if (i + j) % 2:
                c.fillrect(4 + i * 4, 4 + j * 4, 4, 4, QColor("#D0D0D0"))
    c.rect(7, 7, 10, 10, color=_blue(), fill=QColor(0, 120, 212, 90), lw=1.2)
    return c.done()


def pic_border() -> QIcon:
    c = _W(); _photo(c, 4, 4, 13, 10)
    c.rect(2, 2, 17, 14, color=_blue(), lw=2)
    c.fillrect(2, 19, 20, 3, _blue())
    return c.done()


def pic_effects() -> QIcon:
    c = _W()
    c.fillrect(6, 6, 15, 12, QColor("#BBBBBB"))
    _photo(c, 3, 3, 15, 12)
    return c.done()


def pic_shape() -> QIcon:
    c = _W()
    c.p.setPen(QPen(_ink(), 1.5)); c.p.setBrush(_paper())
    c.p.drawEllipse(QRectF(2.5, 4, 19, 16))
    c.dot(15, 9, 1.5, _blue())
    c.poly([(5, 15.5), (10, 10.5), (13, 14), (19, 16)], color=_blue(),
           fill=_tint(), lw=1)
    return c.done()


def pic_rotate() -> QIcon:
    c = _W()
    c.poly([(4, 20), (12, 4), (12, 20)], fill=_paper(), lw=1.3)
    c.poly([(14, 20), (14, 4), (21, 20)], color=_blue(), fill=_tint(), lw=1.3)
    return c.done()


def pic_crop() -> QIcon:
    c = _W()
    c.line(7, 2, 7, 17, w=2); c.line(7, 17, 22, 17, w=2)
    c.line(2, 7, 17, 7, w=2); c.line(17, 7, 17, 22, w=2)
    c.fillrect(8, 8, 8, 8, _tint())
    return c.done()


def pic_size() -> QIcon:
    c = _W(); _photo(c, 6, 6, 14, 11)
    c.line(3, 21, 3, 3, _blue(), 1.2); c.line(3, 3, 21, 3, _blue(), 1.2)
    for x, y in ((3, 3), (3, 21), (21, 3)):
        c.dot(x, y, 1.3, _blue())
    return c.done()


def callout_box(color: str = "#1F6FB5") -> QIcon:
    """kTeX's Box: a rounded frame with a coloured title bar."""
    c = _W(); col = QColor(color)
    c.rect(2.5, 4, 19, 16, color=col, fill=_paper(), r=2, lw=1.4)
    c.fillrect(3.2, 4.7, 17.6, 4.3, col)
    for y in (12.5, 16):
        c.line(6, y, 18, y, QColor("#999999"), 1)
    return c.done()


def box_remove() -> QIcon:
    c = _W(); col = QColor("#1F6FB5")
    c.rect(2.5, 4, 19, 16, color=col, r=2, lw=1.2)
    for y in (10, 13.5, 17):
        c.line(6, y, 18, y, _ink(), 1.3)
    return c.done()


def notes_pane() -> QIcon:
    """PowerPoint's Notes: a slide with a lined notes strip under it."""
    c = _W()
    c.rect(3, 3, 18, 10, fill=_paper(), r=1)
    c.fillrect(5, 5, 8, 1.6, _blue())
    c.rect(3, 15, 18, 6.5, color=_blue(), fill=_tint(), r=1, lw=1.2)
    c.line(5.5, 17.5, 18.5, 17.5, _ink(), 1)
    c.line(5.5, 19.7, 14, 19.7, _ink(), 1)
    return c.done()


_GALLERY_COLOURS = {"Business": "#C43E1C", "Teaching & training": "#2E7D32",
                    "Science & research": "#1F6FB5",
                    "Talks & events": "#6A1B9A", "Diagrams": "#E65100",
                    "Kherve tools": "#00838F"}


def example_gallery(category: str = "") -> QIcon:
    """The Examples tab's buttons: two stacked slides in the category's
    colour."""
    col = QColor(_GALLERY_COLOURS.get(category, "#455A64"))
    c = _W()
    c.rect(6, 3, 16, 10, color=QColor("#999999"), fill=_paper(), r=1, lw=1)
    c.rect(2, 8, 16, 11, fill=_paper(), r=1, lw=1.3)
    c.fillrect(2.7, 8.7, 14.6, 3.2, col)
    c.line(4.5, 14.5, 13, 14.5, QColor("#999999"), 1)
    c.line(4.5, 16.8, 10, 16.8, QColor("#999999"), 1)
    return c.done()


def shape_band() -> QIcon:
    """Shape Band: a card with a coloured band on top."""
    c = _W()
    c.rect(4, 3, 16, 18, fill=_paper(), r=2.5, lw=1.3)
    c.fillrect(4.7, 3.7, 14.6, 4.3, QColor("#FFB000"))
    c.line(7, 12, 17, 12, QColor("#999999"), 1)
    c.line(7, 15, 14, 15, QColor("#999999"), 1)
    return c.done()


def slide_aspect(w: float, h: float) -> QIcon:
    """Slide Size's menu: a slide of that shape (16:9, 4:3…) with a title
    line and two text lines, as PowerPoint's pictures."""
    c = _W()
    s = 20 / max(w, h)
    rw, rh = w * s, h * s
    x, y = 12 - rw / 2, 12 - rh / 2
    c.rect(x, y, rw, rh, fill=_paper(), r=0.8, lw=1.2)
    c.fillrect(x + rw * 0.15, y + rh * 0.22, rw * 0.55, rh * 0.12, _blue())
    for k in (0.5, 0.68):
        c.line(x + rw * 0.15, y + rh * k, x + rw * 0.8, y + rh * k,
               QColor("#999999"), 0.9)
    return c.done()


# ── Shape Format ▸ Line: PowerPoint's Weight / Dashes / Arrows ────────
def line_weight() -> QIcon:
    """Three strokes, thin to thick (Shape Outline ▸ Weight)."""
    c = _W()
    for y, w in ((5, 1.0), (11, 2.2), (18, 4.0)):
        c.line(3, y, 21, y, w=w)
    return c.done()


def line_dashes() -> QIcon:
    """A solid, a dashed and a dotted stroke (Shape Outline ▸ Dashes)."""
    c = _W()
    c.line(3, 5, 21, 5, w=1.6)
    for x in (3, 9, 15):
        c.line(x, 12, x + 4, 12, w=1.6)
    for x in range(3, 22, 3):
        c.line(x, 19, x + 0.8, 19, w=1.8)
    return c.done()


def line_arrows() -> QIcon:
    """An arrow and a double arrow (Shape Outline ▸ Arrows)."""
    c = _W()
    c.line(3, 7, 17, 7, w=1.6)
    c.poly([(21, 7), (16, 4), (16, 10)], fill=_blue(), color=_blue(), lw=1)
    c.line(7, 17, 17, 17, w=1.6)
    c.poly([(21, 17), (16, 14), (16, 20)], fill=_blue(), color=_blue(), lw=1)
    c.poly([(3, 17), (8, 14), (8, 20)], fill=_blue(), color=_blue(), lw=1)
    return c.done()


def connector_elbow() -> QIcon:
    """Two boxes joined by a square-bent connector (Shape Format ▸
    Connector)."""
    c = _W()
    c.rect(2, 3, 7, 6)
    c.rect(15, 15, 7, 6)
    c.line(9, 6, 12, 6, w=1.6)
    c.line(12, 6, 12, 18, w=1.6)
    c.line(12, 18, 15, 18, w=1.6)
    return c.done()


def arrow_size() -> QIcon:
    """A small and a big arrowhead (the arrowheads' size)."""
    c = _W()
    c.line(3, 7, 15, 7, w=1.4)
    c.poly([(19, 7), (15, 5), (15, 9)], fill=_blue(), color=_blue(), lw=1)
    c.line(3, 17, 12, 17, w=1.4)
    c.poly([(21, 17), (12, 12.5), (12, 21.5)], fill=_blue(), color=_blue(),
           lw=1)
    return c.done()


# ── Arrange ▸ Align / Distribute (PowerPoint's) ───────────────────────
def align_objects(how: str = "left") -> QIcon:
    """A guide line and two boxes lined up on it; "distribute_h" /
    "distribute_v": three boxes evenly spaced."""
    c = _W()
    blue, paper = _blue(), _paper()
    if how in ("left", "center", "right"):
        gx = {"left": 3, "center": 12, "right": 21}[how]
        for y, w in ((5, 12), (13, 8)):
            x = {"left": gx + 1, "center": gx - w / 2,
                 "right": gx - 1 - w}[how]
            c.rect(x, y, w, 6, fill=paper if w == 12 else blue, r=1)
        c.line(gx, 2, gx, 22, color=blue, w=1.4)
    elif how in ("top", "middle", "bottom"):
        gy = {"top": 3, "middle": 12, "bottom": 21}[how]
        for x, h in ((5, 12), (13, 8)):
            y = {"top": gy + 1, "middle": gy - h / 2,
                 "bottom": gy - 1 - h}[how]
            c.rect(x, y, 6, h, fill=paper if h == 12 else blue, r=1)
        c.line(2, gy, 22, gy, color=blue, w=1.4)
    elif how == "distribute_h":
        for x in (2.5, 9.5, 16.5):
            c.rect(x, 7, 5, 10, fill=blue if x == 9.5 else paper, r=1)
        c.line(1, 20.5, 23, 20.5, w=1.0)
    else:
        for y in (2.5, 9.5, 16.5):
            c.rect(7, y, 10, 5, fill=blue if y == 9.5 else paper, r=1)
        c.line(20.5, 1, 20.5, 23, w=1.0)
    return c.done()


def scribble_tool() -> QIcon:
    """A wavy pen stroke (Draw ▸ Scribble)."""
    c = _W()
    path = QPainterPath(QPointF(3, 18))
    path.cubicTo(QPointF(6, 4), QPointF(10, 22), QPointF(13, 10))
    path.cubicTo(QPointF(15, 3), QPointF(19, 14), QPointF(21, 6))
    c.p.setPen(_pen(_blue(), 1.8))
    c.p.setBrush(Qt.NoBrush)
    c.p.drawPath(path)
    return c.done()


def freeform_tool() -> QIcon:
    """A drawn, filled blob with a pen point (Draw ▸ Freeform)."""
    c = _W()
    path = QPainterPath(QPointF(4, 14))
    path.cubicTo(QPointF(3, 5), QPointF(13, 2), QPointF(19, 7))
    path.cubicTo(QPointF(23, 11), QPointF(17, 21), QPointF(10, 20))
    path.cubicTo(QPointF(6, 20), QPointF(5, 17), QPointF(4, 14))
    c.p.setPen(_pen(_fg(), 1.3))
    c.p.setBrush(_tint())
    c.p.drawPath(path)
    return c.done()


def edit_points() -> QIcon:
    """A bent outline with black point handles (Edit Shape ▸ Edit Points)."""
    c = _W()
    pts = [(4, 18), (7, 6), (15, 4), (20, 12), (13, 20)]
    c.poly(pts, fill=_tint(), lw=1.3)
    for x, y in pts:
        c.p.setPen(Qt.NoPen)
        c.p.setBrush(QColor("#202020"))
        c.p.drawRect(QRectF(x - 1.6, y - 1.6, 3.2, 3.2))
    return c.done()


def merge_shapes() -> QIcon:
    """Two overlapping circles merged into one outline (Merge Shapes)."""
    c = _W()
    path = QPainterPath()
    path.addEllipse(QRectF(2.5, 5, 12, 12))
    p2 = QPainterPath()
    p2.addEllipse(QRectF(9.5, 5, 12, 12))
    c.p.setPen(_pen(_fg(), 1.3))
    c.p.setBrush(_tint())
    c.p.drawPath(path.united(p2))
    c.p.setPen(_pen(_blue(), 1.0, ))
    c.p.setBrush(Qt.NoBrush)
    c.p.drawPath(path.intersected(p2))
    return c.done()


# ── Playback (video), as PowerPoint's ──────────────────────────────────
def video_bookmark_add() -> QIcon:
    """Add Bookmark: a frame with a bookmark circle and a green +."""
    c = _W(); c.rect(4.5, 5.5, 17, 13, fill=_paper(), r=1)
    c.rect(7, 8, 5, 5, color=_blue(), r=2.5)
    c.line(7, 16, 19, 16, color=_blue(), w=1)
    _plus_badge(c, 18.5, 18.5)
    return c.done()


def video_bookmark_remove() -> QIcon:
    """Remove Bookmark: the frame with a red cross."""
    c = _W(); c.rect(4.5, 5.5, 17, 13, fill=_paper(), r=1)
    c.rect(7, 8, 5, 5, color=_blue(), r=2.5)
    c.line(7, 16, 19, 16, color=_blue(), w=1)
    c.line(15.5, 15.5, 21.5, 21.5, color=_red(), w=1.8)
    c.line(21.5, 15.5, 15.5, 21.5, color=_red(), w=1.8)
    return c.done()


def video_fade_in() -> QIcon:
    c = _W()
    c.poly([(4, 12), (20, 4), (20, 20)], color=_blue(), fill=_paper(),
           lw=1.2)
    c.poly([(13, 7.5), (20, 4), (20, 20), (13, 16.5)], color=_blue(),
           fill=_blue(), lw=1)
    return c.done()


def video_fade_out() -> QIcon:
    c = _W()
    c.poly([(20, 12), (4, 4), (4, 20)], color=_red(), fill=_paper(),
           lw=1.2)
    c.poly([(11, 7.5), (4, 4), (4, 20), (11, 16.5)], color=_red(),
           fill=_red(), lw=1)
    return c.done()


def video_volume() -> QIcon:
    """Volume: a speaker and rising bars."""
    c = _W()
    c.poly([(3, 9), (6, 9), (10, 5), (10, 19), (6, 15), (3, 15)],
           fill=_paper(), lw=1.2)
    for i, h in enumerate((4, 7, 10)):
        c.fillrect(13 + i * 3.2, 20 - h, 2.4, h, _blue())
    return c.done()


def video_captions() -> QIcon:
    """Insert Captions: a CC box with a pen."""
    c = _W(); c.rect(2.5, 5, 16, 12, fill=_paper(), r=2)
    c.text((2.5, 5, 16, 12), "CC", size=8, bold=True)
    c.line(14, 21, 21, 14, color=_blue(), w=2.2)
    return c.done()


def video_save_media() -> QIcon:
    """Save Media as: a film frame with a diskette."""
    c = _W(); c.rect(3, 3, 12, 10, fill=_paper(), r=1)
    c.poly([(7, 6), (11.5, 8), (7, 10)], color=_blue(), fill=_blue(), lw=1)
    c.rect(11, 11, 10, 10, color=_blue(), fill=_paper(), r=1)
    c.fillrect(13.5, 11, 5, 3.5, _blue())
    return c.done()


# ── Transitions, as PowerPoint's gallery: old slide (grey) / new (blue) ──
def transition_icon(kind: str) -> QIcon:
    c = _W()
    blue, grey = _blue(), QColor("#C8C8C8")
    if kind == "":                       # None: an empty slide
        c.rect(3, 5, 18, 14, fill=_paper(), r=1)
    elif kind in ("fade", "dissolve", "glitter"):
        c.rect(3, 5, 18, 14, fill=_paper(), r=1)
        import random
        rng = random.Random({"fade": 1, "dissolve": 2, "glitter": 3}[kind])
        step = 3 if kind != "fade" else 18
        for x in range(3, 21, step):
            for y in range(5, 19, step if kind != "fade" else 14):
                if kind == "fade":
                    col = QColor(blue)
                    col.setAlpha(110)
                    c.fillrect(x, y, 18, 14, col)
                elif rng.random() < (0.5 if kind == "dissolve"
                                     else (x - 3) / 18):
                    c.fillrect(x, y, step, step, blue)
    elif kind in ("push", "cover", "reveal", "wipe"):
        c.rect(3, 5, 18, 14, fill=grey, r=1)
        c.fillrect(12, 5, 9, 14, blue)
        if kind != "wipe":
            c.poly([(10, 12), (14, 9), (14, 15)], color=QColor("white"),
                   fill=QColor("white"), lw=1)
        if kind == "reveal":
            c.fillrect(3, 5, 9, 14, grey)
    elif kind == "split":
        c.rect(3, 5, 18, 14, fill=grey, r=1)
        c.fillrect(9, 5, 6, 14, blue)
    elif kind in ("shape", "zoom"):
        c.rect(3, 5, 18, 14, fill=grey, r=1)
        if kind == "shape":
            c.rect(8, 8.5, 8, 7, color=blue, fill=blue, r=4)
        else:
            c.rect(7, 8, 10, 8, color=blue, fill=blue, r=0.5)
            c.rect(9.5, 10, 5, 4, color=QColor("white"), r=0.5)
    elif kind == "blinds":
        c.rect(3, 5, 18, 14, fill=grey, r=1)
        for y in (5, 9.5, 14):
            c.fillrect(3, y, 18, 2.5, blue)
    return c.done()


def effect_options() -> QIcon:
    """Effect Options: a slide with a direction arrow."""
    c = _W(); c.rect(3, 5, 18, 14, fill=_paper(), r=1)
    c.line(7, 12, 16, 12, color=_blue(), w=1.8)
    c.poly([(13, 9), (17, 12), (13, 15)], color=_blue(), fill=_blue(), lw=1)
    return c.done()


def apply_to_all() -> QIcon:
    """Apply To All: three stacked slides."""
    c = _W()
    for k in (0, 3, 6):
        c.rect(3 + k, 3 + k, 13, 10, fill=_paper(), r=1)
    c.fillrect(10, 10, 8, 2, _blue())
    return c.done()
