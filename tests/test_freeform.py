"""Edit Points and Merge Shapes' points (freeform.py)."""
import pytest

from kherveslide import freeform
from kherveslide.model import Deck, Slide, SlideShape


def test_bake_a_rectangle_keeps_its_place():
    s = SlideShape(shape="rect", x=0.1, y=0.2, w=0.3, h=0.4)
    freeform.bake(s)
    assert s.shape == "freeform" and len(s.points) == 4
    assert (s.x, s.y, s.w, s.h) == (0.1, 0.2, 0.3, 0.4)


def test_bake_writes_the_flip_and_turn_into_the_points():
    s = SlideShape(shape="right_triangle", x=0.4, y=0.4, w=0.1, h=0.1,
                   flip_h=True, rotation=90)
    freeform.bake(s, aspect=1.0)
    assert (s.rotation, s.flip_h) == (0.0, False)
    assert s.w == pytest.approx(0.1) and s.h == pytest.approx(0.1)
    # Flipped: (1,0) (1,1) (0,1); turned 90° clockwise about the centre.
    pts = {(round(u), round(v)) for u, v in freeform.rings(s.points)[0]}
    assert pts == {(1, 1), (0, 1), (0, 0)}


def test_normalise_after_a_point_left_the_box():
    s = SlideShape(shape="freeform", x=0.1, y=0.1, w=0.2, h=0.2,
                   points=[[0, 0], [1, 0], [1, 1]])
    s.points[1] = [1.5, -0.5]                    # dragged out
    freeform.normalise(s)
    assert (s.x, s.y) == (0.1, 0.0) and s.w == pytest.approx(0.3)
    assert all(0 <= u <= 1 and 0 <= v <= 1
               for r in freeform.rings(s.points) for u, v in r)


def test_rings_serialize_even_odd():
    from kherveslide.serializer import serialize_deck
    s = SlideShape(shape="freeform", fill="#FF0000", points=freeform.join([
        [(0, 0), (1, 0), (1, 1), (0, 1)],
        [(0.3, 0.3), (0.7, 0.3), (0.7, 0.7), (0.3, 0.7)]]))
    tex = serialize_deck(Deck(slides=[Slide(objects=[s])]))
    line = next(ln for ln in tex.splitlines() if ln.startswith("\\path["))
    assert "even odd rule" in line and line.count("cycle") == 2


def _app():
    import os
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    return QApplication.instance() or QApplication([])


def test_merge_union_intersect_subtract_combine():
    _app()
    from kherveslide.shape_ops import merge
    a = SlideShape(shape="rect", x=0.1, y=0.1, w=0.4, h=0.4, fill="#4472C4")
    b = SlideShape(shape="rect", x=0.3, y=0.3, w=0.4, h=0.4, fill="#FF0000")
    u = merge([a, b], "union", 1.0)
    assert u.fill == "#4472C4" and (u.x, u.y) == (0.1, 0.1)
    assert u.w == pytest.approx(0.6) and len(freeform.rings(u.points)) == 1
    i = merge([a, b], "intersect", 1.0)
    assert (i.x, i.y, i.w, i.h) == pytest.approx((0.3, 0.3, 0.2, 0.2))
    s = merge([a, b], "subtract", 1.0)
    assert (s.x, s.y) == (0.1, 0.1) and s.w == pytest.approx(0.4)
    assert len(freeform.rings(s.points)[0]) == 6     # an L shape
    c = merge([a, b], "combine", 1.0)
    assert len(freeform.rings(c.points)) == 2
    # A hole: a small square cut out of a big one.
    hole = merge([SlideShape(shape="rect", x=0, y=0, w=1, h=1),
                  SlideShape(shape="rect", x=0.4, y=0.4, w=0.2, h=0.2)],
                 "subtract", 1.0)
    assert len(freeform.rings(hole.points)) == 2
    assert merge([a, SlideShape(x=0.8, y=0.8, w=0.1, h=0.1)],
                 "intersect", 1.0) is None
