"""PowerPoint's title bar: the coloured band across the top of the window
with AutoSave, Home, Save, Undo and Redo at the left, the presentation's
name in the middle, and Comments, Share and Search at the right.

It only arranges the window's own actions and menus (it holds no state);
the window keeps the AutoSave switch and the name up to date."""
from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (
    QAbstractButton, QHBoxLayout, QLabel, QSizePolicy, QToolButton, QWidget,
)

from . import icons

# PowerPoint for Mac's title band (sampled from PowerPoint itself), and the
# light peach of its Share button.
BAND = "#CF785D"
BAND_DARK = "#8A3A24"
SHARE_BG = "#F5DDD3"


class _Switch(QAbstractButton):
    """The small AutoSave on / off switch."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(QSize(30, 16))
        self.setFocusPolicy(Qt.NoFocus)

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(0.5, 0.5, self.width() - 1, self.height() - 1)
        on = self.isChecked()
        p.setPen(QColor("#ffffff"))
        p.setBrush(QColor("#ffffff") if on else QColor(0, 0, 0, 0))
        p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        d = r.height() - 5
        x = r.right() - d - 2.5 if on else r.left() + 2.5
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(BAND) if on else QColor("#ffffff"))
        p.drawEllipse(QRectF(x, r.top() + 2.5, d, d))
        p.end()


class TitleBar(QWidget):
    """The band. `actions` maps "home", "save", "undo", "redo", "comments"
    and "search" to QActions; `share_menu` and `more_menu` are QMenus."""

    autosaveToggled = Signal(bool)

    def __init__(self, actions: dict, share_menu, more_menu,
                 dark: bool = False, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("PowerPointTitleBar")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedHeight(34)
        self.setStyleSheet(f"""
            QWidget#PowerPointTitleBar {{
                background: {BAND_DARK if dark else BAND}; }}
            QWidget#PowerPointTitleBar QLabel {{ color: #ffffff; }}
            QWidget#PowerPointTitleBar QToolButton {{
                border: none; border-radius: 4px; padding: 2px;
                color: #ffffff; background: transparent; }}
            QWidget#PowerPointTitleBar QToolButton:hover {{
                background: rgba(255, 255, 255, 46); }}
            QWidget#PowerPointTitleBar QToolButton:pressed {{
                background: rgba(255, 255, 255, 80); }}
            QWidget#PowerPointTitleBar QToolButton::menu-indicator {{
                image: none; }}
            QWidget#PowerPointTitleBar QToolButton#TitleShare {{
                background: {SHARE_BG};
                color: #242424; border-radius: 13px;
                padding: 3px 12px 3px 8px; font-weight: 600; }}
            QWidget#PowerPointTitleBar QToolButton#TitleShare:hover {{
                background: #ffffff; }}
            QLabel#TitleName {{ font-weight: 600; font-size: 13px; }}
        """)
        h = QHBoxLayout(self)
        h.setContentsMargins(10, 0, 10, 0)
        h.setSpacing(4)

        self.autosave_label = QLabel("AutoSave")
        self.autosave = _Switch()
        self.autosave.toggled.connect(self.autosaveToggled)
        self.autosave.setToolTip(
            "AutoSave: save the presentation a few seconds after each "
            "change (once it has a file)")
        h.addWidget(self.autosave_label)
        h.addWidget(self.autosave)
        h.addSpacing(6)
        for key in ("home", "save", "undo", "redo"):
            h.addWidget(self._icon_button(actions[key]))
        more = QToolButton()
        more.setText("···")
        more.setToolTip("More commands")
        more.setMenu(more_menu)
        more.setPopupMode(QToolButton.InstantPopup)
        more.setFocusPolicy(Qt.NoFocus)
        h.addWidget(more)

        h.addStretch(1)
        self.name = QLabel("Presentation")
        self.name.setObjectName("TitleName")
        self.name.setAlignment(Qt.AlignCenter)
        h.addWidget(self.name)
        h.addStretch(1)

        h.addWidget(self._icon_button(actions["comments"]))
        share = QToolButton()
        share.setObjectName("TitleShare")
        share.setIcon(icons.share_icon())
        share.setText("Share ▾")
        share.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        share.setMenu(share_menu)
        share.setPopupMode(QToolButton.InstantPopup)
        share.setFocusPolicy(Qt.NoFocus)
        share.setToolTip("Share: export the PDF or PowerPoint, or push to "
                         "the Git remote")
        self.share = share
        h.addWidget(share)
        h.addWidget(self._icon_button(actions["search"]))
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    @staticmethod
    def _icon_button(action) -> QToolButton:
        b = QToolButton()
        b.setDefaultAction(action)
        b.setToolButtonStyle(Qt.ToolButtonIconOnly)
        b.setIconSize(QSize(18, 18))
        b.setFocusPolicy(Qt.NoFocus)
        return b

    def set_name(self, text: str) -> None:
        self.name.setText(text)

    def set_autosave(self, on: bool) -> None:
        self.autosave.blockSignals(True)
        self.autosave.setChecked(on)
        self.autosave.blockSignals(False)
        self.autosave.update()
