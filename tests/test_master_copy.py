"""The master between presentations, and templates that keep everything."""
from pathlib import Path

from kherveslide import master_copy, templates
from kherveslide.model import Deck, Slide, SlidePicture, SlideShape


def _deck(tmp_path):
    pic = tmp_path / "src" / "figures" / "logo.png"
    pic.parent.mkdir(parents=True)
    pic.write_bytes(b"\x89PNG fake logo")
    el = pic.with_name("chart_001.pdf")
    el.write_bytes(b"%PDF fake")
    el.with_suffix(".ktex.json").write_text('{"kind": "chart"}')
    master = Slide(objects=[
        SlideShape(shape="rect", x=0, y=0, w=1, h=0.05, fill="#1F6FB5"),
        SlidePicture(x=0.85, y=0.9, w=0.1, h=0.08, path=str(pic)),
        SlidePicture(x=0.1, y=0.9, w=0.1, h=0.08, path=str(el))])
    return Deck(slides=[Slide(title="One")], master=master,
                page_w_cm=25.4, page_h_cm=14.29)


def test_master_travels_with_its_files(tmp_path):
    d = _deck(tmp_path)
    text = master_copy.pack(d.master)
    dest = tmp_path / "other" / "figures"
    got = master_copy.unpack(text, dest)
    assert len(got.objects) == 3
    logo, chart = got.objects[1], got.objects[2]
    assert Path(logo.path).parent == dest
    assert Path(logo.path).read_bytes() == b"\x89PNG fake logo"
    # The kTeX element's settings come along beside its PDF.
    assert Path(chart.path).with_suffix(".ktex.json").is_file()
    # A second paste does not overwrite the first one's files.
    again = master_copy.unpack(text, dest)
    assert again.objects[1].path != logo.path


def test_template_keeps_master_size_and_pictures(tmp_path):
    d = _deck(tmp_path)
    store = templates.TemplateStore(tmp_path / "store" / "tpl.json")
    store.save_deck_as("Company", d)
    # The original files can go: the template has its own copies.
    for f in (tmp_path / "src" / "figures").iterdir():
        f.unlink()
    t = templates.TemplateStore(tmp_path / "store" / "tpl.json") \
        .instantiate("Company")
    assert t.template == "Company"
    assert len(t.master.objects) == 3
    assert t.page_w_cm == 25.4 and t.page_h_cm == 14.29
    logo = t.master.objects[1]
    assert Path(logo.path).read_bytes() == b"\x89PNG fake logo"
    folder = Path(logo.path).parent
    store.delete("Company")
    assert not folder.exists()


def test_layout_master_drawn_on_its_slides_only():
    from kherveslide.model import LayoutMaster
    from kherveslide.serializer import serialize_deck, serialize_backdrop
    band = SlideShape(shape="rect", x=0, y=0.9, w=1, h=0.1, fill="#C55A11")
    logo = SlideShape(shape="rect", x=0, y=0, w=0.1, h=0.1, fill="#1F6FB5")
    d = Deck(master=Slide(objects=[logo]),
             layout_masters=[LayoutMaster(name="Title Slide",
                                          slide=Slide(objects=[band],
                                                      bg="#EEEEEE"))],
             slides=[Slide(title="a", layout="Title Slide"),
                     Slide(title="b", layout="Blank")])
    tex = serialize_deck(d)
    frames = tex.split("% Slide ")[1:]
    assert "C55A11" in frames[0] and "C55A11" not in frames[1]
    assert "1F6FB5" in frames[0] and "1F6FB5" in frames[1]
    assert "EEEEEE" in tex                     # the layout's background
    # The layout hides the main master: its slides lose the logo only.
    d.layout_masters[0].slide.hide_master = True
    frames = serialize_deck(d).split("% Slide ")[1:]
    assert "1F6FB5" not in frames[0] and "C55A11" in frames[0]
    assert "1F6FB5" in frames[1]
    # Editing that layout's master: page 0 is a slide of it, without the
    # layout's own band (on the canvas), main master behind it.
    d.layout_masters[0].slide.hide_master = False
    bd = serialize_backdrop(d, edit_layout="Title Slide", at=0)
    assert "C55A11" not in bd and "1F6FB5" in bd


def test_master_with_layouts_travels(tmp_path):
    from kherveslide.model import LayoutMaster
    d = _deck(tmp_path)
    d.layout_masters = [LayoutMaster(
        name="Section", slide=Slide(objects=[SlidePicture(
            path=d.master.objects[1].path)]),
        placeholders=[])]
    text = master_copy.pack(d.master, None, d.layout_masters)
    master, layouts = master_copy.unpack_all(text, tmp_path / "x")
    assert len(master.objects) == 3 and layouts[0].name == "Section"
    assert Path(layouts[0].slide.objects[0].path).parent == tmp_path / "x"
