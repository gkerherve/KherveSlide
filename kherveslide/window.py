"""kSlide main window — a dedicated WYSIWYG slide designer.

Editing happens directly on the objects, PowerPoint-style: double-click a
text box to type into it in place, double-click a picture to swap the
image. There is no separate properties panel — frequent text formatting
lives on a compact Format toolbar, and deck/slide settings live in the
menus. The left side is the WYSIWYG (a slide navigator you drag to
reorder + the live canvas); the right side shows the generated LaTeX and
the compiler console, kept live as you edit.
"""
from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import os
import tempfile
from datetime import datetime
from pathlib import Path

import shiboken6
from PySide6.QtCore import (
    QByteArray, QEvent, QMimeData, QObject, QPoint, QPointF, QRectF,
    QSettings, QSize,
    QThread, QTimer, Qt, Signal,
)
from PySide6.QtGui import (
    QAction, QActionGroup, QColor, QCursor, QFont, QIcon, QKeySequence,
    QPainter, QPixmap, QShortcut,
    QTextCharFormat, QTextCursor,
    QTextListFormat, QTransform,
)
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QDockWidget, QColorDialog, QComboBox, QDialog, QDialogButtonBox, QStatusBar, QSplitterHandle,
    QDoubleSpinBox, QFileDialog, QFormLayout, QGraphicsView, QHBoxLayout,
    QInputDialog, QLabel, QLineEdit, QMainWindow, QMenu, QMessageBox,
    QPlainTextEdit, QFrame,
    QPushButton, QSizePolicy, QSpinBox, QSplitter, QTabWidget, QTextBrowser,
    QTextEdit,
    QToolBar, QToolButton, QVBoxLayout, QWidget,
)

from . import (
    git_backend, icons, latex_fonts, shapes, spellcheck, templates, themes,
    version_string,
)
from .canvas import (
    SlideScene, SlideView, TextBoxItem, PictureBoxItem, TableBoxItem,
    VideoBoxItem, make_item, page_size_px, FONT_SCALE, latex_to_html,
    document_to_latex, canvas_font, rewrap_math, _dropped_image, _math_only,
    set_body_family, set_bullet_glyphs, set_text_color,
)
from .compiler import compile_tex, tectonic_available
from .drawing_dialog import DrawingDialog
from .latex_view import LatexView, EDITOR_SCHEMES
from .model import (
    CALLOUT_KINDS, callout_kind, callout_color, callout_title,
    Deck, Slide, SlideText, SlidePicture, SlideTable, SlideLine, SlideShape,
    SlideVideo, SLIDE_THEMES, blend_over_white, deck_to_json, deck_from_json,
    slide_theme, theme_colours,
    object_to_dict, build_object,
    raise_object, lower_object, to_front, to_back,
)
from .navigator import SlideNavigator
from .object_props import (
    colour_button, edit_box_style, edit_line, edit_shape, edit_video,
    VIDEO_FILTER,
)
from .preview import PdfPreview
from .overview import SlideOverview
from . import kslide_file
from .view_bar import VIEW_MASTER, VIEW_NORMAL, VIEW_OVERVIEW, ViewBar
from .serializer import (
    serialize_deck, serialize_backdrop, deck_body_family, deck_typeface,
    PROBE_SIZES,
    _ALL_BLOCK_ENVS,
)
from .welcome import (
    LAYOUT_SIDE, LAYOUT_TEXT, LAYOUT_VISUAL, LAYOUT_WINDOW, LAYOUTS,
    normalise_layout,
)
from .metafile import ensure_raster, from_mime
from .canvas import IMAGE_FILTER

_COLOURED_BLOCKS = {"block", "alertblock", "exampleblock"}


def _has_metafile(md) -> bool:
    """Does a clipboard/drop carry WMF/EMF bytes (see metafile.from_mime)?"""
    try:
        return any(h in f.lower() for f in md.formats()
                   for h in ("emf", "wmf", "metafile", "enhanced"))
    except Exception:
        return False


_TEXT_KINDS = {"text", "equation"} | _ALL_BLOCK_ENVS


_ASPECTS = ["169", "1610", "43", "32", "54", "141"]
_ASPECT_LABELS = {
    "169": "16:9", "1610": "16:10", "43": "4:3",
    "32": "3:2", "54": "5:4", "141": "1.41:1",
}


class _CompileWorker(QThread):
    """Runs a tectonic compile off the UI thread so auto-compile on every
    edit never freezes the canvas."""

    done = Signal(object)   # CompileResult
    line = Signal(str)      # a live tectonic output line

    def __init__(self, tex, workdir, src_dir, skip_images=False):
        super().__init__()
        self._tex = tex
        self._workdir = workdir
        self._src_dir = src_dir
        self._skip_images = skip_images

    def run(self):
        result = compile_tex(self._tex, self._workdir, "slides",
                             source_dir=self._src_dir,
                             skip_images=self._skip_images,
                             on_line=lambda s: self.line.emit(s),
                             fast=True)
        self.done.emit(result)


class _PdfWindow(QWidget):
    """Top-level window holding the PDF panel when it is shown
    in its own window (e.g. on a second screen). Closing it docks the
    panel back beside the Visual editor instead of losing it."""

    def __init__(self, on_close, parent=None):
        super().__init__(parent, Qt.Window)
        self._on_close = on_close
        self._quiet = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)

    def close_quietly(self) -> None:
        self._quiet = True
        self.close()
        self.deleteLater()

    def closeEvent(self, ev) -> None:
        if not self._quiet:
            ev.ignore()
            self._on_close()
            return
        super().closeEvent(ev)


class _BackdropWorker(QThread):
    """Compiles the theme-only version of the presentation (see
    serializer.serialize_backdrop) off the UI thread and hands back the
    PDF bytes, so the canvas can lay each themed page under its boxes."""

    # pdf bytes (None on failure), source tex, {level: [BulletGlyph]}
    done = Signal(object, str, object)

    def __init__(self, tex, workdir, gap):
        super().__init__()
        self._tex = tex
        self._workdir = workdir
        self._gap = gap

    def run(self):
        data, glyphs = None, {}
        try:
            result = compile_tex(self._tex, self._workdir, "backdrop",
                                 fast=True)
            if result.ok and result.pdf_path:
                data = Path(result.pdf_path).read_bytes()
                # Cut the theme's bullets out of the probe pages here, off
                # the UI thread.
                import pymupdf
                from types import SimpleNamespace
                from .bullets import glyphs_from_pdf
                pdf = pymupdf.open(stream=data, filetype="pdf")
                glyphs = glyphs_from_pdf(pdf, SimpleNamespace(gap=self._gap))
        except Exception:
            data = data if data else None
        self.done.emit(data, self._tex, glyphs)


class _DownloadWorker(QThread):
    """Pre-downloads the tectonic TeX packages so compiles are fast and
    fully offline. Runs off the UI thread; streams progress lines."""

    line = Signal(str)
    done = Signal(bool)

    def run(self):
        from .offline import download_offline
        ok = download_offline(on_output=lambda s: self.line.emit(s.rstrip()))
        self.done.emit(ok)


class _LayoutMenuRow(QWidget):
    """A menu row showing a small schematic preview of a slide layout next
    to its name, so you can see the arrangement before adding it."""

    activated = Signal()

    def __init__(self, pixmap, label, parent=None):
        super().__init__(parent)
        self.setObjectName("layoutRow")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(
            "#layoutRow { padding:2px 6px; }"
            "#layoutRow:hover { background: rgba(40,120,220,45); }")
        h = QHBoxLayout(self)
        h.setContentsMargins(8, 3, 14, 3)
        h.setSpacing(10)
        pic = QLabel()
        pic.setPixmap(pixmap)
        pic.setFixedSize(pixmap.deviceIndependentSize().toSize())
        h.addWidget(pic)
        h.addWidget(QLabel(label), 1)

    def mouseReleaseEvent(self, event):
        self.activated.emit()
        super().mouseReleaseEvent(event)


class _InlineEditor(QTextEdit):
    """A rich text-box editor that floats over the object being edited:
    bullet/numbered lists show as real lists (not \\item source), and it
    commits when it loses focus (or Escape is pressed). Ctrl+B / Ctrl+I
    bold/italicise just the selection, so one box can mix styles.
    Misspelled words get a red wavy underline with right-click corrections."""

    editingFinished = Signal()

    # Toggled from the View menu; persisted in QSettings.
    spellcheck_enabled = True

    # Clipboard tag carrying a selection's LaTeX source, so copy/paste between
    # kSlide text boxes preserves bullets, bold/italic and maths (native
    # rich paste would also drag foreign fonts/colours in).
    _TEXT_MIME = "application/x-kherveslide-text"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._speller = spellcheck.SpellHighlighter(self.document())
        self._speller.enabled = (self.spellcheck_enabled
                                 and spellcheck.available())
        # (size_pt, font_px) when the theme's bullets are drawn in place of
        # Qt's list markers, as on the canvas; None keeps Qt's.
        self.bullet_style = None
        self._fixing_lists = False
        self.document().contentsChanged.connect(self._keep_theme_bullets)

    def _keep_theme_bullets(self):
        """A list started while editing (toolbar / Enter) gets Qt's disc;
        swap it for the marker-less style so the theme bullet shows."""
        if self.bullet_style is None or self._fixing_lists:
            return
        from .canvas import hide_list_markers
        self._fixing_lists = True
        try:
            hide_list_markers(self.document())
        finally:
            self._fixing_lists = False

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.bullet_style is None:
            return
        from .canvas import _draw_bullets, bullet_blocks
        p = QPainter(self.viewport())
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.translate(-self.horizontalScrollBar().value(),
                    -self.verticalScrollBar().value())
        _draw_bullets(p, bullet_blocks(self.document()), *self.bullet_style)
        p.end()

    # Editing shortcuts (bold/italic, clipboard, undo, select-all) that the
    # window's menu actions also claim. While the editor has focus it must
    # win them, so accept the ShortcutOverride — otherwise e.g. Ctrl+B just
    # toggles the slide navigator and never reaches the editor.
    _GRAB_KEYS = {Qt.Key_B, Qt.Key_I, Qt.Key_C, Qt.Key_X, Qt.Key_V,
                  Qt.Key_Z, Qt.Key_Y, Qt.Key_A}

    def event(self, e):
        if (e.type() == QEvent.ShortcutOverride
                and (e.modifiers() & Qt.ControlModifier)
                and e.key() in self._GRAB_KEYS):
            e.accept()
            return True
        return super().event(e)

    def _selection_latex(self) -> str | None:
        cur = self.textCursor()
        if not cur.hasSelection():
            return None
        from PySide6.QtGui import QTextCursor, QTextDocument
        tmp = QTextDocument()
        QTextCursor(tmp).insertFragment(cur.selection())
        return document_to_latex(tmp)

    def copy(self):
        # Put the selection's LaTeX on the clipboard (plus plain text for other
        # apps) so a paste into another kSlide box restores its formatting
        # exactly. (PySide doesn't reliably call createMimeDataFromSelection,
        # so we build the clipboard here.)
        latex = self._selection_latex()
        if latex is None:
            return
        md = QMimeData()
        md.setText(self.textCursor().selection().toPlainText())
        md.setData(self._TEXT_MIME, QByteArray(latex.encode("utf-8")))
        QApplication.clipboard().setMimeData(md)

    def cut(self):
        cur = self.textCursor()
        if cur.hasSelection():
            self.copy()
            cur.removeSelectedText()
            self.setTextCursor(cur)

    def insertFromMimeData(self, source):
        # Content copied from another kSlide box carries its LaTeX source
        # — paste it back with bullets / bold / italic / maths preserved.
        # Foreign content still pastes as PLAIN text so its font / size /
        # colour don't override the box (it adopts the box's own font).
        if source is not None and source.hasFormat(self._TEXT_MIME):
            latex = bytes(source.data(self._TEXT_MIME)).decode("utf-8", "replace")
            self.insertHtml(latex_to_html(latex))
        elif source is not None and source.hasText():
            self.insertPlainText(source.text())
        else:
            super().insertFromMimeData(source)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self.editingFinished.emit()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.clearFocus()
            return
        # Tab / Shift+Tab change the list sub-level while editing a bullet or
        # numbered list (indent in, out) — like the levels in the slide.
        if event.key() == Qt.Key_Tab and self._change_list_level(1):
            return
        if event.key() == Qt.Key_Backtab and self._change_list_level(-1):
            return
        if event.modifiers() & Qt.ControlModifier:
            if event.key() == Qt.Key_B:
                self.toggle_bold()
                return
            if event.key() == Qt.Key_I:
                self.toggle_italic()
                return
        super().keyPressEvent(event)

    # Bullet glyph varies with depth (disc → circle → square), matching the
    # nested look beamer gives sub-levels.
    _ITEMIZE_STYLES = [QTextListFormat.ListDisc, QTextListFormat.ListCircle,
                       QTextListFormat.ListSquare]

    def _change_list_level(self, delta):
        cursor = self.textCursor()
        lst = cursor.currentList()
        if lst is None:
            return False
        fmt = lst.format()
        new = fmt.indent() + delta
        if new < 1:
            return False
        enumerated = fmt.style() in (
            QTextListFormat.ListDecimal, QTextListFormat.ListLowerAlpha,
            QTextListFormat.ListUpperAlpha, QTextListFormat.ListLowerRoman,
            QTextListFormat.ListUpperRoman)
        nf = QTextListFormat()
        nf.setIndent(new)
        if enumerated:
            nf.setStyle(QTextListFormat.ListDecimal)
        else:
            nf.setStyle(self._ITEMIZE_STYLES[(new - 1) % len(self._ITEMIZE_STYLES)])
        cursor.beginEditBlock()
        cursor.createList(nf)
        cursor.endEditBlock()
        return True

    def toggle_bold(self):
        fmt = QTextCharFormat()
        on = self.fontWeight() > QFont.Normal
        fmt.setFontWeight(QFont.Normal if on else QFont.Bold)
        self._merge_format(fmt)

    def toggle_italic(self):
        fmt = QTextCharFormat()
        fmt.setFontItalic(not self.fontItalic())
        self._merge_format(fmt)

    def toggle_underline(self):
        fmt = QTextCharFormat()
        fmt.setFontUnderline(not self.fontUnderline())
        self._merge_format(fmt)

    def toggle_strike(self):
        fmt = QTextCharFormat()
        fmt.setFontStrikeOut(not self.currentCharFormat().fontStrikeOut())
        self._merge_format(fmt)

    def set_highlight(self, colour: str):
        """Text Highlight Colour on the selection; "" removes it."""
        fmt = QTextCharFormat()
        if colour:
            fmt.setBackground(QColor(colour))
            self._merge_format(fmt)
            return
        cursor = self.textCursor()
        if cursor.hasSelection():
            # mergeCharFormat can't clear a property: rebuild each run.
            from PySide6.QtGui import QTextCursor
            a, b = cursor.selectionStart(), cursor.selectionEnd()
            c = QTextCursor(self.document())
            for pos in range(a, b):
                c.setPosition(pos)
                c.setPosition(pos + 1, QTextCursor.KeepAnchor)
                f = c.charFormat()
                f.clearBackground()
                c.setCharFormat(f)

    def change_case(self, mode: str):
        """Change Case on the selected words (Sentence / lower / UPPER /
        Capitalise / tOGGLE)."""
        from .serializer import change_case
        cursor = self.textCursor()
        if not cursor.hasSelection():
            return
        fmt = cursor.charFormat()
        cursor.insertText(change_case(cursor.selectedText(), mode), fmt)

    def clear_formatting(self):
        cursor = self.textCursor()
        if not cursor.hasSelection():
            return
        cursor.setCharFormat(QTextCharFormat())

    def toggle_superscript(self):
        self._toggle_valign(QTextCharFormat.AlignSuperScript)

    def toggle_subscript(self):
        self._toggle_valign(QTextCharFormat.AlignSubScript)

    def _toggle_valign(self, align):
        cur = self.currentCharFormat().verticalAlignment()
        fmt = QTextCharFormat()
        fmt.setVerticalAlignment(
            QTextCharFormat.AlignNormal if cur == align else align)
        self._merge_format(fmt)

    def _merge_format(self, fmt):
        # Apply to the selection if there is one, and to whatever is typed
        # next (so Ctrl+B with no selection starts a bold run).
        cursor = self.textCursor()
        if cursor.hasSelection():
            cursor.mergeCharFormat(fmt)
        self.mergeCurrentCharFormat(fmt)

    def contextMenuEvent(self, event):
        menu = self.createStandardContextMenu()
        if self._speller.enabled:
            cursor = self.cursorForPosition(event.pos())
            cursor.select(cursor.SelectionType.WordUnderCursor)
            word = cursor.selectedText()
            if word and spellcheck.is_misspelled(word):
                menu.addSeparator()
                sugg = spellcheck.suggestions(word)
                if sugg:
                    for s in sugg:
                        act = menu.addAction(s)
                        act.triggered.connect(
                            lambda _=False, c=cursor, t=s: self._replace(c, t))
                else:
                    menu.addAction("(no suggestions)").setEnabled(False)
                menu.addAction(
                    f'Add "{word}" to dictionary',
                    lambda w=word: self._learn(w))
        menu.exec(event.globalPos())

    def _replace(self, cursor, text):
        cursor.insertText(text)

    def _learn(self, word):
        spellcheck.add_word(word)
        self._speller.rehighlight()


class _GitNetworkWorker(QThread):
    """Run pull / push on a background thread so the GUI doesn't lock up
    for the duration of a libgit2 network round-trip. Without this,
    saving or pulling against an unreachable remote freezes the window
    for 30+ seconds (Windows shows it as "Not Responding") — to the user
    that reads as a crash, even though it's just blocked I/O on the main
    thread.

    Emits `finished_with` carrying (operation, success, message). The
    caller decides how to surface that — status bar, message box, etc.
    """
    finished_with = Signal(str, bool, str)  # op, ok, msg

    def __init__(self, op: str, repo_dir: Path, remote_name: str = "origin"):
        super().__init__()
        self._op = op   # "pull" or "push"
        self._repo_dir = repo_dir
        self._remote = remote_name

    def run(self) -> None:
        try:
            if self._op == "pull":
                ok, msg = git_backend.pull(self._repo_dir, self._remote)
            elif self._op == "push":
                ok, msg = git_backend.push(self._repo_dir, self._remote)
            else:
                ok, msg = False, f"Unknown git op: {self._op!r}"
        except Exception as exc:  # pragma: no cover — defensive
            ok, msg = False, f"{self._op} crashed: {exc}"
        self.finished_with.emit(self._op, ok, msg)


class _FoldButton(QToolButton):
    """kTeX's pill on the divider: a small rounded tab with an arrow that
    folds the left frame away (◀) or brings it back (▶)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.folded = False
        self.setFixedSize(16, 46)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.NoFocus)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.rect().adjusted(1, 1, -1, -1)
        p.setPen(QColor(0, 0, 0, 50))
        p.setBrush(QColor("#FFFFFF") if not self.underMouse()
                   else QColor("#F3E3DE"))
        p.drawRoundedRect(r, 7, 7)
        from PySide6.QtGui import QPen as _Pen
        p.setPen(_Pen(QColor("#444444"), 1.6))
        cx, cy = self.width() / 2, self.height() / 2
        d = 1 if self.folded else -1          # ▶ when folded, ◀ when shown
        from PySide6.QtCore import QPointF as _P
        p.drawPolyline([_P(cx - 2 * d, cy - 5), _P(cx + 2.5 * d, cy),
                        _P(cx - 2 * d, cy + 5)])
        p.end()


class _FoldHandle(QSplitterHandle):
    def __init__(self, orientation, parent):
        super().__init__(orientation, parent)
        self.button = _FoldButton(self)
        self.button.clicked.connect(lambda: parent.toggle_fold())

    def resizeEvent(self, e):
        super().resizeEvent(e)
        b = self.button
        b.move((self.width() - b.width()) // 2,
               (self.height() - b.height()) // 2)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#D6D6D6"))
        p.end()


class _FoldSplitter(QSplitter):
    """The left frame's divider, as kTeX's PDF panel: drag it to make the
    PDF bigger or smaller; the arrow in its middle folds the frame away
    and brings it back at the width it had."""

    foldChanged = Signal(bool)

    def __init__(self, parent=None):
        super().__init__(Qt.Horizontal, parent)
        self.setHandleWidth(8)
        self._open_width = 260
        self.folded = False
        self.splitterMoved.connect(self._moved)

    def createHandle(self):
        return _FoldHandle(self.orientation(), self)

    def _moved(self, pos, _index):
        folded = pos < 4
        if not folded:
            self._open_width = pos
        if folded != self.folded:
            self._set_folded(folded)

    def _set_folded(self, folded):
        self.folded = folded
        h = self.handle(1)
        if isinstance(h, _FoldHandle):
            h.button.folded = folded
            h.button.setToolTip("Show the PDF" if folded
                                else "Hide the PDF")
            h.button.update()
        self.foldChanged.emit(folded)

    def set_folded(self, folded: bool) -> None:
        if folded == self.folded:
            return
        sizes = self.sizes()
        total = sum(sizes) or 1000
        if folded:
            if sizes and sizes[0] > 4:
                self._open_width = sizes[0]
            self.setSizes([0, total])
        else:
            w = max(160, min(self._open_width, total - 300))
            self.setSizes([w, total - w])
        self._set_folded(folded)

    def toggle_fold(self) -> None:
        self.set_folded(not self.folded)


class _StatusBar(QStatusBar):
    """The status bar, with kTeX's recent-files combo always at its left:
    messages show in a label beside it instead of covering it (Qt hides a
    status bar's normal widgets while a message is up)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._msg = QLabel("")
        self._msg.setStyleSheet("padding-left: 8px;")
        # A long message (the padlock's "Locked to LaTeX…") must never widen
        # the window: the label takes the room there is and clips the rest.
        self._msg.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        self._msg.setMinimumWidth(0)
        self._msg_timer = QTimer(self)
        self._msg_timer.setSingleShot(True)
        self._msg_timer.timeout.connect(self.clearMessage)

    def add_left(self, widget) -> None:
        self.addWidget(widget)
        self.addWidget(self._msg, 1)

    def showMessage(self, text, timeout=0):
        self._msg.setText(text)
        self._msg_timer.stop()
        if timeout:
            self._msg_timer.start(timeout)
        self.messageChanged.emit(text)

    def clearMessage(self):
        self._msg_timer.stop()
        if self._msg.text():
            self._msg.setText("")
            self.messageChanged.emit("")

    def currentMessage(self):
        return self._msg.text()


class SlideWindow(QMainWindow):
    # Extra windows opened via File ▸ New window, kept referenced so they
    # aren't garbage-collected while open.
    _extra_windows: list = []

    def __init__(self, parent=None, *, dark=False, theme=None):
        super().__init__(parent)
        self.setStatusBar(_StatusBar(self))
        self.setWindowIcon(icons.app_icon())
        self.resize(1360, 820)
        self._dark = dark
        self._theme = theme
        self.store = templates.TemplateStore()
        self.deck: Deck = templates.instantiate_builtin("Title + content")
        self.current = 0
        # The bottom bar's view: Normal, Overview of all the slides, or the
        # Master (the canvas then edits deck.master — see `slide`).
        self._view_mode = VIEW_NORMAL
        self._master_mode = False
        self.path: Path | None = None
        self._items = []
        self._loading = False
        self._edit_proxy = None
        self._edit_commit = None
        self._edit_hidden_item = None
        self._sel_guard = False
        self._layout_pixmaps: dict = {}
        self._font_scale = FONT_SCALE

        # Auto-compile: debounce edits, run tectonic off-thread.
        self._worker: _CompileWorker | None = None
        self._compile_pending = False
        self._dl_worker: _DownloadWorker | None = None
        # True once the user hand-edits the LaTeX: navigation then stops
        # overwriting the source until they edit a slide or "Regenerate from
        # slides". _deck_tex_at_override is the deck's serialization when
        # manual mode began, used to spot a real slide edit vs navigation.
        self._latex_overridden = False
        self._deck_tex_at_override = ""
        self._git_worker: _GitNetworkWorker | None = None
        self._pending_commit_msg: str | None = None
        # Layout: "side" (Visual + PDF), "window" (Visual + PDF in its own
        # window) or "visual" (Visual only, no background compiles).
        self._layout_mode = LAYOUT_SIDE
        self._pdf_window: _PdfWindow | None = None
        # Themed backdrop: the theme-only PDF (frame title bar, head/foot
        # lines, numbers, background, master) laid under the canvas boxes so
        # the WYSIWYG page looks like the LaTeX one.
        self._show_theme = QSettings("kherveDOC", "KherveSlide").value(
            "canvas_theme", True, type=bool)
        self._bd_worker: _BackdropWorker | None = None
        self._bd_wanted = ""        # backdrop tex the deck currently needs
        self._bd_done = ""          # backdrop tex the pages below came from
        self._bd_pdf = None         # pymupdf document of the backdrop
        self._bd_cache: dict = {}   # (page, width) -> QPixmap
        self._bd_timer = QTimer(self)
        self._bd_timer.setSingleShot(True)
        self._bd_timer.setInterval(450)
        self._bd_timer.timeout.connect(self._start_backdrop)
        self.updater = None

        # Undo/redo: a debounced snapshot history of the whole presentation
        # (it is fully JSON-serialisable, so every action is captured).
        self._history: list[str] = []
        self._hist_index = -1
        self._restoring = False
        self._undo_timer = QTimer(self)
        self._undo_timer.setSingleShot(True)
        self._undo_timer.setInterval(350)
        self._undo_timer.timeout.connect(self._capture_state)
        self._auto_timer = QTimer(self)
        self._auto_timer.setSingleShot(True)
        self._auto_timer.setInterval(900)
        self._auto_timer.timeout.connect(self._start_compile)
        self._auto_compile = QSettings("kherveDOC", "KherveSlide").value(
            "auto_compile", True, type=bool)
        # Skip images: compile with placeholders instead of loading pictures,
        # for faster previews while iterating. A compile-only convenience —
        # not saved to the presentation or the exported .tex.
        self._skip_images = QSettings("kherveDOC", "KherveSlide").value(
            "skip_images", False, type=bool)

        self._theme_name = themes.resolve(QSettings(
            "kherveDOC", "KherveSlide").value("theme_name",
                                              themes.DEFAULT_THEME))
        self._editor_scheme = QSettings("kherveDOC", "KherveSlide").value(
            "editor_scheme", None) or None
        if self._editor_scheme not in EDITOR_SCHEMES:
            self._editor_scheme = None
        # (action, icon-factory) pairs so a theme switch can recolour icons.
        self._themed_icons: list = []
        self._update_title()
        # kTeX's Overleaf sync (title bar, Compile > Overleaf, File > Share).
        from .overleaf_actions import OverleafSync
        self.overleaf = OverleafSync(self)
        self._build_menus()
        self._build_toolbar()
        self._build_slide_toolbar()
        self._build_ui()
        self._make_page_actions()
        self._make_comments()
        self._ribbon = None
        self._ribbon_bar = None
        self._apply_toolbar_style(QSettings("kherveDOC", "KherveSlide").value(
            "toolbar_style", "powerpoint"))
        # As kTeX: the recent files in a combo at the left of the status bar.
        self._recent_combo = QComboBox()
        self._recent_combo.setObjectName("RecentCombo")
        self._recent_combo.setToolTip("Open a recent file")
        self._recent_combo.setMinimumContentsLength(18)
        self._recent_combo.setSizeAdjustPolicy(
            QComboBox.AdjustToMinimumContentsLengthWithIcon)
        self._recent_combo.setFocusPolicy(Qt.NoFocus)
        self._recent_combo.activated.connect(self._open_recent_from_combo)
        self.statusBar().add_left(self._recent_combo)
        self._refresh_recent_combo()
        # Permanent compile / download indicator on the right of the status bar.
        self._downloaded_this_run = False
        self._status_state = QLabel("Ready")
        self._status_state.setStyleSheet("padding:0 10px; color:#444444;")
        self.statusBar().addPermanentWidget(self._status_state)
        # PowerPoint's bottom bar: slide n of N, theme, Normal / Overview /
        # Master, slideshow, zoom.
        self.view_bar = ViewBar(self._show_menu)
        self.view_bar.viewChosen.connect(self.set_view_mode)
        # the switch is the interface's Light / Dark; the slides keep
        # their own theme (Design > Themes)
        self.view_bar.themeChosen.connect(
            lambda n: self._apply_named_theme(
                "PowerPoint Dark" if n == "Dark" else "PowerPoint"))
        self.view_bar.slideshowRequested.connect(
            lambda: self.start_slideshow("full", True))
        self.view_bar.zoomOutRequested.connect(
            lambda: self.view.zoom_by(1 / 1.25))
        self.view_bar.zoomInRequested.connect(
            lambda: self.view.zoom_by(1.25))
        self.view_bar.fitRequested.connect(self.view.fit_to_window)
        self.statusBar().addPermanentWidget(self.view_bar)
        self.view_bar.notes_btn.toggled.connect(self.set_notes_visible)
        self.set_notes_visible(QSettings("kherveDOC", "KherveSlide").value(
            "show_notes", True, type=bool))
        self._reload_all()
        self._reset_history()
        # Drop a .kslide / .pptx anywhere on the window to open it. Drags
        # over plain areas reach the window itself; widgets that take drops
        # (canvas, LaTeX editor, slides list…) are watched so they don't
        # swallow a presentation file.
        self.setAcceptDrops(True)
        for w in self.findChildren(QWidget):
            if w.acceptDrops():
                w.installEventFilter(self)
        self._maybe_autodownload_packages()

    # ---------------- menus ----------------
    def _build_menus(self):
        mb = self.menuBar()
        m_file = mb.addMenu("&File")
        m_file.addAction("New", self._new_deck).setShortcut("Ctrl+N")
        m_file.addAction("New window", self._new_window).setShortcut(
            "Ctrl+Shift+N")
        m_file.addAction("Open…", self._open_deck).setShortcut("Ctrl+O")
        m_file.addAction("Import PowerPoint (.pptx)…", self._import_pptx)
        self._recent_menu = m_file.addMenu("Open recent")
        self._recent_menu.aboutToShow.connect(self._populate_recent_menu)
        # Templates and examples are filled in below (File > Templates,
        # File > Example presentations), placed before this separator.
        self._file_tpl_anchor = m_file.addSeparator()
        m_file.addAction("Save", self._save_deck).setShortcut("Ctrl+S")
        m_file.addAction("Save As…", self._save_deck_as).setShortcut("Ctrl+Shift+S")
        self._act_open_loc = m_file.addAction(
            "Open file location", self._open_file_location)
        m_file.addSeparator()
        m_file.addAction("Export LaTeX (.tex)…", self._export_tex)
        m_file.addAction("Export PDF…", self._export_pdf)
        m_file.addAction("Export PowerPoint (.pptx)…", self._export_pptx)
        m_file.addAction("Compile to PDF", self._compile).setShortcut("Ctrl+R")
        m_file.addSeparator()
        # As kTeX: File > Share holds Overleaf.
        m_share = m_file.addMenu("Share")
        self._fill_overleaf_menu(m_share)
        m_file.addSeparator()
        m_file.addAction("Print preview…", self._print)
        m_file.addAction("Print…", self._print).setShortcut("Ctrl+P")
        m_file.addSeparator()
        m_file.addAction("Quit", self.close).setShortcut("Ctrl+Q")

        m_edit = mb.addMenu("&Edit")
        self.act_undo = m_edit.addAction(icons.undo(), "Undo", self._undo)
        self.act_undo.setShortcut("Ctrl+Z")
        self.act_redo = m_edit.addAction(icons.redo(), "Redo", self._redo)
        self.act_redo.setShortcut("Ctrl+Y")
        self._themed_icons += [(self.act_undo, icons.undo),
                               (self.act_redo, icons.redo)]
        m_edit.addSeparator()
        m_edit.addAction("Copy", self._copy_selected).setShortcut("Ctrl+C")
        m_edit.addAction("Cut", self._cut_selected).setShortcut("Ctrl+X")
        m_edit.addAction("Paste", self._paste).setShortcut("Ctrl+V")
        m_edit.addAction("Duplicate", self._duplicate_selected).setShortcut("Ctrl+D")
        m_edit.addSeparator()
        m_edit.addAction("Group", self._group_selected).setShortcut("Ctrl+G")
        m_edit.addAction(
            "Ungroup", self._ungroup_selected).setShortcut("Ctrl+Shift+G")
        m_edit.addSeparator()
        m_edit.addAction("Find…", self._show_find).setShortcut("Ctrl+F")
        m_edit.addAction("Check spelling…", self._check_spelling).setShortcut("F7")
        m_edit.addAction("Page setup…", self._page_setup)

        m_view = mb.addMenu("&View")
        # One choice, not separate switches: how the window is laid out —
        # the same choice the Welcome page offers.
        self._layout_group = QActionGroup(self)
        self._layout_actions: dict = {}
        for mode in LAYOUTS:
            a = m_view.addAction(LAYOUT_TEXT[mode][0])
            a.setCheckable(True)
            a.setStatusTip(LAYOUT_TEXT[mode][1])
            a.triggered.connect(
                lambda _=False, m=mode: self.apply_layout_mode(m))
            self._layout_group.addAction(a)
            self._layout_actions[mode] = a
        self._layout_actions[LAYOUT_SIDE].setChecked(True)
        self._layout_actions[LAYOUT_SIDE].setShortcut("Ctrl+4")
        self._layout_actions[LAYOUT_WINDOW].setShortcut("Ctrl+5")
        self._layout_actions[LAYOUT_VISUAL].setShortcut("Ctrl+6")
        # Toolbar button: the PDF on (side by side) or off (Visual only).
        self.act_pdf_side = QAction(icons.pdf_side_panel(),
                                    "Visual +\nPDF", self)
        self.act_pdf_side.setCheckable(True)
        self.act_pdf_side.setChecked(True)
        self.act_pdf_side.setToolTip(
            "Visual + PDF side by side (Ctrl+4): the slides list at the "
            "left is the compiled PDF — click again for Visual only "
            "(Ctrl+6). Detach PDF: the full PDF in its own window (Ctrl+5)")
        self.act_pdf_side.triggered.connect(
            lambda on: self.apply_layout_mode(
                LAYOUT_SIDE if on else LAYOUT_VISUAL))
        self._themed_icons.append((self.act_pdf_side, icons.pdf_side_panel))
        m_view.addSeparator()
        # As in KherveTeX: the ribbon or the classic toolbars, live.
        self.act_style_ribbon = QAction("&PowerPoint ribbon", self,
                                        checkable=True)
        self.act_style_ribbon.setStatusTip(
            "Tabs of grouped buttons, like Microsoft PowerPoint")
        self.act_style_ribbon.triggered.connect(
            lambda: self._apply_toolbar_style("powerpoint"))
        self.act_style_classic = QAction("&Classic toolbars", self,
                                         checkable=True)
        self.act_style_classic.setStatusTip(
            "One toolbar row and a vertical Insert bar")
        self.act_style_classic.triggered.connect(
            lambda: self._apply_toolbar_style("classic"))
        style_group = QActionGroup(self)
        m_tb = m_view.addMenu("&Toolbar style")
        for a in (self.act_style_ribbon, self.act_style_classic):
            style_group.addAction(a)
            m_tb.addAction(a)
        m_view.addSeparator()
        self._view_actions = {}
        group = QActionGroup(self)
        for key, icon in ((VIEW_NORMAL, icons.view_normal),
                          (VIEW_OVERVIEW, icons.view_overview),
                          (VIEW_MASTER, icons.view_master)):
            label = {VIEW_NORMAL: "&Normal (one slide)",
                     VIEW_OVERVIEW: "&Overview of all the slides",
                     VIEW_MASTER: "&Master (the template behind every "
                                  "slide)"}[key]
            a = m_view.addAction(icon(), label)
            a.setCheckable(True)
            a.triggered.connect(lambda _c=False, k=key: self.set_view_mode(k))
            group.addAction(a)
            self._view_actions[key] = a
        self._view_actions[VIEW_NORMAL].setChecked(True)
        m_view.addSeparator()
        self.act_show_nav = m_view.addAction("Show the PDF")
        self.act_show_nav.setCheckable(True)
        self.act_show_nav.setChecked(True)
        self.act_show_nav.setShortcut("Ctrl+B")
        self.act_show_nav.setToolTip("Show / hide the PDF at the left (Ctrl+B)")
        self.act_show_nav.toggled.connect(self._toggle_navigator)
        self._themed_icons.append((self.act_show_nav, icons.toggle_navigator))
        self.act_show_nav.setIcon(icons.toggle_navigator())
        self.act_notes = m_view.addAction(icons.notes_pane(), "Notes")
        self.act_notes.setCheckable(True)
        self.act_notes.setChecked(True)
        self.act_notes.setToolTip(
            "Show / hide the Notes pane under the slide, where you write "
            "what to say (shown in the presenter view)")
        self.act_notes.toggled.connect(self.set_notes_visible)
        self._themed_icons.append((self.act_notes, icons.notes_pane))
        self.act_canvas_theme = m_view.addAction("Show theme")
        self.act_canvas_theme.setToolTip(
            "Show the theme on the slide (as in the PDF)")
        self.act_canvas_theme.setCheckable(True)
        self.act_canvas_theme.setChecked(self._show_theme)
        self.act_canvas_theme.setStatusTip(
            "Draw the beamer theme's title bar, head / foot lines and "
            "background on the slide you edit, so it looks like the PDF")
        self.act_canvas_theme.toggled.connect(self._toggle_canvas_theme)
        m_view.addSeparator()
        # Drawing aids: grid + snapping, for aligning objects on the slide.
        self.act_grid = m_view.addAction("Show grid")
        self.act_grid.setCheckable(True)
        self.act_grid.setShortcut("Ctrl+'")
        self.act_grid.toggled.connect(self._toggle_grid)
        # Grid spacing (divisions across the slide width). Persisted.
        m_grid_size = m_view.addMenu("Grid size")
        self._grid_cm = float(QSettings("kherveDOC", "KherveSlide").value(
            "grid_cm", 0.5))
        self._fill_grid_sizes(m_grid_size)
        # PowerPoint's guides (Alt+F9): lines to drag and snap to.
        self.act_guides = m_view.addAction("Guides")
        self.act_guides.setCheckable(True)
        self.act_guides.setShortcut("Alt+F9")
        self.act_guides.setToolTip("Show the drawing guides: drag them, and "
                                   "objects snap to them")
        self.act_guides.toggled.connect(self._toggle_guides)
        m_guides = m_view.addMenu("Add guide")
        m_guides.addAction("Add Vertical Guide",
                           lambda: self._add_guide("v"))
        m_guides.addAction("Add Horizontal Guide",
                           lambda: self._add_guide("h"))
        self.act_snap_grid = m_view.addAction("Snap to grid")
        self.act_snap_grid.setCheckable(True)
        self.act_snap_grid.toggled.connect(self._toggle_snap_grid)
        self.act_snap_obj = m_view.addAction("Snap to objects")
        self.act_snap_obj.setCheckable(True)
        self.act_snap_obj.toggled.connect(self._toggle_snap_objects)
        m_view.addSeparator()
        self.act_spell = m_view.addAction("Check spelling")
        self.act_spell.setCheckable(True)
        spell_on = QSettings("kherveDOC", "KherveSlide").value(
            "spellcheck_enabled", True, type=bool) and spellcheck.available()
        self.act_spell.setChecked(spell_on)
        self.act_spell.setEnabled(spellcheck.available())
        if not spellcheck.available():
            self.act_spell.setToolTip(
                "Install pyspellchecker to enable spell checking.")
        _InlineEditor.spellcheck_enabled = spell_on
        spellcheck.set_enabled(spell_on)
        self.act_spell.toggled.connect(self._toggle_spellcheck)

        m_lang = m_view.addMenu("Spell-check language")
        self._lang_group = QActionGroup(self)
        cur_lang = spellcheck.language()
        for label, code in spellcheck.LANGUAGES.items():
            a = m_lang.addAction(label)
            a.setCheckable(True)
            a.setChecked(code == cur_lang)
            a.triggered.connect(lambda _=False, c=code: self._set_spell_language(c))
            self._lang_group.addAction(a)

        m_appear = m_view.addMenu("Appearance")
        self._theme_group = QActionGroup(self)
        self._theme_actions = {}
        for name in themes.THEME_NAMES:
            a = m_appear.addAction(name)
            a.setCheckable(True)
            a.setChecked(name == self._theme_name)
            a.triggered.connect(lambda _=False, n=name: self._apply_named_theme(n))
            self._theme_group.addAction(a)
            self._theme_actions[name] = a

        # Syntax-highlighting colour scheme for the LaTeX source editor,
        # independent of the app Appearance theme.
        m_eds = m_view.addMenu("LaTeX editor theme")
        self._eds_group = QActionGroup(self)
        a = m_eds.addAction("Match app theme")
        a.setCheckable(True)
        a.setChecked(self._editor_scheme is None)
        a.triggered.connect(lambda _=False: self._set_editor_scheme(None))
        self._eds_group.addAction(a)
        m_eds.addSeparator()
        for name in EDITOR_SCHEMES:
            a = m_eds.addAction(name)
            a.setCheckable(True)
            a.setChecked(name == self._editor_scheme)
            a.triggered.connect(
                lambda _=False, n=name: self._set_editor_scheme(n))
            self._eds_group.addAction(a)

        # The slide theme: PowerPoint's look, Light or Dark — no other.
        m_view.addSeparator()
        m_theme = m_view.addMenu("Slide &theme")
        self._theme_menu = m_theme
        self._ptheme_group = QActionGroup(self)
        self._ptheme_actions = {}
        tips = {"Light": "White slides, black text — PowerPoint's own look",
                "Dark": "Dark slides, white text"}
        for name in SLIDE_THEMES:
            tips.setdefault(name, f"The {name} theme: its colours on every "
                            "slide, with its own accent")
            a = QAction(icons.theme_card(SLIDE_THEMES[name]), name, self)
            a.setCheckable(True)
            a.setToolTip(tips[name])
            a.setStatusTip(tips[name])
            a.triggered.connect(
                lambda _=False, n=name: self._set_presentation_theme(n))
            self._ptheme_group.addAction(a)
            self._ptheme_actions[name] = a
            m_theme.addAction(a)
        m_theme.aboutToShow.connect(self._sync_theme_menus)
        m_theme.addSeparator()
        self.act_deco = QAction("Show theme decorations", self, checkable=True)
        self.act_deco.setToolTip("Show the theme's title bars / footers")
        self.act_deco.toggled.connect(self._toggle_decorations)
        m_theme.addAction(self.act_deco)

        m_edit.addSeparator()
        m_pres = m_edit.addMenu("&Presentation")
        m_pres.addAction("Title…", self._set_deck_title)
        m_pres.addAction("Author…", self._set_deck_author)
        self.act_nav = m_pres.addAction("Navigation Symbols")
        self.act_nav.setToolTip(
            "Show beamer's small grey navigation icons (previous / next "
            "slide, section, search) at the bottom-right of every page of "
            "the PDF. PowerPoint has none, so they are off by default.")
        self.act_nav.setCheckable(True)
        self.act_nav.setChecked(self.deck.nav_symbols)
        self.act_nav.toggled.connect(self._set_nav_symbols)

        m_pres.addAction("Header && Footer…", self._header_footer_dialog)
        m_pgnum = m_pres.addMenu("Slide numbers")
        self._pgnum_group = QActionGroup(self)
        self._pgnum_actions = {}
        for mode, label in (("none", "Off"),
                            ("number", "Slide number"),
                            ("of_total", "Slide number / total")):
            a = m_pgnum.addAction(label)
            a.setCheckable(True)
            a.triggered.connect(lambda _=False, m=mode: self._set_page_number(m))
            self._pgnum_group.addAction(a)
            self._pgnum_actions[mode] = a
        # Theme + decorations live on the toolbar (see _build_toolbar).

        m_slide = mb.addMenu("&Slide")
        m_slide.addAction("Add blank slide", self._add_slide)
        self._fill_new_slide_menu(m_slide.addMenu("Add slide with layout"))
        m_slide.addAction("Delete slide", self._del_slide)
        m_slide.addAction("Hide / show slide",
                          lambda: self._toggle_hidden(self.current))
        m_slide.addSeparator()
        m_slide.addAction("Move slide up",
                          lambda: self._move_slide(-1)).setShortcut(
                              "Ctrl+Shift+Up")
        m_slide.addAction("Move slide down",
                          lambda: self._move_slide(1)).setShortcut(
                              "Ctrl+Shift+Down")
        m_slide.addSeparator()
        m_slide.addAction("Frame title…", self._set_frame_title)
        m_slide.addAction("Background colour…", self._pick_slide_bg)
        m_slide.addAction("Clear background", self._clear_slide_bg)

        m_insert = mb.addMenu("&Insert")
        m_insert.addAction("Text box", self._add_text)
        m_insert.addAction("Picture", self._add_picture)
        m_insert.addAction("Video…", self._add_video)
        # The same three entries, icons and shortcuts as KherveTeX.
        self.act_equation_builder = QAction(
            icons.equation_builder(), "&Equation builder...", self,
            shortcut="Ctrl+Shift+E", triggered=self._add_equation)
        self.act_chemistry = QAction(
            icons.chemistry(), "C&hemical reaction...", self,
            shortcut="Ctrl+Shift+R", triggered=self._add_chemistry)
        self.act_chemfig = QAction(
            icons.chemfig_structure(), "Chemical &structure...", self,
            shortcut="Ctrl+Shift+T",
            triggered=lambda: self._add_chem_structure())
        self.act_flowchart = QAction(
            icons.flowchart_builder(), "&Flowchart builder...", self,
            shortcut="Ctrl+Shift+F", triggered=lambda: self._add_flowchart())
        for a in (self.act_equation_builder, self.act_chemistry,
                  self.act_chemfig, self.act_flowchart):
            a.setToolTip(a.text().replace("&", "").rstrip(".") + " ("
                         + a.shortcut().toString() + ")")
        self._themed_icons += [
            (self.act_equation_builder, icons.equation_builder),
            (self.act_chemistry, icons.chemistry),
            (self.act_chemfig, icons.chemfig_structure),
            (self.act_flowchart, icons.flowchart_builder)]
        m_insert.addAction(self.act_equation_builder)
        m_insert.addAction(self.act_chemistry)
        m_insert.addAction(self.act_chemfig)
        m_insert.addAction(self.act_flowchart)
        m_insert.addAction("Drawing…", self._add_drawing)
        m_insert.addSeparator()
        m_insert.addAction("Header && Footer…", self._header_footer_dialog)

        m_insert.addSeparator()
        m_shapes = m_insert.addMenu("S&hapes")
        self._m_shapes = m_shapes
        # PowerPoint's gallery: every shape as a drawing, no text.
        from PySide6.QtWidgets import QWidgetAction
        from .shape_gallery import ShapeGallery
        gal_act = QWidgetAction(m_shapes)
        self._shape_gallery = ShapeGallery()
        gal_act.setDefaultWidget(self._shape_gallery)
        m_shapes.addAction(gal_act)

        def _gallery_pick(key, menu=m_shapes):
            menu.close()
            self._insert_gallery_shape(key)
        self._shape_gallery.picked.connect(_gallery_pick)

        m_table = m_insert.addMenu("&Table")
        self._m_table = m_table
        m_table.addAction("Insert table…", self._insert_table_picker)
        m_table.addAction("Table design…", self._table_design_dialog)
        m_table.addSeparator()
        m_table.addAction("Add row", lambda: self._table_op("add_row"))
        m_table.addAction("Add column", lambda: self._table_op("add_col"))
        m_table.addAction("Delete row", lambda: self._table_op("del_row"))
        m_table.addAction("Delete column", lambda: self._table_op("del_col"))
        m_table.addSeparator()
        m_table.addAction("Toggle header row", lambda: self._table_op("header"))
        m_table.addAction("Caption…", lambda: self._table_op("caption"))
        m_table.addSeparator()
        m_table.addAction("Table properties…", self._table_props_dialog)

        m_tpl = QMenu("Te&mplates", self)
        m_file.insertMenu(self._file_tpl_anchor, m_tpl)
        self._m_tpl_new = m_tpl.addMenu("New presentation from template")
        self._m_tpl_new.aboutToShow.connect(self._populate_templates_menu)
        m_ex = QMenu("&Example presentations", self)
        m_file.insertMenu(self._file_tpl_anchor, m_ex)
        m_ex.setToolTipsVisible(True)
        from .examples import EXAMPLES
        for name, desc, _f in EXAMPLES:
            # "&" marks a keyboard accelerator in menus; "&&" is a literal &.
            a = m_ex.addAction(name.replace("&", "&&"),
                               lambda n=name: self.open_example(n))
            a.setToolTip(desc)
            a.setStatusTip(desc)
        m_tpl.addSeparator()
        m_tpl.addAction("Save current presentation as template…", self._save_as_template)
        m_tpl.addAction("Rename template…", self._rename_template)
        m_tpl.addAction("Delete template…", self._delete_template)

        # Git — per-presentation version control with cloud backup. Every
        # save auto-commits and (if a remote is set) pushes; the actions
        # below add snapshots-with-a-message, history browsing and remotes.
        # Compiler — the tectonic LaTeX engine behind the PDF: its state,
        # and the offline package bundle, in one obvious place.
        m_comp = mb.addMenu("C&ompiler")
        m_comp.addAction("Compile to PDF", self._compile)
        m_comp.addSeparator()
        m_comp.addAction("Compiler status…", self.show_compiler_status)
        self.act_download_bundle = m_comp.addAction(
            "Download offline bundle…", self._download_packages)
        m_comp.addAction("Open the package cache folder",
                         self._open_tectonic_cache)
        m_comp.aboutToShow.connect(self._update_bundle_action_label)

        m_git = mb.addMenu("&Git")
        self.act_commit_now = QAction(
            icons.commit(), "&Save snapshot and upload", self,
            statusTip="Save your work, create a version snapshot, and "
                      "upload it to the cloud (GitHub, GitLab, etc.)",
            triggered=self._commit_and_maybe_push)
        self.act_pull = QAction(
            "&Download latest from cloud", self,
            statusTip="Download the newest version of this presentation "
                      "from the cloud (e.g. if a collaborator made changes)",
            triggered=self._pull_from_remote)
        self.act_history = QAction(
            icons.history(), "View &version history…", self,
            statusTip="Browse every saved snapshot of this presentation "
                      "and see what changed each time",
            triggered=self._show_history)
        self.act_branches = QAction(
            icons.branch(), "&Branches…", self,
            statusTip="View, create, switch or delete branches",
            triggered=self._show_branches)
        self.act_configure_remotes = QAction(
            "Connect to &GitHub / GitLab…", self,
            statusTip="Set up a cloud link so your presentation is backed "
                      "up online and can be shared with others",
            triggered=self._configure_remotes)
        m_git.addAction(self.act_commit_now)
        m_git.addAction(self.act_pull)
        m_git.addSeparator()
        m_git.addAction(self.act_history)
        m_git.addAction(self.act_branches)
        m_git.addSeparator()
        m_git.addAction(self.act_configure_remotes)

        m_ai = mb.addMenu("&AI")
        m_ai.addAction("Connect to &Claude…", self._show_mcp_dialog)

        m_show = mb.addMenu("Sli&deshow")
        self._show_menu = m_show
        for label, mode, cur, key in (
                ("From the &beginning", "full", False, "F5"),
                ("From the &current slide", "full", True, "Shift+F5"),
                ("&Presenter view", "presenter", True, "Alt+F5"),
                ("Current + &next slide (two screens)", "next", True, ""),
                ("In a &window", "window", True, "")):
            a = m_show.addAction(
                label, lambda m=mode, c=cur: self.start_slideshow(m, c))
            if key:
                a.setShortcut(key)
        m_show.addAction("&Automatic slideshow…", self._auto_slideshow)
        m_show.addSeparator()
        mb.insertMenu(m_git.menuAction(), m_show)
        self._m_show_screen = m_show.addMenu("Show the slides on")
        self._m_show_screen.aboutToShow.connect(self._fill_screen_menu)
        self._show_screen_name = ""        # "" = automatic
        self._slideshow = None

        m_help = mb.addMenu("&Help")
        m_help.addAction("&User Guide", self.toggle_user_guide).setShortcut(
            "F1")
        m_help.addAction("&Welcome page…", self.show_welcome)
        m_help.addSeparator()
        from .updater import Updater
        self.updater = Updater(self)
        self.updater.add_menu_actions(m_help)
        m_help.addSeparator()
        m_help.addAction("&About kSlide", self._about)

    # ---------------- toolbars ----------------
    def _build_toolbar(self):
        # Row 1 — document actions: file, history, build, zoom, theme.
        tb = QToolBar("Main"); tb.setMovable(False); self.addToolBar(tb)
        self._classic_bars = [tb]
        self._classic_holders: dict = {}   # shared widget -> its holder
        tb.setIconSize(QSize(24, 24))

        self._tips: list = []      # (action / widget, tooltips key)

        def act(factory, text, slot, key=None):
            a = QAction(factory(), text, self); a.setToolTip(text)
            a.triggered.connect(slot); tb.addAction(a)
            self._themed_icons.append((a, factory))
            if key:
                self._tips.append((a, key))
            return a

        act(icons.file_new, "New", self._new_deck, "new")
        act(icons.file_open, "Open", self._open_deck, "open")
        act(icons.file_save, "Save", self._save_deck, "save")
        tb.addSeparator()
        tb.addAction(self.act_undo)
        tb.addAction(self.act_redo)
        tb.addSeparator()
        act(icons.templates_icon, "Templates", self._templates_menu,
            "templates")
        act(icons.export_pdf, "Export PDF", self._export_pdf, "export_pdf")
        tb.addSeparator()
        act(icons.zoom_out, "Zoom out", lambda: self.view.zoom_by(1 / 1.25),
            "zoom_out")
        act(icons.fit_width, "Fit slide to window",
            lambda: self.view.fit_to_window(), "fit")
        act(icons.zoom_in, "Zoom in", lambda: self.view.zoom_by(1.25),
            "zoom_in")
        tb.addSeparator()
        # Per-box beamer placement (the whole theme lives in the Slide Theme
        # menu now). Sets the selected box's locked property.
        tb.addWidget(QLabel(" Box "))
        self.type_combo = QComboBox()
        # data = box-type key. Selecting one changes the selected box's type
        # in place; switching to Image/Table keeps the box geometry but
        # replaces the content. Locking lives on the corner badge / right-click.
        for label, kind in (("Text", "text"),
                            ("Block", "block"),
                            ("Alert block", "alertblock"),
                            ("Example block", "exampleblock"),
                            ("Theorem", "theorem"),
                            ("Definition", "definition"),
                            ("Corollary", "corollary"),
                            ("Lemma", "lemma"),
                            ("Example (thm)", "example"),
                            ("Proof", "proof"),
                            ("Fact", "fact"),
                            ("Equation", "equation"),
                            ("Image", "image"),
                            ("Table", "table")):
            self.type_combo.addItem(label, kind)
        self.type_combo.setToolTip(
            "What this box is. Switching to Image or Table keeps the box's "
            "position and size but replaces its content. Lock / unlock with "
            "the corner badge or the right-click menu.")
        self.type_combo.currentIndexChanged.connect(self._on_type_combo)
        self.type_combo.setEnabled(False)   # until a box is selected
        tb.addWidget(self._holder(self.type_combo))

        # Formatting controls continue on the same single horizontal bar.
        tb.addSeparator()
        ftb = tb
        self._fmt_tb = ftb

        ftb.addWidget(QLabel(" Font "))
        from .font_box import FontBox
        self.fmt_family = FontBox()
        self.fmt_family.setToolTip("Font of the selected text box or table")
        self.fmt_family.currentIndexChanged.connect(self._set_font_family)
        ftb.addWidget(self._holder(self.fmt_family))
        self.fmt_font = QSpinBox(); self.fmt_font.setRange(6, 160)
        self.fmt_font.setToolTip("Font size (pt)")
        self.fmt_font.valueChanged.connect(self._apply_text_format)
        ftb.addWidget(self._holder(self.fmt_font))

        self.act_bold = QAction(icons.bold(), "Bold", self, checkable=True)
        self.act_bold.setToolTip("Bold — the selection while editing, "
                                 "else the whole box")
        self.act_bold.triggered.connect(self._on_bold)
        self.act_italic = QAction(icons.italic(), "Italic", self, checkable=True)
        self.act_italic.setToolTip("Italic — the selection while editing, "
                                   "else the whole box")
        self.act_italic.triggered.connect(self._on_italic)
        self.act_super = QAction(icons.superscript(), "Superscript", self)
        self.act_super.setToolTip("Superscript (x²) — the selection while "
                                  "editing, else the whole box")
        self.act_super.triggered.connect(self._on_super)
        self.act_sub = QAction(icons.subscript(), "Subscript", self)
        self.act_sub.setToolTip("Subscript (x₂) — the selection while "
                                "editing, else the whole box")
        self.act_sub.triggered.connect(self._on_sub)
        ftb.addAction(self.act_bold); ftb.addAction(self.act_italic)
        ftb.addAction(self.act_super); ftb.addAction(self.act_sub)
        # NoFocus so clicking them mid-edit doesn't blur (and commit) the
        # in-place editor — they then format just the selected run.
        for a in (self.act_bold, self.act_italic, self.act_super, self.act_sub):
            btn = ftb.widgetForAction(a)
            if btn is not None:
                btn.setFocusPolicy(Qt.NoFocus)
        self._themed_icons += [(self.act_bold, icons.bold),
                               (self.act_italic, icons.italic),
                               (self.act_super, icons.superscript),
                               (self.act_sub, icons.subscript)]
        ftb.addSeparator()

        self._align_group = QActionGroup(self)
        self._align_actions = {}
        for key, factory, tip in (("left", icons.align_left, "Align left"),
                                  ("center", icons.align_center, "Centre"),
                                  ("right", icons.align_right, "Align right"),
                                  ("justify", icons.align_justify, "Justify")):
            a = QAction(factory(), tip, self, checkable=True)
            a.triggered.connect(lambda _=False, k=key: self._set_align(k))
            self._align_group.addAction(a); ftb.addAction(a)
            self._align_actions[key] = a
            self._themed_icons.append((a, factory))
        ftb.addSeparator()

        tc_factory = icons.font_color
        fill_factory = icons.shape_fill
        self.act_textcolor = QAction(tc_factory(), "Font Color", self)
        self.act_textcolor.triggered.connect(lambda: self._pick_obj_color("color"))
        self.act_fill = QAction(fill_factory(), "Shape Fill", self)
        self.act_fill.triggered.connect(lambda: self._pick_obj_color("fill"))
        ftb.addAction(self.act_textcolor); ftb.addAction(self.act_fill)
        self._themed_icons += [(self.act_textcolor, tc_factory),
                               (self.act_fill, fill_factory)]
        ftb.addSeparator()

        a_bul = ftb.addAction(icons.bullet_list(), "Insert bullet list",
                              self._insert_bullets)
        a_num = ftb.addAction(icons.numbered_list(), "Insert numbered list",
                              self._insert_numbered)
        self._tips += [(a_bul, "bullets"), (a_num, "numbered")]
        self._themed_icons += [(a_bul, icons.bullet_list),
                               (a_num, icons.numbered_list)]
        ftb.addSeparator()

        self.act_pic = QAction(icons.image_box(), "Replace image…", self)
        self.act_pic.triggered.connect(self._pick_image)
        ftb.addAction(self.act_pic)
        self._themed_icons.append((self.act_pic, icons.image_box))

        # Compile controls pushed to the far right (as in KherveDOC/KherveTeX):
        # a Skip-images toggle, an Auto toggle, and a green Refresh button.
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        tb.addWidget(spacer)
        tb.addAction(self.act_pdf_side)
        tb.addSeparator()
        self.act_skip_img = QAction(icons.compile_no_images(),
                                    "Skip images", self)
        self.act_skip_img.setCheckable(True)
        self.act_skip_img.setToolTip("Skip images for faster compiles — draws "
                                     "placeholders instead of loading pictures")
        self.act_skip_img.setChecked(self._skip_images)
        self.act_skip_img.toggled.connect(self._toggle_skip_images)
        tb.addAction(self.act_skip_img)
        self._themed_icons.append((self.act_skip_img, icons.compile_no_images))
        # Force compile — a play button that always compiles now.
        self.act_force = QAction(icons.compile_pdf(), "Compile PDF", self)
        self.act_force.setToolTip("Compile PDF now (Ctrl+R)")
        self.act_force.triggered.connect(self._compile)
        tb.addAction(self.act_force)
        self._themed_icons.append((self.act_force, icons.compile_pdf))
        # Auto-compile toggle — the circular-refresh icon is active (green)
        # when on and struck-through when off; no separate "Auto" checkbox.
        self.act_auto = QAction(self._auto_icon(), "Auto-compile", self)
        self.act_auto.setCheckable(True)
        self.act_auto.setChecked(self._auto_compile)
        self.act_auto.setToolTip("Auto-compile shortly after each change "
                                 "(click to turn on / off)")
        self.act_auto.toggled.connect(self._toggle_auto_compile)
        tb.addAction(self.act_auto)
        self._themed_icons.append((self.act_auto, self._auto_icon))

        self._enable_format(False)

    def _build_slide_toolbar(self):
        """Vertical toolbar on the left edge: slide management, object
        insertion and z-order — everything that adds or arranges content."""
        tb = QToolBar("Insert & arrange")
        tb.setIconSize(QSize(24, 24))
        tb.setMovable(False)
        self.addToolBar(Qt.LeftToolBarArea, tb)
        self._classic_bars.append(tb)

        def vact(factory, text, slot, key=None):
            a = tb.addAction(factory(), text, slot)
            self._themed_icons.append((a, factory))
            if key:
                self._tips.append((a, key))
            return a

        # Navigation — jump between slides and show/hide the navigator panel.
        vact(icons.prev_slide, "Previous slide", self._prev_slide,
             "prev_slide")
        vact(icons.next_slide, "Next slide", self._next_slide, "next_slide")
        tb.addAction(self.act_show_nav)
        tb.addSeparator()

        # Slides — the add button has a dropdown of layouts (click = blank).
        add_btn = QToolButton()
        add_btn.setIcon(icons.slide_add())
        add_btn.setToolTip("Add slide (click for blank, ▾ to pick a layout)")
        add_btn.setPopupMode(QToolButton.MenuButtonPopup)
        add_btn.clicked.connect(self._add_slide)
        add_btn.setMenu(self._fill_new_slide_menu(QMenu(add_btn)))
        tb.addWidget(add_btn)
        self._themed_icons.append((add_btn, icons.slide_add))
        self._tips.append((add_btn, "add_slide"))
        vact(icons.slide_remove, "Remove active slide", self._del_slide,
             "remove_slide")
        tb.addSeparator()
        # Insert objects (moved here from the horizontal toolbar)
        vact(icons.text_box, "Add text box", self._add_text, "text_box")
        vact(icons.image_box, "Add image", self._add_picture, "picture")
        vact(icons.video_box, "Add video", self._add_video, "video")
        vact(icons.table, "Add table", self._add_table, "table")
        tb.addAction(self.act_equation_builder)
        tb.addAction(self.act_chemistry)
        tb.addAction(self.act_chemfig)
        tb.addAction(self.act_flowchart)
        vact(icons.symbol, "Insert symbol…", self._insert_symbol, "symbol")
        vact(icons.drawing, "Add drawing", self._add_drawing, "drawing")
        vact(icons.line_tool, "Add line", self._add_line, "line")
        vact(icons.arrow_tool, "Add arrow", self._add_arrow, "arrow")
        vact(icons.rect_tool, "Add rectangle", self._add_rect, "rect")
        vact(icons.ellipse_tool, "Add circle / ellipse", self._add_ellipse,
             "ellipse")
        tb.addSeparator()
        # Z-order
        vact(icons.raise_box, "Raise object", lambda: self._zorder("raise"),
             "raise")
        vact(icons.lower_box, "Lower object", lambda: self._zorder("lower"),
             "lower")
        vact(icons.to_front, "Bring to front", lambda: self._zorder("front"),
             "front")
        vact(icons.to_back, "Send to back", lambda: self._zorder("back"),
             "back")
        tb.addSeparator()
        vact(icons.delete_box, "Delete object", self._delete_selected,
             "delete")
        self._apply_tooltips()

    # ---------------- ribbon ----------------

    def _holder(self, w: QWidget) -> QWidget:
        """A box for a widget the toolbars and the ribbon share, so the
        widget can move between them without being destroyed."""
        box = QWidget()
        lay = QHBoxLayout(box)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(w)
        self._classic_holders[w] = box
        return box

    def _shared_widgets(self):
        return (self.type_combo, self.fmt_family, self.fmt_font)

    def _apply_toolbar_style(self, style: str) -> None:
        """Swap between the PowerPoint ribbon and the classic toolbars."""
        style = "classic" if style == "classic" else "powerpoint"
        if self._ribbon_bar is not None:
            for w in self._shared_widgets():
                self._classic_holders[w].layout().addWidget(w)
                w.show()
            self.removeToolBar(self._ribbon_bar)
            self._ribbon_bar.deleteLater()
            self._ribbon_bar = None
            self._ribbon = None
            self._title_bar = None
        self._toolbar_style = style
        for bar in self._classic_bars:
            bar.setVisible(style == "classic")
        # As KherveTeX: in the ribbon the Visual / Code / Console choice is
        # View > Views, so the tab bar above the slide goes.
        self.left_tabs.tabBar().setVisible(style == "classic")
        self.left_tabs.setDocumentMode(style != "classic")
        from .title_bar import merge_into_title_bar, unmerge_title_bar
        if style == "powerpoint":
            self._build_ribbon()
            # As KherveSheet: on macOS the coloured band IS the title bar
            # (beside the window buttons), not a second bar under it.
            merge_into_title_bar(self, self._dark)
        else:
            unmerge_title_bar(self)
        QSettings("kherveDOC", "KherveSlide").setValue("toolbar_style", style)
        self.act_style_ribbon.setChecked(style == "powerpoint")
        self.act_style_classic.setChecked(style == "classic")
        self._sync_ribbon_context()

    def _rb_act(self, factory, text, slot, *, checkable=False):
        """A ribbon-only action (the menu bar has its own entry)."""
        icon = factory() if callable(factory) else icons._glyph_icon(factory)
        a = QAction(icon, text, self)
        a.setToolTip(text.replace("&&", "&"))
        a.setCheckable(checkable)
        a.triggered.connect(slot)
        if callable(factory):
            self._themed_icons.append((a, factory))
        return a

    def _build_ribbon(self) -> None:
        """PowerPoint's tabs and groups, in PowerPoint's order, plus
        KherveTeX's Compile and History tabs for the LaTeX side; the
        Visual / Code / Console choice and the PDF panel live in View, as
        in KherveTeX."""
        from .ribbon import Ribbon, menu_action
        rb = Ribbon()
        rb.apply_accent("#ED6C47" if self._dark else "#C43E1C")
        A = self._rb_act
        new = A(icons.file_new, "New", self._new_deck)
        opn = A(icons.file_open, "Open", self._open_deck)
        save = A(icons.file_save, "Save", self._save_deck)
        prt = A(icons.export_pdf, "Print", self._print)
        help_ = A(icons.help_icon, "User Guide", self.toggle_user_guide)
        # As KherveTeX: Quick Access at the left, Compile PDF / Auto / ?
        # as small icons at the right.
        # Save / Undo / Redo are in PowerPoint's title bar above; the right
        # of the tab row holds KherveTeX's small icons: Visual, Code,
        # Console (the compiler), Compile PDF, Auto-compile and ?.
        # kTeX's ? ▾ (user guide, shortcuts, welcome page, updates, about)
        # and the Settings gear end the row.
        hm = QMenu(self)
        hm.addAction(icons.help_icon(), "User guide",
                     self.toggle_user_guide).setShortcut("F1")
        hm.addAction(icons.keyboard_icon(), "Keyboard shortcuts",
                     self._show_shortcuts)
        hm.addAction(icons.welcome_icon(), "Welcome page…",
                     self.show_welcome)
        hm.addSeparator()
        if getattr(self, "updater", None) is not None:
            hm.addAction(icons.update_icon(), "Check for updates",
                         self.updater.check_now)
        hm.addAction(icons.about_icon(), "About kSlide", self._about)
        help_menu = menu_action(icons.help_icon(), "Help", hm, self)
        help_menu.setToolTip("Help: user guide, shortcuts, welcome page, "
                             "updates, about")
        gear = A(icons.settings_icon, "Settings", self._show_settings)
        gear.setToolTip("Settings: kSlide's preferences — how you work, "
                        "view, spelling, save, Overleaf, your name, updates")
        rb.set_corner([self.act_page_visual, self.act_page_code,
                       self.act_page_console, None, self.act_force,
                       self.act_auto, None, help_menu, gear],
                      Qt.TopRightCorner)

        def box(w):
            h = QWidget()
            lay = QHBoxLayout(h)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.addWidget(w)
            w.show()
            return h

        def zorder_menu():
            m = QMenu(self)
            m.addAction(icons.to_front(), "Bring to Front",
                        lambda: self._zorder("front"))
            m.addAction(icons.raise_box(), "Bring Forward",
                        lambda: self._zorder("raise"))
            m.addAction(icons.lower_box(), "Send Backward",
                        lambda: self._zorder("lower"))
            m.addAction(icons.to_back(), "Send to Back",
                        lambda: self._zorder("back"))
            m.addSeparator()
            m.addMenu(self._align_menu())
            m.addSeparator()
            m.addAction("Group", self._group_selected)
            m.addAction("Ungroup", self._ungroup_selected)
            return m

        new_slide = A(icons.slide_add, "New Slide", self._add_slide)
        new_slide.setProperty(
            "ribbon_menu", self._fill_new_slide_menu(QMenu(self)))
        layout_btn = menu_action(
            icons.slide_layout(), "Layout",
            self._fill_layout_menu(
                QMenu(self), lambda n: self._apply_layout(self.current, n)),
            self)
        paste = A(icons.paste, "Paste", self._paste)
        picture = A(icons.image_box, "Picture", self._add_picture)
        text_box = A(icons.text_box, "Text Box", self._add_text)
        bullets = A(icons.bullet_list, "Bullets", self._insert_bullets)
        numbered = A(icons.numbered_list, "Numbering", self._insert_numbered)
        delete = A(icons.delete_box, "Delete", self._delete_selected)
        hide_slide = A(icons.slide_remove, "Hide Slide",
                       lambda: self._toggle_hidden(self.current))
        headfoot = A(icons.header_footer, "Header && Footer",
                     self._header_footer_dialog)

        # ---- Home (PowerPoint's groups and buttons, in its order) ----
        from .ppt_colors import color_menu
        self._last_highlight = "#FFFF00"
        self.act_painter = A(icons.format_painter, "Format Painter",
                             self._format_painter, checkable=True)
        grow = A(icons.font_grow, "Increase Font Size",
                 lambda: self._font_step(True))
        shrink = A(icons.font_shrink, "Decrease Font Size",
                   lambda: self._font_step(False))
        clear_fmt = A(icons.clear_format, "Clear All Formatting",
                      self._clear_formatting)
        self.act_underline = A(icons.underline, "Underline",
                               lambda: self._toggle_box_cmd("uline",
                                                            "Underline"))
        self.act_strike = A(icons.strike, "Strikethrough",
                            lambda: self._toggle_box_cmd("sout",
                                                         "Strikethrough"))
        spacing = menu_action(icons.char_spacing(), "Character Spacing",
                              self._choice_menu("char_spacing", (
                                  ("Very Tight", -1.5), ("Tight", -0.75),
                                  ("Normal", 0.0), ("Loose", 1.5),
                                  ("Very Loose", 3.0)),
                                  "Character Spacing"), self)
        case_menu = QMenu(self)
        for label, mode in (("Sentence case.", "sentence"),
                            ("lowercase", "lower"), ("UPPERCASE", "upper"),
                            ("Capitalize Each Word", "title"),
                            ("tOGGLE cASE", "toggle")):
            case_menu.addAction(label, lambda m=mode: self._change_case(m))
        case = menu_action(icons.change_case(), "Change Case", case_menu, self)
        highlight = A(icons.highlight, "Text Highlight Color",
                      lambda: self._highlight(self._last_highlight))
        highlight.setProperty("ribbon_menu", color_menu(
            self, self._highlight, no_color="No Color"))
        self.act_textcolor.setProperty("ribbon_menu", color_menu(
            self, lambda c: self._set_obj_color("color", c),
            automatic="Automatic"))
        self.act_fill.setProperty("ribbon_menu", color_menu(
            self, self._set_shape_fill, no_color="No Fill"))
        outline = A(icons.shape_outline, "Shape Outline",
                    lambda: self._color_menu_at("border_color"))
        out_menu = color_menu(self, self._set_outline, no_color="No Outline")
        self._add_line_menus(out_menu)
        outline.setProperty("ribbon_menu", out_menu)
        indent_less = A(icons.indent_less, "Decrease List Level",
                        lambda: self._indent(-1))
        indent_more = A(icons.indent_more, "Increase List Level",
                        lambda: self._indent(1))
        line_sp = menu_action(icons.line_spacing(), "Line Spacing",
                              self._choice_menu("line_spacing", (
                                  ("1.0", 1.0), ("1.5", 1.5), ("2.0", 2.0),
                                  ("2.5", 2.5), ("3.0", 3.0)),
                                  "Line Spacing"), self)
        cols = menu_action(icons.text_columns(), "Columns",
                           self._choice_menu("columns", (
                               ("One Column", 1), ("Two Columns", 2),
                               ("Three Columns", 3)), "Columns"), self)
        tdir = menu_action(icons.text_direction(), "Text Direction",
                           self._choice_menu("text_dir", (
                               ("Horizontal", "horz"),
                               ("Rotate all text 90°", "rot90"),
                               ("Rotate all text 270°", "rot270")),
                               "Text Direction"), self)
        valign = menu_action(icons.align_text(), "Align Text",
                             self._choice_menu("valign", (
                                 ("Top", "top"), ("Middle", "middle"),
                                 ("Bottom", "bottom")), "Align Text"), self)
        smart = menu_action(icons.smartart(), "Convert to SmartArt",
                            self._smartart_menu(), self)
        reset = A(icons.slide_reset, "Reset", self._reset_slide)
        self.act_latex_layout = A(icons.latex_layout, "LaTeX Layout",
                                  self._set_latex_layout, checkable=True)
        self.act_latex_layout.setToolTip(
            "LaTeX lays this slide out: the Title box becomes the frame "
            "title, content boxes flow (side by side = columns). Off: every "
            "box stays where you put it")
        quick = menu_action(icons.quick_styles(), "Quick Styles",
                            self._quick_styles_menu(), self)
        shapes_btn = menu_action(icons.shapes_icon(), "Shapes",
                                 self._m_shapes, self)
        arrange_btn = menu_action(icons.arrange_icon(), "Arrange",
                                  zorder_menu(), self)
        for a, f in ((self.act_textcolor, icons.font_color),
                     (self.act_fill, icons.shape_fill)):
            self._themed_icons.append((a, f))

        home = rb.add_tab("Home")
        home.add_group("Clipboard", large=[paste], rows=[
            [A(icons.cut, "Cut", self._cut_selected)],
            [A(icons.copy, "Copy", self._copy_selected)],
            [self.act_painter]], text=True)
        home.add_group("Slides", large=[new_slide], rows=[
            [layout_btn], [reset], [self.act_latex_layout]], text=True)
        home.add_group("Font", rows=[
            [box(self.fmt_family), box(self.fmt_font), grow, shrink,
             clear_fmt],
            [self.act_bold, self.act_italic, self.act_underline,
             self.act_strike, self.act_super, self.act_sub, spacing, case,
             highlight, self.act_textcolor]])
        home.add_group("Paragraph", rows=[
            [bullets, numbered, indent_less, indent_more, line_sp, cols],
            [*self._align_actions.values(), tdir, valign, smart]])
        home.add_group("Drawing", large=[picture, shapes_btn, text_box,
                                         arrange_btn, quick],
                       rows=[[self.act_fill], [outline]], text=True)
        home.add_group("Editing", rows=[
            [A(icons.find_icon, "Find", self._show_find)],
            [A(icons.duplicate, "Duplicate", self._duplicate_selected)],
            [delete]], text=True)

        # ---- Insert ----
        ins = rb.add_tab("Insert")
        ins.add_group("Slides", large=[new_slide])
        ins.add_group("Tables", large=[
            A(icons.table, "Table", self._insert_table_picker)])
        ins.add_group("Images", large=[picture])
        # kTeX's element groups (Boxes, Illustrations with Diagrams and
        # Charts, Elements), then kTeX's Math, Science and Office tabs.
        self._ktex = None
        try:
            from .ktex_ribbon import KtexRibbon
            from . import ktex_elements
            if ktex_elements.available():
                self._ktex = KtexRibbon(self)
        except Exception:       # noqa: BLE001 — no QtQml: no elements
            self._ktex = None
        if self._ktex is not None:
            self._ktex.insert_groups(ins, own_illustrations=[
                shapes_btn, self.act_flowchart],
                own_boxes=[self._box_insert_action()])
        else:
            ins.add_group("Illustrations", large=[shapes_btn,
                                                  self.act_flowchart])
        ins.add_group("Text", large=[
            text_box, headfoot,
            A(icons.date_time, "Date && Time", self._header_footer_dialog),
            A(icons.slide_number, "Slide Number",
              self._header_footer_dialog)])
        ins.add_group("Symbols", large=[
            self.act_equation_builder,
            A(icons.symbol, "Symbol", self._insert_symbol)])
        ins.add_group("Media", large=[
            A(icons.video_box, "Video", self._add_video)])
        if self._ktex is None:
            ins.add_group("Science", large=[self.act_chemistry],
                          rows=[[self.act_chemfig]], text=True)

        if self._ktex is not None:
            for name in ("Math", "Science", "Office"):
                self._ktex.add_tab(rb, name)

        # ---- Draw ----
        drw = rb.add_tab("Draw")
        drw.add_group("Drawing Tools", large=[
            A(icons.drawing, "Draw", self._add_drawing)],
            rows=[[A(icons.line_tool, "Line", self._add_line)],
                  [A(icons.arrow_tool, "Arrow", self._add_arrow)]], text=True)
        drw.add_group("Draw on the Slide", large=[
            A(icons.scribble_tool, "Scribble",
              lambda: self._start_drawing("scribble")),
            A(icons.freeform_tool, "Freeform",
              lambda: self._start_drawing("freeform"))])
        drw.add_group("Shapes", large=[shapes_btn, self.act_flowchart,
                                       text_box, picture])
        drw.add_group("Text", large=[
            A(icons.shape_text, "Edit Shape Text", self._edit_selected_shape_text)])
        drw.add_group("Shape Styles", large=[
            menu_action(icons.quick_styles(), "Quick Styles",
                        self._quick_styles_menu(), self),
            menu_action(icons.shape_band(), "Shape Band",
                        self._accent_menu(), self)],
            rows=[[self.act_fill], [outline]], text=True)
        drw.add_group("Arrange", large=[
            A(icons.group_objects, "Group", self._group_selected),
            A(icons.ungroup_objects, "Ungroup", self._ungroup_selected),
            menu_action(icons.arrange_icon(), "Arrange", zorder_menu(), self),
            menu_action(icons.align_objects("left"), "Align",
                        self._align_menu(), self),
            menu_action(icons.pic_rotate(), "Rotate", self._rotate_menu(),
                        self)],
            rows=[[A(icons.raise_box, "Bring Forward",
                     lambda: self._zorder("raise"))],
                  [A(icons.lower_box, "Send Backward",
                     lambda: self._zorder("lower"))]], text=True)

        # ---- Design ----
        des = rb.add_tab("Design")
        # As PowerPoint's gallery: the first themes as buttons, every
        # theme in More Themes ▾.
        more_themes = QMenu(self)
        for n in SLIDE_THEMES:
            more_themes.addAction(self._ptheme_actions[n])
        des.add_group("Themes", large=[
            self._ptheme_actions[n] for n in list(SLIDE_THEMES)[:8]] + [
            menu_action(icons.slide_theme(False), "More Themes",
                        more_themes, self)])
        des.add_group("Customise", large=[
            self._slide_size_action(),
            A(icons.format_background, "Format Background", self._pick_slide_bg)],
            rows=[[A(icons.clear_background, "Clear Background", self._clear_slide_bg)],
                  [A(icons.frame_title, "Frame Title", self._set_frame_title)],
                  [self._hide_master_action()]],
            text=True)
        # Three rows fit a ribbon group: the theme switches get their own.
        des.add_group("Show", rows=[[self.act_deco], [self.act_nav]],
                      text=True)

        # ---- Transitions (PowerPoint's, between Design and Slide Show) ----
        self._build_transitions_tab(rb, A)

        # ---- Slide Show ----
        show = rb.add_tab("Slide Show")
        show.add_group("Start Slide Show", large=[
            A(icons.slideshow, "Play from Start",
              lambda: self.start_slideshow("full", False)),
            A(icons.play, "Play from Current Slide",
              lambda: self.start_slideshow("full", True)),
            A(icons.view_master, "Presenter View",
              lambda: self.start_slideshow("presenter", True)),
            A(icons.pdf_side_panel, "In a Window",
              lambda: self.start_slideshow("window", True))])
        show.add_group("Set Up", large=[
            A(icons.refresh, "Rehearse Timings", self._auto_slideshow),
            hide_slide])
        show.add_group("Monitors", large=[
            menu_action(icons.pdf_side_panel(), "Monitor",
                        self._m_show_screen, self)])

        # ---- Review ----
        rev = rb.add_tab("Review")
        rev.add_group("Proofing", large=[
            A(icons.spell_check, "Spelling", self._check_spelling)],
            rows=[[self.act_spell]], text=True)

        # ---- KherveTeX's LaTeX tabs: Compile and History ----
        comp = rb.add_tab("Compile")
        comp.add_group("Compile", large=[self.act_force, self.act_auto])
        comp.add_group("Options", large=[self.act_skip_img])
        # As kTeX's Compile ribbon: the Overleaf group.
        ov = self.overleaf
        comp.add_group("Overleaf", large=[
            A(icons.overleaf_sync, "Sync with Overleaf", ov.sync)], rows=[
            [A(icons.overleaf_setup, "Set up Overleaf…", ov.setup)],
            [A(icons.overleaf_link, "Link to Overleaf project…", ov.link)],
            [A(icons.overleaf_open, "Open in Overleaf", ov.open)]],
            text=True)
        comp.add_group("Output", large=[
            A(icons.export_pdf, "Export PDF", self._export_pdf),
            A(icons.code, "Export LaTeX", self._export_tex),
            A(icons.slide_add, "Export PowerPoint", self._export_pptx),
            prt])
        # History (Git) sits in Compile, beside the compile buttons.
        comp.add_group("History", large=[self.act_commit_now,
                                          self.act_history,
                                          self.act_branches])

        # ---- View ----
        view = rb.add_tab("View")
        view.add_group("Views", large=[self.act_page_visual,
                                       self.act_page_code,
                                       self.act_page_console])
        view.add_group("Presentation Views", large=[
            A(icons.view_normal, "Normal",
              lambda: self.set_view_mode(VIEW_NORMAL)),
            A(icons.view_overview, "Slide Sorter",
              lambda: self.set_view_mode(VIEW_OVERVIEW))])
        view.add_group("Master Views", large=[
            A(icons.view_master, "Slide Master",
              lambda: self.set_view_mode(VIEW_MASTER))],
            rows=[[A(icons.copy, "Copy Master", self._copy_master)],
                  [A(icons.paste, "Paste Master", self._paste_master)],
                  [A(icons.slide_add, "Import Master from PowerPoint…",
                     self._import_master_pptx)]], text=True)
        view.add_group("PDF", large=[self.act_pdf_side, self.act_pdf_detach])
        view.add_group("Show", large=[self.act_notes],
                       rows=[[self.act_show_nav],
                             [menu_action(icons.grid(), "Grid",
                                          self._grid_menu(), self)],
                             [self.act_guides], [self.act_canvas_theme]],
                       text=True)
        view.add_group("Snap", rows=[[self.act_snap_grid],
                                     [self.act_snap_obj]], text=True)
        view.add_group("Zoom", large=[
            A(icons.fit_width, "Fit to Window",
              lambda: self.view.fit_to_window())], rows=[
            [A(icons.zoom_in, "Zoom In", lambda: self.view.zoom_by(1.25))],
            [A(icons.zoom_out, "Zoom Out",
               lambda: self.view.zoom_by(1 / 1.25))]], text=True)

        self._build_examples_tab(rb, A)
        # No Help tab: the ? menu at the ribbon's right holds the User
        # Guide, Welcome and About.

        # PowerPoint's contextual tabs: shown only while one is selected.
        sf = rb.add_contextual_tab("Shape Format", "shape")
        edit_shape = menu_action(icons.edit_points(), "Edit Shape",
                                 self._edit_shape_menu(), self)
        edit_shape.setToolTip("Edit Points: drag the corners of the shape's "
                              "outline one by one")
        merge_btn = menu_action(icons.merge_shapes(), "Merge Shapes",
                                self._merge_menu(), self)
        merge_btn.setToolTip("Join two or more selected shapes into one: "
                             "Union, Combine, Intersect, Subtract")
        sf.add_group("Insert Shapes", large=[shapes_btn, text_box,
                                             edit_shape, merge_btn])
        sf.add_group("Shape Styles", large=[quick, self.act_fill,
                                            self.act_textcolor],
                     rows=[[outline]], text=True)
        band = menu_action(icons.shape_band(), "Shape Band",
                           self._accent_menu(), self)
        band.setToolTip("A band of a second colour along one side of the "
                        "shape: top, bottom, left or right")
        rotate = menu_action(icons.pic_rotate(), "Rotate",
                             self._rotate_menu(), self)
        rotate.setToolTip("Turn the shape by 90° or flip it")
        # PowerPoint's outline settings, as big buttons: a line or an
        # arrow is mostly these.
        line_btns = [
            menu_action(icons.line_weight(), "Weight",
                        self._line_weight_menu(), self),
            menu_action(icons.line_dashes(), "Dashes",
                        self._line_dash_menu(), self),
            menu_action(icons.line_arrows(), "Arrows",
                        self._line_arrow_menu(), self),
            menu_action(icons.arrow_size(), "Arrow Size",
                        self._line_head_menu(), self),
            menu_action(icons.connector_elbow(), "Connector",
                        self._connector_menu(), self)]
        line_btns[0].setToolTip("How thick the line or outline is")
        line_btns[1].setToolTip("Solid, dashed or dotted")
        line_btns[2].setToolTip("Arrowheads at the start, the end or both "
                                "ends of a line")
        line_btns[3].setToolTip("How big the arrowheads are")
        line_btns[4].setToolTip("A straight line, or an elbow connector "
                                "that bends at right angles")
        sf.add_group("Line", large=line_btns)
        sf.add_group("Size", rows=self._size_rows("sf"), text=True)
        sf.add_group("Band", large=[band])
        # Everything the shape's Properties dialog sets, on the ribbon too.
        opts = [
            menu_action(icons.shape_fill("#156082"), "Gradient",
                        self._gradient_menu(), self),
            menu_action(icons.format_background(), "Corners",
                        self._corner_menu(), self),
            menu_action(icons.pic_transparency(), "Transparency",
                        self._transparency_menu(), self),
            A(icons.format_painter, "Format Shape",
              self._shape_props_dialog)]
        opts[0].setToolTip("Fade the fill into a second colour, top to "
                           "bottom or left to right")
        opts[1].setToolTip("Sharp or rounded corners")
        opts[2].setToolTip("How see-through the shape is")
        opts[3].setToolTip("Every setting of the shape in one window")
        sf.add_group("Shape Options", large=opts)
        align_btn = menu_action(icons.align_objects("left"), "Align",
                                self._align_menu(), self)
        align_btn.setToolTip("Line the selected objects up, or space them "
                             "evenly")
        sf.add_group("Arrange", large=[
            A(icons.to_front, "Bring Forward", lambda: self._zorder("raise")),
            A(icons.to_back, "Send Backward", lambda: self._zorder("lower")),
            arrange_btn, align_btn, rotate])
        pf = rb.add_contextual_tab("Picture Format", "picture")
        self._build_picture_tab(pf, A, arrange_btn)
        self._build_video_tabs(rb, A, arrange_btn)
        self._build_box_tab(rb, A)
        # The selected kTeX element's own tab (Timeline, Chart Design…).
        self._element_tab = None
        if self._ktex is not None:
            from .ktex_ribbon import ElementTab
            self._element_tab = ElementTab(self._ktex, rb)
        td = rb.add_contextual_tab("Table Design", "table")
        td.add_group("Table Style Options", large=[
            A(icons.table, "Header Row", lambda: self._table_op("header"))])
        td.add_group("Table Styles", large=[
            A(icons.theme_palette, "Table Styles",
              self._table_design_dialog)])
        tl = rb.add_contextual_tab("Layout", "table")
        tl.add_group("Rows & Columns", large=[
            A(icons.table_row_below, "Insert Below", lambda: self._table_op("add_row")),
            A(icons.table_col_right, "Insert Right", lambda: self._table_op("add_col"))])
        tl.add_group("Delete", large=[
            A(icons.table_delete_row, "Delete Rows", lambda: self._table_op("del_row")),
            A(icons.table_delete_col, "Delete Columns", lambda: self._table_op("del_col"))])
        tl.add_group("Table", large=[
            A(icons.caption, "Caption", lambda: self._table_op("caption")),
            A(icons.table, "Properties", self._table_props_dialog)])

        rev.add_group("Comments", large=[
            A(icons.comment_icon, "New Comment", self._new_comment),
            A(icons.delete_box, "Delete", self._delete_comment),
            A(icons.prev_slide, "Previous",
              lambda: self._goto_comment(-1)),
            A(icons.next_slide, "Next", lambda: self._goto_comment(1)),
            self.act_show_comments])

        # PowerPoint's coloured title bar above the ribbon.
        from .title_bar import TitleBar

        def tact(factory, text, slot):
            a = QAction(factory(), text, self)
            a.setToolTip(text)
            a.triggered.connect(slot)
            return a
        t_undo = tact(icons.title_undo, "Undo (Ctrl+Z)", self._undo)
        t_redo = tact(icons.title_redo, "Redo (Ctrl+Y)", self._redo)
        for src, dst in ((self.act_undo, t_undo), (self.act_redo, t_redo)):
            dst.setEnabled(src.isEnabled())
            src.changed.connect(
                lambda s_=src, d_=dst: d_.setEnabled(s_.isEnabled()))
        ov_menu = QMenu(self)
        ov_menu.aboutToShow.connect(
            lambda m=ov_menu: self.overleaf.settings_menu(m))
        more = QMenu(self)
        more.addAction(icons.file_new(), "New", self._new_deck)
        more.addAction(icons.file_open(), "Open…", self._open_deck)
        more.addAction("Save As…", self._save_deck_as)
        more.addSeparator()
        more.addAction("Print…", self._print)
        share = QMenu(self)
        share.addAction(icons.export_pdf(), "Send a PDF copy…",
                        self._export_pdf)
        share.addAction("Send a PowerPoint copy (.pptx)…", self._export_pptx)
        share.addAction(icons.code(), "Send the LaTeX source (.tex)…",
                        self._export_tex)
        share.addSeparator()
        share.addAction(icons.overleaf_sync(), "Sync with Overleaf",
                        self.overleaf.sync)
        share.addAction(icons.overleaf_send(), "Send to Overleaf…",
                        self.overleaf.send)
        share.addAction(icons.overleaf_get(), "Get changes from Overleaf…",
                        self.overleaf.get)
        share.addAction(icons.overleaf_zip(),
                        "Download for Overleaf (.zip)…",
                        self.overleaf.download_zip)
        share.addSeparator()
        share.addAction("Save and push to the Git remote",
                        self._share_push)
        share.addAction("Show in folder", self._open_file_location)
        tb = TitleBar({"home": tact(icons.title_home, "Home",
                                    self.show_welcome),
                       "save": tact(icons.title_save, "Save (Ctrl+S)",
                                    self._save_deck),
                       "export_pdf": tact(icons.title_pdf,
                                          "Export PDF…", self._export_pdf),
                       "export_zip": tact(
                           icons.title_zip,
                           "Export as .zip… — the .kslide (the "
                           "presentation, a JSON text file), its pictures, "
                           "the LaTeX and the PDF in one file to send",
                           self._export_zip),
                       "sync": tact(icons.title_sync,
                                    "Sync with Overleaf now",
                                    self.overleaf.sync),
                       "undo": t_undo, "redo": t_redo,
                       "comments": tact(icons.title_comments, "Comments",
                                        self.act_show_comments.toggle)},
                      share, more, dark=self._dark,
                      overleaf_menu=ov_menu)
        tb.mode.modeChanged.connect(self._set_edit_mode)
        tb.set_autosave(self._autosave_on)
        tb.autosaveToggled.connect(self._set_autosave)
        tb.overleafToggled.connect(
            lambda _on: self.overleaf.toggle_auto())
        self._title_bar = tb
        self._update_title()
        self._sync_overleaf_ui()

        holder = QWidget()
        hv = QVBoxLayout(holder)
        hv.setContentsMargins(0, 0, 0, 0)
        hv.setSpacing(0)
        hv.addWidget(tb)
        hv.addWidget(rb)
        # Search tools (the round button at the bar's right end) reads the
        # ribbon's buttons.
        tb.set_ribbon(rb)
        from . import ribbon_tips
        ribbon_tips.apply(rb)        # kTeX's long hover help
        bar = QToolBar("Ribbon", self)
        bar.setMovable(False)
        bar.setStyleSheet("QToolBar { border: none; padding: 0;"
                          " spacing: 0; }")
        bar.setContentsMargins(0, 0, 0, 0)
        bar.addWidget(holder)
        self.insertToolBar(self._classic_bars[0], bar)
        self._ribbon_bar = bar
        self._ribbon = rb
        # PowerPoint's File tab, left of Home: the backstage.
        rb.add_file_tab(self.show_backstage)

    def _make_page_actions(self) -> None:
        """KherveTeX's View > Visual / Code / Console, in place of the tab
        bar above the slide, and the PDF in its own window."""
        self._page_group = QActionGroup(self)
        self.act_page_visual = QAction(icons.page_view(), "Visual", self,
                                       checkable=True)
        self.act_page_code = QAction(icons.code(), "Code", self,
                                     checkable=True)
        self.act_page_console = QAction(icons.console_view(), "Console",
                                        self, checkable=True)
        for a, w in ((self.act_page_visual, self._wysiwyg_page),
                     (self.act_page_code, self.latex_view),
                     (self.act_page_console, self.console)):
            self._page_group.addAction(a)
            a.triggered.connect(
                lambda _=False, w=w: self.left_tabs.setCurrentWidget(w))
        self._themed_icons += [(self.act_page_visual, icons.page_view),
                               (self.act_page_code, icons.code),
                               (self.act_page_console, icons.console_view)]
        self.act_page_visual.setToolTip(
            "Visual: edit the slides (the PowerPoint view)")
        self.act_page_code.setToolTip(
            "Code: the beamer LaTeX the slides make — edit it directly")
        self.act_page_console.setToolTip("Console: the compiler's log")
        self.act_page_visual.setChecked(True)
        self.left_tabs.currentChanged.connect(self._sync_page_actions)
        self.act_pdf_detach = QAction(icons.pdf_detach(), "Detach PDF",
                                      self, checkable=True)
        self.act_pdf_detach.setToolTip(
            "The full PDF in its own window (Ctrl+5) — close it to go "
            "back to the slides list as the PDF")
        self.act_pdf_detach.triggered.connect(
            lambda on: self.apply_layout_mode(
                LAYOUT_WINDOW if on else LAYOUT_SIDE))
        self._themed_icons.append((self.act_pdf_detach, icons.pdf_detach))

    def _make_comments(self) -> None:
        """PowerPoint's Comments pane, docked at the right (hidden until
        Show Comments), and AutoSave."""
        from .comments_pane import CommentsPane
        self._title_bar = None
        self.comments_pane = CommentsPane()
        self.comments_pane.posted.connect(self._post_comment)
        self.comments_pane.deleted.connect(self._delete_comment)
        dock = QDockWidget("Comments", self)
        dock.setObjectName("comments_dock")
        dock.setWidget(self.comments_pane)
        dock.setAllowedAreas(Qt.RightDockWidgetArea | Qt.LeftDockWidgetArea)
        self.addDockWidget(Qt.RightDockWidgetArea, dock)
        dock.hide()
        self._comments_dock = dock
        self.act_show_comments = QAction(icons.comment_icon(),
                                         "Show Comments", self,
                                         checkable=True)
        self.act_show_comments.setToolTip("Show or hide the Comments pane")
        self.act_show_comments.toggled.connect(self._show_comments)
        # Closing the pane with its own x unticks Show Comments.
        dock.visibilityChanged.connect(
            lambda on: self.act_show_comments.setChecked(False)
            if not on and dock.isHidden() else None)
        self._themed_icons.append((self.act_show_comments, icons.comment_icon))
        # AutoSave (title bar): save a few seconds after each change, once
        # the presentation has a file. No Git snapshot each time — that
        # stays with Save.
        self._autosave_on = QSettings("kherveDOC", "KherveSlide").value(
            "autosave", False, type=bool)
        self._autosave_timer = QTimer(self)
        self._autosave_timer.setSingleShot(True)
        self._autosave_timer.setInterval(3000)
        self._autosave_timer.timeout.connect(self._autosave)

    def _show_comments(self, on: bool) -> None:
        self._comments_dock.setVisible(on)
        if on:
            self._refresh_comments()

    def _refresh_comments(self) -> None:
        if not hasattr(self, "comments_pane") or self._master_mode:
            return
        self.comments_pane.show_comments(self.slide.comments,
                                         self.current + 1)

    def _new_comment(self) -> None:
        self.act_show_comments.setChecked(True)
        self.comments_pane.start_new()

    def _post_comment(self, text: str) -> None:
        import getpass
        from .model import SlideComment
        author = QSettings("kherveDOC", "KherveSlide").value(
            "comment_author", "") or getpass.getuser()
        self.slide.comments.append(SlideComment(
            text=text, author=author,
            date=datetime.now().isoformat(timespec="seconds")))
        self._refresh_comments()
        self._touch_current()

    def _delete_comment(self, index: int | None = None) -> None:
        comments = self.slide.comments
        if not comments:
            return
        if index is None or isinstance(index, bool):
            row = self.comments_pane.list.currentRow()
            index = row if row >= 0 else len(comments) - 1
        if 0 <= index < len(comments):
            del comments[index]
            self._refresh_comments()
            self._touch_current()

    def _goto_comment(self, step: int) -> None:
        """Previous / Next: the nearest other slide that has comments."""
        n = len(self.deck.slides)
        for k in range(1, n):
            j = (self.current + step * k) % n
            if self.deck.slides[j].comments:
                self.nav.setCurrentRow(j)
                self.act_show_comments.setChecked(True)
                return
        self.statusBar().showMessage("No comments on other slides", 3000)

    def _fill_overleaf_menu(self, menu) -> None:
        """kTeX's File > Share: Overleaf's commands, with the free plan's
        zip round trip in a submenu."""
        ov = self.overleaf
        menu.addAction(icons.overleaf_send(), "Send to Overleaf…", ov.send)
        menu.addAction(icons.overleaf_get(), "Get changes from Overleaf…",
                       ov.get)
        menu.addAction(icons.overleaf_sync(), "Sync with Overleaf", ov.sync)
        menu.addAction(icons.overleaf_open(), "Open in Overleaf", ov.open)
        menu.addSeparator()
        menu.addAction(icons.overleaf_setup(), "Set up Overleaf…", ov.setup)
        menu.addAction(icons.overleaf_link(), "Link to an Overleaf project…",
                       ov.link)
        free = menu.addMenu("Free Overleaf plan")
        free.addAction(icons.overleaf_zip(), "Download for Overleaf (.zip)…",
                       ov.download_zip)
        free.addAction(icons.overleaf_get(),
                       "Get changes from an Overleaf .zip…", ov.get_zip)

    def _sync_overleaf_ui(self) -> None:
        """The title bar's Overleaf switch follows this presentation's
        AutoSync."""
        tb = getattr(self, "_title_bar", None)
        ov = getattr(self, "overleaf", None)
        if tb is not None and ov is not None:
            tb.set_overleaf(ov.auto_on(), bool(ov.linked()))

    def _set_autosave(self, on: bool) -> None:
        if on and self.path is None:
            self._save_deck_as()           # PowerPoint asks where, too
            if self.path is None:
                on = False
        self._autosave_on = on
        QSettings("kherveDOC", "KherveSlide").setValue("autosave", on)
        if self._title_bar is not None:
            self._title_bar.set_autosave(on)
        self.statusBar().showMessage(
            "AutoSave on — changes are saved as you work" if on
            else "AutoSave off", 3000)

    def _autosave(self) -> None:
        if not (self._autosave_on and self.path):
            return
        snapshot = deck_to_json(self.deck)
        if snapshot == getattr(self, "_saved_snapshot", None):
            return
        try:
            kslide_file.save(self.deck, self.path, serialize_deck)
        except OSError as e:
            self.statusBar().showMessage(f"AutoSave failed: {e}", 6000)
            return
        self._saved_snapshot = snapshot
        self.statusBar().showMessage("Saved", 2000)

    def _share_push(self) -> None:
        """Share > push: save a Git snapshot and push it to the remote."""
        self._commit_and_maybe_push()

    def _sync_page_actions(self, _i: int = 0) -> None:
        w = self.left_tabs.currentWidget()
        for a, page in ((self.act_page_visual, self._wysiwyg_page),
                        (self.act_page_code, self.latex_view),
                        (self.act_page_console, self.console)):
            if page is w and not a.isChecked():
                a.setChecked(True)

    def _sync_ribbon_context(self) -> None:
        """Show PowerPoint's Shape / Picture / Table tabs for the selection."""
        if getattr(self, "_ribbon", None) is None:
            return
        kind = None
        try:
            items = self._selected_items()
        except Exception:
            items = []
        if len(items) == 1:
            obj = items[0].obj
            et = getattr(self, "_element_tab", None)
            if isinstance(obj, SlidePicture) and et is not None \
                    and et.show(items[0]):
                # A kTeX element: its own tab, brought to the front as
                # kTeX does.
                kind = "element"
            elif isinstance(obj, SlidePicture):
                kind = "picture"
            elif isinstance(obj, SlideVideo):
                kind = "video"
                self._sync_playback()
            elif isinstance(obj, SlideTable):
                kind = "table"
            elif isinstance(obj, SlideText) and callout_kind(obj):
                kind = "callout"
            elif isinstance(obj, (SlideShape, SlideLine, SlideText)):
                kind = "shape"
        was = getattr(self, "_context_kind", None)
        self._ribbon.show_context(("shape", "callout") if kind == "callout"
                                  else kind)
        self._context_kind = kind
        if kind == "element" and was != "element":
            self._ribbon.setCurrentWidget(self._element_tab.tab)
        if kind == "callout" and was != "callout":
            self._ribbon.setCurrentWidget(self._box_tab)

    def _apply_tooltips(self) -> None:
        """Every toolbar icon gets a detailed tooltip — what it does, how
        to use it, a tip — and a one-line status-bar text (tooltips.py)."""
        from . import tooltips
        named = [(self.act_undo, "undo"), (self.act_redo, "redo"),
                 (self.type_combo, "box_type"),
                 (self.fmt_family, "font_family"),
                 (self.fmt_font, "font_size"),
                 (self.act_bold, "bold"), (self.act_italic, "italic"),
                 (self.act_super, "superscript"),
                 (self.act_sub, "subscript"),
                 (self._align_actions["left"], "align_left"),
                 (self._align_actions["center"], "align_center"),
                 (self._align_actions["right"], "align_right"),
                 (self._align_actions["justify"], "align_justify"),
                 (self.act_textcolor, "text_colour"),
                 (self.act_fill, "fill_colour"),
                 (self.act_pic, "replace_image"),
                 (self.act_pdf_side, "pdf_side"),
                 (self.act_skip_img, "skip_images"),
                 (self.act_force, "compile"),
                 (self.act_auto, "auto_compile"),
                 (self.act_show_nav, "slides_list"),
                 (self.act_equation_builder, "equation"),
                 (self.act_chemistry, "chemistry"),
                 (self.act_chemfig, "chemfig"),
                 (self.act_flowchart, "flowchart")]
        shortcuts = {"save": "Ctrl+S", "new": "Ctrl+N", "open": "Ctrl+O",
                     "compile": "Ctrl+R", "pdf_side": "Ctrl+4"}
        for target, key in named + self._tips:
            tooltips.apply(target, key, shortcuts.get(key, ""))

    def _add_line(self):
        self.slide.objects.append(SlideLine())
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _start_drawing(self, mode: str) -> None:
        """Draw ▸ Scribble / Freeform: the next drag on the slide draws."""
        self._finish_edit()
        self.scene.clearSelection()
        self.view.set_draw_mode(mode)
        self.view.setFocus()
        self.statusBar().showMessage(
            ("Scribble: drag on the slide to draw" if mode == "scribble"
             else "Freeform: drag round the shape you want — it closes "
             "itself") + " (Esc cancels)", 6000)

    def _stroke_drawn(self, pts, mode: str) -> None:
        """A drawn stroke (scene points) becomes a shape on the slide: its
        box is the stroke's, its points relative to that box."""
        from . import shapes as _sh
        from .canvas import page_size_px
        pw, ph, _fs = page_size_px(self.deck.aspect, self.deck.page_w_cm,
                                   self.deck.page_h_cm)
        g = self.deck.gap
        cw, ch, ox, oy = (1 - 2 * g) * pw, (1 - 2 * g) * ph, g * pw, g * ph
        fx = [(p.x() - ox) / cw for p in pts]
        fy = [(p.y() - oy) / ch for p in pts]
        x0, x1, y0, y1 = min(fx), max(fx), min(fy), max(fy)
        w, h = max(x1 - x0, 0.005), max(y1 - y0, 0.005)
        rel = [[(a - x0) / w, (b - y0) / h] for a, b in zip(fx, fy)]
        rel = _sh.simplify(rel, 0.006)
        if mode == "freeform" and len(rel) < 3:
            return
        obj = SlideShape(shape=mode, x=round(x0, 4), y=round(y0, 4),
                         w=round(w, 4), h=round(h, 4),
                         points=[[round(u, 4), round(v, 4)] for u, v in rel],
                         fill="#DCE6F2" if mode == "freeform" else "",
                         border_color="#2B579A" if mode == "freeform"
                         else "#000000",
                         border_width=1.5 if mode == "freeform" else 2.25)
        self.slide.objects.append(obj)
        self._arranged([obj])

    def _insert_gallery_shape(self, key: str) -> None:
        if key in ("scribble", "freeform"):
            self._start_drawing(key)
            return
        if key == "line":
            self._add_line()
        elif key == "arrow":
            self._add_arrow()
        elif key == "elbow_connector":
            self.slide.objects.append(SlideLine(arrow_end=True,
                                                route="elbow"))
            self._reload_scene()
            self._select_last()
            self._touch_current()
        elif key == "double_line_arrow":
            self.slide.objects.append(SlideLine(arrow_start=True,
                                                arrow_end=True))
            self._reload_scene()
            self._select_last()
            self._touch_current()
        else:
            self._add_shape(key)

    def _add_arrow(self):
        self.slide.objects.append(SlideLine(arrow_end=True))
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _add_rect(self):
        self._add_object(SlideShape(shape="rect"), offset=True)

    def _add_ellipse(self):
        self._add_object(SlideShape(shape="ellipse", w=0.22, h=0.22),
                         offset=True)

    def _add_shape(self, key):
        card = shapes.card_fields(key)
        if card:
            # Shape Format ▸ Shape Band changes the band afterwards.
            self._add_object(SlideShape(**card), offset=True)
            return
        w = 0.22 if key not in ("circle", "ellipse") else 0.22
        h = 0.22 if key in ("circle", "ellipse", "star4", "star5", "star6",
                            "plus", "pentagon", "hexagon", "heptagon",
                            "octagon") else 0.18
        self._add_object(SlideShape(shape=key, w=w, h=h), offset=True)

    def _enable_format(self, on, is_text=True, is_pic=False,
                       is_table=False):
        self._sync_ribbon_context()
        for w in (self.fmt_font, self.fmt_family, self.act_bold,
                  self.act_italic, self.act_super, self.act_sub,
                  self.act_textcolor, self.act_fill,
                  *self._align_actions.values()):
            w.setEnabled(on and is_text)
        # A shape's fill and its text colour, whether it has text or not.
        item = self._selected_item() if on else None
        if item is not None and isinstance(item.obj, SlideShape):
            self.act_fill.setEnabled(True)
            self.act_textcolor.setEnabled(True)
        # A table: the whole table's font type and size, from Home.
        if on and is_table:
            self.fmt_font.setEnabled(True)
            self.fmt_family.setEnabled(True)
        self.act_pic.setEnabled(on and is_pic)

    # A shape's own text keeps its format under other names.
    _SHAPE_FMT = {"font_pt": "font_size", "font_family": "text_font",
                  "bold": "text_bold", "italic": "text_italic",
                  "align": "text_align"}

    @staticmethod
    def _has_shape_text(obj) -> bool:
        return isinstance(obj, SlideShape) and bool(
            (getattr(obj, "text", "") or "").strip())

    def _fmt_get(self, obj, key, default=None):
        if isinstance(obj, SlideShape):
            return getattr(obj, self._SHAPE_FMT[key], default)
        return getattr(obj, key, default)

    def _fmt_set(self, obj, key, value) -> bool:
        """Set a font setting on a text box, table or shape's text."""
        if isinstance(obj, SlideShape):
            if not self._has_shape_text(obj):
                return False
            setattr(obj, self._SHAPE_FMT[key], value)
            return True
        if isinstance(obj, (SlideText, SlideTable)) or (
                key in ("bold", "italic", "align")
                and isinstance(obj, SlideText)):
            setattr(obj, key, value)
            return True
        return False

    def _set_font_family(self):
        if self._loading:
            return
        item = self._selected_item()
        if item is None:
            return
        name = self.fmt_family.current_font()
        if name == self._fmt_get(item.obj, "font_family", ""):
            return
        if not self._fmt_set(item.obj, "font_family", name):
            return
        item.update()
        self._touch_current()
        # A LaTeX font not in tectonic's cache yet: fetch it, so the
        # canvas can draw it (the PDF compile would fetch it too).
        from . import fonts
        if name in fonts.LATEX_FONTS and not latex_fonts.box_font(name):
            latex_fonts.fetch(name, done=self.scene.update)

    # ---------------- layout ----------------
    def _build_ui(self):
        self.nav = SlideNavigator()
        self.nav.backdrop_for = self.backdrop_pixmap
        # The thumbnails are the compiled PDF's pages (PowerPoint's look,
        # beamer's result).
        self._thumb_pdf = None          # (QPdfDocument, QBuffer)
        self.nav.pdf_page_for = self.pdf_page_pixmap
        self.nav.slideSelected.connect(self._on_slide_changed)
        self.nav.slidesReordered.connect(self._on_reorder)
        self.nav.slideMenuRequested.connect(self._slide_context_menu)
        self.nav.deleteRequested.connect(self._delete_slide_at)

        # The slides list folds away to a slim strip and back with one
        # click (« in its header, the strip itself, Ctrl+B, the toolbar
        # button or View ▸ Show slides list).
        self._nav_list_panel = QWidget()
        nv = QVBoxLayout(self._nav_list_panel)
        # No margin: the PDF frame's grey desk (desk.py) runs to its edges.
        nv.setContentsMargins(0, 0, 0, 0)
        nv.setSpacing(2)
        nav_head = QHBoxLayout()
        nav_head.setContentsMargins(2, 0, 0, 0)
        nav_title = QLabel("Slides")
        f = nav_title.font(); f.setBold(True); nav_title.setFont(f)
        nav_head.addWidget(nav_title)
        self._nav_title = nav_title
        nav_head.addStretch(1)
        # The left frame IS the compiled beamer PDF (click a page to edit
        # that slide) — no switch: the thumbnail list only stands in while
        # no PDF can exist (Visual only, no compiler, the master slide).
        # Folding is the arrow on the divider (as kTeX); no header button.
        self._nav_head = QWidget()
        self._nav_head.setLayout(nav_head)
        # The header sits on the same dark grey desk as the slides below.
        from .desk import pdf_desk_color
        self._nav_head.setObjectName("NavHead")
        self._nav_head.setAttribute(Qt.WA_StyledBackground, True)
        self._nav_head.setStyleSheet(
            "QWidget#NavHead { background: %s; } QWidget#NavHead QLabel "
            "{ color: #ffffff; padding: 4px 6px; }" % pdf_desk_color().name())
        self._nav_list_panel.setAttribute(Qt.WA_StyledBackground, True)
        self._nav_list_panel.setObjectName("NavListPanel")
        self._nav_list_panel.setStyleSheet(
            "QWidget#NavListPanel { background: %s; }"
            % pdf_desk_color().name())
        nv.addWidget(self._nav_head)
        # The slides list, or — while the start page shows — recent files.
        from PySide6.QtWidgets import QStackedWidget
        from .start_page import StartPage
        self._nav_stack = QStackedWidget()
        self._nav_stack.addWidget(self.nav)
        # Slide Master view: the main master and every layout's master,
        # as PowerPoint's left pane.
        from .master_list import MasterList
        self.master_list = MasterList()
        self.master_list.picked.connect(self._on_master_list_picked)
        self._nav_stack.addWidget(self.master_list)
        self.pdf_nav = PdfPreview()
        self.pdf_nav.set_page_spacing(6)
        # The pages fill the frame's width: drag the splitter to see the
        # PDF bigger.
        self.pdf_nav.set_fit_to_width(True)
        self.pdf_nav.show_message("The PDF appears here once compiled")
        self.pdf_nav.pageClicked.connect(self._on_pdf_page_clicked)
        # A click on the frame's PDF already opens the place in the view
        # in front (Visual or Code): no Show in Visual / Code items there.
        self.pdf_nav.page_menu_hook = self._pdf_page_menu
        self.pdf_nav.set_slide_frame_style(numbers=True, radius=5.0)
        # The frame shows its own PDF, one page per slide (pdf_frame.py):
        # page i is slide i, hidden ones greyed.
        self.pdf_nav.page_label = lambda page: str(page + 1)
        self.pdf_nav.multi_select = True
        self.pdf_nav.pagesMoved.connect(self._move_slides)
        # Delete / Backspace on the PDF frame deletes the slide being edited
        # (undoable with Ctrl+Z, so no "Are you sure?").
        for key in (Qt.Key_Delete, Qt.Key_Backspace):
            sc = QShortcut(QKeySequence(key), self.pdf_nav)
            sc.setContext(Qt.WidgetWithChildrenShortcut)
            sc.activated.connect(self._delete_current_slide_from_pdf)
        # Up / Down (Page Up / Down, Home / End) go from slide to slide,
        # as PowerPoint's thumbnails; Shift extends the selection.
        for key, step in ((Qt.Key_Up, -1), (Qt.Key_Down, 1),
                          (Qt.Key_PageUp, -1), (Qt.Key_PageDown, 1),
                          (Qt.Key_Home, -10**6), (Qt.Key_End, 10**6)):
            for shift in (False, True):
                seq = QKeySequence((Qt.ShiftModifier | key) if shift
                                   else key)
                sc = QShortcut(seq, self.pdf_nav)
                sc.setContext(Qt.WidgetWithChildrenShortcut)
                sc.activated.connect(
                    lambda st=step, sh=shift: self._step_slide(st, sh))
        # Cut / Copy / Paste / Select All on the PDF frame act on slides.
        # (Cut / Copy / Paste are the Edit menu's own Ctrl+X / C / V, which
        # send them here when the PDF frame has the focus: a second
        # shortcut on the same keys made Qt fire neither.)
        self.pdf_nav.setFocusPolicy(Qt.StrongFocus)
        for keys, fn in ((QKeySequence.SelectAll,
                          lambda: self._select_all_slides()),):
            sc = QShortcut(QKeySequence(keys), self.pdf_nav)
            sc.setContext(Qt.WidgetWithChildrenShortcut)
            sc.activated.connect(fn)
        self._nav_stack.addWidget(self.pdf_nav)
        nv.addWidget(self._nav_stack)


        nav_panel = QWidget()
        self._nav_panel = nav_panel
        nh = QHBoxLayout(nav_panel)
        nh.setContentsMargins(0, 0, 0, 0)
        nh.setSpacing(0)
        nh.addWidget(self._nav_list_panel)

        self.scene = SlideScene(self.deck.aspect)
        self.scene.duplicateDragged.connect(self._duplicate_dragged)
        self.scene.grid_frac = 1.0 / max(2, getattr(self, "_grid_divisions", 40))
        self.scene.grid_cm = getattr(self, "_grid_cm", 0.5)
        self.scene.page_cm = self._page_w_cm
        self.scene.selectionChanged.connect(self._on_selection)
        self.view = SlideView(self.scene)
        # Rubber-band selection on empty canvas; drag on an item moves it.
        self.view.setDragMode(QGraphicsView.RubberBandDrag)
        self.view.imageDropped.connect(self._on_image_dropped)
        self.view.videoDropped.connect(self._on_video_dropped)
        self.view.deleteRequested.connect(self._delete_selected)
        self.view.nudgeRequested.connect(self._nudge)
        self.view.strokeDrawn.connect(self._stroke_drawn)
        self.view.contextMenuRequested.connect(self._canvas_context_menu)
        self.view.furnitureDoubleClicked.connect(self._edit_furniture)
        # Re-render the theme backdrop at the new resolution after a zoom
        # or window resize (debounced so wheel-zooming stays smooth).
        self._bd_res_timer = QTimer(self)
        self._bd_res_timer.setSingleShot(True)
        self._bd_res_timer.setInterval(120)
        self._bd_res_timer.timeout.connect(self._apply_backdrop)
        self.view.zoomChanged.connect(self._bd_res_timer.start)
        # The grey "desk" + white page are painted in SlideScene.drawBackground;
        # we must NOT set a view backgroundBrush here, or the view stops
        # delegating to the scene and the page never gets drawn.
        self.view.setFrameShape(QGraphicsView.NoFrame)

        # Inline header above the slide: the deck's header line and the
        # three footer slots (shown when theme decorations are on). Frame
        # title is in the Slide menu; presentation Title/Author in the
        # Presentation menu.
        header = QWidget()
        hl = QHBoxLayout(header)
        hl.setContentsMargins(8, 4, 8, 4)
        self.f_frame_title = QLineEdit()
        self.f_frame_title.setPlaceholderText("Frame title (this slide)")
        self.f_frame_title.editingFinished.connect(self._apply_frame_title)
        self.f_header = QLineEdit()
        self.f_header.setPlaceholderText("Header")
        self.f_header.editingFinished.connect(self._apply_headfoot)
        self.f_foot_l = QLineEdit()
        self.f_foot_l.setPlaceholderText("Left foot")
        self.f_foot_l.editingFinished.connect(self._apply_headfoot)
        self.f_foot_c = QLineEdit()
        self.f_foot_c.setPlaceholderText("Centre foot")
        self.f_foot_c.editingFinished.connect(self._apply_headfoot)
        self.f_foot_r = QLineEdit()
        self.f_foot_r.setPlaceholderText("Right foot")
        self.f_foot_r.editingFinished.connect(self._apply_headfoot)
        # The head/foot slots accept LaTeX, so common dynamic bits work.
        # Right-click any of them (incl. the frame title) for an Insert menu.
        _hf_tip = ("Double-click to insert the slide number, date, title, "
                   "author… (accepts LaTeX too, e.g. \\today).")
        self._hf_fields: dict = {}
        for _f, _apply in ((self.f_frame_title, self._apply_frame_title),
                           (self.f_header, self._apply_headfoot),
                           (self.f_foot_l, self._apply_headfoot),
                           (self.f_foot_c, self._apply_headfoot),
                           (self.f_foot_r, self._apply_headfoot)):
            _f.setToolTip(_hf_tip)
            self._hf_fields[_f] = _apply
            _f.installEventFilter(self)
            _f.setContextMenuPolicy(Qt.CustomContextMenu)
            _f.customContextMenuRequested.connect(
                lambda pos, field=_f, apply=_apply:
                self._hf_context_menu(field, apply, pos))
        self.chk_nav = QCheckBox("Nav ▾▴")
        self.chk_nav.setToolTip("Show beamer's prev/next navigation symbols "
                                "at the bottom-right of every slide")
        self.chk_nav.setChecked(self.deck.nav_symbols)
        self.chk_nav.toggled.connect(self._set_nav_symbols)
        hl.addWidget(QLabel("Frame:"))
        hl.addWidget(self.f_frame_title, 2)
        hl.addWidget(QLabel("Header:"))
        hl.addWidget(self.f_header, 2)
        hl.addWidget(self.chk_nav)

        # The three footer slots sit in their own bar *below* the slide, so
        # the on-screen layout mirrors where they appear on the slide.
        footer = QWidget()
        fl = QHBoxLayout(footer)
        fl.setContentsMargins(8, 4, 8, 4)
        fl.addWidget(QLabel("Foot:"))
        fl.addWidget(self.f_foot_l, 2)
        fl.addWidget(self.f_foot_c, 2)
        fl.addWidget(self.f_foot_r, 2)

        # Shown while the master is edited, with the way back.
        self._master_banner = QWidget()
        self._master_banner.setStyleSheet(
            "background: #FBE3D6; color: #80350E;")
        mb_l = QHBoxLayout(self._master_banner)
        mb_l.setContentsMargins(10, 4, 6, 4)
        # Which master: the main one (every slide) or a layout's (the
        # slides of that layout, over the main one) — as PowerPoint.
        mb_l.addWidget(QLabel("<b>Editing:</b>"))
        self._master_pick = QComboBox()
        self._master_pick.setMinimumWidth(190)
        self._master_pick.activated.connect(self._on_master_picked)
        mb_l.addWidget(self._master_pick)
        self._master_hide_main = QCheckBox("Hide the main master")
        self._master_hide_main.setToolTip(
            "PowerPoint's Hide Background Graphics for this layout: its "
            "slides show the layout's master only")
        self._master_hide_main.toggled.connect(self._on_layout_hides_main)
        mb_l.addWidget(self._master_hide_main)
        self._master_text = QLabel()
        self._master_text.setWordWrap(True)
        mb_l.addWidget(self._master_text, 1)
        mb_close = QPushButton("Close master view")
        mb_close.clicked.connect(lambda: self.set_view_mode(VIEW_NORMAL))
        mb_l.addWidget(mb_close)
        self._master_banner.hide()

        canvas_box = QWidget()
        cv = QVBoxLayout(canvas_box)
        cv.setContentsMargins(0, 0, 0, 0)
        cv.setSpacing(0)
        cv.addWidget(self._master_banner)
        cv.addWidget(header)
        # PowerPoint's Notes pane under the slide (View ▸ Notes, or Notes
        # in the status bar); drag the divider to make it taller.
        self.notes_edit = QPlainTextEdit()
        self.notes_edit.setPlaceholderText("Click to add notes")
        self.notes_edit.setFrameShape(QFrame.NoFrame)
        self.notes_edit.setStyleSheet(
            "QPlainTextEdit { background:#FFFFFF; color:#262626;"
            " border-top:1px solid #C8C8C8; padding:6px 10px;"
            " font-size:12pt; }")
        self.notes_edit.setToolTip(
            "Speaker notes for this slide: what to say. You see them in the "
            "presenter view during the slideshow; the audience does not. In "
            "the LaTeX they are beamer's \\note.")
        self.notes_edit.textChanged.connect(self._on_notes_changed)
        self._notes_split = QSplitter(Qt.Vertical)
        self._notes_split.setChildrenCollapsible(False)
        self._notes_split.setHandleWidth(5)
        self._notes_split.addWidget(self.view)
        self._notes_split.addWidget(self.notes_edit)
        self._notes_split.setStretchFactor(0, 1)
        self._notes_split.setSizes([600, 90])
        cv.addWidget(self._notes_split, 1)
        cv.addWidget(footer)
        # As in PowerPoint, nothing sits above or below the slide: the date,
        # footer and number are set in Insert > Header & Footer and drawn
        # on the slide itself. The fields stay (hidden) as the window's
        # record of those values.
        header.hide()
        footer.hide()

        wysiwyg = _FoldSplitter()
        wysiwyg.addWidget(nav_panel)
        # The slide editor, or the start page (the Welcome page in-window).
        self._start_page = StartPage()
        sp = self._start_page
        sp.newRequested.connect(lambda: self._start_choice(self._new_deck))
        sp.openRequested.connect(
            lambda: self._start_choice(self._open_deck, ask=False))
        sp.importRequested.connect(
            lambda: self._start_choice(self._import_pptx, ask=False))
        sp.templateChosen.connect(lambda n: self._start_choice(
            lambda: self._new_from_template(n)))
        sp.exampleChosen.connect(lambda n: self._start_choice(
            lambda: self.open_example(n, ask=False)))
        sp.recentChosen.connect(lambda path: self._start_choice(
            lambda: self.open_path(path)))
        sp.continueRequested.connect(self.hide_start_page)
        sp.layoutChosen.connect(self.apply_layout_mode)
        sp.showAtStartChanged.connect(
            lambda on: QSettings("kherveDOC", "KherveSlide").setValue(
                "show_welcome", bool(on)))
        self._start_cards_ready = False
        self._start_thumbs = {}
        self._right_stack = QStackedWidget()
        # The stack would take its widest page's minimum (the Welcome page's,
        # ~1000 px) even while that page is hidden, which stopped the PDF
        # frame from being dragged wider. The slide area can be narrow.
        self._right_stack.setMinimumWidth(320)
        self._right_stack.addWidget(canvas_box)
        self._right_stack.addWidget(sp)
        # The overview of all the slides takes the slide's place when the
        # PDF panel is hidden (Visual only); otherwise it is a tab there.
        self._canvas_box = canvas_box
        self._overview_center = self._make_overview()
        self._right_stack.addWidget(self._overview_center)
        # The PDF frame stays at the left whatever the view (Visual, Code,
        # Console): the splitter holds it and the view tabs, filled below.
        wysiwyg.setCollapsible(0, True)
        wysiwyg.foldChanged.connect(
            lambda f: self.act_show_nav.setChecked(not f))
        self._wysiwyg_split = wysiwyg

        # LEFT tabs: the WYSIWYG (default) and the live, editable LaTeX.
        self.latex_view = LatexView()
        self.latex_view.set_dark(self._dark, self._theme)
        self.latex_view.set_editor_scheme(self._editor_scheme)
        # Editing the source recompiles that text and enters "manual edit"
        # mode, in which slide changes no longer overwrite the source until
        # the user regenerates it from the WYSIWYG slides.
        self.latex_view.latexEdited.connect(self._on_latex_edited)
        # As kTeX: Code ▸ right-click ▸ Show in Visual / Show in PDF.
        self.latex_view._extra_context_actions += [
            ("Show in Visual", self._code_show_in_visual),
            ("Show in PDF", self._code_show_in_pdf)]
        self.latex_view.regenerateRequested.connect(
            self._regenerate_latex_from_slides)
        self.left_tabs = QTabWidget()
        self._wysiwyg_page = self._right_stack
        self.left_tabs.addTab(self._right_stack, "Visual")
        self.left_tabs.addTab(self.latex_view, "Code")
        self.left_tabs.setCurrentIndex(0)

        # The compiler Console (a main-window tab) and, on the LEFT, the PDF
        # preview (default) and the overview of all the slides.
        self.console = QPlainTextEdit(); self.console.setReadOnly(True)
        cf = QFont("Consolas"); cf.setStyleHint(QFont.Monospace); cf.setPointSize(10)
        self.console.setFont(cf)
        # Terminal look: black background, light text — independent of theme.
        self.console.setStyleSheet(
            "QPlainTextEdit { background: #0c0c0c; color: #e6e6e6;"
            " selection-background-color: #444; }")
        # The Console sits in the main window, after the LaTeX tab.
        self.left_tabs.addTab(self.console, "Console")
        self.pdf_view = PdfPreview()
        self._add_show_in_pdf_menu(self.pdf_view)
        self.right_tabs = QTabWidget()
        self.right_tabs.addTab(self.pdf_view, "PDF")
        self.overview = self._make_overview()
        self.right_tabs.addTab(self.overview, "Overview")
        self.right_tabs.currentChanged.connect(self._on_right_tab)
        self.right_tabs.setCurrentIndex(0)
        # As KherveTeX: no tab over the PDF (a lone "PDF" tab said nothing);
        # the slide sorter there is View > Slide Sorter.
        self.right_tabs.tabBar().hide()
        self.right_tabs.setDocumentMode(True)

        main = QSplitter(Qt.Horizontal)
        self._main_split = main
        # The PDF is a small preview strip at the LEFT, beside the slides
        # (which are the PDF's pages too), and the Visual editor keeps
        # nearly all the width (drag the divider to widen the PDF).
        main.addWidget(self.right_tabs)
        wysiwyg.addWidget(self.left_tabs)
        wysiwyg.setStretchFactor(1, 1)
        wysiwyg.setSizes([220, 760])
        main.addWidget(wysiwyg)
        main.setStretchFactor(0, 1); main.setStretchFactor(1, 6)
        main.setSizes([240, 1100])
        # Hidden: the slides list is the PDF; the viewer shows only in its
        # own window (Detach PDF).
        self.right_tabs.setVisible(False)

        # A find bar shared by both left tabs (LaTeX source / WYSIWYG text),
        # hidden until Ctrl+F.
        container = QWidget()
        cl = QVBoxLayout(container)
        cl.setContentsMargins(0, 0, 0, 0); cl.setSpacing(0)
        cl.addWidget(main, 1)
        cl.addWidget(self._build_find_bar())
        self.setCentralWidget(container)
        self._sync_left_frame()
        self.statusBar().showMessage(
            "Double-click to edit • while editing, Ctrl+B / Ctrl+I "
            "bold/italicise the selection")

    # ---------------- find ----------------
    def _build_find_bar(self) -> QWidget:
        bar = QWidget()
        h = QHBoxLayout(bar)
        h.setContentsMargins(6, 2, 6, 2)
        self._find_field = QLineEdit()
        self._find_field.setPlaceholderText("Find in slides / LaTeX…")
        self._find_field.returnPressed.connect(lambda: self._find_next(False))
        self._find_field.textChanged.connect(self._on_find_text)
        h.addWidget(self._find_field, 1)
        self._find_count = QLabel("")
        h.addWidget(self._find_count)
        b_prev = QPushButton("▲"); b_prev.setFixedWidth(28)
        b_prev.setToolTip("Previous match")
        b_prev.clicked.connect(lambda: self._find_next(True))
        h.addWidget(b_prev)
        b_next = QPushButton("▼"); b_next.setFixedWidth(28)
        b_next.setToolTip("Next match")
        b_next.clicked.connect(lambda: self._find_next(False))
        h.addWidget(b_next)
        b_close = QPushButton("✕"); b_close.setFixedWidth(28)
        b_close.clicked.connect(self._close_find)
        h.addWidget(b_close)
        self._find_bar = bar
        self._wf_query = None
        bar.hide()
        return bar

    def _show_find(self):
        self._find_bar.show()
        self._find_field.setFocus()
        self._find_field.selectAll()

    def _close_find(self):
        self._find_bar.hide()
        self._find_count.setText("")
        # Return focus to the active editing surface.
        if self.left_tabs.currentWidget() is self.latex_view:
            self.latex_view._edit.setFocus()
        else:
            self.view.setFocus()

    def _on_find_text(self, _text):
        # A new query invalidates the WYSIWYG match cache.
        self._wf_query = None
        self._find_count.setText("")

    def _find_next(self, backwards=False):
        text = self._find_field.text()
        if not text:
            return
        if self.left_tabs.currentWidget() is self.latex_view:
            ok = self.latex_view.find(text, backwards)
            self._find_count.setText("" if ok else "Not found")
        else:
            self.left_tabs.setCurrentIndex(0)   # ensure WYSIWYG visible
            self._find_in_slides(text, backwards)

    @staticmethod
    def _obj_haystack(obj) -> str:
        if isinstance(obj, SlideText):
            return obj.text or ""
        if isinstance(obj, SlideTable):
            return " ".join(" ".join(r) for r in (obj.rows or []))
        return ""

    def _find_in_slides(self, text, backwards=False):
        q = text.lower()
        if q != self._wf_query:
            self._wf_query = q
            self._wf_matches = [
                (si, obj) for si, slide in enumerate(self.deck.slides)
                for obj in slide.objects
                if q in self._obj_haystack(obj).lower()]
            self._wf_idx = -1
        if not self._wf_matches:
            self._find_count.setText("0 / 0")
            return
        n = len(self._wf_matches)
        self._wf_idx = (self._wf_idx + (-1 if backwards else 1)) % n
        si, obj = self._wf_matches[self._wf_idx]
        if si != self.current:
            self.nav.setCurrentRow(si)          # selects slide → reloads scene
        self._select_object(obj)
        self._find_count.setText(f"{self._wf_idx + 1} / {n}")

    def _select_object(self, obj):
        self.scene.clearSelection()
        for it in self._items:
            try:
                if it.obj is obj:
                    it.setSelected(True)
                    self.view.ensureVisible(it)
                    break
            except RuntimeError:
                continue

    # ---------------- reload ----------------
    @property
    def slide(self) -> Slide:
        """The slide on the canvas — the master while it is edited (the
        main one, or the layout master picked in the banner)."""
        if self._master_mode:
            lm = self._edited_layout_master()
            return self._layout_view(lm) if lm is not None \
                else self.deck.master
        return self.deck.slides[self.current]

    def _layout_view(self, lm) -> Slide:
        """A layout's master on the canvas, as PowerPoint shows it: its
        graphics AND its placeholders ("Click to add title"…), all
        editable. The view is one Slide over both lists;
        :meth:`_sync_layout_view` splits it back (anything new is a
        graphic)."""
        v = getattr(self, "_lv", None)
        if v is None or v[0] is not lm:
            if not lm.placeholders and lm.name in \
                    templates.slide_layout_names():
                # A built-in layout's master: show (and keep) its own
                # placeholders — the heading, the text, the picture
                # frames — as PowerPoint's layouts do, not an empty page.
                lm.placeholders = list(templates.instantiate_slide_layout(
                    lm.name).objects)
            view = Slide(objects=list(lm.slide.objects) + list(lm.placeholders),
                         bg=lm.slide.bg, bg_alpha=lm.slide.bg_alpha,
                         layout=lm.name, hide_master=lm.slide.hide_master)
            self._lv = v = (lm, view, {id(o) for o in lm.placeholders})
        return v[1]

    def _sync_layout_view(self) -> None:
        v = getattr(self, "_lv", None)
        if v is None:
            return
        lm, view, ph = v
        lm.placeholders = [o for o in view.objects if id(o) in ph]
        lm.slide.objects = [o for o in view.objects if id(o) not in ph]
        lm.slide.bg, lm.slide.bg_alpha = view.bg, view.bg_alpha

    def _edited_layout_master(self):
        from .model import layout_master
        name = getattr(self, "_master_target", None)
        return layout_master(self.deck, name) if name else None

    def _sync_master_banner(self) -> None:
        """The banner's master list: the main master, then every layout
        (the presentation's own, then kSlide's built-in ones)."""
        names = templates.deck_layout_names(self.deck)
        target = getattr(self, "_master_target", None)
        if target and target not in names:
            target = self._master_target = None
        self._master_pick.blockSignals(True)
        self._master_pick.clear()
        self._master_pick.addItem("Main master (every slide)", "")
        for n in names:
            self._master_pick.addItem(f"{n} layout", n)
        self._master_pick.setCurrentIndex(
            max(0, self._master_pick.findData(target or "")))
        self._master_pick.blockSignals(False)
        lm = self._edited_layout_master()
        self._master_hide_main.blockSignals(True)
        self._master_hide_main.setVisible(bool(target))
        self._master_hide_main.setChecked(bool(lm and lm.slide.hide_master))
        self._master_hide_main.blockSignals(False)
        self._master_text.setText(
            f"What you put here shows on every “{target}” slide, over the "
            "main master and behind the slide's own content." if target else
            "What you put here (logo, text, lines, pictures…) shows on every "
            "slide, behind the slide's own content.")

    def _on_master_picked(self, i: int) -> None:
        from .model import LayoutMaster
        name = self._master_pick.itemData(i) or None
        if name and self._edited_layout_master_named(name) is None:
            # A built-in layout's master starts empty, the first time.
            self.deck.layout_masters.append(LayoutMaster(name=name))
        self._master_target = name
        self._sync_master_banner()
        self._bd_cache.clear()
        self._schedule_backdrop()
        self._reload_all()

    def _on_master_list_picked(self, name: str) -> None:
        i = self._master_pick.findData(name or "")
        if i >= 0 and (name or None) != getattr(self, "_master_target",
                                                  None):
            self._on_master_picked(i)

    def _refresh_master_list(self) -> None:
        """The left pane in Slide Master view: the main master, then each
        layout's master drawn over it (as its slides show it)."""
        if not getattr(self, "_master_mode", False):
            return
        from .canvas import render_thumbnail
        d = self.deck
        main = render_thumbnail(d.master or Slide(), d, 170)
        entries = [("", "Main master (every slide)", main)]
        for n in templates.deck_layout_names(d):
            entries.append((n, f"{n} layout", self._layout_pixmap(n, 130)))
        self.master_list.fill(entries,
                              getattr(self, "_master_target", None) or "")

    def _edited_layout_master_named(self, name):
        from .model import layout_master
        return layout_master(self.deck, name)

    def _on_layout_hides_main(self, on: bool) -> None:
        lm = self._edited_layout_master()
        if lm is None:
            return
        lm.slide.hide_master = on
        self._bd_cache.clear()
        self._schedule_backdrop()
        self._reload_all()

    def _reload_all(self):
        self._sync_layout_view()
        if getattr(self, "_ptheme_actions", None):
            self._sync_theme_menus()
        self.act_deco.blockSignals(True)
        self.act_deco.setChecked(not self.deck.plain_frames)
        self.act_deco.blockSignals(False)
        for w in (self.act_nav, self.chk_nav):
            w.blockSignals(True)
            w.setChecked(self.deck.nav_symbols)
            w.blockSignals(False)
        mode = getattr(self.deck, "page_number", "none")
        self._pgnum_actions.get(mode, self._pgnum_actions["none"]).setChecked(True)
        self.nav.refresh(self.deck, self.current)
        self._refresh_overviews()
        self._reload_scene()
        self._refresh_pdf_frame()
        self._refresh_master_list()

    def _reload_scene(self):
        self._link_guides()
        self._cancel_edit()
        self._load_notes()
        self._sync_hide_master()
        self._loading = True
        self._items = []
        pw, ph, self._font_scale = page_size_px(
            self.deck.aspect, self.deck.page_w_cm, self.deck.page_h_cm)
        self.scene.set_page(pw, ph, self.deck.gap)
        set_body_family(deck_body_family(self.deck),
                        latex_fonts.load_typeface(deck_typeface(self.deck)))
        set_text_color(theme_colours(self.deck)["text"])
        self._apply_backdrop()
        self.scene.page_color = (blend_over_white(self.slide.bg,
                                                  self.slide.bg_alpha)
                                 if self.slide.bg
                                 else theme_colours(self.deck)["bg"])
        # Silence selectionChanged while clearing — otherwise it fires with
        # the just-deleted items still referenced.
        self.scene.blockSignals(True)
        self.scene.clear()
        self.scene.blockSignals(False)
        for z, obj in enumerate(self.slide.objects):
            item = make_item(obj, pw, ph, self.deck.gap, self._font_scale)
            # Stack strictly by list order so raise / lower / front / back are
            # honoured on the canvas exactly as in the generated slide.
            item.setZValue(z)
            item.geometryChanged.connect(self._on_item_geometry)
            item.lockToggled.connect(self._on_lock_toggled)
            if hasattr(item, "removeRequested"):
                item.removeRequested.connect(
                    lambda it=item: self._remove_item(it))
                item.checkToggled.connect(
                    lambda i, it=item: self._toggle_check(it, i))
                item.checkRetype.connect(
                    lambda i, r, it=item: self._retype_check(it, i, r))
            if hasattr(item, "turned3d"):
                item.turned3d.connect(
                    lambda th, ph, it=item: self._turn_element(it, th, ph))
            if isinstance(item, TableBoxItem):
                item.cellDoubleClicked.connect(
                    lambda r, c, it=item: self._edit_table_cell(it, r, c))
            else:
                item.doubleClicked.connect(
                    lambda it=item: self._on_double_click(it))
            self.scene.addItem(item)
            self._items.append(item)
        if self.view.fit_mode:
            self.view.fit_to_window()
        self._enable_format(False)
        self._sync_top_fields()
        self._update_counter()
        self._loading = False
        self._refresh_latex()
        self._check_text_against_pdf()

    def _sync_top_fields(self):
        if getattr(self, "act_show_comments", None) is not None \
                and self.act_show_comments.isChecked():
            self._refresh_comments()
        if not hasattr(self, "f_header"):
            return
        for widget, val in ((self.f_frame_title, self.slide.title),
                            (self.f_header, self.deck.header),
                            (self.f_foot_l, self.deck.foot_left),
                            (self.f_foot_c, self.deck.foot_center),
                            (self.f_foot_r, self.deck.foot_right)):
            widget.blockSignals(True)
            widget.setText(val)
            widget.blockSignals(False)

    # Dynamic bits you can drop into a header / footer / frame-title slot.
    _HF_INSERTS = [
        ("Slide number", "\\insertframenumber"),
        ("Slide n / N",
         "\\insertframenumber\\,/\\,\\inserttotalframenumber"),
        ("Total slides", "\\inserttotalframenumber"),
        (None, None),
        ("Date (today)", "\\today"),
        ("Date (numbers)", "\\the\\day/\\the\\month/\\the\\year"),
        ("Year", "\\the\\year"),
        (None, None),
        ("Presentation title", "\\inserttitle"),
        ("Short title", "\\insertshorttitle"),
        ("This slide's frame title", "\\insertframetitle"),
        ("Author", "\\insertauthor"),
        ("Short author", "\\insertshortauthor"),
        ("Institute", "\\insertinstitute"),
        (None, None),
        ("Section", "\\insertsectionhead"),
        ("Subsection", "\\insertsubsectionhead"),
    ]

    def _hf_example(self, token: str) -> str:
        """What a token will show, for the double-click picker."""
        today = datetime.now()
        n, total = self.current + 1, len(self.deck.slides)
        return {
            "\\insertframenumber": str(n),
            "\\insertframenumber\\,/\\,\\inserttotalframenumber":
                f"{n} / {total}",
            "\\inserttotalframenumber": str(total),
            "\\today": f"{today.day} {today:%B %Y}",
            "\\the\\day/\\the\\month/\\the\\year":
                f"{today.day}/{today.month}/{today.year}",
            "\\the\\year": str(today.year),
            "\\inserttitle": self.deck.title,
            "\\insertshorttitle": self.deck.title,
            "\\insertframetitle": self.slide.title or "(none on this slide)",
            "\\insertauthor": self.deck.author or "(no author set)",
            "\\insertshortauthor": self.deck.author or "(no author set)",
        }.get(token, "")

    def _hf_picker(self, field, apply):
        """Double-click on a header / footer / frame-title slot: pick what
        goes in it, each entry showing what it will look like."""
        menu = QMenu(self)
        menu.setToolTipsVisible(True)
        head = menu.addAction("Insert into this field:")
        head.setEnabled(False)
        for label, token in self._HF_INSERTS:
            if label is None:
                menu.addSeparator()
                continue
            example = self._hf_example(token)
            text = f"{label}    —  {example}" if example else label
            act = menu.addAction(
                text, lambda f=field, t=token, a=apply:
                self._hf_insert(f, t, a))
            act.setToolTip(token)
        menu.addSeparator()
        menu.addAction("Clear field",
                       lambda f=field, a=apply: (f.clear(), a()))
        menu.exec(field.mapToGlobal(field.rect().bottomLeft()))

    # ---------------- drag & drop a presentation onto the window --------
    @staticmethod
    def dropped_presentation(mime) -> Path | None:
        """The first .kslide (or .pptx) file in a drag, if any."""
        if mime is None or not mime.hasUrls():
            return None
        for url in mime.urls():
            p = Path(url.toLocalFile())
            name = p.name.lower()
            if p.is_file() and (name.endswith((".kslide", ".pptx"))
                                or name.endswith(".kslide.json")):
                return p
        return None

    def open_dropped(self, path: Path) -> None:
        """Open a dropped .kslide (or import a .pptx), offering to save
        the current presentation first."""
        if not self.offer_save_before(f"opening {path.name}"):
            return
        if path.suffix.lower() == ".pptx":
            self._import_pptx(str(path))
        else:
            self.open_path(path)
        self.raise_()
        self.activateWindow()

    def _drag_event(self, event) -> bool:
        """Handle a drag over any part of this window when it carries a
        presentation file; image drops etc. are left to the canvas."""
        t = event.type()
        if t not in (QEvent.DragEnter, QEvent.DragMove, QEvent.Drop):
            return False
        path = self.dropped_presentation(event.mimeData())
        if path is None:
            return False
        event.setDropAction(Qt.CopyAction)
        event.accept()
        if t == QEvent.Drop:
            # After the drop finishes, so no dialog opens mid-drag.
            QTimer.singleShot(0, lambda p=path: self.open_dropped(p))
        return True

    def dragEnterEvent(self, event):
        if not self._drag_event(event):
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if not self._drag_event(event):
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        if not self._drag_event(event):
            super().dropEvent(event)

    def eventFilter(self, obj, event):
        if (event.type() == QEvent.MouseButtonDblClick
                and obj in getattr(self, "_hf_fields", {})):
            self._hf_picker(obj, self._hf_fields[obj])
            return True
        # Child widgets (canvas, LaTeX editor, slides list…) would take or
        # refuse a dropped presentation file themselves; catch it first.
        if (event.type() in (QEvent.DragEnter, QEvent.DragMove, QEvent.Drop)
                and self._drag_event(event)):
            return True
        return super().eventFilter(obj, event)

    def _hf_context_menu(self, field, apply, pos):
        menu = field.createStandardContextMenu()
        menu.addSeparator()
        ins = menu.addMenu("Insert")
        for label, token in self._HF_INSERTS:
            if label is None:
                ins.addSeparator()
                continue
            ins.addAction(
                label, lambda _=False, f=field, t=token, a=apply:
                self._hf_insert(f, t, a))
        menu.exec(field.mapToGlobal(pos))

    def _hf_insert(self, field, token, apply):
        field.insert(token)      # at the cursor
        apply()

    def _apply_frame_title(self):
        if not self._loading and self.slide.title != self.f_frame_title.text():
            self.slide.title = self.f_frame_title.text()
            self._touch_current()

    _FURNITURE = {"date": ("foot_left", "Date"),
                  "footer": ("foot_center", "Footer"),
                  "header": ("header", "Header")}

    def _edit_furniture(self, slot: str, frac) -> None:
        """Double-click on a footer box or the header on the slide: type
        its text in place (PowerPoint's placeholders). It is the same on
        every slide, as Header & Footer's Apply to All. The slide number
        opens the Header & Footer dialog."""
        if self._master_mode:
            return
        if slot == "number":
            self._header_footer_dialog()
            return
        attr, label = self._FURNITURE[slot]
        self._finish_edit()
        current = getattr(self.deck, attr)
        # An automatic date shows as it reads, not as LaTeX.
        shown = self._hf_example(current) if slot == "date" else ""
        shown = shown or current
        pr = self.scene.page_rect()
        rect = QRectF(pr.x() + frac.x() * pr.width(),
                      pr.y() + frac.y() * pr.height(),
                      frac.width() * pr.width(),
                      max(frac.height() * pr.height(), 26.0))
        ed = QLineEdit()
        ed.setText(shown)
        ed.setPlaceholderText(f"{label} — on every slide (LaTeX allowed)")
        ed.setAlignment({"date": Qt.AlignLeft, "footer": Qt.AlignHCenter,
                         "header": Qt.AlignLeft}[slot])
        ed.setStyleSheet("QLineEdit { background: #ffffff; color: #242424;"
                         " border: 1px solid #C43E1C; }")
        proxy = self.scene.addWidget(ed)
        proxy.setGeometry(rect)
        proxy.setZValue(1e6)
        done = {"v": False}

        def finish(commit: bool) -> None:
            if done["v"]:
                return
            done["v"] = True
            text = ed.text().strip()
            # The window may be gone by then (closed at once): only a live
            # proxy still on a scene is removed.
            QTimer.singleShot(0, lambda: self.scene.removeItem(proxy)
                              if shiboken6.isValid(proxy)
                              and proxy.scene() is not None else None)
            if not commit or text == shown.strip():
                return
            setattr(self.deck, attr, text)
            self._sync_top_fields()
            if slot == "header" and text and self.deck.plain_frames:
                self.statusBar().showMessage(
                    "The header shows with the theme's decorations on "
                    "(Design ▸ Decorations)", 6000)
            self._recompile_now()

        class _Keys(QObject):
            def eventFilter(self_, obj, ev):
                if ev.type() == QEvent.KeyPress and ev.key() == Qt.Key_Escape:
                    finish(False)
                    return True
                if ev.type() == QEvent.FocusOut:
                    finish(True)
                return False
        keys = _Keys(ed)
        ed.installEventFilter(keys)
        ed.returnPressed.connect(lambda: finish(True))
        self.view.setFocus()
        proxy.setFocus()
        ed.setFocus()
        ed.selectAll()
        self.statusBar().showMessage(
            f"{label}: Enter to apply to every slide, Esc to cancel", 5000)

    def _header_footer_dialog(self):
        """PowerPoint's Header & Footer: date, slide number and footer on
        every slide (Apply to All), where PowerPoint places them."""
        from .header_footer import HeaderFooterDialog
        dlg = HeaderFooterDialog(self.deck, self)
        if dlg.exec() != QDialog.Accepted:
            return
        changed = False
        for attr, val in dlg.values().items():
            if getattr(self.deck, attr) != val:
                setattr(self.deck, attr, val)
                changed = True
        if changed:
            self._sync_top_fields()
            act = self._pgnum_actions.get(self.deck.page_number)
            if act is not None:
                act.setChecked(True)
            self._recompile_now()

    def _apply_headfoot(self):
        if self._loading:
            return
        changed = False
        for widget, attr in ((self.f_header, "header"),
                             (self.f_foot_l, "foot_left"),
                             (self.f_foot_c, "foot_center"),
                             (self.f_foot_r, "foot_right")):
            if getattr(self.deck, attr) != widget.text():
                setattr(self.deck, attr, widget.text())
                changed = True
        if changed:
            self._recompile_now()

    def _refresh_latex(self):
        self._sync_layout_view()
        if getattr(self, "_autosave_on", False) and self.path is not None:
            self._autosave_timer.start()
        tex = serialize_deck(self.deck)
        if self._latex_overridden:
            # Manual-edit mode. Navigation and other incidental refreshes must
            # NOT clobber the hand-edited source — but an actual SLIDE edit
            # means the user wants the WYSIWYG to drive again, so regenerate
            # and leave manual mode (otherwise their slide change would never
            # reach the PDF). Detect a real edit by the deck's serialization
            # changing since manual mode began.
            if tex != self._deck_tex_at_override:
                self._latex_overridden = False
                self.latex_view.set_overridden(False)
                self.latex_view.set_source(tex)
                self.statusBar().showMessage(
                    "Slide edited — LaTeX regenerated from the slides "
                    "(manual LaTeX edits replaced)", 4000)
        else:
            self.latex_view.set_source(tex)
        self._schedule_compile()
        self._schedule_backdrop()
        if not self._loading and not self._restoring:
            self._undo_timer.start()   # debounced snapshot for undo

    def _regenerate_latex_from_slides(self):
        """Leave manual-edit mode: discard the hand-edited LaTeX and rebuild
        the source from the WYSIWYG slides."""
        self._latex_overridden = False
        self.latex_view.set_overridden(False)
        self.latex_view.set_source(serialize_deck(self.deck))
        self._schedule_compile()
        self.statusBar().showMessage("LaTeX regenerated from the slides", 3000)

    def _resync_latex_after_deck_replace(self):
        """A fresh / reverted deck (open, new, import, undo): the manual LaTeX
        edits belonged to the previous deck, so drop override mode and re-sync
        the source to the new deck."""
        self._latex_overridden = False
        if hasattr(self, "latex_view"):
            self.latex_view.set_overridden(False)
            self.latex_view.set_source(serialize_deck(self.deck))

    # ---------------- undo / redo ----------------
    def _reset_history(self):
        self._history = [deck_to_json(self.deck)]
        self._hist_index = 0
        # Any new / opened presentation means work: leave the start page.
        if hasattr(self, "_right_stack"):
            self.hide_start_page()
        # A fresh / just-opened presentation counts as saved.
        self._saved_snapshot = self._history[0]
        self._update_undo_actions()
        # A fresh deck (open / new / import / template) — drop any manual LaTeX
        # override and re-sync the source to it.
        self._resync_latex_after_deck_replace()

    def _capture_state(self):
        if self._restoring:
            return
        cur = deck_to_json(self.deck)
        if self._history and cur == self._history[self._hist_index]:
            return
        del self._history[self._hist_index + 1:]      # drop redo tail
        self._history.append(cur)
        if len(self._history) > 200:                  # cap memory
            self._history.pop(0)
        self._hist_index = len(self._history) - 1
        self._update_undo_actions()

    def _flush_pending_capture(self):
        if self._undo_timer.isActive():
            self._undo_timer.stop()
            self._capture_state()

    def _undo(self):
        self._flush_pending_capture()
        if self._hist_index > 0:
            self._hist_index -= 1
            self._restore(self._history[self._hist_index])

    def _redo(self):
        self._flush_pending_capture()
        if self._hist_index < len(self._history) - 1:
            self._hist_index += 1
            self._restore(self._history[self._hist_index])

    def _restore(self, snapshot):
        self._restoring = True
        try:
            self.deck = deck_from_json(snapshot)
            if not self.deck.slides:
                self.deck.slides = [Slide()]
            self.current = min(self.current, len(self.deck.slides) - 1)
            self._reload_all()
            self._resync_latex_after_deck_replace()
        finally:
            self._restoring = False
        self._update_undo_actions()
        if tectonic_available():
            self._auto_timer.stop()
            self._start_compile()

    def _update_undo_actions(self):
        if hasattr(self, "act_undo"):
            self.act_undo.setEnabled(self._hist_index > 0)
            self.act_redo.setEnabled(self._hist_index < len(self._history) - 1)

    def _update_title(self):
        name = self.path.name if self.path else "Untitled"
        self.setWindowTitle(f"kSlide {version_string()} — {name}")
        if getattr(self, "_title_bar", None) is not None:
            # As kTeX's title bar: "kSlide vN — name".
            stem = self._deck_stem(self.path) if self.path else "Presentation"
            self._title_bar.set_name(f"kSlide {version_string()} — {stem}")
        if getattr(self, "_pdf_window", None) is not None:
            self._pdf_window.setWindowTitle(f"{self.windowTitle()} — PDF")

    # ---------------- auto-compile ----------------
    def _schedule_compile(self):
        """Debounce: (re)start the timer so a compile fires shortly after
        the last change. Skipped while bulk-loading or when auto-compile off."""
        if (not self._loading and self._auto_compile
                and self._layout_mode != LAYOUT_VISUAL
                and tectonic_available()):
            self._auto_timer.start()

    def _auto_icon(self):
        """The refresh-toggle icon: green circular arrow when auto-compile is
        on, struck-through when off."""
        return (icons.auto_compile_on() if self._auto_compile
                else icons.auto_compile_off())

    def _toggle_auto_compile(self, on):
        self._auto_compile = on
        QSettings("kherveDOC", "KherveSlide").setValue("auto_compile", on)
        if hasattr(self, "act_auto"):
            self.act_auto.setIcon(self._auto_icon())
        if on:
            self._schedule_compile()
        else:
            self._auto_timer.stop()
        self.statusBar().showMessage(
            "Auto-compile ON" if on else "Auto-compile OFF — use the play "
            "button to compile", 3000)

    def _toggle_skip_images(self, on):
        self._skip_images = on
        QSettings("kherveDOC", "KherveSlide").setValue("skip_images", on)
        self.statusBar().showMessage(
            "Skip images ON — faster compiles (placeholders shown)"
            if on else "Skip images OFF — pictures included", 3000)
        if tectonic_available() and self._layout_mode != LAYOUT_VISUAL:
            self._auto_timer.stop()
            self._start_compile()

    def _start_compile(self):
        if not tectonic_available():
            return
        # Guard on "a worker object exists" — not isRunning(), which is
        # still False in the gap between start() and the thread actually
        # entering run(); replacing the worker in that gap GC's it mid-run.
        if self._worker is not None:
            self._compile_pending = True   # coalesce: run again when done
            return
        # Compile what's in the LaTeX editor (so manual edits take effect).
        tex = self.latex_view.source()
        workdir = Path(tempfile.gettempdir()) / "kherveslide_build"
        src_dir = self.path.parent if self.path else None
        self._downloaded_this_run = False
        self._set_compile_status("Compiling…", "busy")
        worker = _CompileWorker(tex, workdir, src_dir, self._skip_images)
        # What this PDF was made from, so a slideshow can reuse it.
        self._compiling = (tex, self._skip_images)
        from .pdf_frame import PageSource
        self._compiling_source = PageSource(None, list(self.deck.slides))
        self._compile_gen = getattr(self, "_pdf_gen", 0)
        worker.done.connect(self._on_compiled)
        worker.line.connect(self._on_compile_line)
        worker.finished.connect(self._on_worker_finished)
        self._worker = worker
        worker.start()

    def _set_compile_status(self, text, kind="idle"):
        """Update the permanent right-side indicator. kind: busy | ok | err."""
        color = {"busy": "#C04F15", "ok": "#3B7D23",
                 "err": "#C00000"}.get(kind, "#444444")
        self._status_state.setStyleSheet(f"padding:0 10px; color:{color};")
        self._status_state.setText(text)

    def _on_compile_line(self, line):
        # tectonic prints "note: downloading <resource>" the first time a
        # package/bundle isn't cached — surface that on the status bar.
        low = line.lower()
        if "downloading" in low or "fetching" in low:
            self._downloaded_this_run = True
            self._set_compile_status("Downloading packages…", "busy")

    @staticmethod
    def _clean_log(log):
        # Drop the harmless, scary-looking xdvipdfmx/fontconfig warning on
        # Windows (no fontconfig config file) — it doesn't affect output.
        return "\n".join(
            ln for ln in (log or "").splitlines()
            if "Fontconfig error" not in ln)

    def _blank_pdf(self) -> None:
        """A new or newly opened presentation starts with an empty PDF
        frame — never the previous presentation's pages — and a compile
        still running for the previous one is ignored when it ends."""
        self._pdf_gen = getattr(self, "_pdf_gen", 0) + 1
        self._last_pdf = None
        self._frame_source = None
        for v in (getattr(self, "pdf_view", None),
                  getattr(self, "pdf_nav", None)):
            if v is not None and hasattr(v, "clear"):
                v.clear()
        old = getattr(self, "_thumb_pdf", None)
        self._thumb_pdf = None
        if old is not None:
            old[0].close()
            old[0].deleteLater()
            old[1].deleteLater()

    def _keep_frame_source(self, pdf: Path) -> None:
        """Keep this compile's pages for the PDF frame (a copy: the next
        compile overwrites the file), the previous ones behind them for
        slides it left out (hidden)."""
        import shutil
        src = getattr(self, "_compiling_source", None)
        if src is None:
            return
        self._frame_n = getattr(self, "_frame_n", 0) + 1
        keep = Path(tempfile.gettempdir()) / "kherveslide_frame" / \
            f"src_{os.getpid()}_{self._frame_n % 3}.pdf"
        keep.parent.mkdir(parents=True, exist_ok=True)
        try:
            shutil.copyfile(pdf, keep)
        except OSError:
            return
        src.pdf = keep
        old = getattr(self, "_frame_source", None)
        if old is not None:
            old.older = None              # two compiles deep is enough
        src.older = old
        self._frame_source = src

    def _refresh_pdf_frame(self) -> None:
        """Show the presentation as it is now in the PDF frame, from the
        pages already compiled (pdf_frame.py) — at once, before the next
        compile makes the real pages."""
        src = getattr(self, "_frame_source", None)
        if src is None or self._master_mode or not hasattr(self, "pdf_nav"):
            return
        from . import pdf_frame
        self._frame_out = getattr(self, "_frame_out", 0) + 1
        out = Path(tempfile.gettempdir()) / "kherveslide_frame" / \
            f"frame_{os.getpid()}_{self._frame_out % 2}.pdf"
        try:
            made = pdf_frame.build(self.deck.slides, src, out)
        except Exception:
            made = None
        if made is None:
            return
        self.pdf_nav.show_pdf(made)
        keep = {r for r in self.pdf_nav.selected
                if 0 <= r < len(self.deck.slides)}
        self.pdf_nav.select_pages(keep or {self.current})
        self.pdf_nav.set_highlight(self.current)

    def _on_compiled(self, result):
        if getattr(self, "_compile_gen", 0) != getattr(self, "_pdf_gen", 0):
            return          # compiled for the presentation shown before
        if result.ok and result.pdf_path:
            self._last_pdf = (getattr(self, "_compiling", None),
                              Path(result.pdf_path))
        self.console.setPlainText(self._clean_log(result.log))
        if latex_fonts.forget_missing():   # the compile fetched a box's font
            self.scene.update()
        if result.ok and result.pdf_path:
            self.pdf_view.show_pdf(Path(result.pdf_path))
            self._keep_frame_source(Path(result.pdf_path))
            self._refresh_pdf_frame()
            self._load_thumb_pdf(Path(result.pdf_path))
            self._check_text_against_pdf()
            if self._downloaded_this_run:
                self._set_compile_status("Compiled ✓ · packages cached", "ok")
            else:
                self._set_compile_status("Compiled ✓", "ok")
        else:
            self._set_compile_status("Compile failed ✗", "err")
            self.statusBar().showMessage("Compile failed — see Console tab")

    def _check_text_against_pdf(self) -> None:
        """As kTeX: read where TeX really put each text box's lines on this
        slide's PDF page and hand it to the canvas, which moves its text
        onto TeX's baseline and flags a box whose text overflows or wraps
        differently. Only with a PDF of the slides exactly as they are."""
        from . import text_check
        from .canvas import TextBoxItem
        items = [it for it in getattr(self, "_items", [])
                 if isinstance(it, TextBoxItem)]
        for it in items:
            it.set_pdf_check(None)
        last = getattr(self, "_last_pdf", None)
        if (not items or not last or self._master_mode or last[0] is None
                or last[0][0] != self.latex_view.source()
                or not last[1].exists()
                or self.deck.slides[self.current].hidden):
            return
        pw, ph = self.scene.page_w, self.scene.page_h
        boxes = []
        for it in items:
            r = it.scene_rect()
            boxes.append((it, (r.x() / pw, r.y() / ph, r.width() / pw,
                               r.height() / ph), it.obj.text))
        lines = text_check.page_lines(last[1],
                                      self._pdf_page_of(self.current))
        checks = text_check.assign(lines, boxes)
        for it, rect, _t in boxes:
            c = checks.get(it)
            if c is not None and c.count:
                it.set_pdf_check(c, text_check.overflows(c, rect))

    def _load_thumb_pdf(self, path: Path) -> None:
        """Keep the compiled PDF (read into memory, so the next compile can
        overwrite the file) and redraw the slide thumbnails from it."""
        try:
            from PySide6.QtCore import QBuffer, QByteArray
            from PySide6.QtPdf import QPdfDocument
            data = path.read_bytes()
        except (ImportError, OSError):
            return
        buf = QBuffer(self)
        buf.setData(QByteArray(data))
        buf.open(QBuffer.ReadOnly)
        doc = QPdfDocument(self)
        doc.load(buf)
        old = self._thumb_pdf
        self._thumb_pdf = (doc, buf)
        if old is not None:
            old[0].close()
            old[0].deleteLater()
            old[1].deleteLater()
        self.nav.refresh_icons(self.deck)

    def pdf_page_pixmap(self, index: int, width: int):
        """Slide *index* as the compiled PDF shows it, *width* px wide, or
        None when there is no PDF for the slides as they are now (none yet,
        or slides added / removed since the last compile)."""
        if self._thumb_pdf is None or getattr(self, "_master_mode", False):
            return None
        doc = self._thumb_pdf[0]
        shown = sum(1 for sl in self.deck.slides if not sl.hidden)
        if doc.pageCount() != shown or not (
                0 <= index < len(self.deck.slides)) \
                or self.deck.slides[index].hidden:
            return None
        page = self._pdf_page_of(index)
        pt = doc.pagePointSize(page)
        if pt.width() <= 0:
            return None
        from PySide6.QtCore import QSize
        from .canvas import thumbnail_dpr
        img = doc.render(page, QSize(width,
                                     round(width * pt.height() / pt.width())))
        if img.isNull():
            return None
        pm = QPixmap.fromImage(img)
        pm.setDevicePixelRatio(thumbnail_dpr())
        return pm

    def _on_worker_finished(self):
        # Runs after the thread's run() has returned, so it's safe to drop
        # the reference here (never inside the cross-thread done handler).
        worker = self._worker
        self._worker = None
        if worker is not None:
            worker.deleteLater()
        if self._compile_pending:
            self._compile_pending = False
            self._start_compile()

    # ---------------- offline package download ----------------
    def _maybe_autodownload_packages(self):
        """On first launch, pre-fetch the TeX packages in the background so
        compiling is fast and works offline — done by default, once."""
        settings = QSettings("kherveDOC", "KherveSlide")
        # v2 key: the v1 download used a generic bundle that missed beamer
        # themes/textpos/tikz, so re-warm with the kSlide-specific set.
        if settings.value("offline_packages_v2", False, type=bool):
            return
        if getattr(sys, "frozen", False):
            # The installer ships every package kSlide uses (seeded into
            # tectonic's cache at start-up): nothing to warm, and the probe
            # compiles only kept a new install busy for its first minute.
            settings.setValue("offline_packages_v2", True)
            return
        if not tectonic_available():
            return
        self._download_packages(auto=True)

    def _download_packages(self, auto=False):
        if self._dl_worker is not None:
            return
        if not tectonic_available():
            QMessageBox.warning(self, "Download", "tectonic is not available.")
            return
        self.console.appendPlainText(
            "Pre-downloading LaTeX packages for fast offline compiling…")
        if not auto:
            self.left_tabs.setCurrentWidget(self.console)
        self.statusBar().showMessage("Downloading LaTeX packages…")
        self._dl_auto = auto
        self._dl_worker = _DownloadWorker()
        self._dl_worker.line.connect(self.console.appendPlainText)
        self._dl_worker.done.connect(self._on_download_done)
        self._dl_worker.finished.connect(self._on_dl_finished)
        self._dl_worker.start()

    def _on_download_done(self, ok):
        self.statusBar().showMessage(
            "LaTeX packages ready (offline)" if ok else "Package download failed")
        auto = getattr(self, "_dl_auto", False)
        if ok or auto:
            # The automatic warm-up runs once, whatever its result: the
            # installer already ships the packages, and repeating a failed
            # warm-up on every launch kept the app busy compiling probes
            # (dozens of tectonic runs) each time it opened. Compiler ▸
            # Download offline bundle still retries by hand.
            QSettings("kherveDOC", "KherveSlide").setValue(
                "offline_packages_v2", True)
        if ok:
            self.console.appendPlainText(
                "✓ Offline LaTeX packages are ready — you can now compile to "
                "PDF without an internet connection.")
            if not auto:
                QMessageBox.information(
                    self, "Offline LaTeX packages",
                    "All LaTeX packages have been downloaded.\n\n"
                    "kSlide can now compile to PDF fully offline.")
        else:
            self.console.appendPlainText(
                "✗ Package download failed — check your internet connection "
                "and try again.")
            if not auto:
                QMessageBox.warning(
                    self, "Offline LaTeX packages",
                    "The download did not complete. Check your internet "
                    "connection and try again.")

    # ---------------- compiler menu ----------------
    def _update_bundle_action_label(self):
        """Say on the menu item whether the offline packages are there."""
        from .compiler import tectonic_cache_size_mb
        try:
            mb = tectonic_cache_size_mb() if tectonic_available() else 0.0
        except Exception:
            mb = 0.0
        self.act_download_bundle.setText(
            f"Download offline bundle  \u2714 ({mb:.0f} MB cached)" if mb > 5
            else "Download offline bundle\u2026")

    def _open_tectonic_cache(self):
        from .compiler import _tectonic_cache_dir
        d = _tectonic_cache_dir() if tectonic_available() else None
        if d is None:
            QMessageBox.information(
                self, "Package cache",
                "tectonic has no package cache yet — compile once or use "
                "Compiler \u25b8 Download offline bundle.")
            return
        d.mkdir(parents=True, exist_ok=True)
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(d)))

    def compiler_status(self) -> dict:
        """What the Compiler status window shows: where tectonic is, its
        version, the package cache and whether it compiles offline."""
        from . import offline
        from .compiler import _find_tectonic, _tectonic_cache_dir, \
            tectonic_cache_size_mb
        st = {"path": _find_tectonic(), "bundled": False, "version": "",
              "cache": None, "cache_mb": 0.0, "offline": False}
        if st["path"] is None:
            return st
        st["bundled"] = bool(getattr(sys, "frozen", False)) and \
            Path(st["path"]).parent == Path(getattr(sys, "_MEIPASS", ""))
        try:
            kw: dict = dict(capture_output=True, text=True, timeout=15)
            if sys.platform == "win32":
                kw["creationflags"] = subprocess.CREATE_NO_WINDOW
            st["version"] = subprocess.run(
                [st["path"], "--version"], **kw).stdout.strip()
        except Exception:
            st["version"] = "(did not run)"
        st["cache"] = _tectonic_cache_dir()
        st["cache_mb"] = tectonic_cache_size_mb()
        st["offline"] = offline.packages_cached()
        return st

    def show_compiler_status(self):
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            st = self.compiler_status()
        finally:
            QApplication.restoreOverrideCursor()
        if st["path"] is None:
            rows = [("Engine", "<b style='color:#b91c1c'>tectonic not found"
                     "</b> — reinstall kSlide, or install tectonic and "
                     "put it on the PATH.")]
        else:
            where = ("bundled with kSlide" if st["bundled"]
                     else st["path"])
            ok = ("<b style='color:#15803d'>Yes</b> — slides compile "
                  "without internet") if st["offline"] else (
                  "<b style='color:#C04F15'>Not yet</b> — click Download "
                  "offline bundle (needs internet once)")
            rows = [("Engine", f"{st['version'] or 'tectonic'}"),
                    ("Location", where),
                    ("Package cache", str(st["cache"] or "—")),
                    ("Cache size", f"{st['cache_mb']:.0f} MB"),
                    ("Offline ready", ok),
                    ("Last compile", self._status_state.text() or "—")]
        html = "<table cellspacing=6>" + "".join(
            f"<tr><td><b>{k}</b></td><td>{v}</td></tr>" for k, v in rows
        ) + "</table>"
        box = QMessageBox(self)
        box.setWindowTitle("Compiler status")
        box.setTextFormat(Qt.RichText)
        box.setText(html)
        dl = box.addButton("Download offline bundle\u2026",
                           QMessageBox.ActionRole)
        box.addButton(QMessageBox.Close)
        dl.setEnabled(st["path"] is not None)
        box.exec()
        if box.clickedButton() is dl:
            self._download_packages()

    def _on_dl_finished(self):
        worker = self._dl_worker
        self._dl_worker = None
        if worker is not None:
            worker.deleteLater()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.view.fit_mode:
            self.view.fit_to_window()
        self._place_backstage()

    # ---------------- File: PowerPoint's backstage ----------------
    def show_backstage(self, page: str = "Home") -> None:
        """File: the backstage over the window, under the title bar."""
        from .backstage import Backstage
        from .examples import example_names
        bs = getattr(self, "_backstage", None)
        if bs is None:
            ov = self.overleaf
            cmd = {
                "new": self._new_deck, "open": self._open_deck,
                "open_path": self.open_path,
                "template": self._new_from_template,
                "example": self.open_example,
                "import_pptx": self._import_pptx,
                "save": self._save_deck, "save_as": self._save_deck_as,
                "print": self._print, "close": self.close,
                "show_folder": self._open_file_location,
                "history": self._show_history,
                "header_footer": self._header_footer_dialog,
                "export_pdf": self._export_pdf,
                "export_zip": self._export_zip,
                "export_pptx": self._export_pptx,
                "export_tex": self._export_tex, "git_push": self._share_push,
                "overleaf_sync": ov.sync, "overleaf_send": ov.send,
                "overleaf_get": ov.get, "overleaf_open": ov.open,
                "overleaf_setup": ov.setup, "overleaf_link": ov.link,
                "overleaf_zip": ov.download_zip,
                "overleaf_zip_get": ov.get_zip,
            }
            bs = Backstage(cmd, recent=self._recent_files,
                           templates=self.store.all_names,
                           examples=example_names, info=self._backstage_info,
                           accent="#ED6C47" if self._dark else "#C43E1C",
                           dark=self._dark, thumbs=self._start_thumb,
                           parent=self)
            self._backstage = bs
        self._place_backstage()
        bs.open_view(page)

    def _place_backstage(self) -> None:
        bs = getattr(self, "_backstage", None)
        if bs is None:
            return
        top = 0
        tb = getattr(self, "_title_bar", None)
        if tb is not None and tb.isVisible():
            top = tb.mapTo(self, QPoint(0, tb.height())).y()
        bs.setGeometry(0, top, self.width(), self.height() - top)

    def _backstage_info(self) -> list[tuple[str, str]]:
        """File > Info: about the open presentation."""
        from .model import slide_theme
        d = self.deck
        shown = sum(1 for s in d.slides if not s.hidden)
        rows = [("Presentation", self._deck_stem(self.path) if self.path
                 else "Untitled (not saved yet)"),
                ("Location", str(self.path.parent) if self.path else "—"),
                ("Slides", f"{len(d.slides)}"
                 + (f" ({len(d.slides) - shown} hidden)"
                    if shown != len(d.slides) else "")),
                ("Title", d.title or "—"), ("Author", d.author or "—"),
                ("Theme", slide_theme(d.theme)),
                ("Changes", "Unsaved changes" if self.has_unsaved_changes()
                 else "All saved")]
        if self.path and self.path.exists():
            import time as _t
            st = self.path.stat()
            rows.append(("Modified", _t.strftime(
                "%d %b %Y %H:%M", _t.localtime(st.st_mtime))))
            rows.append(("Size", f"{st.st_size / 1024:.0f} KB"))
        link = self.overleaf.linked()
        rows.append(("Overleaf", link or "Not linked"))
        return rows

    def closeEvent(self, event):
        # Don't tear down while a worker thread is still running.
        self._auto_timer.stop()
        if self._worker is not None:
            self._worker.wait(4000)
        if self._dl_worker is not None:
            self._dl_worker.wait(2000)
        if self._pdf_window is not None:
            self._pdf_window.close_quietly()
            self._pdf_window = None
        if getattr(self, "_mcp_bridge", None) is not None:
            self._mcp_bridge.stop()
        if getattr(self, "_slideshow", None) is not None:
            self._slideshow.end()
        self._bd_timer.stop()
        if self._bd_worker is not None:
            self._bd_worker.wait(4000)
        if self.updater is not None:
            self.updater.wait(3000)
        if self in SlideWindow._extra_windows:
            SlideWindow._extra_windows.remove(self)
        super().closeEvent(event)

    # ---------------- in-place editing ----------------
    def _on_double_click(self, item):
        if isinstance(item, TextBoxItem):
            if self._edit_equation_item(item):
                return
            self._edit_text_item(item)
        elif isinstance(item, VideoBoxItem):
            self._edit_video(item)
        elif isinstance(item.obj, SlideShape):
            self._edit_shape_text(item)
        elif isinstance(item, PictureBoxItem):
            if not (item.obj.path or "").strip():
                # An empty picture placeholder: choose the image (an empty
                # path made Path(".").with_suffix raise, so nothing opened).
                self._pick_image_for(item)
                return
            # A drawing or a chemical structure reopens the editor that
            # made it (its source sits next to the picture).
            from .drawing_dialog import drawing_source_for
            p = Path(item.obj.path or "")
            if self._ktex is not None and self._ktex.edit_item(item):
                pass
            elif p.with_suffix(".flow.json").exists():
                self._add_flowchart(item)
            elif p.with_suffix(".chemfig").exists():
                self._add_chem_structure(item)
            elif item.obj.path and drawing_source_for(p) is not None:
                self._edit_drawing(item)
            else:
                self._edit_picture(item)

    def _edit_equation_item(self, item) -> bool:
        """A box holding nothing but maths is painted as a rendered equation,
        so double-clicking it should reopen the editor that built it rather
        than dropping the user into raw LaTeX — the chemistry editor for a
        \\ce{} reaction. Returns True if handled."""
        inner = _math_only(item.obj.text)
        if inner is None:
            return False
        from . import chemistry
        from .equation_editor import ChemistryEditorDialog, EquationEditorDialog
        body = chemistry.unwrap_ce(inner)
        if body is not None:
            dlg = ChemistryEditorDialog(self, initial_latex=body)
        else:
            dlg = EquationEditorDialog(self, initial_latex=inner)
        if dlg.exec() and dlg.latex():
            self._commit_obj_text(item, rewrap_math(item.obj.text, dlg.latex()))
            self._touch_current()
        return True

    def _edit_picture(self, item=None):
        item = item or self._selected_item()
        if item is None or not isinstance(item.obj, SlidePicture):
            return
        from .picture_editor import PictureEditDialog
        dlg = PictureEditDialog(item.obj, self)
        if not dlg.exec():
            return
        o = item.obj
        o.path = dlg.path
        o.crop_l, o.crop_t, o.crop_r, o.crop_b = dlg.crop
        o.rotation = dlg.rotation
        o.opacity = dlg.opacity
        for name, value in dlg.effects.items():
            setattr(o, name, value)
        item._pix_path = None        # force pixmap reload if path changed
        item.prepareGeometryChange()  # glow/reflection change the bounds
        item.update()
        self._touch_current()

    # ── the Examples tab (as kTeX's): a gallery per category ──────────
    def _build_examples_tab(self, rb, A):
        from .examples import EXAMPLES, example_categories
        from .ribbon import menu_action
        descs = {n: d for n, d, _f in EXAMPLES}
        ex = rb.add_tab("Examples")
        start = A(icons.file_new, "Blank", self._new_deck)
        start.setToolTip("A new, empty presentation")
        welcome = A(icons.welcome_icon, "Welcome", self.show_welcome)
        welcome.setToolTip("The Welcome page: themes, examples and recent "
                           "files")
        ex.add_group("Start", large=[start, welcome])
        buttons = []
        for cat, names in example_categories():
            m = QMenu(self)
            m.aboutToShow.connect(
                lambda m=m, names=names: self._fill_example_gallery(
                    m, names, descs))
            a = menu_action(icons.example_gallery(cat),
                            cat.replace("&", "&&"), m, self)
            a.setToolTip(f"{cat}: {len(names)} example presentation"
                         f"{'s' if len(names) != 1 else ''} — "
                         + ", ".join(names))
            self._themed_icons.append(
                (a, lambda c=cat: icons.example_gallery(c)))
            buttons.append(a)
        ex.add_group("Example presentations", large=buttons)

    def _fill_example_gallery(self, menu, names, descs):
        """A grid of pictures of the examples (built on first open)."""
        if menu.actions():
            return
        from PySide6.QtWidgets import QListWidget, QListWidgetItem, \
            QWidgetAction
        from PySide6.QtCore import QSize
        lw = QListWidget()
        lw.setViewMode(QListWidget.IconMode)
        lw.setIconSize(QSize(176, 99))
        lw.setGridSize(QSize(196, 140))
        lw.setResizeMode(QListWidget.Adjust)
        lw.setMovement(QListWidget.Static)
        lw.setWordWrap(True)
        lw.setStyleSheet("QListWidget { border:none; background:white; }"
                         " QListWidget::item:hover { background:#FBE3D6; }")
        for n in names:
            pm = self._start_thumb("example", n)
            it = QListWidgetItem(QIcon(pm) if pm is not None else QIcon(), n)
            it.setToolTip(f"<b>{n}</b><br>{descs.get(n, '')}")
            it.setData(Qt.UserRole, n)
            lw.addItem(it)
        cols = min(4, len(names))
        rows = (len(names) + cols - 1) // cols
        lw.setFixedSize(cols * 196 + 28, rows * 140 + 12)

        def chosen(item):
            menu.close()
            self.open_example(item.data(Qt.UserRole))
        lw.itemClicked.connect(chosen)
        wa = QWidgetAction(menu)
        wa.setDefaultWidget(lw)
        menu.addAction(wa)

    # ── kTeX's Box (Insert ▸ Box) and its Box tab ─────────────────────
    def _box_insert_action(self):
        m = QMenu(self)
        for k, (name, col) in CALLOUT_KINDS.items():
            text = ("Custom name and colour…" if k == "custom" else name)
            m.addAction(icons.callout_box(col), text,
                        lambda k=k: self._insert_box(k))
        a = self._rb_act(icons.callout_box, "Box",
                         lambda: self._insert_box("note"))
        a.setProperty("ribbon_menu", m)
        a.setToolTip("A coloured box with a title: Note, Tip, Information, "
                     "Important, Warning, Danger, Key points or your own")
        return a

    def _insert_box(self, kind):
        name, _col = CALLOUT_KINDS[kind]
        title, colour = "", ""
        if kind == "custom":
            got = self._box_name_colour_dialog(name, CALLOUT_KINDS[kind][1])
            if got is None:
                return
            title, colour = got
        obj = SlideText(text="Type here", block=f"box:{kind}",
                        block_title=title, block_color=colour,
                        w=0.45, h=0.25)
        self._place_stacked(obj)
        self.slide.objects.append(obj)
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _box_name_colour_dialog(self, title, colour):
        from PySide6.QtWidgets import (QDialog, QDialogButtonBox,
                                       QFormLayout, QLineEdit, QPushButton,
                                       QColorDialog)
        dlg = QDialog(self)
        dlg.setWindowTitle("Box name and colour")
        form = QFormLayout(dlg)
        name = QLineEdit(title)
        state = {"c": colour}
        btn = QPushButton()

        def paint():
            btn.setText(state["c"])
            btn.setStyleSheet(f"background:{state['c']}; color:white;")

        def pick():
            c = QColorDialog.getColor(QColor(state["c"]), dlg, "Box colour")
            if c.isValid():
                state["c"] = c.name().upper()
                paint()
        btn.clicked.connect(pick)
        paint()
        form.addRow("Name", name)
        form.addRow("Colour", btn)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(dlg.accept); bb.rejected.connect(dlg.reject)
        form.addRow(bb)
        if not dlg.exec():
            return None
        return name.text().strip(), state["c"]

    def _sel_box(self):
        item = self._selected_item()
        if item is None or not callout_kind(item.obj):
            return None
        return item

    def _box_set(self, **fields):
        item = self._sel_box()
        if item is None:
            return
        for k, v in fields.items():
            setattr(item.obj, k, v)
        item.update()
        self._touch_current()

    def _box_title(self):
        item = self._sel_box()
        if item is None:
            return
        from PySide6.QtWidgets import QInputDialog
        text, ok = QInputDialog.getText(self, "Box title",
                                        "The text in the box's title bar:",
                                        text=callout_title(item.obj))
        if ok:
            self._box_set(block_title=text.strip())

    def _box_style(self):
        item = self._sel_box()
        if item is None:
            return
        got = self._box_name_colour_dialog(callout_title(item.obj),
                                           callout_color(item.obj))
        if got is not None:
            self._box_set(block_title=got[0], block_color=got[1])

    def _box_colour(self):
        item = self._sel_box()
        if item is None:
            return
        from PySide6.QtWidgets import QColorDialog
        c = QColorDialog.getColor(QColor(callout_color(item.obj)), self,
                                  "Box colour")
        if c.isValid():
            self._box_set(block_color=c.name().upper())

    def _box_kind(self, kind):
        # A new kind takes the kind's own name and colour.
        self._box_set(block=f"box:{kind}", block_title="", block_color="")

    def _box_remove(self):
        """Remove the box, keep its text."""
        self._box_set(block="", block_title="", block_color="")

    def _build_box_tab(self, rb, A):
        bt = rb.add_contextual_tab("Box", "callout")
        self._box_tab = bt
        kinds = []
        for k, (name, col) in CALLOUT_KINDS.items():
            a = QAction(icons.callout_box(col), name, self)
            a.setToolTip(f"Make this a {name} box")
            a.triggered.connect(lambda _=False, k=k: self._box_kind(k))
            kinds.append(a)
        bt.add_group("Type", rows=[kinds[0:3], kinds[3:6], kinds[6:]],
                     text=True)
        style = A(icons.callout_box, "Name && Colour…", self._box_style)
        style.setToolTip("Change the box's name and colour")
        title = A(icons.picture_edit, "Title…", self._box_title)
        title.setToolTip("The text in the box's title bar")
        colour = A(icons.shape_fill, "Colour…", self._box_colour)
        colour.setToolTip("Any colour for this box (frame, title bar and "
                          "tint)")
        bt.add_group("Style", large=[style], rows=[[title], [colour]],
                     text=True)
        bt.add_group("Arrange", large=[
            A(icons.to_front, "Bring Forward", lambda: self._zorder("raise")),
            A(icons.to_back, "Send Backward", lambda: self._zorder("lower"))])
        remove = A(icons.box_remove, "Remove box", self._box_remove)
        remove.setToolTip("Remove the box, keep its text")
        delete = A(icons.delete_box, "Delete box", self._delete_selected)
        delete.setToolTip("Delete the box and its text (Ctrl+Z brings it "
                          "back)")
        bt.add_group("Box", rows=[[remove], [delete]], text=True)

    # ── Picture Format: kTeX's Picture tab, on a slide ────────────────
    def _build_picture_tab(self, pf, A, arrange_btn):
        from .ribbon import menu_action

        def menu(items):
            m = QMenu(self)
            m.setToolTipsVisible(True)
            for it in items:
                if it is None:
                    m.addSeparator()
                elif isinstance(it[1], list):
                    m.addMenu(menu(it[1])).setText(it[0])
                else:
                    m.addAction(it[0], it[1])
            return m

        def setter(**kw):
            return lambda: self._pic_set(**kw)

        pct = lambda v: f"{'+' if v > 0 else ''}{v}%"  # noqa: E731
        corrections = menu([
            ("Brightness", [(pct(v), setter(brightness=v / 100))
                            for v in (-40, -20, 0, 20, 40)]),
            ("Contrast", [(pct(v), setter(contrast=v / 100))
                          for v in (-40, -20, 0, 20, 40)]),
            ("Sharpen / Soften", [
                ("Soften 50%", setter(sharpness=-0.5)),
                ("Soften 25%", setter(sharpness=-0.25)),
                ("None", setter(sharpness=0.0)),
                ("Sharpen 25%", setter(sharpness=0.25)),
                ("Sharpen 50%", setter(sharpness=0.5))]),
            None,
            ("Picture Corrections Options…", self._edit_picture),
            ("Reset Corrections", setter(brightness=0.0, contrast=0.0,
                                         sharpness=0.0)),
        ])
        color = menu([
            ("Saturation", [(f"{v}%", setter(saturation=v / 100))
                            for v in (0, 33, 66, 100, 150, 200)]),
            ("Temperature", [(t, setter(temperature=v)) for t, v in (
                ("Cooler", -0.5), ("Normal", 0.0), ("Warmer", 0.5))]),
            None,
            ("Grayscale", setter(recolor="grayscale")),
            ("Sepia", setter(recolor="sepia")),
            ("Washout", setter(recolor="washout")),
            ("Black and white", setter(recolor="bw")),
            ("Duotone", setter(recolor="duotone")),
            None,
            ("No Recolor", setter(recolor="")),
            ("Picture Color Options…", self._edit_picture),
        ])
        artistic = menu([(t, setter(artistic=k)) for k, t in (
            ("", "None"), ("blur", "Blur"), ("pencil", "Pencil Sketch"),
            ("line_drawing", "Line Drawing"), ("mosaic", "Mosaic"),
            ("posterize", "Posterize"), ("emboss", "Emboss"),
            ("glow_edges", "Glowing Edges"),
            ("watercolor", "Watercolour"))])
        transp = menu([(f"{v}%", setter(opacity=1 - v / 100))
                       for v in (0, 15, 30, 50, 65, 80, 95)]
                      + [None,
                         ("Fade from the left", setter(fade="left")),
                         ("Fade from the right", setter(fade="right")),
                         ("Fade from the top", setter(fade="top")),
                         ("Fade from the bottom", setter(fade="bottom")),
                         ("Fade towards the edges", setter(fade="radial")),
                         ("No Fade", setter(fade="")),
                         None,
                         ("Picture Transparency Options…",
                          self._edit_picture)])
        border = menu(
            [("No Outline", setter(border_color="")), None]
            + [(t, setter(border_width=w, _need_border=True)) for t, w in (
                ("Thin (¾ pt)", 0.75), ("Medium (1½ pt)", 1.5),
                ("Thick (3 pt)", 3.0), ("Very thick (6 pt)", 6.0))]
            + [None]
            + [(n, setter(border_color=c)) for c, n in (
                ("#000000", "Black"), ("#808080", "Grey"),
                ("#FFFFFF", "White"), ("#4472C4", "Blue"),
                ("#70AD47", "Green"), ("#C00000", "Red"),
                ("#ED7D31", "Orange"))]
            + [None, ("Dashes", [
                ("Solid", setter(border_style="solid")),
                ("Dashed", setter(border_style="dashed")),
                ("Dotted", setter(border_style="dotted"))])])
        effects = menu([
            ("Shadow", [("No Shadow", setter(shadow=False)),
                        ("Drop Shadow", setter(shadow=True))]),
            ("Glow", [("No Glow", setter(glow_color="", glow_size=0.0))]
             + [(f"{n} glow, {s}", setter(glow_color=c, glow_size=z))
                for c, n in (("#FFD966", "Gold"), ("#9DC3E6", "Blue"),
                             ("#A9D18E", "Green"))
                for s, z in (("small", 0.05), ("large", 0.12))]),
            ("Soft Edges", [(t, setter(soft_edge=v)) for t, v in (
                ("None", 0.0), ("Small", 0.05), ("Medium", 0.12),
                ("Large", 0.25))]),
            ("Reflection", [(t, setter(reflection=v)) for t, v in (
                ("None", 0.0), ("Short", 0.25), ("Half", 0.5),
                ("Full", 1.0))]),
            None,
            ("Picture Effects Options…", self._edit_picture),
        ])
        shape = menu([(t, setter(mask=k)) for k, t in (
            ("", "Rectangle"), ("rounded", "Rounded Rectangle"),
            ("ellipse", "Oval"))])
        rotate = menu([
            ("Rotate Right 90°", lambda: self._rotate_selected(90)),
            ("Rotate Left 90°", lambda: self._rotate_selected(-90)),
            None,
            ("Flip Vertical", lambda: self._pic_toggle("flip_v")),
            ("Flip Horizontal", lambda: self._pic_toggle("flip_h")),
            None,
            ("More Rotation Options…", self._edit_picture)])
        crop = A(icons.pic_crop, "Crop", self._crop_selected)
        crop.setProperty("ribbon_menu", menu([
            ("Crop", self._crop_selected),
            ("Crop in the Picture Editor…", self._edit_picture),
            ("Remove Crop", setter(crop_l=0.0, crop_t=0.0, crop_r=0.0,
                                   crop_b=0.0))]))
        size = menu([(f"{v}% of the slide width",
                      lambda v=v: self._pic_width(v / 100))
                     for v in (25, 33, 50, 75, 100)]
                    + [None, ("Fill the slide", self._pic_fill_slide),
                       ("Lock Aspect Ratio",
                        lambda: self._pic_toggle("keep_aspect")),
                       None, ("Size…", self._pic_size_dialog)])

        def M(factory, text, m, tip):
            a = menu_action(factory(), text, m, self)
            a.setToolTip(tip)
            self._themed_icons.append((a, factory))
            return a

        change = A(icons.pic_change, "Change Picture", self._pick_image)
        change.setToolTip("Show another picture file in this box, keeping "
                          "its size, place, crop and effects")
        reset = A(icons.pic_reset, "Reset Picture", self._pic_reset)
        reset.setToolTip("Take back the crop, turn, flip, border and every "
                         "correction: the picture as it was inserted")
        edit = A(icons.picture_edit, "Edit Picture", self._edit_picture)
        edit.setToolTip("Crop with the mouse, turn, correct and draw on the "
                        "picture in one window")
        pf.add_group("Adjust", large=[
            M(icons.pic_corrections, "Corrections", corrections,
              "Brightness, contrast and sharpness, as PowerPoint's "
              "Corrections"),
            M(icons.pic_color, "Color", color,
              "Saturation, temperature and recolour: grayscale, sepia, "
              "washout, black and white, duotone"),
            M(icons.pic_artistic, "Artistic Effects", artistic,
              "Blur, pencil sketch, mosaic, watercolour…"),
            M(icons.pic_transparency, "Transparency", transp,
              "See through the picture, evenly or fading from one side"),
            change, reset])
        pf.add_group("Picture Styles", large=[
            M(icons.pic_border, "Picture Border", border,
              "A line round the picture: its weight, colour and dashes"),
            M(icons.pic_effects, "Picture Effects", effects,
              "Shadow, glow, soft edges and reflection"),
            M(icons.pic_shape, "Picture Shape", shape,
              "Show the picture in a rectangle, rounded rectangle or oval")])
        pf.add_group("Arrange", large=[
            A(icons.to_front, "Bring Forward", lambda: self._zorder("raise")),
            A(icons.to_back, "Send Backward", lambda: self._zorder("lower")),
            arrange_btn,
            M(icons.pic_rotate, "Rotate", rotate,
              "Turn the picture by 90° or flip it")])
        pf.add_group("Size", large=[
            crop,
            M(icons.pic_size, "Size", size,
              "The picture's size on the slide, as a share of its width"),
            edit], rows=self._size_rows("pf"), text=True)

    # ── Video Format and Playback, as PowerPoint's ────────────────────
    def _build_video_tabs(self, rb, A, arrange_btn):
        from .ribbon import menu_action

        def menu(items):
            m = QMenu(self)
            m.setToolTipsVisible(True)
            for it in items:
                if it is None:
                    m.addSeparator()
                elif isinstance(it[1], list):
                    m.addMenu(menu(it[1])).setText(it[0])
                else:
                    m.addAction(it[0], it[1])
            return m

        def M(factory, text, m, tip):
            a = menu_action(factory(), text, m, self)
            a.setToolTip(tip)
            self._themed_icons.append((a, factory))
            return a

        def setter(**kw):
            return lambda: self._vid_set(**kw)

        pct = lambda v: f"{'+' if v > 0 else ''}{v}%"  # noqa: E731
        corrections = menu([
            ("Brightness", [(pct(v), setter(brightness=v / 100))
                            for v in (-40, -20, 0, 20, 40)]),
            ("Contrast", [(pct(v), setter(contrast=v / 100))
                          for v in (-40, -20, 0, 20, 40)]),
            None,
            ("Reset Corrections", setter(brightness=0.0, contrast=0.0))])
        poster = menu([
            ("Current Frame", self._video_poster_now),
            ("Image from File…", self._video_poster_file),
            None,
            ("Reset", self._video_poster_reset)])
        crop = A(icons.pic_crop, "Crop", self._video_crop)
        crop.setToolTip("Keep only part of the video's picture: drag the "
                        "black handles on its edges")
        reset = A(icons.pic_reset, "Reset Design", setter(
            brightness=0.0, contrast=0.0, crop_l=0.0, crop_t=0.0,
            crop_r=0.0, crop_b=0.0))
        reset.setToolTip("Take back the crop and every correction")
        play = A(icons.play, "Play", self._video_play)
        play.setToolTip("Play or pause the video here on the slide")
        vf = rb.add_contextual_tab("Video Format", "video")
        vf.add_group("Preview", large=[play])
        vf.add_group("Adjust", large=[
            M(icons.pic_corrections, "Corrections", corrections,
              "Brightness and contrast of the video"),
            M(icons.video_poster, "Poster Frame", poster,
              "The picture shown before the video plays (and in the PDF)"),
            reset])
        vf.add_group("Arrange", large=[
            A(icons.to_front, "Bring Forward", lambda: self._zorder("raise")),
            A(icons.to_back, "Send Backward", lambda: self._zorder("lower")),
            arrange_btn])
        vf.add_group("Size", large=[crop])
        play2 = A(icons.play, "Play", self._video_play)
        play2.setToolTip("Play or pause the video here on the slide")
        self._bm_add = A(icons.video_bookmark_add, "Add Bookmark",
                         self._video_bookmark_add)
        self._bm_add.setToolTip("Mark the moment the video is at now")
        self._bm_del = A(icons.video_bookmark_remove, "Remove Bookmark",
                         self._video_bookmark_remove)
        self._bm_del.setToolTip("Take away the bookmark nearest to where "
                                "the video is")
        trim = A(icons.video_trim, "Trim Video", self._video_trim)
        trim.setToolTip("Choose where the video starts and ends")
        pb = rb.add_contextual_tab("Playback", "video")
        pb.add_group("Preview", large=[play2])
        pb.add_group("Bookmarks", large=[self._bm_add, self._bm_del])

        def icon_label(factory, text):
            w = QWidget()
            h = QHBoxLayout(w)
            h.setContentsMargins(0, 0, 4, 0)
            h.setSpacing(4)
            ic = QLabel()
            ic.setPixmap(factory().pixmap(18, 18))
            h.addWidget(ic)
            lab = QLabel(text)
            lab.setMinimumWidth(56)
            h.addWidget(lab)
            return w

        def fade_box(field):
            sp = QDoubleSpinBox()
            sp.setRange(0.0, 5.0)
            sp.setSingleStep(0.25)
            sp.setDecimals(2)
            sp.setFixedWidth(70)
            sp.setToolTip("Seconds the video takes to " + (
                "appear from nothing" if field == "fade_in"
                else "sink to nothing at its end"))
            sp.editingFinished.connect(
                lambda f=field, sp=sp: self._vid_set(**{f: sp.value()})
                if self._sel_video() is not None
                and abs(getattr(self._sel_video().obj, f) - sp.value())
                > 1e-6 else None)
            return sp
        self._fade_in = fade_box("fade_in")
        self._fade_out = fade_box("fade_out")
        cap = QLabel("Fade Duration")
        pb.add_group("Editing", large=[trim], rows=[
            [cap],
            [icon_label(icons.video_fade_in, "Fade In:"), self._fade_in],
            [icon_label(icons.video_fade_out, "Fade Out:"),
             self._fade_out]])
        vol = M(icons.video_volume, "Volume", menu([
            ("Low", setter(volume="low")),
            ("Medium", setter(volume="medium")),
            ("High", setter(volume="high")),
            ("Mute", setter(volume="mute"))]),
            "How loud the video plays in the Slideshow")
        self._vstart = QComboBox()
        self._vstart.addItems(["When Clicked On", "Automatically"])
        self._vstart.setToolTip("Play the video when it is clicked, or as "
                                "soon as the slide shows in the Slideshow")
        self._vstart.activated.connect(
            lambda i: self._vid_set(autoplay=bool(i)))

        def check(text, field, tip):
            cb = QCheckBox(text)
            cb.setToolTip(tip)
            cb.clicked.connect(lambda on, f=field: self._vid_set(**{f: on}))
            return cb
        self._vchecks = {
            "full_screen": check("Play Full Screen", "full_screen",
                                 "In the Slideshow the video fills the "
                                 "screen while it plays"),
            "hide": check("Hide During Show", "hide",
                          "Nothing shows on the slide until the video "
                          "plays (start it Automatically)"),
            "loop": check("Loop until Stopped", "loop",
                          "Play the video again and again until you stop "
                          "it"),
            "rewind": check("Rewind after Playing", "rewind",
                            "Go back to the first frame when it ends"),
        }
        start_row = QWidget()
        sh = QHBoxLayout(start_row)
        sh.setContentsMargins(0, 0, 0, 0)
        sh.setSpacing(6)
        si = QLabel()
        si.setPixmap(icons.video_start().pixmap(18, 18))
        sh.addWidget(si)
        sh.addWidget(QLabel("Start:"))
        sh.addWidget(self._vstart)
        c = self._vchecks
        self._vstart.setMinimumWidth(150)
        opts = QWidget()
        from PySide6.QtWidgets import QGridLayout
        g = QGridLayout(opts)
        g.setContentsMargins(4, 0, 4, 0)
        g.setHorizontalSpacing(18)
        g.setVerticalSpacing(2)
        g.addWidget(start_row, 0, 0)
        g.addWidget(c["full_screen"], 1, 0)
        g.addWidget(c["hide"], 2, 0)
        g.addWidget(c["loop"], 0, 1)
        g.addWidget(c["rewind"], 1, 1)
        pb.add_group("Video Options", large=[vol, opts])
        pb.add_group("Captions", large=[M(
            icons.video_captions, "Insert Captions", menu([
                ("Insert Captions…", self._video_captions),
                ("Remove All Captions", setter(captions=""))]),
            "Show captions from a WebVTT (.vtt) or SubRip (.srt) file "
            "under the speech while the video plays")])
        save = A(icons.video_save_media, "Save Media as",
                 self._video_save_media)
        save.setToolTip("Save a copy of the video file")
        pb.add_group("Save", large=[save])

    def _build_transitions_tab(self, rb, A) -> None:
        """PowerPoint's Transitions tab: Preview, the gallery of effects,
        Effect Options, Duration, Apply To All and Advance Slide."""
        from PySide6.QtGui import QActionGroup
        from .model import TRANSITIONS
        from .ribbon import menu_action
        tr = rb.add_tab("Transitions")
        prev = A(icons.play, "Preview", self._transition_preview)
        prev.setToolTip("Play this slide's transition here")
        tr.add_group("Preview", large=[prev])
        group = QActionGroup(self)
        self._trans_actions = {}
        gallery = []
        for key, (name, _opts) in [("", ("None", []))] + list(
                TRANSITIONS.items()):
            a = A(lambda k=key: icons.transition_icon(k), name,
                  lambda _=False, k=key: self._set_transition(k))
            a.setCheckable(True)
            group.addAction(a)
            a.setToolTip("No transition: the slide just appears"
                         if not key else
                         f"{name}: this slide comes in with a {name.lower()}")
            self._trans_actions[key] = a
            gallery.append(a)
        self._trans_opts_menu = QMenu(self)
        self._trans_opts_menu.aboutToShow.connect(self._fill_trans_options)
        opts = menu_action(icons.effect_options(), "Effect Options",
                           self._trans_opts_menu, self)
        opts.setToolTip("Which way the transition goes")
        self._themed_icons.append((opts, icons.effect_options))
        tr.add_group("Transition to This Slide", large=gallery + [opts])

        self._trans_dur = QDoubleSpinBox()
        self._trans_dur.setRange(0.1, 10.0)
        self._trans_dur.setSingleStep(0.25)
        self._trans_dur.setDecimals(2)
        self._trans_dur.setSuffix(" s")
        self._trans_dur.setFixedWidth(80)
        self._trans_dur.setToolTip("How long the transition lasts")
        self._trans_dur.editingFinished.connect(
            lambda: self._set_slide(trans_duration=self._trans_dur.value()))
        self._adv_click = QCheckBox("On Mouse Click")
        self._adv_click.setToolTip("A click moves on to the next slide")
        self._adv_click.clicked.connect(
            lambda on: self._set_slide(advance_click=on))
        self._adv_after = QCheckBox("After:")
        self._adv_after.setToolTip("Move on by itself after this time")
        self._adv_secs = QDoubleSpinBox()
        self._adv_secs.setRange(0.0, 3600.0)
        self._adv_secs.setDecimals(2)
        self._adv_secs.setSuffix(" s")
        self._adv_secs.setFixedWidth(90)

        def after_changed(*_):
            on = self._adv_after.isChecked()
            v = self._adv_secs.value() if on else 0.0
            if on and v <= 0:
                v = 5.0
            self._set_slide(advance_after=v)
        self._adv_after.clicked.connect(after_changed)
        self._adv_secs.editingFinished.connect(
            lambda: self._adv_after.isChecked() and after_changed())
        apply_all = A(icons.apply_to_all, "Apply To All",
                      self._transition_apply_all)
        apply_all.setToolTip("Give every slide this slide's transition, "
                             "duration and Advance Slide")
        tr.add_group("Timing", large=[apply_all], rows=[
            [QLabel("Duration:"), self._trans_dur],
            [QLabel("Advance Slide")],
            [self._adv_click],
            [self._adv_after, self._adv_secs]])

    def _cur_slide(self):
        if 0 <= self.current < len(self.deck.slides) \
                and not self._master_mode:
            return self.deck.slides[self.current]
        return None

    def _set_slide(self, **fields) -> None:
        """Set fields of the current slide (one undo step)."""
        sl = self._cur_slide()
        if sl is None:
            return
        if all(getattr(sl, k) == v for k, v in fields.items()):
            return
        for k, v in fields.items():
            setattr(sl, k, v)
        self._touch_current()
        self._sync_transitions()

    def _set_transition(self, kind: str) -> None:
        from .model import TRANSITIONS
        sl = self._cur_slide()
        if sl is None:
            return
        opts = TRANSITIONS.get(kind, ("", []))[1]
        opt = sl.trans_option if sl.trans_option in opts else (
            opts[0] if opts else "")
        self._set_slide(transition=kind, trans_option=opt)
        if kind:
            self._transition_preview()

    def _fill_trans_options(self) -> None:
        from .model import TRANSITIONS
        m = self._trans_opts_menu
        m.clear()
        sl = self._cur_slide()
        opts = TRANSITIONS.get(sl.transition if sl else "", ("", []))[1]
        if not opts:
            a = m.addAction("No options for this transition")
            a.setEnabled(False)
            return
        for o in opts:
            a = m.addAction(o, lambda o=o: (
                self._set_slide(trans_option=o), self._transition_preview()))
            a.setCheckable(True)
            a.setChecked(o == sl.trans_option)

    def _transition_apply_all(self) -> None:
        sl = self._cur_slide()
        if sl is None:
            return
        for o in self.deck.slides:
            o.transition, o.trans_option = sl.transition, sl.trans_option
            o.trans_duration = sl.trans_duration
            o.advance_click, o.advance_after = (sl.advance_click,
                                                sl.advance_after)
        self._touch_current()
        self.statusBar().showMessage(
            "Every slide now has this slide's transition", 3000)

    def _sync_transitions(self) -> None:
        """The Transitions tab shows the current slide's settings."""
        sl = self._cur_slide()
        if sl is None or not hasattr(self, "_trans_actions"):
            return
        a = self._trans_actions.get(sl.transition) or self._trans_actions[""]
        a.setChecked(True)
        for w, v in ((self._trans_dur, sl.trans_duration),
                     (self._adv_secs, sl.advance_after)):
            w.blockSignals(True)
            w.setValue(v)
            w.blockSignals(False)
        self._adv_click.setChecked(sl.advance_click)
        self._adv_after.setChecked(sl.advance_after > 0)

    def _transition_preview(self) -> None:
        """Play the current slide's transition over the slide area, from
        the previous slide's picture to this one's (as PowerPoint's
        Preview)."""
        from .model import transition_of
        sl = self._cur_slide()
        if sl is None:
            return
        kind, opt, sec = transition_of(sl)
        if not kind:
            return
        # Only the slide itself, where it sits on the canvas.
        vp = self.view.viewport()
        pr = self.view.mapFromScene(QRectF(
            0, 0, self.scene.page_w, self.scene.page_h)).boundingRect()
        pr = pr.intersected(vp.rect())
        if pr.width() < 4 or pr.height() < 4:
            return
        self.scene.clearSelection()           # no handles in the picture
        new = vp.grab(pr)
        old = QPixmap(new.size())
        old.fill(QColor("white"))
        if self.current > 0:
            try:
                from .canvas import render_thumbnail
                pm = render_thumbnail(self.deck.slides[self.current - 1],
                                      self.deck, pr.width(), with_master=True)
                if pm is not None and not pm.isNull():
                    old = pm.scaled(new.size(), Qt.IgnoreAspectRatio,
                                    Qt.SmoothTransformation)
            except Exception:
                pass
        from .slideshow import paint_transition
        from PySide6.QtCore import QRect, QVariantAnimation
        cover = QLabel(vp)
        cover.setGeometry(pr)
        cover.show()
        anim = QVariantAnimation(cover)
        anim.setStartValue(0.0)
        anim.setEndValue(1.0)
        anim.setDuration(int(sec * 1000))

        def step(v):
            pm = QPixmap(new.size())
            pm.setDevicePixelRatio(new.devicePixelRatio())
            pm.fill(QColor("black"))
            pt = QPainter(pm)
            paint_transition(pt, kind, opt, float(v), old, new,
                             QRect(0, 0, pr.width(), pr.height()))
            pt.end()
            cover.setPixmap(pm)
        anim.valueChanged.connect(step)
        anim.finished.connect(cover.deleteLater)
        step(0.0)
        anim.start()

    def _sync_playback(self) -> None:
        """The Playback tab's boxes show the selected video's settings."""
        item = self._sel_video()
        if item is None or not hasattr(self, "_vchecks"):
            return
        o = item.obj
        for w, v in ((self._fade_in, o.fade_in), (self._fade_out, o.fade_out)):
            w.blockSignals(True)
            w.setValue(v)
            w.blockSignals(False)
        self._vstart.setCurrentIndex(1 if o.autoplay else 0)
        for f, cb in self._vchecks.items():
            cb.setChecked(bool(getattr(o, f)))
        self._bm_del.setEnabled(bool(o.bookmarks))

    def _video_bookmark_add(self) -> None:
        item = self._sel_video()
        if item is None:
            return
        t = round(item.current_ms() / 1000, 2)
        if t in item.obj.bookmarks:
            return
        self._vid_set(bookmarks=sorted(item.obj.bookmarks + [t]))
        self.statusBar().showMessage(f"Bookmark added at {t:.2f} s", 3000)

    def _video_bookmark_remove(self) -> None:
        item = self._sel_video()
        if item is None or not item.obj.bookmarks:
            return
        t = item.current_ms() / 1000
        near = min(item.obj.bookmarks, key=lambda b: abs(b - t))
        self._vid_set(bookmarks=[b for b in item.obj.bookmarks
                                 if b != near])

    def _video_captions(self) -> None:
        item = self._sel_video()
        if item is None:
            return
        p, _ = QFileDialog.getOpenFileName(
            self, "Insert Captions", os.path.dirname(item.obj.path or ""),
            "Captions (*.vtt *.srt)")
        if p:
            self._vid_set(captions=p)

    def _video_save_media(self) -> None:
        item = self._sel_video()
        if item is None or not item.obj.path \
                or not os.path.isfile(item.obj.path):
            return
        src = item.obj.path
        p, _ = QFileDialog.getSaveFileName(
            self, "Save Media as", os.path.basename(src),
            f"Video (*{os.path.splitext(src)[1]})")
        if p:
            import shutil
            shutil.copyfile(src, p)
            self.statusBar().showMessage(f"Saved {os.path.basename(p)}",
                                         4000)

    def _sel_video(self):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideVideo):
            return None
        return item

    def _video_changed(self, item) -> None:
        if getattr(item, "_player", None) is not None:
            item.stop_play()       # the next play uses the new settings
        item._pix_path = None
        item.update()
        self._touch_current()

    def _vid_set(self, **fields) -> None:
        """Set fields of the selected video (one undo step)."""
        item = self._sel_video()
        if item is None:
            return
        for k, v in fields.items():
            setattr(item.obj, k, v)
        self._video_changed(item)
        self._sync_ribbon_context()

    def _video_play(self) -> None:
        item = self._sel_video()
        if item is not None:
            item.toggle_play()

    def _video_loop(self) -> None:
        item = self._sel_video()
        if item is not None:
            self._vid_set(loop=not item.obj.loop)
            self.statusBar().showMessage(
                "Loop until Stopped: " + ("on" if item.obj.loop else "off"),
                3000)

    def _video_trim(self) -> None:
        item = self._sel_video()
        if item is None or not item.obj.path:
            return
        item.start_trim()          # on the video itself, not a window

    def _video_frame(self, item):
        """A picture of the video: the frame playing now, else its poster,
        else its first frame."""
        vi = getattr(item, "_video_item", None)
        if vi is not None:
            for ch in [getattr(vi, "_video", None)] + vi.childItems():
                try:
                    img = ch.videoSink().videoFrame().toImage()
                    if not img.isNull():
                        return QPixmap.fromImage(img)
                except Exception:
                    pass
        if item.obj.poster and os.path.isfile(item.obj.poster):
            return QPixmap(item.obj.poster)
        try:
            from .video_player import first_frame
            data, _ = first_frame(item.obj.path)
            if data:
                pm = QPixmap()
                pm.loadFromData(data)
                return pm
        except Exception:
            pass
        return None

    def _video_crop(self) -> None:
        item = self._sel_video()
        if item is None:
            return
        # PowerPoint's Crop, on the video itself: black handles on its
        # edges over the whole frame (faded where it is cut off)
        frame = self._video_frame(item)
        if item.start_crop(frame):
            self.statusBar().showMessage(
                "Crop: drag the black handles — Enter or a click elsewhere "
                "keeps it, Esc cancels", 6000)

    def _video_poster_now(self) -> None:
        item = self._sel_video()
        if item is None or not item.obj.path:
            return
        pm = self._video_frame(item) if getattr(
            item, "_player", None) is not None else None
        if pm is None:
            self.statusBar().showMessage(
                "Play the video to the frame you want, then choose "
                "Poster Frame ▸ Current Frame", 6000)
            return
        base = Path(item.obj.path)
        n = 1
        while (base.parent / f"{base.stem}_poster{n}.png").exists():
            n += 1
        out = base.parent / f"{base.stem}_poster{n}.png"
        if not pm.save(str(out), "PNG"):
            self.statusBar().showMessage("Could not save the poster frame",
                                         5000)
            return
        self._vid_set(poster=str(out))

    def _video_poster_file(self) -> None:
        item = self._sel_video()
        if item is None:
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose the poster image", "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)")
        if path:
            self._vid_set(poster=path)

    def _video_poster_reset(self) -> None:
        self._vid_set(poster="")

    def _sel_picture(self):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlidePicture):
            return None
        return item

    def _pic_changed(self, item):
        item._pix_path = None
        item.prepareGeometryChange()
        item.update()
        self._touch_current()

    def _pic_set(self, _need_border=False, **fields):
        """Set fields of the selected picture (one undo step)."""
        item = self._sel_picture()
        if item is None:
            return
        if _need_border and not item.obj.border_color:
            item.obj.border_color = "#000000"
        for k, v in fields.items():
            setattr(item.obj, k, v)
        self._pic_changed(item)

    # ── shapes: rotate / flip and the accent band ────────────────────
    def _shape_set(self, **fields):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideShape):
            return
        for k, v in fields.items():
            setattr(item.obj, k, v)
        if fields.get("accent_side") and not item.obj.accent:
            item.obj.accent = "#FFB000"
        item.update()
        self._touch_current()

    def _flip_selected(self, name):
        """Flip Vertical / Horizontal: the selected shape or picture."""
        item = self._selected_item()
        if item is None or not hasattr(item.obj, name):
            return
        setattr(item.obj, name, not getattr(item.obj, name))
        if isinstance(item.obj, SlidePicture):
            self._pic_changed(item)
        else:
            item.update()
            self._touch_current()

    def _rotate_menu(self):
        m = QMenu(self)
        m.addAction("Rotate Right 90°", lambda: self._rotate_selected(90))
        m.addAction("Rotate Left 90°", lambda: self._rotate_selected(-90))
        m.addSeparator()
        m.addAction("Flip Vertical", lambda: self._flip_selected("flip_v"))
        m.addAction("Flip Horizontal", lambda: self._flip_selected("flip_h"))
        m.addSeparator()
        m.addAction("No Rotation", lambda: self._shape_set(rotation=0.0))
        m.addAction("Exact Angle…", self._rotation_exact)
        return m

    def _rotation_exact(self):
        from PySide6.QtWidgets import QInputDialog
        item = self._selected_item()
        if item is None or not isinstance(item.obj,
                                          (SlidePicture, SlideShape)):
            return
        a, ok = QInputDialog.getDouble(self, "Rotation", "Angle (°):",
                                       item.obj.rotation, -180, 180, 1)
        if ok:
            self._rotate_selected(a - item.obj.rotation)

    def _gradient_menu(self):
        from .ppt_colors import color_menu
        m = QMenu(self)
        m.addAction("No Gradient", lambda: self._shape_set(fill2=""))
        m.addSeparator()
        for d in ("vertical", "horizontal"):
            m.addAction(f"{d.title()} Direction",
                        lambda d=d: self._shape_set(gradient=d))
        sub = color_menu(self, lambda c: self._shape_set(fill2=c))
        sub.setTitle("Second Colour")
        m.addMenu(sub)
        return m

    def _corner_menu(self):
        m = QMenu(self)
        m.addAction("Sharp", lambda: self._shape_set(corner="sharp"))
        m.addAction("Rounded", lambda: self._shape_set(corner="rounded"))
        return m

    def _transparency_menu(self):
        m = QMenu(self)
        for t in (0, 15, 30, 50, 65, 80, 95):
            m.addAction(f"{t}%", lambda t=t: self._shape_set(
                opacity=round(1 - t / 100, 2)))
        return m

    def _accent_menu(self):
        from .ppt_colors import color_menu
        m = QMenu(self)
        m.addAction("No Band", lambda: self._shape_set(accent=""))
        m.addSeparator()
        for side, text in (("top", "Band on Top"), ("bottom",
                           "Band at the Bottom"), ("left", "Band on the Left"),
                           ("right", "Band on the Right")):
            m.addAction(text, lambda s=side: self._shape_set(accent_side=s))
        m.addSeparator()
        size = m.addMenu("Band Thickness")
        for text, v in (("Thin", 0.06), ("Medium", 0.12), ("Thick", 0.22),
                        ("Half", 0.5)):
            size.addAction(text, lambda v=v: self._shape_set(accent_size=v))
        col = color_menu(self, lambda c: self._shape_set(accent=c or ""),
                         no_color="No Band")
        col.setTitle("Band Colour")
        m.addMenu(col)
        return m

    def _pic_toggle(self, name):
        item = self._sel_picture()
        if item is not None:
            self._pic_set(**{name: not getattr(item.obj, name)})

    def _pic_reset(self):
        from .image_effects import EFFECT_FIELDS
        self._pic_set(crop_l=0.0, crop_t=0.0, crop_r=0.0, crop_b=0.0,
                      rotation=0.0, flip_h=False, flip_v=False, opacity=1.0,
                      border_color="", shadow=False, **EFFECT_FIELDS)

    def _pic_ratio(self, item) -> float:
        """The picture's height / width on the slide (slide fractions)."""
        pm = QPixmap(item.obj.path) if item.obj.path else QPixmap()
        o = item.obj
        if pm.isNull() or not pm.width():
            return o.h / o.w if o.w else 1.0
        w = pm.width() * (1 - o.crop_l - o.crop_r)
        h = pm.height() * (1 - o.crop_t - o.crop_b)
        if round(o.rotation) % 180 == 90:
            w, h = h, w
        from .canvas import _ASPECT_RATIO
        aspect = _ASPECT_RATIO.get(self.deck.aspect, 16 / 9)
        return (h / max(w, 1)) * aspect

    def _pic_width(self, frac):
        item = self._sel_picture()
        if item is None:
            return
        o = item.obj
        cx, cy = o.x + o.w / 2, o.y + o.h / 2
        h = frac * self._pic_ratio(item) if o.keep_aspect else o.h
        if h > 1:
            frac, h = frac / h, 1.0
        w = frac
        self._pic_set(w=w, h=h, x=min(max(0.0, cx - w / 2), 1 - w),
                      y=min(max(0.0, cy - h / 2), 1 - h))

    def _pic_fill_slide(self):
        if self._sel_picture() is not None:
            self._pic_set(x=0.0, y=0.0, w=1.0, h=1.0)

    def _pic_size_dialog(self):
        item = self._sel_picture()
        if item is None:
            return
        from PySide6.QtWidgets import (QDialog, QDialogButtonBox,
                                       QDoubleSpinBox, QFormLayout, QCheckBox)
        o = item.obj
        dlg = QDialog(self)
        dlg.setWindowTitle("Size and Rotation")
        form = QFormLayout(dlg)

        def spin(v, lo, hi, suffix):
            s = QDoubleSpinBox(); s.setRange(lo, hi); s.setDecimals(1)
            s.setSuffix(suffix); s.setValue(v)
            return s
        sw = spin(o.w * 100, 1, 100, " % of the slide width")
        sh = spin(o.h * 100, 1, 100, " % of the slide height")
        rot = spin(o.rotation, -180, 180, "°")
        lock = QCheckBox("Lock aspect ratio"); lock.setChecked(o.keep_aspect)
        fh = QCheckBox("Flip horizontal"); fh.setChecked(o.flip_h)
        fv = QCheckBox("Flip vertical"); fv.setChecked(o.flip_v)
        for label, w in (("Width", sw), ("Height", sh), ("", lock),
                         ("Rotation", rot), ("", fh), ("", fv)):
            form.addRow(label, w)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(dlg.accept); bb.rejected.connect(dlg.reject)
        form.addRow(bb)
        if not dlg.exec():
            return
        self._pic_set(w=sw.value() / 100, h=sh.value() / 100,
                      keep_aspect=lock.isChecked(), rotation=rot.value(),
                      flip_h=fh.isChecked(), flip_v=fv.isChecked())

    def _crop_selected(self) -> None:
        """PowerPoint's Crop, on the slide itself: black handles on the
        picture's edges; Enter, a double-click or a click elsewhere keeps
        the crop, Escape takes it back (each crop is one undo step)."""
        from .canvas import PictureBoxItem
        item = self._selected_item()
        if not isinstance(item, PictureBoxItem):
            return
        if item.start_crop():
            self.statusBar().showMessage(
                "Crop: drag the black handles — Enter or a click elsewhere "
                "keeps it, Esc cancels", 6000)

    def _rotate_selected(self, delta):
        item = self._selected_item()
        if item is None or not isinstance(item.obj,
                                          (SlidePicture, SlideShape)):
            return
        a = (getattr(item.obj, "rotation", 0.0) + delta) % 360
        item.obj.rotation = a - 360 if a > 180 else a
        item.update()
        self._touch_current()

    def _export_picture_png(self):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlidePicture):
            return
        o = item.obj
        src = QPixmap(o.path) if o.path else QPixmap()
        if src.isNull():
            QMessageBox.warning(self, "Export to PNG", "This box has no image.")
            return
        # Apply the box's crop and rotation, then save.
        w, h = src.width(), src.height()
        img = src.copy(int(o.crop_l * w), int(o.crop_t * h),
                       max(1, int((1 - o.crop_l - o.crop_r) * w)),
                       max(1, int((1 - o.crop_t - o.crop_b) * h)))
        if getattr(o, "rotation", 0.0):
            img = img.transformed(QTransform().rotate(o.rotation),
                                  Qt.SmoothTransformation)
        out, _ = QFileDialog.getSaveFileName(
            self, "Export image to PNG", "image.png", "PNG image (*.png)")
        if out:
            img.save(out, "PNG")
            self.statusBar().showMessage(f"Exported image to {out}")

    def _begin_box_edit(self, item):
        """Edit a text box in place, looking exactly like the slide: the
        editor is transparent and frameless, lays the text out with the
        canvas's own styling (font, weight, colour, TeX spacing, theme
        bullets) and sits on the painted text's first baseline; it grows
        with the text instead of clipping it."""
        from PySide6.QtWidgets import QFrame
        from .canvas import _first_baseline_shift, style_box_document
        self._cancel_edit()
        obj = item.obj
        editor = _InlineEditor()
        editor.setFrameShape(QFrame.NoFrame)
        editor.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        editor.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        editor.setViewportMargins(0, 0, 0, 0)
        editor.setAttribute(Qt.WA_TranslucentBackground)
        editor.viewport().setAutoFillBackground(False)
        editor.setStyleSheet("QTextEdit { background: transparent;"
                             " border: none; }")
        doc = editor.document()
        font_px, _items = style_box_document(doc, obj, obj.text,
                                             self._font_scale, editing=True)
        from .canvas import themed_bullets
        if themed_bullets():
            editor.bullet_style = (obj.font_pt, font_px)
        area = item.text_scene_rect()
        # Bullets hang left of the text area; give them room inside the
        # editor so they aren't clipped.
        hang = font_px if editor.bullet_style else 0.0
        root = doc.rootFrame().frameFormat()
        root.setLeftMargin(hang)
        doc.rootFrame().setFrameFormat(root)

        def place():
            doc.setTextWidth(area.width() + hang)
            shift = _first_baseline_shift(doc)
            h = max(area.height() - shift, doc.size().height() + 4)
            proxy.setGeometry(QRectF(area.x() - hang, area.y() + shift,
                                     area.width() + hang, h))

        proxy = self.scene.addWidget(editor)
        proxy.setZValue(1e6)
        place()
        doc.contentsChanged.connect(place)
        self._edit_proxy = proxy
        self._edit_commit = lambda t: self._commit_obj_text(item, t)
        self._edit_hidden_item = item
        try:
            item._editing = True       # paint the box, not its text
            item.update()
        except RuntimeError:
            self._edit_hidden_item = None
        editor.editingFinished.connect(self._finish_edit)
        editor.setFocus()
        editor.selectAll()

    def _begin_inline_edit(self, rect, initial, *, font_pt, commit,
                           hide_item=None, bg="#ffffff"):
        """Float a *rich* editor over *rect* (lists show as real bullets,
        not \\item source); on focus-out call commit(latex). The box being
        edited is hidden meanwhile so its own (possibly overflowing) painted
        text doesn't show doubled behind the editor."""
        self._cancel_edit()
        editor = _InlineEditor()
        f = canvas_font(max(8.0, font_pt * self._font_scale))
        editor.setFont(f)
        editor.setHtml(latex_to_html(initial))
        # Opaque background (matching the box fill if any) so nothing bleeds
        # through from underneath the editor.
        editor.setStyleSheet(
            f"QTextEdit {{ background: {bg or '#ffffff'};"
            " border: 1px solid #C43E1C; }")
        proxy = self.scene.addWidget(editor)
        proxy.setGeometry(rect)
        proxy.setZValue(1e6)
        self._edit_proxy = proxy
        self._edit_commit = commit
        self._edit_hidden_item = hide_item
        if hide_item is not None:
            try:
                hide_item._editing = True      # suppress its own text paint
                hide_item.update()
            except RuntimeError:
                self._edit_hidden_item = None
        editor.editingFinished.connect(self._finish_edit)
        editor.setFocus()
        editor.selectAll()

    def _restore_hidden_item(self):
        item = getattr(self, "_edit_hidden_item", None)
        self._edit_hidden_item = None
        if item is not None:
            try:
                item._editing = False
                item.update()
            except RuntimeError:
                pass

    def _edit_text(self):
        """The rich editor's current content, converted back to LaTeX."""
        return document_to_latex(self._edit_proxy.widget().document())

    def _edit_selected_shape_text(self):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideShape):
            self.statusBar().showMessage(
                "Select a shape (rectangle, ellipse, triangle…) to type in "
                "it — or double-click the shape", 5000)
            return
        self._edit_shape_text(item)

    def _edit_shape_text(self, item):
        """PowerPoint: double-click a shape to type in it."""
        from .model import shape_text_color
        obj = item.obj
        r = item.scene_rect()
        h = max(40.0, min(r.height(), obj.font_size * self._font_scale * 3))
        rect = QRectF(r.x() + r.width() * 0.07, r.center().y() - h / 2,
                      r.width() * 0.86, h)
        self._begin_inline_edit(
            rect, obj.text, font_pt=obj.font_size,
            commit=lambda t: self._commit_obj_text(item, t),
            hide_item=item, bg="#ffffff")

    def _edit_text_item(self, item):
        self._begin_box_edit(item)

    def _commit_obj_text(self, item, text):
        item.obj.text = text
        item.update()
        item.setSelected(True)

    # ---------------- insert into text ----------------
    def _insert_into_text(self, latex):
        """Insert LaTeX where it makes sense: at the cursor if a box is
        being edited, else into the selected text box, else a new box."""
        if self._edit_proxy is not None:
            self._edit_proxy.widget().insertPlainText(latex)
            return
        item = self._selected_item()
        if item is not None and isinstance(item.obj, SlideText):
            item.obj.text += latex
            item.update()
            self._touch_current()
        else:
            self.slide.objects.append(SlideText(text=latex))
            self._reload_scene()
            self._select_last()
            self._touch_current()

    def _insert_bullets(self):
        self._make_list(QTextListFormat.ListDisc,
                        "\\begin{itemize}\n  \\item First point\n"
                        "  \\item Second point\n\\end{itemize}")

    def _insert_numbered(self):
        self._make_list(QTextListFormat.ListDecimal,
                        "\\begin{enumerate}\n  \\item First point\n"
                        "  \\item Second point\n\\end{enumerate}")

    def _make_list(self, style, template):
        # When editing a box, turn the current line into a real list (so
        # you type items and see bullets); otherwise drop in a new box.
        if self._edit_proxy is not None:
            self._edit_proxy.widget().textCursor().createList(style)
        else:
            self._insert_into_text(template)

    def _insert_symbol(self):
        from .symbol_palette import SymbolPalette
        dlg = SymbolPalette(self)
        if dlg.exec() and dlg.chosen:
            self._insert_into_text(f"${dlg.chosen}$")

    def _edit_table_cell(self, item, r, c):
        rows = item.obj.rows
        cur = rows[r][c] if c < len(rows[r]) else ""
        self._begin_inline_edit(
            item.cell_scene_rect(r, c), cur, font_pt=item.obj.font_pt,
            commit=lambda t: self._commit_cell(item, r, c, t))

    def _commit_cell(self, item, r, c, text):
        item.obj.rows[r][c] = text
        item.update()
        item.setSelected(True)

    def _finish_edit(self):
        if self._edit_proxy is None:
            return
        proxy = self._edit_proxy
        commit = self._edit_commit
        text = document_to_latex(proxy.widget().document())
        # Clear state first so the removal's focus change can't re-enter.
        self._edit_proxy = None
        self._edit_commit = None
        self.scene.removeItem(proxy)
        self._restore_hidden_item()
        if commit is not None:
            commit(text)
        self._touch_current()

    def _cancel_edit(self):
        # Removing a still-focused embedded editor aborts Qt, so drop its
        # focus (and the scene's focus item) and disconnect its signal
        # first. Clearing _edit_proxy up front also makes any re-entrant
        # editingFinished a no-op.
        proxy = self._edit_proxy
        if proxy is None:
            return
        self._edit_proxy = None
        self._edit_commit = None
        editor = proxy.widget()
        if editor is not None:
            try:
                editor.editingFinished.disconnect()
            except (RuntimeError, TypeError):
                pass
            editor.clearFocus()
        if self.scene.focusItem() is proxy:
            self.scene.setFocusItem(None)
        self.scene.removeItem(proxy)
        self._restore_hidden_item()

    def _pick_image_for(self, item):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose image", "", IMAGE_FILTER)
        path = ensure_raster(path)
        if path:
            self._put_image_in(item.obj, path)

    # ---------------- slides ----------------
    def _prev_slide(self):
        if self.current > 0:
            self.nav.setCurrentRow(self.current - 1)

    def _next_slide(self):
        if self.current < len(self.deck.slides) - 1:
            self.nav.setCurrentRow(self.current + 1)

    def _on_slide_changed(self, row):
        if self._loading or not (0 <= row < len(self.deck.slides)):
            return
        self._all_slides_selected = False
        if self._master_mode:          # the list holds the master alone
            return
        self.current = row
        self._reload_scene()
        self._sync_latex_layout()
        self._sync_transitions()
        # Jump the PDF previews to the matching page (each slide is one
        # page), unless the click came from that page.
        self.pdf_view.go_to_page(self._pdf_page_of(row))
        if not getattr(self, "_from_pdf_click", False):
            self.pdf_nav.go_to_page(row)
            self.pdf_nav.select_pages({row})
        self.pdf_nav.set_highlight(row)

    def _on_reorder(self, order):
        if self._master_mode:
            return
        self.deck.slides = [self.deck.slides[i] for i in order]
        self.current = order.index(self.current) if self.current in order else 0
        self._reload_all()

    def _add_slide(self):
        cur = self.deck.slides[self.current].layout \
            if 0 <= self.current < len(self.deck.slides) else ""
        self._add_slide_with_layout(
            templates.default_new_layout(self.deck, cur))

    def _add_slide_with_layout(self, name="Blank", row=None):
        at = (self.current if row is None else row) + 1
        self.deck.slides.insert(at, templates.new_slide_of_layout(self.deck, name))
        self.current = at
        self._reload_all()

    def _layout_pixmap(self, name, width=78):
        """A cached small schematic thumbnail of a layout (real object
        arrangement, rendered like a mini slide)."""
        from .model import backdrop_of, object_to_dict
        slide = templates.new_slide_of_layout(self.deck, name)
        behind, bg = backdrop_of(self.deck, slide)
        key = (name, width, self.deck.aspect, self.deck.page_w_cm,
               json.dumps([object_to_dict(o) for o in behind + slide.objects],
                          default=str), bg)
        pm = self._layout_pixmaps.get(key)
        if pm is None:
            import copy
            from .canvas import render_thumbnail
            slide = Slide(layout=name, bg=slide.bg or bg,
                          objects=copy.deepcopy(behind) + slide.objects)
            d = Deck(aspect=self.deck.aspect, page_w_cm=self.deck.page_w_cm,
                     page_h_cm=self.deck.page_h_cm, slides=[slide])
            pm = render_thumbnail(slide, d, width)
            self._layout_pixmaps[key] = pm
        return pm

    def _fill_layout_menu(self, menu, on_pick):
        """Populate *menu* with one picture row per slide layout — a small
        preview of the arrangement beside its name; picking one closes the
        whole menu chain and calls on_pick(name)."""
        from PySide6.QtWidgets import QWidgetAction

        def pick(name):
            m = menu
            while isinstance(m, QMenu):        # close every open level
                m.hide()
                m = m.parentWidget()
            on_pick(name)
        def fill():
            # Filled as it opens: the presentation's layouts change (a
            # PowerPoint master imported or pasted after the window opened).
            menu.clear()
            for name in templates.deck_layout_names(self.deck):
                act = QWidgetAction(menu)
                row_w = _LayoutMenuRow(self._layout_pixmap(name), name)
                row_w.activated.connect(lambda n=name: pick(n))
                act.setDefaultWidget(row_w)
                menu.addAction(act)
        fill()
        menu.aboutToShow.connect(fill)
        return menu

    def _fill_new_slide_menu(self, menu, row=None):
        """The picture layout menu, adding a new slide (after *row*)."""
        return self._fill_layout_menu(
            menu, lambda n: self._add_slide_with_layout(n, row))

    def _remove_slides(self, rows) -> None:
        """Delete these slides. Deleting them all (e.g. to keep only a
        PowerPoint file's masters) leaves one empty slide: a presentation
        always has a slide to show. The masters and layouts stay."""
        for r in sorted(set(rows), reverse=True):
            if 0 <= r < len(self.deck.slides):
                del self.deck.slides[r]
        if not self.deck.slides:
            self.deck.slides = [Slide()]
        self.current = max(0, min(min(rows), len(self.deck.slides) - 1))

    def _del_slide(self):
        self._remove_slides([self.current])
        self.current = max(0, self.current - 1) \
            if len(self.deck.slides) > 1 else 0
        self._reload_all()

    def _move_slide(self, delta):
        j = self.current + delta
        if 0 <= j < len(self.deck.slides):
            s = self.deck.slides
            s[self.current], s[j] = s[j], s[self.current]
            self.current = j
            self._reload_all()

    def _move_slide_at(self, row, delta):
        """Move the right-clicked slide (it becomes the current one)."""
        self.current = row
        self._move_slide(delta)

    def _slide_context_menu(self, row, global_pos):
        if not (0 <= row < len(self.deck.slides)) or self._master_mode:
            return
        menu = QMenu(self)
        self._fill_slide_menu(menu, row)
        menu.exec(global_pos)

    def _pdf_page_menu(self, menu, page: int) -> None:
        """Right-click a page of the PDF frame: that slide's own menu, as
        a thumbnail's (Delete slide included — undoable, so no question)."""
        row = self._frame_row(page)
        if row < 0 or self._master_mode:
            return
        if row not in self.pdf_nav.selected:
            self.pdf_nav.select_pages({row})
        if row != self.current:
            self.nav.setCurrentRow(row)
        self._fill_pdf_slide_menu(menu, row)

    def _on_hidden_badge(self, page: int) -> bool:
        from .pdf_frame import BADGE
        pos = getattr(self.pdf_nav, "click_pos", None)
        r = self.pdf_nav.page_rect(page)
        if pos is None or r is None or r.width() <= 0:
            return False
        fx = (pos.x() - r.left()) / r.width()
        fy = (pos.y() - r.top()) / r.height()
        return BADGE[0] <= fx <= BADGE[2] and BADGE[1] <= fy <= BADGE[3]

    def _move_slides(self, rows, at) -> None:
        """Pages dragged in the PDF frame: move those slides before *at*
        (the LaTeX follows; the next compile makes the real pages)."""
        if self._master_mode:
            return
        rows = sorted(r for r in rows if 0 <= r < len(self.deck.slides))
        if not rows:
            return
        moving = [self.deck.slides[r] for r in rows]
        rest = [s for i, s in enumerate(self.deck.slides) if i not in rows]
        at -= sum(1 for r in rows if r < at)
        self.deck.slides = rest[:at] + moving + rest[at:]
        self.current = at
        self.pdf_nav.selected = set(range(at, at + len(moving)))
        self._reload_all()

    _SLIDES_MIME = "application/x-kslide-slides"

    def _fill_pdf_slide_menu(self, menu, row) -> None:
        """PowerPoint's slide menu, item for item (Add Section left out:
        the user had it removed)."""
        def add(text, fn, keys=None, enabled=True):
            a = menu.addAction(text, fn)
            if keys:
                a.setShortcut(QKeySequence(keys))
                a.setShortcutVisibleInContextMenu(True)
            a.setEnabled(enabled)
            return a
        add("Cut", self._cut_slides, QKeySequence.Cut,
            len(self.deck.slides) > 1)
        add("Copy", self._copy_slides, QKeySequence.Copy)
        add("Paste", self._paste_slides, QKeySequence.Paste,
            self._slides_on_clipboard() is not None)
        menu.addSeparator()
        add("Select All", self._select_all_slides, QKeySequence.SelectAll)
        menu.addSeparator()
        add("New Slide", lambda: self._add_slide_with_layout(
            self.deck.slides[row].layout or "Title and Content", row),
            "Ctrl+Shift+N")
        add("Duplicate Slide", lambda: self._duplicate_slide(row),
            "Ctrl+Shift+D")
        many = len(self._clip_rows()) > 1
        add("Delete Slides" if many else "Delete Slide",
            self._delete_current_slide_from_pdf,
            enabled=len(self.deck.slides) > len(self._clip_rows()))
        hidden = self.deck.slides[row].hidden
        add(("Show" if hidden else "Hide") + (" Slides" if many else " Slide"),
            lambda: self._set_hidden(self._clip_rows(), not hidden))
        menu.addSeparator()
        self._fill_layout_menu(menu.addMenu("Layout"),
                               lambda n: self._apply_layout(row, n))
        add("Reset Slide", self._reset_slide)
        menu.addSeparator()
        add("Format Background…", self._pick_slide_bg)
        menu.addSeparator()
        add("Slide Show", lambda: self.start_slideshow(from_current=True),
            "Ctrl+Shift+Return")
        menu.addSeparator()
        add("New Comment", self._new_comment, "Ctrl+Shift+M")

    # Slides on the clipboard (Cut / Copy / Paste on the PDF frame).
    def _clip_rows(self) -> list[int]:
        if getattr(self, "_all_slides_selected", False):
            return list(range(len(self.deck.slides)))
        sel = sorted(r for r in self.pdf_nav.selected
                     if 0 <= r < len(self.deck.slides))
        if len(sel) > 1 and self.current in sel:
            return sel
        return [self.current] if 0 <= self.current < len(self.deck.slides) \
            else []

    def _copy_slides(self) -> None:
        from dataclasses import asdict
        from PySide6.QtCore import QMimeData
        rows = self._clip_rows()
        if not rows or self._master_mode:
            return
        data = json.dumps([asdict(self.deck.slides[r]) for r in rows])
        mime = QMimeData()
        mime.setData(self._SLIDES_MIME, data.encode("utf-8"))
        QApplication.clipboard().setMimeData(mime)
        self.statusBar().showMessage(
            f"{len(rows)} slide{'s' if len(rows) > 1 else ''} copied", 3000)

    def _cut_slides(self) -> None:
        rows = self._clip_rows()
        if not rows:
            return
        self._copy_slides()
        self._remove_slides(rows)
        self._all_slides_selected = False
        self._reload_all()

    def _slides_on_clipboard(self):
        mime = QApplication.clipboard().mimeData()
        if mime is None or not mime.hasFormat(self._SLIDES_MIME):
            return None
        try:
            from .model import _build_slide
            return [_build_slide(d) for d in json.loads(
                bytes(mime.data(self._SLIDES_MIME)).decode("utf-8"))]
        except Exception:
            return None

    def _paste_slides(self) -> None:
        slides = self._slides_on_clipboard()
        if not slides or self._master_mode:
            return
        at = self.current + 1
        self.deck.slides[at:at] = slides
        self._all_slides_selected = False
        self.current = at + len(slides) - 1
        self._reload_all()

    def _select_all_slides(self) -> None:
        self._all_slides_selected = True
        self.pdf_nav.select_pages(range(len(self.deck.slides)))
        self.statusBar().showMessage(
            f"All {len(self.deck.slides)} slides selected — Cut / Copy "
            "act on all of them", 4000)

    def _delete_current_slide_from_pdf(self) -> None:
        rows = self._clip_rows()
        self._all_slides_selected = False
        if self._master_mode or not rows:
            return
        self._remove_slides(rows)
        self.pdf_nav.selected = {self.current}
        self._reload_all()

    def _fill_slide_menu(self, menu, row) -> None:
        self._fill_layout_menu(menu.addMenu("Apply layout to this slide"),
                               lambda n: self._apply_layout(row, n))
        menu.addSeparator()
        self._fill_new_slide_menu(menu.addMenu("New slide after"), row)
        menu.addAction("Duplicate slide", lambda: self._duplicate_slide(row))
        menu.addSeparator()
        up = menu.addAction("Move up", lambda: self._move_slide_at(row, -1))
        up.setEnabled(row > 0)
        down = menu.addAction("Move down",
                              lambda: self._move_slide_at(row, 1))
        down.setEnabled(row < len(self.deck.slides) - 1)
        menu.addSeparator()
        hidden = self.deck.slides[row].hidden
        hide = menu.addAction("Show slide" if hidden else "Hide slide",
                              lambda: self._toggle_hidden(row))
        hide.setToolTip("A hidden slide stays here but is left out of the "
                        "PDF and the slideshow")
        menu.addAction("Delete slide", lambda: self._delete_slide_at(row))

    def _set_hidden(self, rows, on: bool) -> None:
        if self._master_mode:
            return
        for r in rows:
            if 0 <= r < len(self.deck.slides):
                self.deck.slides[r].hidden = on
        self._reload_all()
        n = len(rows)
        self.statusBar().showMessage(
            (f"{n} slides" if n > 1 else "Slide")
            + (" hidden — greyed in the PDF frame, left out of the PDF and "
               "the slideshow; click its Hidden badge to show it"
               if on else " shown again"), 5000)

    def _toggle_hidden(self, row):
        """PowerPoint's Hide slide: kept in the presentation, left out of
        the PDF and the slideshow."""
        if self._master_mode or not (0 <= row < len(self.deck.slides)):
            return
        s = self.deck.slides[row]
        s.hidden = not s.hidden
        self.current = row
        self._reload_all()
        self.statusBar().showMessage(
            f"Slide {row + 1} hidden — not in the PDF or the slideshow"
            if s.hidden else f"Slide {row + 1} shown again", 4000)

    def _slide_of_pdf_page(self, page: int) -> int:
        """The slide shown on PDF page *page* (hidden slides have none)."""
        shown = [i for i, s in enumerate(self.deck.slides) if not s.hidden]
        if not shown:
            return -1
        return shown[min(max(page, 0), len(shown) - 1)]

    def _step_slide(self, step: int, extend: bool = False) -> None:
        """The PDF frame's arrow keys: the previous / next slide (Shift:
        the selection grows to it)."""
        if self._master_mode or not self.deck.slides:
            return
        row = max(0, min(len(self.deck.slides) - 1, self.current + step))
        anchor = self.pdf_nav._anchor if self.pdf_nav._anchor >= 0 \
            else self.current
        if row != self.current:
            self.nav.setCurrentRow(row)      # → _on_slide_changed
        if extend:
            a, b = sorted((anchor, row))
            self.pdf_nav._anchor = anchor
            self.pdf_nav.select_pages(range(a, b + 1))
        else:
            self.pdf_nav._anchor = row
            self.pdf_nav.select_pages({row})

    def _frame_row(self, page: int) -> int:
        """The slide of the PDF frame's page *page* (one page a slide)."""
        if getattr(self, "_frame_source", None) is None:
            return self._slide_of_pdf_page(page)   # the plain compiled PDF
        return page if 0 <= page < len(self.deck.slides) else -1

    def _on_pdf_page_clicked(self, page: int) -> None:
        """Click a page of the PDF in the left frame: edit that slide —
        or, on a hidden slide's Hidden badge, show it again."""
        row = self._frame_row(page)
        if row < 0 or self._master_mode:
            return
        if self.deck.slides[row].hidden and self._on_hidden_badge(page):
            self._toggle_hidden(row)
            return
        if self.start_page_shown():
            self.hide_start_page()
        if self.left_tabs.currentWidget() is self.latex_view:
            # In Code the click opens that place in the source, the PDF
            # staying beside it (no "Show in Code" needed).
            from .show_in import place_of_word
            pg, word = getattr(self.pdf_nav, "click_place", (page, ""))
            if self.deck.slides[row].hidden:
                word = ""          # not in the source: just the slide
            if row != self.current:
                self.nav.setCurrentRow(row)
            self._show_place_in_code(place_of_word(
                self.deck, row, word if pg == page else ""))
            return
        self.left_tabs.setCurrentWidget(self._wysiwyg_page)
        if self._view_mode != VIEW_NORMAL:
            self.set_view_mode(VIEW_NORMAL)
        self._from_pdf_click = True
        self.pdf_nav.setFocus()          # Ctrl+C / X / V now act on slides
        try:
            if row == self.current:
                self._on_slide_changed(row)
            self.nav.setCurrentRow(row)    # → _on_slide_changed
        finally:
            self._from_pdf_click = False

    def _pdf_frame_usable(self) -> bool:
        """The PDF can stand in for the slides list: there is a compiler,
        the Visual-only layout (no background compiles) is not on, and the
        master slide is not being edited."""
        return (tectonic_available() and self._layout_mode != LAYOUT_VISUAL
                and not getattr(self, "_master_mode", False))

    def _sync_left_frame(self) -> None:
        """The left frame: the compiled PDF, or the slides list while no
        PDF can exist."""
        if not hasattr(self, "_nav_stack") or self.start_page_shown():
            return
        if getattr(self, "_master_mode", False):
            self._nav_stack.setCurrentWidget(self.master_list)
            self._nav_title.setText("Slide Master")
            self._nav_head.setVisible(True)
            self._refresh_master_list()
            return
        pdf = self._pdf_frame_usable()
        self._nav_stack.setCurrentWidget(self.pdf_nav if pdf else self.nav)
        self._nav_title.setText("Slides")
        # As kTeX: the PDF has no header — just the pages.
        self._nav_head.setVisible(not pdf)
        if pdf:
            QTimer.singleShot(0, lambda: self.pdf_nav.go_to_page(
                self.current))

    def _pdf_page_of(self, row: int) -> int:
        """The PDF page of slide *row*: hidden slides have none, so count
        the shown slides before it."""
        return sum(1 for s in self.deck.slides[:row] if not s.hidden)

    def _apply_layout(self, row, name):
        layout = templates.new_slide_of_layout(self.deck, name)
        self.deck.slides[row] = layout
        self.current = row
        self._reload_all()

    def _duplicate_slide(self, row):
        import copy
        self.deck.slides.insert(row + 1, copy.deepcopy(self.deck.slides[row]))
        self.current = row + 1
        self._reload_all()

    def _new_slide_after(self, row):
        self.deck.slides.insert(row + 1, Slide())
        self.current = row + 1
        self._reload_all()

    def _delete_slide_at(self, row):
        self._remove_slides([row])
        self._reload_all()

    def _on_notes_changed(self):
        if self._loading or getattr(self, "_notes_loading", False):
            return
        text = self.notes_edit.toPlainText()
        if text != self.slide.notes:
            self.slide.notes = text
            self._touch_current()

    def _load_notes(self):
        ed = getattr(self, "notes_edit", None)
        if ed is None or ed.toPlainText() == self.slide.notes:
            return
        self._notes_loading = True
        try:
            ed.setPlainText(self.slide.notes)
        finally:
            self._notes_loading = False

    def set_notes_visible(self, on: bool):
        """View ▸ Notes: show or hide the Notes pane under the slide."""
        on = bool(on)
        self.notes_edit.setVisible(on)
        QSettings("kherveDOC", "KherveSlide").setValue("show_notes", on)
        for w in (getattr(self, "act_notes", None),
                  getattr(getattr(self, "view_bar", None), "notes_btn",
                          None)):
            if w is not None and w.isChecked() != on:
                w.blockSignals(True); w.setChecked(on); w.blockSignals(False)

    def _touch_current(self):
        self._sync_layout_view()
        from .model import sync_locks
        if 0 <= self.current < len(self.deck.slides):
            sync_locks(self.deck.slides[self.current])
        self._sync_latex_layout()
        if self._loading:
            return
        self.nav.refresh_one(self.deck, self.current)
        self._overview_timer.start()
        self._refresh_latex()

    # ---------------- views: Normal / Overview / Master ----------------
    def _make_overview(self) -> SlideOverview:
        if not hasattr(self, "_overview_timer"):
            self._overview_timer = QTimer(self)
            self._overview_timer.setSingleShot(True)
            self._overview_timer.setInterval(400)
            self._overview_timer.timeout.connect(self._refresh_overviews)
        ov = SlideOverview()
        ov.backdrop_for = self.backdrop_pixmap
        ov.slideChosen.connect(self._overview_go)
        ov.slideOpened.connect(self._overview_open)
        ov.slidesReordered.connect(self._on_reorder)
        ov.slideMenuRequested.connect(self._slide_context_menu)
        return ov

    def _refresh_overviews(self) -> None:
        for ov in (getattr(self, "overview", None),
                   getattr(self, "_overview_center", None)):
            if ov is not None:
                ov.refresh(self.deck, self.current)

    def _overview_go(self, row: int) -> None:
        """A click in the overview: that slide comes up in the editor."""
        if 0 <= row < len(self.deck.slides) and row != self.current:
            self.nav.setCurrentRow(row)     # → _on_slide_changed

    def _overview_open(self, row: int) -> None:
        self._overview_go(row)
        self.set_view_mode(VIEW_NORMAL)

    def _on_right_tab(self, _index: int) -> None:
        """Picking the Overview tab by hand is the Overview view too."""
        on = self.right_tabs.currentWidget() is self.overview
        if on and self._view_mode != VIEW_OVERVIEW:
            self.set_view_mode(VIEW_OVERVIEW)
        elif not on and self._view_mode == VIEW_OVERVIEW \
                and self._right_stack.currentWidget() \
                is not self._overview_center:
            self._set_view_marks(VIEW_NORMAL)

    def _set_view_marks(self, mode: str) -> None:
        self._view_mode = mode
        if hasattr(self, "view_bar"):
            self.view_bar.set_view(mode)
        if mode in getattr(self, "_view_actions", {}):
            self._view_actions[mode].setChecked(True)

    def set_view_mode(self, mode: str) -> None:
        """The bottom bar's views. Normal: one slide in the Visual editor.
        Overview: every slide as a mini page, in the slide's place (or in
        the PDF window when the PDF is in its own window).
        Master: the canvas edits the master slide, whose objects show on
        every slide."""
        if mode not in (VIEW_NORMAL, VIEW_OVERVIEW, VIEW_MASTER):
            return
        self._finish_edit()
        if self.start_page_shown():
            self.hide_start_page()
        self.left_tabs.setCurrentIndex(0)
        master = mode == VIEW_MASTER
        if master != self._master_mode:
            self._master_mode = master
            self.nav.master_index = self.current if master else None
            if master:
                # Start on the master of the slide being edited's layout
                # when it has one, else the main master.
                lay = self.deck.slides[self.current].layout \
                    if 0 <= self.current < len(self.deck.slides) else ""
                self._master_target = lay if self._edited_layout_master_named(
                    lay) is not None else None
                self._sync_master_banner()
            self._master_banner.setVisible(master)
            self._sync_left_frame()
            self.f_frame_title.setEnabled(not master)
            self._bd_cache.clear()
            self._schedule_backdrop()
            self._reload_all()
        # The overview is a tab of the PDF viewer only while that viewer
        # is in its own window; otherwise it takes the slide's place.
        side = self._pdf_window is not None
        if mode == VIEW_OVERVIEW:
            if side:
                self._right_stack.setCurrentWidget(self._canvas_box)
                self.right_tabs.blockSignals(True)
                self.right_tabs.setCurrentWidget(self.overview)
                self.right_tabs.blockSignals(False)
                if self._pdf_window is not None:
                    self._pdf_window.raise_()
            else:
                self._right_stack.setCurrentWidget(self._overview_center)
            self._refresh_overviews()
        else:
            self._right_stack.setCurrentWidget(self._canvas_box)
            if self.right_tabs.currentWidget() is self.overview:
                self.right_tabs.blockSignals(True)
                self.right_tabs.setCurrentWidget(self.pdf_view)
                self.right_tabs.blockSignals(False)
        self._set_view_marks(mode)
        self._update_counter()

    def _update_counter(self) -> None:
        if not hasattr(self, "view_bar"):
            return
        if self._master_mode:
            text = "Master"
        else:
            text = f"Slide {self.current + 1} of {len(self.deck.slides)}"
        self.view_bar.set_counter(text)
        for ov in (self.overview, self._overview_center):
            ov.select(self.current)

    # ---------------- objects ----------------
    def _place_stacked(self, obj):
        """Position a freshly created object just below the bottom-most
        existing object so new boxes stack instead of landing on top of
        each other (matches how beamer flows locked content downward)."""
        others = [o for o in self.slide.objects
                  if o is not obj and hasattr(o, "y") and hasattr(o, "h")]
        if not others:
            return
        last = max(others, key=lambda o: o.y + o.h)
        obj.x = round(last.x, 4)
        # Match the previous box's width for text/tables so a second block
        # lines up; keep a picture's own size to preserve its aspect ratio.
        if not isinstance(obj, SlidePicture):
            obj.w = last.w
        new_y = last.y + last.h + 0.02
        if new_y + obj.h > 1.0:
            new_y = max(0.0, 1.0 - obj.h)
        obj.y = round(new_y, 4)

    def _add_text(self):
        # As PowerPoint: a new text box holds its text in the middle.
        obj = SlideText(valign="middle")
        self._place_stacked(obj)
        self.slide.objects.append(obj)
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _add_picture(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose image", "", IMAGE_FILTER)
        obj = SlidePicture(path=ensure_raster(path) or "")
        self._place_stacked(obj)
        self.slide.objects.append(obj)
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _add_video(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Choose video", "", VIDEO_FILTER)
        if not path:
            return
        obj = SlideVideo(path=path)
        self._place_stacked(obj)
        self.slide.objects.append(obj)
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _edit_video(self, item=None):
        item = item or self._selected_item()
        if item is None or not isinstance(item.obj, SlideVideo):
            return
        if edit_video(item.obj, self):
            item._pix_path = None      # poster may have changed
            item.update()
            self._touch_current()

    @staticmethod
    def _ktex_sidecar(item):
        p = (item.obj.path or "").strip()
        if not p:
            return None
        from . import ktex_elements as K
        try:
            return K.read_sidecar(Path(p))
        except Exception:
            return None

    def _put_image_in(self, obj, path: str) -> None:
        """Put the image at *path* into picture *obj*, fitted to its box:
        as big as fits, centred, never stretched (undoable)."""
        from PySide6.QtGui import QImageReader
        from .model import fit_rect
        size = QImageReader(path).size()
        if size.isValid():
            ar = self.scene.page_w / self.scene.page_h
            obj.x, obj.y, obj.w, obj.h = (round(v, 4) for v in fit_rect(
                obj.x, obj.y, obj.w, obj.h, size.width(), size.height(),
                ar))
        obj.path = path
        obj.keep_aspect = True
        obj.crop_l = obj.crop_t = obj.crop_r = obj.crop_b = 0.0
        self._reload_scene()
        self._touch_current()

    def _on_video_dropped(self, path, scene_pos):
        """A video file dragged onto the slide: dropped on a video it
        replaces that video's file; elsewhere a new video is placed centred
        on the drop point, in the video's own proportions (its first frame
        as the poster the PDF shows)."""
        for it in self.scene.items(scene_pos):
            if isinstance(it, VideoBoxItem) and it in self._items:
                it.stop_play()
                it.obj.path = path
                it.update()
                self._touch_current()
                return
        ratio = 16 / 9
        poster = ""
        try:
            from .video_player import first_frame
            png, _dur = first_frame(path, 3000)
            if png:
                from PySide6.QtGui import QImage
                img = QImage.fromData(png)
                if img.width() > 0 and img.height() > 0:
                    ratio = img.width() / img.height()
                d = self._figures_dir()
                n = 1
                while (d / f"poster_{n:03d}.png").exists():
                    n += 1
                (d / f"poster_{n:03d}.png").write_bytes(png)
                poster = str(d / f"poster_{n:03d}.png")
        except Exception:
            pass
        g = self.scene.gap
        cw = (1 - 2 * g) * self.scene.page_w
        ch = (1 - 2 * g) * self.scene.page_h
        ox, oy = g * self.scene.page_w, g * self.scene.page_h
        w = 0.5
        h = min(0.85, w * (cw / ch) / ratio)
        w = h * ratio * ch / cw
        x = max(0.0, min(1 - w, (scene_pos.x() - ox) / cw - w / 2))
        y = max(0.0, min(1 - h, (scene_pos.y() - oy) / ch - h / 2))
        self.slide.objects.append(SlideVideo(
            path=path, poster=poster, x=round(x, 4), y=round(y, 4),
            w=round(w, 4), h=round(h, 4)))
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _on_image_dropped(self, path, scene_pos):
        """An image file was dragged onto the canvas: dropped on a picture
        (an empty placeholder or not), it goes into that picture, fitted
        to its box; elsewhere a new picture is placed centred on the drop
        point, in the image's own proportions."""
        for it in self.scene.items(scene_pos):
            if isinstance(it, PictureBoxItem) and it in self._items \
                    and self._ktex_sidecar(it) is None:
                self._put_image_in(it.obj, ensure_raster(path) or path)
                return
        g = self.scene.gap
        cw = (1 - 2 * g) * self.scene.page_w
        ch = (1 - 2 * g) * self.scene.page_h
        ox, oy = g * self.scene.page_w, g * self.scene.page_h
        w = h = 0.3
        x = (scene_pos.x() - ox) / cw - w / 2
        y = (scene_pos.y() - oy) / ch - h / 2
        x = max(0.0, min(1 - w, x))
        y = max(0.0, min(1 - h, y))
        obj = SlidePicture(x=round(x, 4), y=round(y, 4), w=w, h=h,
                           path="", keep_aspect=True)
        self.slide.objects.append(obj)
        self._put_image_in(obj, path)
        self._select_last()

    def _add_table(self):
        self._insert_table(2, 2)

    def _insert_table(self, rows, cols, style=None):
        from .table_styles import apply_table_style
        obj = SlideTable(rows=[["" for _ in range(cols)] for _ in range(rows)])
        if style is not None:
            apply_table_style(obj, style)
        self._place_stacked(obj)
        self.slide.objects.append(obj)
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _insert_table_picker(self):
        """Pop up the hover-to-size grid (PowerPoint-style)."""
        from PySide6.QtGui import QCursor
        from PySide6.QtWidgets import QMenu, QWidgetAction
        from .table_styles import TableGridPicker
        menu = QMenu(self)
        picker = TableGridPicker()
        act = QWidgetAction(menu)
        act.setDefaultWidget(picker)
        menu.addAction(act)
        menu.addSeparator()
        menu.addAction("Table design…", self._table_design_dialog)
        picker.picked.connect(
            lambda r, c: (menu.close(), self._insert_table(r, c)))
        menu.exec(QCursor.pos())

    def _table_design_dialog(self):
        from .table_styles import TableStyleGallery, apply_table_style
        item = self._selected_item()
        target = (item.obj if item is not None
                  and isinstance(item.obj, SlideTable) else None)
        dlg = TableStyleGallery(self)
        if dlg.exec() and dlg.chosen is not None:
            if target is None:
                self._insert_table(3, 3, dlg.chosen)
            else:
                apply_table_style(target, dlg.chosen)
                self._reload_scene()
                self._select_object(target)
                self._touch_current()

    def _add_equation(self):
        """KherveTeX's equation builder. Its inline / display / numbered
        choice doesn't apply on a slide (the box is the layout), so it's
        hidden."""
        from .equation_editor import EquationEditorDialog
        dlg = EquationEditorDialog(self, show_layout=False)
        if dlg.exec() and dlg.latex():
            # Wide, so the maths stays on one line in the PDF as on the
            # canvas (inline maths would otherwise break at + or =).
            obj = SlideText(text=f"${dlg.latex()}$", font_pt=28,
                            align="center", x=0.08, w=0.84, h=0.14,
                            locked=False)
            self._place_stacked(obj)
            obj.x, obj.w = 0.08, 0.84     # keep it wide (see above)
            self.slide.objects.append(obj)
            self._reload_scene()
            self._select_last()
            self._touch_current()

    def _figures_dir(self) -> Path:
        """Where drawings and chemical structures are saved: a figures/
        folder beside the presentation (a temp folder until it's saved)."""
        # The presentation's working folder, not a folder beside it:
        # saving packs every file it uses into the .kslide.
        d = (kslide_file.work_dir(self.path) if self.path
             else Path(tempfile.gettempdir()) / "kherveslide_drawings")
        d.mkdir(parents=True, exist_ok=True)
        return d

    def _add_chemistry(self):
        """A reaction / formula typeset by mhchem, e.g. 2H2 + O2 -> 2H2O."""
        from .equation_editor import ChemistryEditorDialog
        dlg = ChemistryEditorDialog(self)
        if dlg.exec() and dlg.latex():
            obj = SlideText(text=f"${dlg.latex()}$", font_pt=28,
                            align="center", x=0.08, w=0.84, h=0.14,
                            locked=False)
            self._place_stacked(obj)
            obj.x, obj.w = 0.08, 0.84     # keep it wide (see above)
            self.slide.objects.append(obj)
            self._reload_scene()
            self._select_last()
            self._touch_current()

    def _compile_figure(self, tex: str, out_pdf: Path) -> tuple[bool, str]:
        """Compile a standalone figure to *out_pdf*, keeping the UI alive
        meanwhile (a first compile may fetch packages)."""
        import threading
        if not tectonic_available():
            return False, "LaTeX (tectonic) is not available."
        box: dict = {}
        workdir = Path(tempfile.gettempdir()) / "kherveslide_figure"

        def run():
            box["r"] = compile_tex(tex, workdir, "figure")
        t = threading.Thread(target=run, daemon=True)
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            t.start()
            while t.is_alive():
                QApplication.processEvents()
                t.join(0.03)
        finally:
            QApplication.restoreOverrideCursor()
        r = box.get("r")
        if r is None or not (r.ok and r.pdf_path):
            return False, self._clean_log(getattr(r, "log", "") or "")
        shutil.copy2(r.pdf_path, out_pdf)
        return True, ""

    def _compile_figure_quiet(self, tex: str,
                              out_pdf: Path) -> tuple[bool, str]:
        """_compile_figure for a worker thread (an element's live preview):
        no event loop, its own folder."""
        if not tectonic_available():
            return False, "LaTeX (tectonic) is not available."
        workdir = Path(tempfile.mkdtemp(prefix="kherveslide_element_"))
        try:
            r = compile_tex(tex, workdir, "figure")
            if not (r.ok and r.pdf_path):
                return False, self._clean_log(r.log or "")
            shutil.copy2(r.pdf_path, out_pdf)
            return True, ""
        finally:
            shutil.rmtree(workdir, ignore_errors=True)

    def _add_chem_structure(self, item=None):
        """A 2-D molecule drawn by chemfig, compiled once to a vector PDF
        placed as a picture; its chemfig source is kept beside it (.chemfig)
        so double-clicking reopens the structure editor."""
        from . import chemfig
        from .equation_editor import ChemfigEditorDialog
        existing = Path(item.obj.path) if item is not None else None
        src = existing.with_suffix(".chemfig") if existing else None
        initial = src.read_text(encoding="utf-8") if src and src.exists() \
            else ""
        dlg = ChemfigEditorDialog(self, initial_latex=initial)
        if not dlg.exec() or not dlg.latex():
            return
        body = dlg.latex()
        if existing is not None:
            pdf = existing.with_suffix(".pdf")
        else:
            d = self._figures_dir()
            n = 1
            while (d / f"structure_{n:03d}.pdf").exists():
                n += 1
            pdf = d / f"structure_{n:03d}.pdf"
        ok, log = self._compile_figure(chemfig.build_preview_doc(body), pdf)
        if not ok:
            QMessageBox.warning(self, "Chemical structure",
                                "The structure could not be compiled:\n\n"
                                + log[-1200:])
            return
        pdf.with_suffix(".chemfig").write_text(body, encoding="utf-8")
        if item is not None:
            item.obj.path = str(pdf)
            item._pix_path = None
            item.update()
            self._touch_current()
            return
        obj = SlidePicture(path=str(pdf), x=0.3, y=0.3, w=0.35, h=0.35,
                           keep_aspect=True, locked=False)
        self._place_stacked(obj)
        self.slide.objects.append(obj)
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _theme_primary(self) -> str:
        """The presentation's main colour (the theme's accent)."""
        return theme_colours(self.deck)["accent"]

    def _add_flowchart(self, item=None):
        """The flowchart builder: the chart is compiled to a vector PDF
        placed as a picture, with its source (.flow.json, reopened on
        double-click) and its TikZ (.tikz, reusable in any LaTeX
        document) kept beside it."""
        from . import flowchart
        from .flowchart_builder import FlowchartBuilderDialog
        existing = Path(item.obj.path) if item is not None else None
        chart = None
        if existing is not None:
            src = existing.with_suffix(".flow.json")
            try:
                chart = flowchart.Flowchart.from_json(
                    src.read_text(encoding="utf-8"))
            except (OSError, ValueError, TypeError):
                chart = None
        dlg = FlowchartBuilderDialog(self, chart, self._theme_primary())
        if not dlg.exec() or dlg.result_pdf is None:
            return
        if existing is not None:
            pdf = existing.with_suffix(".pdf")
        else:
            d = self._figures_dir()
            n = 1
            while (d / f"flowchart_{n:03d}.pdf").exists():
                n += 1
            pdf = d / f"flowchart_{n:03d}.pdf"
        pdf.write_bytes(dlg.result_pdf)
        pdf.with_suffix(".flow.json").write_text(
            dlg.result_chart.to_json(), encoding="utf-8")
        pdf.with_suffix(".tikz").write_text(dlg.result_tikz,
                                            encoding="utf-8")
        if item is not None:
            item.obj.path = str(pdf)
            item._pix_path = None
            item.update()
            self._touch_current()
            return
        obj = SlidePicture(path=str(pdf), x=0.15, y=0.2, w=0.7, h=0.66,
                           keep_aspect=True, locked=False)
        self.slide.objects.append(obj)
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _add_drawing(self):
        dlg = DrawingDialog(self._figures_dir(), self)
        dlg.drawingSaved.connect(self._on_drawing_saved)
        dlg.exec()

    def _edit_drawing(self, item):
        """Reopen a drawing in the full drawing editor (its .svg source)."""
        png = Path(item.obj.path).with_suffix(".png")
        dlg = DrawingDialog(png.parent, self, existing_path=png)

        def saved(path):
            item.obj.path = self._drawing_file(path)
            item._pix_path = None
            item.update()
            self._touch_current()
        dlg.drawingSaved.connect(saved)
        dlg.exec()

    @staticmethod
    def _drawing_file(png_path) -> str:
        """The drawing's vector PDF when it has one (sharp in the slides),
        else its PNG."""
        pdf = Path(png_path).with_suffix(".pdf")
        return str(pdf) if pdf.exists() else str(png_path)

    def _on_drawing_saved(self, png_path):
        obj = SlidePicture(path=self._drawing_file(png_path), w=0.4, h=0.4,
                           keep_aspect=True, locked=False)
        self._place_stacked(obj)
        self.slide.objects.append(obj)
        self._reload_scene()
        self._select_last()
        self._touch_current()

    def _table_op(self, op):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideTable):
            self.statusBar().showMessage("Select a table first")
            return
        rows = item.obj.rows
        ncols = max((len(r) for r in rows), default=1)
        if op == "add_row":
            rows.append([""] * ncols)
        elif op == "add_col":
            for r in rows:
                r.append("")
        elif op == "del_row" and len(rows) > 1:
            rows.pop()
        elif op == "del_col" and ncols > 1:
            for r in rows:
                if len(r) > 1:
                    r.pop()
        elif op == "header":
            item.obj.header = not item.obj.header
        elif op == "caption":
            text, ok = QInputDialog.getText(self, "Table caption", "Caption:",
                                            text=item.obj.caption)
            if not ok:
                return
            item.obj.caption = text
        self._reload_scene()
        if self._items:
            self._items[self.slide.objects.index(item.obj)].setSelected(True)
        self._touch_current()

    def _select_last(self):
        if self._items:
            self._items[-1].setSelected(True)

    def _delete_selected(self):
        objs = [it.obj for it in self._selected_items()]
        if not objs:
            return
        for o in objs:
            if o in self.slide.objects:
                self.slide.objects.remove(o)
        self._reload_scene()
        self._touch_current()

    def _selected_items(self):
        out = []
        for it in self._items:
            try:
                if it.isSelected():
                    out.append(it)
            except RuntimeError:
                continue
        return out

    def _extend_group_selection(self):
        """When any selected object belongs to a group, select the whole
        group so it moves / deletes as one."""
        sel = self._selected_items()
        gids = {getattr(it.obj, "group", 0) for it in sel
                if getattr(it.obj, "group", 0)}
        if not gids:
            return
        self._sel_guard = True
        try:
            for it in self._items:
                try:
                    if getattr(it.obj, "group", 0) in gids \
                            and not it.isSelected():
                        it.setSelected(True)
                except RuntimeError:
                    continue
        finally:
            self._sel_guard = False

    def _next_group_id(self):
        ids = [getattr(o, "group", 0) for o in self.slide.objects]
        return (max(ids) if ids else 0) + 1

    def _group_selected(self):
        objs = [it.obj for it in self._selected_items()]
        if len(objs) < 2:
            self.statusBar().showMessage(
                "Select two or more objects to group", 4000)
            return
        gid = self._next_group_id()
        for o in objs:
            o.group = gid
        self._touch_current()
        self.statusBar().showMessage(f"Grouped {len(objs)} objects", 4000)

    def _ungroup_selected(self):
        gids = {getattr(it.obj, "group", 0) for it in self._selected_items()
                if getattr(it.obj, "group", 0)}
        if not gids:
            self.statusBar().showMessage("No group selected", 4000)
            return
        n = 0
        for o in self.slide.objects:
            if getattr(o, "group", 0) in gids:
                o.group = 0
                n += 1
        self._touch_current()
        self.statusBar().showMessage(f"Ungrouped {n} objects", 4000)

    # ── Arrange ▸ Align / Distribute, and nudging (arrange.py) ──────────
    def _align_menu(self) -> QMenu:
        m = QMenu("Align", self)
        for how, label in (("left", "Align Left"), ("center", "Align Center"),
                           ("right", "Align Right"), ("top", "Align Top"),
                           ("middle", "Align Middle"),
                           ("bottom", "Align Bottom")):
            m.addAction(icons.align_objects(how), label,
                        lambda h=how: self._align(h))
            if how == "right":
                m.addSeparator()
        m.addSeparator()
        m.addAction(icons.align_objects("distribute_h"),
                    "Distribute Horizontally",
                    lambda: self._distribute("h"))
        m.addAction(icons.align_objects("distribute_v"),
                    "Distribute Vertically",
                    lambda: self._distribute("v"))
        m.addSeparator()
        to_slide = m.addAction("Align to Slide")
        to_slide.setCheckable(True)
        to_slide.setChecked(getattr(self, "_align_to_slide", False))
        to_slide.toggled.connect(
            lambda on: setattr(self, "_align_to_slide", on))
        sel = m.addAction("Align Selected Objects")
        sel.setCheckable(True)
        sel.setChecked(not getattr(self, "_align_to_slide", False))
        sel.toggled.connect(
            lambda on: setattr(self, "_align_to_slide", not on))
        m.aboutToShow.connect(lambda: (
            to_slide.setChecked(getattr(self, "_align_to_slide", False)),
            sel.setChecked(not getattr(self, "_align_to_slide", False))))
        return m

    def _arranged(self, objs) -> None:
        """After objects moved in the model: redraw them, keep them
        selected, record one undo step."""
        keep = {id(o) for o in objs}
        from . import arrange
        arrange.reroute(self.slide.objects)    # connectors follow
        self._reload_scene()
        for it in self.scene.items():
            if id(getattr(it, "obj", None)) in keep:
                it.setSelected(True)
        self._touch_current()

    def _sel_objs(self) -> list:
        return [it.obj for it in self._selected_items()
                if hasattr(it.obj, "x") and hasattr(it.obj, "w")]

    def _align(self, how: str) -> None:
        from . import arrange
        objs = self._sel_objs()
        to_slide = True if getattr(self, "_align_to_slide", False) else None
        if arrange.align(objs, how, to_slide):
            self._arranged(objs)

    def _distribute(self, axis: str) -> None:
        from . import arrange
        objs = self._sel_objs()
        if arrange.distribute(objs, axis,
                              getattr(self, "_align_to_slide", False)):
            self._arranged(objs)
        elif len(objs) < 3:
            self.statusBar().showMessage(
                "Distribute: select three objects or more (or tick Align "
                "to Slide)", 4000)

    def _nudge(self, dx: int, dy: int, fine: bool) -> None:
        """The arrow keys move the selection: a grid step, or a hair with
        Alt / Ctrl (as PowerPoint)."""
        from . import arrange
        objs = self._sel_objs()
        if not objs:
            return
        step = 0.002 if fine else 0.01
        if arrange.nudge(objs, dx * step, dy * step):
            self._arranged(objs)

    # ── Size: Height / Width in cm, and Size & Position… (PowerPoint) ──
    def _size_rows(self, tag: str) -> list:
        """Height and Width boxes (cm) for a Size group, plus a button for
        the exact place and angle."""
        from PySide6.QtWidgets import QDoubleSpinBox, QLabel
        boxes = getattr(self, "_size_boxes", [])
        self._size_boxes = boxes
        rows = []
        for key, label in (("h", "Height"), ("w", "Width")):
            sb = QDoubleSpinBox()
            sb.setRange(0.05, 100.0)
            sb.setDecimals(2)
            sb.setSingleStep(0.1)
            sb.setSuffix(" cm")
            sb.setKeyboardTracking(False)
            sb.setFixedWidth(92)
            sb.setToolTip(f"The selected object's {label.lower()}, as "
                          "PowerPoint's Size group")
            sb.valueChanged.connect(lambda v, k=key: self._set_size_cm(k, v))
            boxes.append((key, sb))
            w = QWidget()
            lay = QHBoxLayout(w)
            lay.setContentsMargins(0, 0, 0, 0)
            lab = QLabel(label)
            lab.setFixedWidth(44)
            lay.addWidget(lab)
            lay.addWidget(sb)
            rows.append([w])
        pos = QAction(icons.pic_size(), "Size && Position…", self)
        pos.setToolTip("Type the exact size, place on the slide and angle")
        pos.triggered.connect(self._size_position_dialog)
        rows.append([pos])
        return rows

    def _sync_size_boxes(self) -> None:
        from .canvas import content_cm
        objs = self._sel_objs() if hasattr(self, "scene") else []
        o = objs[0] if len(objs) == 1 else None
        cw, ch = content_cm(self.deck)
        for key, sb in getattr(self, "_size_boxes", []):
            sb.blockSignals(True)
            sb.setEnabled(o is not None)
            if o is not None:
                sb.setValue(abs(o.h) * ch if key == "h" else abs(o.w) * cw)
            sb.blockSignals(False)

    def _set_size_cm(self, key: str, cm: float) -> None:
        """Set the selected object's height or width in cm (keeping its
        proportions when it is a picture with its aspect locked)."""
        from .canvas import content_cm
        objs = self._sel_objs()
        if len(objs) != 1:
            return
        o = objs[0]
        cw, ch = content_cm(self.deck)
        new = cm / (ch if key == "h" else cw)
        old = abs(o.h if key == "h" else o.w)
        if old <= 0 or abs(new - old) < 1e-5:
            return
        sign = -1 if (o.h if key == "h" else o.w) < 0 else 1
        if key == "h":
            o.h = round(sign * new, 4)
        else:
            o.w = round(sign * new, 4)
        if getattr(o, "keep_aspect", False):
            k = new / old
            if key == "h":
                o.w = round(o.w * k, 4)
            else:
                o.h = round(o.h * k, 4)
        self._arranged([o])
        self._sync_size_boxes()

    def _size_position_dialog(self) -> None:
        """PowerPoint's Size & Position: exact width, height, distance from
        the slide's top-left corner (cm) and angle."""
        from PySide6.QtWidgets import (QDialog, QDialogButtonBox,
                                       QDoubleSpinBox, QFormLayout)
        from .canvas import content_cm
        objs = self._sel_objs()
        if len(objs) != 1:
            self.statusBar().showMessage("Select one object", 3000)
            return
        o = objs[0]
        cw, ch = content_cm(self.deck)
        dlg = QDialog(self)
        dlg.setWindowTitle("Size & Position")
        form = QFormLayout(dlg)

        def spin(v, lo, hi, suffix):
            sb = QDoubleSpinBox()
            sb.setRange(lo, hi)
            sb.setDecimals(2)
            sb.setSuffix(suffix)
            sb.setValue(v)
            return sb
        x0, x1 = sorted((o.x, o.x + o.w))
        y0, y1 = sorted((o.y, o.y + o.h))
        sw = spin((x1 - x0) * cw, 0.0, 100, " cm")
        sh = spin((y1 - y0) * ch, 0.0, 100, " cm")
        sx = spin(x0 * cw, -100, 100, " cm")
        sy = spin(y0 * ch, -100, 100, " cm")
        form.addRow("Width", sw)
        form.addRow("Height", sh)
        form.addRow("From the left edge", sx)
        form.addRow("From the top edge", sy)
        rot = None
        if hasattr(o, "rotation"):
            rot = spin(o.rotation, -180, 180, "°")
            form.addRow("Rotation", rot)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(dlg.accept)
        bb.rejected.connect(dlg.reject)
        form.addRow(bb)
        if dlg.exec() != QDialog.Accepted:
            return
        sx_, sy_ = (1 if o.w >= 0 else -1), (1 if o.h >= 0 else -1)
        w, h = sw.value() / cw, sh.value() / ch
        o.w, o.h = round(sx_ * w, 4), round(sy_ * h, 4)
        left, top = sx.value() / cw, sy.value() / ch
        o.x = round(left if sx_ > 0 else left + w, 4)
        o.y = round(top if sy_ > 0 else top + h, 4)
        if rot is not None:
            o.rotation = rot.value()
        self._arranged([o])
        self._sync_size_boxes()

    def _update_connectors(self, item=None) -> None:
        """Connectors (arrange.py): a dropped line end glues to the
        connection point under it (or comes free); a whole line moved
        comes free of both shapes; then every glued end follows its
        shape."""
        from . import arrange
        from .canvas import LineBoxItem
        objs = self.slide.objects
        if isinstance(item, LineBoxItem):
            ln = item.obj
            end = getattr(item, "dropped_end", None)
            if end:
                hit = getattr(item, "glue_target", None)
                if hit is not None:
                    arrange.glue(ln, end, hit[0], hit[1], objs)
                else:
                    setattr(ln, f"{end}_to", [])
                item.glue_target = None
            elif ln.start_to or ln.end_to:
                # Dragged away as a whole (not just clicked): it comes free.
                by = {getattr(o, "uid", ""): o for o in objs}
                for e, (px, py) in (("start", (ln.x, ln.y)),
                                    ("end", (ln.x + ln.w, ln.y + ln.h))):
                    g = getattr(ln, f"{e}_to")
                    if g and g[0] in by:
                        sx, sy = arrange.site(by[g[0]], g[1])
                        if abs(sx - px) > 2e-3 or abs(sy - py) > 2e-3:
                            ln.start_to, ln.end_to = [], []
                            break
        if arrange.reroute(objs):
            for it in self.scene.items():
                if isinstance(it, LineBoxItem) and (it.obj.start_to
                                                    or it.obj.end_to):
                    it._resync()

    # ── Edit Points and Merge Shapes (freeform.py, shape_ops.py) ─────────
    def _edit_shape_menu(self) -> QMenu:
        m = QMenu("Edit Shape", self)
        m.addAction(icons.edit_points(), "Edit Points", self._edit_points)
        return m

    def _merge_menu(self) -> QMenu:
        m = QMenu("Merge Shapes", self)
        for op, label in (("union", "Union"), ("combine", "Combine"),
                          ("intersect", "Intersect"),
                          ("subtract", "Subtract")):
            m.addAction(label, lambda o=op: self._merge_shapes(o))
        return m

    def _slide_aspect(self) -> float:
        from .canvas import content_cm
        cw, ch = content_cm(self.deck)
        return cw / ch if ch else 16 / 9

    def _edit_points(self) -> None:
        """PowerPoint's Edit Points: the shape becomes a freeform (same
        look) whose points can be dragged."""
        from . import freeform
        from .canvas import ShapeBoxItem
        item = self._selected_item()
        if not isinstance(item, ShapeBoxItem):
            self.statusBar().showMessage("Select a shape to edit its points",
                                         3000)
            return
        o = item.obj
        if o.shape != "freeform" or o.rotation or o.flip_h or o.flip_v:
            freeform.bake(o, self._slide_aspect())
            self._arranged([o])
        it = next((i for i in self.scene.items()
                   if getattr(i, "obj", None) is o), None)
        if isinstance(it, ShapeBoxItem):
            if not getattr(it, "_ep_hooked", False):
                it.pointsEdited.connect(self._touch_current)
                it._ep_hooked = True
            it.start_edit_points()
            self.statusBar().showMessage(
                "Edit Points: drag a black point — Esc or a click elsewhere "
                "when done", 6000)

    def _merge_shapes(self, op: str) -> None:
        """Merge the selected shapes into one (the bottom-most one's
        formatting; Subtract keeps it and cuts the others out)."""
        from .shape_ops import merge
        sel = {id(x) for x in self._sel_objs()}
        objs = [o for o in self.slide.objects
                if isinstance(o, SlideShape) and id(o) in sel]
        if len(objs) < 2:
            self.statusBar().showMessage(
                "Merge Shapes: select two shapes or more", 4000)
            return
        out = merge(objs, op, self._slide_aspect())
        at = self.slide.objects.index(objs[0])
        for o in objs:
            self.slide.objects.remove(o)
        if out is None:
            self.statusBar().showMessage("Nothing is left of the shapes "
                                         "(they do not overlap)", 4000)
            self._arranged([])
            return
        self.slide.objects.insert(at, out)
        self._arranged([out])

    def _duplicate_dragged(self, moved) -> None:
        """Ctrl / Cmd-drag (or Alt-drag): the dragged objects are copies,
        the originals stay where they were — as PowerPoint. The copies go
        on top and stay selected; one undo step."""
        objs = self.slide.objects
        gids = {}
        nxt = max([getattr(o, "group", 0) for o in objs] + [0]) + 1
        copies = []
        for o, x, y in moved:
            if o not in objs:
                continue
            c = copy.deepcopy(o)
            g = getattr(o, "group", 0)
            if g:
                if g not in gids:
                    gids[g] = nxt
                    nxt += 1
                c.group = gids[g]
            o.x, o.y = x, y                   # the original stays put
            copies.append(c)
        if copies:
            objs.extend(copies)
            self.scene.clearSelection()
            self._arranged(copies)

    def _zorder(self, how):
        item = self._selected_item()
        if item is None:
            return
        idx = self.slide.objects.index(item.obj)
        fn = {"raise": raise_object, "lower": lower_object,
              "front": to_front, "back": to_back}[how]
        new_idx = fn(self.slide, idx)
        self._reload_scene()
        if 0 <= new_idx < len(self._items):
            self._items[new_idx].setSelected(True)
        self._touch_current()

    def _selected_item(self):
        for it in self._items:
            try:
                if it.isSelected():
                    return it
            except RuntimeError:
                # The underlying C++ item was deleted (e.g. a stale entry
                # during a scene rebuild) — skip it rather than crash.
                continue
        return None

    # ---------------- clipboard: copy / cut / paste / duplicate ----------
    _OBJ_MIME = "application/x-kherveslide-objects"

    def _pdf_has_focus(self) -> bool:
        """The PDF frame (the slides) has the keyboard: Cut / Copy / Paste
        act on whole slides there, as PowerPoint's thumbnails."""
        w = QApplication.focusWidget()
        nav = getattr(self, "pdf_nav", None)
        return (nav is not None and w is not None and nav.isVisible()
                and (w is nav or nav.isAncestorOf(w)))

    def _copy_selected(self):
        if self._pdf_has_focus():
            self._copy_slides()
            return
        # Everything selected, in stacking order (the user: copying a
        # master's logo, bar and footer one by one was three trips).
        objs = {id(it.obj) for it in self._selected_items()}
        chosen = [o for o in self.slide.objects if id(o) in objs]
        if not chosen:
            return
        data = json.dumps([object_to_dict(o) for o in chosen]).encode("utf-8")
        md = QMimeData()
        md.setData(self._OBJ_MIME, QByteArray(data))
        QApplication.clipboard().setMimeData(md)
        self.statusBar().showMessage(
            f"Copied {len(chosen)} objects" if len(chosen) > 1 else "Copied")

    def _cut_selected(self):
        if self._pdf_has_focus():
            self._cut_slides()
            return
        if self._selected_items():
            self._copy_selected()
            self._delete_selected()

    def _duplicate_selected(self):
        item = self._selected_item()
        if item is None:
            return
        self._add_object(build_object(object_to_dict(item.obj)), offset=True)

    def _can_paste(self):
        md = QApplication.clipboard().mimeData()
        return bool(md and (md.hasFormat(self._OBJ_MIME) or md.hasImage()
                            or _has_metafile(md) or _dropped_image(md)))

    def _clipboard_has_image(self):
        md = QApplication.clipboard().mimeData()
        return bool(md and (md.hasImage() or _has_metafile(md)
                            or _dropped_image(md)))

    def _paste(self, scene_pos=None):
        if self._pdf_has_focus() and self._slides_on_clipboard():
            self._paste_slides()
            return
        if not isinstance(scene_pos, QPointF):   # menu/shortcut pass a bool
            scene_pos = None
        cb = QApplication.clipboard()
        md = cb.mimeData()
        if md.hasFormat(self._OBJ_MIME):
            try:
                objs = json.loads(bytes(md.data(self._OBJ_MIME)).decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                return
            pasted = []
            for d in objs:
                o = build_object(d)
                self._offset(o)
                self.slide.objects.append(o)
                pasted.append(o)
            self._reload_scene()
            for it in self._items:
                if any(it.obj is o for o in pasted):
                    it.setSelected(True)
            self._touch_current()
            return
        # A Windows metafile (a graph copied from Origin / Excel /
        # PowerPoint) is rendered to PNG — sharper than the bitmap copy.
        path = from_mime(md)
        img = cb.image()
        if path is None and img is not None and not img.isNull():
            path = self._save_clipboard_image(img)
        if path is None:
            path = _dropped_image(md)
        if not path:
            return
        # If a picture box is selected, drop the image straight into it
        # (fills an empty placeholder); otherwise add a new floating image.
        item = self._selected_item()
        if item is not None and isinstance(item.obj, SlidePicture):
            self._set_picture_path(item, path)
            return
        self._on_image_dropped(
            path, scene_pos or QPointF(self.scene.page_w / 2,
                                       self.scene.page_h / 2))

    def _set_picture_path(self, item, path):
        item.obj.path = path
        item._pix_path = None          # force pixmap reload
        item.update()
        self._touch_current()
        self.statusBar().showMessage("Image pasted into the picture box")

    def _add_object(self, obj, offset=False):
        if offset:
            self._offset(obj)
        self.slide.objects.append(obj)
        self._reload_scene()
        self._select_last()
        self._touch_current()

    @staticmethod
    def _offset(obj):
        if hasattr(obj, "x"):
            obj.x = round(min(0.92, obj.x + 0.03), 4)
            obj.y = round(min(0.92, obj.y + 0.03), 4)

    def _save_clipboard_image(self, img):
        base = (self.path.parent if self.path
                else Path(tempfile.gettempdir()) / "kherveslide_pasted")
        base.mkdir(parents=True, exist_ok=True)
        i = 1
        while True:
            p = base / f"pasted_{i:03d}.png"
            if not p.exists():
                break
            i += 1
        img.save(str(p), "PNG")
        return str(p)

    # ---------------- canvas right-click menu ----------------
    def _select_box_at(self, scene_pos):
        """Select the topmost box whose rectangle contains *scene_pos*."""
        hit = None
        for it in self._items:            # later items paint on top
            try:
                if it.scene_rect().contains(scene_pos):
                    hit = it
            except RuntimeError:
                continue
        if hit is not None and not hit.isSelected():
            self.scene.clearSelection()
            hit.setSelected(True)
        return hit

    def _canvas_context_menu(self, global_pos, scene_pos):
        # Right-clicking a box selects it first, so the menu always acts on
        # the box under the cursor (no need to left-click it beforehand).
        on_canvas = isinstance(scene_pos, QPointF)
        hit = self._select_box_at(scene_pos) if on_canvas else None
        menu = QMenu(self)
        # Right-click on empty canvas → quick "add object" menu.
        if on_canvas and hit is None:
            self.scene.clearSelection()
            menu.addAction("Add text box", self._add_text)
            menu.addAction("Add image…", self._add_picture)
            menu.addAction("Add table", self._add_table)
            menu.addAction(self.act_equation_builder)
            menu.addAction(self.act_chemistry)
            menu.addAction(self.act_chemfig)
            menu.addAction(self.act_flowchart)
            menu.addAction("Add drawing…", self._add_drawing)
            menu.addSeparator()
            paste = menu.addAction("Paste", lambda: self._paste(scene_pos))
            paste.setEnabled(self._can_paste())
            menu.exec(global_pos)
            return
        item = self._selected_item()
        if item is not None:
            # Clipboard first, with Paste right next to Copy.
            menu.addAction("Copy", self._copy_selected)
            paste = menu.addAction("Paste", lambda: self._paste(scene_pos))
            paste.setEnabled(self._can_paste())
            menu.addAction("Cut", self._cut_selected)
            menu.addAction("Duplicate", self._duplicate_selected)
            menu.addAction("Delete", self._delete_selected)
            menu.addSeparator()
            sel = self._selected_items()
            if len(sel) > 1:
                menu.addAction("Group", self._group_selected)
            if any(getattr(it.obj, "group", 0) for it in sel):
                menu.addAction("Ungroup", self._ungroup_selected)
            if len(sel) > 1 or any(getattr(it.obj, "group", 0) for it in sel):
                menu.addSeparator()
            positioned = isinstance(item.obj, (SlideLine, SlideShape,
                                               SlideVideo))
            if isinstance(item.obj, SlideVideo) and len(sel) <= 1:
                v = item.obj
                menu.addAction("Pause" if item.playing() else "Play",
                               item.toggle_play)
                if getattr(item, "_player", None):
                    menu.addAction("Stop", item.stop_play)
                auto = menu.addAction("Start Automatically")
                auto.setCheckable(True)
                auto.setChecked(v.autoplay)
                auto.toggled.connect(
                    lambda on, v=v: self._video_set(v, autoplay=on))
                lp = menu.addAction("Loop until Stopped")
                lp.setCheckable(True)
                lp.setChecked(v.loop)
                lp.toggled.connect(lambda on, v=v: self._video_set(v, loop=on))
                menu.addSeparator()
            if not positioned:     # shapes / lines are always placed
                menu.addMenu(self._role_menu(sel or [item]))
                lay = menu.addAction(icons.latex_layout(),
                                     "LaTeX Layout (whole slide)")
                lay.setCheckable(True)
                lay.setChecked(not self.slide.free)
                lay.toggled.connect(self._set_latex_layout)
            menu.addAction("Bring to front", lambda: self._zorder("front"))
            menu.addAction("Send to back", lambda: self._zorder("back"))
            if isinstance(item.obj, SlideShape) and len(sel) == 1:
                menu.addAction(icons.edit_points(), "Edit Points",
                               self._edit_points)
            if sum(isinstance(i.obj, SlideShape) for i in sel) > 1:
                mm = self._merge_menu()
                mm.setIcon(icons.merge_shapes())
                menu.addMenu(mm)
            if isinstance(item.obj, SlidePicture):
                menu.addSeparator()
                menu.addAction("Crop", self._crop_selected)
                menu.addAction("Rotate left 90°",
                               lambda: self._rotate_selected(-90))
                menu.addAction("Rotate right 90°",
                               lambda: self._rotate_selected(90))
                lock = menu.addAction("Lock aspect ratio")
                lock.setCheckable(True)
                lock.setChecked(item.obj.keep_aspect)
                lock.toggled.connect(self._toggle_pic_lock)
                menu.addAction("Transparency…", self._set_pic_opacity)
                menu.addAction("Replace image…", self._pick_image)
                pst = menu.addAction("Paste image here",
                                     lambda: self._paste(scene_pos))
                pst.setEnabled(self._clipboard_has_image())
                exp = menu.addAction("Export to PNG…", self._export_picture_png)
                exp.setEnabled(bool(item.obj.path))
            # As kTeX: the same place in the source and in the PDF.
            menu.addSeparator()
            menu.addAction("Show in Code",
                           lambda: self._visual_show_in("code"))
            menu.addAction("Show in PDF",
                           lambda: self._visual_show_in("pdf"))
            # Property dialogs live at the very bottom of the menu.
            menu.addSeparator()
            if isinstance(item.obj, SlideShape):
                menu.addAction("Shape properties…", self._shape_props_dialog)
            elif isinstance(item.obj, SlideLine):
                menu.addAction("Line / arrow properties…",
                               self._line_props_dialog)
            elif isinstance(item.obj, SlideTable):
                menu.addAction("Table design…", self._table_design_dialog)
                menu.addAction("Table properties…", self._table_props_dialog)
            elif isinstance(item.obj, SlideVideo):
                menu.addAction("Video properties…", self._edit_video)
            else:
                menu.addAction("Box style (border / fill)…",
                               self._box_style_dialog)
            if isinstance(item.obj, SlideText) and getattr(item.obj, "block", ""):
                menu.addAction("Block title…", self._set_block_title)
            menu.exec(global_pos)
            return
        paste = menu.addAction("Paste", lambda: self._paste(scene_pos))
        paste.setEnabled(self._can_paste())
        menu.exec(global_pos)

    # ---------------- Show in Visual / Code / PDF (as kTeX) ----------------
    def _add_show_in_pdf_menu(self, preview) -> None:
        preview._extra_context_actions += [
            ("Show in Visual",
             lambda p=preview: self._pdf_show_in(p, "visual")),
            ("Show in Code", lambda p=preview: self._pdf_show_in(p, "code"))]

    def _visual_place(self):
        """The place in Visual: the selected box, and the word at the caret
        while it is being edited."""
        from .show_in import Place, word_in_box
        if self._master_mode or not 0 <= self.current < len(self.deck.slides):
            return None
        item = self._selected_item()
        if item is None and self._edit_hidden_item is not None:
            item = self._edit_hidden_item
        objs = self.deck.slides[self.current].objects
        if item is None or item.obj not in objs:
            return Place(self.current)
        oi = next(i for i, o in enumerate(objs) if o is item.obj)
        ed = self._editor()
        if ed is not None and self._edit_hidden_item is item:
            cur = ed.textCursor()
            if not cur.hasSelection():
                cur.select(QTextCursor.WordUnderCursor)
            word = cur.selectedText().strip()
            if word:
                # Which occurrence: count it in the editor's plain text.
                plain = ed.toPlainText()
                from .show_in import _nth
                return Place(self.current, oi, word,
                             _nth(plain, word, cur.selectionStart()))
        return Place(self.current, oi)

    def _visual_show_in(self, where: str) -> None:
        place = self._visual_place()
        if place is None:
            return
        if where == "code":
            self._show_place_in_code(place)
        else:
            self._show_place_in_pdf(place)

    def _code_place(self):
        from .show_in import place_in_source
        a, b = self.latex_view.caret()
        return place_in_source(self.latex_view.source(), self.deck, a, b)

    def _code_show_in_visual(self) -> None:
        place = self._code_place()
        if place is None:
            self.statusBar().showMessage(
                "That is not on a slide (the preamble is not in Visual).",
                4000)
            return
        self._show_place_in_visual(place)

    def _code_show_in_pdf(self) -> None:
        place = self._code_place()
        if place is None:
            self.statusBar().showMessage(
                "That is not on a slide of the PDF.", 4000)
            return
        self._show_place_in_pdf(place)

    def _pdf_show_in(self, preview, where: str) -> None:
        from .show_in import place_of_word, slide_of_page
        page, word = getattr(preview, "menu_place", (-1, ""))
        si = slide_of_page(self.deck, page) if page >= 0 else None
        if si is None:
            return
        place = place_of_word(self.deck, si, word)
        if where == "code":
            self._show_place_in_code(place)
        else:
            self._show_place_in_visual(place)

    def _show_place_in_visual(self, place) -> None:
        from .show_in import nth_in_box
        if self.start_page_shown():
            self.hide_start_page()
        if self._master_mode:
            self.set_view_mode(VIEW_NORMAL)
        self.left_tabs.setCurrentWidget(self._wysiwyg_page)
        if self._view_mode != VIEW_NORMAL:
            self.set_view_mode(VIEW_NORMAL)
        if place.slide != self.current:
            self.nav.setCurrentRow(place.slide)
        if place.obj is None or place.obj >= len(self.slide.objects):
            self.scene.clearSelection()
            self.statusBar().showMessage(f"Slide {place.slide + 1}", 4000)
            return
        obj = self.slide.objects[place.obj]
        self._select_object(obj)
        item = next((it for it in self._items if it.obj is obj), None)
        if place.word and item is not None and isinstance(obj, SlideText) \
                and nth_in_box(obj, place.word, place.nth) >= 0:
            # Into the box, the very word selected.
            self._begin_box_edit(item)
            ed = self._editor()
            if ed is not None:
                from PySide6.QtGui import QTextDocument
                cur = ed.textCursor()
                cur.movePosition(QTextCursor.Start)
                ed.setTextCursor(cur)
                for _ in range(place.nth + 1):
                    if not ed.find(place.word,
                                   QTextDocument.FindWholeWords):
                        break
        self.statusBar().showMessage(
            f"Slide {place.slide + 1}"
            + (f": “{place.word}”" if place.word else ""), 4000)

    def _show_place_in_code(self, place) -> None:
        from .show_in import source_range
        if self.start_page_shown():
            self.hide_start_page()
        if self._edit_proxy is not None:
            self._finish_edit()
        self.left_tabs.setCurrentWidget(self.latex_view)
        rng = source_range(self.latex_view.source(), self.deck, place)
        if rng is None:
            self.statusBar().showMessage(
                "That slide is hidden: it is not in the source.", 4000)
            return
        self.latex_view.select_range(*rng)

    def _show_place_in_pdf(self, place) -> None:
        from .show_in import pdf_page, pdf_words
        page = pdf_page(self.deck, place.slide)
        if page is None:
            self.statusBar().showMessage(
                "That slide is hidden: it is not in the PDF.", 4000)
            return
        target = self.pdf_nav
        if self._nav_stack.currentWidget() is not self.pdf_nav \
                or not self._nav_list_panel.isVisible():
            target = self.pdf_view
            if not self.pdf_view.isVisible():
                self.act_pdf_detach.trigger()
        if target.page_count() < 1:
            self.statusBar().showMessage(
                "Compile the PDF first (Ctrl+R).", 4000)
            return
        if target is self.pdf_nav and \
                getattr(self, "_frame_source", None) is not None:
            page = place.slide           # the frame: one page a slide
        target.find_on_page(pdf_words(self.deck, place), page)

    def _box_style_dialog(self):
        item = self._selected_item()
        if item is None or isinstance(item.obj, SlideLine):
            return
        if edit_box_style(item.obj, self):
            item.update()
            self._touch_current()

    def _colour_button(self, state, key, *, allow_none=True):
        """Swatch button bound to ``state[key]`` (shared with object_props)."""
        return colour_button(state, key, self, allow_none=allow_none)

    def _shape_props_dialog(self):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideShape):
            return
        if edit_shape(item.obj, self):
            item.update()
            self._touch_current()

    def _line_props_dialog(self):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideLine):
            return
        if edit_line(item.obj, self):
            item.update()
            self._touch_current()

    @staticmethod
    def _resized_rows(rows, nrows, ncols):
        out = []
        for r in range(nrows):
            src = rows[r] if r < len(rows) else []
            out.append([(src[c] if c < len(src) else "") for c in range(ncols)])
        return out

    def _table_props_dialog(self):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideTable):
            return
        o = item.obj
        cur_cols = max((len(r) for r in o.rows), default=1)
        dlg = QDialog(self)
        dlg.setWindowTitle("Table properties")
        form = QFormLayout(dlg)
        state = {"header_bg": o.header_bg, "header_fg": o.header_fg,
                 "rule_color": o.rule_color, "stripe_color": o.stripe_color,
                 "color": o.color, "fill": o.fill,
                 "border_color": o.border_color}

        n_rows = QSpinBox(); n_rows.setRange(1, 50); n_rows.setValue(len(o.rows))
        n_cols = QSpinBox(); n_cols.setRange(1, 20); n_cols.setValue(cur_cols)
        form.addRow("Rows", n_rows)
        form.addRow("Columns", n_cols)
        header = QCheckBox("First row is a header")
        header.setChecked(o.header)
        form.addRow(header)
        form.addRow("Header fill",
                    self._colour_button(state, "header_bg", allow_none=False))
        form.addRow("Header text",
                    self._colour_button(state, "header_fg", allow_none=False))
        align = QComboBox(); align.addItems(["left", "center", "right"])
        align.setCurrentText(o.align)
        form.addRow("Cell alignment", align)
        fontsz = QSpinBox(); fontsz.setRange(6, 60); fontsz.setValue(o.font_pt)
        form.addRow("Font size (pt)", fontsz)
        form.addRow("Text colour",
                    self._colour_button(state, "color", allow_none=False))
        grid = QComboBox(); grid.addItems(["all", "horizontal", "outer", "none"])
        grid.setCurrentText(o.grid)
        form.addRow("Grid lines", grid)
        form.addRow("Rule colour",
                    self._colour_button(state, "rule_color", allow_none=False))
        rule_w = QDoubleSpinBox(); rule_w.setRange(0.1, 6.0)
        rule_w.setSingleStep(0.2); rule_w.setValue(o.rule_width)
        form.addRow("Rule width (pt)", rule_w)
        striped = QCheckBox("Zebra-stripe body rows")
        striped.setChecked(o.striped)
        form.addRow(striped)
        form.addRow("Stripe colour",
                    self._colour_button(state, "stripe_color", allow_none=False))
        caption = QLineEdit(o.caption)
        form.addRow("Caption", caption)
        form.addRow("Box fill", self._colour_button(state, "fill"))
        form.addRow("Box frame", self._colour_button(state, "border_color"))
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(dlg.accept); bb.rejected.connect(dlg.reject)
        form.addRow(bb)
        if dlg.exec():
            o.rows = self._resized_rows(o.rows, n_rows.value(), n_cols.value())
            o.header = header.isChecked()
            o.header_bg = state["header_bg"]
            o.header_fg = state["header_fg"]
            o.align = align.currentText()
            o.font_pt = fontsz.value()
            o.color = state["color"] or "#000000"
            o.grid = grid.currentText()
            o.border = o.grid != "none"
            o.rule_color = state["rule_color"]
            o.rule_width = rule_w.value()
            o.striped = striped.isChecked()
            o.stripe_color = state["stripe_color"]
            o.caption = caption.text()
            o.fill = state["fill"]
            o.border_color = state["border_color"]
            item.update()
            self._touch_current()

    def _set_block_title(self):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideText):
            return
        text, ok = QInputDialog.getText(self, "Block title", "Block title:",
                                        text=item.obj.block_title)
        if ok:
            item.obj.block_title = text
            item.update()
            self._touch_current()

    def _toggle_pic_lock(self, on):
        item = self._selected_item()
        if item is not None and isinstance(item.obj, SlidePicture):
            item.obj.keep_aspect = on
            item.update()
            self._touch_current()

    def _set_pic_opacity(self):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlidePicture):
            return
        pct, ok = QInputDialog.getInt(
            self, "Transparency", "Opacity (%):",
            int(round(item.obj.opacity * 100)), 0, 100)
        if ok:
            item.obj.opacity = pct / 100.0
            item.update()
            self._touch_current()

    # ---------------- selection → format toolbar ----------------
    def _on_selection(self):
        if self._loading:
            return
        if not self._sel_guard:
            self._extend_group_selection()
        selected = self._selected_items()
        # With several boxes selected the per-object combo / format toolbar
        # is ambiguous, so disable them (Group / Delete / drag still work).
        if len(selected) > 1:
            self.type_combo.setEnabled(False)
            self._enable_format(False)
            return
        item = selected[0] if selected else None
        if item is not None:
            self._apply_painter(item)
        self._sync_size_boxes()
        # Lines and shapes have no editable "type"; everything else uses combo.
        no_type = item is not None and isinstance(item.obj,
                                                  (SlideLine, SlideShape))
        self.type_combo.setEnabled(item is not None and not no_type)
        if item is None:
            self._enable_format(False)
            return
        obj = item.obj
        # Reflect this box's type in the toolbar combo.
        want = self._obj_kind(obj)
        self._loading = True
        for i in range(self.type_combo.count()):
            if self.type_combo.itemData(i) == want:
                self.type_combo.setCurrentIndex(i)
                break
        self._loading = False
        is_text = isinstance(obj, SlideText) or self._has_shape_text(obj)
        is_table = isinstance(obj, SlideTable)
        self._enable_format(True, is_text=is_text,
                            is_pic=isinstance(obj, SlidePicture),
                            is_table=is_table)
        if is_table:
            self._loading = True
            self.fmt_font.setValue(obj.font_pt)
            self.fmt_family.select(getattr(obj, "font_family", ""))
            self._loading = False
        if is_text:
            g = self._fmt_get
            self._loading = True
            self.fmt_font.setValue(int(round(g(obj, "font_pt", 18))))
            self.fmt_family.select(g(obj, "font_family", "") or "")
            self.act_bold.setChecked(bool(g(obj, "bold", False)))
            self.act_italic.setChecked(bool(g(obj, "italic", False)))
            self._align_actions.get(g(obj, "align", "left"),
                                    self._align_actions["left"]).setChecked(True)
            self._loading = False

    def _on_item_geometry(self):
        # An object was dragged or resized on the canvas — keep the
        # thumbnail and live LaTeX in step.
        self._update_connectors(self.sender())
        self._touch_current()
        self._sync_size_boxes()

    def _apply_text_format(self):
        # Font-size only; bold/italic go through _on_bold / _on_italic so
        # they can target the selection while editing.
        if self._loading:
            return
        item = self._selected_item()
        if item is None or not self._fmt_set(item.obj, "font_pt",
                                             self.fmt_font.value()):
            return
        item.update()
        self._touch_current()

    def _on_bold(self, *_):
        self._toggle_run_or_box("bold")

    def _on_italic(self, *_):
        self._toggle_run_or_box("italic")

    def _on_super(self, *_):
        self._script_selection("super")

    def _on_sub(self, *_):
        self._script_selection("sub")

    def _script_selection(self, kind):
        """Super/subscript the selected text. Works while editing (per run);
        otherwise wraps the whole box text."""
        if self._loading:
            return
        cmd = "textsuperscript" if kind == "super" else "textsubscript"
        if self._edit_proxy is not None:
            editor = self._edit_proxy.widget()
            (editor.toggle_superscript if kind == "super"
             else editor.toggle_subscript)()
            return
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideText):
            self.statusBar().showMessage(
                "Select a text box (or edit it) to apply super/subscript",
                4000)
            return
        item.obj.text = f"\\{cmd}{{{item.obj.text}}}"
        item.update()
        self._touch_current()

    def _toggle_run_or_box(self, kind):
        if self._loading:
            return
        # While a box is being edited, format just the selected run; the
        # toolbar buttons are NoFocus so the editor isn't committed first.
        if self._edit_proxy is not None:
            editor = self._edit_proxy.widget()
            (editor.toggle_bold if kind == "bold" else editor.toggle_italic)()
            return
        # Otherwise toggle the style for the whole box.
        item = self._selected_item()
        if item is None or isinstance(item.obj, SlideTable):
            return
        act = self.act_bold if kind == "bold" else self.act_italic
        if not self._fmt_set(item.obj, kind, act.isChecked()):
            return
        item.update()
        self._touch_current()

    def _set_align(self, key):
        if self._loading:
            return
        item = self._selected_item()
        if item is None or isinstance(item.obj, SlideTable) \
                or not self._fmt_set(item.obj, "align", key):
            return
        item.update()
        self._touch_current()

    # ---------------- Home: the rest of PowerPoint's Font / Paragraph ----
    # Font sizes the A^ / A˅ buttons step through, as PowerPoint's.
    _FONT_STEPS = (8, 9, 10, 11, 12, 14, 16, 18, 20, 24, 28, 32, 36, 40, 44,
                   48, 54, 60, 66, 72, 80, 88, 96, 120, 160)

    def _text_target(self, what="this"):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideText):
            self.statusBar().showMessage(
                f"Select a text box (or click into one) to use {what}", 4000)
            return None
        return item

    def _editor(self):
        return (self._edit_proxy.widget()
                if self._edit_proxy is not None else None)

    def _font_step(self, up: bool):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, SlideTable):
            item = self._text_target("Increase / Decrease Font Size")
        if item is None:
            return
        cur = item.obj.font_pt
        if up:
            new = next((v for v in self._FONT_STEPS if v > cur), cur + 8)
        else:
            new = next((v for v in reversed(self._FONT_STEPS) if v < cur),
                       max(6, cur - 1))
        new = max(6, min(160, int(new)))
        if new != cur:
            self.fmt_font.setValue(new)      # applies it (and undo)

    def _change_box_text(self, item, text):
        if item.obj.text != text:
            item.obj.text = text
            item.update()
            self._touch_current()

    def _toggle_box_cmd(self, cmd, what):
        """Underline / Strikethrough: the selected run while editing, else
        every line of the box (again to take it off)."""
        ed = self._editor()
        if ed is not None:
            (ed.toggle_underline if cmd == "uline" else ed.toggle_strike)()
            return
        item = self._text_target(what)
        if item is None:
            return
        from .serializer import wrap_text_runs
        text = item.obj.text
        if f"\\{cmd}{{" in text:
            # Strip just this command, keeping other formatting.
            import re as _re
            while True:
                m = _re.search(r"\\" + cmd + r"\{", text)
                if not m:
                    break
                from .serializer import _brace_end
                end = _brace_end(text, m.end() - 1)
                text = text[:m.start()] + text[m.end():end - 1] + text[end:]
        else:
            text = wrap_text_runs(text, cmd)
        self._change_box_text(item, text)

    def _highlight(self, colour: str):
        self._last_highlight = colour or self._last_highlight
        ed = self._editor()
        if ed is not None:
            ed.set_highlight(colour)
            return
        item = self._text_target("Text Highlight Colour")
        if item is None:
            return
        import re as _re
        from .serializer import _brace_end, wrap_text_runs
        text = item.obj.text
        while True:                              # drop any old highlight
            m = _re.search(r"\\colorbox\[HTML\]\{[0-9A-Fa-f]{6}\}\{", text)
            if not m:
                break
            end = _brace_end(text, m.end() - 1)
            text = text[:m.start()] + text[m.end():end - 1] + text[end:]
        if colour:
            text = wrap_text_runs(text, "colorbox",
                                  f"[HTML]{{{colour.lstrip('#').upper()}}}")
        self._change_box_text(item, text)

    def _clear_formatting(self):
        ed = self._editor()
        if ed is not None:
            ed.clear_formatting()
            return
        item = self._text_target("Clear All Formatting")
        if item is None:
            return
        from .serializer import clear_inline_format
        o = item.obj
        o.text = clear_inline_format(o.text)
        o.bold = o.italic = False
        o.color = "#000000"
        o.font_family = ""
        o.char_spacing = 0.0
        item.update()
        self._touch_current()
        self._on_selection()

    def _change_case(self, mode: str):
        ed = self._editor()
        if ed is not None:
            ed.change_case(mode)
            return
        item = self._text_target("Change Case")
        if item is not None:
            from .serializer import change_case
            self._change_box_text(item, change_case(item.obj.text, mode))

    def _set_text_attr(self, name, value, what="this"):
        """One paragraph setting of the selected text box (line spacing,
        character spacing, Align Text, columns, Text Direction, justify)."""
        item = self._text_target(what)
        if item is None or getattr(item.obj, name) == value:
            return
        setattr(item.obj, name, value)
        item.update()
        self._touch_current()

    def _indent(self, delta: int):
        ed = self._editor()
        if ed is not None and ed._change_list_level(delta):
            return
        self.statusBar().showMessage(
            "Click into a bullet or numbered line to change its list level",
            4000)

    # ── Shape Outline: colour, Weight, Dashes, Arrows (lines and shapes) ──
    _WEIGHTS = (0.25, 0.5, 0.75, 1.0, 1.5, 2.25, 3.0, 4.5, 6.0)
    _DASHES = (("Solid", "solid", "solid"), ("Dashed", "dashed", "dash"),
               ("Dotted", "dotted", "dot"))
    _ARROWS = (("No arrows", False, False, ""),
               ("Arrow at the end", False, True, "end"),
               ("Arrow at the start", True, False, "start"),
               ("Arrows at both ends", True, True, "double"))

    def _sel_outlined(self):
        """Selected lines and shapes (whatever has an outline)."""
        return [it for it in self._selected_items()
                if isinstance(it.obj, (SlideLine, SlideShape))]

    def _outline_set(self, **kw) -> None:
        """Set line fields on the selected lines, and the matching outline
        fields on the selected shapes; one undo step."""
        shape_kw = {"width_pt": "border_width", "style": "style",
                    "color": "border_color"}
        changed = False
        for it in self._sel_outlined():
            o = it.obj
            for k, v in kw.items():
                f = k if isinstance(o, SlideLine) else shape_kw.get(k)
                if f and hasattr(o, f) and getattr(o, f) != v:
                    setattr(o, f, v)
                    changed = True
            if isinstance(o, SlideShape) and ("width_pt" in kw
                                              or "style" in kw) \
                    and not o.border_color:
                o.border_color = "#404040"     # an outline to see
                changed = True
            it.update()
        if changed:
            self._touch_current()

    def _pen_menu(self, title: str, rows) -> QMenu:
        """A menu of drawn samples: rows of (label, icon, callback)."""
        m = QMenu(title, self)
        m.setStyleSheet("QMenu::icon { padding-left: 4px; }")
        for label, icon, cb in rows:
            m.addAction(icon, label, cb)
        return m

    def _line_weight_menu(self) -> QMenu:
        return self._pen_menu("Weight", [
            (f"{w:g} pt", icons.pen_preview(max(0.6, w)),
             lambda w=w: self._outline_set(width_pt=w))
            for w in self._WEIGHTS])

    def _line_dash_menu(self) -> QMenu:
        return self._pen_menu("Dashes", [
            (lbl, icons.pen_preview(2.0, look),
             lambda v=val: self._outline_set(style=v))
            for lbl, val, look in self._DASHES])

    def _line_arrow_menu(self) -> QMenu:
        rows = []
        for lbl, a0, a1, look in self._ARROWS:
            ic = icons.pen_preview(2.0, "solid", "" if not look else
                                   "double" if look == "double" else "arrow")
            if look == "start":       # the head on the left: mirror it
                pm = ic.pixmap(88, 32).toImage().mirrored(True, False)
                from PySide6.QtGui import QPixmap as _QP
                ic = QIcon(_QP.fromImage(pm))
            rows.append((lbl, ic, lambda s0=a0, s1=a1: self._outline_set(
                arrow_start=s0, arrow_end=s1)))
        return self._pen_menu("Arrows", rows)

    def _line_head_menu(self) -> QMenu:
        return self._pen_menu("Arrow Size", [
            (lbl, icons.pen_preview(1.5, "solid", "arrow"),
             lambda v=v: self._outline_set(head_size=v))
            for lbl, v in (("Small", 0.7), ("Medium", 1.0), ("Large", 1.5),
                           ("Extra large", 2.2))])

    def _connector_menu(self) -> QMenu:
        return self._pen_menu("Connector", [
            ("Straight", icons.pen_preview(2.0),
             lambda: self._outline_set(route="straight")),
            ("Elbow", icons.connector_elbow(),
             lambda: self._outline_set(route="elbow"))])

    def _add_line_menus(self, menu: QMenu) -> None:
        """PowerPoint's Shape Outline: the colours, then Weight, Dashes and
        Arrows."""
        menu.addSeparator()
        for sub, ic in ((self._line_weight_menu(), icons.line_weight()),
                        (self._line_dash_menu(), icons.line_dashes()),
                        (self._line_arrow_menu(), icons.line_arrows())):
            sub.setIcon(ic)
            menu.addMenu(sub)

    def _set_outline(self, col: str):
        """Shape Outline: the selected box's frame colour ("" = none); a
        line's own colour."""
        lines = [it for it in self._selected_items()
                 if isinstance(it.obj, SlideLine)]
        if lines:
            for it in lines:
                it.obj.color = col or "#000000"
                it.update()
            self._touch_current()
            return
        item = self._selected_item()
        if item is None or not hasattr(item.obj, "border_color"):
            return
        if item.obj.border_color != col:
            item.obj.border_color = col
            item.update()
            self._touch_current()

    def _set_shape_fill(self, col: str):
        item = self._selected_item()
        if item is None or not hasattr(item.obj, "fill"):
            return
        if item.obj.fill != col:
            item.obj.fill = col
            item.update()
            self._touch_current()

    # PowerPoint's Quick Styles: (name, fill, outline, text colour).
    # PowerPoint's Quick Styles: six looks (rows) in the theme's colours
    # (columns: Text 1, then Accent 1 – 6) — (name, fill, fill2, outline,
    # text) made from each colour.
    _QS_LOOKS = ("Colored Outline", "Colored Fill",
                 "Light 1 Fill, Colored Outline", "Subtle Effect",
                 "Moderate Effect", "Intense Effect", "Light Fill",
                 "Dark Fill", "Pale Gradient", "Side Gradient",
                 "Outline Only")

    @classmethod
    def _quick_style_grid(cls):
        from .ppt_colors import THEME_COLORS, shade
        cols = ([THEME_COLORS[1], THEME_COLORS[3], ("Grey", "#7F7F7F")]
                + list(THEME_COLORS[4:]))
        rows = []
        for look in cls._QS_LOOKS:
            row = []
            for cname, c in cols:
                name = f"{look} - {cname.split(',')[0]}"
                if look == "Colored Outline":
                    st = ("#FFFFFF", "", c, "#000000")
                elif look == "Colored Fill":
                    st = (c, "", shade(c, -0.25), "#FFFFFF")
                elif look.startswith("Light 1"):
                    st = ("#FFFFFF", "", c, c)
                elif look == "Subtle Effect":
                    st = (shade(c, 0.8), "", shade(c, 0.4), "#000000")
                elif look == "Moderate Effect":
                    st = (shade(c, 0.3), c, "", "#FFFFFF")
                elif look == "Intense Effect":
                    st = (c, shade(c, -0.5), "", "#FFFFFF")
                elif look == "Light Fill":
                    st = (shade(c, 0.6), "", "", shade(c, -0.5))
                elif look == "Dark Fill":
                    st = (shade(c, -0.5), "", "", "#FFFFFF")
                elif look == "Pale Gradient":
                    st = (shade(c, 0.9), shade(c, 0.5), c, "#000000")
                elif look == "Side Gradient":
                    st = (shade(c, 0.4), shade(c, -0.25), "", "#FFFFFF")
                else:
                    st = ("", "", c, c)
                row.append((name, *st))
            rows.append(row)
        return rows

    def _quick_style(self, fill, outline, text, fill2="", grad="vertical"):
        items = [it for it in self._selected_items()
                 if hasattr(it.obj, "fill")]
        if not items:
            self.statusBar().showMessage("Select a box to give it a style",
                                         4000)
            return
        for item in items:
            o = item.obj
            o.fill, o.border_color = fill, outline
            if hasattr(o, "fill2"):
                o.fill2 = fill2
                o.gradient = grad
            if outline and getattr(o, "border_width", 1) <= 0:
                o.border_width = 1.0
            if isinstance(o, SlideText):
                o.color = text
            elif isinstance(o, SlideShape):
                o.text_color = text
            item.update()
        self._touch_current()

    def _quick_styles_menu(self):
        """The gallery: a grid of swatches, no words (the name is the
        tooltip), as PowerPoint's Quick Styles."""
        from PySide6.QtWidgets import QGridLayout, QToolButton, QWidgetAction
        from PySide6.QtGui import QPen
        m = QMenu(self)
        box = QWidget(m)
        grid = QGridLayout(box)
        grid.setContentsMargins(8, 8, 8, 8)
        grid.setSpacing(5)
        for r, row in enumerate(self._quick_style_grid()):
            for c, (name, fill, fill2, outline, text) in enumerate(row):
                pm = QPixmap(88, 60)
                pm.setDevicePixelRatio(2.0)
                pm.fill(Qt.transparent)
                p = QPainter(pm)
                p.setRenderHint(QPainter.Antialiasing, True)
                rect = QRectF(2, 2, 40, 26)
                if fill2:
                    from PySide6.QtGui import QLinearGradient
                    g = QLinearGradient(rect.topLeft(), rect.topRight()
                                        if name.startswith("Side")
                                        else rect.bottomLeft())
                    g.setColorAt(0, QColor(fill))
                    g.setColorAt(1, QColor(fill2))
                    p.setBrush(g)
                else:
                    p.setBrush(QColor(fill) if fill else Qt.NoBrush)
                pen = QPen(QColor(outline), 1.6) if outline else Qt.NoPen
                p.setPen(pen)
                p.drawRoundedRect(rect, 3, 3)
                # A short line of "text" in the style's text colour.
                p.setPen(QPen(QColor(text), 2.2, Qt.SolidLine, Qt.RoundCap))
                p.drawLine(QPointF(13, 15), QPointF(31, 15))
                p.end()
                b = QToolButton(box)
                b.setAutoRaise(True)
                b.setIcon(QIcon(pm))
                b.setIconSize(QSize(44, 30))
                b.setToolTip(name)
                b.clicked.connect(
                    lambda _=False, f=fill, f2=fill2, o=outline, t=text,
                    g=("horizontal" if name.startswith("Side") else
                       "vertical"):
                    (m.close(), self._quick_style(f, o, t, f2, g)))
                grid.addWidget(b, r, c)
        wa = QWidgetAction(m)
        wa.setDefaultWidget(box)
        m.addAction(wa)
        return m

    # Format Painter: copy one box's look, paint it on the next one picked.
    _PAINT_FIELDS = ("font_pt", "font_family", "color", "fill", "fill2",
                     "gradient", "align", "bold", "italic", "line_spacing",
                     "char_spacing", "valign", "columns", "text_dir",
                     "border_color", "border_width", "corner", "border_style",
                     "fill_opacity", "shadow", "corner_radius", "style",
                     "opacity")

    def _format_painter(self):
        item = self._selected_item()
        if item is None:
            self.statusBar().showMessage(
                "Select the box whose formatting you want to copy", 4000)
            self.act_painter.setChecked(False)
            return
        if not self.act_painter.isChecked():
            self._painter_fmt = None
            return
        self._painter_fmt = self._format_of(item.obj)
        self._painter_src = item
        self.statusBar().showMessage(
            "Format Painter: click the box to apply this formatting to", 5000)

    def _apply_painter(self, item) -> bool:
        fmt = getattr(self, "_painter_fmt", None)
        if not fmt or item is getattr(self, "_painter_src", None):
            return False
        self._painter_fmt = None
        self.act_painter.setChecked(False)
        changed = self._paint_format(item.obj, fmt)
        if changed:
            item.update()
            self._touch_current()
        return changed

    # Not formatting: where the object is, what it holds, what it is.
    _NOT_FORMAT = {"x", "y", "w", "h", "text", "path", "poster", "rows",
                   "cells", "curve", "locked", "group", "type", "title",
                   "crop_l", "crop_t", "crop_r", "crop_b", "rotation",
                   "keep_aspect", "shape", "caption", "data", "latex",
                   "kind", "items", "comments", "notes", "id", "uid",
                   "start_to", "end_to", "points"}
    # A line's settings ⇄ a shape's outline (PowerPoint paints across).
    _LINE_TO_SHAPE = {"color": "border_color", "width_pt": "border_width"}

    def _format_of(self, o) -> dict:
        """Every formatting setting of *o* (Format Painter), tagged with
        the kind of object it came from."""
        from dataclasses import fields, is_dataclass
        if not is_dataclass(o):
            return {}
        fmt = {f.name: copy.deepcopy(getattr(o, f.name)) for f in fields(o)
               if f.name not in self._NOT_FORMAT}
        fmt["__line__"] = isinstance(o, SlideLine)
        return fmt

    def _paint_format(self, o, fmt: dict) -> bool:
        """Give *o* the painted settings it has; True if anything changed."""
        fmt = dict(fmt)
        from_line = fmt.pop("__line__", False)
        to_line = isinstance(o, SlideLine)
        if from_line and not to_line:
            fmt = {self._LINE_TO_SHAPE.get(k, k): v for k, v in fmt.items()
                   if k != "color" or hasattr(o, "border_color")}
        elif to_line and not from_line:
            back = {v: k for k, v in self._LINE_TO_SHAPE.items()}
            fmt = {back.get(k, k): v for k, v in fmt.items()
                   if k != "color"}
            if not fmt.get("color"):
                fmt.pop("color", None)
        changed = False
        for k, v in fmt.items():
            if hasattr(o, k) and getattr(o, k) != v:
                setattr(o, k, copy.deepcopy(v))
                changed = True
        return changed

    # ---------------- Home > Slides: Reset and Section ----------------
    def _reset_slide(self):
        """Put the slide's layout placeholders back where the layout has
        them, keeping what was typed in them and the other objects."""
        slide = self.deck.slides[self.current]
        fresh = templates.new_slide_of_layout(self.deck, slide.layout or "Blank")
        texts = [o for o in slide.objects if isinstance(o, SlideText)]
        keep_rest = [o for o in slide.objects if not isinstance(o, SlideText)]
        new_objs = []
        for k, ph in enumerate(o for o in fresh.objects
                               if isinstance(o, SlideText)):
            if k < len(texts):
                ph.text = texts[k].text
            new_objs.append(ph)
        new_objs += [o for o in fresh.objects
                     if not isinstance(o, SlideText)]
        extra = texts[len([o for o in fresh.objects
                           if isinstance(o, SlideText)]):]
        slide.objects = new_objs + extra + keep_rest
        if fresh.title and not slide.title:
            slide.title = fresh.title
        self._reload_all()
        self.statusBar().showMessage("Slide reset to its layout", 3000)

    def _section_menu(self):
        m = QMenu(self)
        m.addAction(icons.section_icon(), "Add Section",
                    self._add_section)
        m.addAction("Rename Section", self._rename_section)
        m.addAction("Remove Section", self._remove_section)
        m.aboutToShow.connect(lambda: [
            a.setEnabled(bool(self._section_of(self.current)[1]))
            for a in m.actions()[1:]])
        return m

    def _section_of(self, row):
        """(first slide, name) of the section *row* is in."""
        for k in range(row, -1, -1):
            if self.deck.slides[k].section:
                return k, self.deck.slides[k].section
        return -1, ""

    def _add_section(self):
        name, ok = QInputDialog.getText(self, "Add Section", "Section name:",
                                        text="Untitled Section")
        if ok and name.strip():
            self.deck.slides[self.current].section = name.strip()
            self._reload_all()

    def _rename_section(self):
        k, cur = self._section_of(self.current)
        if k < 0:
            return
        name, ok = QInputDialog.getText(self, "Rename Section",
                                        "Section name:", text=cur)
        if ok and name.strip():
            self.deck.slides[k].section = name.strip()
            self._reload_all()

    def _remove_section(self):
        k, _ = self._section_of(self.current)
        if k >= 0:
            self.deck.slides[k].section = ""
            self._reload_all()

    # ---------------- Home > Paragraph menus ----------------
    def _choice_menu(self, name, choices, what):
        """A checkable menu setting one text-box attribute."""
        m = QMenu(self)
        group = QActionGroup(m)
        acts = []
        for label, value in choices:
            a = m.addAction(label)
            a.setCheckable(True)
            group.addAction(a)
            a.triggered.connect(lambda _=False, v=value:
                                self._set_text_attr(name, v, what))
            acts.append((a, value))

        def sync():
            item = self._selected_item()
            cur = (getattr(item.obj, name, None)
                   if item is not None else None)
            for a, v in acts:
                a.setChecked(cur == v)
        m.aboutToShow.connect(sync)
        return m

    def _smartart_menu(self):
        m = QMenu(self)
        for label, kind in (("Basic Block List", "blocks"),
                            ("Basic Process", "process"),
                            ("Vertical Bullet List", "vertical")):
            m.addAction(icons.smartart(), label,
                        lambda k=kind: self._to_smartart(k))
        return m

    def _to_smartart(self, kind):
        """Convert to SmartArt: the box's lines (or bullets) become a row
        of coloured boxes — a block list, a process with arrows, or a
        vertical list — in the box's place."""
        item = self._text_target("Convert to SmartArt")
        if item is None:
            return
        import re as _re
        lines = []
        for ln in item.obj.text.split("\n"):
            t = ln.strip()
            if not t or _re.match(r"\\(begin|end)\{", t):
                continue
            t = _re.sub(r"^\\item\s*", "", t)
            if t:
                lines.append(t)
        if not lines:
            return
        o = item.obj
        slide = self.deck.slides[self.current]
        at = slide.objects.index(o)
        n = len(lines)
        new = []
        group = max([getattr(x, "group", 0) for x in slide.objects] + [0]) + 1
        if kind == "vertical":
            gap = o.h * 0.04
            bh = (o.h - gap * (n - 1)) / n
            for k, t in enumerate(lines):
                new.append(SlideText(
                    x=o.x, y=o.y + k * (bh + gap), w=o.w, h=bh, text=t,
                    font_pt=o.font_pt, color="#FFFFFF", fill="#4472C4",
                    border_color="#FFFFFF", align="center", valign="middle",
                    corner="rounded", group=group))
        else:
            arrow = kind == "process"
            gap = o.w * (0.06 if arrow else 0.03)
            bw = (o.w - gap * (n - 1)) / n
            for k, t in enumerate(lines):
                x = o.x + k * (bw + gap)
                new.append(SlideText(
                    x=x, y=o.y, w=bw, h=o.h, text=t, font_pt=o.font_pt,
                    color="#FFFFFF", fill="#4472C4", border_color="#FFFFFF",
                    align="center", valign="middle",
                    corner="rounded" if arrow else "sharp", group=group))
                if arrow and k < n - 1:
                    ax = x + bw + gap * 0.15
                    new.append(SlideLine(
                        x=ax, y=o.y + o.h / 2, w=gap * 0.7, h=0.0,
                        color="#A5A5A5", width_pt=3, arrow_end=True,
                        group=group))
        slide.objects[at:at + 1] = new
        self._reload_all()

    def _color_menu(self, which):
        """PowerPoint's colour drop-down for the text colour (Automatic) or
        the fill (No Fill) of the selected box."""
        from .ppt_colors import color_menu
        item = self._selected_item()
        cur = getattr(item.obj, which, "") if item is not None else ""
        kw = ({"automatic": "Automatic"} if which == "color"
              else {"no_color": "No Fill"})
        return color_menu(self, lambda c, w=which: self._set_obj_color(w, c),
                          current=cur or "", **kw)

    def _color_menu_at(self, which):
        from .ppt_colors import color_menu
        pick = self._set_outline if which == "border_color" else (
            lambda c: self._set_obj_color(which, c))
        color_menu(self, pick, no_color="No Outline").exec(QCursor.pos())

    def _pick_obj_color(self, which):
        item = self._selected_item()
        if item is None or not isinstance(item.obj, (SlideText, SlideShape)):
            return
        self._color_menu(which).exec(QCursor.pos())

    def _set_obj_color(self, which, col):
        """Apply a palette colour ("" = Automatic / No Fill)."""
        item = self._selected_item()
        if item is None or not isinstance(item.obj, (SlideText, SlideShape)):
            return
        if isinstance(item.obj, SlideShape) and which == "color":
            which = "text_color"           # a shape's text colour
        if getattr(item.obj, which) != col:
            setattr(item.obj, which, col)
            if which == "fill" and hasattr(item.obj, "fill2"):
                item.obj.fill2 = ""        # a plain colour ends a gradient
            item.update()
            self._touch_current()

    def _pick_image(self):
        item = self._selected_item()
        if isinstance(item, PictureBoxItem):
            self._pick_image_for(item)

    # ---------------- deck / slide settings (menus) ----------------
    def _set_deck_title(self):
        t, ok = QInputDialog.getText(self, "Presentation title", "Title:",
                                     text=self.deck.title)
        if ok:
            self.deck.title = t; self._sync_top_fields(); self._refresh_latex()

    def _set_deck_author(self):
        t, ok = QInputDialog.getText(self, "Author", "Author:",
                                     text=self.deck.author)
        if ok:
            self.deck.author = t; self._sync_top_fields(); self._refresh_latex()

    def _set_presentation_theme(self, name):
        """Light or Dark, for the whole presentation (undoable)."""
        if self._loading or not name:
            return
        name = slide_theme(name)
        self._sync_theme_menus()
        if name == self.deck.theme:
            return
        self.deck.theme = name
        self._sync_theme_menus()
        self._reload_all()
        self._recompile_now()

    @staticmethod
    def _obj_kind(obj) -> str:
        """The toolbar-combo key describing an object's current type."""
        if isinstance(obj, SlidePicture):
            return "image"
        if isinstance(obj, SlideTable):
            return "table"
        if isinstance(obj, SlideText):
            block = getattr(obj, "block", "")
            if block in _ALL_BLOCK_ENVS:
                return block
            if "$" in (obj.text or ""):
                return "equation"
            return "text"
        return "text"

    def _on_type_combo(self):
        """Toolbar combo → change the selected box's type in place."""
        if self._loading:
            return
        item = self._selected_item()
        if item is None:
            return
        kind = self.type_combo.currentData()
        obj = item.obj
        if self._obj_kind(obj) == kind:
            return

        # Text-family changes are lossless: keep the same SlideText, just
        # retag its block / equation styling.
        if kind in _TEXT_KINDS and isinstance(obj, SlideText):
            obj.block = "" if kind in ("text", "equation") else kind
            if obj.block in _COLOURED_BLOCKS and not obj.block_title:
                obj.block_title = "Block"
            if kind == "equation" and "$" not in (obj.text or ""):
                t = (obj.text or "").strip()
                obj.text = f"${t}$" if t else "$  $"
                obj.align = "center"
            item.update()
            self._touch_current()
            if obj.block:
                self.statusBar().showMessage(
                    "Block — right-click ▸ Block title… to rename it", 5000)
            return

        # Cross-type conversion: build a new object of the target kind,
        # preserving the box's position, size and lock state.
        new_obj = self._convert_object(kind, obj)
        if new_obj is None:
            return
        idx = self.slide.objects.index(obj)
        self.slide.objects[idx] = new_obj
        self._reload_scene()
        self._select_object(new_obj)
        self._touch_current()

    def _convert_object(self, kind, src):
        """Return a new object of *kind* carrying *src*'s geometry."""
        geo = dict(x=src.x, y=src.y, w=src.w, h=src.h,
                   locked=getattr(src, "locked", True))
        if kind in _TEXT_KINDS:
            text = getattr(src, "text", "") or ""
            block = "" if kind in ("text", "equation") else kind
            o = SlideText(text=text or "Text", block=block, **geo)
            if block in _COLOURED_BLOCKS:
                o.block_title = "Block"
            if kind == "equation":
                t = text.strip()
                o.text = (f"${t}$" if t and "$" not in t else (t or "$  $"))
                o.align = "center"
            return o
        if kind == "image":
            path = getattr(src, "path", "") or ""
            if not path:
                path, _ = QFileDialog.getOpenFileName(
                    self, "Choose image", "", IMAGE_FILTER)
                path = ensure_raster(path)
            return SlidePicture(path=path or "", keep_aspect=True, **geo)
        if kind == "table":
            return SlideTable(**geo)
        return None

    def _sync_theme_menus(self):
        """Tick the presentation's theme (Light / Dark) in the menu, the
        Design tab and the status bar's switch."""
        name = slide_theme(self.deck.theme)
        self._ptheme_actions[name].setChecked(True)

    # PowerPoint's Slide Size ▾: the usual shapes, each with its picture.
    _SIZE_NAMES = {"169": "Widescreen (16:9)", "43": "Standard (4:3)",
                   "1610": "Widescreen (16:10)", "32": "Photo (3:2)",
                   "54": "Square-ish (5:4)", "141": "A4 paper (1.41:1)"}
    _SIZE_SHAPES = {"169": (16, 9), "43": (4, 3), "1610": (16, 10),
                    "32": (3, 2), "54": (5, 4), "141": (1.414, 1)}

    def _hide_master_action(self):
        """Design ▸ Hide Background Graphics: this slide leaves the slide
        master's objects off (PowerPoint's own check box)."""
        a = QAction(icons.view_master(), "Hide Background Graphics", self)
        a.setCheckable(True)
        a.setToolTip("Leave the slide master's logos, bars and lines off "
                     "this slide")
        a.toggled.connect(self._set_hide_master)
        self.act_hide_master = a
        return a

    def _sync_hide_master(self):
        a = getattr(self, "act_hide_master", None)
        if a is not None and not self._master_mode:
            a.blockSignals(True)
            a.setChecked(bool(getattr(self.slide, "hide_master", False)))
            a.blockSignals(False)

    def _set_hide_master(self, on: bool):
        if self._master_mode or bool(self.slide.hide_master) == on:
            return
        self.slide.hide_master = on
        self._touch_current()

    def _slide_size_action(self):
        from .ribbon import menu_action
        m = QMenu(self)
        m.setStyleSheet("QMenu { icon-size: 36px; }"
                        " QMenu::item { padding: 6px 18px 6px 6px; }"
                        " QMenu::item:checked { background: #FBE3DA;"
                        " color: #8A2A12; }"
                        " QMenu::item:selected { background: #F4C7B6; }")
        m.setToolTipsVisible(True)
        self._size_actions = {}
        for code in ("169", "43", "1610", "32", "54", "141"):
            w, h = self._SIZE_SHAPES[code]
            a = m.addAction(icons.slide_aspect(w, h), self._SIZE_NAMES[code],
                            lambda c=code: self.set_slide_size(c))
            a.setCheckable(True)
            self._size_actions[code] = a
        m.addSeparator()
        m.addAction(icons.page_size(), "Custom Slide Size…",
                    self._page_setup)
        m.aboutToShow.connect(self._sync_size_menu)
        a = menu_action(icons.page_size(), "Slide Size", m, self)
        a.setToolTip("The shape of every slide: Widescreen (16:9), "
                     "Standard (4:3) and others, or a custom size")
        self._themed_icons.append((a, icons.page_size))
        return a

    def _sync_size_menu(self):
        custom = self.deck.page_w_cm > 0 and self.deck.page_h_cm > 0
        for code, a in self._size_actions.items():
            on = not custom and self.deck.aspect == code
            a.setChecked(on)
            f = a.font()
            f.setBold(on)        # the size in use stands out
            a.setFont(f)

    def set_slide_size(self, code: str):
        """Slide Size ▸ one of the usual shapes (clears a custom size)."""
        if (self.deck.aspect == code and not self.deck.page_w_cm
                and not self.deck.page_h_cm):
            return
        self.deck.aspect = code
        self.deck.page_w_cm = 0.0
        self.deck.page_h_cm = 0.0
        self._reload_all()
        self._recompile_now()

    def _page_setup(self):
        dlg = QDialog(self)
        dlg.setWindowTitle("Custom Slide Size")
        form = QFormLayout(dlg)
        aspect = QComboBox()
        for code in _ASPECTS:
            aspect.addItem(_ASPECT_LABELS.get(code, code), code)
        cur = _ASPECTS.index(self.deck.aspect) if self.deck.aspect in _ASPECTS else 0
        aspect.setCurrentIndex(cur)
        custom = QCheckBox("Use custom size instead of aspect ratio")
        is_custom = self.deck.page_w_cm > 0 and self.deck.page_h_cm > 0
        custom.setChecked(is_custom)
        w_cm = QDoubleSpinBox(); w_cm.setRange(1, 200); w_cm.setSuffix(" cm")
        w_cm.setValue(self.deck.page_w_cm or 12.8)
        h_cm = QDoubleSpinBox(); h_cm.setRange(1, 200); h_cm.setSuffix(" cm")
        h_cm.setValue(self.deck.page_h_cm or 9.6)
        gap = QDoubleSpinBox(); gap.setRange(0, 45); gap.setSuffix(" %")
        gap.setValue(self.deck.gap * 100)
        form.addRow("Aspect ratio", aspect)
        form.addRow(custom)
        form.addRow("Width", w_cm)
        form.addRow("Height", h_cm)
        form.addRow("Margin / gap", gap)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(dlg.accept); bb.rejected.connect(dlg.reject)
        form.addRow(bb)
        if not dlg.exec():
            return
        self.deck.aspect = aspect.currentData()
        if custom.isChecked():
            self.deck.page_w_cm = w_cm.value()
            self.deck.page_h_cm = h_cm.value()
        else:
            self.deck.page_w_cm = 0.0
            self.deck.page_h_cm = 0.0
        self.deck.gap = gap.value() / 100.0
        self._reload_all()
        self._recompile_now()

    def _recompile_now(self):
        """For theme/decoration changes: update LaTeX, show the PDF tab and
        compile straight away so the effect is immediately visible."""
        self._refresh_latex()
        if tectonic_available() and self._layout_mode != LAYOUT_VISUAL:
            self.right_tabs.setCurrentWidget(self.pdf_view)
            self._auto_timer.stop()
            self._start_compile()

    def _toggle_decorations(self, on):
        # on = show the beamer theme's title bars / footers (frames not plain)
        self.deck.plain_frames = not on
        self._recompile_now()

    def _set_nav_symbols(self, on):
        self.deck.nav_symbols = on
        for w in (self.act_nav, self.chk_nav):   # keep menu + tick box in sync
            w.blockSignals(True)
            w.setChecked(on)
            w.blockSignals(False)
        self._recompile_now()

    def _set_page_number(self, mode):
        self.deck.page_number = mode
        self._recompile_now()

    def _on_lock_toggled(self):
        # A box was locked/unlocked from its lock badge: re-flow the LaTeX
        # and record the change for undo — and say what the padlock means.
        item = self.sender()
        if hasattr(item, "lock_tip"):
            self.statusBar().showMessage(item.lock_tip(), 9000)
        self._touch_current()

    # ── LaTeX Layout: the whole slide, boxes by role ─────────────────────
    def _sync_latex_layout(self) -> None:
        a = getattr(self, "act_latex_layout", None)
        if a is None or not (0 <= self.current < len(self.deck.slides)):
            return
        a.blockSignals(True)
        a.setChecked(not self.deck.slides[self.current].free)
        a.blockSignals(False)

    def _set_latex_layout(self, on: bool) -> None:
        """Home ▸ Slides ▸ LaTeX Layout: LaTeX places this slide's boxes
        (by their role) or every box stays where it is drawn."""
        from .model import sync_locks
        slide = self.deck.slides[self.current]
        if slide.free == (not on):
            return
        slide.free = not on
        sync_locks(slide)
        self._reload_all()
        self._touch_current()
        self.statusBar().showMessage(
            "LaTeX lays this slide out: Title → frame title, content flows"
            if on else "Every box stays where you put it", 4000)

    def _role_menu(self, items) -> QMenu:
        """What the selected boxes are when LaTeX lays the slide out."""
        from .model import FLOWABLE
        m = QMenu("Role", self)
        objs = [it.obj for it in items if isinstance(it.obj, FLOWABLE)]
        cur = {getattr(o, "role", "") for o in objs}
        for label, role in (("Title (frame title)", "title"),
                            ("Subtitle", "subtitle"),
                            ("Content (LaTeX places it)", ""),
                            ("Placed freely", "free")):
            if role in ("title", "subtitle") and not all(
                    isinstance(o, SlideText) for o in objs):
                continue
            a = m.addAction(label, lambda r=role: self._set_role(objs, r))
            a.setCheckable(True)
            a.setChecked(cur == {role})
        return m

    def _set_role(self, objs, role: str) -> None:
        from .model import sync_locks
        changed = False
        for o in objs:
            if o.role != role:
                o.role = role
                changed = True
        if changed:
            sync_locks(self.deck.slides[self.current])
            self._reload_all()
            self._touch_current()

    def _remove_item(self, item) -> None:
        """kTeX's "×" on an element: removed (undoable)."""
        if item.obj in self.slide.objects:
            self.slide.objects.remove(item.obj)
            self._reload_scene()
            self._touch_current()

    def _set_check(self, item, change) -> None:
        """A checklist changed on the slide: *change(data)* edits its
        settings, then it is redrawn (a new figure file — undoable)."""
        from pathlib import Path
        from . import ktex_elements as K
        got = K.read_sidecar(Path(item.obj.path))
        if got is None or self._ktex is None:
            return
        kind, data, width = got
        data = json.loads(json.dumps(data))
        if not change(data):
            return
        self._ktex.commit(kind, data, width, item)

    def _toggle_check(self, item, i: int) -> None:
        def flip(d):
            items = d.get("items") or []
            if not 0 <= i < len(items):
                return False
            items[i]["done"] = not items[i].get("done")
            return True
        self._set_check(item, flip)

    def _retype_check(self, item, i: int, scene_rect) -> None:
        """Retype a checklist item in place: a line editor over its words;
        Enter keeps it, Escape takes it back (as kTeX's in-page edit)."""
        from pathlib import Path
        from PySide6.QtWidgets import QLineEdit
        from . import ktex_elements as K
        got = K.read_sidecar(Path(item.obj.path))
        if got is None:
            return
        items = got[1].get("items") or []
        if not 0 <= i < len(items):
            return
        vr = self.view.mapFromScene(scene_rect).boundingRect()
        ed = QLineEdit(self.view.viewport())
        ed.setText(str(items[i].get("text", "")))
        ed.setGeometry(vr.x() - 2, vr.y() - 3,
                       max(vr.width() + 40, 160), max(vr.height() + 6, 24))
        ed.selectAll()
        ed.show()
        ed.setFocus()
        state = {"done": False}

        def finish(keep: bool):
            if state["done"]:
                return
            state["done"] = True
            text = ed.text()
            ed.deleteLater()
            if not keep or text == items[i].get("text", ""):
                return

            def put(d):
                its = d.get("items") or []
                if not 0 <= i < len(its):
                    return False
                its[i]["text"] = text
                return True
            self._set_check(item, put)
        ed.returnPressed.connect(lambda: finish(True))
        ed.editingFinished.connect(lambda: finish(True))

        def key(ev, _orig=ed.keyPressEvent):
            if ev.key() == Qt.Key_Escape:
                finish(False)
                return
            _orig(ev)
        ed.keyPressEvent = key

    def _turn_element(self, item, theta: float, phi: float) -> None:
        """A kTeX molecule / crystal turned on the slide: redrawn at the
        new angle (a new figure file, so Ctrl+Z turns it back)."""
        from pathlib import Path
        from . import ktex_elements as K
        got = K.read_sidecar(Path(item.obj.path))
        if got is None or self._ktex is None:
            return
        kind, data, width = got
        data = dict(data, theta=theta, phi=phi)
        self.statusBar().showMessage(
            f"Turning to θ {theta:.0f}°, φ {phi:.0f}°…")
        self._ktex.commit(kind, data, width, item)
        self.statusBar().showMessage(
            f"Turned to θ {theta:.0f}°, φ {phi:.0f}°", 3000)

    def _video_set(self, video, **kw) -> None:
        """A video's Playback setting (Start Automatically / Loop)."""
        for k, v in kw.items():
            setattr(video, k, v)
        # A video playing on the slide follows Loop at once.
        for it in getattr(self, "_items", []):
            if it.obj is video and getattr(it, "_player", None):
                from PySide6.QtMultimedia import QMediaPlayer
                it._player.setLoops(QMediaPlayer.Infinite if video.loop
                                    else 1)
        self._touch_current()

    def _set_selected_locked(self, locked: bool):
        item = self._selected_item()
        if item is not None and getattr(item.obj, "locked", True) != locked:
            item.toggle_lock()

    def _set_frame_title(self):
        text, ok = QInputDialog.getText(
            self, "Frame title",
            "Title shown in the theme's title bar (decorations on):",
            text=self.slide.title)
        if ok:
            self.slide.title = text
            self._sync_top_fields()
            self._touch_current()

    def _pick_slide_bg(self):
        cur = QColor(self.slide.bg or theme_colours(self.deck)["bg"])
        cur.setAlphaF(self.slide.bg_alpha)
        col = QColorDialog.getColor(
            cur, self, "Slide background (drag the opacity slider for a tint)",
            QColorDialog.ShowAlphaChannel)
        if col.isValid():
            self.slide.bg = col.name()          # #rrggbb
            self.slide.bg_alpha = col.alphaF()  # transparency level
            self.scene.page_color = blend_over_white(self.slide.bg,
                                                      self.slide.bg_alpha)
            self.scene.invalidate()             # repaint the page immediately
            self._touch_current()

    def _clear_slide_bg(self):
        self.slide.bg = ""
        self.slide.bg_alpha = 1.0
        self.scene.page_color = theme_colours(self.deck)["bg"]
        self.scene.invalidate()
        self._touch_current()

    # ---------------- templates ----------------
    def _populate_templates_menu(self):
        m = self._m_tpl_new
        m.clear()
        for name in self.store.all_names():
            m.addAction(name, lambda n=name: self._new_from_template(n))

    @staticmethod
    def examples_dir() -> Path:
        """Where the example presentations' charts are drawn (kept, so a
        saved copy of an example keeps its pictures)."""
        # On Windows QSettings lives in the registry, so its fileName()
        # is not a folder: use the app-data folder there.
        if sys.platform == "win32":
            from PySide6.QtCore import QStandardPaths
            d = (Path(QStandardPaths.writableLocation(
                QStandardPaths.AppDataLocation)) / "kherveslide_examples")
        else:
            d = (Path(QSettings("kherveDOC", "KherveSlide").fileName()).parent
                 / "kherveslide_examples")
        d.mkdir(parents=True, exist_ok=True)
        return d

    def open_example(self, name: str, *, ask: bool = True) -> None:
        """Open one of the example presentations as a new, untitled one."""
        from .examples import build_example
        if ask and not self.offer_save_before("opening an example"):
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.deck = build_example(name, self.examples_dir())
            self._blank_pdf()
        finally:
            QApplication.restoreOverrideCursor()
        self.current = 0
        self.path = None
        self._update_title()
        self._sync_theme_menus()
        self._reload_all()
        self._reset_history()
        self.statusBar().showMessage(
            f"Example “{name}” — edit freely, then Save As to keep it", 5000)

    def _new_from_template(self, name):
        self.deck = self.store.instantiate(name)
        self._blank_pdf()
        self.current = 0
        self.path = None
        self._update_title()
        self._reload_all()
        self._reset_history()

    def _templates_menu(self):
        choices = (["New from: " + n for n in self.store.all_names()]
                   + ["— Save current deck as template…",
                      "— Rename a template…",
                      "— Delete a template…"])
        choice, ok = QInputDialog.getItem(
            self, "Templates", "Choose an action:", choices, 0, False)
        if not ok:
            return
        if choice.startswith("New from: "):
            self.deck = self.store.instantiate(choice[len("New from: "):])
            self._blank_pdf()
            self.current = 0
            self._reload_all()
        elif "Save current" in choice:
            self._save_as_template()
        elif "Rename" in choice:
            self._rename_template()
        elif "Delete" in choice:
            self._delete_template()

    def _save_as_template(self):
        name, ok = QInputDialog.getText(self, "Save template", "New template name:")
        if not ok or not name.strip():
            return
        try:
            self.store.save_deck_as(name.strip(), self.deck,
                                    self.path.parent if self.path else None)
            self.statusBar().showMessage(f"Saved template '{name.strip()}'")
        except ValueError as e:
            QMessageBox.warning(self, "Template", str(e))

    def _rename_template(self):
        names = self.store.names()
        if not names:
            QMessageBox.information(self, "Rename", "No user templates yet.")
            return
        old, ok = QInputDialog.getItem(self, "Rename template", "Template:",
                                       names, 0, False)
        if not ok:
            return
        new, ok = QInputDialog.getText(self, "Rename template", "New name:",
                                       text=old)
        if not ok:
            return
        try:
            self.store.rename(old, new.strip())
        except (ValueError, KeyError) as e:
            QMessageBox.warning(self, "Rename", str(e))

    def _delete_template(self):
        names = self.store.names()
        if not names:
            QMessageBox.information(self, "Delete", "No user templates yet.")
            return
        name, ok = QInputDialog.getItem(self, "Delete template", "Template:",
                                        names, 0, False)
        if ok:
            self.store.delete(name)

    # ---------------- view ----------------
    def _toggle_navigator(self, show):
        """Fold the left frame away (or bring it back), as the arrow on
        the divider does."""
        self._wysiwyg_split.set_folded(not show)
        if self.view.fit_mode:
            QTimer.singleShot(0, self.view.fit_to_window)

    # ---------------- layout modes / welcome / help ----------------
    def apply_layout_mode(self, mode: str) -> None:
        """"side": the Visual editor with the live PDF beside it.
        "window": the same, with the PDF / console in its own window.
        "visual": Visual only, like PowerPoint — the PDF / console panel
        is hidden and nothing compiles in the background."""
        mode = normalise_layout(mode)
        prev = self._layout_mode
        self._layout_mode = mode
        pdf_on = mode != LAYOUT_VISUAL
        self._set_pdf_detached(mode == LAYOUT_WINDOW)
        if mode != LAYOUT_WINDOW:
            # No PDF strip beside the slide: the slides list at the left
            # IS the compiled PDF (its thumbnails are the PDF's pages).
            # The full PDF viewer only shows in its own window.
            self.right_tabs.setVisible(False)
        self.act_auto.setEnabled(pdf_on)
        self._layout_actions[mode].setChecked(True)
        self.act_pdf_side.blockSignals(True)
        self.act_pdf_side.setChecked(mode == LAYOUT_SIDE)
        self.act_pdf_side.blockSignals(False)
        if hasattr(self, "act_pdf_detach"):
            self.act_pdf_detach.setChecked(mode == LAYOUT_WINDOW)
        if pdf_on:
            # Bring the PDF up to date with what was edited meanwhile.
            if prev == LAYOUT_VISUAL and self._auto_compile:
                self._auto_timer.stop()
                self._start_compile()
        else:
            self._auto_timer.stop()
        QSettings("kherveDOC", "KherveSlide").setValue("layout_mode", mode)
        if self.view.fit_mode:
            QTimer.singleShot(0, self.view.fit_to_window)
        if prev != mode:
            self.statusBar().showMessage(LAYOUT_TEXT[mode][0], 3000)
        if self._view_mode == VIEW_OVERVIEW:
            # the overview follows: into the PDF frame or the slide's place
            self.set_view_mode(VIEW_OVERVIEW)
        self._sync_left_frame()

    def _set_pdf_detached(self, detached: bool) -> None:
        """Move the PDF / console panel into its own window (e.g. for a
        second screen) or dock it back beside the Visual editor."""
        if detached == (self._pdf_window is not None):
            return
        settings = QSettings("kherveDOC", "KherveSlide")
        if detached:
            sizes = self._main_split.sizes()
            win = _PdfWindow(lambda: self.apply_layout_mode(LAYOUT_SIDE),
                             self)
            win.setWindowTitle(f"{self.windowTitle()} — PDF")
            win.setWindowIcon(self.windowIcon())
            win.layout().addWidget(self.right_tabs)
            self.right_tabs.show()
            # Keep the size it had last time, but always open it in the
            # top-right corner of this window's screen and in front, so it
            # is seen rather than lost behind the main window.
            size = settings.value("pdf_window_size")
            if size is not None:
                win.resize(size)
            else:
                win.resize(760, 640)
            screen = self.screen() or QApplication.primaryScreen()
            if screen is not None:
                avail = screen.availableGeometry()
                win.resize(min(win.width(), avail.width() // 2),
                           min(win.height(), avail.height()))
                win.move(avail.right() - win.width() + 1, avail.top())
            # Sizes read before the window is first shown are not real ones.
            self._docked_sizes = sizes if self.isVisible() else None
            self._pdf_window = win
            win.show()
            win.raise_()
            win.activateWindow()
        else:
            win = self._pdf_window
            self._pdf_window = None
            settings.setValue("pdf_window_size", win.size())
            self._main_split.insertWidget(0, self.right_tabs)
            sizes = getattr(self, "_docked_sizes", None)
            if sizes and len(sizes) == 2 and sizes[0] > 50:
                self._main_split.setSizes(sizes)
            else:
                total = max(800, sum(self._main_split.sizes()))
                self._main_split.setSizes([240, total - 240])
            win.close_quietly()

    def show_welcome(self) -> None:
        """Show the start page in the slide area (and recent files in the
        slides frame) — the Welcome page, inside the window."""
        sp = self._start_page
        sp.set_layout(self._layout_mode)
        sp.set_show_at_start(QSettings("kherveDOC", "KherveSlide").value(
            "show_welcome", True, type=bool))
        sp.set_recent(self._recent_files())
        sp.show_section("home")
        self.left_tabs.setCurrentIndex(0)
        self._right_stack.setCurrentWidget(sp)
        # As PowerPoint, the start screen covers the whole window.
        self._nav_panel.setVisible(False)
        sp.setFocus()
        if not self._start_cards_ready:
            # Thumbnails after the page is up (examples draw their charts
            # the first time, which takes a moment).
            QTimer.singleShot(0, self._fill_start_cards)

    def start_page_shown(self) -> bool:
        return self._right_stack.currentWidget() is self._start_page

    def hide_start_page(self) -> None:
        if not self.start_page_shown():
            return
        self._right_stack.setCurrentIndex(0)
        self._nav_panel.setVisible(True)
        self._sync_left_frame()
        if self.view.fit_mode:
            QTimer.singleShot(0, self.view.fit_to_window)
        self.view.setFocus()

    def _start_choice(self, action, ask: bool = True) -> None:
        """Run a start-page choice; back to the slides once something
        new is open (a cancelled Open dialog stays on the start page)."""
        if ask and not self.offer_save_before("starting another "
                                              "presentation"):
            return
        before = (id(self.deck), self.path)
        action()
        if (id(self.deck), self.path) != before:
            self.hide_start_page()

    def _card_thumb(self, deck) -> QPixmap:
        """A picture card of a deck's first slide, hinting its theme:
        background colour and a bar in the theme's main colour."""
        from .canvas import render_thumbnail, thumbnail_dpr
        from .start_page import CARD_W
        canvas = theme_colours(deck)["bg"]
        dpr = thumbnail_dpr()
        w, h = int(CARD_W * dpr), int(CARD_W * 9 / 16 * dpr)
        bd = QPixmap(w, h)
        bd.fill(QColor(canvas))
        slide = deck.slides[0] if deck.slides else Slide()
        return render_thumbnail(slide, deck, CARD_W, backdrop=bd,
                                with_master=True)

    def _start_thumb(self, kind: str, name: str):
        """The picture of a template's / example's first slide (File ▸
        New's cards), drawn once with the start page's cards."""
        if not self._start_cards_ready:
            self._fill_start_cards()
        return self._start_thumbs.get((kind, name))

    def _fill_start_cards(self) -> None:
        self._start_thumbs = {}
        from .examples import EXAMPLES, build_example
        from .start_page import EXAMPLE
        sp = self._start_page
        sp.templates.clear()
        sp.reset_themes()
        for name in self.store.all_names():
            try:
                pm = self._card_thumb(self.store.instantiate(name))
            except Exception:
                pm = None
            sp.templates.add_card(name, name, pm)
            self._start_thumbs[("template", name)] = pm
            if name.lower() != "blank":
                sp.add_theme(name, name, pm)
        sp.examples.clear()
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            for name, desc, _f in EXAMPLES:
                try:
                    pm = self._card_thumb(build_example(name,
                                                        self.examples_dir()))
                except Exception:
                    pm = None
                sp.examples.add_card(name, name, pm, desc)
                self._start_thumbs[("example", name)] = pm
                sp.add_theme(EXAMPLE + name, name, pm, desc)
        finally:
            QApplication.restoreOverrideCursor()
        self._start_cards_ready = True

    def has_unsaved_changes(self) -> bool:
        return deck_to_json(self.deck) != getattr(self, "_saved_snapshot",
                                                  None)

    def offer_save_before(self, doing: str) -> bool:
        """Ask to save before e.g. restarting into an update. False means
        the user cancelled."""
        if not self.has_unsaved_changes():
            return True
        ans = QMessageBox.question(
            self, "kSlide",
            f"Save the presentation before {doing}?",
            QMessageBox.Save | QMessageBox.Discard | QMessageBox.Cancel,
            QMessageBox.Save)
        if ans == QMessageBox.Cancel:
            return False
        if ans == QMessageBox.Save:
            self._save_deck()
            return self.path is not None
        return True

    # ---------------- MCP: let an AI assistant drive this window --------
    def mcp_bridge(self):
        """The loopback bridge Claude's MCP server talks to (created on
        first use; off until the user enables it)."""
        if getattr(self, "_mcp_bridge", None) is None:
            from .mcp_bridge import ACCESS_LEVELS, DEFAULT_ACCESS, McpBridge
            self._mcp_bridge = McpBridge(self)
            level = QSettings("kherveDOC", "KherveSlide").value(
                "mcp/access", DEFAULT_ACCESS)
            self._mcp_bridge.set_access(
                level if level in ACCESS_LEVELS else DEFAULT_ACCESS)
            self._mcp_bridge.tool_invoked.connect(
                lambda name, outcome: self.statusBar().showMessage(
                    f"Claude: {name} — {outcome}", 4000))
        return self._mcp_bridge

    def start_mcp_if_enabled(self) -> None:
        if QSettings("kherveDOC", "KherveSlide").value(
                "mcp/enabled", False, type=bool):
            self.mcp_bridge().start()

    def _show_mcp_dialog(self) -> None:
        from .mcp_dialog import McpServerDialog
        dlg = McpServerDialog(self.mcp_bridge(), self)
        dlg.setAttribute(Qt.WA_DeleteOnClose)
        dlg.show()

    # ---------------- slideshow (the compiled PDF, full screen) ----------
    def _fill_screen_menu(self):
        from PySide6.QtGui import QGuiApplication
        m = self._m_show_screen
        m.clear()
        group = QActionGroup(m)
        for name, label in [("", "Automatic (the other screen if there "
                                 "is one)")] + [
                (s.name(), f"{s.name()}  ({s.size().width()}×"
                           f"{s.size().height()})")
                for s in QGuiApplication.screens()]:
            a = m.addAction(label)
            a.setCheckable(True)
            a.setChecked(name == self._show_screen_name)
            a.triggered.connect(
                lambda _=False, n=name: setattr(self, "_show_screen_name", n))
            group.addAction(a)

    # ---------------- print / PowerPoint ----------------
    def _print(self) -> None:
        """Print and print preview: full page slides or handouts, from
        the compiled PDF (printing.py)."""
        from .printing import PrintDialog, PrintSettings
        self._finish_edit()
        pdf = self._slideshow_pdf()
        if pdf is None:
            return
        settings = PrintSettings(current=self._pdf_page_of(self.current),
                                 title=self.deck.title or (
                                     self.path.stem if self.path else ""))
        PrintDialog(pdf, settings, self).exec()

    def _export_pptx(self) -> None:
        """PowerPoint export: editable objects on the theme's background,
        or every slide as an exact picture (pptx_export.py)."""
        import threading
        from PySide6.QtCore import QUrl
        from PySide6.QtGui import QDesktopServices
        from PySide6.QtWidgets import QProgressDialog
        from .pptx_export import ExportError, export_pptx
        from .pptx_export_dialog import PptxExportDialog
        self._finish_edit()
        if not tectonic_available():
            QMessageBox.warning(self, "Export to PowerPoint",
                                "LaTeX (tectonic) is not available, so the "
                                "slides cannot be built.")
            return
        hidden = sum(1 for s in self.deck.slides if s.hidden)
        dlg = PptxExportDialog(hidden, self)
        if not dlg.exec():
            return
        opts = dlg.options(self._theme_primary())
        default = (str(self.path.with_suffix(".pptx")) if self.path
                   else "presentation.pptx")
        out, _ = QFileDialog.getSaveFileName(
            self, "Export to PowerPoint", default,
            "PowerPoint presentation (*.pptx)")
        if not out:
            return
        if not out.lower().endswith(".pptx"):
            out += ".pptx"
        state = {"msg": "Starting…", "frac": 0.0}

        def progress(msg, frac):
            state["msg"], state["frac"] = msg, frac

        def run():
            try:
                state["report"] = export_pptx(
                    self.deck, out, self.path.parent if self.path else None,
                    opts, progress=progress)
            except Exception as e:              # shown below
                state["error"] = e
        bar = QProgressDialog("Exporting to PowerPoint…", None, 0, 100, self)
        bar.setWindowTitle("Export to PowerPoint")
        bar.setMinimumDuration(0)
        bar.setValue(0)
        t = threading.Thread(target=run, daemon=True)
        t.start()
        while t.is_alive():
            bar.setLabelText(state["msg"])
            bar.setValue(int(state["frac"] * 100))
            QApplication.processEvents()
            t.join(0.05)
        bar.close()
        err = state.get("error")
        if err is not None:
            QMessageBox.warning(
                self, "Export to PowerPoint",
                str(err) if isinstance(err, ExportError)
                else f"The export failed: {err}")
            return
        rep = state["report"]
        text = (f"Exported {rep.slides} slide{'s' * (rep.slides != 1)} to "
                f"{Path(out).name}.")
        if opts.mode == "editable":
            text += (f"\n\n{rep.editable} objects are editable in "
                     f"PowerPoint; {rep.pictures} came in as exact pictures "
                     "(equations, blocks, picture effects).")
        if rep.notes:
            text += "\n\n" + "\n".join(rep.notes[:6])
        box = QMessageBox(QMessageBox.Information, "Export to PowerPoint",
                          text, parent=self)
        open_btn = box.addButton("Open in PowerPoint", QMessageBox.AcceptRole)
        box.addButton(QMessageBox.Close)
        box.exec()
        if box.clickedButton() is open_btn:
            QDesktopServices.openUrl(QUrl.fromLocalFile(out))
        self.statusBar().showMessage(f"Exported {out}", 5000)

    def _slideshow_pdf(self) -> Path | None:
        """The compiled PDF of the presentation as it is now (with its
        pictures): reuse the last compile when it is current, else compile
        now (also in Visual-only mode)."""
        import threading
        last = getattr(self, "_last_pdf", None)
        tex = self.latex_view.source()
        if last and last[0] == (tex, False) and last[1].exists():
            return last[1]
        if not tectonic_available():
            QMessageBox.warning(self, "Slideshow",
                                "LaTeX (tectonic) is not available, so the "
                                "slides cannot be built.")
            return None
        box: dict = {}
        src_dir = self.path.parent if self.path else None

        def run():
            box["r"] = compile_tex(
                tex, Path(tempfile.gettempdir()) / "kherveslide_show",
                "slides", source_dir=src_dir)
        self.statusBar().showMessage("Building the slides for the show…")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            t = threading.Thread(target=run, daemon=True)
            t.start()
            while t.is_alive():
                QApplication.processEvents()
                t.join(0.03)
        finally:
            QApplication.restoreOverrideCursor()
        r = box.get("r")
        if r is None or not (r.ok and r.pdf_path):
            self.console.setPlainText(self._clean_log(getattr(r, "log", "")))
            QMessageBox.warning(self, "Slideshow",
                                "The slides could not be compiled — see the "
                                "Console tab.")
            return None
        self.statusBar().clearMessage()
        return Path(r.pdf_path)

    def _auto_slideshow(self) -> None:
        """Slideshow ▸ Automatic slideshow… — slides advance by themselves
        (once, looping, or looping for a set time); choices remembered."""
        from .slideshow import AutoPlay, AutoSlideshowDialog
        st = QSettings("kherveDOC", "KherveSlide")
        auto = AutoPlay(
            seconds=float(st.value("auto_show/seconds", 10)),
            repeat=str(st.value("auto_show/repeat", "once")),
            minutes=float(st.value("auto_show/minutes", 30)))
        dlg = AutoSlideshowDialog(
            auto, str(st.value("auto_show/mode", "full")),
            st.value("auto_show/from_current", False, type=bool), self)
        if not dlg.exec():
            return
        auto = dlg.result_auto()
        mode = dlg.mode.currentData()
        cur = dlg.from_current.isChecked()
        for k, v in (("seconds", auto.seconds), ("repeat", auto.repeat),
                     ("minutes", auto.minutes), ("mode", mode),
                     ("from_current", cur)):
            st.setValue(f"auto_show/{k}", v)
        self.start_slideshow(mode, cur, auto=auto)

    def start_slideshow(self, mode: str = "full",
                        from_current: bool = False, auto=None) -> None:
        """Present the compiled PDF full screen (see slideshow.py)."""
        from PySide6.QtGui import QGuiApplication
        from . import slideshow
        if self._slideshow is not None:
            self._slideshow.end()
        self._finish_edit()
        pdf = self._slideshow_pdf()
        if pdf is None:
            return
        pages = slideshow.PdfPages(pdf.read_bytes())
        if not len(pages):
            return
        screen = None
        if self._show_screen_name:
            screen = next((s for s in QGuiApplication.screens()
                           if s.name() == self._show_screen_name), None)
        start = (min(self._pdf_page_of(self.current), len(pages) - 1)
                 if from_current else 0)
        from .video_player import page_videos
        notes = [""] * len(pages)
        videos: list = [[] for _ in range(len(pages))]
        trans: list = [None] * len(pages)
        from .model import transition_of
        for i, sl in enumerate(self.deck.slides):
            p = self._pdf_page_of(i)
            if not getattr(sl, "hidden", False) and 0 <= p < len(notes):
                notes[p] = sl.notes
                videos[p] = page_videos(sl)
                kind, opt, sec = transition_of(sl)
                if kind or sl.advance_after > 0 or not sl.advance_click:
                    trans[p] = {"kind": kind, "option": opt,
                                "seconds": sec if kind else 0.0,
                                "after": sl.advance_after,
                                "click": sl.advance_click}
        show = slideshow.start(pages, mode, start, self, screen, auto=auto,
                               notes=notes, videos=videos, transitions=trans)
        show.finished.connect(self._slideshow_finished)
        self._slideshow = show

    def _slideshow_finished(self):
        show, self._slideshow = self._slideshow, None
        if show is not None:
            # Land on the slide the show ended on.
            last = min(show.index, len(self.deck.slides) - 1)
            if last != self.current:
                self.current = last
                self.nav.setCurrentRow(last)
        self.raise_()
        self.activateWindow()

    def toggle_user_guide(self) -> None:
        """Help ▸ User Guide (F1): open the guide, or close it if open."""
        dlg = getattr(self, "_help_dialog", None)
        if dlg is not None and dlg.isVisible():
            dlg.close()
            return
        if dlg is None:
            from .help import HelpDialog
            dlg = self._help_dialog = HelpDialog(self)
        dlg.show()
        dlg.raise_()
        dlg.activateWindow()

    # ---------------- kTeX's corner: modes, settings, shortcuts --------
    def _set_edit_mode(self, mode: str) -> None:
        """Word's / kTeX's mode menu. Editing: as usual. Reviewing: the
        slides are locked, comments stay open. Viewing: read only. A view
        setting, not a change to the presentation (nothing to undo)."""
        self._edit_mode = mode
        locked = mode != "editing"
        self.view.setInteractive(not locked)
        if hasattr(self, "latex_view"):
            try:
                self.latex_view.setReadOnly(locked)
            except AttributeError:
                pass
        rb = getattr(self, "_ribbon", None)
        if rb is not None:
            keep = {"View", "Slide Show", "Help", "File"}
            if mode == "reviewing":
                keep.add("Review")
            for i in range(rb.count()):
                w = rb.widget(i)
                if w is not None:
                    w.setEnabled(not locked or rb.tabText(i) in keep)
        if mode == "reviewing" and hasattr(self, "act_show_comments"):
            self.act_show_comments.setChecked(True)
        if locked:
            self.scene.clearSelection()
        self.statusBar().showMessage(
            {"editing": "Editing: edit the presentation directly",
             "reviewing": "Reviewing: the slides stay as they are; you can "
                          "comment",
             "viewing": "Viewing: nothing can be changed"}[mode], 5000)

    def _show_settings(self) -> None:
        """Preferences, as PowerPoint's (prefs.py): changes apply at once."""
        from .prefs import PreferencesDialog
        PreferencesDialog(self).exec()

    def _show_shortcuts(self) -> None:
        """Help ▸ Keyboard shortcuts: every command that has one."""
        rows, seen = [], set()
        for a in self.findChildren(QAction):
            key = a.shortcut().toString(QKeySequence.NativeText)
            name = a.text().replace("&&", "\0").replace("&", "") \
                .replace("\0", "&").split("\t")[0].strip(" .…")
            if key and name and (name, key) not in seen:
                seen.add((name, key))
                rows.append((name, key))
        rows.sort(key=lambda r: r[0].casefold())
        html = "<table cellspacing=4>" + "".join(
            f"<tr><td>{n}</td><td>&nbsp;&nbsp;<b>{k}</b></td></tr>"
            for n, k in rows) + "</table>"
        dlg = QDialog(self)
        dlg.setWindowTitle("Keyboard shortcuts")
        v = QVBoxLayout(dlg)
        view = QTextBrowser()
        view.setHtml(html)
        v.addWidget(view)
        bb = QDialogButtonBox(QDialogButtonBox.Close)
        bb.rejected.connect(dlg.reject)
        v.addWidget(bb)
        dlg.resize(460, 560)
        dlg.exec()

    def _about(self) -> None:
        """The app, its author and khervetools.com (about.py)."""
        from .about import AboutDialog
        AboutDialog(version_string(), self).exec()

    # ---------------- themed backdrop (canvas looks like the PDF) -------
    def _toggle_canvas_theme(self, on):
        self._show_theme = on
        set_bullet_glyphs(getattr(self, "_bullet_glyphs", {}) if on else {})
        QSettings("kherveDOC", "KherveSlide").setValue("canvas_theme", on)
        if on:
            self._schedule_backdrop()
        self._apply_backdrop()
        self.nav.refresh(self.deck, self.current)

    def _schedule_backdrop(self):
        if not self._show_theme or not tectonic_available():
            return
        target = getattr(self, "_master_target", None) \
            if self._master_mode else None
        tex = serialize_backdrop(
            self.deck, master=not (self._master_mode and not target),
            edit_layout=target, at=self.current)
        if tex == self._bd_wanted:
            return
        self._bd_wanted = tex
        self._bd_timer.start()

    def _start_backdrop(self):
        if self._bd_worker is not None:
            return                      # _on_backdrop_finished re-checks
        if not self._bd_wanted or self._bd_wanted == self._bd_done:
            return
        workdir = Path(tempfile.gettempdir()) / "kherveslide_backdrop"
        worker = _BackdropWorker(self._bd_wanted, workdir, self.deck.gap)
        worker.done.connect(self._on_backdrop)
        worker.finished.connect(self._on_backdrop_finished)
        self._bd_worker = worker
        worker.start()

    def _on_backdrop(self, data, tex, glyphs=None):
        if data is None:
            # A failed compile (e.g. a package not cached yet while
            # offline): keep the last good backdrop rather than flashing.
            return
        try:
            import pymupdf
            pdf = pymupdf.open(stream=data, filetype="pdf")
        except Exception:
            return
        self._bd_pdf = pdf
        self._bd_done = tex
        self._bd_cache.clear()
        self._set_bullets(glyphs or {})
        # The compile also filled tectonic's cache: pick up Latin Modern
        # for the canvas text if it wasn't there at start-up.
        if not latex_fonts.available() and latex_fonts.ensure_loaded():
            self.scene.update()
        if latex_fonts.forget_missing():   # LaTeX fonts a box uses, now cached
            self.scene.update()
        # Likewise a theme typeface (e.g. Carlito) the first compile fetched.
        face = deck_typeface(self.deck)
        if face and face not in latex_fonts._typefaces_loaded \
                and latex_fonts.load_typeface(face):
            set_body_family(deck_body_family(self.deck),
                            latex_fonts.load_typeface(face))
            self._reload_scene()
        self._apply_backdrop()
        self.nav.refresh(self.deck, self.current)

    def _on_backdrop_finished(self):
        self._overview_timer.start()    # the mini pages get the theme
        worker = self._bd_worker
        self._bd_worker = None
        if worker is not None:
            worker.deleteLater()
        if self._bd_wanted != self._bd_done:
            self._bd_timer.start()

    def _set_bullets(self, glyphs: dict) -> None:
        """Hand the theme's bullets (from the probe pages) to the canvas,
        in the theme's text colour (the probes are drawn black on white)."""
        from PySide6.QtGui import QImage
        ink = QColor(theme_colours(self.deck)["text"])
        out = {}
        for level, items in glyphs.items():
            for g in items:
                img = QImage(g.rgba, g.w_px, g.h_px, g.w_px * 4,
                             QImage.Format_RGBA8888).copy()
                img = img.convertToFormat(
                    QImage.Format_ARGB32_Premultiplied)
                p = QPainter(img)
                p.setCompositionMode(QPainter.CompositionMode_SourceIn)
                p.fillRect(img.rect(), ink)
                p.end()
                out.setdefault(level, []).append((g, img))
        set_bullet_glyphs(out if self._show_theme else {})
        self._bullet_glyphs = out
        self.scene.update()

    def backdrop_pixmap(self, index: int, width: int):
        """The themed page for slide *index*, *width* px wide — or None
        when there is none (theme display off, no compile yet, or the
        pages are for a different number of slides)."""
        pdf = self._bd_pdf
        if self._master_mode and self._bd_done != self._bd_wanted:
            return None     # these pages still carry the edited master
        if (not self._show_theme or pdf is None
                or pdf.page_count != len(self.deck.slides) + len(PROBE_SIZES)
                or not 0 <= index < len(self.deck.slides)):
            return None
        key = (index, width)
        pm = self._bd_cache.get(key)
        if pm is None:
            from PySide6.QtGui import QImage
            try:
                import pymupdf
                page = pdf[index]
                zoom = width / max(1.0, page.rect.width)
                pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom),
                                      alpha=False)
                img = QImage(pix.samples, pix.width, pix.height, pix.stride,
                             QImage.Format_RGB888).copy()
            except Exception:
                return None
            pm = QPixmap.fromImage(img)
            # Full-resolution pages are big: keep only a handful.
            if len(self._bd_cache) > (400 if width <= 512 else 24):
                self._bd_cache.clear()
            self._bd_cache[key] = pm
        return pm

    def _backdrop_width(self) -> int:
        """Pixels the slide really takes on screen (zoom × screen pixel
        density), rounded up so small zoom steps reuse the render."""
        scale = abs(self.view.transform().m11()) or 1.0
        dpr = self.view.devicePixelRatioF() or 1.0
        px = self.scene.page_w * scale * dpr
        return int(min(5120, max(1024, 256 * -(-px // 256))))

    def _apply_backdrop(self):
        """The themed page under the slide, rendered at the on-screen
        resolution so the theme's title and lines stay sharp."""
        self.scene.backdrop = self.backdrop_pixmap(self.current,
                                                   self._backdrop_width())
        self.scene.update()

    # ── PowerPoint's guides (Deck.guides, dragged on the scene) ──────────
    def _link_guides(self) -> None:
        from .canvas import content_cm
        sc = getattr(self, "scene", None)
        if sc is None:
            return
        if not getattr(sc, "_guides_hooked", False):
            sc.guidesChanged.connect(self._touch_current)
            sc._guides_hooked = True
        sc.draw_guides = self.deck.guides
        sc.guide_cm = content_cm(self.deck)

    def _toggle_guides(self, on: bool) -> None:
        self._link_guides()
        self.scene.show_guides = on
        if on and not self.deck.guides:
            # As PowerPoint: one of each, through the centre.
            self.deck.guides[:] = [["v", 0.5], ["h", 0.5]]
            self._touch_current()
        self.scene.update()

    def _add_guide(self, axis: str) -> None:
        if not self.act_guides.isChecked():
            self.act_guides.setChecked(True)
        self.deck.guides.append([axis, 0.5])
        self._link_guides()
        self.scene.update()
        self._touch_current()

    def _page_w_cm(self) -> float:
        """The whole slide's width in cm (the grid's ruler)."""
        from .canvas import content_cm
        w = content_cm(self.deck)[0]
        g = getattr(self.deck, "gap", 0.0) or 0.0
        return w / max(1e-6, 1 - 2 * g)

    def _toggle_grid(self, on):
        self.scene.show_grid = on
        self.scene.update()

    GRID_CM = (0.1, 0.2, 0.25, 0.5, 1.0, 2.0)

    def _fill_grid_sizes(self, menu) -> None:
        """Grid spacing in cm, as PowerPoint's Grid and Guides."""
        group = QActionGroup(menu)
        acts = []
        for cm in self.GRID_CM:
            a = menu.addAction(f"{cm:g} cm")
            a.setCheckable(True)
            a.setChecked(abs(cm - self._grid_cm) < 1e-6)
            a.triggered.connect(lambda _=False, c=cm: self._set_grid_cm(c))
            group.addAction(a)
            acts.append(a)
        menu.aboutToShow.connect(lambda: [
            a.setChecked(abs(c - self._grid_cm) < 1e-6)
            for a, c in zip(acts, self.GRID_CM)])

    def _grid_menu(self) -> QMenu:
        """View ▸ Grid: show it, its spacing, snap to it — on the canvas
        only, never in the PDF."""
        m = QMenu("Grid", self)
        m.addAction(self.act_grid)
        m.addAction(self.act_snap_grid)
        m.addSeparator()
        self._fill_grid_sizes(m.addMenu("Grid Spacing"))
        return m

    def _set_grid_cm(self, cm: float) -> None:
        self._grid_cm = cm
        self.scene.grid_cm = cm
        if not self.act_grid.isChecked():
            self.act_grid.setChecked(True)      # show what was chosen
        self.scene.update()
        QSettings("kherveDOC", "KherveSlide").setValue("grid_cm", cm)
        self.statusBar().showMessage(
            f"Grid every {cm:g} cm (on the slide you edit only, not in "
            "the PDF)", 3000)

    def _set_grid_divisions(self, divisions):
        self._grid_divisions = divisions
        self.scene.grid_cm = 0.0           # spacing by divisions instead
        self.scene.grid_frac = 1.0 / max(2, divisions)
        self.scene.update()
        QSettings("kherveDOC", "KherveSlide").setValue(
            "grid_divisions", divisions)

    def _toggle_snap_grid(self, on):
        self.scene.snap_grid = on

    def _toggle_snap_objects(self, on):
        self.scene.snap_objects = on

    def _toggle_spellcheck(self, on):
        from . import spellcheck
        _InlineEditor.spellcheck_enabled = on
        spellcheck.set_enabled(on)
        QSettings("kherveDOC", "KherveSlide").setValue(
            "spellcheck_enabled", on)
        self.scene.update()           # repaint canvas underlines

    def _set_spell_language(self, code):
        from . import spellcheck
        spellcheck.set_language(code)
        self.scene.update()           # re-check with the new dictionary

    def _check_spelling(self):
        from . import spellcheck
        if not spellcheck.available():
            QMessageBox.information(
                self, "Spell check",
                "Install pyspellchecker to enable spell checking:\n"
                "  pip install pyspellchecker")
            return
        self._cancel_edit()
        from .spellcheck_dialog import SpellCheckDialog
        dlg = SpellCheckDialog(self.deck, self, on_changed=lambda: None)
        if not dlg.has_issues():
            QMessageBox.information(self, "Spell check",
                                    "No misspellings found.")
            return
        dlg.exec()
        if dlg.changed:
            self._reload_all()
            self._touch_current()
            self.statusBar().showMessage(
                f"Spell check: {dlg.changed} word(s) changed")

    def _refresh_icons(self):
        """Recolour every toolbar/menu icon for the current light/dark theme."""
        for action, factory in self._themed_icons:
            try:
                action.setIcon(factory())
            except RuntimeError:
                pass            # action was deleted

    def _apply_named_theme(self, name):
        """Switch the application's appearance theme live and remember it."""
        app = QApplication.instance()
        t = themes.apply_theme(app, name)
        self._theme = t
        self._theme_name = name
        self._dark = themes.is_dark(name)
        icons.set_dark(self._dark)
        self._refresh_icons()
        self.latex_view.set_dark(self._dark, t)
        if hasattr(self, "view_bar"):
            self.view_bar.set_theme("Dark" if self._dark else "Light")
        if self._ribbon is not None:
            # palette() in the ribbon's style sheet is read when it is set
            self._ribbon.apply_accent("#ED6C47" if self._dark else "#C43E1C")
        QSettings("kherveDOC", "KherveSlide").setValue("theme_name", name)
        act = self._theme_actions.get(name)
        if act is not None and not act.isChecked():
            act.setChecked(True)
        self.statusBar().showMessage(f"Theme: {name}", 3000)

    def _set_editor_scheme(self, name):
        """Pick a syntax-colour scheme for the LaTeX source editor."""
        self._editor_scheme = name
        self.latex_view.set_editor_scheme(name)
        QSettings("kherveDOC", "KherveSlide").setValue(
            "editor_scheme", name or "")
        self.statusBar().showMessage(
            f"LaTeX editor theme: {name or 'Match app theme'}", 3000)

    def _open_file_location(self):
        if self.path is None:
            QMessageBox.information(
                self, "Open file location",
                "Save the presentation first — it has no file yet.")
            return
        target = Path(self.path).resolve()
        try:
            if sys.platform == "win32":
                # /select highlights the file in a new Explorer window.
                subprocess.run(["explorer", "/select,", str(target)])
            elif sys.platform == "darwin":
                subprocess.run(["open", "-R", str(target)])
            else:
                subprocess.run(["xdg-open", str(target.parent)])
        except OSError as e:
            QMessageBox.warning(self, "Open file location", str(e))

    # ---------------- compile / IO ----------------
    def _export_zip(self, out: str | None = None) -> None:
        """Everything in one .zip, to send or keep: a .kslide is a JSON
        text file and its pictures are separate files beside it, so this
        packs the .kslide, the pictures (paths made relative), the beamer
        .tex and the last compiled PDF."""
        from . import overleaf as ol
        stem = self._deck_stem(self.path) if self.path else "presentation"
        if out is None:
            default = str(self.path.with_name(f"{stem}.zip")) if self.path \
                else f"{stem}.zip"
            out, _ = QFileDialog.getSaveFileName(
                self, "Export as .zip", default, "Zip archive (*.zip)")
            if not out:
                return
        dest = Path(out)
        if dest.suffix.lower() != ".zip":
            dest = dest.with_suffix(".zip")
        project = ol.project_for(
            self.deck, self.path.parent if self.path else None)
        ol.project_zip(project, dest, stem)
        last = getattr(self, "_last_pdf", None)
        if last and last[0] is not None and last[1] \
                and Path(last[1]).is_file():
            import zipfile
            with zipfile.ZipFile(dest, "a", zipfile.ZIP_DEFLATED) as zf:
                zf.write(last[1], f"{stem}.pdf")
        self.statusBar().showMessage(f"Saved {dest}", 6000)

    def _export_pdf(self):
        if not tectonic_available():
            QMessageBox.warning(
                self, "Export PDF",
                "tectonic is not available, so the PDF cannot be built.")
            return
        default = (str(self.path.with_suffix(".pdf")) if self.path
                   else "presentation.pdf")
        out, _ = QFileDialog.getSaveFileName(
            self, "Export PDF", default, "PDF document (*.pdf)")
        if not out:
            return
        self.statusBar().showMessage("Exporting PDF…")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            workdir = Path(tempfile.gettempdir()) / "kherveslide_export"
            src_dir = self.path.parent if self.path else None
            result = compile_tex(self.latex_view.source(), workdir,
                                 basename="presentation", source_dir=src_dir)
        finally:
            QApplication.restoreOverrideCursor()
        if result.ok and result.pdf_path:
            try:
                shutil.copyfile(result.pdf_path, out)
            except OSError as e:
                QMessageBox.warning(self, "Export PDF", str(e))
                return
            self.statusBar().showMessage(f"Exported PDF to {out}")
        else:
            self.console.setPlainText(self._clean_log(result.log))
            self.left_tabs.setCurrentWidget(self.console)
            self.statusBar().showMessage("PDF export failed — see Console tab")
            QMessageBox.warning(
                self, "Export PDF",
                "Compilation failed; see the Console tab for the log.")

    def _on_latex_edited(self, _text):
        # The user edited the LaTeX source — enter manual-edit mode so a mere
        # slide navigation stops overwriting it, and recompile the edited text.
        # Snapshot the deck's serialization so a later *slide* edit (which
        # changes it) can be told apart from navigation and hand back control.
        if not self._latex_overridden:
            self._latex_overridden = True
            self._deck_tex_at_override = serialize_deck(self.deck)
            self.latex_view.set_overridden(True)
        self._schedule_compile()

    def _compile(self):
        """Manual compile — force it now and show the PDF (compiles the
        current LaTeX, including any manual edits)."""
        if not tectonic_available():
            self.console.setPlainText("tectonic is not available on this system.")
            self.left_tabs.setCurrentWidget(self.console)
            return
        if self._layout_mode == LAYOUT_VISUAL:
            self.apply_layout_mode(LAYOUT_SIDE)
        self.right_tabs.setCurrentWidget(self.pdf_view)
        self._auto_timer.stop()
        self._start_compile()

    def _new_deck(self):
        self.deck = templates.instantiate_builtin("Blank")
        self._blank_pdf()
        self.current = 0
        self.path = None
        self._update_title()
        self._reload_all()
        self._reset_history()

    def _new_window(self):
        """Open a second, independent kSlide window (e.g. to work on
        another presentation, or copy objects between decks)."""
        win = SlideWindow(dark=self._dark, theme=self._theme)
        # Hold a reference so the new window isn't garbage-collected, and
        # offset it a little so it doesn't land exactly on top of this one.
        SlideWindow._extra_windows.append(win)
        win.apply_layout_mode(self._layout_mode)
        win.move(self.x() + 40, self.y() + 40)
        win.show()

    def _save_deck(self):
        if self.path is None:
            return self._save_deck_as()
        self._write_deck_to(self.path)

    def _save_deck_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "Save presentation as", "",
            "kSlide presentation (*.kslide)")
        if not path:
            return
        p = Path(path)
        if p.suffix.lower() != ".kslide":
            p = p.with_name(self._deck_stem(p) + ".kslide")
        # Pictures given relative to the old place are read from there.
        self._save_src = self.path.parent if self.path else None
        self.path = p
        self._update_title()
        try:
            self._write_deck_to(p)
        finally:
            self._save_src = None

    @staticmethod
    def _deck_stem(path: Path) -> str:
        """Base name for the presentation, stripping the compound
        ``.kslide.json`` suffix as well as the plain ``.kslide``."""
        if path.name.endswith(".kslide.json"):
            return path.name[:-len(".kslide.json")]
        return path.stem

    def _write_deck_to(self, path: Path, *, raise_errors: bool = False) -> None:
        """Write the presentation, then auto-commit (and push if a remote
        is configured). The ``.kslide`` JSON is the source of truth; a
        ``.tex`` beamer export is written alongside so ``git diff`` shows
        meaningful content changes. Push runs on a background thread so a
        slow / dead remote can't freeze the window on every save."""
        snapshot = deck_to_json(self.deck)
        stem = self._deck_stem(path)
        # The .kslide is the one file: a zip of presentation.json, the .tex
        # and every picture it uses (kslide_file.py).
        try:
            kslide_file.save(self.deck, path, serialize_deck,
                             getattr(self, "_save_src", None) or path.parent)
        except OSError as e:
            if raise_errors:        # Claude over MCP: no dialog to block on
                raise
            QMessageBox.warning(self, "Save", f"Could not save:\n{e}")
            return
        self._saved_snapshot = snapshot
        self._add_recent(path)

        commit_msg = self._pending_commit_msg or (
            f"Save {path.name} at "
            f"{datetime.now().isoformat(timespec='seconds')}")
        self._pending_commit_msg = None
        if not git_backend.is_available():
            self.statusBar().showMessage(
                f"Saved {path} (install pygit2 to enable version history)",
                5000)
            return
        git_backend.init_repo(path.parent)
        oid = git_backend.commit_all(path.parent, commit_msg, file_stem=stem)
        if not oid:
            self.statusBar().showMessage("✔ Saved (nothing new to snapshot)",
                                         4000)
        elif git_backend.get_remotes(path.parent):
            self.statusBar().showMessage(
                "✔ Saved and snapshot created — uploading…", 0)
            self._start_git_worker("push", path.parent, "origin")
        else:
            self.statusBar().showMessage(
                "✔ Saved and snapshot created "
                "(use Git → Connect to GitHub to enable cloud backup)", 6000)

    def _open_deck(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open presentation", "",
            "kSlide presentation (*.kslide *.kslide.json *.json)")
        if path:
            self.open_path(path)

    # ---------------- the master between presentations ----------------
    _MASTER_MIME = "application/x-kslide-master"

    def _copy_master(self) -> None:
        """The whole master — every object and the files its pictures and
        elements use — on the clipboard, for another kSlide window."""
        from . import master_copy
        if not self.deck.master.objects and not self.deck.layout_masters:
            self.statusBar().showMessage("The master is empty.", 4000)
            return
        text = master_copy.pack(self.deck.master,
                                self.path.parent if self.path else None,
                                self.deck.layout_masters)
        md = QMimeData()
        md.setData(self._MASTER_MIME, QByteArray(text.encode("utf-8")))
        QApplication.clipboard().setMimeData(md)
        n = len(self.deck.master.objects)
        k = len(self.deck.layout_masters)
        self.statusBar().showMessage(
            f"Master copied ({n} object{'s' if n != 1 else ''}"
            + (f", {k} layouts" if k else "") + ") — Paste Master in "
            "another presentation", 5000)

    def _paste_master(self) -> None:
        """Replace this presentation's master with the copied one (its
        files go into this presentation's figures/ folder); undoable."""
        from . import master_copy
        md = QApplication.clipboard().mimeData()
        if md is None or not md.hasFormat(self._MASTER_MIME):
            self.statusBar().showMessage(
                "No master on the clipboard: use Copy Master first.", 4000)
            return
        got = master_copy.unpack_all(
            bytes(md.data(self._MASTER_MIME)).decode("utf-8"),
            self._figures_dir())
        if got is None:
            return
        self.deck.master, self.deck.layout_masters = got
        self._layout_pixmaps.clear()
        self._bd_cache.clear()
        self._schedule_backdrop()
        self._reload_all()
        self.statusBar().showMessage("Master pasted (Ctrl+Z undoes it)", 4000)

    def _import_master_pptx(self, path=None) -> None:
        """PowerPoint's master (its logos, bars, background pictures) as
        this presentation's master — the slides stay as they are."""
        from . import pptx_import
        if not pptx_import.available():
            QMessageBox.warning(
                self, "Import Master from PowerPoint",
                "The python-pptx package is needed to import .pptx files.")
            return
        if not path:
            path, _ = QFileDialog.getOpenFileName(
                self, "Import Master from PowerPoint", "",
                "PowerPoint (*.pptx *.potx)")
        if not path:
            return
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            deck = pptx_import.import_pptx(Path(path), self._figures_dir(),
                                           master_only=True)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Import Master from PowerPoint",
                                f"Could not read this file:\n{e}")
            return
        QApplication.restoreOverrideCursor()
        self.deck.master = deck.master
        self.deck.layout_masters = deck.layout_masters
        self._layout_pixmaps.clear()
        self._bd_cache.clear()
        self._schedule_backdrop()
        self._reload_all()
        n = len(deck.master.objects)
        self.statusBar().showMessage(
            f"PowerPoint's master imported ({n} object"
            f"{'s' if n != 1 else ''}, {len(deck.layout_masters)} layouts: "
            "New Slide offers them) — Ctrl+Z undoes it", 5000)

    def _import_pptx(self, path=None):
        from . import pptx_import
        if not pptx_import.available():
            QMessageBox.warning(
                self, "Import PowerPoint",
                "The python-pptx package is needed to import .pptx files.\n"
                "Install it with:  pip install python-pptx")
            return
        if not path:
            path, _ = QFileDialog.getOpenFileName(
                self, "Import PowerPoint", "", "PowerPoint (*.pptx)")
        if not path:
            return
        src = Path(path)
        # Pictures go to a working folder, not beside the .pptx: Save
        # packs them into the .kslide.
        media = kslide_file.work_dir(src, kslide_file.work_root() / "import")
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            deck = pptx_import.import_pptx(src, media)
        except Exception as e:
            QApplication.restoreOverrideCursor()
            QMessageBox.warning(self, "Import PowerPoint",
                                f"Could not import this file:\n{e}")
            return
        QApplication.restoreOverrideCursor()
        self.deck = deck
        self._blank_pdf()
        self.current = 0
        self.path = None          # imported — user saves it as a .kslide
        self._update_title()
        self._reload_all()
        self._reset_history()
        self.statusBar().showMessage(
            f"Imported {len(deck.slides)} slide(s) from PowerPoint — "
            "review and Save As a .kslide")

    def open_path(self, path):
        """Open a presentation file (shared by Open, Open recent, CLI)."""
        p = Path(path)
        if not p.exists():
            QMessageBox.warning(self, "Open", f"File not found:\n{path}")
            self._forget_recent(p)
            return
        try:
            self.deck = kslide_file.load(p, kslide_file.work_root())
            self._blank_pdf()
        except (ValueError, OSError) as e:
            QMessageBox.warning(self, "Open", str(e))
            return
        if not self.deck.slides:
            self.deck.slides = [Slide()]
        self.path = p
        self.current = 0
        self._add_recent(p)
        self._update_title()
        self._reload_all()
        self._reset_history()

    # ---------------- git / version control ----------------

    def _commit_and_maybe_push(self) -> None:
        """Save a snapshot with a custom commit message, then upload."""
        if self.path is None:
            reply = QMessageBox.information(
                self, "Save snapshot",
                "You need to save this presentation to a file first before "
                "a snapshot can be created.\n\n"
                "Save it now?",
                QMessageBox.Yes | QMessageBox.Cancel)
            if reply == QMessageBox.Yes:
                self._save_deck_as()
            return
        default_msg = (f"Save {self.path.name} at "
                       f"{datetime.now().isoformat(timespec='seconds')}")
        msg, ok = QInputDialog.getText(
            self, "Commit message", "Describe what you changed:",
            text=default_msg)
        if not ok:
            return
        self._pending_commit_msg = msg.strip() or default_msg
        self._write_deck_to(self.path)

    def _start_git_worker(self, op: str, repo_dir: Path,
                          remote_name: str) -> None:
        """Spawn a _GitNetworkWorker for pull / push. Kept on
        self._git_worker so we hold a reference (Qt threads get GC'd
        otherwise) and can re-check it before starting another op."""
        worker = _GitNetworkWorker(op, repo_dir, remote_name)
        worker.finished_with.connect(self._on_git_done)
        self._git_worker = worker
        if op == "pull":
            self.statusBar().showMessage(
                f"Downloading latest from {remote_name}…", 0)
        worker.start()

    def _on_git_done(self, op: str, ok: bool, msg: str) -> None:
        if op == "pull":
            if ok:
                if "up to date" in msg.lower():
                    self.statusBar().showMessage(
                        "✔ Already up to date — you have the latest version",
                        5000)
                else:
                    self.statusBar().showMessage(f"✔ {msg}", 6000)
                    self._reload_current()
            else:
                self.statusBar().clearMessage()
                QMessageBox.warning(
                    self, "Download failed",
                    f"{msg}\n\n"
                    "What you can try:\n"
                    "  • Check your internet connection\n"
                    "  • Make sure the cloud URL is correct "
                    "(Git → Connect to GitHub)\n"
                    "  • If the problem says \"diverged\", resolve the "
                    "merge from the git command line")
        elif op == "push":
            if ok:
                self.statusBar().showMessage(
                    "✔ Saved, snapshot created, and uploaded to cloud", 5000)
            else:
                self.statusBar().showMessage(
                    "✔ Saved and snapshot created "
                    "(⚠ upload failed — see dialog)", 8000)
                self._show_push_failure_dialog(msg)
        self._git_worker = None

    def _show_push_failure_dialog(self, error_msg: str) -> None:
        """Surface a real push failure with actionable advice. The most
        common cause on Windows is HTTPS authentication: GitHub stopped
        accepting passwords, so the user needs a Personal Access Token
        stored via Windows Credential Manager (which the system `git` CLI
        talks to). If `git` isn't on PATH at all, that's a separate hint."""
        hints = []
        if "Authentication" in error_msg or "authentication" in error_msg:
            hints.append(
                "GitHub no longer accepts your account password over "
                "HTTPS — you need a <b>Personal Access Token</b>.<br>"
                "&nbsp;&nbsp;1. Go to <a href='https://github.com/settings/tokens'>"
                "github.com/settings/tokens</a> → Generate new token (classic)"
                "<br>&nbsp;&nbsp;2. Tick the <code>repo</code> scope, generate, "
                "copy the token"
                "<br>&nbsp;&nbsp;3. Next time the editor asks for a password, "
                "paste the token instead of your password.")
        elif "not found" in error_msg.lower() or "404" in error_msg:
            hints.append(
                "GitHub says the repository does not exist. Check that "
                "the URL in <b>Git → Connect to GitHub</b> matches the "
                "one shown on the repo's GitHub page (Code → HTTPS).")
        elif "rejected" in error_msg.lower() or "non-fast-forward" in error_msg:
            hints.append(
                "Someone else (or another machine) pushed to this branch "
                "since you last pulled. Use <b>Git → Download latest from "
                "cloud</b> first, then save again.")
        if not git_backend._system_git_available():
            hints.append(
                "<i>Tip: install Git for Windows so the editor can use "
                "your Windows Credential Manager for HTTPS pushes — "
                "<a href='https://git-scm.com/download/win'>"
                "git-scm.com/download/win</a></i>")
        body = (f"<b>Could not upload to cloud.</b><br><br>"
                f"<code>{error_msg}</code>")
        if hints:
            body += "<br><br>" + "<br><br>".join(hints)
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Warning)
        box.setWindowTitle("Upload failed")
        box.setTextFormat(Qt.RichText)
        box.setTextInteractionFlags(
            Qt.TextSelectableByMouse | Qt.LinksAccessibleByMouse)
        box.setText(body)
        box.exec()

    def _pull_from_remote(self) -> None:
        if self.path is None:
            QMessageBox.information(
                self, "Download latest",
                "You need to save this presentation first.\n\n"
                "Use File → Save (Ctrl+S), then try again.")
            return
        if not git_backend.is_available():
            self._warn_no_pygit2("Download latest")
            return
        remotes = git_backend.get_remotes(self.path.parent)
        if not remotes:
            ask = QMessageBox.question(
                self, "Download latest",
                "This presentation is not connected to a cloud service "
                "yet.\n\nTo download changes from a collaborator you first "
                "need to connect to GitHub, GitLab or another git server.\n\n"
                "Would you like to set that up now?")
            if ask == QMessageBox.Yes:
                self._configure_remotes()
            return
        if len(remotes) == 1:
            remote_name = remotes[0][0]
        else:
            names = [n for n, _ in remotes]
            chosen, ok = QInputDialog.getItem(
                self, "Download from…", "Which cloud service?",
                names, 0, False)
            if not ok:
                return
            remote_name = chosen
        # Refuse a second network op while one is running — otherwise two
        # threads race on the same repo and libgit2 can crash.
        if self._git_worker is not None and self._git_worker.isRunning():
            self.statusBar().showMessage(
                "A git operation is already in progress, please wait…", 4000)
            return
        self._start_git_worker("pull", self.path.parent, remote_name)

    def _configure_remotes(self) -> None:
        if self.path is None:
            QMessageBox.information(
                self, "Connect to cloud",
                "You need to save this presentation first so kSlide "
                "knows where to create the connection.\n\n"
                "Use File → Save (Ctrl+S), then try again.")
            return
        if not git_backend.is_available():
            self._warn_no_pygit2("Connect to cloud")
            return
        from .remote_dialog import RemoteDialog
        RemoteDialog(self.path.parent, self).exec()

    def _show_history(self) -> None:
        if self.path is None:
            QMessageBox.information(
                self, "Version history",
                "You need to save this presentation at least once before "
                "there is any history to show.\n\n"
                "Use File → Save (Ctrl+S), then try again.")
            return
        if not git_backend.is_available():
            self._warn_no_pygit2("Version history")
            return
        if not git_backend.history_detailed(self.path.parent, limit=1):
            QMessageBox.information(
                self, "Version history",
                "No snapshots yet. Every time you save, kSlide "
                "automatically creates a snapshot.\n\n"
                "Save your presentation and come back here to see its "
                "history.")
            return
        from .history_dialog import HistoryDialog
        HistoryDialog(self.path.parent, self,
                      file_stem=self._deck_stem(self.path)).exec()

    def _show_branches(self) -> None:
        """Open the history dialog (which includes branch management)
        without file_stem filtering so all branches are visible."""
        if self.path is None:
            QMessageBox.information(
                self, "Branches",
                "Save this presentation first so the repository exists.")
            return
        if not git_backend.is_available():
            self._warn_no_pygit2("Branches")
            return
        from .history_dialog import HistoryDialog
        HistoryDialog(self.path.parent, self).exec()

    def _reload_current(self) -> None:
        """Re-read the current presentation from disk after an external
        change (a successful pull, or a restore from the history dialog).
        Best-effort: silently no-ops if the file has gone away."""
        if self.path is None or not self.path.exists():
            return
        try:
            self.open_path(self.path)
        except Exception as exc:
            self.statusBar().showMessage(f"Reload failed: {exc}", 6000)

    def _warn_no_pygit2(self, title: str) -> None:
        QMessageBox.warning(
            self, title,
            "The pygit2 library is not installed, so version control and "
            "cloud features are unavailable.\n\n"
            "To fix this, run:  pip install pygit2")

    # ---------------- recent files ----------------
    _RECENT_KEY = "recent_files"
    _RECENT_MAX = 20

    def _recent_files(self) -> list[str]:
        val = QSettings("kherveDOC", "KherveSlide").value(self._RECENT_KEY, [])
        if val is None:
            return []
        if isinstance(val, str):
            val = [val]
        return [str(p) for p in val]

    def _set_recent_files(self, files):
        QSettings("kherveDOC", "KherveSlide").setValue(self._RECENT_KEY, files)
        self._refresh_recent_combo()

    def _refresh_recent_combo(self):
        """The status bar's recent files: names, the full path as tip; a
        "Recent files" placeholder stays at the top, as in kTeX."""
        combo = getattr(self, "_recent_combo", None)
        if combo is None:
            return
        files = self._recent_files()
        combo.blockSignals(True)
        combo.clear()
        combo.addItem("Recent files" if files else "No recent files")
        for p in files:
            combo.addItem(Path(p).name, p)
            combo.setItemData(combo.count() - 1, p, Qt.ToolTipRole)
        combo.setCurrentIndex(0)
        combo.setEnabled(bool(files))
        combo.blockSignals(False)

    def _open_recent_from_combo(self, index):
        path = self._recent_combo.itemData(index)
        self._recent_combo.setCurrentIndex(0)
        if path:
            self.open_path(path)

    def _add_recent(self, path):
        p = str(Path(path))
        files = [f for f in self._recent_files() if f != p]
        files.insert(0, p)
        del files[self._RECENT_MAX:]
        self._set_recent_files(files)

    def _forget_recent(self, path):
        p = str(Path(path))
        self._set_recent_files([f for f in self._recent_files() if f != p])

    def _populate_recent_menu(self):
        m = self._recent_menu
        m.clear()
        files = self._recent_files()
        if not files:
            act = m.addAction("(no recent files)")
            act.setEnabled(False)
            return
        for p in files:
            act = m.addAction(Path(p).name)
            act.setToolTip(p)
            act.triggered.connect(lambda _=False, path=p: self.open_path(path))
        m.addSeparator()
        m.addAction("Clear recent files",
                    lambda: self._set_recent_files([]))

    def _export_tex(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export LaTeX", "",
                                              "LaTeX (*.tex)")
        if not path:
            return
        Path(path).write_text(self.latex_view.source(), encoding="utf-8")
        self.statusBar().showMessage(f"Exported {path}")
