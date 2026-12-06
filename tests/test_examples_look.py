"""Every example presentation has PowerPoint's look: the Light / Dark
slide theme and no beamer navigation icons in the corner."""
from kherveslide.examples import EXAMPLES, build_example
from kherveslide.serializer import serialize_deck


def test_examples_have_the_powerpoint_look(tmp_path):
    for name, _desc, _f in EXAMPLES:
        deck = build_example(name, tmp_path)
        assert deck.theme in ("Light", "Dark"), name
        assert deck.nav_symbols is False, name
        assert "\\setbeamertemplate{navigation symbols}{}" in \
            serialize_deck(deck), name
