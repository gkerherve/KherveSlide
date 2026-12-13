"""Film "kSlide in three minutes": what it is, how it looks like PowerPoint,
why it is LaTeX underneath, and what that buys you.

    QT_QPA_PLATFORM=offscreen .venv/bin/python packaging/make_overview_video.py [out.mp4]

Everything runs offscreen with the real window, driven by real mouse
clicks (`kherveslide.tutorial_video.Recorder`); needs ffmpeg, tectonic and
macOS's `say` (voice Jamie (Premium), as the kCAD films).
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PySide6.QtCore import QPointF, QSettings  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from kherveslide import icons, latex_fonts, themes  # noqa: E402
from kherveslide.tutorial_video import Recorder  # noqa: E402
from kherveslide.welcome import LAYOUT_DEFAULT  # noqa: E402
from kherveslide.window import SlideWindow  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else (
    Path.home() / "Documents" / "kSlide Videos" / "kSlide overview.mp4")


def wait_compiled(rec, win, limit=240):
    """Film until the background compile has finished."""
    end = time.time() + limit
    rec.wait(0.5)
    while win._worker is not None and time.time() < end:
        rec.wait(0.5)
    rec.wait(0.6)


def goto(rec, win, i):
    """Click page *i* of the PDF frame (as a user picks a slide)."""
    nav = win.pdf_nav
    try:
        vp = nav.viewport() if hasattr(nav, "viewport") else nav
        win.current = i
        win._reload_all()
        rec.point_at(vp, outline=False, seconds=0.5)
    except Exception:
        win.current = i
        win._reload_all()
    rec.wait(0.4)


def box_point(win, pred):
    """The canvas item whose object passes *pred*: (viewport, its centre)."""
    from kherveslide.canvas import BoxItem
    for it in win.scene.items():
        if isinstance(it, BoxItem) and pred(it.obj):
            c = it.sceneBoundingRect().center()
            return win.view.viewport(), QPointF(win.view.mapFromScene(c))
    return None, None


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("KherveSlide")
    app.setWindowIcon(icons.app_icon())
    name = themes.resolve(QSettings("kherveDOC", "KherveSlide").value(
        "theme_name", themes.DEFAULT_THEME))
    theme = themes.apply_theme(app, name)
    latex_fonts.ensure_loaded()
    win = SlideWindow(dark=False, theme=theme)
    win.apply_layout_mode(LAYOUT_DEFAULT)
    win.resize(1720, 900)
    win.menuBar().hide()        # macOS keeps it at the top of the screen
    win.show()
    win.show_welcome()
    app.processEvents()

    OUT.parent.mkdir(parents=True, exist_ok=True)
    rec = Recorder(win, OUT)

    # ---- 1. the promise
    rec.say("This is kSlide: a slide designer that looks and works like "
            "PowerPoint, but writes LaTeX.")
    rec.title("kSlide", "Design slides like PowerPoint.\n"
              "Get a LaTeX beamer PDF.", seconds=0.5,
              kicker="Introducing")
    rec.done_talking()
    rec.say("As far as we know, nothing like it existed before. LaTeX "
            "slides meant typing code and compiling blind. PowerPoint meant "
            "giving up LaTeX's typography and equations. kSlide gives you "
            "both, in one window.")
    rec.title("Never done before", "A real drag-and-drop editor\n"
              "whose file IS LaTeX", seconds=0.5)
    rec.done_talking()

    # ---- 2. the welcome page
    rec.chapter = "Start"
    rec.say("It opens on a Welcome page, just like PowerPoint's: a blank "
            "presentation, templates, examples and your recent files.")
    rec.wait(1.0)
    rec.done_talking()

    rec.say("Let's open one of the example presentations, a startup pitch.")
    win.open_example("Startup pitch", ask=False)
    win.hide_start_page() if win.start_page_shown() else None
    rec.wait(1.0)
    wait_compiled(rec, win)
    rec.done_talking()

    # ---- 3. it looks like PowerPoint
    rec.chapter = "Looks like PowerPoint"
    rec.say("Everything is where a PowerPoint user expects it. The orange "
            "title bar, with Save, Undo and Redo.")
    rec.point_at(win._ribbon.tabBar(), outline=False)
    rec.done_talking()
    rec.say("The ribbon, with the same tabs: File, Home, Insert, Draw, "
            "Design, Slide Show and Review.")
    for tab in ("Home", "Insert", "Design"):
        try:
            bar, pt = rec.tab_point(win._ribbon, tab)
            rec.click(bar, pt, pause=0.9, outline=False)
        except KeyError:
            pass
    rec.done_talking()
    try:
        bar, pt = rec.tab_point(win._ribbon, "Home")
        rec.click(bar, pt, pause=0.3, outline=False)
    except KeyError:
        pass
    rec.say("On the left, your slides. They are not drawings: they are the "
            "pages of the real, compiled PDF.")
    rec.point_at(win._nav_panel, seconds=0.8)
    rec.wait(1.5)
    rec.done_talking()

    # ---- 4. drag, drop, type
    rec.chapter = "Drag, drop, type"
    goto(rec, win, 0)
    vp, pt = box_point(win, lambda o: "Brightpath" in getattr(o, "text", ""))
    rec.say("In the middle, the slide. Click a box to select it, and drag "
            "it where you want, with PowerPoint's smart guides.")
    if vp is not None:
        rec.click(vp, pt, outline=False)
        rec.drag(vp, pt, pt + QPointF(60, -40), seconds=1.4)
        rec.drag(vp, pt + QPointF(60, -40), pt, seconds=1.2)
    rec.done_talking()
    rec.say("Double-click to type in place. Fonts, colours, bullets, shapes, "
            "pictures, tables and charts are all one click away.")
    rec.wait(1.0)
    rec.done_talking()

    goto(rec, win, 1)
    rec.say("Every slide is free-form, like PowerPoint, and every box lands "
            "exactly where you drop it in the PDF.")
    rec.wait(2.0)
    rec.done_talking()

    # ---- 5. but it is LaTeX
    rec.chapter = "It is LaTeX"
    rec.say("Now the part that has never been done. Click Code.")
    b = rec.button_for(win.act_page_code)
    if b is not None:
        rec.click(b)
    else:
        win.act_page_code.trigger()
    rec.wait(0.5)
    rec.done_talking()
    rec.say("This is your presentation: clean beamer LaTeX, written live as "
            "you design. Each box is placed with textpos, so the PDF matches "
            "the screen to the millimetre.")
    rec.wait(2.5)
    rec.done_talking()
    rec.say("You can edit the code directly, send it to Overleaf, or hand it "
            "to a journal or a colleague. It is plain text, so it works with "
            "Git, too.")
    rec.wait(1.5)
    rec.done_talking()
    b = rec.button_for(win.act_page_visual)
    if b is not None:
        rec.click(b)
    else:
        win.act_page_visual.trigger()

    rec.say("Compiling is one click. kSlide ships its own LaTeX engine, "
            "tectonic, so there is nothing to install.")
    b = rec.button_for(win.act_force)
    if b is not None:
        rec.click(b)
    else:
        win._compile()
    wait_compiled(rec, win)
    rec.done_talking()

    # ---- 6. science
    rec.chapter = "Equations & science"
    rec.say("And because it is LaTeX, equations are real LaTeX equations, "
            "perfect for a thesis defence like this one.")
    win.open_example("Thesis defence", ask=False)
    rec.wait(0.8)
    wait_compiled(rec, win)
    for i in range(1, min(4, len(win.deck.slides))):
        goto(rec, win, i)
        rec.wait(1.2)
    rec.done_talking()
    rec.say("The Insert, Math and Science tabs add equations, chemistry, "
            "timelines, Gantt charts, circuits, crystal structures and more "
            "than a hundred other elements, all typeset by LaTeX.")
    for tab in ("Insert", "Math", "Science"):
        try:
            bar, pt = rec.tab_point(win._ribbon, tab)
            rec.click(bar, pt, pause=1.2, outline=False)
        except KeyError:
            pass
    rec.done_talking()

    # ---- 7. themes
    rec.chapter = "Themes"
    rec.say("Design themes work like PowerPoint's: thirty-seven of them, "
            "light and dark, applied to every slide in one click.")
    try:
        bar, pt = rec.tab_point(win._ribbon, "Design")
        rec.click(bar, pt, pause=1.5, outline=False)
    except KeyError:
        pass
    rec.done_talking()
    rec.chapter = ""

    # ---- 8. why it matters
    rec.bullets("Why kSlide?", [
        ("Feels like PowerPoint",
         "First, it feels like PowerPoint. No code to learn: drag, drop "
         "and type."),
        ("Real LaTeX underneath",
         "Second, the result is real LaTeX: beautiful typography and "
         "perfect equations."),
        ("What you see is the PDF",
         "Third, what you see is the PDF. The slides on the left are the "
         "compiled pages."),
        ("Portable, open, plain text",
         "Fourth, your file is plain text. Edit it, version it with Git, "
         "share it on Overleaf."),
        ("Everything included",
         "And everything is included: the LaTeX engine, the fonts, the "
         "themes and the examples."),
    ])

    rec.say("kSlide. The ease of PowerPoint, the quality of LaTeX. Free, "
            "on Windows, macOS and Linux.")
    rec.title("kSlide", "The ease of PowerPoint.\nThe quality of LaTeX.",
              seconds=0.5)
    rec.done_talking()
    info = rec.finish()
    print(info)
    win.close()


if __name__ == "__main__":
    main()
