"""The PDF frame's own PDF: one page per slide, in the presentation's order."""
import copy

import pytest

pymupdf = pytest.importorskip("pymupdf")

from kherveslide import pdf_frame
from kherveslide.model import Slide, SlideText


def _compiled(tmp_path, slides):
    """A fake compile: one page per shown slide, its text written on it."""
    doc = pymupdf.open()
    for s in slides:
        if s.hidden:
            continue
        pg = doc.new_page(width=400, height=225)
        pg.insert_text((40, 100), s.objects[0].text, fontsize=20)
    out = tmp_path / "c.pdf"
    doc.save(str(out))
    return out


def _texts(pdf):
    d = pymupdf.open(str(pdf))
    return [p.get_text().strip() for p in d]


def _slide(t):
    return Slide(objects=[SlideText(text=t)])


def test_order_copies_new_and_hidden(tmp_path):
    a, b, c = _slide("alpha"), _slide("beta"), _slide("gamma")
    src = pdf_frame.PageSource(_compiled(tmp_path, [a, b, c]), [a, b, c])
    # Reordered, a pasted copy of alpha, a new slide, beta hidden.
    new = _slide("new")
    b.hidden = True
    slides = [c, a, copy.deepcopy(a), b, new]
    out = pdf_frame.build(slides, src, tmp_path / "f.pdf")
    t = _texts(out)
    assert t[0] == "gamma" and t[1] == "alpha" and t[2] == "alpha"
    assert "beta" in t[3] and "Hidden" in t[3]      # greyed, badged
    assert t[4] == ""                                 # blank until compiled
    assert len(t) == 5


def test_hidden_slide_keeps_its_page_from_an_older_compile(tmp_path):
    a, b = _slide("alpha"), _slide("beta")
    first = pdf_frame.PageSource(_compiled(tmp_path, [a, b]), [a, b])
    keep = tmp_path / "first.pdf"
    first.pdf.rename(keep)
    first.pdf = keep
    b.hidden = True
    second = pdf_frame.PageSource(_compiled(tmp_path, [a, b]), [a, b])
    second.older = first          # b is not in the second PDF
    t = _texts(pdf_frame.build([a, b], second, tmp_path / "f.pdf"))
    assert t[0] == "alpha" and "beta" in t[1] and "Hidden" in t[1]
