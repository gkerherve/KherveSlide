"""The PowerPoint-style example decks: listed first, designed on the slide
itself (no beamer navigation symbols), and they serialize."""
from kherveslide.examples import EXAMPLES, build_example
from kherveslide.examples_designed import DESIGNED
from kherveslide.serializer import serialize_deck


def test_designed_decks_come_first_and_build(tmp_path):
    names = [n for n, _d, _f in DESIGNED]
    assert [n for n, _d, _f in EXAMPLES[:len(names)]] == names
    assert len(names) >= 6
    for name in names:
        deck = build_example(name, tmp_path)
        assert len(deck.slides) >= 7, name
        assert not deck.nav_symbols, name
        assert "\\begin{frame}" in serialize_deck(deck)
