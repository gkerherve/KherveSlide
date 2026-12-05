"""PowerPoint's Comments pane: the current slide's comments as cards
(author, date, text) with a box to write a new one. It only shows and
reports; the window changes the presentation (so every change can be
undone)."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPlainTextEdit,
    QPushButton, QVBoxLayout, QWidget,
)


def _when(iso: str) -> str:
    try:
        d = datetime.fromisoformat(iso)
    except ValueError:
        return iso
    return f"{d.day} {d:%b %Y}, {d:%H:%M}"


class CommentsPane(QWidget):
    posted = Signal(str)          # the new comment's text
    deleted = Signal(int)         # index of the comment on the slide

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        v = QVBoxLayout(self)
        v.setContentsMargins(8, 8, 8, 8)
        v.setSpacing(6)
        head = QHBoxLayout()
        self.title = QLabel("")
        head.addWidget(self.title, 1)
        self.btn_new = QPushButton("New")
        self.btn_new.setToolTip("New comment on this slide")
        self.btn_new.clicked.connect(self.start_new)
        head.addWidget(self.btn_new)
        v.addLayout(head)

        self.list = QListWidget()
        self.list.setWordWrap(True)
        self.list.setStyleSheet(
            "QListWidget { border: none; background: transparent; }"
            "QListWidget::item { background: palette(base);"
            " border: 1px solid rgba(128,128,128,70); border-radius: 6px;"
            " margin: 2px 0; padding: 6px; }"
            "QListWidget::item:selected { border: 1px solid #C43E1C;"
            " color: palette(text); }")
        v.addWidget(self.list, 1)
        self.empty = QLabel("No comments on this slide.\n"
                            "Click New to add one.")
        self.empty.setAlignment(Qt.AlignCenter)
        self.empty.setStyleSheet("color: palette(placeholder-text);")
        v.addWidget(self.empty)

        self.editor = QPlainTextEdit()
        self.editor.setPlaceholderText("Start a conversation…")
        self.editor.setFixedHeight(70)
        v.addWidget(self.editor)
        row = QHBoxLayout()
        self.btn_delete = QPushButton("Delete")
        self.btn_delete.setToolTip("Delete the selected comment")
        self.btn_delete.clicked.connect(self._delete)
        row.addWidget(self.btn_delete)
        row.addStretch(1)
        self.btn_post = QPushButton("Post")
        self.btn_post.setDefault(True)
        self.btn_post.clicked.connect(self._post)
        row.addWidget(self.btn_post)
        v.addLayout(row)
        self.setMinimumWidth(240)

    def show_comments(self, comments, slide_no: int) -> None:
        self.title.setText(f"<b>Slide {slide_no}</b>")
        self.list.clear()
        for c in comments:
            # Plain wrapped text: the list sizes each card to fit it.
            item = QListWidgetItem(f"{c.author or 'Me'}  ·  {_when(c.date)}"
                                   f"\n{c.text}")
            item.setToolTip(c.text)
            self.list.addItem(item)
        has = bool(comments)
        self.list.setVisible(has)
        self.empty.setVisible(not has)
        self.btn_delete.setEnabled(has)

    def start_new(self) -> None:
        self.editor.setFocus()

    def _post(self) -> None:
        text = self.editor.toPlainText().strip()
        if text:
            self.editor.clear()
            self.posted.emit(text)

    def _delete(self) -> None:
        row = self.list.currentRow()
        if row < 0 and self.list.count():
            row = self.list.count() - 1
        if row >= 0:
            self.deleted.emit(row)
