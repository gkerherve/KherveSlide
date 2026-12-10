"""kTeX's elements in kSlide: kTeX's own code (ktex/elements.js) run in
QJSEngine, its ribbons, the element editor, and inserting / editing an
element on a slide."""
from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

from kherveslide import ktex_elements as K


def _app():
    return QApplication.instance() or QApplication([])


def test_every_ktex_element_writes_latex():
    _app()
    kinds = K.kinds()
    assert len(kinds) >= 120
    for k in ("timeline", "checklist", "gantt", "chart", "venn", "crystal",
              "molecule3d", "mindmap", "orgchart", "swot", "invoice",
              "circuit", "function", "stats"):
        assert k in kinds
    for k in kinds:
        assert K.latex(k, K.defaults(k)).strip(), k
    assert K.name("crystal") and K.name("timeline") == "Timeline"


def test_preamble_and_figure_document():
    _app()
    pkgs, _defs = K.preamble("circuit", K.defaults("circuit"))
    assert any("circuitikz" in p for p in pkgs)
    doc = K.figure_doc("timeline", K.defaults("timeline"), 10)
    assert r"\begin{minipage}[t]{10.00cm}" in doc
    assert "geometry" in doc and r"\sfdefault" in doc
    # preview's tightpage loses TikZ's ball shading: never used.
    assert "preview" not in doc
    assert "[european,cuteinductors]{circuitikz}" in K.figure_doc(
        "circuit", K.defaults("circuit"), 10)
    side = K.figure_doc("sidebar", K.defaults("sidebar"), 10)
    assert "wrapfigure" not in side and "wrapfig}" not in side


def test_commands_map_to_elements():
    _app()
    assert K.command_kind("ins_timeline") == ("timeline", {})
    assert K.command_kind("sci_venn") == ("venn", {})
    assert K.command_kind("of_crystal") == ("crystal", {})
    assert K.command_kind("of_tree_family")[0] == "tree"
    # Word features and whole printed pages have no element.
    for cid in ("toc", "pagebreak", "citation", "of_cards", "of_envelope",
                "of_labels", "of_tickets", "of_mailmerge"):
        assert K.command_kind(cid) is None, cid
    kind, data = K.initial_data("of_tree_family")
    assert kind == "tree" and data["style"] == "family"


def test_sidecar_round_trip(tmp_path):
    pdf = tmp_path / "timeline_001.pdf"
    K.write_sidecar(pdf, "timeline", {"layout": "vertical"}, 11.5)
    assert K.sidecar_for(pdf).name == "timeline_001.ktex.json"
    assert K.read_sidecar(pdf) == ("timeline", {"layout": "vertical"}, 11.5)
    assert K.read_sidecar(tmp_path / "other.pdf") is None


def test_crop_pdf_trims_to_the_drawing(tmp_path):
    import pymupdf
    pdf = tmp_path / "f.pdf"
    doc = pymupdf.open()
    page = doc.new_page(width=600, height=2000)
    page.draw_rect(pymupdf.Rect(100, 50, 300, 150), color=(0, 0, 1),
                   fill=(0, 0, 1))
    doc.save(str(pdf))
    doc.close()
    assert K.crop_pdf(pdf, margin_pt=0)
    doc = pymupdf.open(str(pdf))
    r = doc[0].rect
    assert abs(r.width - 200) < 1.5 and abs(r.height - 100) < 1.5
    doc.close()


def test_ribbon_icons_are_ktex_icons():
    _app()
    cmds = K.ribbon()["commands"]
    assert len(cmds) > 150
    for cid, c in cmds.items():
        if c.get("icon"):
            assert K.icon_svg(c["icon"], c.get("iconArg")).startswith(
                "<svg"), cid
    ic = K.qicon("element", "sci_venn")
    assert ic is not None and not ic.isNull()
    # Dark theme: kTeX's dark CSS colours.
    assert "#7aa7e8" in K.icon_svg("element", "timeline", dark=True)


def test_editor_gives_back_every_elements_settings():
    """Opening and closing the editor changes nothing, for every kind."""
    _app()
    from kherveslide.element_editor import ElementDialog
    for k in K.kinds():
        d = K.defaults(k)
        dlg = ElementDialog(None, k, d, 12, preview=False)
        assert dlg.data() == d, k
        dlg.deleteLater()


def test_editor_fields_follow_ktex_types():
    _app()
    from kherveslide.element_editor import (
        ElementDialog, _Choice, _Colour, _Table)
    dlg = ElementDialog(None, "timeline", K.defaults("timeline"), 12,
                        preview=False)
    f = dlg.form._fields
    assert isinstance(f["layout"], _Choice)       # 'vertical' | 'horizontal'
    assert isinstance(f["color"], _Colour)
    assert isinstance(f["events"], _Table)
    f["layout"].w.setCurrentIndex(f["layout"].w.findData("horizontal"))
    f["events"]._add_row(None)
    data = dlg.data()
    assert data["layout"] == "horizontal" and len(data["events"]) == 4
    assert "horizontal" in K.latex("timeline", data) or \
        K.latex("timeline", data) != K.latex("timeline",
                                             K.defaults("timeline"))


def _window(monkeypatch):
    _app()
    from kherveslide import window
    monkeypatch.setattr(window, "tectonic_available", lambda: False)
    for name in ("_start_compile", "_start_backdrop",
                 "_maybe_autodownload_packages"):
        monkeypatch.setattr(window.SlideWindow, name, lambda self, *a: None)
    return window.SlideWindow()


def test_window_has_ktex_tabs_and_groups(monkeypatch):
    w = _window(monkeypatch)
    rb = w._ribbon
    assert rb.tab("Math").groups() == ["Equations", "Theorems",
                                       "Graphs & Data"]
    assert rb.tab("Science").groups() == ["Chemistry", "Physics & Data",
                                          "Fields"]
    assert rb.tab("Office").groups() == ["Letters", "Meetings", "Forms",
                                         "Plan", "Teaching", "Safety & Lab",
                                         "Finance"]
    ins = rb.tab("Insert").groups()
    for g in ("Boxes", "Illustrations", "Elements"):
        assert g in ins
    acts = w._ktex.actions
    for cid in ("ins_checklist", "ill_diagrams", "ill_charts", "sci_venn",
                "of_crystal", "of_molecule3d", "of_plan", "of_finance",
                "sm_chemeng"):
        assert cid in acts, cid
    # The Chemistry group uses kSlide's own reaction / structure editors.
    from PySide6.QtWidgets import QToolButton
    sci = [b.defaultAction() for b in rb.tab("Science").findChildren(
        QToolButton)]
    assert w.act_chemistry in sci and w.act_chemfig in sci
    w.close()


def _fake_compile(tex, out):
    import pymupdf
    doc = pymupdf.open()
    page = doc.new_page(width=800, height=1600)
    page.draw_rect(pymupdf.Rect(40, 40, 380, 210), color=(0, 0, 0),
                   fill=(0.2, 0.4, 0.8))
    doc.save(str(out))
    doc.close()
    return True, ""


def test_insert_and_edit_an_element(monkeypatch, tmp_path):
    w = _window(monkeypatch)
    from kherveslide import element_editor
    from kherveslide.model import SlidePicture
    monkeypatch.setattr(w, "_compile_figure", _fake_compile)
    monkeypatch.setattr(w, "_figures_dir", lambda: tmp_path)
    monkeypatch.setattr(element_editor.ElementDialog, "exec",
                        lambda self: True)
    before = len(w.slide.objects)
    w._ktex.actions["ins_timeline"].trigger()
    assert len(w.slide.objects) == before + 1
    obj = w.slide.objects[-1]
    assert isinstance(obj, SlidePicture)
    pdf = Path(obj.path)
    assert pdf.name == "timeline_001.pdf" and pdf.exists()
    kind, data, width = K.read_sidecar(pdf)
    assert kind == "timeline" and width > 0
    # The new element took the presentation's colour.
    assert data["color"] == w._theme_primary().lstrip("#").upper()
    # Cropped: 340 x 170 pt of drawing → a 2:1 box on the page.
    assert 0 < obj.w < 0.9 and obj.h > 0
    # Double-click reopens kTeX's editor, which rewrites the same file.
    item = next(i for i in w._items if getattr(i, "obj", None) is obj)
    seen = {}
    real = element_editor.ElementDialog.data

    def changed(self):
        d = real(self)
        d["layout"] = "horizontal"
        seen["kind"] = self.kind
        return d
    monkeypatch.setattr(element_editor.ElementDialog, "data", changed)
    w._on_double_click(item)
    assert seen["kind"] == "timeline"
    # A new file each change (so undo brings the old drawing back).
    new = Path(w.slide.objects[-1].path)
    assert new != pdf and K.read_sidecar(new)[1]["layout"] == "horizontal"
    assert K.read_sidecar(pdf)[1].get("layout") != "horizontal"
    assert len(w.slide.objects) == before + 1
    w.close()


@pytest.mark.parametrize("cid", ["sci_venn", "of_crystal", "of_mindmap"])
def test_insert_from_menus_and_tabs(monkeypatch, tmp_path, cid):
    w = _window(monkeypatch)
    from kherveslide import element_editor
    monkeypatch.setattr(w, "_compile_figure", _fake_compile)
    monkeypatch.setattr(w, "_figures_dir", lambda: tmp_path)
    monkeypatch.setattr(element_editor.ElementDialog, "exec",
                        lambda self: True)
    w._ktex.action(cid).trigger()
    assert K.read_sidecar(Path(w.slide.objects[-1].path))[0] == \
        K.command_kind(cid)[0]
    w.close()


def _insert(monkeypatch, tmp_path, cid):
    w = _window(monkeypatch)
    from kherveslide import element_editor
    monkeypatch.setattr(w, "_compile_figure", _fake_compile)
    monkeypatch.setattr(w, "_figures_dir", lambda: tmp_path)
    monkeypatch.setattr(element_editor.ElementDialog, "exec",
                        lambda self: True)
    w._ktex.action(cid).trigger()
    return w


def test_selected_element_shows_its_own_tab(monkeypatch, tmp_path):
    w = _insert(monkeypatch, tmp_path, "ins_chart")
    rb = w._ribbon
    tab = w._element_tab.tab
    # kTeX's tab for it, brought to the front, as kTeX does.
    assert rb.currentWidget() is tab and rb.isTabVisible(rb.indexOf(tab))
    assert rb.tabText(rb.indexOf(tab)) == "Chart Design"
    assert tab.groups() == ["Data", "Title", "Type", "Size", "Style", "Axes",
                            "Arrange", "Chart"]
    checks = {a.text(): a.isChecked() for a, _op in w._element_tab._checks}
    assert checks["Columns"] and not checks["Pie"] and checks["Medium"]
    # kTeX v730: the value axis starts at 0 unless switched off.
    assert checks["Start at 0"]
    # Another kind: the same tab, rebuilt and renamed.
    w._ktex.action("ins_checklist").trigger()
    assert rb.tabText(rb.indexOf(tab)) == "Checklist"
    assert "Layout" in tab.groups()
    # Nothing selected: the tab goes.
    w.scene.clearSelection()
    assert not rb.isTabVisible(rb.indexOf(tab))
    w.close()


def test_element_tab_options_change_the_element(monkeypatch, tmp_path):
    w = _insert(monkeypatch, tmp_path, "ins_chart")
    et = w._element_tab
    first = w.slide.objects[-1].path
    w._capture_state()
    pie = next(a for a, op in et._checks if op.get("value") == "pie")
    pie.trigger()
    obj = w.slide.objects[-1]
    assert K.read_sidecar(Path(obj.path))[1]["type"] == "pie"
    assert pie.isChecked() and obj.path != first
    assert w._selected_item().obj is obj          # still selected
    w._capture_state()
    legend = next(a for a, op in et._checks if op.get("field") == "legend")
    was = K.read_sidecar(Path(obj.path))[1]["legend"]
    legend.trigger()
    assert K.read_sidecar(Path(w.slide.objects[-1].path))[1]["legend"] \
        is (not was)
    # Undo brings the column chart back.
    w._capture_state()
    w._undo()
    w._undo()
    assert w.slide.objects[-1].path == first
    w.close()


def test_option_operations():
    from kherveslide.ktex_ribbon import ElementTab
    d = {"pictograms": ["flame"], "items": [{"done": False}], "axes": None}
    ElementTab.apply_op(d, {"op": "list", "field": "pictograms",
                            "value": "skull"})
    ElementTab.apply_op(d, {"op": "list", "field": "pictograms",
                            "value": "flame"})
    assert d["pictograms"] == ["skull"]
    ElementTab.apply_op(d, {"op": "each", "field": "items", "sub": "done",
                            "value": True})
    assert d["items"] == [{"done": True}]
    d2 = {}
    ElementTab.apply_op(d2, {"op": "toggle", "field": "axes",
                             "default": True})
    assert d2["axes"] is False
    ElementTab.apply_op(d2, {"op": "set", "field": "process", "value": "x",
                             "also": {"labels": ["a", "b"]}})
    assert d2["process"] == "x" and d2["labels"] == ["a", "b"]


def test_every_element_tab_option_is_a_real_setting():
    """Each option kTeX's tabs offer names a setting the element has."""
    _app()
    data = K.ribbon()
    for cid, op in data["options"].items():
        kind = op["kind"]
        fields = K.schema()[kind]["fields"]
        assert op["field"] in fields, (cid, op)
    kinds = {t["context"] for t in data["context"]}
    assert {"timeline", "chart", "checklist", "crystal", "invoice"} <= kinds


def test_editor_offers_ktex_optional_settings():
    """Settings kTeX leaves optional (a chart without a title, a crystal's
    Miller plane) still get a row; left empty they are left out."""
    _app()
    from kherveslide.element_editor import ElementDialog
    chart = dict(K.defaults("chart"))
    chart.pop("title")
    dlg = ElementDialog(None, "chart", chart, 12, preview=False)
    assert "title" in dlg.form._fields
    assert dlg.data() == chart
    dlg.form._fields["title"].w.setText("Yield")
    assert dlg.data()["title"] == "Yield"
    dlg = ElementDialog(None, "crystal", K.defaults("crystal"), 12,
                        preview=False)
    assert {"cif", "miller", "mono"} <= set(dlg.form._fields)


def test_file_tab_opens_the_backstage(monkeypatch):
    """PowerPoint's File tab, left of Home: the backstage, every page."""
    w = _window(monkeypatch)
    rb = w._ribbon
    assert rb.tab_names()[:2] == ["File", "Home"]
    assert rb.tabText(rb.currentIndex()) == "Home"
    rb.setCurrentIndex(0)
    bs = w._backstage
    assert bs.isVisibleTo(w) and rb.tabText(rb.currentIndex()) == "Home"
    for page in ("Home", "New", "Open", "Info", "Share", "Export"):
        bs.show_page(page)
        assert bs.pages[page].layout().count() > 1, page
    bs.close_view()
    assert not bs.isVisibleTo(w)


def test_chart_title_from_its_tab(monkeypatch, tmp_path):
    """Chart Design has PowerPoint's Chart Title…: the title is in the
    compiled picture, so it is set from the tab (and undone)."""
    w = _window(monkeypatch)
    from PySide6.QtWidgets import QInputDialog
    from kherveslide import element_editor
    monkeypatch.setattr(w, "_compile_figure", _fake_compile)
    monkeypatch.setattr(w, "_figures_dir", lambda: tmp_path)
    monkeypatch.setattr(element_editor.ElementDialog, "exec",
                        lambda self: True)
    w._ktex.actions["ins_chart"].trigger()
    obj = w.slide.objects[-1]
    old = Path(obj.path)
    item = next(i for i in w._items if getattr(i, "obj", None) is obj)
    w.scene.clearSelection()
    item.setSelected(True)
    tab = w._element_tab
    assert tab.kind == "chart"
    titles = [a for a in tab.tab.findChildren(type(w.act_undo))
              if a.objectName() == "ktex_title"]
    assert titles and titles[0].text() == "Chart Title…"
    monkeypatch.setattr(QInputDialog, "getText",
                        staticmethod(lambda *a, **k: ("Sales 2026", True)))
    titles[0].trigger()
    new = Path(w.slide.objects[-1].path)
    assert K.read_sidecar(new)[1]["title"] == "Sales 2026"
    assert new != old          # a new drawing, so undo restores the old
    assert K.read_sidecar(old)[1]["title"] != "Sales 2026"
    w.close()


def test_checklist_hits_find_each_items_tick_and_words(tmp_path):
    import pymupdf
    pdf = tmp_path / "checklist_001.pdf"
    doc = pymupdf.open()
    page = doc.new_page(width=200, height=100)
    page.insert_text((10, 20), "Tasks", fontsize=10)
    page.insert_text((30, 45), "Write abstract", fontsize=10)
    page.insert_text((30, 70), "Draw figures", fontsize=10)
    doc.save(str(pdf))
    doc.close()
    data = {"items": [{"text": "Write abstract", "done": True},
                      {"text": "Draw figures", "done": False}]}
    hits = K.checklist_hits(pdf, data)
    assert [h["i"] for h in hits] == [0, 1]
    for h in hits:
        bx0, by0, bx1, by1 = h["box"]
        tx0, ty0, tx1, ty1 = h["text"]
        assert bx1 <= tx0 and tx1 > tx0       # the tick left of the words
        assert 0 <= by0 < by1 <= 1
    assert hits[0]["text"][1] < hits[1]["text"][1]
