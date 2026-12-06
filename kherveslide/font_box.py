"""The Font box of the Home tab, as PowerPoint's: every font in one list,
each name drawn in its own face, and you can type to find one.

Sections: LaTeX's own (Latin Modern — the default, as beamer and
article), the LaTeX fonts (they compile anywhere, Overleaf too) and this
computer's fonts. The item data is the box's ``font_family``
(fonts.py)."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontDatabase, QStandardItem, \
    QStandardItemModel
from PySide6.QtWidgets import QComboBox, QCompleter

from . import fonts

_HEADER = Qt.UserRole + 1


class FontBox(QComboBox):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setEditable(True)
        self.setInsertPolicy(QComboBox.NoInsert)
        self.setMinimumContentsLength(16)
        self.setSizeAdjustPolicy(
            QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self.setMaxVisibleItems(24)
        self._model = QStandardItemModel(self)
        self.setModel(self._model)
        self._previewed = False
        self._fill()
        self.setCurrentIndex(1)             # LaTeX's default
        comp = QCompleter(self._names(), self)
        comp.setCaseSensitivity(Qt.CaseInsensitive)
        comp.setFilterMode(Qt.MatchContains)
        comp.activated.connect(self._typed)
        self.setCompleter(comp)
        self.lineEdit().returnPressed.connect(
            lambda: self._typed(self.lineEdit().text()))
        self.view().setMinimumWidth(300)

    # ------------------------------------------------------------ the list
    def _header(self, text: str) -> None:
        it = QStandardItem(text)
        it.setFlags(Qt.NoItemFlags)
        f = QFont()
        f.setBold(True)
        it.setFont(f)
        it.setData(True, _HEADER)
        self._model.appendRow(it)

    def _add(self, label: str, key: str, face: str = "") -> QStandardItem:
        it = QStandardItem(label)
        it.setData(key, Qt.UserRole)
        it.setToolTip(fonts.label(key) if key in fonts.GENERIC else key)
        if face:
            f = QFont(face)
            f.setPointSize(11)
            it.setFont(f)
        self._model.appendRow(it)
        return it

    def _fill(self) -> None:
        self._header("LaTeX's own (Latin Modern)")
        for key, label in fonts.GENERIC.items():
            self._add(label, key)
        for kind, names in fonts.by_kind().items():
            self._header(f"LaTeX fonts · {kind} — compile anywhere")
            for n in names:
                self._add(n, n)
        self._header("This computer's fonts")
        latex = set(fonts.LATEX_FONTS)
        for fam in QFontDatabase.families():
            if fam.startswith(".") or QFontDatabase.isPrivateFamily(fam) \
                    or fam in latex:
                continue
            self._add(fam, fam, face=fam)

    def _names(self) -> list[str]:
        return [self._model.item(r).text()
                for r in range(self._model.rowCount())
                if not self._model.item(r).data(_HEADER)]

    def showPopup(self) -> None:
        # The LaTeX fonts already in tectonic's cache show in their face.
        if not self._previewed:
            self._previewed = True
            from . import latex_fonts
            for r in range(self._model.rowCount()):
                it = self._model.item(r)
                key = it.data(Qt.UserRole)
                if key in fonts.LATEX_FONTS:
                    qt = latex_fonts.box_font(key)
                    if qt:
                        f = QFont(qt)
                        f.setPointSize(11)
                        it.setFont(f)
            latex_fonts.forget_missing()
        super().showPopup()

    # ------------------------------------------------------------ choose
    def _typed(self, text: str) -> None:
        for r in range(self._model.rowCount()):
            it = self._model.item(r)
            if not it.data(_HEADER) and it.text().casefold() == \
                    (text or "").strip().casefold():
                self.setCurrentIndex(r)
                return
        self.select(self.current_font())     # unknown: back to the box's

    def current_font(self) -> str:
        return self.currentData() or ""

    def select(self, name: str) -> None:
        """Show *name* (a box's font_family) — added at the end when it is
        a font this computer doesn't have."""
        i = self.findData(name or "")
        if i < 0:
            self._add(name, name)
            i = self._model.rowCount() - 1
        self.setCurrentIndex(i)
        self.lineEdit().setText(self.itemText(i))
        self.lineEdit().setCursorPosition(0)
