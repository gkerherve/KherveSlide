"""Drawn shapes' points: PowerPoint's Edit Points and Merge Shapes.

A freeform's ``points`` are [u, v] fractions of its box. Several rings (a
shape with a hole, the result of Subtract or Combine) are kept in one list
split by :data:`BREAK`; they fill even-odd, so an inner ring is a hole.

:func:`bake` turns any shape (rectangle, ellipse, arrow…) into a freeform
with the same outline — its flip and turn written into the points — so
its corners can be dragged one by one. :func:`normalise` fits the box to
the points again after a point was dragged outside it.

Qt-free.
"""
from __future__ import annotations

import math

from . import shapes as _shapes

BREAK = [-1.0, -1.0]          # between two rings of one shape


def rings(points) -> list[list[tuple[float, float]]]:
    """*points* split into rings (each a list of (u, v))."""
    out, cur = [], []
    for p in points or []:
        if list(p) == BREAK:
            if cur:
                out.append(cur)
            cur = []
        else:
            cur.append((float(p[0]), float(p[1])))
    if cur:
        out.append(cur)
    return out


def join(rs) -> list:
    """Rings back into one points list."""
    out: list = []
    for i, r in enumerate(rs):
        if i:
            out.append(list(BREAK))
        out += [[round(u, 5), round(v, 5)] for u, v in r]
    return out


def outline_points(obj, n_round: int = 48) -> list[tuple[float, float]]:
    """The outline of *obj*'s shape as points in its box (before flip and
    turn): an ellipse as *n_round* points, a rounded rectangle with eased
    corners, a polygon as it is."""
    from .model import SlideShape  # noqa: F401  (documentation)
    if obj.shape in _shapes.DRAWN and obj.points:
        return [p for r in rings(obj.points) for p in r]
    shape = obj.shape
    if shape == "rect" and getattr(obj, "corner", "sharp") == "rounded":
        shape = "rounded_rect"
    kind = _shapes.outline(shape)
    if kind[0] == "ellipse":
        return [(0.5 + 0.5 * math.cos(2 * math.pi * k / n_round),
                 0.5 + 0.5 * math.sin(2 * math.pi * k / n_round))
                for k in range(n_round)]
    if kind[0] == "rect" and not kind[1]:
        return [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    if kind[0] == "rect":                       # rounded: eased corners
        r, pts = 0.12, []
        for cx, cy, a0 in ((1 - r, r, -90), (1 - r, 1 - r, 0),
                           (r, 1 - r, 90), (r, r, 180)):
            for k in range(7):
                a = math.radians(a0 + 15 * k)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        return pts
    return [tuple(p) for p in kind[1]]


def _bbox(rs):
    us = [u for r in rs for u, _ in r]
    vs = [v for r in rs for _, v in r]
    return min(us), min(vs), max(us), max(vs)


def bake(obj, aspect: float = 16 / 9) -> None:
    """Make *obj* a freeform with the same look: its outline as points,
    with its flip and turn written into them (rotation 0, no flip); the
    box refitted to the turned outline. *aspect* is the slide's width /
    height, so a turn keeps real angles."""
    rs = rings(obj.points) if obj.shape in _shapes.DRAWN and obj.points \
        else [outline_points(obj)]
    fh, fv = getattr(obj, "flip_h", False), getattr(obj, "flip_v", False)
    a = math.radians(getattr(obj, "rotation", 0.0) or 0.0)
    # Into slide space (x scaled by the aspect so angles are real).
    cx = (obj.x + obj.w / 2) * aspect
    cy = obj.y + obj.h / 2
    absr = []
    for r in rs:
        ring = []
        for u, v in r:
            if fh:
                u = 1 - u
            if fv:
                v = 1 - v
            px, py = (obj.x + u * obj.w) * aspect, obj.y + v * obj.h
            if a:
                dx, dy = px - cx, py - cy
                px = cx + dx * math.cos(a) - dy * math.sin(a)
                py = cy + dx * math.sin(a) + dy * math.cos(a)
            ring.append((px / aspect, py))
        absr.append(ring)
    if obj.shape not in ("scribble",):
        obj.shape = "freeform"
    obj.rotation, obj.flip_h, obj.flip_v = 0.0, False, False
    obj.corner = "sharp"
    set_absolute(obj, absr)


def absolute(obj) -> list[list[tuple[float, float]]]:
    """*obj*'s rings in slide fractions."""
    return [[(obj.x + u * obj.w, obj.y + v * obj.h) for u, v in r]
            for r in rings(obj.points)]


def set_absolute(obj, absr) -> None:
    """Give *obj* these rings (slide fractions): its box becomes their
    bounding box, its points fractions of it."""
    x0, y0, x1, y1 = _bbox(absr)
    w, h = max(x1 - x0, 1e-4), max(y1 - y0, 1e-4)
    obj.x, obj.y = round(x0, 4), round(y0, 4)
    obj.w, obj.h = round(w, 4), round(h, 4)
    # The box is rounded to 4 decimals: keep the points inside it.
    def clamp(t):
        return min(1.0, max(0.0, t))
    obj.points = join([[(clamp((px - obj.x) / obj.w),
                         clamp((py - obj.y) / obj.h))
                        for px, py in r] for r in absr])


def normalise(obj) -> None:
    """After a point was dragged (perhaps outside the box): refit the box
    to the points, keeping every point where it is on the slide."""
    set_absolute(obj, absolute(obj))
