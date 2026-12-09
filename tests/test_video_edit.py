"""Video Format / Playback: trim, crop and corrections of a video."""
from PySide6.QtWidgets import QApplication

from kherveslide.model import (Deck, Slide, SlideVideo, deck_from_json,
                               deck_to_json, video_crop, video_trim_ms)


def test_video_edit_fields_round_trip():
    v = SlideVideo(path="a.mp4", trim_start=1.5, trim_end=7.25,
                   crop_l=0.1, crop_b=0.2, brightness=0.4, contrast=-0.2)
    back = deck_from_json(deck_to_json(Deck(slides=[Slide(objects=[v])])))
    b = back.slides[0].objects[0]
    assert (b.trim_start, b.trim_end) == (1.5, 7.25)
    assert (b.crop_l, b.crop_b, b.brightness, b.contrast) == \
        (0.1, 0.2, 0.4, -0.2)


def test_trim_and_crop_helpers():
    v = SlideVideo(trim_start=2.0, trim_end=5.0)
    assert video_trim_ms(v, 10000) == (2000, 5000)
    assert video_trim_ms(SlideVideo(), 10000) == (0, 10000)
    assert video_trim_ms(SlideVideo(trim_end=30), 10000) == (0, 10000)
    assert video_trim_ms(SlideVideo(trim_start=5, trim_end=3), 10000) \
        == (5000, 10000)
    l, t, r, b = video_crop(SlideVideo(crop_l=0.8, crop_r=0.8))
    assert l + r <= 0.9 + 1e-9


def test_cropped_poster_in_the_pdf():
    from kherveslide.serializer import serialize_deck as serialize
    v = SlideVideo(path="a.mp4", poster="p.png", crop_l=0.25)
    tex = serialize(Deck(slides=[Slide(objects=[v])]))
    assert "\\adjincludegraphics[trim={0.25\\width}" in tex
    assert "\\usepackage{adjustbox}" in tex


def test_corrections_change_the_picture():
    QApplication.instance() or QApplication([])
    from PySide6.QtGui import QColor, QImage
    from kherveslide.video_player import adjust_image
    img = QImage(4, 4, QImage.Format_ARGB32)
    img.fill(QColor(100, 100, 100))
    assert adjust_image(img, 0.5, 0).pixelColor(1, 1).red() > 150
    assert adjust_image(img, -0.5, 0).pixelColor(1, 1).red() < 70
    assert adjust_image(img, 0, 0) is img


def test_video_tabs_set_fields_undoably(monkeypatch):
    QApplication.instance() or QApplication([])
    from kherveslide import window
    monkeypatch.setattr(window, "tectonic_available", lambda: False)
    w = window.SlideWindow()
    w.slide.objects.append(SlideVideo(path="clip.mp4"))
    w._reload_scene()
    w._select_last()
    w._capture_state()
    w._vid_set(brightness=0.2, crop_l=0.1)
    v = w.slide.objects[-1]
    assert v.brightness == 0.2 and v.crop_l == 0.1
    assert w._context_kind == "video"
    w._capture_state()
    w._undo()
    assert w.slide.objects[-1].brightness == 0.0
    w.close()


def test_video_crop_and_trim_on_the_slide(monkeypatch):
    """Crop with handles on the video itself; trim markers on its bar."""
    QApplication.instance() or QApplication([])
    from PySide6.QtCore import QPointF
    from kherveslide import window
    from kherveslide.canvas import L
    monkeypatch.setattr(window, "tectonic_available", lambda: False)
    w = window.SlideWindow()
    w.slide.objects.append(SlideVideo(path="clip.mp4", w=0.5, h=0.5))
    w._reload_scene()
    w._select_last()
    it = w._sel_video()
    assert it.start_crop(None) and it.in_crop()
    assert L in it._handle_rects()
    it._crop_handle = L
    it._crop_drag(QPointF(it.pos().x() + it._rect.width() * 0.2,
                          it.pos().y()))
    it.finish_crop(True)
    assert abs(it.obj.crop_l - 0.2) < 0.01 and not it.in_crop()
    it._dur_ms = 10000
    a, b = it._trim_marks()
    assert a < b
    w.close()


def test_trim_on_the_video_itself(qtbot=None):
    """Trim Video opens a trim row on the video box, not a window;
    dragging its end marker sets the trim, deselecting closes it."""
    import pytest
    QtWidgets = pytest.importorskip("PySide6.QtWidgets")
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    from PySide6.QtCore import QPointF
    from kherveslide.canvas import VideoBoxItem
    v = SlideVideo(path="a.mp4", x=0.1, y=0.1, w=0.5, h=0.5)
    item = VideoBoxItem(v, 960, 540)
    item._dur_ms = 10000
    item._probe = False
    item.start_trim()
    assert item.trimming and item._bar_full()
    row, strip, done = item._trim_parts()
    assert item._bar_rect().top() >= item._rect.bottom()   # bar under it
    assert row.top() >= item._bar_rect().bottom()        # trim under that
    assert row.height() <= item._bar_rect().height()
    item._trim_drag = "end"

    class E:
        def pos(self):
            return QPointF(strip.left() + strip.width() * 0.5,
                           strip.center().y())
        def accept(self):
            pass
    item.mouseMoveEvent(E())
    assert abs(v.trim_end - 5.0) < 0.05
    item.finish_trim()
    assert not item.trimming


def test_playback_fields_round_trip_and_helpers():
    from kherveslide.model import (video_fade, parse_captions, caption_at,
                                   Deck, Slide)
    from kherveslide.serializer import serialize_deck
    v = SlideVideo(path="a.mp4", fade_in=1.0, fade_out=2.0, volume="low",
                   full_screen=True, hide=True, rewind=True,
                   bookmarks=[3.0, 1.5], captions="c.vtt")
    d = Deck(slides=[Slide(objects=[v])])
    b = deck_from_json(deck_to_json(d)).slides[0].objects[0]
    assert (b.fade_in, b.fade_out, b.volume) == (1.0, 2.0, "low")
    assert b.full_screen and b.hide and b.rewind
    assert b.bookmarks == [1.5, 3.0] and b.captions == "c.vtt"
    assert video_fade(v, 500, 0, 10000) == 0.5
    assert video_fade(v, 9000, 0, 10000) == 0.5
    assert video_fade(v, 5000, 0, 10000) == 1.0
    cues = parse_captions("1\n00:00:01,000 --> 00:00:02,000\nHi\n")
    assert caption_at(cues, 1500) == "Hi" and caption_at(cues, 2500) == ""
    # Hide During Show: nothing of it on the PDF page
    assert "a.mp4" not in serialize_deck(d)
