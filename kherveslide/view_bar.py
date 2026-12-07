"""The bar at the bottom of the window, as in PowerPoint: where you are
(slide 3 of 12), the views — Normal, Overview of all the slides,
Master — the slideshow, the zoom and, at the right end, the Light / Dark
switch for the slide theme.
"""
from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QAbstractButton, QButtonGroup, QFrame, QHBoxLayout, QLabel,
    QToolButton, QWidget,
)

from . import icons, tooltips

VIEW_NORMAL, VIEW_OVERVIEW, VIEW_MASTER = "normal", "overview", "master"

VIEW_TEXT = {
    VIEW_NORMAL: ("Normal", "Normal — edit one slide (Visual)"),
    VIEW_OVERVIEW: ("Overview", "Overview — all the slides as mini pages"),
    VIEW_MASTER: ("Master", "Master — the template behind every slide: "
                  "what you put on it (logo, text, lines…) shows on all "
                  "the slides"),
}


def _sep() -> QFrame:
    f = QFrame()
    f.setFrameShape(QFrame.VLine)
    f.setStyleSheet("color:#d1d1d1;")
    return f


class ThemeSwitch(QAbstractButton):
    """The slide theme as a switch: off = Light, on = Dark. A pill with a
    knob, then the theme's name; clicking anywhere on it flips it."""

    W, H = 30, 16

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.NoFocus)
        self.setAccessibleName("Dark theme")
        self.setToolTip(tooltips.rich("theme_switch"))
        self.toggled.connect(lambda _on: self.update())

    def label(self) -> str:
        return "Dark" if self.isChecked() else "Light"

    def sizeHint(self) -> QSize:
        fm = self.fontMetrics()
        text = max(fm.horizontalAdvance("Light"),
                   fm.horizontalAdvance("Dark"))
        return QSize(8 + self.W + 6 + text + 8, max(22, self.H + 6))

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        dark = self.isChecked()
        y = (self.height() - self.H) / 2
        track = QRectF(8.5, y + 0.5, self.W - 1, self.H - 1)
        p.setPen(QPen(QColor("#8A8A8A" if not dark else "#262626"), 1))
        p.setBrush(QColor("#262626") if dark else QColor("#FFFFFF"))
        p.drawRoundedRect(track, track.height() / 2, track.height() / 2)
        d = self.H - 6
        x = track.right() - d - 2.5 if dark else track.left() + 2.5
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#FFFFFF") if dark else QColor("#5C5C5C"))
        p.drawEllipse(QRectF(x, track.top() + 2.5, d, d))
        p.setPen(QColor("#444444"))
        p.drawText(QRectF(8 + self.W + 6, 0, self.width(), self.height()),
                   Qt.AlignVCenter | Qt.AlignLeft, self.label())
        p.end()


class ViewBar(QWidget):
    viewChosen = Signal(str)
    slideshowRequested = Signal()       # from the current slide
    zoomOutRequested = Signal()
    zoomInRequested = Signal()
    fitRequested = Signal()
    themeChosen = Signal(str)           # "Light" | "Dark"

    def __init__(self, show_menu=None, parent=None):
        super().__init__(parent)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(4, 0, 4, 0)
        lay.setSpacing(2)
        self.counter = QLabel("")
        self.counter.setStyleSheet("color:#444444; padding:0 8px;")
        lay.addWidget(self.counter)
        lay.addWidget(_sep())

        def button(icon, text, tip, *, checkable=False) -> QToolButton:
            b = QToolButton()
            b.setIcon(icon)
            b.setIconSize(QSize(18, 18))
            b.setToolTip(tip)
            b.setAutoRaise(True)
            b.setCheckable(checkable)
            if text:
                b.setText(text)
                b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
            lay.addWidget(b)
            return b

        # PowerPoint's Notes button: show / hide the Notes pane.
        self.notes_btn = button(icons.notes_pane(), "Notes",
                                tooltips.rich("notes"), checkable=True)
        self.notes_btn.setChecked(True)
        lay.addWidget(_sep())

        self.views: dict[str, QToolButton] = {}
        group = QButtonGroup(self)
        group.setExclusive(True)
        for key, icon in ((VIEW_NORMAL, icons.view_normal),
                          (VIEW_OVERVIEW, icons.view_overview),
                          (VIEW_MASTER, icons.view_master)):
            text, _tip = VIEW_TEXT[key]
            b = button(icon(), "", tooltips.rich(f"view_{key}"),
                       checkable=True)
            b.setAccessibleName(text)
            b.clicked.connect(lambda _c=False, k=key: self.viewChosen.emit(k))
            group.addButton(b)
            self.views[key] = b
        self.views[VIEW_NORMAL].setChecked(True)

        self.show_btn = button(icons.slideshow(), "",
                               tooltips.rich("slideshow", "Shift+F5"))
        self.show_btn.clicked.connect(self.slideshowRequested)
        if show_menu is not None:
            self.show_btn.setMenu(show_menu)
            self.show_btn.setPopupMode(QToolButton.MenuButtonPopup)
        lay.addWidget(_sep())

        self.zoom_buttons = []
        for icon, key, sig in ((icons.zoom_out, "zoom_out",
                                self.zoomOutRequested),
                               (icons.fit_width, "fit", self.fitRequested),
                               (icons.zoom_in, "zoom_in",
                                self.zoomInRequested)):
            b = button(icon(), "", tooltips.rich(key))
            b.clicked.connect(sig)
            self.zoom_buttons.append(b)
        lay.addWidget(_sep())

        self.theme_switch = ThemeSwitch()
        self.theme_switch.clicked.connect(
            lambda on: self.themeChosen.emit("Dark" if on else "Light"))
        lay.addWidget(self.theme_switch)

    def set_theme(self, name: str) -> None:
        """Show the presentation's theme without emitting themeChosen."""
        sw = self.theme_switch
        sw.blockSignals(True)
        from .model import theme_is_dark
        sw.setChecked(theme_is_dark(name))
        sw.blockSignals(False)
        sw.update()

    def set_view(self, key: str) -> None:
        b = self.views.get(key)
        if b is not None and not b.isChecked():
            b.setChecked(True)

    def set_counter(self, text: str) -> None:
        self.counter.setText(text)
