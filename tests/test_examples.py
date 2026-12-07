

def test_every_example_has_a_slide_master(tmp_path):
    from kherveslide import examples
    for name in examples.example_names():
        d = examples.build_example(name, tmp_path / name)
        assert d.master.objects, name
        assert not all(s.hide_master for s in d.slides), name


def test_hide_master_leaves_the_master_off(tmp_path):
    from kherveslide.model import Deck, Slide, SlideShape, deck_to_json, deck_from_json
    from kherveslide.serializer import serialize_deck as serialize
    d = Deck(slides=[Slide(), Slide(hide_master=True)])
    d.master.objects = [SlideShape(shape="rect", x=0, y=0, w=1, h=.1,
                                   fill="#ABCDEF")]
    tex = serialize(d)
    assert tex.count("ABCDEF") == 1
    assert deck_from_json(deck_to_json(d)).slides[1].hide_master
