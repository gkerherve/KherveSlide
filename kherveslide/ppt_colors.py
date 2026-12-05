"""PowerPoint's colour palette: the Office theme colours with their five
lighter / darker shades, and the ten standard colours — the grid behind
PowerPoint's Font Colour, Shape Fill and Shape Outline buttons.

The colour maths is plain Python (colorsys); `color_menu` builds the Qt
drop-down."""
from __future__ import annotations

import colorsys

# The Office theme (PowerPoint 2023 and later, Aptos): Background 1,
# Text 1, Background 2, Text 2, then Accent 1 – 6.
THEME_COLORS: tuple[tuple[str, str], ...] = (
    ("White, Background 1", "#FFFFFF"),
    ("Black, Text 1", "#000000"),
    ("Light Grey, Background 2", "#E8E8E8"),
    ("Dark Blue, Text 2", "#0E2841"),
    ("Blue, Accent 1", "#156082"),
    ("Orange, Accent 2", "#E97132"),
    ("Green, Accent 3", "#196B24"),
    ("Blue, Accent 4", "#0F9ED5"),
    ("Purple, Accent 5", "#A02B93"),
    ("Green, Accent 6", "#4EA72E"),
)

STANDARD_COLORS: tuple[tuple[str, str], ...] = (
    ("Dark Red", "#C00000"), ("Red", "#FF0000"), ("Orange", "#FFC000"),
    ("Yellow", "#FFFF00"), ("Light Green", "#92D050"), ("Green", "#00B050"),
    ("Light Blue", "#00B0F0"), ("Blue", "#0070C0"), ("Dark Blue", "#002060"),
    ("Purple", "#7030A0"),
)

# PowerPoint's own interface colours.
ACCENT = "#C43E1C"           # PowerPoint orange-red (tab underline, selection)
ACCENT_DARK = "#ED6C47"      # the same accent on the dark theme


def _hls(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return colorsys.rgb_to_hls(r, g, b)


def _hex(h: float, l: float, s: float) -> str:
    r, g, b = colorsys.hls_to_rgb(h, max(0.0, min(1.0, l)), s)
    return "#{:02X}{:02X}{:02X}".format(*(round(c * 255) for c in (r, g, b)))


def shade_steps(hex_color: str) -> list[tuple[str, float]]:
    """PowerPoint's five shades under a theme colour, as (name, change):
    a positive change is "Lighter n%", a negative one "Darker n%". White
    only darkens, black only lightens, and very dark or very light colours
    get wider steps — as PowerPoint does."""
    _h, l, _s = _hls(hex_color)
    if l >= 0.999:
        steps = (-0.05, -0.15, -0.25, -0.35, -0.50)
    elif l <= 0.001:
        steps = (0.50, 0.35, 0.25, 0.15, 0.05)
    elif l < 0.2:
        steps = (0.90, 0.75, 0.50, 0.25, 0.10)
    elif l > 0.8:
        steps = (-0.10, -0.25, -0.50, -0.75, -0.90)
    else:
        steps = (0.80, 0.60, 0.40, -0.25, -0.50)
    return [((f"Lighter {round(v * 100)}%" if v > 0
              else f"Darker {round(-v * 100)}%"), v) for v in steps]


def shade(hex_color: str, change: float) -> str:
    """One shade: Lighter n% is lumMod (1-n) + lumOff n, Darker n% is
    lumMod (1-n), on the HSL lightness — PowerPoint's own formula."""
    h, l, s = _hls(hex_color)
    if change > 0:
        l = l * (1 - change) + change
    else:
        l = l * (1 + change)
    return _hex(h, l, s)


def theme_grid() -> list[list[tuple[str, str]]]:
    """The 6 x 10 theme grid: row 0 the theme colours, rows 1-5 their
    shades; each cell (tooltip, hex)."""
    rows = [[(name, col) for name, col in THEME_COLORS]]
    for k in range(5):
        row = []
        for name, col in THEME_COLORS:
            label, change = shade_steps(col)[k]
            row.append((f"{name.split(',')[0]}, {label}", shade(col, change)))
        rows.append(row)
    return rows


def all_palette_colors() -> list[str]:
    return ([c for row in theme_grid() for _n, c in row]
            + [c for _n, c in STANDARD_COLORS])


def color_menu(parent, on_pick, *, automatic: str | None = None,
               no_color: str | None = None, current: str = ""):
    """PowerPoint's colour drop-down: an optional Automatic / No Fill entry,
    Theme Colours (with shades), Standard Colours and More Colours…
    on_pick(hex) gets "#RRGGBB", or "" for Automatic / No Fill."""
    from PySide6.QtCore import QSize, Qt
    from PySide6.QtGui import QColor
    from PySide6.QtWidgets import (
        QColorDialog, QGridLayout, QLabel, QMenu, QToolButton, QVBoxLayout,
        QWidget, QWidgetAction,
    )

    menu = QMenu(parent)

    def pick(col: str) -> None:
        menu.close()
        on_pick(col)

    if automatic:
        menu.addAction(automatic, lambda: pick(""))
    if no_color:
        menu.addAction(no_color, lambda: pick(""))
    if automatic or no_color:
        menu.addSeparator()

    def swatch(name: str, col: str, gap_below: bool = False) -> QToolButton:
        b = QToolButton()
        b.setFixedSize(QSize(16, 16))
        b.setToolTip(name)
        b.setAutoRaise(False)
        b.setFocusPolicy(Qt.NoFocus)
        edge = "#c43e1c" if col.upper() == (current or "").upper() \
            else "rgba(128,128,128,110)"
        b.setStyleSheet(
            f"QToolButton {{ background: {col}; border: 1px solid {edge};"
            " border-radius: 0; }"
            "QToolButton:hover { border: 2px solid #c43e1c; }")
        b.clicked.connect(lambda _=False, c=col: pick(c))
        return b

    panel = QWidget()
    v = QVBoxLayout(panel)
    v.setContentsMargins(10, 4, 10, 4)
    v.setSpacing(4)
    v.addWidget(QLabel("Theme Colours"))
    grid = QGridLayout()
    grid.setHorizontalSpacing(4)
    grid.setVerticalSpacing(0)
    for r, row in enumerate(theme_grid()):
        for c, (name, col) in enumerate(row):
            grid.addWidget(swatch(name, col), r if r == 0 else r + 1, c)
    grid.setRowMinimumHeight(1, 5)          # gap under the theme row
    v.addLayout(grid)
    v.addWidget(QLabel("Standard Colours"))
    std = QGridLayout()
    std.setHorizontalSpacing(4)
    for c, (name, col) in enumerate(STANDARD_COLORS):
        std.addWidget(swatch(name, col), 0, c)
    v.addLayout(std)
    wa = QWidgetAction(menu)
    wa.setDefaultWidget(panel)
    menu.addAction(wa)
    menu.addSeparator()

    def more() -> None:
        col = QColorDialog.getColor(QColor(current or "#000000"), parent,
                                    "More Colours")
        if col.isValid():
            on_pick(col.name().upper())
    menu.addAction("More Colours…", more)
    return menu
