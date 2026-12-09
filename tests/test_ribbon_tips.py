from PySide6.QtWidgets import QApplication


def test_every_ribbon_button_has_long_help():
    app = QApplication.instance() or QApplication([])
    from kherveslide import ribbon_tips
    from kherveslide.corner import ribbon_tools
    from kherveslide.window import SlideWindow
    w = SlideWindow()
    rb = [v for v in vars(w).values() if type(v).__name__ == "Ribbon"][0]
    tools = ribbon_tools(rb)
    missing = [ribbon_tips.key_of(t) for t in tools
               if ribbon_tips.key_of(t) not in ribbon_tips.TIPS]
    assert not missing, missing[:10]
    ctx = [ribbon_tips.key_of(t) for t in ribbon_tools(rb, True)
           if t["where"].startswith(("Picture Format", "Box ", "Video Format",
                                    "Playback"))]
    assert len(ctx) > 25
    missing = [k for k in ctx if k not in ribbon_tips.TIPS]
    assert not missing, missing[:10]
    paste = next(t for t in tools if t["label"] == "Paste")
    tip = paste["button"].defaultAction().toolTip()
    assert "<b" in tip and "Paste" in tip and len(tip) > 150
    w.close()
    assert app


def test_tip_html_lines():
    from kherveslide.ribbon_tips import tip_html
    h = tip_html({"title": "A & B", "what": "Does x.", "latex": "\\foo"},
                 "Ctrl+K")
    assert "A &amp; B" in h and "(Ctrl+K)" in h and "In the PDF" in h
    assert "In the PDF" not in tip_html({"title": "T", "what": "w",
                                          "latex": ""})
