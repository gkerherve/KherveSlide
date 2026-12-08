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
    band = lambda s: [o for o in s.objects if isinstance(o, SlideShape)
                      and o.fill.upper() == "#C55A11"]
    assert not band(s1) and band(s2) and band(s3)
    assert s2.bg.upper() == "#228844"
    assert not s1.hide_master and not s2.hide_master and s3.hide_master


def test_master_only_reads_no_slides(tmp_path):
    from kherveslide.pptx_import import import_pptx
    f = tmp_path / "m.pptx"
    _make(f)
    d = import_pptx(f, tmp_path / "media", master_only=True)
    assert len(d.master.objects) == 1
    assert len(d.slides) == 1 and not d.slides[0].objects   # an empty one
