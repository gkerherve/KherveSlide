"""text_check: where TeX put each box's lines in the PDF."""
import pymupdf

from kherveslide import text_check as T


def _pdf(tmp_path, lines):
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=300)
    for x, y, text, size in lines:
        page.insert_text((x, y), text, fontsize=size)
    path = tmp_path / "p.pdf"
    doc.save(str(path))
    return path


def test_lines_go_to_their_box_and_overflow_is_seen(tmp_path):
    pdf = _pdf(tmp_path, [(40, 60, "Revenue grew strongly", 14),
                          (40, 78, "across every region", 14),
                          (40, 150, "Cash", 14), (40, 175, "54", 20)])
    lines = T.page_lines(pdf, 0)
    assert [l.text for l in lines][:2] == ["Revenue grew strongly",
                                           "across every region"]
    a = (40 / 400, 45 / 300, 0.5, 20 / 300)      # one line high: overflows
    b = (40 / 400, 138 / 300, 0.5, 20 / 300)     # "Cash"
    c = (40 / 400, 158 / 300, 0.5, 25 / 300)     # "54"
    got = T.assign(lines, [("a", a, r"Revenue grew \textbf{strongly} "
                            "across every region"),
                           ("b", b, "Cash"), ("c", c, "54")])
    assert got["a"].count == 2 and T.overflows(got["a"], a)
    assert [l.text for l in got["b"].lines] == ["Cash"]
    assert [l.text for l in got["c"].lines] == ["54"]
    assert not T.overflows(got["b"], b)
    assert abs(got["b"].first_base - 150 / 300) < 0.01


def test_missing_pdf_gives_no_lines(tmp_path):
    assert T.page_lines(tmp_path / "none.pdf", 0) == []
