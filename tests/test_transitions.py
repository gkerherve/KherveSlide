"""Transitions: slide fields, the PDF's \\trans… lines, and the frames."""
from kherveslide.model import (Deck, Slide, TRANSITIONS, deck_from_json,
                               deck_to_json, transition_of)
from kherveslide.serializer import serialize_deck, transition_lines


def test_transition_round_trip_and_cleaning():
    d = Deck(slides=[Slide(transition="wipe", trans_option="From Top",
                           trans_duration=2.0, advance_click=False,
                           advance_after=4.5)])
    s = deck_from_json(deck_to_json(d)).slides[0]
    assert (s.transition, s.trans_option, s.trans_duration) == (
        "wipe", "From Top", 2.0)
    assert not s.advance_click and s.advance_after == 4.5
    assert transition_of(Slide(transition="nope")) == ("", "", 0.0)
    assert transition_of(Slide(transition="push", trans_option="x"))[1] \
        == "From Right"


def test_every_transition_writes_beamer():
    for k, (_n, opts) in TRANSITIONS.items():
        for o in opts or [""]:
            lines = transition_lines(Slide(transition=k, trans_option=o))
            assert len(lines) == 1 and lines[0].startswith("\\trans")
    assert transition_lines(Slide()) == []
    tex = serialize_deck(Deck(slides=[Slide(
        transition="push", trans_option="From Left", advance_after=3)]))
    assert "\\transpush[duration=1,direction=0]" in tex
    assert "\\transduration{3}" in tex


def test_frames_paint():
    import pytest
    pytest.importorskip("PySide6.QtWidgets")
    from PySide6.QtWidgets import QApplication
    from PySide6.QtCore import QRect
    from PySide6.QtGui import QColor, QPainter, QPixmap
    QApplication.instance() or QApplication([])
    from kherveslide.slideshow import paint_transition
    old, new = QPixmap(80, 45), QPixmap(80, 45)
    old.fill(QColor("red"))
    new.fill(QColor("blue"))
    for k, (_n, opts) in TRANSITIONS.items():
        for t in (0.0, 0.5, 1.0):
            out = QPixmap(80, 45)
            p = QPainter(out)
            paint_transition(p, k, opts[0] if opts else "", t, old, new,
                             QRect(0, 0, 80, 45))
            p.end()
            if t == 1.0:
                assert out.toImage().pixelColor(40, 22) == QColor("blue"), k
