

def test_fit_rect_keeps_the_image_shape_inside_the_box():
    from kherveslide.model import fit_rect
    ar = 16 / 9
    # A square image in a wide box: full height, centred across.
    x, y, w, h = fit_rect(0.1, 0.2, 0.8, 0.5, 100, 100, ar)
    assert abs(h - 0.5) < 1e-9 and abs(w * ar - h) < 1e-9
    assert abs((x + w / 2) - 0.5) < 1e-9
    # A very wide image: full width, centred down.
    x, y, w, h = fit_rect(0.1, 0.2, 0.4, 0.5, 400, 100, ar)
    assert abs(w - 0.4) < 1e-9 and abs(w * ar / h - 4) < 1e-9
    assert abs((y + h / 2) - 0.45) < 1e-9


def test_shape_text_laid_out_like_a_text_box():
    from kherveslide.model import (Deck, Slide, SlideShape, deck_from_json,
                                   deck_to_json, shape_label)
    from kherveslide.serializer import serialize_deck
    sh = SlideShape(x=0.1, y=0.2, w=0.4, h=0.5, fill="#DDEEFF",
                    text="Revenue up", font_size=20, text_bold=True,
                    text_align="left", text_valign="top",
                    text_rect=[0.1, 0.1, 0.8, 0.3])
    lab = shape_label(sh)
    assert abs(lab.x - 0.14) < 1e-9 and abs(lab.w - 0.32) < 1e-9
    assert lab.bold and lab.align == "left"
    d = Deck(slides=[Slide(objects=[sh])])
    back = deck_from_json(deck_to_json(d)).slides[0].objects[0]
    assert back.text_rect == [0.1, 0.1, 0.8, 0.3] and back.text_bold
    tex = serialize_deck(d)
    assert "Revenue up" in tex and "\\textbf" in tex
    # No text_rect: PowerPoint's centred node, as before.
    sh.text_rect = []
    assert shape_label(sh) is None
    assert "align=center" in serialize_deck(d)


def test_examples_fold_text_into_their_shapes(tmp_path):
    from kherveslide.examples import fold_text_into_shapes
    from kherveslide.model import Deck, Slide, SlideShape, SlideText
    d = Deck(slides=[Slide(objects=[
        SlideShape(x=0.1, y=0.1, w=0.4, h=0.3, fill="#123456"),
        SlideText(x=0.12, y=0.12, w=0.3, h=0.1, text="Card", bold=True,
                  color="#FFFFFF"),
        SlideText(x=0.6, y=0.6, w=0.2, h=0.1, text="Outside")])])
    fold_text_into_shapes(d)
    objs = d.slides[0].objects
    assert len(objs) == 2 and objs[0].text == "Card"
    assert objs[0].text_bold and objs[0].text_color == "#FFFFFF"
