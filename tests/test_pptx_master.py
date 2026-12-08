"""PowerPoint import: the master's and layouts' graphics and backgrounds."""
import pytest

pptx = pytest.importorskip("pptx")


def _make(path):
    from pptx import Presentation
    from pptx.util import Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    prs = Presentation()
    lay_title, lay_body = prs.slide_layouts[0], prs.slide_layouts[1]
    s1 = prs.slides.add_slide(lay_title)
    s2 = prs.slides.add_slide(lay_body)
    s3 = prs.slides.add_slide(lay_body)
    W, H = prs.slide_width, prs.slide_height

    def moved(target, x, y, w, h, colour):
        sp = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(x), Emu(y),
                                 Emu(w), Emu(h))
        sp.fill.solid(); sp.fill.fore_color.rgb = RGBColor(*colour)
        el = sp._element
        el.getparent().remove(el)
        target.shapes._spTree.append(el)

    moved(prs.slide_master, 0, 0, W, H // 20, (0x1F, 0x6F, 0xB5))   # bar
    moved(lay_body, 0, H - H // 10, W // 2, H // 10, (0xC5, 0x5A, 0x11))
    # Slide 3 hides the background graphics, slide 2 has a green bg.
    s3._element.set("showMasterSp", "0")
    s2.background.fill.solid()
    s2.background.fill.fore_color.rgb = RGBColor(0x22, 0x88, 0x44)
    prs.save(path)


def test_master_layout_and_background(tmp_path):
    from kherveslide.pptx_import import import_pptx
    from kherveslide.model import SlideShape
    f = tmp_path / "m.pptx"
    _make(f)
    d = import_pptx(f, tmp_path / "media")
    bars = [o for o in d.master.objects if isinstance(o, SlideShape)]
    assert len(bars) == 1 and bars[0].fill.upper() == "#1F6FB5"
    assert bars[0].w == pytest.approx(1.0, abs=0.01)
    # No placeholder of the master became an object.
    assert all(isinstance(o, SlideShape) for o in d.master.objects)
    s1, s2, s3 = d.slides
    # The band is on the body layout's own master, drawn behind the
    # slides of that layout only (not copied onto each slide).
    from kherveslide.model import backdrop_of, layout_master
    band = lambda objs: [o for o in objs if isinstance(o, SlideShape)
                         and o.fill.upper() == "#C55A11"]
    assert not band(s2.objects)
    assert s1.layout != s2.layout and s2.layout == s3.layout
    assert band(layout_master(d, s2.layout).slide.objects)
    assert not band(backdrop_of(d, s1)[0])
    assert band(backdrop_of(d, s2)[0])
    assert s2.bg.upper() == "#228844"
    assert not s1.hide_master and not s2.hide_master and s3.hide_master
    # Every layout of the master came in, with its placeholders.
    assert len(d.layout_masters) == 11
    title = layout_master(d, s1.layout)
    texts = [o.text for o in title.placeholders]
    assert "Click to add title" in texts and "Click to add subtitle" in texts
    from kherveslide.templates import new_slide_of_layout
    new = new_slide_of_layout(d, s2.layout)
    assert new.layout == s2.layout and len(new.objects) >= 2
    assert any("\\item Click to add text" in o.text for o in new.objects)


def test_master_only_reads_no_slides(tmp_path):
    from kherveslide.pptx_import import import_pptx
    f = tmp_path / "m.pptx"
    _make(f)
    d = import_pptx(f, tmp_path / "media", master_only=True)
    assert len(d.master.objects) == 1
    assert len(d.slides) == 1 and not d.slides[0].objects   # an empty one


def test_new_slide_offers_only_the_presentations_own_layouts():
    from kherveslide import templates
    from kherveslide.model import Deck, LayoutMaster, Slide
    d = Deck(slides=[Slide()])
    assert "Title + content" in templates.deck_layout_names(d)
    assert templates.default_new_layout(d) == "Blank"
    d.layout_masters = [LayoutMaster(name="Title Slide"),
                        LayoutMaster(name="Content"),
                        LayoutMaster(name="Two columns IC")]
    assert templates.deck_layout_names(d) == ["Title Slide", "Content",
                                              "Two columns IC"]
    # As PowerPoint: after a title slide the next layout, else the same.
    assert templates.default_new_layout(d, "Title Slide") == "Content"
    assert templates.default_new_layout(d, "Two columns IC") == \
        "Two columns IC"
    assert templates.default_new_layout(d, "") == "Content"
    # A built-in layout's edited master alone keeps the standard list.
    d.layout_masters = [LayoutMaster(name="Title + content")]
    assert "Comparison" in templates.deck_layout_names(d)
