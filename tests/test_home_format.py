"""Home tab formatting: the new SlideText paragraph settings, slide layout /
section, and the whole-box text helpers (underline, highlight, clear
formatting, change case)."""
from kherveslide import templates
from kherveslide.model import (Deck, Slide, SlideText, deck_from_json,
                               deck_to_json)
from kherveslide.serializer import (change_case, clear_inline_format,
                                    serialize_deck, wrap_text_runs)


def _tex(*objs, **slide_kw):
    d = Deck()
    d.slides = [Slide(objects=list(objs), **slide_kw)]
    return serialize_deck(d)


def test_new_text_fields_round_trip():
    t = SlideText(align="justify", line_spacing=1.5, char_spacing=2.0,
                  valign="middle", columns=2, text_dir="rot90")
    d = Deck(); d.slides = [Slide(objects=[t], layout="Title + content",
                                  section="Intro")]
    back = deck_from_json(deck_to_json(d))
    o = back.slides[0].objects[0]
    assert (o.align, o.line_spacing, o.char_spacing, o.valign, o.columns,
            o.text_dir) == ("justify", 1.5, 2.0, "middle", 2, "rot90")
    assert back.slides[0].layout == "Title + content"
    assert back.slides[0].section == "Intro"


def test_old_files_get_the_defaults():
    d = deck_from_json(deck_to_json(Deck(slides=[Slide(objects=[
        SlideText()])])).replace('"columns": 1,', ""))
    o = d.slides[0].objects[0]
    assert o.columns == 1 and o.line_spacing == 1.0 and o.valign == "top"


def test_justify_drops_the_ragged_command():
    tex = _tex(SlideText(text="Hello", align="justify"))
    assert "Hello" in tex
    block = tex[tex.index("\\begin{textblock}"):tex.index("Hello")]
    assert "\\ragged" not in block and "\\centering" not in block


def test_line_spacing_scales_the_leading():
    tex = _tex(SlideText(text="x", font_pt=20, line_spacing=2.0))
    assert "\\fontsize{20}{48}" in tex


def test_char_spacing_kerns_between_letters():
    tex = _tex(SlideText(text="x", char_spacing=1.5))
    assert "\\XeTeXinterchartoks 0 0 {\\kern1.5pt}" in tex


def test_columns_use_multicol():
    tex = _tex(SlideText(text="a b c", columns=3))
    assert "\\usepackage{multicol}" in tex
    assert "\\begin{multicols}{3}" in tex
    assert "multicol}" not in _tex(SlideText(text="a"))


def test_align_text_and_text_direction():
    mid = _tex(SlideText(text="m", h=0.3, valign="middle"))
    assert "\\parbox[t][0.3\\TPVertModule][c]" in mid
    rot = _tex(SlideText(text="r", w=0.1, h=0.5, text_dir="rot270"))
    assert "\\rotatebox{-90}" in rot and "{0.5\\TPVertModule}" in rot


def test_ulem_only_when_used():
    assert "ulem" in _tex(SlideText(text="\\uline{a}"))
    assert "ulem" in _tex(SlideText(text="\\sout{a}"))
    assert "ulem" not in _tex(SlideText(text="a"))


def test_section_is_written_before_its_frame():
    tex = _tex(SlideText(text="a"), section="Results")
    assert tex.index("\\section{Results}") < tex.index("\\begin{frame}")


def test_layout_name_is_kept_on_the_slide():
    assert templates.instantiate_slide_layout("Title").layout == \
        "Title"
    assert templates.instantiate_slide_layout("nope").layout == "Blank"


def test_wrap_text_runs_keeps_lists():
    src = "Intro\n\\begin{itemize}\n\\item one\n\\end{itemize}"
    out = wrap_text_runs(src, "uline")
    assert out == ("\\uline{Intro}\n\\begin{itemize}\n\\item \\uline{one}\n"
                   "\\end{itemize}")
    hl = wrap_text_runs("a", "colorbox", "[HTML]{FFFF00}")
    assert hl == "\\colorbox[HTML]{FFFF00}{a}"


def test_clear_inline_format():
    src = ("\\textbf{Bold \\textit{both}} \\textcolor[HTML]{FF0000}{red} "
           "\\colorbox[HTML]{FFFF00}{hi} $x^2$")
    assert clear_inline_format(src) == "Bold both red hi $x^2$"


def test_change_case_skips_commands_and_maths():
    src = "hello \\textbf{world}. again $x$"
    assert change_case(src, "upper") == "HELLO \\textbf{WORLD}. AGAIN $x$"
    assert change_case("HELLO there. NEW one", "sentence") == \
        "Hello there. New one"
    assert change_case("hello big world", "title") == "Hello Big World"
    assert change_case("Ab", "toggle") == "aB"


def test_editor_round_trips_underline_strike_and_highlight():
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from PySide6.QtGui import QTextDocument
    from kherveslide.canvas import document_to_latex, latex_to_html
    for src in ("\\uline{a} b \\sout{c}",
                "x \\colorbox[HTML]{FFFF00}{hi} y"):
        doc = QTextDocument()
        doc.setHtml(latex_to_html(src))
        assert document_to_latex(doc) == src
