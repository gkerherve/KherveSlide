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
