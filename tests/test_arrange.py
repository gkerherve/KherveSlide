"""Align / Distribute / nudge on the model (PowerPoint's Arrange)."""
import pytest

from kherveslide import arrange
from kherveslide.model import SlideLine, SlideShape


def _three():
    return [SlideShape(x=0.1, y=0.2, w=0.1, h=0.1),
            SlideShape(x=0.3, y=0.5, w=0.2, h=0.2),
            SlideShape(x=0.8, y=0.1, w=0.1, h=0.3)]


def test_align_to_the_selection():
    a, b, c = _three()
    assert arrange.align([a, b, c], "left")
    assert a.x == b.x == c.x == 0.1
    arrange.align([a, b, c], "bottom")
    assert {round(o.y + o.h, 4) for o in (a, b, c)} == {0.7}
    arrange.align([a, b, c], "center")
    cx = {round(o.x + o.w / 2, 4) for o in (a, b, c)}
    assert len(cx) == 1
    # Sizes never change.
    assert (a.w, b.w, c.h) == (0.1, 0.2, 0.3)


def test_one_object_aligns_to_the_slide():
    s = SlideShape(x=0.1, y=0.1, w=0.2, h=0.4)
    arrange.align([s], "center")
    arrange.align([s], "middle")
    assert (s.x, s.y) == (pytest.approx(0.4), pytest.approx(0.3))
    arrange.align([s], "right")
    assert s.x + s.w == pytest.approx(1.0)


def test_a_line_with_a_negative_width_aligns_by_its_box():
    ln = SlideLine(x=0.5, y=0.5, w=-0.2, h=0.0)     # runs from 0.5 to 0.3
    sh = SlideShape(x=0.1, y=0.1, w=0.1, h=0.1)
    arrange.align([ln, sh], "left")
    assert min(ln.x, ln.x + ln.w) == pytest.approx(0.1)
    assert ln.w == -0.2


def test_distribute_equal_gaps():
    a, b, c = _three()
    assert arrange.distribute([c, a, b], "h")
    boxes = sorted(arrange.box(o) for o in (a, b, c))
    g1 = boxes[1][0] - boxes[0][2]
    g2 = boxes[2][0] - boxes[1][2]
    assert g1 == pytest.approx(g2, abs=1e-3)
    assert a.x == 0.1 and c.x == 0.8          # the outer two stay put
    assert not arrange.distribute([a, b], "h")  # needs three


def test_distribute_over_the_slide_and_nudge():
    a = SlideShape(x=0.3, y=0.1, w=0.2, h=0.1)
    b = SlideShape(x=0.4, y=0.1, w=0.2, h=0.1)
    assert arrange.distribute([a, b], "h", to_slide=True)
    assert a.x == 0.0 and b.x + b.w == pytest.approx(1.0)
    assert arrange.nudge([a], 0.01, -0.02)
    assert (a.x, a.y) == (0.01, pytest.approx(0.08))


def test_connector_follows_its_shapes():
    from kherveslide.model import SlideLine, SlideShape
    a = SlideShape(x=0.1, y=0.1, w=0.2, h=0.2)
    b = SlideShape(x=0.6, y=0.5, w=0.2, h=0.2)
    ln = SlideLine(x=0.0, y=0.0, w=0.1, h=0.1)
    objs = [a, b, ln]
    arrange.glue(ln, "start", a, "r", objs)
    arrange.glue(ln, "end", b, "l", objs)
    assert a.uid and b.uid and a.uid != b.uid
    assert arrange.reroute(objs)
    assert (ln.x, ln.y) == (0.3, 0.2) and (ln.x + ln.w, ln.y + ln.h) == \
        pytest.approx((0.6, 0.6))
    b.x += 0.1                                   # move a shape: it follows
    assert arrange.reroute(objs)
    assert ln.x + ln.w == pytest.approx(0.7)
    assert not arrange.reroute(objs)             # nothing more to do
    objs.remove(b)                               # shape gone: unglued
    arrange.reroute(objs)
    assert ln.end_to == [] and ln.start_to


def test_nearest_site_and_duplicate_uids():
    from kherveslide.model import SlideLine, SlideShape
    a = SlideShape(x=0.1, y=0.1, w=0.2, h=0.2, uid="same")
    c = SlideShape(x=0.5, y=0.1, w=0.2, h=0.2, uid="same")   # a pasted copy
    assert arrange.nearest_site([a, c], 0.305, 0.2) == (a, "r")
    assert arrange.nearest_site([a, c], 0.9, 0.9) is None
    ln = SlideLine()
    arrange.glue(ln, "end", c, "t", [a, c, ln])
    assert c.uid != "same" and ln.end_to == [c.uid, "t"]
