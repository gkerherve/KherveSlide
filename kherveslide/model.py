"""WYSIWYG beamer deck model — free-positioned slide objects.

This is the source of truth for the Beamer Studio (the slide designer).
It is deliberately separate from the flow-based ``Frame`` block in
``model.py``: a deck is a list of slides, and every object on a slide
carries an *absolute* position and size so the canvas can place it
exactly where the user dragged it, and the serializer can reproduce that
placement with the ``textpos`` package.

Coordinate system: ``x``, ``y``, ``w``, ``h`` are fractions ``0.0..1.0``
of the slide width / height, with ``(0, 0)`` at the top-left corner.
That keeps the model independent of the chosen aspect ratio — the same
deck looks right whether rendered 16:9 or 4:3 — and maps cleanly onto
both the Qt canvas (multiply by the scene size) and beamer's
``\\paperwidth`` / ``\\paperheight``.

Z-order is the position in ``Slide.objects``: later items paint on top,
so "raise" / "lower" are list reorders.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from typing import Union


# ---------------- Slide objects ----------------

@dataclass
class SlideText:
    """A free-floating text box. ``text`` is treated as LaTeX source so
    the user can drop in maths (``$\\alpha$``), so the canvas shows it
    verbatim and the PDF preview is the true WYSIWYG check."""
    x: float = 0.1
    y: float = 0.1
    w: float = 0.4
    h: float = 0.15
    text: str = "Text"
    font_pt: int = 20
    font_family: str = ""         # "" theme | rm serif | sf sans | tt mono
    color: str = "#000000"        # hex, foreground
    fill: str = ""                # hex box background, "" = transparent
    # Gradient fill: when both fill and fill2 are set the box background is a
    # smooth blend from fill to fill2, running top→bottom ("vertical") or
    # left→right ("horizontal").
    fill2: str = ""
    gradient: str = "vertical"    # vertical | horizontal (used when fill2 set)
    align: str = "left"           # left | center | right | justify
    bold: bool = False
    italic: bool = False
    # PowerPoint's paragraph settings: line spacing (multiple of single),
    # character spacing (extra pt between letters), where the text sits in
    # the box (Align Text), columns, and Text Direction.
    line_spacing: float = 1.0
    char_spacing: float = 0.0
    valign: str = "top"           # top | middle | bottom
    columns: int = 1
    text_dir: str = "horz"        # horz | rot90 | rot270
    # Box frame: a rectangle drawn around the box. "" border = none.
    border_color: str = ""
    border_width: float = 1.0     # pt
    corner: str = "sharp"         # sharp | rounded
    border_style: str = "solid"   # solid | dashed | dotted
    fill_opacity: float = 1.0     # 0..1 (fill transparency)
    shadow: bool = False          # drop shadow behind the box
    corner_radius: float = 4.0    # pt, used when corner == rounded
    # Locked: beamer places the box in the standard flow (you can't drag it).
    # Unlocked: free absolute positioning at (x, y) via textpos — the
    # default, so every new box can be dragged at once; lock it from its
    # padlock badge or right-click menu to let beamer place it.
    locked: bool = False
    # What the box is when LaTeX lays the slide out (Slide.free False):
    # see ROLES. Kept in step with ``locked`` by sync_locks.
    role: str = ""
    # Optional beamer block wrapper: "" | block | alertblock | exampleblock.
    block: str = ""
    block_title: str = ""
    # A kTeX Box ("box:note", "box:tip"…, see CALLOUT_KINDS): its own colour
    # (#RRGGBB, "" = the kind's colour).
    block_color: str = ""
    # Grouping tag: objects sharing a non-zero id select / move together.
    group: int = 0
    type: str = "SlideText"


@dataclass
class SlidePicture:
    """A free-floating image box. ``path`` is stored as given (absolute or
    relative to the deck file); the box is stretched to ``w`` x ``h`` so
    the canvas and the PDF agree pixel-for-pixel."""
    x: float = 0.1
    y: float = 0.1
    w: float = 0.3
    h: float = 0.3
    path: str = ""
    keep_aspect: bool = True    # lock aspect ratio by default (no distortion)
    opacity: float = 1.0        # 0..1 image transparency
    # Fraction trimmed from each edge of the source image (0..0.9 each side).
    crop_l: float = 0.0
    crop_t: float = 0.0
    crop_r: float = 0.0
    crop_b: float = 0.0
    rotation: float = 0.0       # degrees, clockwise, about the centre
    flip_h: bool = False        # mirrored left-right (before the rotation)
    flip_v: bool = False        # mirrored top-bottom
    fill: str = ""              # box background colour ("" = none)
    fill2: str = ""             # gradient second colour (see SlideText.fill2)
    gradient: str = "vertical"
    border_color: str = ""      # box frame colour ("" = none)
    border_width: float = 1.0
    corner: str = "sharp"
    border_style: str = "solid"
    fill_opacity: float = 1.0
    shadow: bool = False
    corner_radius: float = 4.0
    # PowerPoint-style picture effects, baked by image_effects.py.
    brightness: float = 0.0     # -1..1
    contrast: float = 0.0       # -1..1
    sharpness: float = 0.0      # -1 (soften) .. 1 (sharpen)
    saturation: float = 1.0     # 0 (grey) .. 2
    temperature: float = 0.0    # -1 (cool) .. 1 (warm)
    recolor: str = ""           # "" | grayscale | sepia | washout | bw | duotone
    recolor_color: str = ""     # duotone colour
    artistic: str = ""          # "" | blur | pencil | line_drawing | mosaic | ...
    artistic_amount: float = 0.5
    fade: str = ""              # gradient transparency: left|right|top|bottom|radial
    fade_start: float = 0.0     # fully transparent up to here (0..1 from that side)
    fade_end: float = 0.5       # fully opaque from here
    soft_edge: float = 0.0      # feather width, fraction of the shorter side
    glow_color: str = ""
    glow_size: float = 0.0      # fraction of the shorter side
    reflection: float = 0.0     # reflection height, fraction of the picture
    mask: str = ""              # picture shape: "" (rectangle) | ellipse | rounded
    locked: bool = False        # see SlideText.locked
    role: str = ""              # see SlideText.role
    group: int = 0
    type: str = "SlidePicture"


# kTeX's coloured Boxes (Insert ▸ Box), with kTeX's names and colours. A
# text box is one when its ``block`` is "box:<kind>".
CALLOUT_KINDS: dict[str, tuple[str, str]] = {
    "note": ("Note", "#1F6FB5"),
    "tip": ("Tip", "#2E7D32"),
    "info": ("Information", "#00838F"),
    "important": ("Important", "#6A1B9A"),
    "warning": ("Warning", "#E65100"),
    "danger": ("Danger", "#C62828"),
    "summary": ("Key points", "#37474F"),
    "custom": ("Box", "#455A64"),
}


def callout_kind(obj) -> str:
    """The Box kind of a text box ("" when it is not a Box)."""
    b = getattr(obj, "block", "") or ""
    k = b[4:] if b.startswith("box:") else ""
    return k if k in CALLOUT_KINDS else ""


def callout_color(obj) -> str:
    """The Box's colour, #RRGGBB."""
    c = getattr(obj, "block_color", "") or ""
    if len(c.lstrip("#")) == 6:
        return "#" + c.lstrip("#").upper()
    return CALLOUT_KINDS.get(callout_kind(obj), CALLOUT_KINDS["custom"])[1]


def callout_title(obj) -> str:
    """The Box's title: its own, else the kind's name."""
    k = callout_kind(obj)
    return getattr(obj, "block_title", "") or CALLOUT_KINDS.get(
        k, CALLOUT_KINDS["custom"])[0]


ACCENT_SIDES = ("top", "bottom", "left", "right")


def accent_band(obj) -> tuple[float, float, float, float] | None:
    """The accent band of a shape as (x0, y0, x1, y1) in the shape's own
    0..1 box, before any flip; None when it has none."""
    if not getattr(obj, "accent", ""):
        return None
    s = max(0.01, min(1.0, float(getattr(obj, "accent_size", 0.12))))
    return {"top": (0, 0, 1, s), "bottom": (0, 1 - s, 1, 1),
            "left": (0, 0, s, 1), "right": (1 - s, 0, 1, 1)}.get(
        getattr(obj, "accent_side", "top"), (0, 0, 1, s))


def _default_rows() -> list[list[str]]:
    return [["", ""], ["", ""]]


# KherveTeX-style table palette (orange header / light rules).
TABLE_HEADER_BG = "#FCE4D6"
TABLE_HEADER_FG = "#C55A11"
TABLE_RULE = "#F4B183"
TABLE_CAPTION_FG = "#808080"


@dataclass
class SlideTable:
    """A free-floating table. ``rows`` is a list of rows, each a list of
    cell strings (cells may contain LaTeX). The grid is stretched to the
    box; cells are edited in place on the canvas."""
    x: float = 0.1
    y: float = 0.1
    w: float = 0.5
    h: float = 0.25
    rows: list[list[str]] = field(default_factory=_default_rows)
    font_pt: int = 18
    font_family: str = ""      # "" theme | rm serif | sf sans | tt mono
    color: str = "#000000"
    border: bool = True        # legacy flag; migrated to ``grid`` on load
    header: bool = True        # first row styled as a coloured header
    caption: str = ""          # optional caption shown under the table
    # --- full table styling ---
    align: str = "left"        # cell text alignment: left | center | right
    grid: str = "all"          # rules: all | horizontal | outer | none
    rule_color: str = TABLE_RULE     # grid line colour
    rule_width: float = 0.8    # grid line thickness in pt
    header_bg: str = TABLE_HEADER_BG    # header row background
    header_fg: str = TABLE_HEADER_FG    # header row text colour
    striped: bool = False      # zebra-stripe the body rows
    stripe_color: str = "#F5F5F5"       # alternate body-row colour
    # Box frame (drawn around the whole table box, separate from the grid).
    fill: str = ""             # box background colour ("" = none)
    fill2: str = ""            # gradient second colour (see SlideText.fill2)
    gradient: str = "vertical"
    border_color: str = ""     # box frame colour ("" = none)
    border_width: float = 1.0
    corner: str = "sharp"
    border_style: str = "solid"
    fill_opacity: float = 1.0
    shadow: bool = False
    corner_radius: float = 4.0
    locked: bool = False       # see SlideText.locked
    role: str = ""             # see SlideText.role
    group: int = 0
    type: str = "SlideTable"


@dataclass
class SlideLine:
    """A straight line / arrow drawn along the diagonal of its box (from
    the top-left corner to the bottom-right). Arrowheads optional."""
    x: float = 0.3
    y: float = 0.4
    w: float = 0.4
    h: float = 0.0
    color: str = "#000000"
    width_pt: float = 1.5
    arrow_start: bool = False
    arrow_end: bool = False
    style: str = "solid"        # solid | dashed | dotted
    opacity: float = 1.0        # 0..1
    head_size: float = 1.0      # arrowhead scale (Stealth length multiplier)
    # A curved line: cubic Bézier segments from end 1 to end 2, six numbers
    # each (control 1, control 2, segment end) as (u, v) fractions of the
    # line's (w, h) measured from end 1 — so moving or stretching the line
    # carries the curve with it. The last segment ends at (1, 1). Empty =
    # straight.
    curve: list = field(default_factory=list)
    # A connector (PowerPoint): an end glued to a shape's connection point,
    # [shape uid, side] with side "t" / "r" / "b" / "l"; the end follows
    # the shape when it moves. Empty = a free end.
    start_to: list = field(default_factory=list)
    end_to: list = field(default_factory=list)
    # "straight", or "elbow": PowerPoint's elbow connector, square bends
    # from end to end (see elbow_points).
    route: str = "straight"
    # A line is inherently positioned, so it is always drawn absolutely in
    # the PDF; locked only governs whether it can be dragged on the canvas.
    # Unlocked by default so a fresh line / arrow can be moved right away.
    locked: bool = False
    group: int = 0
    type: str = "SlideLine"


@dataclass
class SlideShape:
    """A vector shape (rectangle or ellipse) drawn to fill its box. All of
    its appearance — fill, outline colour/width/style, rounded corners,
    opacity and rotation — is editable from the right-click property
    dialog. Like a line it is always positioned absolutely in the PDF;
    ``locked`` only governs whether it can be dragged on the canvas."""
    x: float = 0.3
    y: float = 0.3
    w: float = 0.28
    h: float = 0.22
    shape: str = "rect"         # rect | ellipse
    fill: str = ""              # hex fill colour ("" = no fill)
    fill2: str = ""             # gradient second colour (see SlideText.fill2)
    gradient: str = "vertical"  # vertical | horizontal (used when fill2 set)
    border_color: str = "#000000"   # outline colour ("" = no outline)
    border_width: float = 1.5   # pt
    style: str = "solid"        # solid | dashed | dotted
    corner: str = "sharp"       # sharp | rounded (rectangles only)
    opacity: float = 1.0        # 0..1
    rotation: float = 0.0       # degrees, clockwise, about the centre
    flip_h: bool = False        # mirrored left-right
    flip_v: bool = False        # mirrored top-bottom
    # A band of a second colour along one side, clipped to the shape (a
    # card with a coloured top, a tab down the side…). "" = none.
    accent: str = ""
    accent_side: str = "top"    # top | bottom | left | right
    accent_size: float = 0.12   # share of the height (top/bottom) or width
    locked: bool = False        # freely draggable by default
    group: int = 0
    # PowerPoint: every shape holds text, centred in it (LaTeX, as a text
    # box's). text_color "" = black on a light fill, white on a dark one.
    text: str = ""
    font_size: float = 18.0     # pt
    text_color: str = ""
    # Text laid out like a text box inside the shape (a card's title and
    # body, a band's caption): where it sits, as [left, top, width, height]
    # fractions of the shape, and its formatting. Empty = PowerPoint's
    # default, centred in the shape. With text_rect set, text_color ""
    # follows the theme's text colour, as a text box's.
    text_rect: list = field(default_factory=list)
    text_bold: bool = False
    text_italic: bool = False
    text_align: str = "center"   # left | center | right | justify
    text_valign: str = "middle"  # top | middle | bottom
    text_font: str = ""
    text_spacing: float = 1.0
    # A drawn shape (shape "freeform", closed, or "scribble", an open pen
    # stroke): its outline as [u, v] fractions of the box, as PowerPoint's
    # Freeform. Empty for every other shape.
    points: list = field(default_factory=list)
    # A stable name for connectors to glue to ("" until one does).
    uid: str = ""
    type: str = "SlideShape"


@dataclass
class SlideVideo:
    """A video box, PowerPoint-style. The canvas shows the poster image
    (or a dark play-button placeholder); in the PDF the same area is a
    click-to-play link that opens the file in the system video player
    (a hyperref ``file:`` launch link — the one video mechanism XeTeX /
    tectonic can emit; beamer's ``\\movie`` is silently dropped there).
    PDF cannot embed video the way .pptx does, so the video file itself
    must travel with the PDF when presenting on another machine."""
    x: float = 0.25
    y: float = 0.25
    w: float = 0.5
    h: float = 0.45
    path: str = ""          # the video file (.mp4, .mov, …)
    poster: str = ""        # optional still image shown on the slide
    # A video is inherently positioned (like lines/shapes it is always
    # placed absolutely in the PDF); locked only governs canvas dragging.
    locked: bool = False
    group: int = 0
    # PowerPoint's Playback: Start Automatically (else on click) and Loop
    # until Stopped — kSlide's Slideshow plays the video over the PDF page.
    autoplay: bool = False
    loop: bool = False
    # PowerPoint's Trim Video: play from trim_start to trim_end seconds
    # (0 = to the end of the file).
    trim_start: float = 0.0
    trim_end: float = 0.0
    # Crop: the fraction of the picture cut from each side.
    crop_l: float = 0.0
    crop_t: float = 0.0
    crop_r: float = 0.0
    crop_b: float = 0.0
    # Corrections, -1..1 (0 = as filmed).
    brightness: float = 0.0
    contrast: float = 0.0
    # The rest of PowerPoint's Playback tab: fade in / out (seconds),
    # volume ("high", "medium", "low", "mute"), Play in Full Screen,
    # Hide During Show (only seen while it plays), Rewind after Playing,
    # bookmarks (seconds into the file) and a captions file (.vtt / .srt).
    fade_in: float = 0.0
    fade_out: float = 0.0
    volume: str = "high"
    full_screen: bool = False
    hide: bool = False
    rewind: bool = False
    bookmarks: list = field(default_factory=list)
    captions: str = ""
    type: str = "SlideVideo"


def video_trim_ms(v, duration_ms: int = 0) -> tuple[int, int]:
    """(start, end) in ms of a video's trimmed part; end is the file's
    *duration_ms* (or 0 when unknown) when it is not trimmed."""
    start = int(round(max(0.0, getattr(v, "trim_start", 0.0)) * 1000))
    end = int(round(max(0.0, getattr(v, "trim_end", 0.0)) * 1000))
    if duration_ms > 0:
        start = min(start, max(0, duration_ms - 100))
        end = duration_ms if end <= 0 else min(end, duration_ms)
    if end and end <= start:
        end = 0 if duration_ms <= 0 else duration_ms
    return start, end


VIDEO_VOLUMES = {"high": 1.0, "medium": 0.6, "low": 0.3, "mute": 0.0}


def video_fade(v, pos_ms: int, start_ms: int, end_ms: int) -> float:
    """0..1: how far a video has faded in / not yet faded out at
    *pos_ms* of its played part (start_ms..end_ms)."""
    f = 1.0
    fi = max(0.0, getattr(v, "fade_in", 0.0)) * 1000
    fo = max(0.0, getattr(v, "fade_out", 0.0)) * 1000
    if fi > 0:
        f = min(f, max(0.0, (pos_ms - start_ms) / fi))
    if fo > 0 and end_ms > 0:
        f = min(f, max(0.0, (end_ms - pos_ms) / fo))
    return min(1.0, f)


def parse_captions(text: str) -> list[tuple[int, int, str]]:
    """(start ms, end ms, text) cues of a WebVTT or SRT captions file."""
    import re
    cues = []
    tm = r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{1,3})"
    for block in re.split(r"\n\s*\n", text.replace("\r", "")):
        lines = [ln for ln in block.strip().split("\n") if ln.strip()]
        for i, ln in enumerate(lines):
            m = re.match(rf"\s*{tm}\s*-->\s*{tm}", ln)
            if m:
                g = m.groups()

                def ms(h, mi, se, fr):
                    return ((int(h or 0) * 60 + int(mi)) * 60 + int(se)) \
                        * 1000 + int(fr.ljust(3, "0"))
                body = "\n".join(re.sub(r"<[^>]+>", "", x)
                                 for x in lines[i + 1:])
                if body:
                    cues.append((ms(*g[:4]), ms(*g[4:]), body))
                break
    return cues


def caption_at(cues, pos_ms: int) -> str:
    return "\n".join(t for a, b, t in cues if a <= pos_ms < b)


def video_crop(v) -> tuple[float, float, float, float]:
    """A video's crop (left, top, right, bottom fractions), with at least
    a tenth of the picture left each way."""
    l, t, r, b = (min(0.9, max(0.0, float(getattr(v, k, 0.0))))
                  for k in ("crop_l", "crop_t", "crop_r", "crop_b"))
    if l + r > 0.9:
        k = 0.9 / (l + r)
        l, r = l * k, r * k
    if t + b > 0.9:
        k = 0.9 / (t + b)
        t, b = t * k, b * k
    return l, t, r, b


SlideObject = Union[SlideText, SlidePicture, SlideTable, SlideLine,
                    SlideShape, SlideVideo]


# ---------------- Slide + deck ----------------

@dataclass
class SlideComment:
    """A review comment on a slide (PowerPoint's Comments pane). Kept in
    the presentation and as a %-comment in the LaTeX, never in the PDF."""
    text: str = ""
    author: str = ""
    date: str = ""                # ISO date-time it was written


@dataclass
class Slide:
    objects: list[SlideObject] = field(default_factory=list)
    title: str = ""               # optional \frametitle
    bg: str = ""                  # hex background colour, "" = theme default
    bg_alpha: float = 1.0         # background opacity 0..1 (blended over white)
    # True: free positioning (absolute textpos). False: standard beamer
    # layout — content flows in the frame body and beamer places it.
    free: bool = True
    type: str = "Slide"
    # Hidden (PowerPoint's "Hide slide"): kept in the presentation and the
    # Visual editor, left out of the PDF and so of the slideshow.
    hidden: bool = False
    comments: list[SlideComment] = field(default_factory=list)
    # The layout the slide was made from (Home > Reset puts its placeholders
    # back) and the section that starts at this slide ("" = none), which
    # beamer gets as \section.
    layout: str = ""
    section: str = ""
    # PowerPoint's speaker notes (the Notes pane under the slide): shown in
    # the presenter view, written as beamer's \note (not printed).
    notes: str = ""
    # PowerPoint's "Hide Background Graphics": the master's objects are
    # left off this slide (a title or section slide with its own design).
    hide_master: bool = False
    # PowerPoint's Transitions tab: the effect this slide comes in with
    # ("" none, else a TRANSITIONS key), its Effect Options, its duration
    # (seconds), and Advance Slide: on a mouse click and / or after
    # advance_after seconds (0 = not by itself).
    transition: str = ""
    trans_option: str = ""
    trans_duration: float = 1.0
    advance_click: bool = True
    advance_after: float = 0.0


# PowerPoint's transitions kSlide offers: key -> (name, Effect Options,
# the first being the default). The PDF gets the matching PDF transition
# (beamer's \trans… commands, played by Acrobat and the like); kSlide's
# own Slideshow draws them itself.
TRANSITIONS = {
    "fade": ("Fade", ["Smoothly", "Through Black"]),
    "push": ("Push", ["From Right", "From Left", "From Bottom", "From Top"]),
    "wipe": ("Wipe", ["From Right", "From Left", "From Bottom", "From Top"]),
    "split": ("Split", ["Vertical Out", "Vertical In", "Horizontal Out",
                        "Horizontal In"]),
    "reveal": ("Reveal", ["From Right", "From Left", "From Bottom",
                          "From Top"]),
    "cover": ("Cover", ["From Right", "From Left", "From Bottom",
                        "From Top"]),
    "shape": ("Shape", ["Out", "In"]),
    "zoom": ("Zoom", ["In", "Out"]),
    "dissolve": ("Dissolve", []),
    "blinds": ("Blinds", ["Horizontal", "Vertical"]),
    "glitter": ("Glitter", ["From Right", "From Left", "From Bottom",
                            "From Top"]),
}


def transition_of(slide) -> tuple[str, str, float]:
    """(kind, option, seconds) of *slide*'s transition, cleaned: an
    unknown kind is none, an unknown option the kind's first."""
    kind = getattr(slide, "transition", "") or ""
    if kind not in TRANSITIONS:
        return "", "", 0.0
    opts = TRANSITIONS[kind][1]
    opt = getattr(slide, "trans_option", "") or ""
    if opts and opt not in opts:
        opt = opts[0]
    sec = min(10.0, max(0.1, float(getattr(slide, "trans_duration", 1.0)
                                   or 1.0)))
    return kind, opt, sec


# The slide themes: PowerPoint's own look, light or dark — nothing else.
# bg = slide background, text = titles / body / bullets, accent = links,
# block titles, numbering… (the Office theme's Accent 1; a lighter blue on
# the dark slide so it reads), muted = footers and subtitles.
# The slide themes, PowerPoint-style: colours (background, text, accent,
# muted) and one quiet decoration ("deco", drawn by the serializer behind
# every slide): "" none, "left" / "right" an accent band down one side,
# "top" / "bottom" a thin bar, "corner" a triangle in the bottom-right
# corner, "frame" a thin accent border, "split" a dark band at the left,
# "band" a wide bottom band, "double" thin top and bottom bars, "circle"
# a soft disc off the top-right, "diagonal" a slanted strip at the
# bottom-left, "dots" three accent dots at the top-right, "bracket" an
# L-shaped corner at the top-left.
SLIDE_THEMES: dict[str, dict[str, str]] = {
    "Light": {"bg": "#FFFFFF", "text": "#000000", "accent": "#156082",
              "muted": "#595959", "deco": ""},
    "Dark": {"bg": "#262626", "text": "#FFFFFF", "accent": "#0F9ED5",
             "muted": "#BFBFBF", "deco": ""},
    "Slate": {"bg": "#FFFFFF", "text": "#1F2937", "accent": "#2F5597",
              "muted": "#5B6472", "deco": "left"},
    "Ocean": {"bg": "#0E2841", "text": "#FFFFFF", "accent": "#4FC3F7",
              "muted": "#B0C4D8", "deco": "bottom"},
    "Sunrise": {"bg": "#FFF8F0", "text": "#3A2E2A", "accent": "#E97132",
                "muted": "#7A675E", "deco": "top"},
    "Forest": {"bg": "#F3F7F1", "text": "#1E3A1E", "accent": "#3B7D3B",
               "muted": "#5E735E", "deco": "corner"},
    "Berry": {"bg": "#FFFFFF", "text": "#2D1B2E", "accent": "#A02B93",
              "muted": "#6E5A70", "deco": "right"},
    "Charcoal": {"bg": "#1F1F1F", "text": "#F2F2F2", "accent": "#E8582A",
                 "muted": "#B3B3B3", "deco": "bottom"},
    "Mint": {"bg": "#EAF6F3", "text": "#12332F", "accent": "#13817A",
             "muted": "#4E6E6A", "deco": "top"},
    "Sand": {"bg": "#F5EFE3", "text": "#3B3026", "accent": "#B07D1A",
             "muted": "#75664F", "deco": "frame"},
    "Midnight": {"bg": "#10152B", "text": "#E6E9F5", "accent": "#7B8CFF",
                 "muted": "#A4ABC8", "deco": "corner"},
    "Rose": {"bg": "#FFF5F7", "text": "#402030", "accent": "#C2185B",
             "muted": "#7A5966", "deco": "left"},
    "Studio": {"bg": "#FFFFFF", "text": "#222222", "accent": "#C43E1C",
               "muted": "#666666", "deco": "split"},
    "Harbour": {"bg": "#FFFFFF", "text": "#1B2A3A", "accent": "#0078D4",
             "muted": "#5A6B7D", "deco": "band"},
    "Ember": {"bg": "#2A1A14", "text": "#FBEFE6", "accent": "#FF7A3D",
             "muted": "#D4B8A8", "deco": "circle"},
    "Lagoon": {"bg": "#E6F4F8", "text": "#0F3340", "accent": "#0097A7",
             "muted": "#4A6E78", "deco": "diagonal"},
    "Meadow": {"bg": "#FFFFFF", "text": "#22361C", "accent": "#6BAA3A",
             "muted": "#5F7356", "deco": "double"},
    "Plum": {"bg": "#2B1631", "text": "#F5EAF7", "accent": "#D86BD8",
             "muted": "#C3AEC8", "deco": "left"},
    "Citrus": {"bg": "#FFFDF2", "text": "#33301A", "accent": "#E6B800",
             "muted": "#77704A", "deco": "circle"},
    "Graphite": {"bg": "#2E3238", "text": "#ECEFF3", "accent": "#59B4FF",
             "muted": "#AAB2BD", "deco": "bracket"},
    "Coral": {"bg": "#FFF6F3", "text": "#3D2420", "accent": "#FF6F59",
             "muted": "#7D5C56", "deco": "dots"},
    "Arctic": {"bg": "#F4F8FC", "text": "#14263A", "accent": "#5DA9E9",
             "muted": "#5B6F84", "deco": "top"},
    "Terracotta": {"bg": "#F7EDE6", "text": "#3E2A20", "accent": "#C1592E",
             "muted": "#7E6253", "deco": "band"},
    "Emerald": {"bg": "#0F2A24", "text": "#E8F5F0", "accent": "#2ECC8F",
             "muted": "#A6C9BD", "deco": "diagonal"},
    "Lavender": {"bg": "#F6F3FD", "text": "#2E2645", "accent": "#7E57C2",
             "muted": "#6A6185", "deco": "circle"},
    "Copper": {"bg": "#1E1A17", "text": "#F3E9DF", "accent": "#D08C4F",
             "muted": "#BCAA98", "deco": "double"},
    "Sky": {"bg": "#FFFFFF", "text": "#17324D", "accent": "#2D9CDB",
             "muted": "#5D7286", "deco": "dots"},
    "Crimson": {"bg": "#FFFFFF", "text": "#2A1414", "accent": "#B71C1C",
             "muted": "#6E5353", "deco": "split"},
    "Olive": {"bg": "#F4F4EA", "text": "#2D2F1C", "accent": "#7C8A2E",
             "muted": "#666A4E", "deco": "bracket"},
    "Neon": {"bg": "#0B0B12", "text": "#F0F0FF", "accent": "#00E5FF",
             "muted": "#9EA3C0", "deco": "frame"},
    "Peach": {"bg": "#FFF4EC", "text": "#3E2C22", "accent": "#F4A261",
             "muted": "#7E6858", "deco": "band"},
    "Navy": {"bg": "#13294B", "text": "#FFFFFF", "accent": "#F2C14E",
             "muted": "#B8C4D6", "deco": "left"},
    "Steel": {"bg": "#EEF1F4", "text": "#22303C", "accent": "#4F6D8A",
             "muted": "#5F6F7E", "deco": "top"},
    "Sunset": {"bg": "#2D1B3D", "text": "#FFF1E6", "accent": "#FF8C42",
             "muted": "#D9BFD1", "deco": "circle"},
    "Paper": {"bg": "#FBF8F1", "text": "#2B2B2B", "accent": "#8C6D46",
             "muted": "#6B655A", "deco": "frame"},
    "Aqua": {"bg": "#FFFFFF", "text": "#0E3B43", "accent": "#00A6A6",
             "muted": "#55777C", "deco": "diagonal"},
    "Monochrome": {"bg": "#FFFFFF", "text": "#111111", "accent": "#111111",
             "muted": "#666666", "deco": "double"},
}


def slide_theme(name) -> str:
    """The SLIDE_THEMES name for *name* (any case); any other name (an
    old beamer theme) is Light."""
    key = str(name or "").strip().lower()
    return next((n for n in SLIDE_THEMES if n.lower() == key), "Light")


def theme_is_dark(name) -> bool:
    """True when the theme's background is dark (white text)."""
    bg = SLIDE_THEMES[slide_theme(name)]["bg"].lstrip("#")
    r, g, b = (int(bg[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b < 128


def theme_colours(deck_or_name) -> dict[str, str]:
    """The theme's colours (bg, text, accent, muted) for a deck or a name."""
    name = getattr(deck_or_name, "theme", deck_or_name)
    return SLIDE_THEMES[slide_theme(name)]


@dataclass
class Deck:
    slides: list[Slide] = field(default_factory=list)
    title: str = "Presentation"
    author: str = ""
    theme: str = "Light"          # a SLIDE_THEMES name
    # The presentation's typeface (serializer.FONT_FAMILIES key, PowerPoint's
    # "theme fonts"); "" = beamer's Latin Modern.
    font: str = ""
    aspect: str = "169"           # "169" | "43" | "1610" | "32"
    template: str = "Blank"       # name of the template this deck started from
    # Theme decorations (title bars / footers / nav) are shown by default.
    # Turn this on to strip them to [plain] frames (handy when absolutely
    # positioned boxes would overlap the theme furniture).
    plain_frames: bool = False
    # Custom page size in cm (both > 0 overrides the aspect ratio). 0 = use
    # the aspect preset (beamer's default ~12.8 x 9.6 cm for 16:9).
    page_w_cm: float = 0.0
    page_h_cm: float = 0.0
    # Uniform content margin ("gap") as a fraction of the page (0..0.45).
    # Object coordinates are 0..1 within the page minus this gap, so every
    # box keeps the same breathing room from the slide edge.
    gap: float = 0.0
    # beamer's prev/next navigation symbols (the small grey icons at the
    # bottom-right of each page). Off by default, as PowerPoint has none;
    # Design > Navigation Symbols turns them on.
    nav_symbols: bool = False
    # Slide/page number shown at the bottom-right of every slide:
    # "none" | "number" (just the slide number) | "of_total" (n / N).
    page_number: str = "none"
    # PowerPoint's Header & Footer: foot_left is the date box (bottom-left),
    # foot_center the footer text (bottom-centre) and foot_right goes with
    # the slide number (bottom-right) — placed where PowerPoint puts them,
    # on every slide. header is an extra beamer headline (top of the slide,
    # shown when decorations are on); PowerPoint slides have none.
    header: str = ""
    foot_left: str = ""
    foot_center: str = ""
    foot_right: str = ""
    # "Don't show on title slide": no footer boxes on the first slide.
    hf_skip_title: bool = False
    # A single "master" slide whose objects (text, pictures, lines, shapes,
    # tables) are painted behind every real slide's own content — a shared
    # backdrop of logos / rules / watermarks. Only ``master.objects`` is used
    # (its title / bg / free flags are ignored); the objects are always drawn
    # absolutely (never flowed). Empty by default, so decks without a master
    # render exactly as before.
    master: Slide = field(default_factory=Slide)
    # PowerPoint's layout masters: one per layout (Title Slide, Title and
    # Content…), each drawn behind the slides of that layout, over the
    # main master — or instead of it when its slide hides the master.
    layout_masters: list = field(default_factory=list)
    # PowerPoint's drawing guides (View ▸ Guides): [axis, position] with
    # axis "v" (a vertical line, position across) or "h", position 0..1.
    guides: list = field(default_factory=list)
    type: str = "Deck"


@dataclass
class LayoutMaster:
    """A layout's own master: *slide* holds its graphics (logos, bars),
    its background (bg) and hide_master (PowerPoint's "Hide Background
    Graphics" on the layout); *placeholders* are the boxes a new slide of
    this layout starts with (empty: kSlide's built-in layout of that
    name)."""
    name: str = ""
    slide: Slide = field(default_factory=Slide)
    placeholders: list = field(default_factory=list)
    type: str = "LayoutMaster"


def layout_master(deck, name: str):
    """The layout master called *name*, or None."""
    for lm in getattr(deck, "layout_masters", None) or []:
        if lm.name == name:
            return lm
    return None


def backdrop_of(deck, slide) -> tuple[list, str]:
    """What is drawn behind *slide*: (objects, background colour) — the
    main master's objects (unless the slide or its layout hides them),
    then its layout master's, and the layout's background when the slide
    has none of its own."""
    lm = layout_master(deck, getattr(slide, "layout", "") or "")
    objs: list = []
    hide = getattr(slide, "hide_master", False) or (
        lm is not None and lm.slide.hide_master)
    if not hide:
        objs += list(deck.master.objects)
    bg = ""
    if lm is not None:
        if not getattr(slide, "hide_master", False):
            objs += list(lm.slide.objects)
        bg = lm.slide.bg
    return objs, bg


# ---------------- JSON serialisation ----------------

def _glue(v) -> list:
    """A connector end's [shape uid, side], or [] when unusable."""
    if isinstance(v, (list, tuple)) and len(v) == 2 \
            and str(v[1]) in ("t", "r", "b", "l") and v[0]:
        return [str(v[0]), str(v[1])]
    return []


def deck_to_json(deck: Deck) -> str:
    return json.dumps(asdict(deck), indent=2, ensure_ascii=False)


_PICTURE_EFFECTS = {
    "brightness": 0.0, "contrast": 0.0, "sharpness": 0.0,
    "saturation": 1.0, "temperature": 0.0, "recolor": "",
    "recolor_color": "", "artistic": "", "artistic_amount": 0.5,
    "fade": "", "fade_start": 0.0, "fade_end": 0.5, "soft_edge": 0.0,
    "glow_color": "", "glow_size": 0.0, "reflection": 0.0, "mask": "",
}


def _picture_effects_from(d: dict) -> dict:
    """Picture-effect fields from JSON, typed like their defaults."""
    return {k: type(v)(d.get(k, v)) for k, v in _PICTURE_EFFECTS.items()}


def line_path(line) -> list[tuple[float, float]]:
    """A line's points in slide fractions: end 1, then for each Bézier
    segment its two controls and its end (just the two ends if straight)."""
    x0, y0 = line.x, line.y
    pts = [(x0, y0)]
    c = list(getattr(line, "curve", []) or [])
    if len(c) < 6:
        return pts + [(x0 + line.w, y0 + line.h)]
    for i in range(0, len(c) - len(c) % 6, 2):
        pts.append((x0 + c[i] * line.w, y0 + c[i + 1] * line.h))
    return pts


def elbow_points(line, aspect: float = 16 / 9) -> list[tuple[float, float]]:
    """An elbow connector's corners in slide fractions, end to end: it
    leaves a glued end straight out of that side of the shape (left /
    right: across, top / bottom: up or down) and bends at right angles
    once or twice; a free end goes the way the line mostly runs."""
    x1, y1 = line.x, line.y
    x2, y2 = line.x + line.w, line.y + line.h
    s = (line.start_to or [None, None])[1]
    e = (line.end_to or [None, None])[1]
    across = {"l": True, "r": True, "t": False, "b": False}
    sh, eh = across.get(s), across.get(e)
    if sh is None:
        sh = eh if eh is not None else abs(x2 - x1) * aspect >= abs(y2 - y1)
    if eh is None:
        eh = sh
    if sh and eh:
        mx = (x1 + x2) / 2
        return [(x1, y1), (mx, y1), (mx, y2), (x2, y2)]
    if not sh and not eh:
        my = (y1 + y2) / 2
        return [(x1, y1), (x1, my), (x2, my), (x2, y2)]
    if sh:
        return [(x1, y1), (x2, y1), (x2, y2)]
    return [(x1, y1), (x1, y2), (x2, y2)]


def _plain_blank_lines(text: str) -> str:
    """Files imported from PowerPoint by v0.141–0.143 stored empty lines as
    a literal ``\\mbox{}``, which the canvas shows as text. An empty line
    is now plain (the serializer makes it a visible blank line)."""
    if "\\mbox{}" not in text:
        return text
    return "\n".join("" if ln.strip() == "\\mbox{}" else ln
                     for ln in text.split("\n"))


def deck_from_json(s: str) -> Deck:
    return _build_deck(json.loads(s))


def _build_object(d: dict) -> SlideObject:
    t = d.get("type")
    if t == "SlideText":
        return SlideText(
            x=float(d.get("x", 0.1)), y=float(d.get("y", 0.1)),
            w=float(d.get("w", 0.4)), h=float(d.get("h", 0.15)),
            text=_plain_blank_lines(str(d.get("text", ""))),
            font_pt=int(d.get("font_pt", 20)),
            font_family=str(d.get("font_family", "")),
            color=str(d.get("color", "#000000")),
            fill=str(d.get("fill", "")),
            fill2=str(d.get("fill2", "")),
            gradient=str(d.get("gradient", "vertical")),
            align=str(d.get("align", "left")),
            bold=bool(d.get("bold", False)),
            italic=bool(d.get("italic", False)),
            line_spacing=float(d.get("line_spacing", 1.0)),
            char_spacing=float(d.get("char_spacing", 0.0)),
            valign=str(d.get("valign", "top")),
            columns=max(1, int(d.get("columns", 1))),
            text_dir=str(d.get("text_dir", "horz")),
            border_color=str(d.get("border_color", "")),
            border_width=float(d.get("border_width", 1.0)),
            corner=str(d.get("corner", "sharp")),
            border_style=str(d.get("border_style", "solid")),
            fill_opacity=float(d.get("fill_opacity", 1.0)),
            shadow=bool(d.get("shadow", False)),
            corner_radius=float(d.get("corner_radius", 4.0)),
            locked=bool(d.get("locked", True)),
            role=_role(d.get("role")),
            block=str(d.get("block", "")),
            block_title=str(d.get("block_title", "")),
            block_color=str(d.get("block_color", "")),
            group=int(d.get("group", 0)),
        )
    if t == "SlidePicture":
        return SlidePicture(
            x=float(d.get("x", 0.1)), y=float(d.get("y", 0.1)),
            w=float(d.get("w", 0.3)), h=float(d.get("h", 0.3)),
            path=str(d.get("path", "")),
            keep_aspect=bool(d.get("keep_aspect", True)),
            opacity=float(d.get("opacity", 1.0)),
            crop_l=float(d.get("crop_l", 0.0)),
            crop_t=float(d.get("crop_t", 0.0)),
            crop_r=float(d.get("crop_r", 0.0)),
            crop_b=float(d.get("crop_b", 0.0)),
            rotation=float(d.get("rotation", 0.0)),
            flip_h=bool(d.get("flip_h", False)),
            flip_v=bool(d.get("flip_v", False)),
            fill=str(d.get("fill", "")),
            fill2=str(d.get("fill2", "")),
            gradient=str(d.get("gradient", "vertical")),
            border_color=str(d.get("border_color", "")),
            border_width=float(d.get("border_width", 1.0)),
            corner=str(d.get("corner", "sharp")),
            border_style=str(d.get("border_style", "solid")),
            fill_opacity=float(d.get("fill_opacity", 1.0)),
            shadow=bool(d.get("shadow", False)),
            corner_radius=float(d.get("corner_radius", 4.0)),
            **_picture_effects_from(d),
            locked=bool(d.get("locked", True)),
            role=_role(d.get("role")),
            group=int(d.get("group", 0)),
        )
    if t == "SlideTable":
        rows = d.get("rows") or _default_rows()
        border = bool(d.get("border", True))
        # Migrate the legacy on/off ``border`` flag to the richer ``grid``.
        grid = str(d.get("grid", "")) or ("all" if border else "none")
        return SlideTable(
            x=float(d.get("x", 0.1)), y=float(d.get("y", 0.1)),
            w=float(d.get("w", 0.5)), h=float(d.get("h", 0.25)),
            rows=[[str(c) for c in row] for row in rows],
            font_pt=int(d.get("font_pt", 18)),
            font_family=str(d.get("font_family", "")),
            color=str(d.get("color", "#000000")),
            border=border,
            header=bool(d.get("header", True)),
            caption=str(d.get("caption", "")),
            align=str(d.get("align", "left")),
            grid=grid,
            rule_color=str(d.get("rule_color", TABLE_RULE)),
            rule_width=float(d.get("rule_width", 0.8)),
            header_bg=str(d.get("header_bg", TABLE_HEADER_BG)),
            header_fg=str(d.get("header_fg", TABLE_HEADER_FG)),
            striped=bool(d.get("striped", False)),
            stripe_color=str(d.get("stripe_color", "#F5F5F5")),
            fill=str(d.get("fill", "")),
            fill2=str(d.get("fill2", "")),
            gradient=str(d.get("gradient", "vertical")),
            border_color=str(d.get("border_color", "")),
            border_width=float(d.get("border_width", 1.0)),
            corner=str(d.get("corner", "sharp")),
            border_style=str(d.get("border_style", "solid")),
            fill_opacity=float(d.get("fill_opacity", 1.0)),
            shadow=bool(d.get("shadow", False)),
            corner_radius=float(d.get("corner_radius", 4.0)),
            locked=bool(d.get("locked", True)),
            role=_role(d.get("role")),
            group=int(d.get("group", 0)),
        )
    if t == "SlideLine":
        return SlideLine(
            x=float(d.get("x", 0.3)), y=float(d.get("y", 0.4)),
            w=float(d.get("w", 0.4)), h=float(d.get("h", 0.0)),
            color=str(d.get("color", "#000000")),
            width_pt=float(d.get("width_pt", 1.5)),
            arrow_start=bool(d.get("arrow_start", False)),
            arrow_end=bool(d.get("arrow_end", False)),
            style=str(d.get("style", "solid")),
            opacity=float(d.get("opacity", 1.0)),
            head_size=float(d.get("head_size", 1.0)),
            curve=[float(v) for v in d.get("curve", [])
                   ][:len(d.get("curve", [])) // 6 * 6],
            locked=bool(d.get("locked", True)),
            group=int(d.get("group", 0)),
            start_to=_glue(d.get("start_to")),
            end_to=_glue(d.get("end_to")),
            route="elbow" if d.get("route") == "elbow" else "straight",
        )
    if t == "SlideShape":
        return SlideShape(
            x=float(d.get("x", 0.3)), y=float(d.get("y", 0.3)),
            w=float(d.get("w", 0.28)), h=float(d.get("h", 0.22)),
            shape=str(d.get("shape", "rect")),
            fill=str(d.get("fill", "")),
            fill2=str(d.get("fill2", "")),
            gradient=str(d.get("gradient", "vertical")),
            border_color=str(d.get("border_color", "#000000")),
            border_width=float(d.get("border_width", 1.5)),
            style=str(d.get("style", "solid")),
            corner=str(d.get("corner", "sharp")),
            opacity=float(d.get("opacity", 1.0)),
            rotation=float(d.get("rotation", 0.0)),
            flip_h=bool(d.get("flip_h", False)),
            flip_v=bool(d.get("flip_v", False)),
            accent=str(d.get("accent", "")),
            accent_side=str(d.get("accent_side", "top")),
            accent_size=float(d.get("accent_size", 0.12)),
            locked=bool(d.get("locked", False)),
            group=int(d.get("group", 0)),
            text=str(d.get("text", "")),
            font_size=float(d.get("font_size", 18.0)),
            text_color=str(d.get("text_color", "")),
            text_rect=[float(v) for v in d.get("text_rect", [])][:4]
            if len(d.get("text_rect", []) or []) == 4 else [],
            text_bold=bool(d.get("text_bold", False)),
            text_italic=bool(d.get("text_italic", False)),
            text_align=str(d.get("text_align", "center")),
            text_valign=str(d.get("text_valign", "middle")),
            text_font=str(d.get("text_font", "")),
            text_spacing=float(d.get("text_spacing", 1.0)),
            uid=str(d.get("uid", "")),
            # [u, v], or [u, v, 1] for a smooth (curved) point.
            points=[[float(p[0]), float(p[1])] + ([1] if len(p) == 3
                                                  and p[2] else [])
                    for p in d.get("points", []) or []
                    if isinstance(p, (list, tuple)) and len(p) in (2, 3)],
        )
    if t == "SlideVideo":
        return SlideVideo(
            x=float(d.get("x", 0.25)), y=float(d.get("y", 0.25)),
            w=float(d.get("w", 0.5)), h=float(d.get("h", 0.45)),
            path=str(d.get("path", "")),
            poster=str(d.get("poster", "")),
            locked=bool(d.get("locked", False)),
            group=int(d.get("group", 0)),
            autoplay=bool(d.get("autoplay", False)),
            loop=bool(d.get("loop", False)),
            trim_start=max(0.0, float(d.get("trim_start", 0.0))),
            trim_end=max(0.0, float(d.get("trim_end", 0.0))),
            **{k: min(0.9, max(0.0, float(d.get(k, 0.0))))
               for k in ("crop_l", "crop_t", "crop_r", "crop_b")},
            brightness=min(1.0, max(-1.0, float(d.get("brightness", 0.0)))),
            contrast=min(1.0, max(-1.0, float(d.get("contrast", 0.0)))),
            fade_in=min(5.0, max(0.0, float(d.get("fade_in", 0.0)))),
            fade_out=min(5.0, max(0.0, float(d.get("fade_out", 0.0)))),
            volume=(d.get("volume") if d.get("volume") in VIDEO_VOLUMES
                    else "high"),
            full_screen=bool(d.get("full_screen", False)),
            hide=bool(d.get("hide", False)),
            rewind=bool(d.get("rewind", False)),
            bookmarks=sorted({round(max(0.0, float(b)), 2)
                              for b in d.get("bookmarks", []) or []
                              if isinstance(b, (int, float))}),
            captions=str(d.get("captions", "")),
        )
    raise ValueError(f"Unknown slide object type: {t!r}")


def object_to_dict(obj) -> dict:
    """Serialise a single slide object (for clipboard copy/paste)."""
    return asdict(obj)


def build_object(d: dict) -> SlideObject:
    """Rebuild a single slide object from its dict (clipboard paste)."""
    return _build_object(d)


def _build_slide(d: dict) -> Slide:
    # Locking moved from per-slide (`free`) to per-object (`locked`). Decks
    # saved before that have no per-object flag, so migrate from the slide:
    # an old "free" slide had freely placed objects (unlocked); an old
    # standard slide had beamer-placed objects (locked).
    slide_free = bool(d.get("free", True))
    objs = []
    flow_dicts = []
    for od in d.get("objects", []):
        obj = _build_object(od)
        if "locked" not in od:
            obj.locked = not slide_free
        if isinstance(obj, FLOWABLE):
            flow_dicts.append(od)
        objs.append(obj)
    if not any("role" in od for od in flow_dicts):
        # Before the whole-slide switch each box had its own padlock: a
        # slide with any locked box becomes a LaTeX-laid slide, its
        # unlocked boxes keep their place ("free" role).
        flow = [o for o in objs if isinstance(o, FLOWABLE)]
        slide_free = not any(o.locked for o in flow)
        if not slide_free:
            for o in flow:
                if not o.locked:
                    o.role = "free"
    slide = _make_slide(d, objs, slide_free)
    sync_locks(slide)
    return slide


# What a box is on a slide LaTeX lays out (Slide.free False), as
# PowerPoint's placeholders: "" content (flows in the frame body, side by
# side boxes as columns), "title" (\frametitle), "subtitle"
# (\framesubtitle), "free" (stays exactly where it is drawn).
ROLES = ("", "title", "subtitle", "free")


FLOWABLE = (SlideText, SlidePicture, SlideTable)


def _role(v) -> str:
    return v if v in ROLES else ""


def sync_locks(slide) -> None:
    """Keep every box's ``locked`` (LaTeX places it, no dragging) in step
    with the slide's switch and the box's role. Shapes, lines and videos
    are always drawn where they are."""
    for o in slide.objects:
        if isinstance(o, FLOWABLE):
            o.locked = (not slide.free) and o.role != "free"
        elif hasattr(o, "locked"):
            o.locked = False


def _make_slide(d, objs, slide_free):
    return Slide(
        objects=objs,
        title=str(d.get("title", "")),
        bg=str(d.get("bg", "")),
        bg_alpha=float(d.get("bg_alpha", 1.0)),
        free=slide_free,
        hidden=bool(d.get("hidden", False)),
        layout=str(d.get("layout", "")),
        section=str(d.get("section", "")),
        notes=str(d.get("notes", "")),
        hide_master=bool(d.get("hide_master", False)),
        transition=(d.get("transition") if d.get("transition")
                    in TRANSITIONS else ""),
        trans_option=str(d.get("trans_option", "")),
        trans_duration=min(10.0, max(0.1, float(d.get("trans_duration",
                                                      1.0)))),
        advance_click=bool(d.get("advance_click", True)),
        advance_after=max(0.0, float(d.get("advance_after", 0.0))),
        comments=[SlideComment(text=str(c.get("text", "")),
                               author=str(c.get("author", "")),
                               date=str(c.get("date", "")))
                  for c in d.get("comments", []) if isinstance(c, dict)],
    )


def blend_over_white(hex_color: str, alpha: float) -> str:
    """Composite *hex_color* at *alpha* (0..1) over white — the slide page
    is white, so a semi-transparent background reads as a tint. Returns a
    solid ``#RRGGBB`` so it works without any LaTeX transparency package."""
    h = (hex_color or "").lstrip("#")
    if len(h) != 6:
        return hex_color
    a = max(0.0, min(1.0, alpha))
    try:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    except ValueError:
        return hex_color
    r = round(r * a + 255 * (1 - a))
    g = round(g * a + 255 * (1 - a))
    b = round(b * a + 255 * (1 - a))
    return f"#{r:02X}{g:02X}{b:02X}"


def _build_deck(d: dict) -> Deck:
    if d.get("type") != "Deck":
        raise ValueError("Not a beamer deck")
    return Deck(
        slides=[_build_slide(s) for s in d.get("slides", [])],
        title=str(d.get("title", "Presentation")),
        author=str(d.get("author", "")),
        theme=_theme_of(d),
        font=_font_of(d),
        aspect=str(d.get("aspect", "169")),
        template=str(d.get("template", "Blank")),
        plain_frames=bool(d.get("plain_frames", False)),
        page_w_cm=float(d.get("page_w_cm", 0.0)),
        page_h_cm=float(d.get("page_h_cm", 0.0)),
        gap=float(d.get("gap", 0.0)),
        nav_symbols=bool(d.get("nav_symbols", False)),
        page_number=str(d.get("page_number", "none")),
        header=str(d.get("header", "")),
        foot_left=str(d.get("foot_left", "")),
        foot_center=str(d.get("foot_center", "")),
        foot_right=str(d.get("foot_right", "")),
        hf_skip_title=bool(d.get("hf_skip_title", False)),
        master=_build_slide(d.get("master", {})),
        layout_masters=[_build_layout_master(x)
                        for x in d.get("layout_masters", []) or []],
        guides=[[str(g[0]), float(g[1])] for g in d.get("guides", []) or []
                if isinstance(g, (list, tuple)) and len(g) == 2
                and str(g[0]) in ("h", "v")],
    )


def _build_layout_master(d: dict) -> LayoutMaster:
    return LayoutMaster(
        name=str(d.get("name", "")),
        slide=_build_slide(d.get("slide", {})),
        placeholders=[_build_object(o) for o in d.get("placeholders", [])
                      if isinstance(o, dict)])


def _theme_of(d: dict) -> str:
    """Light or Dark. Presentations from before the two themes kept a
    beamer theme and a custom theme layer: a dark custom background makes
    them Dark, anything else Light."""
    if "theme_spec" not in d:
        return slide_theme(d.get("theme"))
    spec = d.get("theme_spec") or {}
    bg = str(spec.get("canvas_bg", "")).lstrip("#") if spec.get(
        "enabled") else ""
    if len(bg) == 6:
        try:
            r, g, b = (int(bg[i:i + 2], 16) for i in (0, 2, 4))
            if 0.2126 * r + 0.7152 * g + 0.0722 * b < 100:
                return "Dark"
        except ValueError:
            pass
    return slide_theme(d.get("theme"))


def _font_of(d: dict) -> str:
    if "font" in d:
        return str(d.get("font") or "")
    spec = d.get("theme_spec") or {}
    return str(spec.get("font_family", "")) if spec.get("enabled") else ""


# ---------------- Z-order helpers ----------------

def raise_object(slide: Slide, index: int) -> int:
    """Move the object one step up the z-stack (towards the front).
    Returns the new index."""
    if 0 <= index < len(slide.objects) - 1:
        slide.objects[index], slide.objects[index + 1] = (
            slide.objects[index + 1], slide.objects[index])
        return index + 1
    return index


def lower_object(slide: Slide, index: int) -> int:
    """Move the object one step down the z-stack (towards the back)."""
    if 0 < index < len(slide.objects):
        slide.objects[index], slide.objects[index - 1] = (
            slide.objects[index - 1], slide.objects[index])
        return index - 1
    return index


def to_front(slide: Slide, index: int) -> int:
    if 0 <= index < len(slide.objects):
        obj = slide.objects.pop(index)
        slide.objects.append(obj)
        return len(slide.objects) - 1
    return index


def to_back(slide: Slide, index: int) -> int:
    if 0 <= index < len(slide.objects):
        obj = slide.objects.pop(index)
        slide.objects.insert(0, obj)
        return 0
    return index


def fit_rect(x: float, y: float, w: float, h: float, img_w: float,
             img_h: float, page_aspect: float) -> tuple[float, float,
                                                       float, float]:
    """The largest rectangle with the image's shape inside (x, y, w, h)
    (slide fractions), centred in it — a picture put into a placeholder
    fits it, never stretched. *page_aspect* = slide width / height."""
    if img_w <= 0 or img_h <= 0 or w <= 0 or h <= 0 or page_aspect <= 0:
        return x, y, w, h
    img = img_w / img_h
    box = (w * page_aspect) / h
    if img > box:                     # wider: full width
        nh = w * page_aspect / img
        return x, y + (h - nh) / 2, w, nh
    nw = h * img / page_aspect        # taller: full height
    return x + (w - nw) / 2, y, nw, h


def shape_label(shape):
    """A shape's laid-out text as the text box it prints as (slide
    coordinates), or None when the shape has no text or uses PowerPoint's
    default centred text."""
    r = getattr(shape, "text_rect", None)
    if not (getattr(shape, "text", "") or "").strip() or not r \
            or len(r) != 4:
        return None
    return SlideText(
        x=shape.x + r[0] * shape.w, y=shape.y + r[1] * shape.h,
        w=r[2] * shape.w, h=r[3] * shape.h, text=shape.text,
        font_pt=int(round(shape.font_size)), color=shape.text_color,
        bold=shape.text_bold, italic=shape.text_italic,
        align=shape.text_align, valign=shape.text_valign,
        font_family=shape.text_font, line_spacing=shape.text_spacing,
        locked=False)


def shape_text_color(shape) -> str:
    """The colour of a shape's text: its own, else black on a light (or
    no) fill and white on a dark one, as PowerPoint."""
    if getattr(shape, "text_color", ""):
        return shape.text_color
    fill = (getattr(shape, "fill", "") or "").lstrip("#")
    if len(fill) == 6:
        r, g, b = (int(fill[i:i + 2], 16) for i in (0, 2, 4))
        if 0.2126 * r + 0.7152 * g + 0.0722 * b < 140:
            return "#FFFFFF"
    return "#000000"
