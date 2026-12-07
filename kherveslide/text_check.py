"""Where the text really is in the PDF, box by box (as kTeX checks it).

After a compile, the slide's PDF page is read line by line (pymupdf: each
line's box and baseline) and every line is given to the text box it
belongs to: the box whose column holds it and whose top is the nearest
above it, and whose own words include the line's. The canvas then knows,
for each box, where TeX put its first baseline, how many lines TeX made
and whether the text runs out of the bottom of the box, and can correct
or flag its own drawing. Qt-free; coordinates are 0..1 fractions of the
page.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class PdfLine:
    text: str
    x0: float
    y0: float
    x1: float
    y1: float
    base: float          # the baseline


@dataclass
class BoxCheck:
    lines: list[PdfLine] = field(default_factory=list)

    @property
    def first_base(self) -> float | None:
        return self.lines[0].base if self.lines else None

    @property
    def bottom(self) -> float | None:
        return max(ln.base for ln in self.lines) if self.lines else None

    @property
    def count(self) -> int:
        return len(self.lines)


def page_lines(pdf: Path | str, page: int) -> list[PdfLine]:
    """Every text line of *page*, top to bottom, in page fractions."""
    try:
        import pymupdf
    except ImportError:
        return []
    try:
        doc = pymupdf.open(str(pdf))
    except Exception:
        return []
    try:
        if not 0 <= page < len(doc):
            return []
        p = doc[page]
        W, H = p.rect.width, p.rect.height
        out = []
        for b in p.get_text("dict").get("blocks", []):
            for ln in b.get("lines", []):
                spans = [s for s in ln.get("spans", []) if s["text"].strip()]
                if not spans:
                    continue
                text = "".join(s["text"] for s in ln["spans"]).strip()
                x0, y0, x1, y1 = ln["bbox"]
                base = max(s["origin"][1] for s in spans)
                out.append(PdfLine(text, x0 / W, y0 / H, x1 / W, y1 / H,
                                   base / H))
        # One visual line can come as several pieces: merge those sharing
        # a baseline and touching horizontally.
        out.sort(key=lambda l: (round(l.base, 3), l.x0))
        merged: list[PdfLine] = []
        for ln in out:
            m = merged[-1] if merged else None
            if m and abs(m.base - ln.base) < 0.004 and ln.x0 - m.x1 < 0.03:
                merged[-1] = PdfLine(m.text + " " + ln.text, m.x0,
                                     min(m.y0, ln.y0), max(m.x1, ln.x1),
                                     max(m.y1, ln.y1), m.base)
            else:
                merged.append(ln)
        return merged
    finally:
        doc.close()


_CMD = re.compile(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?")


def words(latex: str) -> set[str]:
    """The plain words and numbers (2+ characters, lower case) of a box's LaTeX text."""
    plain = _CMD.sub(" ", latex)
    return {w.lower() for w in re.findall(r"[^\W_]{2,}", plain)}


def assign(lines: list[PdfLine],
           boxes: list[tuple[object, tuple[float, float, float, float],
                             str]]) -> dict[object, BoxCheck]:
    """Give each PDF line to its box. *boxes*: (key, (x, y, w, h) in page
    fractions, the box's LaTeX text)."""
    vocab = {k: words(t) for k, _r, t in boxes}
    out = {k: BoxCheck() for k, _r, _t in boxes}
    for ln in lines:
        lw = words(ln.text)
        cx = (ln.x0 + ln.x1) / 2
        best, best_rank = None, None
        for k, (x, y, w, h), _t in boxes:
            if not (x - 0.02 <= cx <= x + w + 0.02):
                continue
            if ln.base < y - 0.01 or ln.y0 > y + h + 0.3:
                continue
            if lw:
                if len(lw & vocab[k]) < 0.6 * len(lw):
                    continue
            elif not vocab[k] or not y <= ln.base <= y + h + 0.005:
                continue        # wordless (maths, numbers): inside only
            inside = ln.base <= y + h + 0.005
            # A box holding the line beats one it would overflow from;
            # then the nearest top above it.
            rank = (inside, y)
            if best_rank is None or rank > best_rank:
                best, best_rank = k, rank
        if best is not None:
            out[best].lines.append(ln)
    return out


def overflows(check: BoxCheck, rect: tuple[float, float, float, float],
              tol: float = 0.01) -> bool:
    """True when TeX's last baseline falls below the bottom of the box."""
    b = check.bottom
    return b is not None and b > rect[1] + rect[3] + tol
