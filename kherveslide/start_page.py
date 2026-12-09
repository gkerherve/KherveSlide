"""The start page — PowerPoint's start screen, inside the main window.

As PowerPoint: a coloured rail at the left (Home, New, Open; Back and
Options below), then on Home the app's name with a Search box, a row of
themes (Blank Presentation first, then the templates, "More themes →"),
the Recommended card (the presentation edited last) and the Recents
table — name and folder, last opened. New shows every template and
example presentation; Open lists the recent files with Browse… and
Import PowerPoint…. Cancel (or Esc) goes back to the slides; Create
makes the theme picked in the row. The left frame is hidden meanwhile —
the page covers the whole window under the ribbon.
"""
from __future__ import annotations

import datetime as _dt
from pathlib import Path

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import (
    QColor, QFont, QIcon, QPainter, QPixmap,
)
from PySide6.QtWidgets import (
    QAbstractItemView, QButtonGroup, QCheckBox, QComboBox, QFrame,
    QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QPushButton, QScrollArea, QStackedWidget, QToolButton,
    QTreeWidget, QTreeWidgetItem, QVBoxLayout, QWidget,
)

from .welcome import LAYOUT_TEXT, LAYOUTS, normalise_layout

CARD_W = 168          # card thumbnail width (logical px)
RAIL = "#C43E1C"      # PowerPoint's colour, as the title bar
BLANK = "__blank__"   # the Blank Presentation card's key
EXAMPLE = "example:"  # theme cards made from example presentations

def _heading(text: str, size: float = 1.5) -> QLabel:
    lab = QLabel(text)
    f = lab.font()
    f.setBold(True)
    f.setPointSizeF(f.pointSizeF() + size)
    lab.setFont(f)
    lab.setStyleSheet("color:#333333; background: transparent;")
    return lab


class _CardList(QListWidget):
    """A single row of picture cards (thumbnail above its name)."""

    picked = Signal(str)
    activated = Signal(str)      # double-click (or Enter): open it now

    def __init__(self, parent=None, wrap: bool = False):
        super().__init__(parent)
        self._wrap = wrap
        self.setViewMode(QListWidget.IconMode)
        self.setFlow(QListWidget.LeftToRight)
        self.setWrapping(wrap)
        self.setResizeMode(QListWidget.Adjust)
        self.setMovement(QListWidget.Static)
        self.setIconSize(QSize(CARD_W, CARD_W * 9 // 16))
        self.setSpacing(8)
        self.setWordWrap(True)
        self.setHorizontalScrollMode(QListWidget.ScrollPerPixel)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.setFixedHeight(CARD_W * 9 // 16 + 58)
        self.setFrameShape(QListWidget.NoFrame)
        self.setStyleSheet(
            "QListWidget { background: transparent; }"
            "QListWidget::item { color: #333333; border-radius: 6px;"
            " padding: 4px; border: 1px solid transparent; }"
            "QListWidget::item:hover { background: rgba(222,106,20,40); }"
            "QListWidget::item:selected { background: rgba(222,106,20,70);"
            " color: #222222; }")
        self.itemClicked.connect(lambda it: self.picked.emit(
            it.data(Qt.UserRole)))
        self.itemActivated.connect(lambda it: self.activated.emit(
            it.data(Qt.UserRole)))

    def add_card(self, key: str, label: str, pixmap: QPixmap | None,
                 tip: str = "") -> QListWidgetItem:
        item = QListWidgetItem(QIcon(pixmap) if pixmap else QIcon(), label)
        item.setData(Qt.UserRole, key)
        item.setTextAlignment(Qt.AlignHCenter | Qt.AlignTop)
        if tip:
            item.setToolTip(tip)
        self.addItem(item)
        self.fit()
        return item

    def fit(self) -> None:
        """Size the cards so the whole row fits the width — no scrolling.
        A wrapping grid keeps full-size cards and grows to show them all."""
        if self._wrap:
            w, h = CARD_W, CARD_W * 9 // 16
            self.setIconSize(QSize(w, h))
            for i in range(self.count()):
                self.item(i).setSizeHint(QSize(w + 16, h + 46))
            per = max(1, (self.viewport().width()) // (w + 16 + 2 * self.spacing()))
            rows = max(1, -(-self.count() // per))
            self.setFixedHeight(rows * (h + 46 + 2 * self.spacing()) + 8)
            return
        n = max(1, self.count())
        avail = self.viewport().width() - 2
        w = int(max(90, min(CARD_W, avail / n - 2 * self.spacing() - 16)))
        h = w * 9 // 16
        self.setIconSize(QSize(w, h))
        self.setFixedHeight(h + 58)
        for i in range(self.count()):
            self.item(i).setSizeHint(QSize(w + 16, h + 46))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit()



def _white(icon: QIcon, size: int = 22) -> QIcon:
    """*icon* redrawn in white, for the coloured rail."""
    pm = icon.pixmap(size, size)
    out = QPixmap(pm.size())
    out.setDevicePixelRatio(pm.devicePixelRatio())
    out.fill(Qt.transparent)
    p = QPainter(out)
    p.drawPixmap(0, 0, pm)
    p.setCompositionMode(QPainter.CompositionMode_SourceIn)
    p.fillRect(out.rect(), QColor("white"))
    p.end()
    return QIcon(out)


def _home_icon() -> QIcon:
    pm = QPixmap(44, 44)
    pm.setDevicePixelRatio(2)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    pen = p.pen()
    pen.setColor(QColor("white"))
    pen.setWidthF(1.6)
    p.setPen(pen)
    from PySide6.QtCore import QPointF
    p.drawPolyline([QPointF(3, 11), QPointF(11, 4), QPointF(19, 11)])
    p.drawRect(QRectF(5.5, 10, 11, 9))
    p.drawRect(QRectF(9.5, 13.5, 3, 5.5))
    p.end()
    return QIcon(pm)


def _when(ts: float) -> str:
    """PowerPoint's "Last opened" wording: Today, Yesterday, a weekday
    within a week, else the date."""
    d = _dt.datetime.fromtimestamp(ts)
    days = (_dt.date.today() - d.date()).days
    hm = d.strftime("%H:%M")
    if days <= 0:
        return f"Today at {hm}"
    if days == 1:
        return f"Yesterday at {hm}"
    if days < 7:
        return f"{d.strftime('%a')} at {hm}"
    return d.strftime("%d/%m/%Y")


PPTX_HINT = ("Tip: drag a PowerPoint file (.pptx) onto this window to "
             "reuse its template and theme — its colours, fonts, "
             "backgrounds and slide layouts come with it.")

KSLIDE_HINT = ("Tip: a .kslide file is a zip holding everything — the "
               "slides, the LaTeX source, and every picture, video and "
               "element — so one file is all you need to send or back up.")


def _hint(text: str) -> QLabel:
    lab = QLabel(text)
    lab.setWordWrap(True)
    lab.setObjectName("PptxHint")
    lab.setStyleSheet("color:#5C5C5C; background: transparent;")
    return lab


def _section(text: str) -> QLabel:
    lab = QLabel(text)
    f = lab.font()
    f.setBold(True)
    f.setPointSizeF(f.pointSizeF() + 2)
    lab.setFont(f)
    lab.setStyleSheet("color:#222222; background: transparent;")
    return lab


def _link(text: str) -> QPushButton:
    b = QPushButton(text)
    b.setFlat(True)
    b.setCursor(Qt.PointingHandCursor)
    b.setStyleSheet("QPushButton { color:#B7472A; border:none;"
                    " background:transparent; padding:2px 4px; }"
                    "QPushButton:hover { text-decoration: underline; }")
    return b


class _Recents(QTreeWidget):
    """PowerPoint's Recents table: icon, name over its folder, last
    opened."""

    chosen = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setColumnCount(2)
        self.setHeaderLabels(["Name", "Last opened"])
        self.setRootIsDecorated(False)
        self.setIndentation(0)
        self.setFrameShape(QFrame.NoFrame)
        self.setIconSize(QSize(28, 28))
        self.setUniformRowHeights(True)
        self.setSelectionMode(QAbstractItemView.SingleSelection)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        h = self.header()
        h.setSectionResizeMode(0, QHeaderView.Stretch)
        h.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        h.setDefaultAlignment(Qt.AlignLeft)
        self.setStyleSheet(
            "QTreeWidget { background: transparent; color:#222222; }"
            "QTreeWidget::item { padding: 5px 2px;"
            " border-bottom: 1px solid #ECECEC; }"
            "QTreeWidget::item:hover { background: #F2F2F2; }"
            "QTreeWidget::item:selected { background: #FBE3D6;"
            " color:#222222; }"
            "QHeaderView::section { background: transparent; color:#666666;"
            " border: none; border-bottom: 1px solid #D6D6D6;"
            " padding: 4px 2px; }")
        self.itemActivated.connect(self._go)
        self.itemClicked.connect(self._go)
        self._files: list[str] = []

    def _go(self, item, _col=0):
        path = item.data(0, Qt.UserRole)
        if path:
            self.chosen.emit(path)

    def set_files(self, files: list[str], query: str = "") -> None:
        from . import icons
        self._files = list(files)
        self.clear()
        q = query.strip().lower()
        icon = icons.app_icon()
        for f in files:
            p = Path(f)
            if q and q not in p.name.lower() and q not in str(p.parent).lower():
                continue
            it = QTreeWidgetItem([f"{p.stem}\n{p.parent}", ""])
            it.setIcon(0, icon)
            it.setToolTip(0, str(p))
            it.setData(0, Qt.UserRole, str(p))
            try:
                it.setText(1, _when(p.stat().st_mtime))
            except OSError:
                it.setText(1, "Not found")
                it.setFlags(Qt.NoItemFlags)
            self.addTopLevelItem(it)
        if not self.topLevelItemCount():
            it = QTreeWidgetItem(["No recent presentations yet" if not q
                                  else "Nothing matches the search", ""])
            it.setFlags(Qt.NoItemFlags)
            self.addTopLevelItem(it)
        rows = self.topLevelItemCount()
        self.setFixedHeight(self.header().sizeHint().height() + 6
                            + rows * 46)


class _Recommended(QFrame):
    """The Recommended card: the presentation edited last."""

    chosen = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("Recommended")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedWidth(260)
        self.setStyleSheet(
            "QFrame#Recommended { background:#FFFFFF; border:1px solid"
            " #D6D6D6; border-radius:8px; }"
            "QFrame#Recommended:hover { border-color:#C43E1C; }"
            "QLabel { background: transparent; border: none; }")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 12)
        self.when = QLabel()
        self.when.setStyleSheet("color:#666666;")
        lay.addWidget(self.when)
        self.thumb = QLabel()
        self.thumb.setFixedSize(234, 132)
        self.thumb.setAlignment(Qt.AlignCenter)
        self.thumb.setStyleSheet("background:#F3F3F3; border:1px solid"
                                 " #E3E3E3;")
        lay.addWidget(self.thumb)
        self.name = QLabel()
        f = self.name.font()
        f.setBold(True)
        self.name.setFont(f)
        self.name.setStyleSheet("color:#222222;")
        lay.addWidget(self.name)
        self.where = QLabel()
        self.where.setStyleSheet("color:#666666;")
        lay.addWidget(self.where)
        self.path = ""

    def set_file(self, path: str, thumb: QPixmap | None = None) -> None:
        p = Path(path)
        self.path = str(p)
        try:
            self.when.setText("You edited " + _when(p.stat().st_mtime)
                              .replace("Today", "today")
                              .replace("Yesterday", "yesterday"))
        except OSError:
            self.when.setText("")
        self.name.setText(p.stem)
        where = str(p.parent)
        self.where.setText(where if len(where) < 40 else "…" + where[-38:])
        self.where.setToolTip(str(p))
        self.set_thumb(thumb)

    def set_thumb(self, pm: QPixmap | None) -> None:
        if pm is None or pm.isNull():
            self.thumb.setPixmap(QPixmap())
            self.thumb.setText("")
        else:
            self.thumb.setPixmap(pm.scaled(232, 130, Qt.KeepAspectRatio,
                                           Qt.SmoothTransformation))

    def mouseReleaseEvent(self, event):
        if self.path and event.button() == Qt.LeftButton:
            self.chosen.emit(self.path)
        super().mouseReleaseEvent(event)


class StartPage(QWidget):
    """PowerPoint's start screen. Signals carry the user's choice; the
    window acts on them."""

    newRequested = Signal()
    openRequested = Signal()
    importRequested = Signal()
    continueRequested = Signal()
    templateChosen = Signal(str)
    exampleChosen = Signal(str)
    recentChosen = Signal(str)
    layoutChosen = Signal(str)
    showAtStartChanged = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        from . import icons
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAutoFillBackground(True)
        self.setStyleSheet("StartPage { background: #FFFFFF; }")
        self._recent: list[str] = []
        outer = QHBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ---- the rail ----
        rail = QWidget()
        rail.setObjectName("StartRail")
        rail.setFixedWidth(84)
        rail.setAttribute(Qt.WA_StyledBackground, True)
        rail.setStyleSheet(
            "QWidget#StartRail { background: %s; }"
            "QToolButton { color: white; border: none; border-radius: 6px;"
            " padding: 8px 2px; background: transparent; }"
            "QToolButton:hover { background: rgba(255,255,255,40); }"
            "QToolButton:checked { background: rgba(0,0,0,60); }" % RAIL)
        rl = QVBoxLayout(rail)
        rl.setContentsMargins(6, 12, 6, 12)
        rl.setSpacing(4)
        logo = QLabel()
        logo.setPixmap(icons.app_icon().pixmap(36, 36))
        logo.setAlignment(Qt.AlignCenter)
        rl.addWidget(logo)
        rl.addSpacing(10)
        self._rail = QButtonGroup(self)
        self.rail_buttons: dict[str, QToolButton] = {}

        def rail_button(key, text, icon, checkable=True):
            b = QToolButton()
            b.setText(text)
            b.setIcon(icon)
            b.setIconSize(QSize(22, 22))
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setCursor(Qt.PointingHandCursor)
            b.setSizePolicy(b.sizePolicy().horizontalPolicy(),
                            b.sizePolicy().verticalPolicy())
            b.setMinimumWidth(72)
            if checkable:
                b.setCheckable(True)
                self._rail.addButton(b)
                b.clicked.connect(lambda: self.show_section(key))
            self.rail_buttons[key] = b
            rl.addWidget(b, 0, Qt.AlignHCenter)
            return b

        rail_button("home", "Home", _home_icon())
        rail_button("new", "New", _white(icons.file_new()))
        rail_button("open", "Open", _white(icons.file_open()))
        rl.addStretch(1)
        back = rail_button("back", "Back", _white(icons.title_undo()
                                                  if hasattr(icons,
                                                             "title_undo")
                                                  else icons.file_open()),
                           checkable=False)
        back.setToolTip("Back to the slides (Esc)")
        back.clicked.connect(self.continueRequested)
        outer.addWidget(rail)

        # ---- the sections ----
        body = QWidget()
        body.setObjectName("StartBody")
        body.setAttribute(Qt.WA_StyledBackground, True)
        body.setStyleSheet("QWidget#StartBody { background:#FFFFFF; }")
        bl = QVBoxLayout(body)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)
        self.stack = QStackedWidget()
        bl.addWidget(self.stack, 1)
        bl.addWidget(self._bottom_bar())
        outer.addWidget(body, 1)

        self.themes = _CardList(wrap=True)
        self.themes.picked.connect(self._theme_clicked)
        # As PowerPoint: a double-click opens the card at once.
        self.themes.activated.connect(
            lambda key: (self._theme_clicked(key), self._create()))
        self.templates = _CardList(wrap=True)
        self.templates.picked.connect(self.templateChosen)
        self.examples = _CardList(wrap=True)
        self.examples.picked.connect(self.exampleChosen)
        self.recommended = _Recommended()
        self.recommended.chosen.connect(self.recentChosen)
        self.recents = _Recents()
        self.recents.chosen.connect(self.recentChosen)
        self.open_list = _Recents()
        self.open_list.chosen.connect(self.recentChosen)

        self._pages: dict[str, QWidget] = {}
        self._pages["home"] = self._home_page()
        self._pages["new"] = self._new_page()
        self._pages["open"] = self._open_page()
        for w in self._pages.values():
            self.stack.addWidget(w)
        self._picked = BLANK
        self.show_section("home")

    # ---- pages ----
    def _scroll(self) -> tuple[QScrollArea, QVBoxLayout]:
        sa = QScrollArea()
        sa.setWidgetResizable(True)
        sa.setFrameShape(QFrame.NoFrame)
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setObjectName("StartInner")
        inner.setStyleSheet("QWidget#StartInner { background:#FFFFFF; }")
        lay = QVBoxLayout(inner)
        lay.setContentsMargins(36, 24, 36, 24)
        lay.setSpacing(12)
        sa.setWidget(inner)
        sa.viewport().setStyleSheet("background:#FFFFFF;")
        return sa, lay

    def _title_row(self, lay: QVBoxLayout, text: str,
                   search: bool = False) -> None:
        row = QHBoxLayout()
        t = QLabel(text)
        f = QFont()
        f.setPointSizeF(22)
        t.setFont(f)
        t.setStyleSheet("color:#222222;")
        row.addWidget(t)
        row.addStretch(1)
        if search:
            from . import icons
            self.search = QLineEdit()
            self.search.setPlaceholderText("Search")
            self.search.setClearButtonEnabled(True)
            self.search.addAction(icons.search_glass(),
                                  QLineEdit.LeadingPosition)
            self.search.setFixedWidth(300)
            self.search.setStyleSheet(
                "QLineEdit { border:1px solid #C8C8C8; border-radius:4px;"
                " padding:5px; background:#FFFFFF; color:#222222; }"
                "QLineEdit:focus { border-color:#C43E1C; }")
            self.search.textChanged.connect(self._search)
            row.addWidget(self.search, 0, Qt.AlignVCenter)
        lay.addLayout(row)

    def _home_page(self) -> QWidget:
        sa, lay = self._scroll()
        self._title_row(lay, "kSlide", search=True)
        head = QHBoxLayout()
        head.addWidget(_section("Themes"))
        head.addStretch(1)
        more = _link("More themes  →")
        more.clicked.connect(lambda: self.show_section("new"))
        head.addWidget(more)
        lay.addLayout(head)
        lay.addWidget(self.themes)
        self._rec_head = _section("Recommended")
        lay.addWidget(self._rec_head)
        lay.addWidget(self.recommended)
        lay.addSpacing(6)
        lay.addWidget(_section("Recents"))
        lay.addWidget(_hint(KSLIDE_HINT))
        lay.addWidget(self.recents)
        lay.addStretch(1)
        return sa

    def _new_page(self) -> QWidget:
        sa, lay = self._scroll()
        self._title_row(lay, "New")
        lay.addWidget(_section("Templates"))
        lay.addWidget(_hint(PPTX_HINT))
        lay.addWidget(self.templates)
        lay.addWidget(_section("Example presentations"))
        lay.addWidget(self.examples)
        lay.addStretch(1)
        return sa

    def _open_page(self) -> QWidget:
        sa, lay = self._scroll()
        self._title_row(lay, "Open")
        row = QHBoxLayout()
        for text, sig in (("Browse…", self.openRequested),
                          ("Import PowerPoint…", self.importRequested)):
            b = QPushButton(text)
            b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet(
                "QPushButton { background:#FFFFFF; border:1px solid #C8C8C8;"
                " border-radius:4px; padding:6px 16px; color:#222222; }"
                "QPushButton:hover { border-color:#C43E1C;"
                " background:#FBE3D6; }")
            b.clicked.connect(sig)
            row.addWidget(b)
        row.addStretch(1)
        lay.addLayout(row)
        lay.addWidget(_section("Recents"))
        lay.addWidget(self.open_list)
        lay.addStretch(1)
        return sa

    def _bottom_bar(self) -> QWidget:
        bar = QWidget()
        bar.setObjectName("StartBar")
        bar.setAttribute(Qt.WA_StyledBackground, True)
        bar.setStyleSheet("QWidget#StartBar { background:#FFFFFF;"
                          " border-top:1px solid #E1E1E1; }"
                          "QLabel, QCheckBox { color:#444444; }")
        h = QHBoxLayout(bar)
        h.setContentsMargins(36, 10, 24, 10)
        self.show_at_start = QCheckBox("Show this page when kSlide starts")
        self.show_at_start.toggled.connect(self.showAtStartChanged)
        h.addWidget(self.show_at_start)
        h.addStretch(1)
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.continueRequested)
        self.create = QPushButton("Create")
        self.create.setDefault(True)
        self.create.clicked.connect(self._create)
        for b, css in ((cancel, "background:#FFFFFF; color:#222222;"
                        " border:1px solid #C8C8C8;"),
                       (self.create, "background:#C43E1C; color:white;"
                        " border:1px solid #C43E1C;")):
            b.setCursor(Qt.PointingHandCursor)
            b.setMinimumWidth(96)
            b.setStyleSheet("QPushButton { %s border-radius:4px;"
                            " padding:6px 14px; }"
                            "QPushButton:hover { border-color:#8E2C12; }"
                            % css)
            h.addWidget(b)
        return bar

    # ---- behaviour ----
    def show_section(self, key: str) -> None:
        page = self._pages.get(key)
        if page is None:
            return
        self.stack.setCurrentWidget(page)
        b = self.rail_buttons.get(key)
        if b is not None:
            b.setChecked(True)
        for lst in (self.themes, self.templates, self.examples):
            lst.fit()

    def current_section(self) -> str:
        w = self.stack.currentWidget()
        return next((k for k, v in self._pages.items() if v is w), "")

    def _theme_clicked(self, key: str) -> None:
        self._picked = key
        # a single click picks (Create makes it); as PowerPoint, a double
        # click makes it at once
        lst = self.themes
        for i in range(lst.count()):
            if lst.item(i).data(Qt.UserRole) == key:
                lst.setCurrentRow(i)

    def _create(self) -> None:
        key = self._picked
        if key == BLANK or not key:
            self.newRequested.emit()
        elif key.startswith(EXAMPLE):
            self.exampleChosen.emit(key[len(EXAMPLE):])
        else:
            self.templateChosen.emit(key)

    def _search(self, text: str) -> None:
        self.recents.set_files(self._recent, text)

    def add_theme(self, key: str, label: str, pixmap: QPixmap | None,
                  tip: str = "") -> None:
        self.themes.add_card(key, label, pixmap, tip)
        if self.themes.count() == 1:
            self.themes.setCurrentRow(0)

    def blank_thumb(self) -> QPixmap:
        w, h = CARD_W, CARD_W * 9 // 16
        pm = QPixmap(w * 2, h * 2)
        pm.setDevicePixelRatio(2)
        pm.fill(QColor("#FFFFFF"))
        p = QPainter(pm)
        p.setPen(QColor("#D0D0D0"))
        p.drawRect(0, 0, w - 1, h - 1)
        p.end()
        return pm

    def reset_themes(self) -> None:
        self.themes.clear()
        self._picked = BLANK
        self.add_theme(BLANK, "Blank Presentation", self.blank_thumb())

    # ---- state from the window ----
    def set_recent(self, files: list[str]) -> None:
        self._recent = list(files)
        q = self.search.text() if hasattr(self, "search") else ""
        self.recents.set_files(self._recent, q)
        self.open_list.set_files(self._recent)
        first = next((f for f in files if Path(f).exists()), None)
        self.recommended.setVisible(first is not None)
        self._rec_head.setVisible(first is not None)
        if first:
            self.recommended.set_file(first)

    def set_layout(self, mode: str) -> None:
        """No choice here any more (the user: Visual + PDF side by side is
        the way to work); View still switches."""

    def set_show_at_start(self, on: bool) -> None:
        self.show_at_start.blockSignals(True)
        self.show_at_start.setChecked(on)
        self.show_at_start.blockSignals(False)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.continueRequested.emit()
        else:
            super().keyPressEvent(event)
