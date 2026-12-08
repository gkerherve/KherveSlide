"""PowerPoint's Arrange ▸ Align and Distribute, on the model.

Objects are placed in 0..1 fractions of the slide (x, y, w, h). A line's
w / h are signed (it runs from (x, y) to (x + w, y + h)), so its box is
taken from both ends. Aligning or distributing only moves objects; it
never resizes them.

Align to the selection (several objects: their common box) or to the
slide (one object, or "Align to Slide" ticked), as PowerPoint does.

Qt-free.
"""
from __future__ import annotations

ALIGN = ("left", "center", "right", "top", "middle", "bottom")


def box(o) -> tuple[float, float, float, float]:
    """(left, top, right, bottom) of *o* in slide fractions."""
    x0, x1 = sorted((o.x, o.x + o.w))
    y0, y1 = sorted((o.y, o.y + o.h))
    return x0, y0, x1, y1


def _move(o, dx: float = 0.0, dy: float = 0.0) -> None:
    o.x = round(o.x + dx, 4)
    o.y = round(o.y + dy, 4)


def align(objs, how: str, to_slide: bool | None = None) -> bool:
    """Line *objs* up on one edge or centre (*how* in :data:`ALIGN`).
    *to_slide*: None = the slide for one object, else the selection."""
    objs = list(objs)
    if not objs or how not in ALIGN:
        return False
    if to_slide is None:
        to_slide = len(objs) == 1
    if to_slide:
        L, T, R, B = 0.0, 0.0, 1.0, 1.0
    else:
        bs = [box(o) for o in objs]
        L, T = min(b[0] for b in bs), min(b[1] for b in bs)
        R, B = max(b[2] for b in bs), max(b[3] for b in bs)
    moved = False
    for o in objs:
        x0, y0, x1, y1 = box(o)
        dx = dy = 0.0
        if how == "left":
            dx = L - x0
        elif how == "right":
            dx = R - x1
        elif how == "center":
            dx = (L + R) / 2 - (x0 + x1) / 2
        elif how == "top":
            dy = T - y0
        elif how == "bottom":
            dy = B - y1
        elif how == "middle":
            dy = (T + B) / 2 - (y0 + y1) / 2
        if abs(dx) > 1e-9 or abs(dy) > 1e-9:
            _move(o, dx, dy)
            moved = True
    return moved


def distribute(objs, axis: str, to_slide: bool = False) -> bool:
    """Space *objs* evenly along *axis* ("h" or "v"): equal gaps between
    them, the outer two staying put (or, *to_slide*, spread over the whole
    slide). Needs three objects, or two with *to_slide*."""
    objs = list(objs)
    if len(objs) < (2 if to_slide else 3) or axis not in ("h", "v"):
        return False
    i0, i1 = (0, 2) if axis == "h" else (1, 3)
    objs.sort(key=lambda o: (box(o)[i0] + box(o)[i1]) / 2)
    sizes = [box(o)[i1] - box(o)[i0] for o in objs]
    if to_slide:
        lo, hi = 0.0, 1.0
    else:
        lo, hi = box(objs[0])[i0], box(objs[-1])[i1]
    gap = (hi - lo - sum(sizes)) / (len(objs) - 1)
    pos = lo
    moved = False
    for o, size in zip(objs, sizes):
        d = pos - box(o)[i0]
        if abs(d) > 1e-9:
            _move(o, d if axis == "h" else 0.0, d if axis == "v" else 0.0)
            moved = True
        pos += size + gap
    return moved


def nudge(objs, dx: float, dy: float) -> bool:
    """Move *objs* by (dx, dy) slide fractions (the arrow keys)."""
    objs = list(objs)
    for o in objs:
        _move(o, dx, dy)
    return bool(objs) and (dx != 0 or dy != 0)
