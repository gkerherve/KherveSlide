"""kTeX's top-right corner in kSlide (corner.py): on the title bar, Send
feedback, the coffee mug, the mode pill and the round Search tools button;
Help ▾ and Settings on the tab row."""
from PySide6.QtWidgets import QApplication, QToolButton

from kherveslide import corner


def _window(monkeypatch):
    QApplication.instance() or QApplication([])
    from kherveslide import window
    monkeypatch.setattr(window, "tectonic_available", lambda: False)
    for name in ("_start_compile", "_start_backdrop",
                 "_maybe_autodownload_packages"):
        monkeypatch.setattr(window.SlideWindow, name, lambda self, *a: None)
    return window.SlideWindow()


def test_search_tools_ranks_names_and_shows_where():
    tools = [{"label": "Text Box", "where": "Home ▸ Drawing"},
             {"label": "Picture", "where": "Insert ▸ Images"},
             {"label": "New Slide", "where": "Home ▸ Slides"}]
    hits = corner.search_tools(tools, "text")
    assert hits[0]["label"] == "Text Box"
    assert [h["label"] for h in corner.search_tools(tools, "slides")] == \
        ["New Slide"]                       # found by its place
    assert corner.search_tools(tools, "   ") == []


def test_ribbon_tools_lists_buttons_with_their_tab_and_group(monkeypatch):
    w = _window(monkeypatch)
    tools = corner.ribbon_tools(w._ribbon)
    labels = {(t["label"], t["where"]) for t in tools}
    assert ("Picture", "Home ▸ Drawing") in labels
    assert ("No Fill", "Home ▸ Drawing ▸ Shape Fill") in labels  # menu item
    assert not any(t["where"].startswith("File") for t in tools)
    w.close()


def test_strip_and_corner_are_kteXs(monkeypatch):
    w = _window(monkeypatch)
    tb = w._title_bar
    # All on the title bar: no strip between it and the ribbon.
    assert tb.feedback.text() == "Send feedback"
    assert tb.coffee.toolTip().startswith("Buy me a coffee")
    assert tb.search.toolTip().startswith("Search tools")
    tb._open_search()
    assert tb._search_popup.search.placeholderText() == "Search tools"
    tb._search_popup.search.setText("picture")
    tb._search_popup.search._refresh()
    assert tb._search_popup.search._hits[0]["label"] == "Picture"
    tb._search_popup.hide()
    assert not hasattr(w, "_top_strip")
    assert tb.mode.text() == "Editing ▾"
    tips = [b.toolTip() for b in w._ribbon.cornerWidget(
        __import__("PySide6.QtCore").QtCore.Qt.TopRightCorner)
        .findChildren(QToolButton)]
    assert any(t.startswith("Help:") for t in tips)
    assert any(t.startswith("Settings:") for t in tips)
    from kherveslide.prefs import PreferencesDialog
    d = PreferencesDialog(w)
    for key, *_r in d.panes:
        d.open_pane(key)                    # every pane builds
    d._filter("spelling")
    assert d._icons["proofing"].isEnabled()
    assert not d._icons["save"].isEnabled()
    d.close()
    w.close()


def test_viewing_and_reviewing_lock_the_slides(monkeypatch):
    w = _window(monkeypatch)
    before = len(w._history) if hasattr(w, "_history") else None
    w._title_bar.mode.set_mode("viewing")
    assert not w.view.isInteractive()
    home = w._ribbon.tab("Home")
    assert not home.isEnabled()
    assert w._ribbon.tab("View").isEnabled()
    w._title_bar.mode.set_mode("reviewing")
    assert w._ribbon.tab("Review").isEnabled()
    assert not home.isEnabled()
    w._title_bar.mode.set_mode("editing")
    assert w.view.isInteractive() and home.isEnabled()
    if before is not None:                  # a view setting: no undo step
        assert len(w._history) == before
    w.close()
