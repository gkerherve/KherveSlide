"""PowerPoint ribbon (as KherveTeX's Word ribbon and KherveSheet's Excel
one): flat text tabs with PowerPoint's orange-red bar under the open one,
the groups on a white rounded band, big buttons with two-line labels for
the main command of a group and three rows of small buttons beside them.
Hover and pressed states are PowerPoint's neutral grey — no other colour.

The ribbon only arranges things the window already owns — QActions and
a few widgets (combos, galleries) — so the classic toolbars and the
ribbon can be swapped at run time without rebuilding any state."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QColor
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QSizePolicy, QTabWidget,
    QToolButton, QVBoxLayout, QWidget,
)

from .ppt_colors import ACCENT

_LARGE = QSize(32, 32)
_SMALL = QSize(18, 18)
# PowerPoint's grid: three small rows are as tall as one big button.
_ROW_H = 24
_BODY_H = 3 * _ROW_H + 2 * 2
# PowerPoint's grey, translucent so it reads on the light and dark themes.
HOVER = "rgba(128, 128, 128, 46)"
PRESSED = "rgba(128, 128, 128, 84)"

_QSS = """
QTabWidget#PowerPointRibbon::pane {{
    background: palette(base);
    border: 1px solid rgba(128, 128, 128, 70);
    border-radius: 8px; top: -1px; margin: 0 6px 4px 6px;
}}
QTabWidget#PowerPointRibbon > QTabBar {{ qproperty-drawBase: 0; }}
QTabWidget#PowerPointRibbon > QTabBar::tab {{
    background: transparent; border: none;
    color: palette(window-text);
    padding: 6px 10px 4px 10px; margin: 0 1px;
    border-bottom: 3px solid transparent; font-size: 13px;
}}
QTabWidget#PowerPointRibbon > QTabBar::tab:first {{ margin-left: 8px; }}
QTabWidget#PowerPointRibbon > QTabBar::tab:hover {{
    background: {hover}; border-radius: 4px;
}}
QTabWidget#PowerPointRibbon > QTabBar::tab:selected {{
    font-weight: 600; border-bottom: 3px solid {accent};
    border-radius: 0;
}}
QWidget#RibbonPage {{ background: transparent; }}
QWidget#RibbonPage QToolButton, QWidget#RibbonCorner QToolButton {{
    font-size: 11px; padding: 1px 3px;
    border: 1px solid transparent; border-radius: 4px;
}}
QWidget#RibbonPage QToolButton:hover,
QWidget#RibbonCorner QToolButton:hover {{ background: {hover}; }}
QWidget#RibbonPage QToolButton:checked,
QWidget#RibbonPage QToolButton:pressed,
QWidget#RibbonCorner QToolButton:checked,
QWidget#RibbonCorner QToolButton:pressed {{ background: {pressed}; }}
QWidget#RibbonPage QToolButton::menu-indicator {{
    subcontrol-origin: padding; subcontrol-position: bottom center;
    bottom: 1px;
}}
QWidget#RibbonPage QToolButton[popupMode="1"] {{ padding-right: 12px; }}
QWidget#RibbonPage QToolButton::menu-button {{
    width: 11px; border: 1px solid transparent; background: transparent;
    border-top-right-radius: 4px; border-bottom-right-radius: 4px;
}}
QWidget#RibbonPage QToolButton::menu-button:hover {{
    background: {hover}; border-left: 1px solid rgba(128, 128, 128, 60);
}}
QWidget#RibbonPage QToolButton::menu-arrow {{ width: 7px; height: 7px; }}
QWidget#RibbonPage QToolButton[ribbonLargeMenu="true"]::menu-indicator {{
    image: none; width: 0;
}}
QWidget#RibbonPage QToolButton[ribbonSmallMenu="true"] {{
    padding-right: 12px;
}}
QWidget#RibbonPage QToolButton[ribbonSmallMenu="true"]::menu-indicator {{
    subcontrol-origin: padding; subcontrol-position: right center;
    right: 2px; bottom: 0; width: 7px; height: 7px;
}}
QWidget#RibbonCorner QToolButton[cornerMenu="true"] {{
    font-size: 9px; color: palette(placeholder-text); padding-right: 2px;
}}
QWidget#RibbonCorner QToolButton[cornerMenu="true"]::menu-indicator {{
    image: none; width: 0;
}}
QWidget#RibbonPage QComboBox {{ font-size: 12px; min-height: 18px;
    max-height: 20px; padding: 0 2px 0 4px; }}
QLabel#RibbonCaption {{ font-size: 10px; color: palette(placeholder-text); }}
QFrame#RibbonSeparator {{ background: rgba(128, 128, 128, 70);
    margin: 4px 0 6px 0; }}
"""


def ribbon_qss(accent: str = ACCENT) -> str:
    return _QSS.format(accent=accent, hover=HOVER, pressed=PRESSED)


def _short(action: QAction) -> str:
    """Menu text without the & accelerator or a trailing ellipsis."""
    return action.text().replace("&&", "\0").replace("&", "") \
        .replace("\0", "&").rstrip(".…").strip()


def big_label(text: str) -> str:
    """Always two lines, as PowerPoint's big buttons ("New\\nSlide",
    "Header &\\nFooter"): a long label breaks at the space nearest its
    middle, a one-word label gets a blank second line so every icon sits
    at the same height."""
    if " " not in text:
        return text + "\n "
    mid = len(text) / 2
    at = min((i for i, ch in enumerate(text) if ch == " "),
             key=lambda i: abs(i - mid))
    return text[:at] + "\n" + text[at + 1:]


def _shown(text: str) -> str:
    return text.replace("&", "&&")        # a literal & (Qt reads mnemonics)


def _button(action: QAction, large: bool, text: bool) -> QToolButton:
    b = QToolButton()
    b.setDefaultAction(action)
    b.setAutoRaise(True)
    # Clicking a ribbon button must not blur (and commit) the in-place
    # text editor — Bold etc. then format just the selected run.
    b.setFocusPolicy(Qt.NoFocus)
    # A drop-down beside the button (PowerPoint's Paste ▾), kept off the action
    # itself so the action stays a plain item in the menu bar.
    menu = action.property("ribbon_menu")
    if menu is not None:
        b.setMenu(menu)
        b.setPopupMode(QToolButton.InstantPopup
                       if action.property("ribbon_instant")
                       else QToolButton.MenuButtonPopup)
    if large:
        b.setIconSize(_LARGE)
        b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        b.setMinimumWidth(50)
        b.setFixedHeight(_BODY_H)
        label = _shown(big_label(_short(action)))
        if menu is not None and action.property("ribbon_instant"):
            # PowerPoint draws a drop-down's arrow after the label's last
            # line; Qt's own indicator sat under the button, on top of a
            # two-line label.
            first, _nl, last = label.partition("\n")
            label = f"{first}\n{last.strip()} \u25BE".replace("\n ", "\n")
            b.setProperty("ribbonLargeMenu", True)
    else:
        b.setIconSize(_SMALL)
        b.setFixedHeight(_ROW_H)
        if menu is not None and action.property("ribbon_instant") and text:
            # A small drop-down: its arrow beside the label, not under it.
            b.setProperty("ribbonSmallMenu", True)
        if text:
            b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
            label = _shown(_short(action))
        else:
            b.setToolButtonStyle(Qt.ToolButtonIconOnly)
            b.setMinimumWidth(_ROW_H + 2)
            return b
    b.setText(label)
    # The button resets its text to the action's whenever the action
    # changes (a toggle, say), which would undo the label above.
    action.changed.connect(lambda: b.setText(label))
    return b


class RibbonTab(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("RibbonPage")
        self._lay = QHBoxLayout(self)
        self._lay.setContentsMargins(6, 4, 6, 0)
        self._lay.setSpacing(0)
        self._lay.addStretch(1)

    def add_group(self, label: str, *, large=(), rows=(),
                  text: bool = False) -> None:
        """A group: `large` actions/widgets as big buttons, then `rows`
        (lists of actions/widgets) stacked as small buttons; `text`
        shows labels beside the small icons."""
        box = QWidget()
        v = QVBoxLayout(box)
        v.setContentsMargins(4, 0, 4, 1)
        v.setSpacing(0)
        body = QHBoxLayout()
        body.setSpacing(1)
        for it in large:
            if isinstance(it, QAction):
                body.addWidget(_button(it, True, True))
            else:
                body.addWidget(it, 0, Qt.AlignVCenter)
        if rows:
            # Each row packs on its own (PowerPoint's Font group: combos on
            # top, B / I / x² below), not in shared grid columns.
            col = QVBoxLayout()
            col.setSpacing(2)
            col.addStretch(1)
            for row in rows:
                line = QHBoxLayout()
                line.setSpacing(0)
                for it in row:
                    if isinstance(it, QAction):
                        line.addWidget(_button(it, False, text))
                    else:
                        line.addWidget(it)
                line.addStretch(1)
                col.addLayout(line)
            col.addStretch(1)
            body.addLayout(col)
        holder = QWidget()
        holder.setFixedHeight(_BODY_H)
        holder.setLayout(body)
        body.setContentsMargins(0, 0, 0, 0)
        v.addWidget(holder, 0, Qt.AlignLeft)
        v.addStretch(1)
        cap = QLabel(label)
        cap.setObjectName("RibbonCaption")
        cap.setAlignment(Qt.AlignHCenter)
        v.addWidget(cap)
        self._lay.insertWidget(self._lay.count() - 1, box)
        sep = QFrame()
        sep.setObjectName("RibbonSeparator")
        sep.setFixedWidth(1)
        self._lay.insertWidget(self._lay.count() - 1, sep)

    def clear(self) -> None:
        """Remove every group (a tab rebuilt for what is selected)."""
        while self._lay.count() > 1:
            w = self._lay.takeAt(0).widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()

    def groups(self) -> list[str]:
        """The group captions, left to right."""
        return [w.text() for w in self.findChildren(QLabel, "RibbonCaption")]


class Ribbon(QTabWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("PowerPointRibbon")
        self.setDocumentMode(False)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setFixedHeight(_BODY_H + 58)
        self.apply_accent(ACCENT)

    def apply_accent(self, accent: str) -> None:
        """PowerPoint's orange-red (a lighter one on the dark theme)."""
        self.accent = accent
        self.setStyleSheet(ribbon_qss(accent))
        for i in range(self.count()):
            if any(t is self.widget(i) for _k, t in
                   getattr(self, "_contextual", [])):
                self.tabBar().setTabTextColor(i, QColor(accent))

    def add_file_tab(self, open_backstage) -> None:
        """PowerPoint's File tab, first: clicking it opens the backstage
        (*open_backstage*) and the ribbon stays on the tab it was on."""
        self.insertTab(0, QWidget(), "File")
        self.tabBar().setTabToolTip(
            0, "File: new, open, info, save, print, share, export")
        self._file_cb = open_backstage
        self._last = 1 if self.count() > 1 else 0
        self.setCurrentIndex(self._last)
        self.currentChanged.connect(self._on_current)

    def _on_current(self, index: int) -> None:
        if index == 0 and getattr(self, "_file_cb", None) is not None:
            self.blockSignals(True)
            self.setCurrentIndex(self._last)
            self.blockSignals(False)
            self._file_cb()
        else:
            self._last = index

    def first_tab(self) -> int:
        """The first real tab (Home): after File when there is one."""
        return 1 if getattr(self, "_file_cb", None) is not None else 0

    def add_tab(self, name: str) -> RibbonTab:
        tab = RibbonTab()
        self.addTab(tab, name)
        return tab

    def tab_names(self) -> list[str]:
        return [self.tabText(i) for i in range(self.count())]

    def tab(self, name: str) -> RibbonTab | None:
        for i in range(self.count()):
            if self.tabText(i) == name:
                return self.widget(i)
        return None

    def add_contextual_tab(self, name: str, kind: str) -> RibbonTab:
        """A tab that appears only while that kind of object is selected
        (PowerPoint's Shape Format / Picture Format / Table tabs), its name
        in PowerPoint's accent colour."""
        tab = self.add_tab(name)
        idx = self.indexOf(tab)
        self.tabBar().setTabTextColor(idx, QColor(self.accent))
        self.setTabVisible(idx, False)
        self._contextual = getattr(self, "_contextual", [])
        self._contextual.append((kind, tab))
        return tab

    def show_context(self, kind) -> None:
        """Show the contextual tabs of *kind* (one name or several)."""
        kinds = set(kind) if isinstance(kind, (tuple, list, set)) \
            else {kind}
        for k, tab in getattr(self, "_contextual", []):
            idx = self.indexOf(tab)
            visible = k in kinds
            if self.isTabVisible(idx) != visible:
                if not visible and self.currentIndex() == idx:
                    self.setCurrentIndex(self.first_tab())
                self.setTabVisible(idx, visible)

    def set_corner(self, actions, corner: Qt.Corner, labelled=()) -> None:
        """Always-visible buttons beside the tabs (PowerPoint's Save / Undo
        / Redo and, at the right, its Share-style buttons); those in
        `labelled` show their name."""
        w = QWidget()
        w.setObjectName("RibbonCorner")
        h = QHBoxLayout(w)
        h.setContentsMargins(4, 0, 10, 0)
        h.setSpacing(0)
        for a in actions:
            if a is None:
                line = QFrame()
                line.setObjectName("RibbonSeparator")
                line.setFixedSize(1, _ROW_H)
                h.addSpacing(4)
                h.addWidget(line)
                h.addSpacing(4)
            else:
                b = _button(a, False, a in labelled)
                if a.property("ribbon_menu") is not None:
                    # kTeX's "? ▾": a small caret beside the icon, not
                    # Qt's arrow drawn over it.
                    b.setProperty("cornerMenu", True)
                    b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
                    b.setText("▾")
                    a.changed.connect(lambda b=b: b.setText("▾"))
                h.addWidget(b)
        self.setCornerWidget(w, corner)


def menu_action(icon, text: str, menu, parent) -> QAction:
    """A ribbon button that only opens `menu` (PowerPoint's Shapes ▾,
    Themes ▾): one click shows the menu's own items."""
    a = QAction(icon, text, parent)
    # Not a.setMenu(menu): the button then showed a menu holding the action
    # again, its real items one level further in ("Slide Size ▸ …").
    a.setProperty("ribbon_menu", menu)
    a.setProperty("ribbon_instant", True)
    return a
