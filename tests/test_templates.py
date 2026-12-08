

def test_titles_are_centred_vertically_bodies_at_top():
    from kherveslide import templates
    from kherveslide.model import SlideText
    for name in templates.builtin_names():
        for s in templates.instantiate_builtin(name).slides:
            for o in s.objects:
                if isinstance(o, SlideText) and o.bold and o.font_pt >= 28:
                    assert o.valign == "middle", (name, o.text)
    body = templates._body("x")
    assert body.valign == "top"
