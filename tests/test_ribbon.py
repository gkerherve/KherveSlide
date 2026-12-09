"""The PowerPoint ribbon replaces the toolbars, including the vertical
Insert bar, and can be swapped with the classic layout at run time."""
import os

import pytest

pytest.importorskip("PySide6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QToolButton  # noqa: E402


def _window(monkeypatch):
    QApplication.instance() or QApplication([])
    from kherveslide import window
    monkeypatch.setattr(window, "tectonic_available", lambda: False)
    for name in ("_start_compile", "_start_backdrop",
                 "_maybe_autodownload_packages"):
        monkeypatch.setattr(window.SlideWindow, name, lambda self, *a: None)
    return window.SlideWindow()


def test_ribbon_has_powerpoint_tabs(monkeypatch):
    w = _window(monkeypatch)
    w._apply_toolbar_style("powerpoint")
    tabs = [w._ribbon.tabText(i) for i in range(w._ribbon.count())]
    # PowerPoint's tabs in PowerPoint's order, kTeX's element tabs (Math,
    # Science, Office) after Insert and its LaTeX tabs (Compile, History)
    # before View, as in kTeX.
    assert tabs[:14] == ["File", "Home", "Insert", "Math", "Science", "Office",
                         "Draw", "Design", "Transitions", "Slide Show",
                         "Review", "Compile", "View", "Examples"]
    assert "Help" not in tabs and "History" not in tabs
    home = w._ribbon.tab("Home").groups()
    assert home[:5] == ["Clipboard", "Slides", "Font", "Paragraph",
                        "Drawing"]
    assert "Header & Footer" in "".join(
        b.text().replace("\n", " ").replace("&&", "&")
        for b in w._ribbon.tab("Insert").findChildren(QToolButton))
    assert not any(b.isVisibleTo(w) for b in w._classic_bars)
    assert w.act_style_ribbon.isChecked()
    w.close()


def test_swapping_styles_keeps_shared_widgets_alive(monkeypatch):
    w = _window(monkeypatch)
    w.show()
    w._apply_toolbar_style("classic")
    QApplication.processEvents()
    assert w._ribbon is None
    assert all(b.isVisible() for b in w._classic_bars)
    w._apply_toolbar_style("powerpoint")
    QApplication.processEvents()
    assert w.fmt_font.isVisible() and w.fmt_family.isVisible()
    # The box-type combo lives on the Shape Format tab, not Home.
    assert w.type_combo.parent() is not None
    w._apply_toolbar_style("classic")
    QApplication.processEvents()
    assert w.fmt_font.isVisible()
    w._apply_toolbar_style("powerpoint")     # leave the saved style as is
    w.close()


def test_contextual_picture_tab(monkeypatch):
    w = _window(monkeypatch)
    w._apply_toolbar_style("powerpoint")
    rb = w._ribbon
    names = {rb.tabText(i): i for i in range(rb.count())}
    assert not rb.isTabVisible(names["Picture Format"])
    rb.show_context("picture")
    assert rb.isTabVisible(names["Picture Format"])
    assert not rb.isTabVisible(names["Layout"])
    w.close()


def test_views_live_in_the_ribbon_as_in_kherveteX(monkeypatch):
    # No Visual / Code / Console tab bar above the slide: View > Views.
    w = _window(monkeypatch)
    w.show()
    w._apply_toolbar_style("powerpoint")
    QApplication.processEvents()
    assert not w.left_tabs.tabBar().isVisible()
    assert not w.right_tabs.tabBar().isVisible()     # no lone "PDF" tab
    assert "Views" in w._ribbon.tab("View").groups()
    w.act_page_code.trigger()
    assert w.left_tabs.currentWidget() is w.latex_view
    w.act_page_visual.trigger()
    assert w.left_tabs.currentWidget() is w._wysiwyg_page
    # No PDF strip beside the slide: the slides list is the PDF. The PDF
    # viewer shows only in its own window, and docking back hides it.
    assert not w.right_tabs.isVisible()
    w.act_pdf_detach.trigger()
    assert w.right_tabs.isVisible() and w._pdf_window is not None
    w.act_pdf_detach.trigger()
    assert w._pdf_window is None and not w.right_tabs.isVisible()
    w._apply_toolbar_style("classic")
    QApplication.processEvents()
    assert w.left_tabs.tabBar().isVisible()
    w._apply_toolbar_style("powerpoint")     # leave the saved style as is
    w.close()


def test_header_footer_dialog_round_trip(monkeypatch):
    from kherveslide.header_footer import HeaderFooterDialog
    from kherveslide.model import Deck, Slide
    QApplication.instance() or QApplication([])
    d = Deck(slides=[Slide()], foot_left="\\today", foot_center="Talk",
             page_number="of_total", hf_skip_title=True)
    dlg = HeaderFooterDialog(d)
    assert dlg.values() == {"foot_left": "\\today", "foot_center": "Talk",
                            "page_number": "of_total",
                            "hf_skip_title": True, "header": ""}
    dlg.chk_date.setChecked(False)
    dlg.rb_fixed.setChecked(True)
    dlg.chk_total.setChecked(False)
    v = dlg.values()
    assert v["foot_left"] == "" and v["page_number"] == "number"
    dlg.chk_date.setChecked(True)
    dlg.ed_fixed.setText("Lyon 2026")
    assert dlg.values()["foot_left"] == "Lyon 2026"


def test_footer_and_header_boxes_on_the_slide():
    from kherveslide.canvas import furniture_slot
    assert furniture_slot(0.1, 0.95)[0] == "date"
    assert furniture_slot(0.5, 0.95)[0] == "footer"
    assert furniture_slot(0.8, 0.95)[0] == "number"
    assert furniture_slot(0.5, 0.02)[0] == "header"
    assert furniture_slot(0.5, 0.5) is None


def test_double_click_footer_edits_it_in_place(monkeypatch):
    from PySide6.QtWidgets import QLineEdit
    w = _window(monkeypatch)
    from kherveslide.canvas import furniture_slot
    slot, rect = furniture_slot(0.5, 0.95)
    w.view.furnitureDoubleClicked.emit(slot, rect)
    eds = [p.widget() for p in w.scene.items()
           if hasattr(p, "widget") and isinstance(p.widget(), QLineEdit)]
    assert len(eds) == 1
    eds[0].setText("My talk")
    eds[0].returnPressed.emit()
    assert w.deck.foot_center == "My talk"
    w._undo()
    assert w.deck.foot_center == ""
    w.close()


def test_thumbnails_are_the_compiled_pdf(monkeypatch, tmp_path):
    from PySide6.QtGui import QPageSize, QPainter, QPdfWriter
    w = _window(monkeypatch)
    n = len([s for s in w.deck.slides if not s.hidden])
    pdf = tmp_path / "deck.pdf"
    writer = QPdfWriter(str(pdf))
    writer.setPageSize(QPageSize(QPageSize.A5))
    p = QPainter(writer)
    for i in range(n):
        if i:
            writer.newPage()
        p.drawText(100, 100, f"page {i}")
    p.end()
    assert w.pdf_page_pixmap(0, 120) is None          # no PDF yet
    w._load_thumb_pdf(pdf)
    pm = w.pdf_page_pixmap(0, 120)
    assert pm is not None and pm.width() == 120
    w.deck.slides.append(type(w.deck.slides[0])())   # PDF now out of date
    assert w.pdf_page_pixmap(0, 120) is None
    w.close()


def test_title_bar_and_icon_only_corner(monkeypatch):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QWidget
    w = _window(monkeypatch)
    w._apply_toolbar_style("powerpoint")
    tb = w._title_bar
    assert tb is not None and tb.share.text().startswith("Share")
    tips = {b.toolTip() for b in tb.findChildren(QToolButton)}
    for name in ("Home", "Undo", "Redo", "Comments"):
        assert any(t.startswith(name) for t in tips), name
    corner = w._ribbon.cornerWidget(Qt.TopRightCorner)
    assert corner is not None and corner.objectName() == "RibbonCorner"
    buttons = corner.findChildren(QToolButton)
    # Visual / Code / Console, compile, auto, settings: icons, no labels;
    # kTeX's "? ▾" shows only its small caret beside the icon.
    assert buttons and all(b.toolButtonStyle() == Qt.ToolButtonIconOnly
                           or b.text() == "▾" for b in buttons)
    acts = [b.defaultAction() for b in buttons]
    for a in (w.act_page_visual, w.act_page_code, w.act_page_console,
              w.act_force):
        assert a in acts
    assert isinstance(tb, QWidget)
    w.close()


def test_comments_post_delete_and_undo(monkeypatch):
    w = _window(monkeypatch)
    w._post_comment("Make the title shorter?")
    assert [c.text for c in w.slide.comments] == ["Make the title shorter?"]
    assert w.comments_pane.list.count() == 1
    w._capture_state()
    w._delete_comment(0)
    assert w.slide.comments == []
    assert w.comments_pane.list.count() == 0
    w._capture_state()
    w._undo()
    assert [c.text for c in w.slide.comments] == ["Make the title shorter?"]
    w.close()


def test_autosave_writes_presentation_and_tex(monkeypatch, tmp_path):
    w = _window(monkeypatch)
    w.path = tmp_path / "talk.kslide"
    w._autosave_on = False
    w._autosave()
    assert not w.path.exists()             # off: nothing written
    w._autosave_on = True
    w.deck.foot_center = "Autosaved"
    w._autosave()
    import zipfile
    with zipfile.ZipFile(w.path) as zf:         # a .kslide is a zip
        assert "Autosaved" in zf.read("presentation.json").decode()
        assert "talk.tex" in zf.namelist()
    assert not list(tmp_path.glob("*.tex"))     # one file: the .kslide
    w._autosave_on = False
    w.close()


def test_title_band_merge_follows_the_ribbon(monkeypatch):
    # The band is the window's title bar only with the ribbon; the
    # classic toolbars give the native title bar back. Offscreen there is
    # no native window to touch, so this checks the bookkeeping only.
    w = _window(monkeypatch)
    w.show()
    w._apply_toolbar_style("powerpoint")
    import sys
    if sys.platform in ("darwin", "win32"):
        assert w._title_merge_wanted
        w._apply_toolbar_style("classic")
        assert not w._title_merge_wanted
    w._apply_toolbar_style("powerpoint")
    w.close()


def test_left_frame_is_the_pdf_and_a_click_opens_the_slide(monkeypatch):
    from kherveslide import window
    from kherveslide.welcome import LAYOUT_SIDE, LAYOUT_VISUAL
    w = _window(monkeypatch)
    monkeypatch.setattr(window, "tectonic_available", lambda: True)
    w.apply_layout_mode(LAYOUT_SIDE)
    assert w._nav_stack.currentWidget() is w.pdf_nav
    # No PDF / Slides switch: the frame is just the PDF, and its pages
    # fill the frame's width so widening it shows them bigger.
    assert not hasattr(w, "_set_left_frame")
    assert w.pdf_nav.fit_to_width()
    # Clicking PDF page 2 edits the second shown slide (hidden ones have
    # no page) in the Visual editor.
    from kherveslide.model import Slide
    w.deck.slides[1:1] = [Slide(hidden=True)] if hasattr(Slide(), "hidden") \
        else []
    w._reload_all()
    w.pdf_nav.pageClicked.emit(1)
    assert w.current == w._slide_of_pdf_page(1)
    assert not w.deck.slides[w.current].hidden
    assert w.left_tabs.currentWidget() is w._wysiwyg_page
    # In Code the click opens the place in the source instead, the PDF
    # staying beside it (the user asked: no Show in Code / Visual items).
    w.act_page_code.trigger()
    w.pdf_nav.pageClicked.emit(0)
    assert w.left_tabs.currentWidget() is w.latex_view
    assert w.current == w._slide_of_pdf_page(0)
    assert "Show in Code" not in [t for t, _f in
                                  w.pdf_nav._extra_context_actions]
    # Visual only (no compiles) falls back to the slides list.
    w.apply_layout_mode(LAYOUT_VISUAL)
    assert w._nav_stack.currentWidget() is w.nav
    w.apply_layout_mode(LAYOUT_SIDE)
    w.close()


def test_home_tab_has_powerpoints_buttons(monkeypatch):
    from PySide6.QtWidgets import QToolButton
    w = _window(monkeypatch)
    w._apply_toolbar_style("powerpoint")
    tips = set()
    for b in w._ribbon.tab("Home").findChildren(QToolButton):
        a = b.defaultAction()
        tips.add((a.text() if a is not None else b.text())
                 .replace("\n", " ").replace("&&", "&").replace("▾", "")
                 .strip())
    for name in ("Paste", "Cut", "Copy", "Format Painter", "New Slide",
                 "Layout", "Reset", "Increase Font Size",
                 "Decrease Font Size", "Clear All Formatting", "Bold",
                 "Italic", "Underline", "Strikethrough", "Character Spacing",
                 "Change Case", "Text Highlight Color", "Font Color",
                 "Bullets", "Numbering", "Decrease List Level",
                 "Increase List Level", "Line Spacing", "Columns",
                 "Justify", "Text Direction", "Align Text",
                 "Convert to SmartArt", "Picture", "Shapes", "Text Box",
                 "Arrange", "Quick Styles", "Shape Fill", "Shape Outline"):
        assert name in tips, name
    w.close()


def test_home_formatting_is_undoable(monkeypatch):
    from kherveslide.model import SlideText
    w = _window(monkeypatch)
    box = SlideText(text="hello world", font_pt=20)
    w.slide.objects.append(box)
    w._reload_all()
    w._capture_state()
    item = next(i for i in w._items if i.obj is box)
    w.scene.clearSelection(); item.setSelected(True)
    w._font_step(True)
    assert w._selected_item().obj.font_pt == 24
    w._toggle_box_cmd("uline", "Underline")
    assert w._selected_item().obj.text == "\\uline{hello world}"
    w._set_text_attr("line_spacing", 1.5)
    w._change_case("upper")
    assert w._selected_item().obj.text == "\\uline{HELLO WORLD}"
    w._capture_state()
    w._undo()
    o = w.slide.objects[-1]
    assert (o.text, o.font_pt, o.line_spacing) == ("hello world", 20, 1.0)
    w.close()


def test_recent_files_combo_at_the_left_of_the_status_bar(monkeypatch,
                                                          tmp_path):
    w = _window(monkeypatch)
    saved = w._recent_files()
    try:
        w._set_recent_files([])
        assert w._recent_combo.itemText(0) == "No recent files"
        assert not w._recent_combo.isEnabled()
        talk = tmp_path / "talk.kslide"
        w._add_recent(talk)
        assert w._recent_combo.isEnabled()
        assert w._recent_combo.itemText(0) == "Recent files"
        assert w._recent_combo.itemText(1) == "talk.kslide"
        opened = []
        monkeypatch.setattr(w, "open_path", opened.append)
        w._open_recent_from_combo(1)
        assert opened == [str(talk)]
        assert w._recent_combo.currentIndex() == 0
    finally:
        w._set_recent_files(saved)
        w.close()


def test_status_messages_never_hide_the_recent_combo(monkeypatch):
    w = _window(monkeypatch)
    w.show()
    w.statusBar().showMessage("Compiled", 5000)
    QApplication.processEvents()
    assert w._recent_combo.isVisible()
    assert w.statusBar().currentMessage() == "Compiled"
    w.statusBar().clearMessage()
    assert w.statusBar().currentMessage() == ""
    w.close()


def test_smart_guides_snap_to_page_centre_and_other_boxes(monkeypatch):
    from PySide6.QtCore import QRectF
    from kherveslide.model import SlideText
    w = _window(monkeypatch)
    w.slide.objects = [SlideText(text="a", x=0.1, y=0.1, w=0.2, h=0.1),
                       SlideText(text="b", x=0.6, y=0.6, w=0.2, h=0.1)]
    w._reload_all()
    sc = w.scene
    a = next(i for i in w._items if i.obj.text == "a")
    b = next(i for i in w._items if i.obj.text == "b")
    r = a.scene_rect()
    # Near the page's vertical centre line: the box centres on it.
    near = QRectF(sc.page_w / 2 - r.width() / 2 + 3, r.y(), r.width(),
                  r.height())
    got = sc.smart_rect(near, exclude=a)
    assert abs(got.center().x() - sc.page_w / 2) < 1e-6
    assert any(abs(x1 - sc.page_w / 2) < 1e-6 and x1 == x2
               for x1, _y1, x2, _y2 in sc._guides)
    # Near the other box's left edge: it lines up with it.
    br = b.scene_rect()
    near = QRectF(br.left() + 4, r.y(), r.width(), r.height())
    got = sc.smart_rect(near, exclude=a)
    assert abs(got.left() - br.left()) < 1e-6
    sc.clear_guides()
    assert sc._guides == []
    # Far from everything: left alone.
    far = QRectF(sc.page_w * 0.33, sc.page_h * 0.37, 13, 11)
    assert sc.smart_rect(far, exclude=a) == far
    w.close()


def test_left_frame_folds_from_the_divider_arrow(monkeypatch):
    w = _window(monkeypatch)
    w.show()
    sp = w._wysiwyg_split
    sp.setSizes([300, 900])
    QApplication.processEvents()
    sp.handle(1).button.click()            # ◀ folds the PDF away
    assert sp.folded and sp.sizes()[0] == 0
    assert not w.act_show_nav.isChecked()
    w.act_show_nav.setChecked(True)        # Ctrl+B brings it back
    assert not sp.folded and sp.sizes()[0] >= 160
    w.close()


def test_latex_layout_switch_locks_the_whole_slide(monkeypatch):
    from kherveslide.model import SlideText
    w = _window(monkeypatch)
    w.slide.objects = [SlideText(text="a", role="title"),
                       SlideText(text="b", role="free")]
    w._reload_all()
    assert w.act_latex_layout.isChecked() is False
    w._set_latex_layout(True)
    assert w.slide.free is False and w.act_latex_layout.isChecked()
    assert [o.locked for o in w.slide.objects] == [True, False]
    assert w._items[0]._lock_rect().isEmpty()        # no padlock
    w._set_role([w.slide.objects[1]], "")
    assert w.slide.objects[1].locked
    w.close()


def test_a_group_snaps_as_one_box_to_the_page_centre(monkeypatch):
    from PySide6.QtCore import QPointF
    from kherveslide.model import SlideText
    w = _window(monkeypatch)
    w.slide.objects = [SlideText(text="a", x=0.1, y=0.1, w=0.1, h=0.1, group=1),
                       SlideText(text="b", x=0.25, y=0.3, w=0.1, h=0.1, group=1),
                       SlideText(text="c", x=0.7, y=0.7, w=0.1, h=0.1)]
    w._reload_all()
    sc = w.scene
    a = next(i for i in w._items if i.obj.text == "a")
    b = next(i for i in w._items if i.obj.text == "b")
    for it in (a, b):
        it.setSelected(True)
    union = a.scene_rect().united(b.scene_rect())
    # Drag so the group's centre lands 3 px right of the page centre.
    dx = sc.page_w / 2 - union.center().x() + 3
    got = sc.snap_selection(a, a.pos() + QPointF(dx, 0))
    got_b = sc.snap_selection(b, b.pos() + QPointF(dx, 0))
    assert abs((got.x() - a.pos().x()) - (dx - 3)) < 1e-6
    assert abs((got_b.x() - b.pos().x()) - (dx - 3)) < 1e-6   # same shift
    assert sc._guides


def test_pdf_frame_page_menu_deletes_the_slide_undoably(monkeypatch):
    from PySide6.QtWidgets import QMenu
    from kherveslide.model import Slide
    w = _window(monkeypatch)
    w.deck.slides = [Slide(title="a"), Slide(title="b"), Slide(title="c")]
    w._reload_all()
    w._capture_state() if hasattr(w, "_capture_state") else None
    menu = QMenu()
    w._pdf_page_menu(menu, 1)
    acts = {a.text(): a for a in menu.actions()}
    assert "Delete Slide" in acts
    acts["Delete Slide"].trigger()
    assert [s.title for s in w.deck.slides] == ["a", "c"]
    w.current = 0
    w._delete_current_slide_from_pdf()
    assert [s.title for s in w.deck.slides] == ["c"]


def test_pdf_page_scale_when_every_page_fits(tmp_path):
    import time
    import pymupdf
    from PySide6.QtWidgets import QApplication
    from kherveslide.preview import PdfPreview
    doc = pymupdf.open()
    for _ in range(2):
        doc.new_page(width=400, height=225)
    pdf = tmp_path / "p.pdf"
    doc.save(str(pdf))
    p = PdfPreview()
    p.resize(300, 1200)
    p.show()
    p.set_fit_to_width(True)
    p.show_pdf(pdf)
    for _ in range(20):
        QApplication.processEvents()
        time.sleep(0.02)
    r = p.page_rect(1)
    vp = p._view.viewport().width()
    m = p._view.documentMargins()
    scale = (vp - m.left() - m.right()) / 400
    assert r is not None and abs(r.width() - 400 * scale) < 2
    assert abs(r.top() - (m.top() + 225 * scale + p._view.pageSpacing())) < 3


def test_empty_picture_double_click_and_drop_fit_the_image(monkeypatch,
                                                           tmp_path):
    from PySide6.QtCore import QPointF
    from PySide6.QtGui import QImage
    from PySide6.QtWidgets import QFileDialog
    from kherveslide.model import SlidePicture
    img = tmp_path / "wide.png"
    q = QImage(400, 100, QImage.Format_RGB32)
    q.fill(0xFF0000)
    q.save(str(img))
    w = _window(monkeypatch)
    w.slide.objects = [SlidePicture(x=0.1, y=0.2, w=0.4, h=0.5, path="")]
    w._reload_all()
    monkeypatch.setattr(QFileDialog, "getOpenFileName",
                        staticmethod(lambda *a, **k: (str(img), "")))
    w._on_double_click(w._items[0])
    o = w.slide.objects[0]
    assert o.path == str(img) and abs(o.w - 0.4) < 1e-3 and o.h < 0.5
    # Dropped onto the picture: goes into it (still fitted).
    o.path = ""
    o.x, o.y, o.w, o.h = 0.1, 0.2, 0.4, 0.5
    w._reload_scene()
    it = w._items[0]
    w._on_image_dropped(str(img), it.scene_rect().center())
    assert len(w.slide.objects) == 1 and w.slide.objects[0].path


def test_home_font_reads_and_sets_a_shapes_text(monkeypatch):
    # The user: on an example's shape holding "11" the Font group was
    # greyed out — a shape's own text must be readable and changeable.
    from kherveslide.model import SlideShape
    w = _window(monkeypatch)
    sh = SlideShape(shape="rect", x=0.1, y=0.1, w=0.3, h=0.3, text="11",
                    font_size=40, text_bold=False)
    w.deck.slides[w.current].objects.append(sh)
    w._reload_scene()
    item = next(i for i in w._items if i.obj is sh)
    w.scene.clearSelection()
    item.setSelected(True)
    w._on_selection()
    assert w.fmt_font.isEnabled() and w.fmt_family.isEnabled()
    assert w.act_bold.isEnabled()
    assert w.fmt_font.value() == 40
    w.fmt_font.setValue(54)
    assert sh.font_size == 54
    w.act_bold.setChecked(True)
    w._on_bold()
    assert sh.text_bold
    w._set_align("left")
    assert sh.text_align == "left"


def test_export_as_zip_packs_the_presentation(monkeypatch, tmp_path):
    import zipfile
    w = _window(monkeypatch)
    out = tmp_path / "talk.zip"
    w._export_zip(str(out))
    names = zipfile.ZipFile(out).namelist()
    assert any(n.endswith(".kslide") for n in names)
    assert any(n.endswith(".tex") for n in names)


def test_no_section_button(monkeypatch):
    # The user asked to remove Section (it only made PDF bookmarks).
    from PySide6.QtWidgets import QToolButton
    w = _window(monkeypatch)
    names = {(b.defaultAction().text() if b.defaultAction() else b.text())
             for b in w._ribbon.tab("Home").findChildren(QToolButton)}
    assert not any("Section" in n for n in names)


def test_pdf_slide_menu_and_slide_clipboard(monkeypatch):
    # PowerPoint's slide menu on the PDF frame, and Cut / Copy / Paste of
    # whole slides (all undoable through _reload_all).
    from PySide6.QtWidgets import QMenu
    from kherveslide.model import Slide, SlideText
    w = _window(monkeypatch)
    w.deck.slides[:] = [Slide(objects=[SlideText(text="one")]),
                        Slide(objects=[SlideText(text="two")])]
    w.current = 0
    w._reload_all()
    m = QMenu()
    w._fill_pdf_slide_menu(m, 0)
    items = [a.text() for a in m.actions() if a.text()]
    assert items == ["Cut", "Copy", "Paste", "Select All", "New Slide",
                     "Duplicate Slide", "Delete Slide", "Hide Slide",
                     "Layout", "Reset Slide", "Format Background…",
                     "Slide Show", "New Comment"]
    w._copy_slides()
    w._paste_slides()
    assert [s.objects[0].text for s in w.deck.slides] == ["one", "one", "two"]
    w.current = 2
    w._cut_slides()
    assert [s.objects[0].text for s in w.deck.slides] == ["one", "one"]
    w._paste_slides()
    assert w.deck.slides[-1].objects[0].text == "two"


def test_pdf_frame_right_click_opens_the_page_menu(tmp_path, monkeypatch):
    # The user: no menu at all on the PDF frame. With the Show in … items
    # gone (v260) the frame returned before its page menu: a right-click
    # must still open it.
    import time
    import pymupdf
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QApplication, QMenu
    from kherveslide.preview import PdfPreview
    _app = QApplication.instance() or QApplication([])  # noqa: F841
    doc = pymupdf.open()
    for _ in range(2):
        doc.new_page(width=400, height=225)
    pdf = tmp_path / "p.pdf"
    doc.save(str(pdf))
    p = PdfPreview()
    p.resize(300, 800)
    p.show()
    p.set_fit_to_width(True)
    p.show_pdf(pdf)
    for _ in range(20):
        QApplication.processEvents()
        time.sleep(0.02)
    assert not p._extra_context_actions
    seen = []
    p.page_menu_hook = lambda menu, page: (
        seen.append(page), menu.addAction("Delete Slide"))
    shown = []
    p._exec_menu = lambda menu, _pos: shown.append(
        [x.text() for x in menu.actions()])
    r = p.page_rect(0)
    p._show_context_menu(QPoint(int(r.center().x()), int(r.center().y())))
    assert seen == [0] and shown == [["Delete Slide"]]


def test_pdf_frame_moves_and_deletes_several_slides(monkeypatch):
    # The user: select several PDF pages, drag them, delete them — the
    # presentation (and so its LaTeX) changes; the next compile follows.
    from kherveslide.model import Slide
    w = _window(monkeypatch)
    w.deck.slides[:] = [Slide(title=t) for t in "abcde"]
    w.current = 3
    w._reload_all()
    w._move_slides([3, 4], 1)                 # d, e dragged before b
    assert [s.title for s in w.deck.slides] == list("adebc")
    assert w.pdf_nav.selected == {1, 2} and w.current == 1
    w._delete_current_slide_from_pdf()        # both selected go
    assert [s.title for s in w.deck.slides] == list("abc")
    w._set_hidden([1], True)
    assert w.deck.slides[1].hidden


def test_dragged_pdf_pages_follow_the_mouse(tmp_path):
    # PowerPoint: the dragged slides follow the mouse as a little stack.
    import time
    import pymupdf
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from kherveslide.preview import PdfPreview
    _app = QApplication.instance() or QApplication([])  # noqa: F841
    doc = pymupdf.open()
    for _ in range(4):
        doc.new_page(width=400, height=225)
    pdf = tmp_path / "p.pdf"
    doc.save(str(pdf))
    p = PdfPreview()
    p.multi_select = True
    p.resize(300, 900)
    p.show()
    p.show_pdf(pdf)
    for _ in range(20):
        QApplication.processEvents()
        time.sleep(0.02)
    moved = []
    p.pagesMoved.connect(lambda pages, at: moved.append((pages, at)))
    p.select_pages({1, 2})
    vp = p._view.viewport()
    r1, r3 = p.page_rect(1), p.page_rect(3)
    start = QPoint(int(r1.center().x()), int(r1.center().y()))
    end = QPoint(start.x(), int(r3.bottom() - 5))
    QTest.mousePress(vp, Qt.LeftButton, Qt.NoModifier, start)
    for k in range(1, 6):
        QTest.mouseMove(vp, start + (end - start) * k / 5)
    assert len(p._ghost) == 2 and p._drag_pos is not None
    # A gap opens where they will land: the pages above go up, the
    # pages below go down, eased over a few frames.
    for _ in range(30):
        p._tick_gaps()
    g = p.gap_size()
    assert abs(p._gaps[p._drop_at] - g) < 1
    p._ring.grab()                      # paints the dragged layout
    QTest.mouseRelease(vp, Qt.LeftButton, Qt.NoModifier, end)
    assert moved == [([1, 2], 4)] and not p._ghost and not p._gaps
    assert p.page_shift(0) == 0


def test_pdf_frame_arrow_keys_change_slide(monkeypatch):
    from kherveslide.model import Slide
    w = _window(monkeypatch)
    w.deck.slides[:] = [Slide(title=t) for t in "abcd"]
    w.current = 0
    w._reload_all()
    w._step_slide(1)
    w._step_slide(1)
    assert w.current == 2 and w.pdf_nav.selected == {2}
    w._step_slide(-1)
    assert w.current == 1
    w._step_slide(1, extend=True)
    assert w.current == 2 and w.pdf_nav.selected == {1, 2}
    w._step_slide(10**6)
    assert w.current == 3
    w._step_slide(-10**6)
    assert w.current == 0


def test_slide_master_view_edits_a_layouts_master(monkeypatch):
    from kherveslide import templates
    from kherveslide.model import SlideShape, layout_master
    w = _window(monkeypatch)
    w.set_view_mode(window_mod_master())
    i = w._master_pick.findData("Title + content")
    assert w._master_pick.itemData(0) == "" and i > 0
    w._master_pick.setCurrentIndex(i)
    w._on_master_picked(i)
    lm = layout_master(w.deck, "Title + content")
    assert lm is not None and w.slide.layout == "Title + content"
    # PowerPoint: the layout shows its placeholders (heading, text).
    from kherveslide.model import SlideText
    heads = [o for o in w.slide.objects if isinstance(o, SlideText)]
    assert len(heads) >= 2 and lm.placeholders
    w.slide.objects.append(SlideShape(fill="#C55A11"))
    w._touch_current()
    w._master_hide_main.setChecked(True)
    assert lm.slide.hide_master
    # A new slide of that layout shows the band behind it.
    from kherveslide.model import backdrop_of
    s = templates.new_slide_of_layout(w.deck, "Title + content")
    assert any(getattr(o, "fill", "") == "#C55A11"
               for o in backdrop_of(w.deck, s)[0])


def window_mod_master():
    from kherveslide.window import VIEW_MASTER
    return VIEW_MASTER


def test_slide_master_view_lists_every_layout_on_the_left(monkeypatch):
    w = _window(monkeypatch)
    w.set_view_mode(window_mod_master())
    names = w.master_list.names()
    assert names[0] == "" and "Title + content" in names
    assert w._nav_stack.currentWidget() is w.master_list
    w.master_list.setCurrentRow(names.index("Title + content"))
    assert w._master_target == "Title + content"
    w.set_view_mode("normal")
    assert w._nav_stack.currentWidget() is not w.master_list
    w.close()


def test_layout_master_shows_its_placeholders_on_the_canvas(monkeypatch):
    from kherveslide.model import LayoutMaster, SlideShape, SlideText
    w = _window(monkeypatch)
    ph = SlideText(text="Click to add title")
    logo = SlideShape()
    w.deck.layout_masters = [LayoutMaster(name="Imp", placeholders=[ph])]
    w.deck.layout_masters[0].slide.objects = [logo]
    w.set_view_mode(window_mod_master())
    w._on_master_picked(w._master_pick.findData("Imp"))
    objs = [it.obj for it in w.scene.items() if hasattr(it, "obj")]
    assert ph in objs and logo in objs
    # Something new added there is a graphic; placeholders stay apart.
    extra = SlideShape()
    w.slide.objects.append(extra)
    w._touch_current()
    lm = w.deck.layout_masters[0]
    assert lm.placeholders == [ph] and lm.slide.objects == [logo, extra]
    w.close()


def test_figures_go_to_the_working_folder_not_beside_the_file(
        monkeypatch, tmp_path):
    w = _window(monkeypatch)
    w.path = tmp_path / "talk.kslide"
    d = w._figures_dir()
    assert tmp_path not in d.parents and not (tmp_path / "figures").exists()
    w.close()


def test_deleting_every_slide_keeps_the_masters(monkeypatch):
    # The user's way to keep a PowerPoint file's masters: delete its slides.
    from kherveslide.model import LayoutMaster, Slide, SlideShape
    w = _window(monkeypatch)
    w.deck.slides = [Slide(title="a"), Slide(title="b"), Slide(title="c")]
    w.deck.master.objects = [SlideShape()]
    w.deck.layout_masters = [LayoutMaster(name="Imp")]
    w._reload_all()
    w._all_slides_selected = True
    w._cut_slides()
    assert len(w.deck.slides) == 1 and not w.deck.slides[0].objects
    assert w.deck.slides[0].title == ""
    assert w.deck.master.objects and w.deck.layout_masters
    w._delete_slide_at(0)                       # the last one: still one
    assert len(w.deck.slides) == 1
    w.close()


def test_ribbon_new_slide_menu_follows_the_imported_master(monkeypatch):
    from kherveslide.model import LayoutMaster
    w = _window(monkeypatch)
    m = w._fill_new_slide_menu(__import__("PySide6.QtWidgets", fromlist=[
        "QMenu"]).QMenu(w))
    before = len(m.actions())
    w.deck.layout_masters = [LayoutMaster(name="IC Title"),
                             LayoutMaster(name="IC Content")]
    m.aboutToShow.emit()
    assert len(m.actions()) == 2 < before
    w._add_slide()
    assert w.deck.slides[w.current].layout == "IC Content"
    w.close()


def test_shape_format_sets_an_arrows_weight_dashes_heads_and_colour(
        monkeypatch):
    from kherveslide.model import SlideLine, SlideShape
    w = _window(monkeypatch)
    ln, sh = SlideLine(), SlideShape()
    w.slide.objects += [ln, sh]
    w._reload_scene()
    items = {id(it.obj): it for it in w.scene.items() if hasattr(it, "obj")}
    items[id(ln)].setSelected(True)
    w._outline_set(width_pt=4.5)
    w._outline_set(style="dashed")
    w._outline_set(arrow_start=True, arrow_end=True)
    w._outline_set(head_size=1.5)
    w._set_outline("#C00000")
    assert (ln.width_pt, ln.style, ln.arrow_start, ln.arrow_end,
            ln.head_size, ln.color) == (4.5, "dashed", True, True, 1.5,
                                        "#C00000")
    # The same buttons give a shape its outline.
    w.scene.clearSelection()
    items[id(sh)].setSelected(True)
    w._outline_set(width_pt=3.0, style="dotted")
    assert (sh.border_width, sh.style) == (3.0, "dotted")
    assert sh.border_color
    # The Shape Format tab has the Line group's buttons.
    names = [a.text() for a in w.findChildren(type(w.act_fill))]
    assert {"Weight", "Dashes", "Arrows", "Arrow Size"} <= set(names)
    w.close()


def test_format_painter_copies_a_lines_look_to_lines_and_shapes(monkeypatch):
    from kherveslide.model import SlideLine, SlideShape
    w = _window(monkeypatch)
    src = SlideLine(color="#C00000", width_pt=4.5, style="dashed",
                    arrow_end=True, head_size=1.5)
    dst, sh = SlideLine(x=0.1, y=0.1), SlideShape(x=0.5)
    w.slide.objects += [src, dst, sh]
    w._reload_scene()
    items = {id(it.obj): it for it in w.scene.items() if hasattr(it, "obj")}
    items[id(src)].setSelected(True)
    w.act_painter.setChecked(True)
    w._format_painter()
    w.scene.clearSelection()
    items[id(dst)].setSelected(True)          # the click applies it
    assert (dst.color, dst.width_pt, dst.style, dst.arrow_end,
            dst.head_size) == ("#C00000", 4.5, "dashed", True, 1.5)
    assert (dst.x, dst.y) == (0.1, 0.1)       # stays where it is
    # A line's look onto a shape becomes its outline.
    assert w._paint_format(sh, w._format_of(src))
    assert (sh.border_color, sh.border_width, sh.style) == ("#C00000", 4.5,
                                                            "dashed")
    assert sh.x == 0.5
    w.close()


def test_format_painter_shape_to_shape_takes_the_colours(monkeypatch):
    from kherveslide.model import SlideShape
    w = _window(monkeypatch)
    blue = SlideShape(shape="rect", fill="#4472C4", border_color="#2F528F",
                      border_width=3.0, accent="#FFB000", accent_side="top")
    other = SlideShape(shape="rounded_rect", fill="", x=0.6, w=0.2)
    assert w._paint_format(other, w._format_of(blue))
    assert (other.fill, other.border_color, other.border_width,
            other.accent) == ("#4472C4", "#2F528F", 3.0, "#FFB000")
    assert (other.shape, other.x, other.w) == ("rounded_rect", 0.6, 0.2)
    w.close()


def test_align_distribute_and_nudge_from_the_window(monkeypatch):
    from kherveslide.model import SlideShape
    w = _window(monkeypatch)
    objs = [SlideShape(x=0.1, y=0.1, w=0.1, h=0.1),
            SlideShape(x=0.3, y=0.4, w=0.1, h=0.1),
            SlideShape(x=0.7, y=0.2, w=0.1, h=0.1)]
    w.slide.objects += objs
    w._reload_scene()
    for it in w.scene.items():
        if getattr(it, "obj", None) in objs:
            it.setSelected(True)
    w._align("top")
    assert {o.y for o in objs} == {0.1}
    assert len(w._selected_items()) == 3      # still selected
    w._distribute("h")
    assert objs[1].x == 0.4
    w._nudge(1, 0, False)
    assert objs[0].x == 0.11
    m = w._align_menu()
    labels = [a.text() for a in m.actions()]
    assert "Distribute Horizontally" in labels and "Align to Slide" in labels
    w.close()


def test_ctrl_drag_leaves_a_copy_behind(monkeypatch):
    from kherveslide.model import SlideShape
    w = _window(monkeypatch)
    a = SlideShape(x=0.1, y=0.1, w=0.1, h=0.1, fill="#4472C4", group=3)
    w.slide.objects.append(a)
    n = len(w.slide.objects)
    a.x, a.y = 0.5, 0.4                       # where the drag left it
    w.scene.duplicateDragged.emit([(a, 0.1, 0.1)])
    assert len(w.slide.objects) == n + 1
    c = w.slide.objects[-1]
    assert (a.x, a.y) == (0.1, 0.1) and (c.x, c.y) == (0.5, 0.4)
    assert c.fill == "#4472C4" and c.group not in (0, 3)
    assert [it.obj for it in w._selected_items()] == [c]
    w.close()


def test_shift_line_end_snaps_to_45_degrees():
    from PySide6.QtCore import QPointF
    from kherveslide.canvas import snap_45
    p = snap_45(QPointF(0, 0), QPointF(100, 8))
    assert abs(p.y()) < 1e-6 and p.x() > 99
    p = snap_45(QPointF(0, 0), QPointF(50, 46))
    assert abs(p.x() - p.y()) < 1e-6


def test_size_boxes_show_and_set_centimetres(monkeypatch):
    from kherveslide.canvas import content_cm
    from kherveslide.model import SlidePicture, SlideShape
    w = _window(monkeypatch)
    cw, ch = content_cm(w.deck)
    assert (round(cw, 2), round(ch, 2)) == (16.0, 9.0)
    s = SlideShape(x=0.1, y=0.1, w=0.25, h=0.5)
    w.slide.objects.append(s)
    w._reload_scene()
    for it in w.scene.items():
        if getattr(it, "obj", None) is s:
            it.setSelected(True)
    boxes = dict(w._size_boxes[:2])
    assert boxes["w"].value() == 4.0 and boxes["h"].value() == 4.5
    boxes["w"].setValue(8.0)
    assert s.w == 0.5 and s.h == 0.5
    # A picture with its aspect locked keeps its proportions.
    p = SlidePicture(x=0.5, y=0.1, w=0.2, h=0.4, keep_aspect=True)
    w.slide.objects.append(p)
    w._reload_scene()
    for it in w.scene.items():
        it.setSelected(getattr(it, "obj", None) is p)
    w._set_size_cm("w", 6.4)
    assert (p.w, p.h) == (0.4, 0.8)
    w.close()


def test_guides_show_snap_drag_and_save(monkeypatch):
    from PySide6.QtCore import QPointF
    w = _window(monkeypatch)
    w.act_guides.setChecked(True)
    assert w.deck.guides == [["v", 0.5], ["h", 0.5]]
    sc = w.scene
    assert sc._guide_at(QPointF(sc.page_w / 2 + 2, 50)) == 0
    w._add_guide("v")
    assert len(w.deck.guides) == 3
    # Objects snap to a guide moved off the centre.
    w.deck.guides[0][1] = 0.3
    xs, _ys = sc._guide_targets(None)
    assert any(abs(x - 0.3 * sc.page_w) < 1e-6 for x, _a, _b in xs)
    # Saved with the presentation.
    from kherveslide.model import deck_from_json, deck_to_json
    assert deck_from_json(deck_to_json(w.deck)).guides[0] == ["v", 0.3]
    w.close()


def test_scribble_drawn_with_the_mouse_becomes_a_shape(monkeypatch):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from kherveslide.model import SlideShape
    w = _window(monkeypatch)
    w.resize(1200, 800)
    w.show()
    w.slide.objects.clear()
    w._reload_scene()
    w._start_drawing("scribble")
    vp = w.view.viewport()
    c = vp.rect().center()
    QTest.mousePress(vp, Qt.LeftButton, Qt.NoModifier, c)
    for k in range(1, 20):
        QTest.mouseMove(vp, c + QPoint(8 * k, (k % 4) * 10))
    QTest.mouseRelease(vp, Qt.LeftButton, Qt.NoModifier,
                       c + QPoint(160, 0))
    shapes = [o for o in w.slide.objects if isinstance(o, SlideShape)]
    assert len(shapes) == 1 and shapes[0].shape == "scribble"
    s = shapes[0]
    assert 3 <= len(s.points) <= 40 and s.w > 0.05
    assert all(0 <= u <= 1 and 0 <= v <= 1 for u, v in s.points)
    assert w.view.draw_mode == ""               # one drawing, then done
    w.close()


def test_connector_glued_with_the_mouse_follows_the_shape(monkeypatch):
    from PySide6.QtCore import QPoint, QPointF, Qt
    from PySide6.QtTest import QTest
    from kherveslide.canvas import LineBoxItem
    from kherveslide.model import SlideLine, SlideShape
    w = _window(monkeypatch)
    w.resize(1200, 800)
    w.show()
    a = SlideShape(x=0.1, y=0.3, w=0.2, h=0.2)
    b = SlideShape(x=0.6, y=0.3, w=0.2, h=0.2)
    ln = SlideLine(x=0.35, y=0.6, w=0.15, h=0.0)
    w.slide.objects[:] = [a, b, ln]
    w._reload_scene()
    li = next(i for i in w.scene.items() if isinstance(i, LineBoxItem))
    li.setSelected(True)
    cw, ch, ox, oy = li._content()

    def vpt(fx, fy):
        return w.view.mapFromScene(QPointF(ox + fx * cw, oy + fy * ch))
    vp = w.view.viewport()
    # Drag each end onto a shape's side.
    for (sx, sy), (tx, ty) in (((0.35, 0.6), (0.302, 0.4)),
                               ((0.5, 0.6), (0.598, 0.4))):
        QTest.mousePress(vp, Qt.LeftButton, Qt.NoModifier, vpt(sx, sy))
        for k in range(1, 6):
            f = k / 5
            QTest.mouseMove(vp, vpt(sx + (tx - sx) * f, sy + (ty - sy) * f))
        QTest.mouseRelease(vp, Qt.LeftButton, Qt.NoModifier, vpt(tx, ty))
    assert ln.start_to == [a.uid, "r"] and ln.end_to == [b.uid, "l"]
    assert (ln.x, ln.y) == (0.3, 0.4)
    # Move a shape (as a nudge does): the connector follows.
    for it in w.scene.items():
        it.setSelected(getattr(it, "obj", None) is b)
    w._nudge(0, 1, False)
    assert abs(ln.y + ln.h - 0.41) < 1e-9 and ln.end_to
    w.close()


def test_edit_points_drag_a_corner_and_merge(monkeypatch):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    from kherveslide import freeform
    from kherveslide.canvas import ShapeBoxItem
    from kherveslide.model import SlideShape
    w = _window(monkeypatch)
    w.resize(1200, 800)
    w.show()
    s = SlideShape(shape="rect", x=0.2, y=0.2, w=0.3, h=0.3)
    w.slide.objects[:] = [s]
    w._reload_scene()
    it = next(i for i in w.scene.items() if getattr(i, "obj", None) is s)
    it.setSelected(True)
    w._edit_points()
    it = next(i for i in w.scene.items() if getattr(i, "obj", None) is s)
    assert s.shape == "freeform" and it.editing_points()
    # Drag the bottom-right corner out and down.
    i, c = next((i, c) for i, c in it._point_xy()
                if s.points[i] == [1.0, 1.0])
    vp = w.view.viewport()
    start = w.view.mapFromScene(it.mapToScene(c))
    QTest.mousePress(vp, Qt.LeftButton, Qt.NoModifier, start)
    for k in range(1, 6):
        QTest.mouseMove(vp, start + QPoint(12 * k, 8 * k))
    QTest.mouseRelease(vp, Qt.LeftButton, Qt.NoModifier,
                       start + QPoint(60, 40))
    assert s.w > 0.3 and s.h > 0.3 and (s.x, s.y) == (0.2, 0.2)
    assert all(0 <= u <= 1 and 0 <= v <= 1
               for r in freeform.rings(s.points) for u, v in r)
    it.finish_edit_points()
    # Merge two shapes into one.
    b = SlideShape(shape="ellipse", x=0.4, y=0.4, w=0.2, h=0.2)
    w.slide.objects.append(b)
    w._reload_scene()
    for i2 in w.scene.items():
        i2.setSelected(isinstance(i2, ShapeBoxItem))
    w._merge_shapes("union")
    shapes = [o for o in w.slide.objects if isinstance(o, SlideShape)]
    assert len(shapes) == 1 and shapes[0].shape == "freeform"
    w.close()


def test_ctrl_c_v_in_the_pdf_frame_copy_several_slides(monkeypatch):
    from kherveslide.model import Slide, SlideText
    w = _window(monkeypatch)
    w.deck.slides = [Slide(objects=[SlideText(text=t)]) for t in "abc"]
    w._reload_all()
    w.current = 1
    w.pdf_nav.selected = {0, 1}
    monkeypatch.setattr(w, "_pdf_has_focus", lambda: True)
    w._copy_selected()                     # the Edit menu's Ctrl+C
    w._paste()                             # Ctrl+V: after the current
    texts = [s.objects[0].text for s in w.deck.slides]
    assert texts == ["a", "b", "a", "b", "c"]
    w.close()


def test_grid_spacing_in_cm_is_square(monkeypatch):
    w = _window(monkeypatch)
    w._set_grid_cm(1.0)
    gx, gy = w.scene.grid_step()
    assert gx == gy and w.act_grid.isChecked()
    assert abs(w.scene.page_w / gx - w._page_w_cm()) < 0.01
    w.close()


def test_dropping_a_video_puts_it_on_the_slide(monkeypatch, tmp_path):
    from PySide6.QtCore import QPointF
    from kherveslide import video_player
    from kherveslide.model import SlideVideo
    monkeypatch.setattr(video_player, "first_frame", lambda p, t=0: (None, 0))
    w = _window(monkeypatch)
    w.slide.objects = []
    w._reload_all()
    f = tmp_path / "clip.mp4"
    f.write_bytes(b"x")
    w._on_video_dropped(str(f), QPointF(w.scene.page_w / 2,
                                        w.scene.page_h / 2))
    v = w.slide.objects[-1]
    assert isinstance(v, SlideVideo) and v.path == str(f)
    assert abs((v.x + v.w / 2) - 0.5) < 0.01       # centred on the drop
    g = tmp_path / "other.mov"
    g.write_bytes(b"x")
    w._on_video_dropped(str(g), QPointF(w.scene.page_w / 2,
                                        w.scene.page_h / 2))
    assert len(w.slide.objects) == 1 and w.slide.objects[0].path == str(g)
    w.close()


def test_pdf_frame_stays_in_code_and_console(monkeypatch):
    w = _window(monkeypatch)
    w.show()
    nav = w._nav_panel
    for page in (w.latex_view, w.console, w._wysiwyg_page):
        w.left_tabs.setCurrentWidget(page)
        assert not nav.isHidden() and nav.isVisibleTo(w)
    w.close()
