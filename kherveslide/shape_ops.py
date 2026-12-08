"""PowerPoint's Merge Shapes: Union, Combine, Intersect, Subtract.

Each shape's outline (its flip and turn included, through
:func:`freeform.bake` on a copy) becomes a QPainterPath in slide space
(x scaled by the aspect, so curves stay round); Qt's path booleans make the
result, which becomes one freeform shape (rings for holes) with the first
shape's formatting.
"""
from __future__ import annotations

import copy

from PySide6.QtCore import QPointF, Qt
from PySide6.QtGui import QPainterPath, QPolygonF

from . import freeform

OPS = ("union", "combine", "intersect", "subtract")


def _path(obj, aspect: float) -> QPainterPath:
    o = copy.deepcopy(obj)
    freeform.bake(o, aspect)
    p = QPainterPath()
    p.setFillRule(Qt.OddEvenFill)

    def q(t):
        return QPointF((o.x + t[0] * o.w) * aspect, o.y + t[1] * o.h)
    for _closed, start, segs in freeform.curve_rings(o.points):
        p.moveTo(q(start))
        for c1, c2, e in segs:
            p.cubicTo(q(c1), q(c2), q(e))
        p.closeSubpath()
    return p


def merge(objs, op: str, aspect: float = 16 / 9):
    """A new freeform SlideShape: *objs* merged by *op* (the first one is
    kept from for Subtract and gives the formatting), or None when nothing
    is left."""
    if len(objs) < 2 or op not in OPS:
        return None
    paths = [_path(o, aspect) for o in objs]
    res = paths[0]
    for p in paths[1:]:
        if op == "union":
            res = res.united(p)
        elif op == "intersect":
            res = res.intersected(p)
        elif op == "subtract":
            res = res.subtracted(p)
        else:                                   # combine: overlaps cut out
            res = res.united(p).subtracted(res.intersected(p))
    res = res.simplified()
    rs = []
    for poly in res.toSubpathPolygons():
        ring = [(pt.x() / aspect, pt.y()) for pt in poly]
        if len(ring) > 1 and ring[0] == ring[-1]:
            ring.pop()
        if len(ring) >= 3:
            rs.append(ring)
    if not rs:
        return None
    out = copy.deepcopy(objs[0])
    out.shape, out.rotation, out.flip_h, out.flip_v = "freeform", 0.0, False, \
        False
    out.uid, out.text, out.accent = "", "", ""
    freeform.set_absolute(out, rs)
    return out
