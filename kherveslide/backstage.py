"""PowerPoint's File tab: the backstage view.

Clicking File (the first ribbon tab) covers the window under the title
bar, as PowerPoint does: a coloured column at the left — ← back, Home,
New, Open, Info, Save, Save As, Print, Share, Export, Close — and the
page of the chosen one beside it. Save, Save As, Print and Close act at
once; the others show a page of big buttons.

It only arranges the window's own commands (passed in as callables) and
holds no state of the presentation."""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QIcon, QColor, QPainter
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QListWidget, QListWidgetItem,
    QPushButton, QScrollArea, QStackedWidget, QToolButton, QVBoxLayout,
    QWidget,
)

from . import icons

PAGES = ("Home", "New", "Open", "Info")
ACTIONS = ("Save", "Save As", "Print")
MORE_PAGES = ("Share", "Export")


class _Column(QWidget):
    """The coloured column (PowerPoint's backstage band)."""

    def __init__(self, colour: str, parent=None) -> None:
        super().__init__(parent)
        self.colour = QColor(colour)
        self.setFixedWidth(200)

    def paintEvent(self, _ev) -> None:
        p = QPainter(self)
        p.fillRect(self.rect(), self.colour)
        p.end()


def _nav_button(text: str) -> QPushButton:
    b = QPushButton(text)
    b.setCheckable(True)
    b.setCursor(Qt.PointingHandCursor)
    b.setFocusPolicy(Qt.NoFocus)
    b.setObjectName("BackstageNav")
    return b


def _big(icon, text: str, slot, tip: str = "") -> QToolButton:
    b = QToolButton()
    b.setObjectName("BackstageBig")
    if icon is not None:
        b.setIcon(icon)
    b.setIconSize(QSize(40, 40))
    b.setText(text)
    b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
    b.setFixedSize(QSize(150, 118))
    b.setCursor(Qt.PointingHandCursor)
    b.setToolTip(tip or text)
    b.clicked.connect(slot)
    return b


def _heading(text: str) -> QLabel:
    lab = QLabel(text)
    lab.setObjectName("BackstageHeading")
    return lab


def _sub(text: str) -> QLabel:
    lab = QLabel(text)
    lab.setObjectName("BackstageSub")
    lab.setWordWrap(True)
    return lab


class _Grid(QWidget):
    """Big buttons in rows of *cols*."""

    def __init__(self, buttons: list, cols: int = 5) -> None:
        super().__init__()
        g = QGridLayout(self)
        g.setContentsMargins(0, 0, 0, 0)
        g.setSpacing(10)
        for i, b in enumerate(buttons):
            g.addWidget(b, i // cols, i % cols)
        g.setColumnStretch(cols, 1)


class Backstage(QWidget):
    """The File view. *cmd* maps command names to callables; *recent*
    gives the recent files; *templates* / *examples* the names to start
    from; *info* gives (label, value) rows about the open presentation."""

    closed = Signal()

    def __init__(self, cmd: dict[str, Callable], *,
                 recent: Callable[[], list[str]],
                 templates: Callable[[], list[str]],
                 examples: Callable[[], list[str]],
                 info: Callable[[], list[tuple[str, str]]],
                 accent: str = "#C43E1C", dark: bool = False,
                 thumbs: Callable | None = None,
                 parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("Backstage")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.cmd = cmd
        self._recent, self._templates = recent, templates
        self._examples, self._info = examples, info
        # thumbs(kind, name) -> a picture of that template / example's
        # first slide (or None), for the New page's cards.
        self._thumbs = thumbs or (lambda kind, name: None)
        page_bg = "#1f1f1f" if dark else "#ffffff"
        text = "#f0f0f0" if dark else "#242424"
        self.setStyleSheet(f"""
            QWidget#Backstage {{ background: {page_bg}; }}
            QWidget#BackstagePage, QWidget#BackstagePage QWidget {{
                background: {page_bg}; color: {text}; }}
            QPushButton#BackstageNav {{
                color: #ffffff; background: transparent; border: none;
                text-align: left; padding: 9px 22px; font-size: 14px; }}
            QPushButton#BackstageNav:hover {{
                background: rgba(255, 255, 255, 40); }}
            QPushButton#BackstageNav:checked {{
                background: rgba(0, 0, 0, 55); font-weight: 600; }}
            QPushButton#BackstageBack {{
                color: #ffffff; background: transparent; border: none;
                font-size: 22px; padding: 10px 18px; text-align: left; }}
            QPushButton#BackstageBack:hover {{
                background: rgba(255, 255, 255, 40); }}
            QToolButton#BackstageBig {{
                border: 1px solid rgba(128, 128, 128, 70);
                border-radius: 6px; padding: 6px; font-size: 12px; }}
            QToolButton#BackstageBig:hover {{
                background: rgba(128, 128, 128, 40);
                border-color: {accent}; }}
            QLabel#BackstageHeading {{ font-size: 26px; font-weight: 300;
                padding: 4px 0 10px 0; }}
            QLabel#BackstageSub {{ font-size: 15px; font-weight: 600;
                padding: 14px 0 6px 0; }}
            QListWidget#BackstageRecent {{ border: none; font-size: 13px; }}
            QListWidget#BackstageRecent::item {{ padding: 7px 4px; }}
            QListWidget#BackstageRecent::item:hover {{
                background: rgba(128, 128, 128, 40); }}
        """)
        h = QHBoxLayout(self)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)

        col = _Column(accent)
        cv = QVBoxLayout(col)
        cv.setContentsMargins(0, 8, 0, 12)
        cv.setSpacing(0)
        back = QPushButton("←")
        back.setObjectName("BackstageBack")
        back.setToolTip("Back to the presentation (Esc)")
        back.setCursor(Qt.PointingHandCursor)
        back.setFocusPolicy(Qt.NoFocus)
        back.clicked.connect(self.close_view)
        cv.addWidget(back)
        cv.addSpacing(8)
        self.nav: dict[str, QPushButton] = {}
        for name in PAGES:
            b = _nav_button(name)
            b.clicked.connect(lambda _=False, n=name: self.show_page(n))
            cv.addWidget(b)
            self.nav[name] = b
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet("background: rgba(255,255,255,90);")
        cv.addSpacing(8)
        cv.addWidget(line)
        cv.addSpacing(8)
        for name in ACTIONS:
            b = _nav_button(name)
            b.setCheckable(False)
            b.clicked.connect(lambda _=False, n=name: self._act(n))
            cv.addWidget(b)
            self.nav[name] = b
        for name in MORE_PAGES:
            b = _nav_button(name)
            b.clicked.connect(lambda _=False, n=name: self.show_page(n))
            cv.addWidget(b)
            self.nav[name] = b
        b = _nav_button("Close")
        b.setCheckable(False)
        b.clicked.connect(lambda: self._act("Close"))
        cv.addWidget(b)
        self.nav["Close"] = b
        cv.addStretch(1)
        h.addWidget(col)

        self.stack = QStackedWidget()
        self.pages: dict[str, QWidget] = {}
        for name in PAGES + MORE_PAGES:
            page = QWidget()
            page.setObjectName("BackstagePage")
            scroll = QScrollArea()
            scroll.setWidgetResizable(True)
            scroll.setFrameShape(QFrame.NoFrame)
            scroll.setWidget(page)
            self.stack.addWidget(scroll)
            self.pages[name] = page
            QVBoxLayout(page).setContentsMargins(40, 28, 40, 28)
        h.addWidget(self.stack, 1)
        self.current = "Home"

    # -------------------------------------------------------- showing
    def open_view(self, page: str = "Home") -> None:
        self.show_page(page)
        self.show()
        self.raise_()
        self.setFocus()

    def close_view(self) -> None:
        self.hide()
        self.closed.emit()

    def keyPressEvent(self, ev) -> None:
        if ev.key() == Qt.Key_Escape:
            self.close_view()
            return
        super().keyPressEvent(ev)

    def _act(self, name: str) -> None:
        """Save / Save As / Print / Close: back to the presentation, then
        do it."""
        self.close_view()
        self.cmd[{"Save": "save", "Save As": "save_as", "Print": "print",
                  "Close": "close"}[name]]()

    def _run(self, key: str):
        def go():
            self.close_view()
            self.cmd[key]()
        return go

    def show_page(self, name: str) -> None:
        self.current = name
        for n, b in self.nav.items():
            if b.isCheckable():
                b.setChecked(n == name)
        page = self.pages[name]
        lay = page.layout()
        while lay.count():
            it = lay.takeAt(0)
            w = it.widget()
            if w is not None:
                w.deleteLater()
        getattr(self, "_page_" + name.lower())(lay)
        lay.addStretch(1)
        self.stack.setCurrentWidget(page.parentWidget().parentWidget())

    # ---------------------------------------------------------- pages
    def _new_buttons(self, limit: int | None = None) -> list:
        out = [_big(icons.file_new(), "Blank\npresentation",
                    self._run("new"))]
        names = [n for n in self._templates() if n != "Blank"]
        for n in names[:limit]:
            out.append(self._card("template", n) or _big(
                icons.slide_add(), n,
                lambda _=False, n_=n: self._start("template", n_)))
        return out

    def _card(self, kind: str, name: str):
        """A card with a picture of the presentation's first slide, as
        PowerPoint's New page; None when there is no picture."""
        try:
            pm = self._thumbs(kind, name)
        except Exception:
            pm = None
        if pm is None or pm.isNull():
            return None
        b = _big(QIcon(pm), name,
                 lambda _=False: self._start(kind, name))
        b.setIconSize(QSize(136, 77))
        return b

    def _start(self, kind: str, name: str) -> None:
        self.close_view()
        self.cmd[kind](name)

    def _recent_list(self, lay, limit: int = 12) -> None:
        files = self._recent()[:limit]
        if not files:
            lay.addWidget(QLabel("No recent presentations yet."))
            return
        lst = QListWidget()
        lst.setObjectName("BackstageRecent")
        for p in files:
            it = QListWidgetItem(icons.file_open(),
                                 f"{Path(p).stem}    —    {Path(p).parent}")
            it.setData(Qt.UserRole, p)
            it.setToolTip(p)
            lst.addItem(it)
        lst.setFixedHeight(min(len(files), limit) * 34 + 6)
        lst.itemActivated.connect(
            lambda it: self._start("open_path", it.data(Qt.UserRole)))
        lst.itemClicked.connect(
            lambda it: self._start("open_path", it.data(Qt.UserRole)))
        lay.addWidget(lst)

    def _page_home(self, lay) -> None:
        lay.addWidget(_heading("Good to see you"))
        lay.addWidget(_sub("New"))
        lay.addWidget(_Grid(self._new_buttons(4)))
        lay.addWidget(_sub("Recent"))
        self._recent_list(lay, 8)

    def _page_new(self, lay) -> None:
        lay.addWidget(_heading("New"))
        from .start_page import PPTX_HINT
        tip = QLabel(PPTX_HINT)
        tip.setWordWrap(True)
        tip.setObjectName("PptxHint")
        tip.setStyleSheet("color:#5C5C5C;")
        lay.addWidget(tip)
        lay.addWidget(_Grid(self._new_buttons()))
        ex = self._examples()
        if ex:
            lay.addWidget(_sub("Example presentations"))
            lay.addWidget(_Grid([
                self._card("example", n) or
                _big(icons.view_overview(), n,
                     lambda _=False, n_=n: self._start("example", n_))
                for n in ex]))

    def _page_open(self, lay) -> None:
        lay.addWidget(_heading("Open"))
        lay.addWidget(_Grid([
            _big(icons.file_open(), "Browse…", self._run("open")),
            _big(icons.slide_add(), "Import\nPowerPoint…",
                 self._run("import_pptx")),
            _big(icons.overleaf_get(), "From an\nOverleaf .zip…",
                 self._run("overleaf_zip_get"))]))
        lay.addWidget(_sub("Recent"))
        self._recent_list(lay)

    def _page_info(self, lay) -> None:
        lay.addWidget(_heading("Info"))
        grid = QGridLayout()
        grid.setHorizontalSpacing(24)
        for r, (k, v) in enumerate(self._info()):
            a = QLabel(k)
            a.setStyleSheet("color: palette(placeholder-text);")
            b = QLabel(v)
            b.setTextInteractionFlags(Qt.TextSelectableByMouse)
            grid.addWidget(a, r, 0, Qt.AlignTop)
            grid.addWidget(b, r, 1, Qt.AlignTop)
        grid.setColumnStretch(2, 1)
        holder = QWidget()
        holder.setLayout(grid)
        lay.addWidget(holder)
        lay.addWidget(_sub(""))
        lay.addWidget(_Grid([
            _big(icons.file_open(), "Open file\nlocation",
                 self._run("show_folder")),
            _big(icons.history(), "Version\nhistory", self._run("history")),
            _big(icons.header_footer() if hasattr(icons, "header_footer")
                 else None, "Header &&\nFooter…",
                 self._run("header_footer"))]))

    def _page_share(self, lay) -> None:
        lay.addWidget(_heading("Share"))
        lay.addWidget(_sub("Overleaf"))
        lay.addWidget(_Grid([
            _big(icons.overleaf_sync(), "Sync with\nOverleaf",
                 self._run("overleaf_sync")),
            _big(icons.overleaf_send(), "Send to\nOverleaf…",
                 self._run("overleaf_send")),
            _big(icons.overleaf_get(), "Get changes\nfrom Overleaf…",
                 self._run("overleaf_get")),
            _big(icons.overleaf_open(), "Open in\nOverleaf",
                 self._run("overleaf_open")),
            _big(icons.overleaf_setup(), "Set up\nOverleaf…",
                 self._run("overleaf_setup")),
            _big(icons.overleaf_link(), "Link to an\nOverleaf project…",
                 self._run("overleaf_link")),
            _big(icons.overleaf_zip(), "Download for\nOverleaf (.zip)…",
                 self._run("overleaf_zip"))]))
        lay.addWidget(_sub("Send a copy"))
        lay.addWidget(_Grid([
            _big(icons.export_pdf(), "PDF…", self._run("export_pdf")),
            _big(icons.slide_add(), "PowerPoint\n(.pptx)…",
                 self._run("export_pptx")),
            _big(icons.code(), "LaTeX source\n(.tex)…",
                 self._run("export_tex")),
            _big(icons.commit(), "Push to the\nGit remote",
                 self._run("git_push"))]))

    def _page_export(self, lay) -> None:
        lay.addWidget(_heading("Export"))
        lay.addWidget(_Grid([
            _big(icons.export_pdf(), "Create PDF…", self._run("export_pdf")),
            _big(icons.slide_add(), "PowerPoint\n(.pptx)…",
                 self._run("export_pptx")),
            _big(icons.code(), "LaTeX\n(.tex)…", self._run("export_tex")),
            _big(icons.export_zip(), "Everything\n(.zip)…",
                 self._run("export_zip")),
            _big(icons.overleaf_zip(), "Overleaf\n(.zip)…",
                 self._run("overleaf_zip"))]))
