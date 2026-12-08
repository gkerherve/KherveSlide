"""The PDF frame's own PDF: one page per slide, in the presentation's order.

The user works on the PDF frame as on PowerPoint's thumbnails: select,
cut / copy / paste, drag to reorder, hide. None of that edits the compiled
PDF. Each action changes the presentation, and so its LaTeX. The frame
shows the result at once from the pages already compiled, and the next
compile makes the real pages.

So after every compile the window records which compiled page belongs to
which slide (:class:`PageSource`, by the slide object and by its content),
and :func:`build` assembles the frame's PDF from those pages:
- a slide whose page is known gets a copy of it (a duplicate or pasted
  copy finds its original's page by content);
- a slide with no page yet (just added) gets a blank page;
- a hidden slide (left out of the real PDF) gets its last page, greyed,
  with a "Hidden" badge in the top-left corner (:data:`BADGE`), which
  unhides it when clicked.

Qt-free (pymupdf); page *i* of the frame is slide *i*.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

# The Hidden badge, as fractions of the page: (x0, y0, x1, y1).
BADGE = (0.0, 0.0, 0.2, 0.11)


def slide_key(slide) -> str:
    """A slide's content, to find the page of a copy of it."""
    d = asdict(slide)
    d.pop("hidden", None)
    return json.dumps(d, sort_keys=True, default=str)


class PageSource:
    """Which page of a compiled PDF shows which slide."""

    def __init__(self, pdf: Path | str | None = None,
                 slides: list | None = None) -> None:
        self.pdf = Path(pdf) if pdf else None
        self.older: PageSource | None = None
        self.by_id: dict[int, int] = {}
        self.by_key: dict[str, int] = {}
        self._alive: list = []          # keep the objects (ids stay valid)
        page = 0
        for s in slides or []:
            if s.hidden:
                continue
            self.by_id[id(s)] = page
            self.by_key.setdefault(slide_key(s), page)
            self._alive.append(s)
            page += 1

    def merge_old(self, old: "PageSource | None") -> None:
        """Keep the older PDF's pages for slides this compile left out
        (hidden ones), so a hidden slide still shows its last look."""
        self.older = old

    def page_of(self, slide) -> tuple[Path, int] | None:
        src: PageSource | None = self
        while src is not None:
            if src.pdf is not None and src.pdf.exists():
                p = src.by_id.get(id(slide))
                if p is None:
                    p = src.by_key.get(slide_key(slide))
                if p is not None:
                    return src.pdf, p
            src = src.older
        return None


def build(slides: list, source: PageSource, out: Path | str) -> Path | None:
    """The frame's PDF for *slides* (all of them, hidden ones greyed)
    written to *out*; None without pymupdf or without any compiled page."""
    try:
        import pymupdf
    except ImportError:
        return None
    out = Path(out)
    docs: dict[Path, object] = {}
    doc = pymupdf.open()
    size = None
    try:
        for s in slides:
            hit = source.page_of(s)
            if hit is not None:
                path, page = hit
                if path not in docs:
                    docs[path] = pymupdf.open(str(path))
                src = docs[path]
                if 0 <= page < len(src):
                    doc.insert_pdf(src, from_page=page, to_page=page)
                    size = size or (src[page].rect.width,
                                    src[page].rect.height)
                    if s.hidden:
                        _grey(doc[-1])
                    continue
            # No page yet: a blank one (the next compile fills it).
            w, h = size or _first_size(source, docs) or (364.2, 204.9)
            pg = doc.new_page(width=w, height=h)
            if s.hidden:
                _grey(pg)
        if len(doc) == 0:
            return None
        out.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(out))
        return out
    finally:
        doc.close()
        for d in docs.values():
            d.close()


def _first_size(source: PageSource, docs: dict):
    src = source
    while src is not None:
        if src.pdf is not None and src.pdf.exists():
            import pymupdf
            d = docs.get(src.pdf) or pymupdf.open(str(src.pdf))
            docs[src.pdf] = d
            if len(d):
                return d[0].rect.width, d[0].rect.height
        src = src.older
    return None


def _grey(page) -> None:
    """A hidden slide: greyed over, with PowerPoint's Hidden badge."""
    import pymupdf
    r = page.rect
    page.draw_rect(r, color=None, fill=(1, 1, 1), fill_opacity=0.6,
                   overlay=True)
    x0, y0, x1, y1 = BADGE
    badge = pymupdf.Rect(r.width * x0, r.height * y0, r.width * x1,
                         r.height * y1)
    page.draw_rect(badge, color=None, fill=(0.35, 0.35, 0.35),
                   overlay=True)
    fs = max(6.0, badge.height * 0.42)
    page.insert_textbox(badge + (0, badge.height * 0.22, 0, 0), "Hidden",
                        fontsize=fs, fontname="helv", color=(1, 1, 1),
                        align=1, overlay=True)
