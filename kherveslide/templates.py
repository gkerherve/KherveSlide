"""Beamer slide templates — the "dedicated template module".

A *template* is a named, reusable starting point for a deck: a beamer
theme, an aspect ratio, and a set of starter slides with their objects
already laid out. Built-in templates are defined here in code; the user
can save the current deck as a new template, rename it, or delete it,
and those user templates persist to a JSON file under the user's home so
they survive restarts.

Kept free of Qt so it can be unit-tested and reused headless.
"""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .model import (Deck, Slide, SlideText, SlidePicture, _build_slide,
                    slide_theme)


# ---------------- Built-in templates ----------------

def _title(text, *, x=0.1, y=0.32, w=0.8, h=0.18, pt=40, align="center",
           bold=True, color=""):
    return SlideText(x=x, y=y, w=w, h=h, text=text, font_pt=pt,
                     align=align, bold=bold, color=color, role="title",
                     valign="middle")     # PowerPoint centres titles


def _body(text, *, x=0.08, y=0.28, w=0.84, h=0.5, pt=22, align="left"):
    return SlideText(x=x, y=y, w=w, h=h, text=text, font_pt=pt, align=align)


def _blank() -> Deck:
    return Deck(slides=[Slide()], theme="Light", aspect="169",
                template="Blank")


def _title_slide() -> Deck:
    return Deck(
        title="Presentation title", author="Author",
        theme="Light", aspect="169", template="Title slide",
        slides=[Slide(objects=[
            _title("Presentation Title", y=0.36, pt=44),
            SlideText(x=0.1, y=0.56, w=0.8, h=0.1, text="Subtitle", role="subtitle",
                      font_pt=24, align="center", color="#555555"),
            SlideText(x=0.1, y=0.78, w=0.8, h=0.08, text="Author \\textbar{} Date",
                      font_pt=18, align="center", color="#777777"),
        ])])


def _title_content() -> Deck:
    return Deck(
        theme="Light", aspect="169", template="Title + content",
        slides=[
            Slide(objects=[_title("Presentation Title", y=0.36, pt=44),
                           SlideText(x=0.1, y=0.56, w=0.8, h=0.1,
                                     text="Subtitle", role="subtitle", font_pt=24,
                                     align="center", color="#555555")]),
            Slide(objects=[
                _title("Heading", x=0.06, y=0.06, w=0.88, h=0.12, pt=32,
                       align="left"),
                _body("\\begin{itemize}\n  \\item First point\n"
                      "  \\item Second point\n\\end{itemize}",
                      y=0.26),
            ]),
        ])


def _two_columns() -> Deck:
    return Deck(
        theme="Light", aspect="169", template="Two columns",
        slides=[Slide(objects=[
            _title("Two columns", x=0.06, y=0.06, w=0.88, h=0.12, pt=32,
                   align="left"),
            _body("Left column text.", x=0.06, y=0.26, w=0.42, h=0.6),
            _body("Right column text.", x=0.52, y=0.26, w=0.42, h=0.6),
        ])])


def _picture_text() -> Deck:
    return Deck(
        theme="Light", aspect="169", template="Picture + text",
        slides=[Slide(objects=[
            _title("Picture and text", x=0.06, y=0.06, w=0.88, h=0.12,
                   pt=32, align="left"),
            SlidePicture(x=0.06, y=0.26, w=0.42, h=0.6, path=""),
            _body("Describe the picture here.", x=0.52, y=0.26, w=0.42,
                  h=0.6),
        ])])


def _section_divider() -> Deck:
    return Deck(
        theme="Light", aspect="169", template="Section divider",
        slides=[Slide(bg="#1F3A5F", objects=[
            _title("Section", y=0.42, pt=48, color="#FFFFFF"),
        ])])


# name -> zero-arg factory returning a fresh Deck
_BUILTINS: dict[str, callable] = {
    "Blank": _blank,
    "Title slide": _title_slide,
    "Title + content": _title_content,
    "Two columns": _two_columns,
    "Picture + text": _picture_text,
    "Section divider": _section_divider,
}


# Designs on a real slide master (master_designs.py).
from .master_designs import template_deck as _master_deck  # noqa: E402
from .master_designs import DESIGNS as _DESIGNS  # noqa: E402
for _d in _DESIGNS:
    _BUILTINS[f"{_d[0]} (master)"] = (lambda n=_d[0]: _master_deck(n))


def builtin_names() -> list[str]:
    return list(_BUILTINS.keys())


def instantiate_builtin(name: str) -> Deck:
    factory = _BUILTINS.get(name, _blank)
    return factory()


# ---------------- Per-slide layouts ----------------
# A layout is applied to a single slide (PowerPoint-style "Layout"): it
# returns a fresh Slide whose objects replace that page's content.

def _lay_blank() -> Slide:
    return Slide()


def _lay_title() -> Slide:
    return Slide(objects=[
        _title("Presentation Title", y=0.36, pt=44),
        SlideText(x=0.1, y=0.56, w=0.8, h=0.1, text="Subtitle", role="subtitle",
                  font_pt=24, align="center", color="#555555"),
        SlideText(x=0.1, y=0.78, w=0.8, h=0.08,
                  text="Author \\textbar{} Date", font_pt=18,
                  align="center", color="#777777"),
    ])


def _lay_title_content() -> Slide:
    return Slide(objects=[
        _title("Heading", x=0.06, y=0.06, w=0.88, h=0.12, pt=32, align="left"),
        _body("\\begin{itemize}\n  \\item First point\n"
              "  \\item Second point\n\\end{itemize}", y=0.26),
    ])


def _lay_two_columns() -> Slide:
    return Slide(objects=[
        _title("Heading", x=0.06, y=0.06, w=0.88, h=0.12, pt=32, align="left"),
        _body("Left column text.", x=0.06, y=0.26, w=0.42, h=0.6),
        _body("Right column text.", x=0.52, y=0.26, w=0.42, h=0.6),
    ])


def _lay_picture_text() -> Slide:
    return Slide(objects=[
        _title("Heading", x=0.06, y=0.06, w=0.88, h=0.12, pt=32, align="left"),
        SlidePicture(x=0.06, y=0.26, w=0.42, h=0.6, path=""),
        _body("Describe the picture here.", x=0.52, y=0.26, w=0.42, h=0.6),
    ])


def _lay_section() -> Slide:
    return Slide(bg="#1F3A5F", objects=[
        _title("Section", y=0.42, pt=48, color="#FFFFFF"),
    ])


def _lay_title_only() -> Slide:
    return Slide(objects=[
        _title("Heading", x=0.06, y=0.06, w=0.88, h=0.12, pt=32, align="left"),
    ])


def _lay_comparison() -> Slide:
    return Slide(objects=[
        _title("Comparison", x=0.06, y=0.06, w=0.88, h=0.12, pt=32,
               align="left"),
        SlideText(x=0.06, y=0.24, w=0.42, h=0.08, text="Option A",
                  font_pt=22, bold=True),
        SlideText(x=0.52, y=0.24, w=0.42, h=0.08, text="Option B",
                  font_pt=22, bold=True),
        _body("\\begin{itemize}\n  \\item Pros\n  \\item Cons\n\\end{itemize}",
              x=0.06, y=0.34, w=0.42, h=0.5),
        _body("\\begin{itemize}\n  \\item Pros\n  \\item Cons\n\\end{itemize}",
              x=0.52, y=0.34, w=0.42, h=0.5),
    ])


def _lay_three_columns() -> Slide:
    return Slide(objects=[
        _title("Heading", x=0.06, y=0.06, w=0.88, h=0.12, pt=32, align="left"),
        _body("Column one.", x=0.05, y=0.26, w=0.28, h=0.6),
        _body("Column two.", x=0.36, y=0.26, w=0.28, h=0.6),
        _body("Column three.", x=0.67, y=0.26, w=0.28, h=0.6),
    ])


def _lay_picture_left() -> Slide:
    return Slide(objects=[
        _title("Heading", x=0.06, y=0.06, w=0.88, h=0.12, pt=32, align="left"),
        SlidePicture(x=0.06, y=0.26, w=0.42, h=0.6, path=""),
        _body("\\begin{itemize}\n  \\item First point\n"
              "  \\item Second point\n\\end{itemize}",
              x=0.52, y=0.26, w=0.42, h=0.6),
    ])


def _lay_full_picture() -> Slide:
    return Slide(objects=[
        _title("Heading", x=0.06, y=0.04, w=0.88, h=0.1, pt=26, align="left"),
        SlidePicture(x=0.08, y=0.2, w=0.84, h=0.72, path=""),
    ])


def _lay_quote() -> Slide:
    return Slide(objects=[
        SlideText(x=0.12, y=0.34, w=0.76, h=0.3,
                  text="\\textit{``A memorable quote goes here.''}",
                  font_pt=30, align="center"),
        SlideText(x=0.12, y=0.66, w=0.76, h=0.08, text="— Attribution",
                  font_pt=18, align="center", color="#666666"),
    ])


# The multi-picture layouts are free-positioned (locked=False) so the
# stacked pictures land exactly where placed and stay freely resizable —
# a stacked-images-beside-text arrangement can't be expressed as a single
# row of beamer columns.
def _free_heading() -> SlideText:
    return SlideText(x=0.06, y=0.05, w=0.88, h=0.1, text="Heading",
                     font_pt=30, bold=True, align="left", locked=False,
                     valign="middle")


def _lay_two_images_left() -> Slide:
    return Slide(objects=[
        _free_heading(),
        SlidePicture(x=0.06, y=0.20, w=0.40, h=0.34, path="", locked=False),
        SlidePicture(x=0.06, y=0.58, w=0.40, h=0.34, path="", locked=False),
        SlideText(x=0.52, y=0.20, w=0.42, h=0.72, locked=False,
                  text="Describe the pictures here.", font_pt=20),
    ])


def _lay_two_images_right() -> Slide:
    return Slide(objects=[
        _free_heading(),
        SlideText(x=0.06, y=0.20, w=0.42, h=0.72, locked=False,
                  text="Describe the pictures here.", font_pt=20),
        SlidePicture(x=0.54, y=0.20, w=0.40, h=0.34, path="", locked=False),
        SlidePicture(x=0.54, y=0.58, w=0.40, h=0.34, path="", locked=False),
    ])


def _lay_three_pictures() -> Slide:
    return Slide(objects=[
        _free_heading(),
        SlidePicture(x=0.04, y=0.24, w=0.29, h=0.6, path="", locked=False),
        SlidePicture(x=0.355, y=0.24, w=0.29, h=0.6, path="", locked=False),
        SlidePicture(x=0.67, y=0.24, w=0.29, h=0.6, path="", locked=False),
    ])


_SLIDE_LAYOUTS: dict[str, callable] = {
    "Blank": _lay_blank,
    "Title": _lay_title,
    "Title only": _lay_title_only,
    "Title + content": _lay_title_content,
    "Two columns": _lay_two_columns,
    "Three columns": _lay_three_columns,
    "Comparison": _lay_comparison,
    "Picture + text": _lay_picture_text,
    "Picture left + bullets": _lay_picture_left,
    "Two images + text": _lay_two_images_left,
    "Text + two images": _lay_two_images_right,
    "Three pictures": _lay_three_pictures,
    "Full picture": _lay_full_picture,
    "Quote": _lay_quote,
    "Section divider": _lay_section,
}


def slide_layout_names() -> list[str]:
    return list(_SLIDE_LAYOUTS.keys())


def deck_layout_names(deck) -> list[str]:
    """Every layout this presentation offers. With its own master (layouts
    from PowerPoint), only those; otherwise kSlide's built-in ones (those
    whose master was edited first)."""
    own = [lm.name for lm in getattr(deck, "layout_masters", []) or []
           if lm.name]
    builtin = slide_layout_names()
    if any(n not in builtin for n in own):
        # The presentation has its own master (from PowerPoint): only its
        # layouts, as PowerPoint offers — not kSlide's standard ones.
        return own
    return own + [n for n in builtin if n not in own]


def default_new_layout(deck, current: str = "") -> str:
    """The layout New Slide uses when none is picked. With the
    presentation's own master, as PowerPoint: the current slide's layout,
    but after a title slide (the first layout) the next one; otherwise
    kSlide's Blank."""
    names = deck_layout_names(deck)
    if not names or names[0] in slide_layout_names():
        return "Blank"
    if current in names and current != names[0]:
        return current
    return names[1] if len(names) > 1 else names[0]


def new_slide_of_layout(deck, name: str) -> Slide:
    """A new slide of layout *name*: the layout master's placeholders when
    it has them (a PowerPoint layout), else kSlide's built-in layout."""
    import copy
    from .model import layout_master
    lm = layout_master(deck, name)
    if lm is not None and lm.placeholders:
        return Slide(layout=name, objects=copy.deepcopy(lm.placeholders))
    slide = instantiate_slide_layout(name)
    if lm is not None:
        slide.layout = name
    return slide


def instantiate_slide_layout(name: str) -> Slide:
    slide = _SLIDE_LAYOUTS.get(name, _lay_blank)()
    slide.layout = name if name in _SLIDE_LAYOUTS else "Blank"
    return slide


# ---------------- User template store ----------------

def _default_store_path() -> Path:
    return Path.home() / ".khervetex" / "slide_templates.json"


class TemplateStore:
    """Named user templates persisted to a single JSON file.

    Each template stores the deck-level theme/aspect plus its slides, so
    applying it reproduces the original layout. Names are unique;
    built-in names are reserved and cannot be overwritten or renamed.
    """

    def __init__(self, path: Path | None = None):
        self.path = Path(path) if path else _default_store_path()
        self._data: dict[str, dict] = {}
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            try:
                self._data = json.loads(self.path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self._data = {}

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps(self._data, indent=2, ensure_ascii=False),
            encoding="utf-8")

    def names(self) -> list[str]:
        return sorted(self._data.keys())

    def all_names(self) -> list[str]:
        """Built-ins first, then user templates."""
        return builtin_names() + self.names()

    def save_deck_as(self, name: str, deck: Deck,
                     src_dir: Path | None = None) -> None:
        """Save *deck* as a reusable template called *name*: the whole
        presentation — master, theme, Header & Footer, slide size, fonts,
        slides — with copies of the files its pictures and elements use
        (in the template's own folder, so it works wherever it is used).
        Refuses to shadow a built-in name."""
        import copy
        import uuid
        from . import master_copy
        from .model import deck_to_json
        name = name.strip()
        if not name:
            raise ValueError("Template name cannot be empty")
        if name in _BUILTINS:
            raise ValueError(f"{name!r} is a built-in template name")
        old = self._data.get(name, {}).get("files")
        kept = copy.deepcopy(deck)
        files = self.path.parent / "template_files" / uuid.uuid4().hex[:12]
        master_copy.copy_files(
            [o for s in [kept.master, *kept.slides] for o in s.objects]
            + master_copy.layout_objects(kept.layout_masters), files,
            src_dir)
        self._data[name] = {
            "theme": deck.theme,
            "aspect": deck.aspect,
            "deck": json.loads(deck_to_json(kept)),
            "files": str(files),
        }
        self._save()
        self._drop_files(old)

    @staticmethod
    def _drop_files(folder) -> None:
        if folder:
            import shutil
            shutil.rmtree(folder, ignore_errors=True)

    def rename(self, old: str, new: str) -> None:
        new = new.strip()
        if old not in self._data:
            raise KeyError(f"No user template named {old!r}")
        if new in _BUILTINS:
            raise ValueError(f"{new!r} is a built-in template name")
        if not new:
            raise ValueError("Template name cannot be empty")
        if new in self._data and new != old:
            raise ValueError(f"A template named {new!r} already exists")
        self._data[new] = self._data.pop(old)
        self._save()

    def delete(self, name: str) -> None:
        if name in self._data:
            gone = self._data.pop(name)
            self._save()
            self._drop_files(gone.get("files"))

    def instantiate(self, name: str) -> Deck:
        """Build a fresh deck from any template — built-in or user."""
        if name in _BUILTINS:
            return instantiate_builtin(name)
        d = self._data.get(name)
        if d is None:
            return instantiate_builtin("Blank")
        if "deck" in d:                     # the whole presentation
            from .model import deck_from_json
            deck = deck_from_json(json.dumps(d["deck"]))
            deck.template = name
            return deck
        return Deck(
            theme=slide_theme(d.get("theme")),
            aspect=d.get("aspect", "169"),
            template=name,
            slides=[_build_slide(s) for s in d.get("slides", [])] or [Slide()],
        )
