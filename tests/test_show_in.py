"""Show in Visual / Code / PDF (kherveslide/show_in.py), as kTeX v728."""
from kherveslide import show_in as S
from kherveslide.model import Deck, Slide, SlideTable, SlideText
from kherveslide.serializer import serialize_deck


def _deck():
    return Deck(slides=[
        Slide(title="Intro", objects=[
            SlideText(text="the cat and the dog\nthe end", y=0.3),
            SlideText(text="Second box", y=0.7)]),
        Slide(title="Hidden", hidden=True,
              objects=[SlideText(text="secret")]),
        Slide(title="Data", objects=[
            SlideText(text="\\begin{itemize}\n\\item alpha\n\\item beta\n"
                           "\\end{itemize}"),
            SlideTable(rows=[["Name", "Value"], ["pH", "7"]])]),
    ])


def test_slides_in_the_source():
    deck = _deck()
    tex = serialize_deck(deck)
    spans = S.slide_spans(tex)
    assert set(spans) == {0, 2}            # the hidden slide has no source
    a, b = spans[2]
    assert "Data" in tex[a:b] and "Intro" not in tex[a:b]
    assert S.pdf_page(deck, 2) == 1 and S.pdf_page(deck, 1) is None
    assert S.slide_of_page(deck, 1) == 2


def test_code_to_visual_lands_on_the_nth_word():
    deck = _deck()
    tex = serialize_deck(deck)
    box = tex.find("the cat and the dog")
    pos = box + len("the cat and th")      # inside the second "the"
    p = S.place_in_source(tex, deck, pos)
    assert (p.slide, p.obj, p.word, p.nth) == (0, 0, "the", 1)
    obj = deck.slides[0].objects[0]
    assert S.nth_in_box(obj, p.word, p.nth) == len("the cat and ")
    # the third "the" is on the box's second line
    pos = tex.find("the end", box)
    p = S.place_in_source(tex, deck, pos + 1)
    assert (p.obj, p.word, p.nth) == (0, "the", 2)


def test_visual_to_code_selects_the_word_or_the_box():
    deck = _deck()
    tex = serialize_deck(deck)
    a, b = S.source_range(tex, deck, S.Place(0, 0, "the", 1))
    assert tex[a:b] == "the" and tex[a - 8:b] == "cat and the"
    a, b = S.source_range(tex, deck, S.Place(0, 1))
    assert tex[a:b] == "Second box"
    a, b = S.source_range(tex, deck, S.Place(2, 0, "beta", 0))
    assert tex[a:b] == "beta"
    a, b = S.source_range(tex, deck, S.Place(2, 1))
    assert "pH" in tex[a:b]
    a, b = S.source_range(tex, deck, S.Place(2, None))
    assert tex[a:b] == "Data"


def test_pdf_word_to_box():
    deck = _deck()
    p = S.place_of_word(deck, 2, "Value")
    assert (p.obj, p.word) == (1, "Value")
    assert S.place_of_word(deck, 0, "nothing").obj is None
    assert S.pdf_words(deck, S.Place(0, 1)) == "Second box"
    assert S.pdf_words(deck, S.Place(0, 0, "dog")) == "dog"
    assert S.word_in_box(deck.slides[0].objects[0], 13) == ("the", 1)
