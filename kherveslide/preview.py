"""PDF preview pane backed by Qt's own QPdfView.

Previously we rasterised every page to a QImage and wrapped each one in
a QLabel; that always looked flat because it was, literally, a PNG on a
grey background. QPdfView renders the actual PDF — with proper page
shadows, smooth scrolling, anti-aliased text — and integrates with the
status-bar zoom slider via setZoomFactor.
"""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QEvent, QModelIndex, QPointF, Qt, QTimer, Signal
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QLineEdit, QMenu, QPushButton, QVBoxLayout, QWidget,
)


try:
    from PySide6.QtPdf import QPdfDocument, QPdfSearchModel
    from PySide6.QtPdfWidgets import QPdfView
    _QTPDF_AVAILABLE = True
except ImportError:                           # pragma: no cover
    QPdfDocument = None                       # type: ignore
    QPdfSearchModel = None                    # type: ignore
    QPdfView = None                           # type: ignore
    _QTPDF_AVAILABLE = False


class PdfPreview(QWidget):
    """Embedded PDF viewer with a status header and live zoom."""

    # A click (not a drag) on a page: its 0-based index.
    pageClicked = Signal(int)
    # Pages dragged to a new place: (pages, the index they go before).
    pagesMoved = Signal(list, int)

    def __init__(self, parent: QWidget | None = None):
        super().__init__(parent)
        self._zoom_percent = 100
        self._fit_to_width = True
        self._current_pdf: Path | None = None
        self._extra_context_actions: list[tuple[str, object]] = []
        # The host can add the clicked page's own actions (kSlide: the
        # slide's menu — layout, duplicate, hide, delete…): (menu, page).
        self.page_menu_hook = None
        self._numbers = False      # slide numbers in a left margin
        self._radius = 0.0         # rounded page corners (px)
        self.page_label = None     # page -> its number's text (hidden slides)
        self._gutter = None        # the numbers' strip left of the pages
        # PowerPoint's thumbnails: several pages selected (Ctrl/Cmd-click,
        # Shift-click) and dragged to reorder — only when the host allows.
        self.multi_select = False
        self.selected: set[int] = set()
        self._anchor = -1
        self._drag_pages: list[int] | None = None
        self._drop_at = -1
        self._ghost: list = []          # the dragged pages' pictures
        self._drag_pos = None
        # The gap that opens where dragged pages will land: boundary index
        # (before page i) -> its height now, eased toward its target.
        self._gaps: dict[int, float] = {}
        self._page_cache: dict = {}
        self._gap_timer = None

        self._status = QLabel(self)
        self._status.hide()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        if _QTPDF_AVAILABLE:
            self._doc = QPdfDocument(self)
            self._search_model = QPdfSearchModel(self)
            self._search_model.setDocument(self._doc)

            self._view = QPdfView(self)
            self._view.setDocument(self._doc)
            self._view.setSearchModel(self._search_model)
            self._view.setPageMode(QPdfView.PageMode.MultiPage)
            self._view.setZoomMode(QPdfView.ZoomMode.Custom)
            self._view.setZoomFactor(1.0)
            self._view.setPageSpacing(18)
            self._view.setFrameShape(QFrame.NoFrame)   # grey to the edges
            self._apply_desk()
            self._view.setContextMenuPolicy(Qt.CustomContextMenu)
            self._view.customContextMenuRequested.connect(
                self._show_context_menu)
            self._press = None
            self._view.viewport().installEventFilter(self)
            from .smooth_scroll import install
            self._smooth = install(self._view)
            # PowerPoint's selected-slide outline, drawn over the page
            # being edited (only when set_highlight is used).
            self._highlight = -1
            self._ring = _Ring(self._view.viewport(), self)
            self._view.verticalScrollBar().valueChanged.connect(
                self._ring.update)
            self._view.horizontalScrollBar().valueChanged.connect(
                self._ring.update)
            layout.addWidget(self._view, 1)

            # Find bar (hidden until triggered)
            self._find_bar = QWidget(self)
            fb = QHBoxLayout(self._find_bar)
            fb.setContentsMargins(4, 2, 4, 2)
            self._find_field = QLineEdit()
            self._find_field.setPlaceholderText("Find in PDF…")
            self._find_field.returnPressed.connect(self._find_next)
            self._find_field.textChanged.connect(self._on_find_text_changed)
            fb.addWidget(self._find_field, 1)
            self._find_count = QLabel("")
            fb.addWidget(self._find_count)
            btn_prev = QPushButton("▲")
            btn_prev.setFixedWidth(28)
            btn_prev.setToolTip("Previous match")
            btn_prev.clicked.connect(self._find_prev)
            fb.addWidget(btn_prev)
            btn_next = QPushButton("▼")
            btn_next.setFixedWidth(28)
            btn_next.setToolTip("Next match")
            btn_next.clicked.connect(self._find_next)
            fb.addWidget(btn_next)
            btn_close = QPushButton("✕")
            btn_close.setFixedWidth(28)
            btn_close.clicked.connect(self._close_find)
            fb.addWidget(btn_close)
            self._find_bar.hide()
            layout.addWidget(self._find_bar)
        else:
            self._view = None
            self._search_model = None
            fallback = QLabel(
                "PDF preview needs QtPdf / QtPdfWidgets.\n"
                "Try:  pip install --upgrade PySide6 PySide6-Addons", self)
            fallback.setAlignment(Qt.AlignCenter)
            fallback.setWordWrap(True)
            layout.addWidget(fallback, 1)

    # ----- public API (unchanged contract with MainWindow) -----

    def show_message(self, msg: str) -> None:
        self._status.setText(msg)
        self._status.setStyleSheet(
            "color: #333; padding: 8px; background: #f0f0f0; "
            "border-bottom: 1px solid #c0c0c0;")
        self._status.setAlignment(Qt.AlignCenter)
        self._status.show()
        if _QTPDF_AVAILABLE and self._view is not None:
            self._doc.close()
            self._current_pdf = None

    def clear(self) -> None:
        """Show nothing (a new / just-opened presentation, before its own
        PDF exists): the previous presentation's pages go at once."""
        self._status.hide()
        if _QTPDF_AVAILABLE and self._view is not None:
            self._doc.close()
            self._current_pdf = None

    def show_pdf(self, pdf_path: Path) -> None:
        if not _QTPDF_AVAILABLE or self._view is None:
            return
        vbar = self._view.verticalScrollBar()
        saved_scroll = vbar.value() if vbar else 0
        self._current_pdf = Path(pdf_path)
        self._doc.close()
        self._doc.load(str(pdf_path))
        if self._fit_to_width:
            self._view.setZoomMode(QPdfView.ZoomMode.FitToWidth)
        else:
            self._view.setZoomFactor(self._zoom_percent / 100.0)
        self._status.hide()
        if saved_scroll:
            QTimer.singleShot(0, lambda: vbar.setValue(saved_scroll))

    def set_zoom_percent(self, percent: int) -> None:
        self._zoom_percent = max(25, min(400, int(percent)))
        self._fit_to_width = False
        if _QTPDF_AVAILABLE and self._view is not None:
            self._view.setZoomMode(QPdfView.ZoomMode.Custom)
            self._view.setZoomFactor(self._zoom_percent / 100.0)

    def set_fit_to_width(self, enabled: bool) -> None:
        self._fit_to_width = enabled
        if enabled and _QTPDF_AVAILABLE and self._view is not None:
            self._view.setZoomMode(QPdfView.ZoomMode.FitToWidth)

    def fit_to_width(self) -> bool:
        return self._fit_to_width

    def zoom_percent(self) -> int:
        return self._zoom_percent

    def current_page(self) -> int:
        """Return the 0-based page index currently most visible."""
        if not _QTPDF_AVAILABLE or self._view is None:
            return 0
        nav = self._view.pageNavigator()
        return nav.currentPage() if nav else 0

    def go_to_page(self, page: int) -> None:
        """Scroll to the given 0-based page."""
        if not _QTPDF_AVAILABLE or self._view is None:
            return
        n = self._doc.pageCount()
        if n < 1 or page < 0:
            return
        page = min(page, n - 1)
        nav = self._view.pageNavigator()
        if nav:
            nav.jump(page, QPointF(0, 0))
        vbar = self._view.verticalScrollBar()
        if vbar is None:
            return
        # Measure the laid-out document instead of guessing from zoom and
        # screen DPI (wrong on macOS's 72 dpi and in fit-to-width): the
        # scroll range is margins + every page + the gaps between them.
        spacing = self._view.pageSpacing()
        margins = self._view.documentMargins()
        heights = [self._doc.pagePointSize(i).height() for i in range(n)]
        scale = self._scale()
        y = margins.top() + sum(h * scale + spacing for h in heights[:page])
        vbar.setValue(int(round(y)))

    def _scale(self) -> float:
        """Pixels per PDF point. From the scroll range when the pages
        scroll; from the zoom when they all fit (then the range is only
        the viewport, which put the outline in the middle of a page)."""
        n = self._doc.pageCount()
        vbar = self._view.verticalScrollBar()
        spacing = self._view.pageSpacing()
        margins = self._view.documentMargins()
        heights = [self._doc.pagePointSize(i).height() for i in range(n)]
        if vbar.maximum() > 0 and sum(heights) > 0:
            room = (vbar.maximum() + vbar.pageStep() - margins.top()
                    - margins.bottom() - spacing * (n - 1))
            if room > 0:
                return room / sum(heights)
        vp = self._view.viewport()
        widths = [self._doc.pagePointSize(i).width() for i in range(n)]
        if self._view.zoomMode() == QPdfView.ZoomMode.FitToWidth and widths:
            return (vp.width() - margins.left() - margins.right()) \
                / max(widths)
        return self._view.zoomFactor() * (vp.logicalDpiY() or 72) / 72.0

    def _page_tops(self) -> tuple[list[float], float]:
        """Each page's top in scroll coordinates, and the px-per-point
        scale — measured from the laid-out document, as go_to_page."""
        n = self._doc.pageCount()
        vbar = self._view.verticalScrollBar()
        spacing = self._view.pageSpacing()
        margins = self._view.documentMargins()
        heights = [self._doc.pagePointSize(i).height() for i in range(n)]
        scale = self._scale()
        tops, y = [], float(margins.top())
        for h in heights:
            tops.append(y)
            y += h * scale + spacing
        return tops, scale

    def page_at(self, y: float) -> int:
        """The page under viewport height *y* (-1 when none)."""
        if not _QTPDF_AVAILABLE or self._view is None:
            return -1
        n = self._doc.pageCount()
        if n < 1:
            return -1
        tops, scale = self._page_tops()
        doc_y = self._view.verticalScrollBar().value() + y
        spacing = self._view.pageSpacing()
        for i in range(n - 1, -1, -1):
            if doc_y >= tops[i] - spacing / 2:
                return i
        return 0

    def _ghost_images(self, pages) -> list:
        """Small pictures of the dragged pages (at most three, as
        PowerPoint stacks them) to follow the mouse."""
        from PySide6.QtCore import QSize
        out = []
        r = self.page_rect(pages[0]) if pages else None
        w = max(60, int((r.width() if r is not None else 200) * 0.55))
        for pg in pages[:3]:
            pt = self._doc.pagePointSize(pg)
            if pt.width() <= 0:
                continue
            out.append(self._doc.render(
                pg, QSize(w, round(w * pt.height() / pt.width()))))
        return out

    def _autoscroll(self, y: float) -> None:
        """Dragging near the top / bottom edge scrolls the pages."""
        bar = self._view.verticalScrollBar()
        h = self._view.viewport().height()
        edge = 40
        if y < edge:
            bar.setValue(bar.value() - int((edge - y) / 2) - 2)
        elif y > h - edge:
            bar.setValue(bar.value() + int((y - h + edge) / 2) + 2)

    # ---- the opening gap (drawn by _Ring while a drag is on) ----
    def gap_size(self) -> float:
        r = self.page_rect(0)
        return max(40.0, (r.height() if r is not None else 120) * 0.45)

    def _start_gaps(self) -> None:
        from PySide6.QtCore import QTimer
        self._gaps, self._page_cache = {}, {}
        if self._gap_timer is None:
            self._gap_timer = QTimer(self)
            self._gap_timer.setInterval(16)
            self._gap_timer.timeout.connect(self._tick_gaps)
        self._gap_timer.start()

    def _stop_gaps(self) -> None:
        if self._gap_timer is not None:
            self._gap_timer.stop()
        self._gaps, self._page_cache = {}, {}

    def _tick_gaps(self) -> None:
        """Ease every gap toward its target: the drop place opens, the
        others close (a quarter of the way each frame)."""
        want = self.gap_size()
        keys = set(self._gaps) | ({self._drop_at} if self._drop_at >= 0
                                  else set())
        moving = False
        for k in keys:
            target = want if k == self._drop_at else 0.0
            cur = self._gaps.get(k, 0.0)
            nxt = cur + (target - cur) * 0.25
            if abs(nxt - target) < 0.5:
                nxt = target
            if nxt != cur:
                moving = True
            if nxt <= 0.0 and target == 0.0:
                self._gaps.pop(k, None)
            else:
                self._gaps[k] = nxt
        if moving:
            self._ring.update()

    def page_shift(self, page: int) -> float:
        """How far *page* is pushed by the open gaps: pages above a gap go
        up by half of it, pages below go down by the other half."""
        d = 0.0
        for k, g in self._gaps.items():
            d += g / 2 if page >= k else -g / 2
        return d

    def page_image(self, page: int, w: int, h: int):
        key = (page, w, h)
        img = self._page_cache.get(key)
        if img is None:
            from PySide6.QtCore import QSize
            dpr = self.devicePixelRatioF()
            img = self._doc.render(page, QSize(round(w * dpr),
                                               round(h * dpr)))
            img.setDevicePixelRatio(dpr)
            self._page_cache[key] = img
        return img

    def drop_index(self, y: float) -> int:
        """Where dropped pages would go: before the page under *y*, or
        after it when *y* is in its lower half."""
        page = self.page_at(y)
        if page < 0:
            return -1
        r = self.page_rect(page)
        if r is not None and y > r.center().y():
            return page + 1
        return page

    def select_pages(self, pages) -> None:
        self.selected = set(pages)
        self._ring.update()

    def set_highlight(self, page: int) -> None:
        """Outline *page* (the slide being edited); -1 for none."""
        if _QTPDF_AVAILABLE and self._view is not None:
            self._highlight = page
            self._ring.update()

    def _apply_desk(self) -> None:
        """kTeX's PDF-panel grey behind the pages (QPdfView paints its
        background with the palette's Dark role); desk.py has the colours."""
        if not _QTPDF_AVAILABLE or getattr(self, "_view", None) is None:
            return
        from PySide6.QtGui import QPalette
        from . import desk
        pal = self._view.palette()
        for role in (QPalette.Dark, QPalette.Window, QPalette.Base):
            pal.setColor(role, desk.pdf_desk_color())
        self._view.setPalette(pal)
        self._view.viewport().setPalette(pal)

    def changeEvent(self, ev) -> None:
        from PySide6.QtCore import QEvent
        if ev.type() == QEvent.PaletteChange:     # light / dark app theme
            self._apply_desk()
        super().changeEvent(ev)

    def visible_pages(self) -> list:
        """(page, rect) for every page that shows in the viewport."""
        if not _QTPDF_AVAILABLE or self._view is None:
            return []
        vp = self._view.viewport().rect()
        out = []
        for i in range(self._doc.pageCount()):
            r = self.page_rect(i)
            if r is not None and r.bottom() + 12 >= vp.top() \
                    and r.top() - 12 <= vp.bottom():
                out.append((i, r))
            elif r is not None and r.top() > vp.bottom():
                break
        return out

    def page_rect(self, page: int):
        """*page*'s rectangle in viewport coordinates, or None."""
        from PySide6.QtCore import QRectF
        if not _QTPDF_AVAILABLE or self._view is None:
            return None
        n = self._doc.pageCount()
        if not 0 <= page < n:
            return None
        tops, scale = self._page_tops()
        size = self._doc.pagePointSize(page)
        w, h = size.width() * scale, size.height() * scale
        vp = self._view.viewport()
        hbar = self._view.horizontalScrollBar()
        x = (max(vp.width(), hbar.maximum() + hbar.pageStep()) - w) / 2 \
            - hbar.value()
        y = tops[page] - self._view.verticalScrollBar().value()
        return QRectF(x, y, w, h)

    def set_slide_frame_style(self, numbers: bool = True,
                              radius: float = 5.0) -> None:
        """kSlide's slides frame: each page's slide number at its left (in
        a margin kept for it), and slightly rounded page corners."""
        self._numbers, self._radius = numbers, radius
        if _QTPDF_AVAILABLE and self._view is not None:
            from PySide6.QtCore import QMargins
            m = self._view.documentMargins()
            # QPdfView centres the pages, so a gutter inside it would be on
            # both sides. The numbers get a strip of their own left of the
            # pages instead (viewport margin), and the pages an even, small
            # margin — no empty space at the right (the user's request).
            gutter = self.NUMBER_GUTTER if numbers else 0
            side = 8 if numbers else m.right()
            self._view.setDocumentMargins(QMargins(side, m.top(), side,
                                                   m.bottom()))
            self._view.setViewportMargins(gutter, 0, 0, 0)
            if numbers and self._gutter is None:
                self._gutter = _Gutter(self._view, self)
                self._view.verticalScrollBar().valueChanged.connect(
                    self._gutter.update)
            if self._gutter is not None:
                self._gutter.setVisible(numbers)
                self._place_gutter()
            self._ring.update()

    NUMBER_GUTTER = 18

    def _place_gutter(self) -> None:
        if self._gutter is not None:
            vp = self._view.viewport().geometry()
            self._gutter.setGeometry(vp.left() - self.NUMBER_GUTTER,
                                     vp.top(), self.NUMBER_GUTTER,
                                     vp.height())
            self._gutter.update()

    def set_page_spacing(self, px: int) -> None:
        if _QTPDF_AVAILABLE and self._view is not None:
            self._view.setPageSpacing(px)

    def eventFilter(self, obj, ev):
        if self._view is not None and obj is self._view.viewport():
            t = ev.type()
            if t == QEvent.Resize:
                self._ring.setGeometry(obj.rect())
                self._place_gutter()
            if t == QEvent.MouseButtonPress and \
                    ev.button() == Qt.LeftButton:
                self._press = ev.position()
                self._press_mods = ev.modifiers()
                self._view.setFocus(Qt.MouseFocusReason)   # arrow keys
                self._drag_pages = None
            elif t == QEvent.MouseMove and self._press is not None \
                    and self.multi_select and ev.buttons() & Qt.LeftButton:
                if self._drag_pages is None and (
                        ev.position() - self._press).manhattanLength() > 10:
                    page = self.page_at(self._press.y())
                    if page >= 0:
                        self._drag_pages = (sorted(self.selected)
                                            if page in self.selected
                                            else [page])
                    if self._drag_pages is not None:
                        self._ghost = self._ghost_images(self._drag_pages)
                        self._start_gaps()
                if self._drag_pages is not None:
                    self._drag_pos = ev.position()
                    self._autoscroll(ev.position().y())
                    self._drop_at = self.drop_index(ev.position().y())
                    self._ring.update()
                    return True
            elif t == QEvent.MouseButtonRelease and self._press is not None:
                moved = (ev.position() - self._press).manhattanLength()
                self._press = None
                if self._drag_pages is not None:
                    pages, at = self._drag_pages, self._drop_at
                    self._drag_pages, self._drop_at = None, -1
                    self._ghost, self._drag_pos = [], None
                    self._stop_gaps()
                    self._ring.update()
                    if at >= 0 and not (pages[0] <= at <= pages[-1] + 1
                                        and pages == list(range(
                                            pages[0], pages[-1] + 1))):
                        self.pagesMoved.emit(pages, at)
                    return True
                if moved < 6:
                    page = self.page_at(ev.position().y())
                    self.click_pos = ev.position()
                    mods = getattr(self, "_press_mods", Qt.NoModifier)
                    if page >= 0 and self.multi_select and mods & (
                            Qt.ControlModifier | Qt.MetaModifier
                            | Qt.ShiftModifier):
                        if mods & Qt.ShiftModifier and self._anchor >= 0:
                            a, b = sorted((self._anchor, page))
                            self.selected = set(range(a, b + 1))
                        else:
                            self.selected ^= {page}
                            self._anchor = page
                        self._ring.update()
                        return True
                    if page >= 0:
                        self.selected = {page}
                        self._anchor = page
                        # The word under the click, for the host to
                        # open that place (Code shows it in the source).
                        try:
                            self.click_place = self.word_at(ev.position())
                        except Exception:
                            self.click_place = (page, "")
                        self.pageClicked.emit(page)
        return super().eventFilter(obj, ev)

    def find_text(self, text: str) -> None:
        """Search for *text* in the PDF, highlight all matches, and jump
        to the first one. Used by 'Show in PDF' cross-tab navigation."""
        if not _QTPDF_AVAILABLE or self._search_model is None:
            return
        self._search_model.setSearchString(text)
        QTimer.singleShot(300, self._jump_to_first_result)

    def show_find_bar(self) -> None:
        """Show the find bar and focus the input field."""
        if not _QTPDF_AVAILABLE:
            return
        self._find_bar.show()
        self._find_field.setFocus()
        self._find_field.selectAll()

    def hide_find_bar(self) -> None:
        if not _QTPDF_AVAILABLE:
            return
        self._find_bar.hide()
        if self._search_model:
            self._search_model.setSearchString("")

    def page_count(self) -> int:
        if not _QTPDF_AVAILABLE:
            return 0
        return self._doc.pageCount()

    # ----- find bar internals -----

    def _on_find_text_changed(self, text: str) -> None:
        if self._search_model is None:
            return
        self._search_model.setSearchString(text)
        if text:
            QTimer.singleShot(300, self._update_find_count)
            QTimer.singleShot(300, self._jump_to_first_result)
        else:
            self._find_count.setText("")

    def _update_find_count(self) -> None:
        if self._search_model is None:
            return
        n = self._search_model.rowCount(QModelIndex())
        idx = self._view.currentSearchResultIndex()
        if n > 0:
            self._find_count.setText(f"{idx + 1} / {n}")
        else:
            self._find_count.setText("No matches")

    def _find_next(self) -> None:
        if self._search_model is None or self._view is None:
            return
        n = self._search_model.rowCount(QModelIndex())
        if n < 1:
            return
        idx = self._view.currentSearchResultIndex()
        new_idx = (idx + 1) % n
        self._view.setCurrentSearchResultIndex(new_idx)
        self._scroll_to_current_result(new_idx)
        self._update_find_count()

    def _find_prev(self) -> None:
        if self._search_model is None or self._view is None:
            return
        n = self._search_model.rowCount(QModelIndex())
        if n < 1:
            return
        idx = self._view.currentSearchResultIndex()
        new_idx = (idx - 1) % n
        self._view.setCurrentSearchResultIndex(new_idx)
        self._scroll_to_current_result(new_idx)
        self._update_find_count()

    def _close_find(self) -> None:
        self._find_bar.hide()
        if self._search_model:
            self._search_model.setSearchString("")
        self._find_count.setText("")

    def _jump_to_first_result(self) -> None:
        if self._search_model is None or self._view is None:
            return
        if self._search_model.rowCount(QModelIndex()) > 0:
            self._view.setCurrentSearchResultIndex(0)
            self._scroll_to_current_result(0)

    def _scroll_to_current_result(self, index: int) -> None:
        """Scroll the viewport so that search result *index* is visible."""
        if self._search_model is None or self._view is None:
            return
        try:
            result = self._search_model.resultAtIndex(index)
            if result is not None:
                self.go_to_page(result.page())
        except (AttributeError, TypeError):
            pass

    def word_at(self, pos) -> tuple[int, str]:
        """The page and the word under viewport point *pos* (-1, "" when
        no page; "" when no word)."""
        page = self.page_at(pos.y())
        rect = self.page_rect(page) if page >= 0 else None
        if rect is None:
            return -1, ""
        size = self._doc.pagePointSize(page)
        if size.width() <= 0:
            return page, ""
        k = rect.width() / size.width()
        pt = QPointF((pos.x() - rect.x()) / k, (pos.y() - rect.y()) / k)
        try:
            text = self._doc.getAllText(page).text()
            # The character whose box holds the point (or is nearest it, a
            # few points off at most): a slide holds little text.
            best, best_d = -1, 6.0
            for i, ch in enumerate(text[:6000]):
                if not ch.strip():
                    continue
                for poly in self._doc.getSelectionAtIndex(page, i, 1).bounds():
                    r = poly.boundingRect()
                    if r.height() <= 0:
                        continue
                    dx = max(r.left() - pt.x(), 0, pt.x() - r.right())
                    dy = max(r.top() - pt.y(), 0, pt.y() - r.bottom())
                    d = (dx * dx + dy * dy) ** 0.5
                    if d < best_d:
                        best, best_d = i, d
                if best_d == 0:
                    break
            if best < 0:
                return page, ""
            from .show_in import word_at
            return page, word_at(text, best)[0]
        except (AttributeError, TypeError, RuntimeError):
            return page, ""

    def find_on_page(self, text: str, page: int) -> None:
        """Show in PDF: go to *page* and mark *text* there (the first match
        on that page; the page alone when it is not found)."""
        self.go_to_page(page)
        if not text or self._search_model is None or self._view is None:
            return
        self._search_model.setSearchString(text)

        def mark():
            n = self._search_model.rowCount(QModelIndex())
            for i in range(n):
                r = self._search_model.resultAtIndex(i)
                if r is not None and r.page() == page:
                    self._view.setCurrentSearchResultIndex(i)
                    loc = r.location()
                    rect = self.page_rect(page)
                    size = self._doc.pagePointSize(page)
                    if rect is not None and size.height() > 0:
                        k = rect.width() / size.width()
                        bar = self._view.verticalScrollBar()
                        y = rect.y() + loc.y() * k
                        if not 0 <= y <= self._view.viewport().height():
                            bar.setValue(bar.value() + int(
                                y - self._view.viewport().height() / 3))
                    return
        QTimer.singleShot(250, mark)

    def _show_context_menu(self, pos) -> None:
        # A frame with no Show in … items still has its page menu.
        if not self._extra_context_actions and self.page_menu_hook is None:
            return
        # What the menu's Show in … acts on: the page and word clicked.
        self.menu_place = self.word_at(pos)
        menu = QMenu(self)
        for label, callback in self._extra_context_actions:
            menu.addAction(label, callback)
        if self.page_menu_hook is not None:
            page = self.page_at(pos.y())
            if page >= 0:
                if menu.actions():
                    menu.addSeparator()
                self.page_menu_hook(menu, page)
        if menu.actions():
            self._exec_menu(menu, self._view.viewport().mapToGlobal(pos))

    def _exec_menu(self, menu, global_pos) -> None:
        menu.exec(global_pos)


class _Gutter(QWidget):
    """The strip left of the pages holding each page's slide number, on
    the desk's grey, level with the page's top."""

    def __init__(self, parent, preview) -> None:
        super().__init__(parent)
        self._preview = preview
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.show()

    def paintEvent(self, _ev) -> None:
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QColor, QPainter
        from . import desk
        p = QPainter(self)
        p.fillRect(self.rect(), desk.pdf_desk_color())
        f = p.font()
        f.setPixelSize(12)
        p.setFont(f)
        p.setPen(QColor("#F2F2F2"))
        pv = self._preview
        for i, pr in pv.visible_pages():
            lab = pv.page_label(i) if pv.page_label else str(i + 1)
            p.drawText(QRectF(0, pr.top() + 2, self.width() - 3, 18),
                       int(Qt.AlignRight | Qt.AlignTop), lab)
        p.end()


class _Ring(QWidget):
    """A see-through layer over the PDF pages: each page's shadow on the
    grey desk (drawn outside the page only) and, round the page of the
    slide being edited, PowerPoint's orange-red outline."""

    def __init__(self, viewport, preview) -> None:
        super().__init__(viewport)
        self._preview = preview
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.setGeometry(viewport.rect())
        self.show()

    @staticmethod
    def _paint_ghost(p, pv) -> None:
        """The dragged pages under the mouse: a little stack, slightly
        see-through, with their count, as PowerPoint shows them."""
        from PySide6.QtCore import QRectF
        from PySide6.QtGui import QColor, QPen
        pos = pv._drag_pos
        p.save()
        p.setOpacity(0.85)
        n = len(pv._ghost)
        for k, img in reversed(list(enumerate(pv._ghost))):
            off = 5 * k
            r = QRectF(pos.x() + 10 + off, pos.y() + 8 + off,
                       img.width(), img.height())
            p.fillRect(r.translated(2, 3), QColor(0, 0, 0, 60))
            p.drawImage(r, img)
            p.setPen(QPen(QColor("#C43E1C"), 1.5))
            p.drawRect(r)
        p.setOpacity(1.0)
        count = len(pv._drag_pages or [])
        if count > 1:
            c = QRectF(pos.x() + 2, pos.y(), 20, 20)
            p.setBrush(QColor("#C43E1C"))
            p.setPen(Qt.NoPen)
            p.drawEllipse(c)
            p.setPen(QColor("white"))
            f = p.font(); f.setPixelSize(11); f.setBold(True); p.setFont(f)
            p.drawText(c, int(Qt.AlignCenter), str(count))
        p.restore()

    def _paint_drag(self, p, pv) -> None:
        """While pages are dragged: the pages drawn here, pushed apart so
        a gap opens where they will land (the dragged ones faded)."""
        from PySide6.QtGui import QColor, QPainter, QPen
        from . import desk
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.fillRect(self.rect(), desk.pdf_desk_color())
        n = pv.page_count()
        vp = self.rect()
        dragged = set(pv._drag_pages or [])
        for i in range(n):
            r = pv.page_rect(i)
            if r is None:
                continue
            r = r.translated(0, pv.page_shift(i))
            if r.bottom() + 20 < vp.top():
                continue
            if r.top() - 20 > vp.bottom():
                break
            desk.paint_pdf_shadow(p, r)
            p.save()
            if i in dragged:
                p.setOpacity(0.35)
            p.drawImage(r, pv.page_image(i, round(r.width()),
                                         round(r.height())))
            p.restore()
        at = pv._drop_at
        if at >= 0 and pv._gaps.get(at, 0) > 6:
            ref = pv.page_rect(min(at, n - 1))
            if ref is not None:
                if at < n:
                    y = ref.top() + pv.page_shift(at) - pv._gaps[at] / 2 \
                        - pv._view.pageSpacing() / 2
                else:
                    y = ref.bottom() + pv.page_shift(n - 1) + \
                        pv._gaps[at] / 2
                g = pv._gaps[at]
                slot = ref.adjusted(0, 0, 0, 0)
                slot.setTop(y - g / 2 + 6)
                slot.setBottom(y + g / 2 - 6)
                p.setPen(QPen(QColor("#C43E1C"), 2, Qt.DashLine))
                p.setBrush(QColor(196, 62, 28, 40))
                p.drawRoundedRect(slot, 6, 6)
        if pv._ghost and pv._drag_pos is not None:
            self._paint_ghost(p, pv)

    def paintEvent(self, _ev) -> None:
        from PySide6.QtGui import QColor, QPainter, QPen
        from . import desk
        if self._preview._gutter is not None:
            self._preview._gutter.update()
        p = QPainter(self)
        if self._preview._drag_pages is not None:
            self._paint_drag(p, self._preview)
            p.end()
            return
        pages = self._preview.visible_pages()
        for _i, pr in pages:
            desk.paint_pdf_shadow(p, pr)
        rad = self._preview._radius
        if rad > 0:
            # Slightly rounded pages: the desk's colour over each corner.
            from PySide6.QtGui import QPainterPath
            p.setRenderHint(QPainter.Antialiasing)
            for _i, pr in pages:
                outer = QPainterPath()
                outer.addRect(pr)
                inner = QPainterPath()
                inner.addRoundedRect(pr, rad, rad)
                p.fillPath(outer.subtracted(inner), desk.pdf_desk_color())
        if False:                       # numbers: drawn by _Gutter
            from PySide6.QtCore import QRectF
            f = p.font()
            f.setPixelSize(12)
            p.setFont(f)
            p.setPen(QColor("#F2F2F2"))
            for i, pr in pages:
                lab = (self._preview.page_label(i)
                       if self._preview.page_label else str(i + 1))
                p.drawText(QRectF(pr.left() - 24, pr.top() + 2, 19, 18),
                           int(Qt.AlignRight | Qt.AlignTop), lab)
        pv = self._preview
        p.setRenderHint(QPainter.Antialiasing)
        if len(pv.selected) > 1:           # the other selected pages
            p.setPen(QPen(QColor("#E8A08C"), 3))
            p.setBrush(Qt.NoBrush)
            for i, pr in pages:
                if i in pv.selected and i != pv._highlight:
                    p.drawRoundedRect(pr.adjusted(-2.5, -2.5, 2.5, 2.5),
                                      pv._radius + 2.5, pv._radius + 2.5)
        if False and pv._drag_pages is not None:
            n = pv.page_count()
            ref = pv.page_rect(min(pv._drop_at, n - 1))
            if ref is not None:
                gap = pv._view.pageSpacing() / 2
                y = ref.top() - gap if pv._drop_at < n else \
                    ref.bottom() + gap
                p.setPen(QPen(QColor("#C43E1C"), 3))
                p.drawLine(QPointF(ref.left(), y), QPointF(ref.right(), y))
        if pv._ghost and pv._drag_pos is not None:
            self._paint_ghost(p, pv)
        page = self._preview._highlight
        r = self._preview.page_rect(page) if page >= 0 else None
        if r is None:
            p.end()
            return
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor("#C43E1C"), 3))
        p.setBrush(Qt.NoBrush)
        rr = max(3.0, self._preview._radius + 2.5)
        p.drawRoundedRect(r.adjusted(-2.5, -2.5, 2.5, 2.5), rr, rr)
        p.end()
