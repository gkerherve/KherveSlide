"""kTeX's fast compile, in kSlide: one pass + lossless PDF picture copies."""
from pathlib import Path

from kherveslide import compiler


def test_rerun_only_when_latex_asks():
    assert compiler.wants_rerun("LaTeX Warning: Label(s) may have changed.")
    assert compiler.wants_rerun("There were undefined references.")
    assert not compiler.wants_rerun("Output written on slides.pdf")


def test_sized_png_drawn_from_a_cached_pdf_copy(tmp_path, monkeypatch):
    from PySide6.QtGui import QColor, QImage
    monkeypatch.setattr(compiler, "_picture_cache", lambda: tmp_path / "c")
    img = QImage(40, 30, QImage.Format_ARGB32)
    img.fill(QColor(255, 0, 0, 120))
    png = tmp_path / "a.png"
    img.save(str(png))
    tex = (f"\\includegraphics[width=3cm]{{{png}}} "
           f"\\includegraphics{{{png}}}")
    out = compiler.lossless_pictures(tex)
    copies = list((tmp_path / "c").glob("*.pdf"))
    assert len(copies) == 1 and str(copies[0]) in out
    assert f"\\includegraphics{{{png}}}" in out      # unsized: left as is
    assert compiler.pdf_copy(Path(png)) == copies[0]  # made once
