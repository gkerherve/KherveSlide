"""Overleaf sync (kherveslide/overleaf.py), as kTeX: a local bare git
repository stands in for Overleaf's git server."""
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from kherveslide import overleaf as ol
from kherveslide.model import Deck, Slide, SlidePicture, SlideText

pytestmark = pytest.mark.skipif(shutil.which("git") is None,
                                reason="needs git")


def _deck() -> Deck:
    return Deck(slides=[
        Slide(title="Results", objects=[
            SlideText(text="First point", x=0.1, y=0.3),
            SlideText(text="Second point", x=0.1, y=0.6)]),
        Slide(title="Conclusion", objects=[SlideText(text="Thanks")]),
    ])


def _git(cwd, *args):
    return subprocess.run(["git", "-c", "user.name=Ada", "-c",
                           "user.email=ada@example.com", "-C", str(cwd),
                           *args], check=True, capture_output=True,
                          text=True).stdout.strip()


@pytest.fixture
def server(tmp_path):
    """An Overleaf project as a bare repository with a starter main.tex."""
    bare = tmp_path / "server.git"
    subprocess.run(["git", "init", "--bare", "-b", "master", str(bare)],
                   check=True, capture_output=True)
    seed = tmp_path / "seed"
    subprocess.run(["git", "clone", str(bare), str(seed)], check=True,
                   capture_output=True)
    (seed / "main.tex").write_text(
        "\\documentclass{article}\n\\begin{document}\nHello\n"
        "\\end{document}\n")
    _git(seed, "add", "-A")
    _git(seed, "commit", "-m", "start")
    _git(seed, "push", "origin", "HEAD:master")
    return bare


def _coauthor(tmp_path, bare, edit):
    """A co-author changes the project on 'Overleaf'."""
    other = tmp_path / "coauthor"
    shutil.rmtree(other, ignore_errors=True)
    subprocess.run(["git", "clone", str(bare), str(other)], check=True,
                   capture_output=True)
    edit(other)
    _git(other, "add", "-A")
    _git(other, "commit", "-m", "co-author edit")
    _git(other, "push", "origin", "HEAD:master")


def _send(deck, bare, cache, src_dir=None, base=None):
    folder = ol.open_project(str(bare), "", cache)
    project = ol.project_for(deck, src_dir)
    ol.write_project(project, folder, "main",
                     list(base.pictures) if base else [])
    sent, commit = ol.push(folder, "")
    return folder, ol.base_for(project, project.tex, folder, commit), sent


def test_links():
    pid = "0123456789abcdef01234567"
    assert ol.git_url(f"https://www.overleaf.com/project/{pid}") \
        == ol.GIT_HOST + pid
    assert ol.git_url(pid) == ol.GIT_HOST + pid
    assert ol.web_url(ol.GIT_HOST + pid) == f"{ol.PROJECTS}/{pid}"
    with pytest.raises(ol.OverleafError):
        ol.git_url("https://www.overleaf.com/read/abcdefgh")
    with pytest.raises(ol.OverleafError):
        ol.git_url("")
    # A local repository (the tests' server) on Windows too.
    assert ol.git_url(r"D:\a\tmp\server.git") == r"D:\a\tmp\server.git"
    assert ol.git_url("/tmp/server.git") == "/tmp/server.git"
    with pytest.raises(ol.OverleafError):
        ol.git_url("my project")
    assert ol.refused(ol.explain("HTTP 403 Forbidden")) == "token"
    assert ol.refused(ol.explain("repository not found")) == "link"


def test_send_writes_tex_kslide_and_pictures(server, tmp_path):
    src = tmp_path / "talk"
    src.mkdir()
    (src / "logo.png").write_bytes(b"\x89PNG fake")
    deck = _deck()
    deck.slides[1].objects.append(SlidePicture(path="logo.png"))
    folder, base, sent = _send(deck, server, tmp_path / "cache", src)
    assert sent
    assert "Results" in (folder / "main.tex").read_text()
    assert (folder / "main.kslide").is_file()
    assert (folder / "logo.png").read_bytes() == b"\x89PNG fake"
    assert "logo.png" in base.pictures
    # Nothing changed: nothing goes.
    _, _, again = _send(deck, server, tmp_path / "cache", src, base)
    assert not again
    # The server has it.
    log = subprocess.run(["git", "-C", str(server), "log", "--format=%s"],
                         capture_output=True, text=True).stdout
    assert "Update from kSlide" in log


def test_coauthor_text_and_title_come_back(server, tmp_path):
    deck = _deck()
    folder, base, _ = _send(deck, server, tmp_path / "cache")

    def edit(d):
        tex = (d / "main.tex").read_text()
        tex = tex.replace("Second point", "Second point, revised")
        tex = tex.replace("\\frametitle{Conclusion}",
                          "\\frametitle{Summary}")
        (d / "main.tex").write_text(tex)
    _coauthor(tmp_path, server, edit)

    folder = ol.open_project(str(server), "", tmp_path / "cache")
    their = ol.read_text(ol.main_tex(folder))
    reading = ol.read_changes(base, their)
    assert reading.other == []
    assert len(reading.edits) == 2
    merged = ol.merge_into(deck, base, reading)
    assert merged.applied == 2 and merged.clashes == 0
    assert deck.slides[0].objects[1].text == "Second point, revised"
    assert deck.slides[1].title == "Summary"
    assert "Ada" in ol.authors_since(folder, base.commit)


def test_clash_keeps_theirs_and_unreadable_change_is_reported(server,
                                                              tmp_path):
    deck = _deck()
    _, base, _ = _send(deck, server, tmp_path / "cache")

    def edit(d):
        tex = (d / "main.tex").read_text()
        tex = tex.replace("First point", "Their first point")
        tex = tex.replace("\\begin{document}",
                          "\\begin{document}\n% a note")
        (d / "main.tex").write_text(tex)
    _coauthor(tmp_path, server, edit)
    deck.slides[0].objects[0].text = "My first point"

    folder = ol.open_project(str(server), "", tmp_path / "cache")
    reading = ol.read_changes(base, ol.read_text(folder / "main.tex"))
    assert reading.other   # the preamble / between slides
    merged = ol.merge_into(deck, base, reading)
    assert merged.clashes == 1
    assert deck.slides[0].objects[0].text == "Their first point"


def test_multiline_text_round_trips(server, tmp_path):
    deck = _deck()
    deck.slides[0].objects[0].text = "Line one\nLine two"
    _, base, _ = _send(deck, server, tmp_path / "cache")

    def edit(d):
        tex = (d / "main.tex").read_text()
        (d / "main.tex").write_text(tex.replace("Line two", "Line 2"))
    _coauthor(tmp_path, server, edit)
    folder = ol.open_project(str(server), "", tmp_path / "cache")
    reading = ol.read_changes(base, ol.read_text(folder / "main.tex"))
    ol.merge_into(deck, base, reading)
    assert deck.slides[0].objects[0].text == "Line one\nLine 2"


def test_picture_replaced_on_overleaf_comes_in(server, tmp_path):
    src = tmp_path / "talk"
    src.mkdir()
    (src / "plot.png").write_bytes(b"old")
    deck = _deck()
    deck.slides[0].objects.append(SlidePicture(path="plot.png"))
    _, base, _ = _send(deck, server, tmp_path / "cache", src)
    _coauthor(tmp_path, server,
              lambda d: (d / "plot.png").write_bytes(b"new"))
    folder = ol.open_project(str(server), "", tmp_path / "cache")
    project = ol.project_for(deck, src)
    assert ol.changed_pictures(base, folder) == ["plot.png"]
    assert ol.bring_pictures(base, folder, project) == 1
    assert (src / "plot.png").read_bytes() == b"new"


def test_get_without_base_reads_the_kslide(server, tmp_path):
    deck = _deck()
    folder, _, _ = _send(deck, server, tmp_path / "cache")
    got = ol.kslide_in(folder, folder / "main.tex")
    assert got is not None
    assert [s.title for s in got.slides] == ["Results", "Conclusion"]


def test_starter_project_detected(server, tmp_path):
    folder = ol.open_project(str(server), "", tmp_path / "cache")
    assert ol.main_tex(folder) == folder / "main.tex"


def test_zip_round_trip(tmp_path):
    src = tmp_path / "talk"
    src.mkdir()
    (src / "logo.png").write_bytes(b"png")
    deck = _deck()
    deck.slides[0].objects.append(SlidePicture(path="logo.png"))
    project = ol.project_for(deck, src)
    out = tmp_path / "talk.zip"
    ol.project_zip(project, out, "talk")
    base = ol.base_for(project, project.tex)
    names = zipfile.ZipFile(out).namelist()
    assert {"talk.tex", "talk.kslide", "logo.png"} <= set(names)
    # Overleaf's Download › Source: the same files, one edited.
    edited = tmp_path / "from_overleaf.zip"
    with zipfile.ZipFile(out) as zin, zipfile.ZipFile(edited, "w") as zout:
        for n in zin.namelist():
            data = zin.read(n)
            if n == "talk.tex":
                data = data.replace(b"Thanks", b"Thank you")
            zout.writestr(n, data)
    folder = ol.unpack_zip(edited, tmp_path / "unz")
    reading = ol.read_changes(base, ol.read_text(folder / "talk.tex"))
    ol.merge_into(deck, base, reading)
    assert deck.slides[1].objects[0].text == "Thank you"


def test_base_json_round_trip():
    project = ol.project_for(_deck(), None)
    base = ol.base_for(project, project.tex, commit="abc")
    back = ol.Base.from_json(base.to_json())
    assert back.tex == base.tex and back.commit == "abc"
    assert back.deck.slides[0].title == "Results"
    assert ol.Base.from_json("not json") is None


def test_videos_never_go_to_overleaf(tmp_path):
    """Only a video's poster is sent; the video file and this computer's
    path to it stay here."""
    from kherveslide import overleaf as ol
    from kherveslide.model import Deck, Slide, SlideVideo
    vid = tmp_path / "secret" / "clip.mp4"
    vid.parent.mkdir()
    vid.write_bytes(b"video")
    poster = tmp_path / "poster.png"
    poster.write_bytes(b"png")
    deck = Deck(slides=[Slide(objects=[SlideVideo(
        path=str(vid), poster=str(poster), captions=str(vid) + ".vtt")])])
    pr = ol.project_for(deck, tmp_path)
    assert list(pr.files.values()) == [poster]
    assert str(vid.parent) not in pr.tex
    assert "secret" not in ol.deck_to_json(pr.deck)
    assert deck.slides[0].objects[0].path == str(vid)   # untouched here
