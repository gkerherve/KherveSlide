"""PowerPoint's Header & Footer dialog (Insert > Header & Footer, also
behind Date & Time and Slide Number): date and time, slide number and
footer text, shown on every slide where PowerPoint places them — date
bottom-left, footer bottom-centre, number bottom-right — and optionally
not on the title slide.

The dialog only reads and returns values; the window writes them to the
presentation through its normal (undoable) change path."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QButtonGroup, QCheckBox, QComboBox, QDialog, QDialogButtonBox,
    QGridLayout, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QRadioButton, QVBoxLayout, QWidget,
)

# "Update automatically" formats: (LaTeX, how it reads today).
DATE_FORMATS = (
    ("\\today", lambda d: f"{d.day} {d:%B %Y}"),
    ("\\the\\day/\\the\\month/\\the\\year",
     lambda d: f"{d.day}/{d.month}/{d.year}"),
    ("\\the\\year", lambda d: str(d.year)),
)


class _Preview(QWidget):
    """The small slide at the right of PowerPoint's dialog: the boxes in
    use are drawn solid, the others dashed."""

    def __init__(self) -> None:
        super().__init__()
        self.setFixedSize(150, 96)
        self.on = (False, False, False)

    def set_on(self, date: bool, footer: bool, number: bool) -> None:
        self.on = (date, footer, number)
        self.update()

    def paintEvent(self, _ev) -> None:
        from .serializer import PPT_FOOTER_H, PPT_FOOTER_SLOTS, PPT_FOOTER_Y
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        page = QRectF(4, 4, self.width() - 8, (self.width() - 8) * 9 / 16)
        p.setPen(QPen(QColor("#a6a6a6"), 1))
        p.setBrush(QColor("#ffffff"))
        p.drawRect(page)
        for on, (_n, x, w, _a) in zip(self.on, PPT_FOOTER_SLOTS):
            r = QRectF(page.x() + x * page.width(),
                       page.y() + PPT_FOOTER_Y * page.height(),
                       w * page.width(), PPT_FOOTER_H * page.height())
            if on:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor("#242424"))
            else:
                p.setPen(QPen(QColor("#a6a6a6"), 1, Qt.DashLine))
                p.setBrush(Qt.NoBrush)
            p.drawRect(r)
        p.end()


class HeaderFooterDialog(QDialog):
    def __init__(self, deck, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Header and Footer")
        today = datetime.now()
        lay = QVBoxLayout(self)

        box = QGroupBox("Include on slide")
        g = QGridLayout(box)
        self.chk_date = QCheckBox("Date and time")
        self.rb_auto = QRadioButton("Update automatically")
        self.rb_fixed = QRadioButton("Fixed")
        grp = QButtonGroup(self)
        grp.addButton(self.rb_auto)
        grp.addButton(self.rb_fixed)
        self.cb_format = QComboBox()
        for tex, show in DATE_FORMATS:
            self.cb_format.addItem(show(today), tex)
        self.ed_fixed = QLineEdit()
        self.ed_fixed.setPlaceholderText("Date (LaTeX allowed)")
        self.chk_number = QCheckBox("Slide number")
        self.chk_total = QCheckBox("Show the total (n / N)")
        self.chk_footer = QCheckBox("Footer")
        self.ed_footer = QLineEdit()
        self.ed_footer.setPlaceholderText("Footer text (LaTeX allowed)")
        self.chk_skip = QCheckBox("Don't show on title slide")
        g.addWidget(self.chk_date, 0, 0, 1, 2)
        g.addWidget(self.rb_auto, 1, 0)
        g.addWidget(self.cb_format, 1, 1)
        g.addWidget(self.rb_fixed, 2, 0)
        g.addWidget(self.ed_fixed, 2, 1)
        g.addWidget(self.chk_number, 3, 0)
        g.addWidget(self.chk_total, 3, 1)
        g.addWidget(self.chk_footer, 4, 0)
        g.addWidget(self.ed_footer, 4, 1)
        g.addWidget(self.chk_skip, 5, 0, 1, 2)
        g.setColumnMinimumWidth(1, 220)
        g.setContentsMargins(10, 8, 10, 8)
        for w in (self.rb_auto, self.rb_fixed):
            w.setStyleSheet("margin-left: 20px;")

        self.preview = _Preview()
        top = QHBoxLayout()
        top.addWidget(box, 1)
        pv = QVBoxLayout()
        pv.addWidget(QLabel("Preview"))
        pv.addWidget(self.preview)
        pv.addStretch(1)
        top.addLayout(pv)
        lay.addLayout(top)

        head = QHBoxLayout()
        head.addWidget(QLabel("Header (top of every slide, with the "
                              "theme's decorations):"))
        self.ed_header = QLineEdit()
        head.addWidget(self.ed_header, 1)
        lay.addLayout(head)

        buttons = QDialogButtonBox()
        self.btn_all = QPushButton("Apply to All")
        self.btn_all.setDefault(True)
        buttons.addButton(self.btn_all, QDialogButtonBox.AcceptRole)
        buttons.addButton(QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        lay.addWidget(buttons)

        self._load(deck)
        for w in (self.chk_date, self.rb_auto, self.rb_fixed, self.chk_number,
                  self.chk_footer):
            w.toggled.connect(self._sync)
        self._sync()

    def _load(self, deck) -> None:
        date = deck.foot_left
        formats = [tex for tex, _s in DATE_FORMATS]
        self.chk_date.setChecked(bool(date))
        if not date or date in formats:
            self.rb_auto.setChecked(True)
            self.cb_format.setCurrentIndex(formats.index(date) if date else 0)
        else:
            self.rb_fixed.setChecked(True)
            self.ed_fixed.setText(date)
        self.chk_number.setChecked(deck.page_number != "none")
        self.chk_total.setChecked(deck.page_number == "of_total")
        self.chk_footer.setChecked(bool(deck.foot_center))
        self.ed_footer.setText(deck.foot_center)
        self.chk_skip.setChecked(getattr(deck, "hf_skip_title", False))
        self.ed_header.setText(deck.header)

    def _sync(self) -> None:
        date = self.chk_date.isChecked()
        for w in (self.rb_auto, self.rb_fixed):
            w.setEnabled(date)
        self.cb_format.setEnabled(date and self.rb_auto.isChecked())
        self.ed_fixed.setEnabled(date and self.rb_fixed.isChecked())
        self.chk_total.setEnabled(self.chk_number.isChecked())
        self.ed_footer.setEnabled(self.chk_footer.isChecked())
        self.preview.set_on(date, self.chk_footer.isChecked(),
                            self.chk_number.isChecked())

    def values(self) -> dict:
        """The deck fields the dialog sets."""
        date = ""
        if self.chk_date.isChecked():
            date = (self.cb_format.currentData() if self.rb_auto.isChecked()
                    else self.ed_fixed.text().strip())
        number = "none"
        if self.chk_number.isChecked():
            number = "of_total" if self.chk_total.isChecked() else "number"
        footer = (self.ed_footer.text().strip()
                  if self.chk_footer.isChecked() else "")
        return {"foot_left": date, "foot_center": footer,
                "page_number": number,
                "hf_skip_title": self.chk_skip.isChecked(),
                "header": self.ed_header.text().strip()}
