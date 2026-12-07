"""Preferences, as PowerPoint's (and kTeX's): a window of icons in three
sections — Authoring and Proofing Tools, Output and Sharing, Personal
Settings — each opening its pane; Show All (the grid button) goes back;
the Search box finds a setting. A change applies at once.

Only settings kSlide really has: each control drives the window's own
action or QSettings key, so the menus and this window always agree.
"""
from __future__ import annotations

from PySide6.QtCore import QSettings, QSize, Qt
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QDialog, QFrame, QGridLayout, QGroupBox,
    QHBoxLayout, QLabel, QLineEdit, QPushButton, QSpinBox, QStackedWidget,
    QToolButton, QVBoxLayout, QWidget,
)

from . import icons

SECTIONS = ("Authoring and Proofing Tools", "Output and Sharing",
            "Personal Settings")


def _settings() -> QSettings:
    return QSettings("kherveDOC", "KherveSlide")


class PreferencesDialog(QDialog):
    def __init__(self, win) -> None:
        super().__init__(win)
        self.win = win
        self.setWindowTitle("kSlide Preferences")
        self.setMinimumWidth(600)
        # (key, title, icon, section, words searched, builder)
        self.panes = [
            ("general", "General", icons.settings_icon, SECTIONS[0],
             "how to work layout welcome start appearance dark light theme",
             self._general),
            ("view", "View", icons.page_view, SECTIONS[0],
             "pdf frame grid snap objects compile automatically",
             self._view),
            ("proofing", "Proofing", icons.spell_check, SECTIONS[0],
             "spelling check", self._proofing),
            ("save", "Save", icons.file_save, SECTIONS[1],
             "autosave", self._save),
            ("overleaf", "Overleaf", icons.overleaf_sync, SECTIONS[1],
             "sync minutes autosync co-authors", self._overleaf),
            ("user", "User Information", icons.user_info_icon, SECTIONS[2],
             "name comments author", self._user),
            ("updates", "Updates", icons.update_icon, SECTIONS[2],
             "update automatically check github", self._updates),
        ]
        v = QVBoxLayout(self)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        # The bar: Show All (grid) at the left, the pane's name, Search.
        bar = QWidget()
        bar.setObjectName("PrefBar")
        bar.setAttribute(Qt.WA_StyledBackground, True)
        h = QHBoxLayout(bar)
        h.setContentsMargins(10, 8, 10, 8)
        self.show_all = QToolButton()
        self.show_all.setText("⊞")
        self.show_all.setToolTip("Show All")
        self.show_all.setFixedSize(30, 28)
        self.show_all.clicked.connect(self.show_grid)
        h.addWidget(self.show_all)
        self.title = QLabel("kSlide Preferences")
        f = self.title.font(); f.setBold(True); f.setPointSize(f.pointSize() + 1)
        self.title.setFont(f)
        h.addWidget(self.title)
        h.addStretch(1)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search")
        self.search.addAction(icons.search_glass(), QLineEdit.LeadingPosition)
        self.search.setClearButtonEnabled(True)
        self.search.setFixedWidth(200)
        self.search.textChanged.connect(self._filter)
        h.addWidget(self.search)
        v.addWidget(bar)
        self.stack = QStackedWidget()
        v.addWidget(self.stack)
        self.setStyleSheet("""
            QWidget#PrefBar { border-bottom: 1px solid palette(mid); }
            QWidget#PrefSection { border-bottom: 1px solid palette(mid); }
            QLabel#PrefSectionTitle { font-weight: 600; }
            QToolButton#PrefIcon { border: none; border-radius: 6px;
                padding: 4px; }
            QToolButton#PrefIcon:hover { background: palette(midlight); }
            QLineEdit { border: 1px solid palette(mid); border-radius: 10px;
                padding: 2px 4px; }""")
        self._icons: dict[str, QToolButton] = {}
        self.stack.addWidget(self._grid())
        self._pages: dict[str, int] = {}
        self.show_grid()

    # ---------------------------------------------------------- the grid
    def _grid(self) -> QWidget:
        page = QWidget()
        v = QVBoxLayout(page)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self._section_boxes = {}
        for sec in SECTIONS:
            box = QWidget()
            box.setObjectName("PrefSection")
            box.setAttribute(Qt.WA_StyledBackground, True)
            bv = QVBoxLayout(box)
            bv.setContentsMargins(16, 8, 16, 10)
            t = QLabel(sec)
            t.setObjectName("PrefSectionTitle")
            bv.addWidget(t)
            row = QHBoxLayout()
            row.setSpacing(6)
            for key, title, icon, s, _w, _b in self.panes:
                if s != sec:
                    continue
                b = QToolButton()
                b.setObjectName("PrefIcon")
                b.setIcon(icon())
                b.setIconSize(QSize(32, 32))
                b.setText(title.replace(" ", "\n", 1)
                          if len(title) > 12 else title)
                b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
                b.setFixedWidth(86)
                b.clicked.connect(lambda _=False, k=key: self.open_pane(k))
                self._icons[key] = b
                row.addWidget(b)
            row.addStretch(1)
            bv.addLayout(row)
            v.addWidget(box)
            self._section_boxes[sec] = box
        v.addStretch(1)
        return page

    def show_grid(self) -> None:
        self.stack.setCurrentIndex(0)
        self.title.setText("kSlide Preferences")
        self.show_all.setEnabled(False)

    def _filter(self, text: str) -> None:
        words = text.casefold().split()
        self.show_grid()
        for key, title, _i, sec, kw, _b in self.panes:
            hay = f"{title} {kw}".casefold()
            self._icons[key].setEnabled(all(w in hay for w in words))

    def open_pane(self, key: str) -> None:
        if key not in self._pages:
            pane = next(p for p in self.panes if p[0] == key)
            w = QWidget()
            lay = QVBoxLayout(w)
            lay.setContentsMargins(20, 14, 20, 16)
            pane[5](lay)
            lay.addStretch(1)
            self._pages[key] = self.stack.addWidget(w)
        self.stack.setCurrentIndex(self._pages[key])
        self.title.setText(next(p[1] for p in self.panes if p[0] == key))
        self.show_all.setEnabled(True)

    # ---------------------------------------------------------- helpers
    @staticmethod
    def _group(lay, title: str) -> QVBoxLayout:
        g = QGroupBox(title)
        gv = QVBoxLayout(g)
        lay.addWidget(g)
        return gv

    @staticmethod
    def _action_check(gv, text: str, action) -> QCheckBox:
        """A check box that drives the window's own action, so the menu
        and this window always agree."""
        cb = QCheckBox(text)
        cb.setChecked(action.isChecked())
        cb.setEnabled(action.isEnabled())
        cb.toggled.connect(lambda on: action.isChecked() != on and
                           action.trigger())
        gv.addWidget(cb)
        return cb

    @staticmethod
    def _note(gv, text: str) -> None:
        n = QLabel(text)
        n.setWordWrap(True)
        n.setStyleSheet("color: palette(placeholder-text);")
        gv.addWidget(n)

    # ---------------------------------------------------------- panes
    def _general(self, lay) -> None:
        from .welcome import LAYOUT_TEXT
        win = self.win
        gv = self._group(lay, "How you work")
        box = QComboBox()
        for key, (label, tip) in LAYOUT_TEXT.items():
            box.addItem(label, key)
            box.setItemData(box.count() - 1, tip, Qt.ToolTipRole)
        box.setCurrentIndex(max(0, box.findData(win._layout_mode)))

        def layout(_i):
            mode = box.currentData()
            if mode != win._layout_mode:
                win.apply_layout_mode(mode)
            _settings().setValue("layout_mode", mode)
        box.currentIndexChanged.connect(layout)
        gv.addWidget(box)
        welcome = QCheckBox("Show the Welcome page when kSlide starts")
        welcome.setChecked(_settings().value("show_welcome", True,
                                             type=bool))
        welcome.toggled.connect(
            lambda on: _settings().setValue("show_welcome", on))
        gv.addWidget(welcome)
        gv = self._group(lay, "Appearance")
        theme = QComboBox()
        theme.addItem("Light", "PowerPoint")
        theme.addItem("Dark", "PowerPoint Dark")
        theme.setCurrentIndex(1 if win._dark else 0)
        theme.currentIndexChanged.connect(
            lambda _i: win._apply_named_theme(theme.currentData()))
        gv.addWidget(theme)
        self._note(gv, "The look of kSlide's window. The slides' own theme "
                       "is Design ▸ Themes.")

    def _view(self, lay) -> None:
        win = self.win
        gv = self._group(lay, "Show")
        self._action_check(gv, "The PDF frame at the left (Ctrl+B)",
                           win.act_show_nav)
        self._action_check(gv, "Grid on the slide", win.act_grid)
        gv = self._group(lay, "Snap")
        self._action_check(gv, "Snap to grid", win.act_snap_grid)
        self._action_check(gv, "Snap to other objects", win.act_snap_obj)
        gv = self._group(lay, "Compile")
        self._action_check(gv, "Compile the PDF automatically as you work",
                           win.act_auto)

    def _proofing(self, lay) -> None:
        gv = self._group(lay, "Spelling")
        self._action_check(gv, "Check spelling as you type",
                           self.win.act_spell)

    def _save(self, lay) -> None:
        win = self.win
        gv = self._group(lay, "Save Options")
        cb = QCheckBox("AutoSave a presentation that has a file")
        cb.setChecked(win._autosave_on)
        cb.toggled.connect(win._set_autosave)
        gv.addWidget(cb)
        self._note(gv, "Saves the .kslide and its .tex a few seconds after "
                       "each change.")

    def _overleaf(self, lay) -> None:
        win = self.win
        gv = self._group(lay, "Overleaf")
        row = QHBoxLayout()
        row.addWidget(QLabel("AutoSync every"))
        spin = QSpinBox()
        spin.setRange(1, 60)
        spin.setSuffix(" min")
        spin.setValue(int(_settings().value("overleaf/sync_minutes", 1)))
        spin.valueChanged.connect(
            lambda m: _settings().setValue("overleaf/sync_minutes", int(m)))
        row.addWidget(spin)
        row.addStretch(1)
        gv.addLayout(row)
        if getattr(win, "overleaf", None) is not None:
            b = QPushButton("Set up Overleaf…")
            b.clicked.connect(win.overleaf.setup)
            gv.addWidget(b, 0, Qt.AlignLeft)
        self._note(gv, "Your Overleaf Git token and this presentation's "
                       "project link.")

    def _user(self, lay) -> None:
        import getpass
        gv = self._group(lay, "User Information")
        grid = QGridLayout()
        grid.addWidget(QLabel("Name"), 0, 0)
        name = QLineEdit(_settings().value("comment_author", "") or "")
        name.setPlaceholderText(getpass.getuser())
        name.textChanged.connect(
            lambda t: _settings().setValue("comment_author", t.strip()))
        grid.addWidget(name, 0, 1)
        gv.addLayout(grid)
        self._note(gv, "Shown on your comments.")

    def _updates(self, lay) -> None:
        from .updater import KEY_AUTO, auto_enabled
        win = self.win
        gv = self._group(lay, "Updates")
        cb = QCheckBox("Update automatically")
        cb.setChecked(auto_enabled())
        cb.toggled.connect(lambda on: _settings().setValue(KEY_AUTO,
                                                           bool(on)))
        gv.addWidget(cb)
        if getattr(win, "updater", None) is not None:
            b = QPushButton("Check for updates")
            b.clicked.connect(win.updater.check_now)
            gv.addWidget(b, 0, Qt.AlignLeft)
