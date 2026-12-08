"""Insert ▸ Shapes is a gallery of drawings, as PowerPoint's."""
import os

import pytest

pytest.importorskip("PySide6")
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


def test_every_shape_is_a_drawing_with_a_tooltip():
    from PySide6.QtWidgets import QApplication
    QApplication.instance() or QApplication([])
    from kherveslide import shapes
    from kherveslide.shape_gallery import ShapeGallery
    g = ShapeGallery()
    keys = set(g.buttons)
    assert {"line", "arrow", "double_line_arrow"} <= keys
    assert set(shapes.ALL) <= keys
    for b in g.buttons.values():
        assert not b.text() and b.toolTip() and not b.icon().isNull()
    got = []
    g.picked.connect(got.append)
    g.buttons["star5"].click()
    assert got == ["star5"]


def test_stars_have_points():
    # A star's inner points sit well inside its polygon (not a pentagon).
    import math
    from kherveslide import shapes
    pts = shapes.outline("star5")[1]
    inner = min(math.dist(p, (0.5, 0.5)) for p in pts)
    assert inner < 0.5 * math.cos(math.radians(36)) * 0.7
