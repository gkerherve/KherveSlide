"""The whole-slide LaTeX Layout switch and box roles."""
import json

from kherveslide.model import (Deck, Slide, SlideShape, SlideText,
                               deck_from_json, deck_to_json, sync_locks)
from kherveslide.serializer import serialize_deck


def _deck(free, *objs):
    s = Slide(objects=list(objs), free=free)
    sync_locks(s)
    return Deck(slides=[s])


def test_latex_slide_turns_title_box_into_frametitle():
    t = SlideText(text="My heading", role="title")
    sub = SlideText(text="Small", role="subtitle")
    body = SlideText(text="Body words")
    tex = serialize_deck(_deck(False, t, sub, body))
    assert "\\frametitle{My heading}" in tex
    assert "\\framesubtitle{Small}" in tex
    assert "Body words" in tex and "beamer-placed content" in tex
    assert body.locked and t.locked


def test_free_slide_places_every_box():
    t = SlideText(text="My heading", role="title")
    tex = serialize_deck(_deck(True, t))
    assert "\\frametitle{My heading}" not in tex
    assert not t.locked and "free-positioned" in tex


def test_free_role_stays_put_on_a_latex_slide():
    b = SlideText(text="Note", role="free")
    s = SlideShape(locked=True)
    _deck(False, b, s)
    assert not b.locked and not s.locked


def test_old_padlocks_migrate_to_the_slide_switch():
    d = json.loads(deck_to_json(Deck(slides=[Slide(objects=[
        SlideText(text="a", locked=True), SlideText(text="b")])])))
    for o in d["slides"][0]["objects"]:
        o.pop("role")
    s = deck_from_json(json.dumps(d)).slides[0]
    assert s.free is False
    assert [o.role for o in s.objects] == ["", "free"]
    assert [o.locked for o in s.objects] == [True, False]


def test_roles_survive_json():
    d = deck_from_json(deck_to_json(_deck(False, SlideText(role="title"))))
    assert d.slides[0].objects[0].role == "title" and not d.slides[0].free


# ── Videos play over the slide (video_player.py) ───────────────────────
def test_video_playback_settings_survive_json(tmp_path):
    from kherveslide.model import SlideVideo
    from kherveslide.video_player import page_videos
    f = tmp_path / "clip.mp4"
    f.write_bytes(b"x")
    v = SlideVideo(path=str(f), autoplay=True, loop=True)
    d = deck_from_json(deck_to_json(Deck(slides=[Slide(objects=[
        v, SlideVideo(path=str(tmp_path / "missing.mp4"))])])))
    got = page_videos(d.slides[0])
    assert got == [{"rect": (0.25, 0.25, 0.5, 0.45), "path": str(f),
                    "autoplay": True, "loop": True, "trim": (0.0, 0.0),
                    "crop": (0.0, 0.0, 0.0, 0.0), "brightness": 0.0,
                    "contrast": 0.0, "fade_in": 0.0, "fade_out": 0.0,
                    "volume": "high", "full_screen": False, "hide": False,
                    "rewind": False, "bookmarks": [], "captions": ""}]


def test_video_box_placed_on_the_drawn_page():
    from PySide6.QtCore import QRect
    from kherveslide.video_player import place
    assert place((0.25, 0.5, 0.5, 0.25), QRect(100, 0, 800, 450)) == \
        QRect(300, 225, 400, 112)


def test_pptx_video_playback_timing(tmp_path):
    from pptx import Presentation
    from kherveslide.pptx_export import set_playback
    f = tmp_path / "clip.mp4"
    f.write_bytes(b"\x00" * 64)
    prs = Presentation()
    s = prs.slides.add_slide(prs.slide_layouts[6])
    m = s.shapes.add_movie(str(f), 0, 0, 10, 10, mime_type="video/mp4")
    set_playback(s, m.shape_id, autoplay=True, loop=True, duration_ms=5000)
    from lxml import etree
    x = etree.tostring(s._element).decode()
    assert 'repeatCount="indefinite"' in x
    assert 'cmd="playFrom(0.0)"' in x and 'nodeType="mainSeq"' in x
    ids = __import__("re").findall(r'<p:cTn id="(\d+)"', x)
    assert len(ids) == len(set(ids))
    prs.save(tmp_path / "out.pptx")            # still a valid file
