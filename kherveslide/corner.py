"""kTeX's top-right corner, so the two apps look and work alike.

* On the title bar: Comments, the mode pill (Editing ▾ — Editing /
  Reviewing / Viewing, as Word's) and Share ▾  (``ModeButton``).
* The strip under the title bar, at the right: Send feedback, the coffee
  mug (Buy me a coffee) and the Search tools box (``TopStrip``).
* Settings (the gear at the right of the tab row): ``SettingsDialog``.

Wording is kTeX's (src/ui/WordControls.tsx, Ribbon.tsx, HelpDialogs.tsx).
"""
from __future__ import annotations

import platform
from pathlib import Path
from urllib.parse import quote

from PySide6.QtCore import QSettings, QSize, Qt, QTimer, QUrl, Signal
from PySide6.QtGui import QAction, QActionGroup, QDesktopServices, QPixmap
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout,
    QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMenu,
    QToolButton, QVBoxLayout, QWidget,
)

from . import icons

FEEDBACK_EMAIL = "g.kerherve@ic.ac.uk"
COFFEE_URL = "https://buymeacoffee.com/gkerherve"
_QR = Path(__file__).with_name("buymeacoffee_qr.png")

# Word's mode menu, worded for slides: kSlide has no Track Changes, so
# Reviewing keeps the slides as they are and lets you comment.
MODES = (
    ("editing", "Editing", "Edit the presentation directly", "mode_editing"),
    ("reviewing", "Reviewing",
     "The slides stay as they are; you can comment", "mode_reviewing"),
    ("viewing", "Viewing",
     "Read the presentation; nothing can be changed", "mode_viewing"),
)


def _settings() -> QSettings:
    return QSettings("kherveDOC", "KherveSlide")


# ------------------------------------------------------------ the mode pill
class ModeButton(QToolButton):
    """Editing ▾ on the title bar; ``modeChanged`` carries the new mode."""

    modeChanged = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("TitleMode")
        self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.setPopupMode(QToolButton.InstantPopup)
        self.setFocusPolicy(Qt.NoFocus)
        self.setIconSize(QSize(15, 15))
        menu = QMenu(self)
        menu.setToolTipsVisible(True)
        group = QActionGroup(self)
        self._acts = {}
        for key, label, text, icon in MODES:
            a = QAction(getattr(icons, icon)(), f"{label}\t{text}", self,
                        checkable=True)
            a.setToolTip(text)
            a.setStatusTip(text)
            group.addAction(a)
            menu.addAction(a)
            a.triggered.connect(lambda _=False, k=key: self.set_mode(k))
            self._acts[key] = a
        self.setMenu(menu)
        self.mode = "editing"
        self._show()

    def set_mode(self, mode: str, emit: bool = True) -> None:
        if mode not in self._acts:
            return
        changed = mode != self.mode
        self.mode = mode
        self._show()
        if changed and emit:
            self.modeChanged.emit(mode)

    def _show(self) -> None:
        key, label, text, icon = next(m for m in MODES if m[0] == self.mode)
        self._acts[key].setChecked(True)
        self.setIcon(getattr(icons, icon)("#ffffff"))
        self.setText(f"{label} ▾")
        self.setToolTip(f"{label}: {text}")


# ------------------------------------------------------- feedback / coffee
def send_feedback(version: str = "") -> None:
    """kTeX's Send feedback: a new mail to the author, with the version and
    the system filled in."""
    body = (f"\n\n—\nkSlide {version}\n{platform.system()} "
            f"{platform.release()} ({platform.machine()})")
    QDesktopServices.openUrl(QUrl(
        f"mailto:{FEEDBACK_EMAIL}?subject={quote('kSlide feedback')}"
        f"&body={quote(body)}"))


def show_coffee(parent=None) -> None:
    """Help ▸ Buy me a coffee, as kTeX: the QR code and the link."""
    dlg = QDialog(parent)
    dlg.setWindowTitle("Buy me a coffee")
    v = QVBoxLayout(dlg)
    v.addWidget(QLabel("kSlide is free. If it helps you, you can buy me a "
                       "coffee — thank you!"))
    qr = QLabel()
    qr.setAlignment(Qt.AlignCenter)
    pix = QPixmap(str(_QR))
    if not pix.isNull():
        qr.setPixmap(pix.scaled(200, 200, Qt.KeepAspectRatio,
                                Qt.SmoothTransformation))
    v.addWidget(qr)
    link = QLabel(f'Scan the code with your phone, or open '
                  f'<a href="{COFFEE_URL}">buymeacoffee.com/gkerherve</a>.')
    link.setOpenExternalLinks(True)
    v.addWidget(link)
    bb = QDialogButtonBox(QDialogButtonBox.Close)
    bb.rejected.connect(dlg.reject)
    v.addWidget(bb)
    dlg.exec()


# ------------------------------------------------------------ Search tools
def ribbon_tools(ribbon) -> list[dict]:
    """Every button of the ribbon's tabs, as kTeX's tool search lists them:
    {label, where ("Tab ▸ Group"), icon, tab, button, action}. Items of a
    button's drop-down come too ("Tab ▸ Group ▸ Button")."""
    out, seen = [], set()
    first = ribbon.first_tab() if hasattr(ribbon, "first_tab") else 0
    contextual = {id(t) for _k, t in getattr(ribbon, "_contextual", [])}
    for i in range(first, ribbon.count()):
        page = ribbon.widget(i)
        if page is None or id(page) in contextual:
            continue
        tab = ribbon.tabText(i).replace("&", "")
        for cap in page.findChildren(QLabel, "RibbonCaption"):
            group_box = cap.parentWidget()
            where = f"{tab} ▸ {cap.text()}"
            for b in group_box.findChildren(QToolButton):
                a = b.defaultAction()
                label = _clean(b.text() or (a.text() if a else "")
                               or b.toolTip())
                if not label:
                    continue
                key = (label, where)
                if key not in seen:
                    seen.add(key)
                    out.append({"label": label, "where": where,
                                "icon": b.icon(), "tab": i, "button": b,
                                "action": None})
                menu = b.menu() or (a.menu() if a else None) or \
                    (a.property("ribbon_menu") if a else None)
                if menu is None:
                    continue
                for ma in menu.actions():
                    if ma.isSeparator() or ma.menu() is not None:
                        continue
                    sub = _clean(ma.text())
                    if not sub or (sub, where) in seen:
                        continue
                    seen.add((sub, where))
                    out.append({"label": sub, "where": f"{where} ▸ {label}",
                                "icon": ma.icon(), "tab": i, "button": b,
                                "action": ma})
    return out


def _clean(text: str) -> str:
    text = (text or "").split("\t")[0]
    return " ".join(text.replace("&&", "\0").replace("&", "")
                    .replace("\0", "&").split()).rstrip(" ▾")


def search_tools(tools: list[dict], query: str) -> list[dict]:
    """Tools whose name (best) or place matches every word of *query*."""
    words = query.casefold().split()
    if not words:
        return []
    hits = []
    for t in tools:
        name, where = t["label"].casefold(), t["where"].casefold()
        if all(w in name or w in where for w in words):
            score = (0 if name.startswith(words[0]) else
                     1 if all(w in name for w in words) else 2)
            hits.append((score, len(name), t))
    hits.sort(key=lambda h: (h[0], h[1]))
    return [h[2] for h in hits[:30]]


class ToolSearch(QLineEdit):
    """kTeX's Search tools box: type what you want to do; each tool shows
    where it lives (Tab ▸ Group); Enter or a click opens that tab and runs
    it. Empty, it lists the tools found before (Recent)."""

    def __init__(self, ribbon, parent=None) -> None:
        super().__init__(parent)
        self._ribbon = ribbon
        self.setObjectName("ToolSearch")
        self.setPlaceholderText("Search tools")
        self.setClearButtonEnabled(True)
        self.addAction(icons.search_glass(), QLineEdit.LeadingPosition)
        self.setFixedWidth(220)
        self.setToolTip("Search tools: type what you want to do")
        self._list = QListWidget()
        self._list.setWindowFlags(Qt.ToolTip | Qt.FramelessWindowHint)
        self._list.setFocusPolicy(Qt.NoFocus)
        self._list.setMouseTracking(True)
        self._list.setIconSize(QSize(18, 18))
        self._list.itemClicked.connect(self._go_item)
        self._list.itemEntered.connect(
            lambda it: self._list.setCurrentItem(it))
        self._tools: list[dict] | None = None
        self._hits: list[dict] = []
        self.textEdited.connect(lambda _t: self._refresh())

    # The tools are read when first needed: contextual tabs and element
    # tabs are built later than the window.
    def tools(self) -> list[dict]:
        if self._tools is None:
            self._tools = ribbon_tools(self._ribbon)
        return self._tools

    def _recent(self) -> list[tuple[str, str]]:
        raw = _settings().value("tool_search_recent", []) or []
        if isinstance(raw, str):
            raw = [raw]
        out = []
        for r in raw:
            if isinstance(r, str) and "\x1f" in r:
                out.append(tuple(r.split("\x1f", 1)))
        return out[:8]

    def _remember(self, t: dict) -> None:
        key = f"{t['label']}\x1f{t['where']}"
        keep = [f"{a}\x1f{b}" for a, b in self._recent()
                if f"{a}\x1f{b}" != key]
        _settings().setValue("tool_search_recent", [key] + keep[:7])

    def _refresh(self) -> None:
        q = self.text().strip()
        if q:
            self._hits = search_tools(self.tools(), q)
        else:
            by_key = {(t["label"], t["where"]): t for t in self.tools()}
            self._hits = [by_key[k] for k in self._recent() if k in by_key]
        self._list.clear()
        if q and not self._hits:
            it = QListWidgetItem(f"No tool matches “{q}”.")
            it.setFlags(Qt.NoItemFlags)
            self._list.addItem(it)
        for t in self._hits:
            it = QListWidgetItem(t["icon"], f"{t['label']}    —    "
                                 f"{t['where']}")
            it.setToolTip(t["where"])
            self._list.addItem(it)
        if self._list.count():
            self._list.setCurrentRow(0)
            self._place()
            self._list.show()
        else:
            self._list.hide()

    def _place(self) -> None:
        w = 440
        rows = min(self._list.count(), 14)
        h = rows * max(self._list.sizeHintForRow(0), 22) + 6
        pos = self.mapToGlobal(self.rect().bottomRight())
        self._list.setGeometry(pos.x() - w, pos.y() + 3, w, h)

    def focusInEvent(self, ev) -> None:
        super().focusInEvent(ev)
        self._tools = None              # tabs may have changed
        self._refresh()

    def focusOutEvent(self, ev) -> None:
        super().focusOutEvent(ev)
        QTimer.singleShot(150, self._list.hide)

    def keyPressEvent(self, ev) -> None:
        k = ev.key()
        if k in (Qt.Key_Down, Qt.Key_Up) and self._list.isVisible():
            row = self._list.currentRow() + (1 if k == Qt.Key_Down else -1)
            self._list.setCurrentRow(max(0, min(self._list.count() - 1, row)))
            return
        if k in (Qt.Key_Return, Qt.Key_Enter):
            self._go(self._list.currentRow())
            return
        if k == Qt.Key_Escape:
            self.clear()
            self._list.hide()
            self.clearFocus()
            return
        super().keyPressEvent(ev)

    def _go_item(self, item) -> None:
        self._go(self._list.row(item))

    def _go(self, row: int) -> None:
        if not 0 <= row < len(self._hits):
            return
        t = self._hits[row]
        self._remember(t)
        self._list.hide()
        self.clear()
        self.clearFocus()
        run_tool(self._ribbon, t)


def run_tool(ribbon, t: dict) -> None:
    """Open the tool's tab and run it (a drop-down button opens its menu)."""
    ribbon.setCurrentIndex(t["tab"])
    b, a = t["button"], t["action"]
    if a is not None:
        a.trigger()
    elif b.popupMode() == QToolButton.InstantPopup and (
            b.menu() is not None or (b.defaultAction() is not None
                                     and b.defaultAction().menu())):
        QTimer.singleShot(0, b.showMenu)
    else:
        b.click()


# ------------------------------------------------------------ the strip
class TopStrip(QWidget):
    """The row under the title bar: Send feedback, the coffee mug and
    Search tools at the right, as kTeX's."""

    def __init__(self, ribbon, version: str = "", dark: bool = False,
                 parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("TopStrip")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedHeight(30)
        fg, line = ("#e6e6e6", "#5a5a5a") if dark else ("#242424", "#c8c8c8")
        bg = "#2b2b2b" if dark else "#ffffff"
        self.setStyleSheet(f"""
            QWidget#TopStrip {{ background: {bg}; }}
            QToolButton#Feedback {{ border: 1px solid {line};
                border-radius: 10px; padding: 1px 8px; color: {fg};
                background: transparent; font-size: 12px; }}
            QToolButton#Feedback:hover {{ border-color: #C43E1C; }}
            QToolButton#Coffee {{ border: 1px solid rgba(0, 0, 0, 0);
                border-radius: 12px; padding: 1px 3px;
                background: transparent; }}
            QToolButton#Coffee:hover {{ border: 1px solid #C43E1C; }}
            QLineEdit#ToolSearch {{ border: 1px solid {line};
                border-radius: 11px; padding: 1px 4px; min-height: 20px;
                qproperty-alignment: 'AlignLeft | AlignVCenter';
                background: {"#1e1e1e" if dark else "#ffffff"};
                color: {fg}; }}
            QLineEdit#ToolSearch:focus {{ border-color: #C43E1C; }}
        """)
        h = QHBoxLayout(self)
        h.setContentsMargins(10, 2, 12, 2)
        h.setSpacing(4)
        h.addStretch(1)
        fb = QToolButton()
        fb.setObjectName("Feedback")
        fb.setText("Send feedback")
        fb.setToolTip(f"Email your feedback to {FEEDBACK_EMAIL}")
        fb.setFocusPolicy(Qt.NoFocus)
        fb.clicked.connect(lambda: send_feedback(version))
        h.addWidget(fb)
        cup = QToolButton()
        cup.setObjectName("Coffee")
        cup.setIcon(icons.coffee_icon())
        cup.setIconSize(QSize(18, 18))
        cup.setToolTip("Buy me a coffee: support kSlide (shows a QR code)")
        cup.setFocusPolicy(Qt.NoFocus)
        cup.clicked.connect(lambda: show_coffee(self.window()))
        h.addWidget(cup)
        h.addSpacing(8)
        self.search = ToolSearch(ribbon)
        h.addWidget(self.search)
        self.feedback, self.coffee = fb, cup


# ------------------------------------------------------------ Settings
class SettingsDialog(QDialog):
    """Settings: your name (on comments) and how kSlide starts, as kTeX's
    Preferences. Each value is read and written in QSettings."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        from .welcome import LAYOUT_DEFAULT, LAYOUT_TEXT, normalise_layout
        self.setWindowTitle("Settings")
        s = _settings()
        form = QFormLayout()
        self.name = QLineEdit(s.value("comment_author", "") or "")
        import getpass
        self.name.setPlaceholderText(getpass.getuser())
        self.name.setToolTip("Shown on your comments")
        form.addRow("Your name:", self.name)
        self.layout_box = QComboBox()
        for key, (label, tip) in LAYOUT_TEXT.items():
            self.layout_box.addItem(label, key)
            self.layout_box.setItemData(self.layout_box.count() - 1, tip,
                                        Qt.ToolTipRole)
        cur = normalise_layout(s.value("layout_mode", LAYOUT_DEFAULT))
        self.layout_box.setCurrentIndex(max(0, self.layout_box.findData(cur)))
        form.addRow("How to work:", self.layout_box)
        self.welcome = QCheckBox("Show the Welcome page at start")
        self.welcome.setChecked(s.value("show_welcome", True, type=bool))
        form.addRow("", self.welcome)
        self.autosave = QCheckBox("AutoSave presentations that have a file")
        self.autosave.setChecked(s.value("autosave", False, type=bool))
        form.addRow("", self.autosave)
        v = QVBoxLayout(self)
        v.addLayout(form)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(self.accept)
        bb.rejected.connect(self.reject)
        v.addWidget(bb)

    def values(self) -> dict:
        return {"comment_author": self.name.text().strip(),
                "layout_mode": self.layout_box.currentData(),
                "show_welcome": self.welcome.isChecked(),
                "autosave": self.autosave.isChecked()}
