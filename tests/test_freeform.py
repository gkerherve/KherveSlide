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


# ── Smooth (curved) points ──────────────────────────────────────────────
def test_smooth_flag_survives_json_and_normalise():
    from kherveslide.model import deck_from_json, deck_to_json
    s = SlideShape(shape="freeform", x=0.1, y=0.1, w=0.2, h=0.2,
                   points=[[0, 0], [1, 0, 1], [1, 1], [0, 1]])
    d = deck_from_json(deck_to_json(Deck(slides=[Slide(objects=[s])])))
    pts = d.slides[0].objects[0].points
    assert pts[1] == [1.0, 0.0, 1] and len(pts[0]) == 2
    freeform.normalise(d.slides[0].objects[0])
    assert freeform.flags(d.slides[0].objects[0].points) == \
        [[False, True, False, False]]


def test_an_oval_bakes_to_smooth_points_and_draws_curves():
    from kherveslide import shapes
    s = SlideShape(shape="ellipse", x=0.1, y=0.1, w=0.2, h=0.2)
    freeform.bake(s)
    assert len(s.points) == 8 and all(p[2] == 1 for p in s.points)
    kind = shapes.outline(s.shape, s.points)
    assert kind[0] == "curves" and len(kind[1][0][2]) == 8


def test_corner_points_have_controls_on_themselves():
    (closed, start, segs), = freeform.curve_rings(
        [[0, 0], [1, 0], [1, 1]])
    assert closed and start == (0.0, 0.0)
    assert segs[0] == ((0.0, 0.0), (1.0, 0.0), (1.0, 0.0))


def test_curved_shape_writes_bezier_controls():
    from kherveslide.serializer import serialize_deck as serialize
    s = SlideShape(shape="freeform", x=0.1, y=0.1, w=0.2, h=0.2,
                   points=[[0, 0], [1, 0, 1], [1, 1], [0, 1]])
    tex = serialize(Deck(slides=[Slide(objects=[s])]))
    assert ".. controls" in tex and "even odd rule" in tex


def test_add_and_delete_points():
    s = SlideShape(shape="freeform", points=[[0, 0], [1, 0], [1, 1]])
    i = freeform.add_point(s, 0.5, -0.1)
    assert i == 1 and s.points[1] == [0.5, 0.0]
    assert freeform.can_delete(s.points, 1)
    tri = [[0, 0], [1, 0], [1, 1]]
    assert not freeform.can_delete(tri, 0)
    assert freeform.can_delete([[0, 0], [1, 0], [1, 1]], 0, "scribble")


# ── Elbow connectors ────────────────────────────────────────────────────
def test_elbow_bends_halfway_across_and_survives_json():
    from kherveslide.model import (SlideLine, deck_from_json, deck_to_json,
                                   elbow_points)
    ln = SlideLine(x=0.1, y=0.1, w=0.4, h=0.3, route="elbow")
    assert elbow_points(ln) == [(0.1, 0.1), (0.3, 0.1), (0.3, 0.4),
                                (0.5, 0.4)]
    ln.start_to = ["a", "b"]                 # out of a shape's bottom
    assert elbow_points(ln)[1] == (0.1, 0.25)
    ln.start_to, ln.end_to = ["a", "r"], ["b", "t"]   # one bend
    assert elbow_points(ln) == [(0.1, 0.1), (0.5, 0.1), (0.5, 0.4)]
    d = deck_from_json(deck_to_json(Deck(slides=[Slide(objects=[ln])])))
    assert d.slides[0].objects[0].route == "elbow"


def test_elbow_is_written_through_its_bends():
    from kherveslide.model import SlideLine
    from kherveslide.serializer import serialize_deck as serialize
    ln = SlideLine(x=0.1, y=0.1, w=0.4, h=0.3, route="elbow")
    tex = serialize(Deck(slides=[Slide(objects=[ln])]))
    draw = [l for l in tex.splitlines() if "\\draw[line width" in l][0]
    assert draw.count(" -- ") == 3


def test_turned_triangle_snaps_by_its_own_corners():
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from kherveslide.canvas import ShapeBoxItem
    it = ShapeBoxItem(SlideShape(shape="triangle", x=0.1, y=0.1, w=0.3,
                                 h=0.3, rotation=90), 1000, 562)
    pts = it.snap_local()
    assert len(pts) == 3 + 3 + 1             # corners, side middles, centre
    r, c = it._rect, it._rect.center()
    # turned 90°: the apex (top middle) now points right of the centre
    assert pts[0].x() > c.x() + r.height() / 2 - 1


def test_turned_resize_keeps_the_opposite_corner():
    import math
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from kherveslide.canvas import BR, ShapeBoxItem
    it = ShapeBoxItem(SlideShape(shape="rect", x=0.1, y=0.1, w=0.2,
                                 h=0.2, rotation=40), 1000, 562)
    it._start_rect, it._start_pos = it._rect, it.pos()

    def tl_scene(X, Y, W, H):          # the top-left corner, turned
        t = math.radians(40)
        dx, dy = -W / 2, -H / 2
        return (X + W / 2 + dx * math.cos(t) - dy * math.sin(t),
                Y + H / 2 + dx * math.sin(t) + dy * math.cos(t))
    r, p = it._rect, it.pos()
    before = tl_scene(p.x(), p.y(), r.width(), r.height())
    x, y = it._turned_anchor(BR, p.x(), p.y(), r.width() + 80,
                             r.height() + 30)
    after = tl_scene(x, y, r.width() + 80, r.height() + 30)
    assert before == pytest.approx(after)


def test_molecule_turns_by_its_centre_handle(tmp_path):
    from PySide6.QtCore import QPointF
    from PySide6.QtWidgets import QApplication, QGraphicsScene
    QApplication.instance() or QApplication([])
    from kherveslide import ktex_elements as K
    from kherveslide.canvas import PictureBoxItem
    from kherveslide.model import SlidePicture
    pdf = tmp_path / "molecule3d_001.pdf"
    pdf.write_bytes(b"%PDF-1.4\n")
    K.write_sidecar(pdf, "molecule3d", {"theta": 60, "phi": 30}, 8.0)
    sc = QGraphicsScene()
    it = PictureBoxItem(SlidePicture(path=str(pdf)), 1000, 562)
    sc.addItem(it)
    it.setSelected(True)
    assert it._element3d() == (60.0, 30.0)
    got = []
    it.turned3d.connect(lambda th, ph: got.append((th, ph)))

    class E:
        def __init__(self, p): self._p = p
        def pos(self): return self._p
        def button(self): return __import__("PySide6.QtCore").QtCore.Qt.LeftButton
        def accept(self): pass
    c = it._rect.center()
    it.mousePressEvent(E(c))
    it.mouseMoveEvent(E(c + QPointF(-20, 40)))
    it.mouseReleaseEvent(E(c + QPointF(-20, 40)))
    assert got == [(80, 40)]
