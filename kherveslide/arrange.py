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


# ── Connectors: line ends glued to shapes (PowerPoint's connection points) ──
SIDES = {"t": (0.5, 0.0), "r": (1.0, 0.5), "b": (0.5, 1.0), "l": (0.0, 0.5)}


def site(shape, side: str) -> tuple[float, float]:
    """The connection point *side* of *shape*, in slide fractions (the
    middle of that edge of its box; turned with the shape)."""
    import math
    u, v = SIDES[side]
    cx, cy = shape.x + shape.w / 2, shape.y + shape.h / 2
    px, py = shape.x + u * shape.w, shape.y + v * shape.h
    a = math.radians(getattr(shape, "rotation", 0.0) or 0.0)
    if a:
        dx, dy = px - cx, py - cy
        px = cx + dx * math.cos(a) - dy * math.sin(a)
        py = cy + dx * math.sin(a) + dy * math.cos(a)
    return px, py


def nearest_site(objects, fx: float, fy: float, tol: float = 0.025,
                 aspect: float = 16 / 9):
    """(shape, side) of the connection point nearest (fx, fy) within *tol*
    (of the slide's height), or None. *aspect* makes the distance a real
    one on a wide slide."""
    from .model import SlideShape
    best, bd = None, tol
    for o in objects:
        if not isinstance(o, SlideShape):
            continue
        for side in SIDES:
            px, py = site(o, side)
            d = (((px - fx) * aspect) ** 2 + (py - fy) ** 2) ** 0.5
            if d < bd:
                best, bd = (o, side), d
    return best


def glue(line, end: str, shape, side: str, objects) -> None:
    """Attach *line*'s *end* ("start" / "end") to *shape*'s *side*."""
    import uuid
    if not shape.uid or sum(1 for o in objects
                            if getattr(o, "uid", "") == shape.uid) > 1:
        shape.uid = uuid.uuid4().hex[:8]
    setattr(line, "start_to" if end == "start" else "end_to",
            [shape.uid, side])


def reroute(objects) -> bool:
    """Move every glued line end onto its shape's connection point; an end
    whose shape is gone comes unglued. True if anything moved."""
    from .model import SlideLine
    by_uid = {}
    for o in objects:
        u = getattr(o, "uid", "")
        if u and u not in by_uid:
            by_uid[u] = o
    changed = False
    for ln in objects:
        if not isinstance(ln, SlideLine):
            continue
        ends = {}
        for end in ("start", "end"):
            g = getattr(ln, f"{end}_to")
            if not g:
                continue
            shape = by_uid.get(g[0])
            if shape is None:
                setattr(ln, f"{end}_to", [])
                changed = True
                continue
            ends[end] = site(shape, g[1])
        if not ends:
            continue
        x1, y1 = ends.get("start", (ln.x, ln.y))
        x2, y2 = ends.get("end", (ln.x + ln.w, ln.y + ln.h))
        new = (round(x1, 4), round(y1, 4), round(x2 - x1, 4),
               round(y2 - y1, 4))
        if new != (ln.x, ln.y, ln.w, ln.h):
            ln.x, ln.y, ln.w, ln.h = new
            changed = True
    return changed
