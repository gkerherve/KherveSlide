"""Every font a box can be set in (kherveslide/fonts.py) and how the
serializer writes it."""
from kherveslide import fonts
from kherveslide.model import Deck, Slide, SlideTable, SlideText
from kherveslide.serializer import serialize_deck


def _deck(*families) -> Deck:
    return Deck(slides=[Slide(title="T", objects=[
        SlideText(text=f"Box {i}", font_family=f)
        for i, f in enumerate(families)])])


def test_default_is_latex_latin_modern_without_fontspec():
    tex = serialize_deck(_deck("", "sf", "rm", "tt"))
    assert "fontspec" not in tex
    assert "\\rmfamily" in tex and "\\ttfamily" in tex
    assert "Latin Modern" in fonts.label("")
    assert "LaTeX" in fonts.label("")


def test_latex_font_loads_its_files_through_fontspec():
    tex = serialize_deck(_deck("TeX Gyre Pagella (Palatino)"))
    assert "\\usepackage[no-math]{fontspec}" in tex
    assert ("\\fontspec{texgyrepagella}[Extension=.otf,"
            "UprightFont=*-regular,BoldFont=*-bold") in tex
    assert fonts.files("TeX Gyre Pagella (Palatino)")[0] \
        == "texgyrepagella-regular.otf"
    assert fonts.is_portable("Fira Sans")


def test_font_without_bold_fakes_it():
    cmd = fonts.latex("Forum")
    assert "AutoFakeBold" in cmd and "AutoFakeSlant" in cmd


def test_system_font_by_name_and_cleaned():
    tex = serialize_deck(_deck("Avenir Next"))
    assert "\\fontspec{Avenir Next}" in tex
    assert fonts.latex("Bad{Name}\\x") == "\\fontspec{BadNamex}"
    assert not fonts.is_portable("Avenir Next")


def test_table_font_family_named():
    deck = Deck(slides=[Slide(objects=[SlideTable(
        rows=[["a", "b"]], font_family="Inter")])])
    tex = serialize_deck(deck)
    assert "\\fontspec{Inter}[Extension=.otf" in tex
    assert "fontspec" in tex.split("\\begin{document}")[0]


def test_every_latex_font_has_a_regular_file_and_a_kind():
    for name, e in fonts.LATEX_FONTS.items():
        assert e[0] in (fonts.SANS, fonts.SERIF, fonts.MONO, fonts.DISPLAY)
        assert fonts.files(name), name
    assert len(fonts.LATEX_FONTS) >= 90


def test_font_box_sets_a_named_font_and_undo_restores(monkeypatch):
    from tests.test_ktex_elements import _window
    w = _window(monkeypatch)
    w.deck.slides[w.current].objects.append(SlideText(text="Hello"))
    w._reload_scene()
    item = w._items[-1]
    w.scene.clearSelection()
    item.setSelected(True)
    box = w.fmt_family
    assert box.current_font() == ""
    assert box.findData("Fira Sans") > 0
    assert box.findData("tt") > 0
    monkeypatch.setattr("kherveslide.latex_fonts.fetch",
                        lambda *a, **k: None)
    box.setCurrentIndex(box.findData("Fira Sans"))
    assert item.obj.font_family == "Fira Sans"
    w._capture_state()
    w.act_undo.trigger()
    obj = w.deck.slides[w.current].objects[-1]
    assert obj.font_family == ""
    # A font this computer lacks still shows.
    box.select("Some Missing Font")
    assert box.current_font() == "Some Missing Font"
