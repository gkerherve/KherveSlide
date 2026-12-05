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
    # PowerPoint's tabs in PowerPoint's order, KherveTeX's LaTeX tabs
    # (Compile, History) before View, as in KherveTeX.
    assert tabs[:10] == ["Home", "Insert", "Draw", "Design", "Slide Show",
                         "Review", "Compile", "History", "View", "Help"]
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
    assert w.fmt_font.isVisible() and w.type_combo.isVisible()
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
    # the PDF is a narrow strip beside the slide
    a, b = w._main_split.sizes()
    assert b < a / 3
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
