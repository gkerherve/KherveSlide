"""Templates and examples designed on a real slide master."""
from kherveslide import master_designs, templates
from kherveslide.model import deck_from_json, deck_to_json, layout_master
from kherveslide.serializer import serialize_deck


def test_every_design_is_a_template_with_masters():
    names = templates.builtin_names()
    for n in master_designs.template_names():
        assert n in names
        d = templates.instantiate_builtin(n)
        assert d.master.objects
        assert layout_master(d, "Title").slide.hide_master
        assert layout_master(d, "Section divider") is not None
        assert {"Title", "Section divider", "Title + content"} <= {
            s.layout for s in d.slides}
        back = deck_from_json(deck_to_json(d))
        assert len(back.layout_masters) == 2
        assert "\\begin{document}" in serialize_deck(d)


def test_master_examples_keep_their_own_master(tmp_path):
    from kherveslide.examples import build_example, example_categories
    cats = dict(example_categories())
    for name, _d, f in master_designs.EXAMPLES:
        assert name in cats["With slide masters"]
        deck = build_example(name, tmp_path)
        assert deck.master.objects == f(tmp_path).master.objects


def test_master_template_cards_show_the_master():
    """File ▸ New's card of a master template draws its layout
    background and furniture, not white text on white."""
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from kherveslide import templates
    from kherveslide.canvas import render_thumbnail
    name = next(n for n in templates.builtin_names() if "(master)" in n)
    d = templates.instantiate_builtin(name)
    img = render_thumbnail(d.slides[0], d, 160, dpr=1,
                           with_master=True).toImage()
    assert img.pixelColor(5, 5).name().lower() != "#ffffff"
