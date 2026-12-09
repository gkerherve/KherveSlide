"""The tools kSlide exposes to Claude (or any MCP client).

`TOOLS` is the schema table the stdio server advertises; `ToolExecutor`
runs one tool against a live `SlideWindow` on the GUI thread (the bridge
calls it from Qt's event loop). Every tool returns a plain dict; a dict
with an "error" key is reported to the client as a failed call.

Slides are addressed by 0-based index and the objects on a slide by their
0-based stacking index (0 = bottom). Geometry is the deck model's own:
x, y, w, h as fractions (0..1) of the slide, (x, y) the top-left corner.
Every edit goes through the window's normal change path, so it shows
live, lands in the LaTeX and is one Ctrl+Z (see mcp_bridge).
"""
from __future__ import annotations

import base64
import shutil
import threading
import time
from dataclasses import fields
from pathlib import Path

_INT = {"type": "integer"}
_NUM = {"type": "number"}
_STR = {"type": "string"}
_BOOL = {"type": "boolean"}
_GEOM = {"x": _NUM, "y": _NUM, "w": _NUM, "h": _NUM}


def _obj(props: dict, required: list[str] | None = None) -> dict:
    return {"type": "object", "properties": props,
            "required": required or [], "additionalProperties": False}


TOOLS: list[dict] = [
    # ── reading ──────────────────────────────────────────────────
    {"name": "get_presentation_info",
     "description": "Title, author, file, aspect ratio, theme, slide "
                    "count, header / footer slots, slide numbering, "
                    "whether there are unsaved changes. Call this first.",
     "input_schema": _obj({})},
    {"name": "list_slides",
     "description": "Every slide with its index, frame title and a short "
                    "summary of its objects.",
     "input_schema": _obj({})},
    {"name": "get_slide",
     "description": "All objects on one slide (stacking order, bottom "
                    "first) with every property: kind, x/y/w/h fractions, "
                    "text (LaTeX), font size, colours…",
     "input_schema": _obj({"slide": _INT}, ["slide"])},
    {"name": "get_latex",
     "description": "The complete beamer .tex the presentation compiles "
                    "from.",
     "input_schema": _obj({"max_chars": _INT})},
    {"name": "render_slide",
     "description": "Compile and return one slide as a PNG image, exactly "
                    "as the PDF shows it. Use it to check your work.",
     "input_schema": _obj({"slide": _INT, "width": _INT}, ["slide"])},
    # ── slides ───────────────────────────────────────────────────
    {"name": "add_slide",
     "description": "Insert a slide after `after` (default: at the end), "
                    "optionally from a layout (see list_layouts) and with "
                    "a frame title. Returns its index.",
     "input_schema": _obj({"after": _INT, "layout": _STR, "title": _STR})},
    {"name": "list_layouts",
     "description": "Slide layout names for add_slide / set_slide.",
     "input_schema": _obj({})},
    {"name": "set_slide",
     "description": "Change a slide's frame title, background colour "
                    "(#RRGGBB, \"\" = theme) or replace its content with a "
                    "layout.",
     "input_schema": _obj({"slide": _INT, "title": _STR, "background": _STR,
                           "layout": _STR}, ["slide"])},
    {"name": "delete_slide", "description": "Remove a slide.",
     "input_schema": _obj({"slide": _INT}, ["slide"])},
    {"name": "duplicate_slide", "description": "Copy a slide just after it.",
     "input_schema": _obj({"slide": _INT}, ["slide"])},
    {"name": "move_slide", "description": "Move a slide to a new index.",
     "input_schema": _obj({"slide": _INT, "to": _INT}, ["slide", "to"])},
    # ── objects ──────────────────────────────────────────────────
    {"name": "add_text",
     "description": "Add a text box. `text` is LaTeX: plain text, "
                    "$maths$, \\textbf{}, and bullet lists as "
                    "\\begin{itemize} / \\item lines (one per line). "
                    "block: \"\" | block | alertblock | exampleblock | "
                    "theorem… for a titled beamer block. Free placement "
                    "at x, y unless locked=true (beamer flows it).",
     "input_schema": _obj({"slide": _INT, "text": _STR, **_GEOM,
                           "font_pt": _INT, "bold": _BOOL, "italic": _BOOL,
                           "color": _STR, "align": {"type": "string",
                           "enum": ["left", "center", "right"]},
                           "fill": _STR, "border_color": _STR,
                           "block": _STR, "block_title": _STR,
                           "locked": _BOOL}, ["slide", "text"])},
    {"name": "add_equation",
     "description": "Add a displayed equation; `latex` is the maths alone "
                    "(no $ or \\[ \\]).",
     "input_schema": _obj({"slide": _INT, "latex": _STR, **_GEOM,
                           "font_pt": _INT}, ["slide", "latex"])},
    {"name": "add_picture",
     "description": "Add an image (png / jpg / pdf) from a file path.",
     "input_schema": _obj({"slide": _INT, "path": _STR, **_GEOM},
                          ["slide", "path"])},
    {"name": "add_video",
     "description": "Add a video (mp4 / mov / …) from a file path. Its "
                    "playback (autoplay, loop, trim_start / trim_end "
                    "seconds, fade_in / fade_out, volume low|medium|high|"
                    "mute, full_screen, hide, rewind, bookmarks, captions "
                    ".vtt/.srt path, crop_l/t/r/b, brightness, contrast, "
                    "poster image) is changed with update_object.",
     "input_schema": _obj({"slide": _INT, "path": _STR, "poster": _STR,
                           "autoplay": {"type": "boolean"},
                           "loop": {"type": "boolean"}, **_GEOM},
                          ["slide", "path"])},
    {"name": "list_transitions",
     "description": "The slide transitions (PowerPoint's) and each one's "
                    "Effect Options, for set_transition.",
     "input_schema": _obj({})},
    {"name": "set_transition",
     "description": "Give a slide (or every slide with all=true) a "
                    "transition: kind from list_transitions (\"\" or "
                    "\"none\" removes it), option (its Effect Options, "
                    "e.g. \"From Left\"), duration in seconds, and "
                    "Advance Slide: advance_click (a click moves on) and "
                    "advance_after seconds (0 = not by itself). Omitted "
                    "fields stay as they are.",
     "input_schema": _obj({"slide": _INT, "all": {"type": "boolean"},
                           "kind": _STR, "option": _STR,
                           "duration": {"type": "number"},
                           "advance_click": {"type": "boolean"},
                           "advance_after": {"type": "number"}})},
    {"name": "add_shape",
     "description": "Add a vector shape: rect, rounded_rect, ellipse, "
                    "circle, triangle, diamond, hexagon, star5, "
                    "arrow_right, chevron, speech… with fill / border.",
     "input_schema": _obj({"slide": _INT, "shape": _STR, **_GEOM,
                           "fill": _STR, "border_color": _STR,
                           "border_width": _NUM, "opacity": _NUM},
                          ["slide", "shape"])},
    {"name": "add_line",
     "description": "Add a line or arrow from (x1, y1) to (x2, y2), "
                    "fractions of the slide.",
     "input_schema": _obj({"slide": _INT, "x1": _NUM, "y1": _NUM,
                           "x2": _NUM, "y2": _NUM, "color": _STR,
                           "width_pt": _NUM, "arrow_end": _BOOL,
                           "arrow_start": _BOOL,
                           "style": {"type": "string",
                                     "enum": ["solid", "dashed", "dotted"]}},
                          ["slide", "x1", "y1", "x2", "y2"])},
    {"name": "add_table",
     "description": "Add a table; rows is a list of rows of cell strings "
                    "(LaTeX allowed); the first row is the header.",
     "input_schema": _obj({"slide": _INT, "rows": {
         "type": "array", "items": {"type": "array", "items": _STR}},
         **_GEOM, "font_pt": _INT, "caption": _STR}, ["slide", "rows"])},
    {"name": "update_object",
     "description": "Change any properties of an object (names as "
                    "get_slide shows them), e.g. {\"text\": …, \"x\": 0.1, "
                    "\"font_pt\": 24, \"color\": \"#003E74\"}.",
     "input_schema": _obj({"slide": _INT, "index": _INT,
                           "changes": {"type": "object"}},
                          ["slide", "index", "changes"])},
    {"name": "delete_object", "description": "Remove an object.",
     "input_schema": _obj({"slide": _INT, "index": _INT},
                          ["slide", "index"])},
    {"name": "arrange_object",
     "description": "Restack an object: front, back, raise or lower.",
     "input_schema": _obj({"slide": _INT, "index": _INT, "how": {
         "type": "string", "enum": ["front", "back", "raise", "lower"]}},
         ["slide", "index", "how"])},
    # ── presentation ─────────────────────────────────────────────
    {"name": "set_presentation",
     "description": "Title, author, aspect (169, 1610, 43, 32, 54, 141), "
                    "slide numbers (none | number | of_total), theme "
                    "decorations, navigation symbols, and the header / "
                    "footer slots (LaTeX, e.g. \\insertframenumber, "
                    "\\today, \\insertauthor).",
     "input_schema": _obj({"title": _STR, "author": _STR, "aspect": _STR,
                           "page_number": {"type": "string", "enum": [
                               "none", "number", "of_total"]},
                           "decorations": _BOOL, "nav_symbols": _BOOL,
                           "header": _STR, "foot_left": _STR,
                           "foot_center": _STR, "foot_right": _STR})},
    # ── themes ───────────────────────────────────────────────────
    {"name": "list_themes",
     "description": "The slide themes (Light — PowerPoint's own look — "
                    "and Dark), the templates, the example presentations, "
                    "the typefaces and the slide layouts.",
     "input_schema": _obj({})},
    {"name": "get_theme",
     "description": "The presentation's slide theme (Light, Dark, Slate, Ocean…) and "
                    "its colours.",
     "input_schema": _obj({})},
    {"name": "set_theme",
     "description": "Switch the whole presentation to a slide theme "
                    "(list_themes names them).",
     "input_schema": _obj({"theme": {"type": "string",
                                     "enum": list(__import__("kherveslide.model", fromlist=["x"]).SLIDE_THEMES)}},
                          ["theme"])},
    # ── build & files ────────────────────────────────────────────
    {"name": "compile",
     "description": "Compile to PDF now; returns success and any LaTeX "
                    "errors. The PDF panel updates.",
     "input_schema": _obj({})},
    {"name": "save_presentation",
     "description": "Save (to its file, or to `path`, a .kslide file).",
     "input_schema": _obj({"path": _STR})},
    {"name": "open_presentation",
     "description": "Open a .kslide file. Refuses to drop unsaved work "
                    "unless discard_unsaved_changes is true.",
     "input_schema": _obj({"path": _STR, "discard_unsaved_changes": _BOOL},
                          ["path"])},
    {"name": "new_presentation",
     "description": "Start a new presentation from a template, or open "
                    "one of the example presentations (see list_themes → "
                    "templates / examples) — good models of what a "
                    "finished deck looks like. Refuses to drop unsaved "
                    "work unless discard_unsaved_changes is true.",
     "input_schema": _obj({"template": _STR, "example": _STR,
                           "discard_unsaved_changes": _BOOL})},
    {"name": "export_pdf", "description": "Compile and save the PDF.",
     "input_schema": _obj({"path": _STR}, ["path"])},
    {"name": "undo", "description": "Undo the last change.",
     "input_schema": _obj({})},
]

READ_ONLY_TOOLS = frozenset({
    "get_presentation_info", "list_slides", "get_slide", "get_latex",
    "render_slide", "list_layouts", "list_themes", "get_theme",
    "list_transitions",
})
# Tools that don't change the presentation (no undo snapshot needed).
NO_UNDO_BLOCK_TOOLS = READ_ONLY_TOOLS | {
    "compile", "save_presentation", "export_pdf", "undo",
}
# Tools that read or write a path the client chooses.
PATH_TOOLS = frozenset({
    "open_presentation", "export_pdf", "add_picture", "add_video",
})

_KINDS = {"SlideText": "text", "SlidePicture": "picture",
          "SlideTable": "table", "SlideLine": "line", "SlideShape": "shape",
          "SlideVideo": "video"}


class ToolError(Exception):
    pass


class ToolExecutor:
    """Runs tools against a live SlideWindow (GUI thread)."""

    def __init__(self, window):
        self._w = window

    # ---------------------------------------------------------- plumbing
    def execute(self, name: str, tool_input: dict) -> dict:
        fn = getattr(self, f"_t_{name}", None)
        if fn is None:
            return {"error": f"Unknown tool {name!r}"}
        try:
            return fn(**(tool_input or {}))
        except ToolError as exc:
            return {"error": str(exc)}
        except TypeError as exc:
            return {"error": f"Bad arguments for {name}: {exc}"}

    @property
    def deck(self):
        return self._w.deck

    def _slide(self, i):
        if not isinstance(i, int) or not 0 <= i < len(self.deck.slides):
            raise ToolError(f"No slide {i}; there are "
                            f"{len(self.deck.slides)} (0-based).")
        return self.deck.slides[i]

    def _object(self, s, i):
        objs = self._slide(s).objects
        if not isinstance(i, int) or not 0 <= i < len(objs):
            raise ToolError(f"No object {i} on slide {s}; it has "
                            f"{len(objs)}.")
        return objs[i]

    def _show(self, slide_index: int | None = None) -> None:
        """Push a change through the window's normal change path (live
        canvas, thumbnails, LaTeX, undo snapshot)."""
        if slide_index is not None:
            self._w.current = max(0, min(slide_index,
                                         len(self.deck.slides) - 1))
        self._w.current = min(self._w.current, len(self.deck.slides) - 1)
        self._w._reload_all()

    @staticmethod
    def _describe(obj, index: int) -> dict:
        from .model import object_to_dict
        d = object_to_dict(obj)
        d.pop("type", None)
        return {"index": index, "kind": _KINDS.get(type(obj).__name__,
                                                   type(obj).__name__), **d}

    def _place(self, obj, geom: dict) -> None:
        for k in ("x", "y", "w", "h"):
            v = geom.get(k)
            if v is not None:
                setattr(obj, k, float(v))

    def _add(self, slide: int, obj) -> dict:
        s = self._slide(slide)
        s.objects.append(obj)
        self._show(slide)
        return {"ok": True, "slide": slide, "index": len(s.objects) - 1}

    def _compile_sync(self, timeout: float = 300.0):
        """Compile the presentation on a worker thread while keeping the
        UI responsive; returns the CompileResult."""
        from PySide6.QtCore import QEventLoop
        from PySide6.QtWidgets import QApplication
        from .compiler import compile_tex, tectonic_available
        import tempfile
        if not tectonic_available():
            raise ToolError("LaTeX (tectonic) is not available here.")
        tex = self._w.latex_view.source()
        src = self._w.path.parent if self._w.path else None
        box: dict = {}

        def run():
            box["r"] = compile_tex(
                tex, Path(tempfile.gettempdir()) / "kherveslide_mcp",
                "slides", source_dir=src)
        t = threading.Thread(target=run, daemon=True)
        t.start()
        end = time.time() + timeout
        while t.is_alive() and time.time() < end:
            QApplication.processEvents(QEventLoop.AllEvents, 50)
            t.join(0.02)
        if "r" not in box:
            raise ToolError("Compile timed out.")
        return box["r"]

    # ----------------------------------------------------------- reading
    def _t_get_presentation_info(self):
        d = self.deck
        return {
            "title": d.title, "author": d.author,
            "file": str(self._w.path) if self._w.path else None,
            "aspect": d.aspect, "slides": len(d.slides),
            "current_slide": self._w.current,
            "theme": d.theme,
            "decorations": not d.plain_frames,
            "page_number": d.page_number, "nav_symbols": d.nav_symbols,
            "header": d.header, "foot_left": d.foot_left,
            "foot_center": d.foot_center, "foot_right": d.foot_right,
            "unsaved_changes": self._w.has_unsaved_changes(),
            "layout_mode": self._w._layout_mode,
        }

    def _t_list_slides(self):
        out = []
        for i, s in enumerate(self.deck.slides):
            parts = []
            for o in s.objects:
                kind = _KINDS.get(type(o).__name__, "object")
                text = getattr(o, "text", "") or ""
                preview = " ".join(text.split())[:50]
                parts.append(f"{kind}: {preview}" if preview else kind)
            out.append({"index": i, "title": s.title,
                        "background": s.bg,
                        "transition": s.transition or "none",
                        "objects": parts})
        return {"slides": out}

    def _t_get_slide(self, slide: int):
        s = self._slide(slide)
        return {"slide": slide, "title": s.title, "background": s.bg,
                "transition": self._transition(s),
                "objects": [self._describe(o, i)
                            for i, o in enumerate(s.objects)]}

    def _t_get_latex(self, max_chars: int = 60000):
        src = self._w.latex_view.source()
        return {"latex": src[:max(1000, int(max_chars))],
                "truncated": len(src) > max_chars}

    def _t_render_slide(self, slide: int, width: int = 1100):
        self._slide(slide)
        r = self._compile_sync()
        if not (r.ok and r.pdf_path):
            return {"error": "Compile failed: "
                             + _errors(r.log)[:1500]}
        import pymupdf
        with pymupdf.open(r.pdf_path) as doc:
            if slide >= doc.page_count:
                raise ToolError("That slide has no page in the PDF.")
            page = doc[slide]
            z = max(200, min(2000, int(width))) / page.rect.width
            png = page.get_pixmap(matrix=pymupdf.Matrix(z, z),
                                  alpha=False).tobytes("png")
        return {"slide": slide,
                "image_png_base64": base64.b64encode(png).decode("ascii")}

    def _t_list_layouts(self):
        from . import templates
        return {"layouts": templates.slide_layout_names()}

    # ------------------------------------------------------------ slides
    def _t_add_slide(self, after: int | None = None, layout: str = "",
                     title: str = ""):
        from . import templates
        from .model import Slide
        if layout:
            if layout not in templates.slide_layout_names():
                raise ToolError(f"Unknown layout {layout!r}; see "
                                "list_layouts.")
            new = templates.instantiate_slide_layout(layout)
        else:
            new = Slide()
        if title:
            new.title = title
        at = len(self.deck.slides) if after is None else \
            max(0, min(len(self.deck.slides), int(after) + 1))
        self.deck.slides.insert(at, new)
        self._show(at)
        return {"ok": True, "index": at}

    def _t_set_slide(self, slide: int, title: str | None = None,
                     background: str | None = None, layout: str = ""):
        from . import templates
        s = self._slide(slide)
        if layout:
            if layout not in templates.slide_layout_names():
                raise ToolError(f"Unknown layout {layout!r}.")
            s.objects = templates.instantiate_slide_layout(layout).objects
        if title is not None:
            s.title = title
        if background is not None:
            s.bg = background
        self._show(slide)
        return {"ok": True}

    def _t_delete_slide(self, slide: int):
        self._slide(slide)
        if len(self.deck.slides) == 1:
            raise ToolError("A presentation needs at least one slide.")
        del self.deck.slides[slide]
        self._show(min(slide, len(self.deck.slides) - 1))
        return {"ok": True, "slides": len(self.deck.slides)}

    def _t_duplicate_slide(self, slide: int):
        from .model import deck_from_json, deck_to_json, Deck
        s = self._slide(slide)
        copy = deck_from_json(deck_to_json(Deck(slides=[s]))).slides[0]
        self.deck.slides.insert(slide + 1, copy)
        self._show(slide + 1)
        return {"ok": True, "index": slide + 1}

    def _t_move_slide(self, slide: int, to: int):
        s = self._slide(slide)
        to = max(0, min(len(self.deck.slides) - 1, int(to)))
        self.deck.slides.pop(slide)
        self.deck.slides.insert(to, s)
        self._show(to)
        return {"ok": True, "index": to}

    # ----------------------------------------------------------- objects
    def _t_add_text(self, slide: int, text: str, x=None, y=None, w=None,
                    h=None, font_pt: int = 20, bold: bool = False,
                    italic: bool = False, color: str = "#000000",
                    align: str = "left", fill: str = "",
                    border_color: str = "", block: str = "",
                    block_title: str = "", locked: bool = False):
        from .model import SlideText
        obj = SlideText(text=text, font_pt=int(font_pt), bold=bold,
                        italic=italic, color=color, align=align, fill=fill,
                        border_color=border_color, block=block,
                        block_title=block_title, locked=locked,
                        x=0.08, y=0.25, w=0.84, h=0.2)
        self._place(obj, {"x": x, "y": y, "w": w, "h": h})
        return self._add(slide, obj)

    def _t_add_equation(self, slide: int, latex: str, x=None, y=None,
                        w=None, h=None, font_pt: int = 24):
        from .model import SlideText
        obj = SlideText(text=f"\\[{latex.strip()}\\]", font_pt=int(font_pt),
                        align="center", locked=False,
                        x=0.2, y=0.4, w=0.6, h=0.15)
        self._place(obj, {"x": x, "y": y, "w": w, "h": h})
        return self._add(slide, obj)

    def _t_add_picture(self, slide: int, path: str, x=None, y=None,
                       w=None, h=None):
        from .model import SlidePicture
        p = Path(path).expanduser()
        if not p.exists():
            raise ToolError(f"No such file: {p}")
        obj = SlidePicture(path=str(p), locked=False,
                           x=0.3, y=0.3, w=0.4, h=0.4)
        self._place(obj, {"x": x, "y": y, "w": w, "h": h})
        return self._add(slide, obj)

    def _t_add_video(self, slide: int, path: str, poster: str = "",
                     autoplay: bool = False, loop: bool = False, x=None,
                     y=None, w=None, h=None):
        from .model import SlideVideo
        p = Path(path).expanduser()
        if not p.exists():
            raise ToolError(f"No such file: {p}")
        if poster and not Path(poster).expanduser().exists():
            raise ToolError(f"No such poster image: {poster}")
        obj = SlideVideo(path=str(p), poster=str(Path(poster).expanduser())
                         if poster else "", autoplay=bool(autoplay),
                         loop=bool(loop))
        self._place(obj, {"x": x, "y": y, "w": w, "h": h})
        return self._add(slide, obj)

    def _t_list_transitions(self):
        from .model import TRANSITIONS
        return {"transitions": [{"kind": k, "name": n, "options": o}
                                for k, (n, o) in TRANSITIONS.items()]}

    def _t_set_transition(self, slide: int | None = None, all: bool = False,
                          kind: str | None = None, option: str | None = None,
                          duration=None, advance_click=None,
                          advance_after=None):
        from .model import TRANSITIONS
        if kind is not None:
            kind = kind.strip().lower()
            names = {n.lower(): k for k, (n, _o) in TRANSITIONS.items()}
            kind = "" if kind in ("", "none") else names.get(kind, kind)
            if kind and kind not in TRANSITIONS:
                raise ToolError(f"Unknown transition {kind!r}; one of "
                                f"{sorted(TRANSITIONS)}")
        if all:
            targets = list(range(len(self.deck.slides)))
        else:
            if slide is None:
                slide = self._w.current
            self._slide(slide)
            targets = [slide]
        for i in targets:
            s = self.deck.slides[i]
            if kind is not None:
                s.transition = kind
            opts = TRANSITIONS.get(s.transition, ("", []))[1]
            if option is not None:
                match = [o for o in opts if o.lower() == option.lower()]
                if opts and not match:
                    raise ToolError(f"{s.transition} has the options {opts}")
                s.trans_option = match[0] if match else ""
            elif s.trans_option not in opts:
                s.trans_option = opts[0] if opts else ""
            if duration is not None:
                s.trans_duration = min(10.0, max(0.1, float(duration)))
            if advance_click is not None:
                s.advance_click = bool(advance_click)
            if advance_after is not None:
                s.advance_after = max(0.0, float(advance_after))
        self._show(targets[0] if len(targets) == 1 else None)
        return {"ok": True, "slides": targets,
                "transition": self._transition(self.deck.slides[targets[0]])}

    @staticmethod
    def _transition(s) -> dict:
        return {"kind": s.transition or "none", "option": s.trans_option,
                "duration": s.trans_duration,
                "advance_click": s.advance_click,
                "advance_after": s.advance_after}

    def _t_add_shape(self, slide: int, shape: str, x=None, y=None, w=None,
                     h=None, fill: str = "", border_color: str = "#000000",
                     border_width: float = 1.5, opacity: float = 1.0):
        from . import shapes as _shapes
        from .model import SlideShape
        if shape not in _shapes.ALL:
            raise ToolError(f"Unknown shape {shape!r}; one of "
                            f"{_shapes.ALL}")
        obj = SlideShape(shape=shape, fill=fill, border_color=border_color,
                         border_width=float(border_width),
                         opacity=float(opacity))
        self._place(obj, {"x": x, "y": y, "w": w, "h": h})
        return self._add(slide, obj)

    def _t_add_line(self, slide: int, x1: float, y1: float, x2: float,
                    y2: float, color: str = "#000000", width_pt: float = 1.5,
                    arrow_end: bool = False, arrow_start: bool = False,
                    style: str = "solid"):
        from .model import SlideLine
        # A line runs along its box's diagonal from (x, y) to (x+w, y+h).
        obj = SlideLine(x=float(x1), y=float(y1), w=float(x2) - float(x1),
                        h=float(y2) - float(y1), color=color,
                        width_pt=float(width_pt), arrow_end=arrow_end,
                        arrow_start=arrow_start, style=style)
        return self._add(slide, obj)

    def _t_add_table(self, slide: int, rows: list, x=None, y=None, w=None,
                     h=None, font_pt: int = 16, caption: str = ""):
        from .model import SlideTable
        if not rows or not all(isinstance(r, list) for r in rows):
            raise ToolError("rows must be a list of lists of strings.")
        width = max(len(r) for r in rows)
        grid = [[str(c) for c in r] + [""] * (width - len(r)) for r in rows]
        obj = SlideTable(rows=grid, font_pt=int(font_pt), caption=caption,
                         locked=False, x=0.1, y=0.3, w=0.8,
                         h=min(0.6, 0.08 * len(grid)))
        self._place(obj, {"x": x, "y": y, "w": w, "h": h})
        return self._add(slide, obj)

    def _t_update_object(self, slide: int, index: int, changes: dict):
        obj = self._object(slide, index)
        names = {f.name: f for f in fields(obj)}
        bad = [k for k in changes if k not in names or k == "type"]
        if bad:
            raise ToolError(f"Unknown properties {bad}; this "
                            f"{_KINDS.get(type(obj).__name__)} has "
                            f"{sorted(n for n in names if n != 'type')}")
        for k, v in changes.items():
            cur = getattr(obj, k)
            try:
                if isinstance(cur, bool):
                    v = bool(v)
                elif isinstance(cur, int) and not isinstance(cur, bool):
                    v = int(v)
                elif isinstance(cur, float):
                    v = float(v)
                elif isinstance(cur, str):
                    v = str(v)
            except (TypeError, ValueError):
                raise ToolError(f"{k} expects {type(cur).__name__}")
            setattr(obj, k, v)
        self._show(slide)
        return {"ok": True, "object": self._describe(obj, index)}

    def _t_delete_object(self, slide: int, index: int):
        self._object(slide, index)
        del self.deck.slides[slide].objects[index]
        self._show(slide)
        return {"ok": True}

    def _t_arrange_object(self, slide: int, index: int, how: str):
        from .model import lower_object, raise_object, to_back, to_front
        self._object(slide, index)
        fn = {"front": to_front, "back": to_back, "raise": raise_object,
              "lower": lower_object}.get(how)
        if fn is None:
            raise ToolError("how must be front, back, raise or lower.")
        new = fn(self.deck.slides[slide], index)
        self._show(slide)
        return {"ok": True, "index": new}

    # ------------------------------------------------------ presentation
    def _t_set_presentation(self, title=None, author=None, aspect=None,
                            page_number=None, decorations=None,
                            nav_symbols=None, header=None, foot_left=None,
                            foot_center=None, foot_right=None):
        d = self.deck
        if aspect is not None and aspect not in (
                "169", "1610", "43", "32", "54", "141"):
            raise ToolError("aspect must be 169, 1610, 43, 32, 54 or 141.")
        for attr, val in (("title", title), ("author", author),
                          ("aspect", aspect), ("page_number", page_number),
                          ("nav_symbols", nav_symbols), ("header", header),
                          ("foot_left", foot_left),
                          ("foot_center", foot_center),
                          ("foot_right", foot_right)):
            if val is not None:
                setattr(d, attr, val)
        if decorations is not None:
            d.plain_frames = not decorations
        self._show()
        self._w._sync_top_fields()
        return {"ok": True}

    # ------------------------------------------------------------ themes
    def _t_list_themes(self):
        from . import templates
        from .examples import EXAMPLES
        from .model import SLIDE_THEMES
        from .serializer import FONT_FAMILIES
        return {
            "themes": {n: dict(c) for n, c in SLIDE_THEMES.items()},
            "templates": self._w.store.all_names(),
            "examples": {n: d for n, d, _f in EXAMPLES},
            "typefaces": {"": "Latin Modern Sans (default)",
                          **{k: v[0] for k, v in FONT_FAMILIES.items()}},
            "layouts": templates.slide_layout_names(),
        }

    def _t_get_theme(self):
        from .model import theme_colours
        d = self.deck
        return {"theme": d.theme, "colours": dict(theme_colours(d)),
                "decorations": not d.plain_frames}

    def _t_set_theme(self, theme: str):
        from .model import SLIDE_THEMES, slide_theme
        if theme.strip().lower() not in {n.lower() for n in SLIDE_THEMES}:
            raise ToolError("The themes are " + ", ".join(SLIDE_THEMES)
                            + ".")
        self.deck.theme = slide_theme(theme)
        self._w._sync_theme_menus()
        self._show()
        return {"ok": True, "theme": self.deck.theme}

    # ------------------------------------------------------ build & files
    def _t_compile(self):
        r = self._compile_sync()
        self._w._on_compiled(r)
        return {"ok": bool(r.ok), "errors": _errors(r.log)[:3000]}

    def _t_save_presentation(self, path: str = ""):
        if path:
            p = Path(path).expanduser()
            if p.suffix.lower() != ".kslide":
                p = p.with_suffix(".kslide")
            self._w.path = p
            self._w._update_title()
        if self._w.path is None:
            raise ToolError("The presentation has never been saved; pass "
                            "a path.")
        try:
            self._w._write_deck_to(self._w.path, raise_errors=True)
        except OSError as e:
            raise ToolError(f"Could not save: {e}")
        return {"ok": True, "file": str(self._w.path)}

    def _guard_unsaved(self, discard: bool):
        if self._w.has_unsaved_changes() and not discard:
            raise ToolError("The open presentation has unsaved changes. "
                            "Save it first (save_presentation), or pass "
                            "discard_unsaved_changes=true if the user "
                            "agreed to lose them.")

    def _t_open_presentation(self, path: str,
                             discard_unsaved_changes: bool = False):
        self._guard_unsaved(discard_unsaved_changes)
        p = Path(path).expanduser()
        if not p.exists():
            raise ToolError(f"No such file: {p}")
        self._w.open_path(p)
        return {"ok": True, "slides": len(self.deck.slides)}

    def _t_new_presentation(self, template: str = "", example: str = "",
                            discard_unsaved_changes: bool = False):
        self._guard_unsaved(discard_unsaved_changes)
        if example:
            from .examples import example_names
            if example not in example_names():
                raise ToolError(f"No example {example!r}; one of "
                                f"{example_names()}.")
            self._w.open_example(example, ask=False)
        elif template:
            if template not in self._w.store.all_names():
                raise ToolError(f"No template {template!r}.")
            self._w._new_from_template(template)
        else:
            self._w._new_deck()
        return {"ok": True, "slides": len(self.deck.slides)}

    def _t_export_pdf(self, path: str):
        r = self._compile_sync()
        if not (r.ok and r.pdf_path):
            return {"error": "Compile failed: " + _errors(r.log)[:1500]}
        out = Path(path).expanduser()
        if out.suffix.lower() != ".pdf":
            out = out.with_suffix(".pdf")
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(r.pdf_path, out)
        return {"ok": True, "file": str(out)}

    def _t_undo(self):
        self._w._undo()
        return {"ok": True}


def _errors(log: str) -> str:
    """The LaTeX error lines of a compile log, deduplicated."""
    seen, out = set(), []
    lines = (log or "").splitlines()
    for i, line in enumerate(lines):
        if line.startswith("!") or "error:" in line.lower():
            chunk = " ".join(lines[i:i + 3]).strip()
            if chunk not in seen:
                seen.add(chunk)
                out.append(chunk)
    return "\n".join(out) or "(no errors reported)"
