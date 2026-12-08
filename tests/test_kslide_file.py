"""The .kslide file: one zip with presentation.json, the .tex and media."""
import json
import zipfile

from kherveslide import kslide_file
from kherveslide.model import (Deck, LayoutMaster, Slide, SlidePicture,
                               SlideText, deck_to_json)


def _deck(tmp_path):
    pics = tmp_path / "src"
    pics.mkdir()
    (pics / "a.png").write_bytes(b"PNG-A")
    (pics / "el.pdf").write_bytes(b"PDF")
    (pics / "el.ktex.json").write_text("{}")
    other = tmp_path / "other"
    other.mkdir()
    (other / "a.png").write_bytes(b"PNG-B")        # same name, other file
    d = Deck(slides=[Slide(objects=[
        SlideText(text="Hello"),
        SlidePicture(path="src/a.png"),            # relative
        SlidePicture(path=str(other / "a.png")),   # absolute
        SlidePicture(path=str(pics / "el.pdf")),
        SlidePicture(path="src/a.png")])])         # used twice
    d.master.objects.append(SlidePicture(path=str(pics / "a.png")))
    d.layout_masters.append(LayoutMaster(name="L", placeholders=[
        SlidePicture(path=str(other / "a.png"))]))
    return d


def test_save_is_a_zip_with_json_tex_and_media(tmp_path):
    d = _deck(tmp_path)
    out = tmp_path / "out" / "talk.kslide"
    out.parent.mkdir()
    kslide_file.save(d, out, "\\documentclass{beamer}", tmp_path)
    assert kslide_file.is_zip(out)
    with zipfile.ZipFile(out) as zf:
        names = set(zf.namelist())
        data = json.loads(zf.read("presentation.json"))
        assert zf.read("talk.tex").startswith(b"\\documentclass")
        assert zf.read("media/a.png") == b"PNG-A"
        assert zf.read("media/a_2.png") == b"PNG-B"
    assert {"media/el.pdf", "media/el.ktex.json"} <= names
    paths = [o.get("path") for o in data["slides"][0]["objects"][1:]]
    assert paths == ["media/a.png", "media/a_2.png", "media/el.pdf",
                     "media/a.png"]
    # The presentation in memory is left as it was.
    assert d.slides[0].objects[1].path == "src/a.png"


def test_load_extracts_media_and_round_trips(tmp_path):
    d = _deck(tmp_path)
    out = tmp_path / "talk.kslide"
    kslide_file.save(d, out, "", tmp_path)
    got = kslide_file.load(out, tmp_path / "work")
    p = got.slides[0].objects[1].path
    assert p.startswith(str(tmp_path / "work")) and open(p, "rb").read() \
        == b"PNG-A"
    assert open(got.layout_masters[0].placeholders[0].path, "rb").read() \
        == b"PNG-B"
    assert (tmp_path / "work").rglob("el.ktex.json")
    assert got.slides[0].objects[0].text == "Hello"


def test_old_plain_json_still_opens(tmp_path):
    f = tmp_path / "old.kslide"
    f.write_text(deck_to_json(Deck(slides=[Slide(title="Old")])))
    assert not kslide_file.is_zip(f)
    assert kslide_file.load(f).slides[0].title == "Old"


def test_missing_picture_keeps_its_path(tmp_path):
    d = Deck(slides=[Slide(objects=[SlidePicture(path="gone.png")])])
    out = tmp_path / "x.kslide"
    kslide_file.save(d, out)
    with zipfile.ZipFile(out) as zf:
        data = json.loads(zf.read("presentation.json"))
    assert data["slides"][0]["objects"][0]["path"] == "gone.png"


def test_tex_inside_points_at_media(tmp_path):
    from kherveslide.serializer import serialize_deck
    d = _deck(tmp_path)
    out = tmp_path / "talk.kslide"
    kslide_file.save(d, out, serialize_deck, tmp_path)
    with zipfile.ZipFile(out) as zf:
        tex = zf.read("talk.tex").decode()
    assert "media/a.png" in tex and str(tmp_path) not in tex
