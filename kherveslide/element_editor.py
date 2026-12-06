"""The editor for a kTeX element (timeline, checklist, Gantt chart, Venn
diagram, unit cell…): its settings as a form, built from kTeX's own types
(``ktex/schema.json``) — text, numbers, tick boxes, kTeX's choices as
drop-downs, colours as swatches, lists as tables — beside a live preview
compiled from kTeX's LaTeX, as it will look on the slide."""
from __future__ import annotations

import copy
import json
import re
import shutil
import tempfile
import threading
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtGui import QColor, QImage, QPixmap
from PySide6.QtWidgets import (
    QCheckBox, QColorDialog, QComboBox, QDialog, QDialogButtonBox,
    QDoubleSpinBox, QFormLayout, QGroupBox, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QPlainTextEdit, QPushButton, QScrollArea,
    QSizePolicy, QSpinBox, QSplitter, QTableWidget, QTableWidgetItem,
    QToolButton, QVBoxLayout, QWidget,
)

from . import ktex_elements as K

_HEX = re.compile(r"^#?[0-9A-Fa-f]{6}$")
# Settings typed as text that read better in a multi-line box.
_LONG = {"text", "code", "body", "lines", "data", "xyz", "csv", "notes",
         "moves", "fen", "cif", "items_text", "content", "statements",
         "steps_text", "description", "address", "message", "quote"}
_SCALAR = ("string", "number", "boolean", "enum")


def _label(key: str) -> str:
    s = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", key).replace("_", " ").strip()
    return s[:1].upper() + s[1:]


def _is_colour(key: str, value) -> bool:
    k = key.lower()
    return isinstance(value, str) and bool(_HEX.match(value)) and (
        "color" in k or "colour" in k or k in ("bg", "fill", "ink", "accent")
        or k.endswith("_bg") or k.endswith("_fg") or len(value) in (6, 7))


def _coerce(schema: dict, text: str):
    """Text from a table cell back to its schema type."""
    t = schema.get("type")
    if t == "number":
        try:
            f = float(text.replace(",", "."))
        except ValueError:
            return 0
        return int(f) if f.is_integer() else f
    if t == "boolean":
        return text.strip().lower() in ("1", "true", "yes", "y", "✓")
    if t in ("string", "enum"):
        return text
    try:
        return json.loads(text)
    except ValueError:
        return text


def _cell_text(value) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return f"{value:g}" if isinstance(value, float) else str(value)
    return json.dumps(value, ensure_ascii=False)


# ------------------------------------------------------------- field editors

class _Field(QWidget):
    """One setting's editor: value() reads it back in its own type."""
    changed = Signal()

    def value(self):
        raise NotImplementedError


class _Colour(_Field):
    def __init__(self, value: str):
        super().__init__()
        self._hash = value.startswith("#")
        self._v = value.lstrip("#").upper()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.btn = QPushButton()
        self.btn.setFixedSize(46, 22)
        self.btn.clicked.connect(self._pick)
        self.edit = QLineEdit(self._v)
        self.edit.setMaximumWidth(80)
        self.edit.editingFinished.connect(self._typed)
        lay.addWidget(self.btn)
        lay.addWidget(self.edit)
        lay.addStretch(1)
        self._paint()

    def _paint(self):
        self.btn.setStyleSheet(f"background:#{self._v};border:1px solid #999;")

    def _pick(self):
        c = QColorDialog.getColor(QColor(f"#{self._v}"), self, "Colour")
        if c.isValid():
            self._v = c.name()[1:].upper()
            self.edit.setText(self._v)
            self._paint()
            self.changed.emit()

    def _typed(self):
        t = self.edit.text().strip().lstrip("#")
        if _HEX.match(t):
            self._v = t.upper()
            self._paint()
            self.changed.emit()

    def value(self):
        return ("#" if self._hash else "") + self._v


class _Text(_Field):
    def __init__(self, value: str, long: bool):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        if long:
            self.w = QPlainTextEdit(value)
            self.w.setMinimumHeight(70 if value.count("\n") < 4 else 130)
            self.w.textChanged.connect(self.changed)
            self._get = self.w.toPlainText
        else:
            self.w = QLineEdit(value)
            self.w.textChanged.connect(self.changed)
            self._get = self.w.text
        lay.addWidget(self.w)

    def value(self):
        return self._get()


class _Number(_Field):
    def __init__(self, value, options=None):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self._int = isinstance(value, int) and not isinstance(value, bool)
        if options:
            self.w = QComboBox()
            for o in options:
                self.w.addItem(f"{o:g}" if isinstance(o, float) else str(o), o)
            i = self.w.findData(value)
            self.w.setCurrentIndex(max(0, i))
            self.w.currentIndexChanged.connect(self.changed)
            self._get = self.w.currentData
        elif self._int:
            self.w = QSpinBox()
            self.w.setRange(-1_000_000, 1_000_000)
            self.w.setValue(int(value))
            self.w.valueChanged.connect(self.changed)
            self._get = self.w.value
        else:
            self.w = QDoubleSpinBox()
            self.w.setRange(-1e9, 1e9)
            self.w.setDecimals(3)
            self.w.setValue(float(value or 0))
            self.w.valueChanged.connect(self.changed)
            self._get = self.w.value
        self.w.setMaximumWidth(140)
        lay.addWidget(self.w)
        lay.addStretch(1)

    def value(self):
        v = self._get()
        if isinstance(v, float) and v.is_integer() and self._int:
            return int(v)
        return v


class _Bool(_Field):
    def __init__(self, value: bool, text: str = ""):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.w = QCheckBox(text)
        self.w.setChecked(bool(value))
        self.w.toggled.connect(self.changed)
        lay.addWidget(self.w)

    def value(self):
        return self.w.isChecked()


class _Choice(_Field):
    def __init__(self, value, options: list):
        super().__init__()
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.w = QComboBox()
        opts = list(options)
        if value not in opts:
            opts.insert(0, value)
        for o in opts:
            self.w.addItem(_label(str(o)) if str(o).islower() else str(o), o)
        self.w.setCurrentIndex(opts.index(value))
        self.w.currentIndexChanged.connect(self.changed)
        lay.addWidget(self.w)
        lay.addStretch(1)

    def value(self):
        return self.w.currentData()


class _Lines(_Field):
    """A list of words or numbers: one per line."""
    def __init__(self, value: list, item_schema: dict):
        super().__init__()
        self._s = item_schema
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.w = QPlainTextEdit("\n".join(_cell_text(v) for v in value))
        self.w.setMinimumHeight(70)
        self.w.textChanged.connect(self.changed)
        lay.addWidget(self.w)

    def value(self):
        lines = self.w.toPlainText().split("\n")
        while lines and not lines[-1].strip():
            lines.pop()
        return [_coerce(self._s, ln) for ln in lines]


class _TextList(_Field):
    """A list of texts that hold line breaks (a SWOT quadrant's points):
    one box per entry, with + / −."""
    def __init__(self, value: list):
        super().__init__()
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(0, 0, 0, 0)
        self._edits: list[QPlainTextEdit] = []
        self._box = QVBoxLayout()
        self._lay.addLayout(self._box)
        for v in value:
            self._add(str(v))
        bar = QHBoxLayout()
        for text, tip, fn in (("+", "Add one", lambda: self._add("")),
                              ("−", "Remove the last", self._pop)):
            b = QToolButton()
            b.setText(text)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            bar.addWidget(b)
        bar.addStretch(1)
        self._lay.addLayout(bar)

    def _add(self, text: str):
        e = QPlainTextEdit(text)
        e.setFixedHeight(64)
        e.textChanged.connect(self.changed)
        self._edits.append(e)
        self._box.addWidget(e)
        self.changed.emit()

    def _pop(self):
        if self._edits:
            e = self._edits.pop()
            e.deleteLater()
            self.changed.emit()

    def value(self):
        return [e.toPlainText() for e in self._edits]


class _Json(_Field):
    """Anything else, as JSON text (kept as it was if it doesn't parse)."""
    def __init__(self, value):
        super().__init__()
        self._orig = value
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.w = QPlainTextEdit(json.dumps(value, indent=1,
                                           ensure_ascii=False))
        self.w.setMinimumHeight(70)
        self.w.textChanged.connect(self.changed)
        lay.addWidget(self.w)

    def value(self):
        try:
            return json.loads(self.w.toPlainText())
        except ValueError:
            return self._orig


class _Table(_Field):
    """A list of records (timeline events, tasks, series…) or a grid of
    cells (list of lists) as an editable table with +/- buttons."""
    def __init__(self, value: list, item_schema: dict):
        super().__init__()
        self._s = item_schema
        self._grid = item_schema.get("type") in ("array", "tuple")
        if self._grid:
            self._cols = max((len(r) for r in value if isinstance(r, list)),
                             default=1)
            inner = item_schema.get("items")
            self._cell_s = (inner if isinstance(inner, dict)
                            else {"type": "string"})
            self._keys = []
        else:
            fields = item_schema.get("fields", {})
            keys = list(fields)
            for row in value:
                for k in (row or {}):
                    if k not in keys:
                        keys.append(k)
            self._keys = keys
            self._fields = fields
            self._cols = len(keys)
        self._template = copy.deepcopy(value[0]) if value else None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.t = QTableWidget(0, self._cols)
        if self._keys:
            self.t.setHorizontalHeaderLabels([_label(k) for k in self._keys])
        self.t.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.t.verticalHeader().setDefaultSectionSize(24)
        for row in value:
            self._add_row(row)
        self.t.setMinimumHeight(min(60 + 24 * max(3, len(value)), 260))
        self.t.itemChanged.connect(lambda *_: self.changed.emit())
        bar = QHBoxLayout()
        bar.setContentsMargins(0, 0, 0, 0)
        for text, tip, fn in (("+", "Add a row", lambda: self._add_row(None)),
                              ("−", "Remove the selected row",
                               self._del_row),
                              ("↑", "Move up", lambda: self._move(-1)),
                              ("↓", "Move down", lambda: self._move(1))):
            b = QToolButton()
            b.setText(text)
            b.setToolTip(tip)
            b.clicked.connect(fn)
            bar.addWidget(b)
        if self._grid:
            for text, tip, fn in (("+ col", "Add a column",
                                   lambda: self._cols_by(1)),
                                  ("− col", "Remove the last column",
                                   lambda: self._cols_by(-1))):
                b = QToolButton()
                b.setText(text)
                b.setToolTip(tip)
                b.clicked.connect(fn)
                bar.addWidget(b)
        bar.addStretch(1)
        lay.addWidget(self.t)
        lay.addLayout(bar)

    # -- rows
    def _schema_of(self, c: int) -> dict:
        if self._grid:
            return self._cell_s
        return self._fields.get(self._keys[c], {"type": "any"})

    def _add_row(self, row):
        self.t.blockSignals(True)
        r = self.t.rowCount()
        self.t.insertRow(r)
        head = QTableWidgetItem(str(r + 1))
        head.setData(Qt.UserRole, len(row) if (self._grid and row)
                     else self._cols)
        self.t.setVerticalHeaderItem(r, head)
        if row is None and self._template is not None:
            row = copy.deepcopy(self._template)
            if self._grid:
                row = ["" if isinstance(v, str) else v for v in row]
            elif isinstance(row, dict):
                for k, v in row.items():
                    s = self._fields.get(k, {})
                    if s.get("type") == "string":
                        row[k] = ""
        for c in range(self._cols):
            if self._grid:
                v = row[c] if row and c < len(row) else ""
            else:
                v = (row or {}).get(self._keys[c], None)
            s = self._schema_of(c)
            if s.get("type") == "enum":
                cb = QComboBox()
                opts = list(s.get("options", []))
                if v not in opts and v is not None:
                    opts.insert(0, v)
                for o in opts:
                    cb.addItem(str(o), o)
                cb.setCurrentIndex(max(0, cb.findData(v)))
                cb.currentIndexChanged.connect(lambda *_: self.changed.emit())
                self.t.setCellWidget(r, c, cb)
            elif s.get("type") == "boolean":
                it = QTableWidgetItem()
                it.setFlags(it.flags() | Qt.ItemIsUserCheckable)
                it.setCheckState(Qt.Checked if v else Qt.Unchecked)
                self.t.setItem(r, c, it)
            else:
                self.t.setItem(r, c, QTableWidgetItem(
                    "" if v is None else _cell_text(v)))
        self.t.blockSignals(False)
        self.changed.emit()

    def _row_len(self, r: int) -> int:
        h = self.t.verticalHeaderItem(r)
        n = h.data(Qt.UserRole) if h is not None else None
        return int(n) if n else self._cols

    def _del_row(self):
        r = self.t.currentRow()
        if r < 0:
            r = self.t.rowCount() - 1
        if r >= 0:
            self.t.removeRow(r)
            self.changed.emit()

    def _move(self, d: int):
        r = self.t.currentRow()
        rows = self.value()
        if r < 0 or not 0 <= r + d < len(rows):
            return
        rows[r], rows[r + d] = rows[r + d], rows[r]
        self.t.setRowCount(0)
        for row in rows:
            self._add_row(row)
        self.t.setCurrentCell(r + d, 0)

    def _cols_by(self, d: int):
        n = max(1, self._cols + d)
        rows = self.value()
        self._cols = n
        self.t.setColumnCount(n)
        self.t.setRowCount(0)
        for row in rows:
            self._add_row((row + [""] * n)[:n])

    def value(self):
        out = []
        for r in range(self.t.rowCount()):
            cells = []
            for c in range(self._cols):
                s = self._schema_of(c)
                w = self.t.cellWidget(r, c)
                it = self.t.item(r, c)
                if isinstance(w, QComboBox):
                    v = w.currentData()
                elif s.get("type") == "boolean":
                    v = bool(it and it.checkState() == Qt.Checked)
                else:
                    text = it.text() if it else ""
                    if s.get("optional") and text == "":
                        v = None
                    else:
                        v = _coerce(s, text)
                if s.get("optional") and v is False:
                    v = None            # an optional tick left off
                cells.append(v)
            if self._grid:
                # A short row (a price list's section heading) stays short
                # when its extra cells are still empty.
                n = self._row_len(r)
                if n < len(cells) and all(c in ("", None)
                                          for c in cells[n:]):
                    cells = cells[:n]
                out.append(cells)
            else:
                out.append({k: v for k, v in zip(self._keys, cells)
                            if v is not None})
        return out


class _Object(_Field):
    """A record of settings: one row per field."""
    def __init__(self, value: dict, schema: dict, top: bool = False):
        super().__init__()
        self._orig = value
        self._fields: dict[str, _Field] = {}
        form = QFormLayout(self)
        form.setContentsMargins(0, 0, 0, 0) if top else None
        form.setFieldGrowthPolicy(QFormLayout.ExpandingFieldsGrow)
        fields = schema.get("fields", {})
        # kTeX's optional settings the element does not carry yet get an
        # empty row too (else they could never be set); left empty, they
        # are left out again.
        self._added: dict[str, object] = {}
        value = dict(value)
        for key, fs in fields.items():
            if key in value:
                continue
            blank = _blank(fs)
            if blank is not _NO_BLANK:
                value[key] = blank
                self._added[key] = blank
        for key, v in value.items():
            w = make_field(key, v, fields.get(key, {"type": "any"}))
            w.changed.connect(self.changed)
            self._fields[key] = w
            if isinstance(w, (_Table, _Object)):
                box = QGroupBox(_label(key))
                bl = QVBoxLayout(box)
                bl.addWidget(w)
                form.addRow(box)
            elif isinstance(w, _Bool):
                w.w.setText(_label(key))
                form.addRow("", w)
            else:
                form.addRow(_label(key), w)

    def value(self):
        out = dict(self._orig)
        for k, w in self._fields.items():
            v = w.value()
            if k in self._added and v == self._added[k]:
                continue
            out[k] = v
        return out


_NO_BLANK = object()


def _blank(fs: dict):
    """The empty value of a setting kTeX leaves optional."""
    t = fs.get("type")
    if t == "string":
        return ""
    if t == "boolean":
        return False
    if t == "enum" and fs.get("options"):
        return fs["options"][0]
    if t == "array":
        return []
    return _NO_BLANK


def make_field(key: str, value, schema: dict) -> _Field:
    t = schema.get("type", "any")
    if isinstance(value, bool) or t == "boolean":
        return _Bool(bool(value))
    if t == "enum" and isinstance(value, str):
        return _Choice(value, schema.get("options", []))
    if isinstance(value, (int, float)) and t in ("number", "any"):
        return _Number(value, schema.get("options"))
    if isinstance(value, str):
        if _is_colour(key, value):
            return _Colour(value)
        return _Text(value, "\n" in value or key.lower() in _LONG
                     or len(value) > 70)
    if isinstance(value, dict):
        return _Object(value, schema if t == "object" else {})
    if isinstance(value, list):
        item = schema.get("items") if t == "array" else None
        if item is None and value:
            v0 = value[0]
            item = ({"type": "number"} if isinstance(v0, (int, float))
                    and not isinstance(v0, bool) else
                    {"type": "string"} if isinstance(v0, str) else
                    {"type": "object", "fields": {}} if isinstance(v0, dict)
                    else {"type": "array",
                          "items": {"type": "string"}} if isinstance(v0, list)
                    else {"type": "any"})
        item = item or {"type": "string"}
        it = item.get("type")
        if it == "string" and any(isinstance(v, str) and "\n" in v
                                  for v in value):
            return _TextList(value)
        if it in ("string", "number") and all(
                not isinstance(v, (list, dict)) for v in value):
            return _Lines(value, item)
        if it == "object" and all(isinstance(v, dict) for v in value):
            return _Table(value, item)
        if it in ("array", "tuple") and all(isinstance(v, list)
                                            for v in value):
            return _Table(value, item)
    return _Json(value)


# ------------------------------------------------------------------ preview

def render_pdf(pdf: Path, width_px: int) -> QImage:
    """First page of *pdf* as an image *width_px* wide."""
    from PySide6.QtPdf import QPdfDocument
    doc = QPdfDocument()
    doc.load(str(pdf))
    if doc.pageCount() < 1:
        return QImage()
    s = doc.pagePointSize(0)
    if s.width() <= 0:
        return QImage()
    h = int(width_px * s.height() / s.width())
    img = doc.render(0, QSize(width_px, max(1, h)))
    doc.close()
    return img


class ElementDialog(QDialog):
    """Edit a kTeX element's settings, with a live compiled preview."""
    _compiled = Signal(int, str, str)    # generation, pdf path, error

    def __init__(self, parent, kind: str, data: dict, width_cm: float = 12.0,
                 compile_fn=None, preview: bool = True):
        super().__init__(parent)
        self.kind = kind
        self.width_cm = width_cm
        self._compile_fn = compile_fn
        self._gen = 0
        self._busy = False
        self._again = False
        self._tmp = Path(tempfile.mkdtemp(prefix="kslide_element_"))
        self.setWindowTitle(f"{K.name(kind)}")
        self.resize(1060, 700)

        self.form = _Object(copy.deepcopy(data),
                            K.schema().get(kind, {}), top=True)
        holder = QWidget()
        hl = QVBoxLayout(holder)
        hl.addWidget(self.form)
        hl.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(holder)
        scroll.setMinimumWidth(380)

        right = QWidget()
        rl = QVBoxLayout(right)
        rl.setContentsMargins(6, 0, 0, 0)
        head = QLabel("Preview — as it will look on the slide")
        head.setStyleSheet("color:#666;")
        self.status = QLabel("")
        self.status.setStyleSheet("color:#888;")
        self.status.setWordWrap(True)
        self.view = QLabel()
        self.view.setAlignment(Qt.AlignCenter)
        self.view.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.view.setStyleSheet("background:white;border:1px solid #ddd;")
        rl.addWidget(head)
        rl.addWidget(self.view, 1)
        rl.addWidget(self.status)

        split = QSplitter()
        split.addWidget(scroll)
        split.addWidget(right)
        split.setSizes([440, 620])

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.button(QDialogButtonBox.Ok).setText("Insert" if parent and
                                                 not data.get("__edit")
                                                 else "OK")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay = QVBoxLayout(self)
        lay.addWidget(split, 1)
        lay.addWidget(btns)

        self._img = QImage()
        self._timer = QTimer(self, singleShot=True, interval=700)
        self._timer.timeout.connect(self._compile)
        self._compiled.connect(self._done)
        if preview and compile_fn is not None:
            self.form.changed.connect(self._timer.start)
            QTimer.singleShot(0, self._compile)
        else:
            self.status.setText("")

    def set_ok_text(self, text: str):
        for b in self.findChildren(QDialogButtonBox):
            b.button(QDialogButtonBox.Ok).setText(text)

    def data(self) -> dict:
        return self.form.value()

    # -- live preview (one compile at a time, the latest wins)
    def _compile(self):
        if self._busy:
            self._again = True
            return
        try:
            doc = K.figure_doc(self.kind, self.data(), self.width_cm)
        except Exception as e:      # noqa: BLE001
            self.status.setText(f"kTeX could not draw it: {e}")
            return
        self._busy = True
        self._gen += 1
        gen = self._gen
        self.status.setText("Compiling…")
        out = self._tmp / f"p{gen}.pdf"

        def run():
            ok, log = self._compile_fn(doc, out)
            self._compiled.emit(gen, str(out) if ok else "", log or "")
        threading.Thread(target=run, daemon=True).start()

    def _done(self, gen: int, pdf: str, err: str):
        self._busy = False
        if pdf:
            self._img = render_pdf(Path(pdf), 1400)
            self._show()
            self.status.setText("")
        else:
            self.status.setText("It did not compile:\n" + err[-600:])
        if self._again:
            self._again = False
            self._compile()

    def _show(self):
        if self._img.isNull():
            return
        pm = QPixmap.fromImage(self._img)
        self.view.setPixmap(pm.scaled(self.view.size() - QSize(12, 12),
                                      Qt.KeepAspectRatio,
                                      Qt.SmoothTransformation))

    def resizeEvent(self, e):
        super().resizeEvent(e)
        self._show()

    def done(self, r):
        self._timer.stop()
        super().done(r)
        shutil.rmtree(self._tmp, ignore_errors=True)
