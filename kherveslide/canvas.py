"""The slide canvas — graphics scene plus the movable / resizable boxes.

Geometry is stored in the model as ``0..1`` fractions of the slide; here
those map onto a fixed-height scene so the boxes can be dragged and
resized directly, and the same drawing code renders the little
thumbnails shown in the slide navigator.
"""
from __future__ import annotations

import html as _html
import math
import re

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import (
    QBrush, QColor, QFont, QFontMetricsF, QLinearGradient, QPainter,
    QPainterPath, QPen,
    QPixmap, QPolygonF, QTextBlockFormat, QTextCharFormat, QTextCursor,
    QTextDocument, QTextListFormat, QTextOption,
)
from PySide6.QtWidgets import (
    QGraphicsItem, QGraphicsObject, QGraphicsScene, QGraphicsView,
)

from .model import (
    Slide, SlideText, SlidePicture, SlideTable, SlideLine, SlideShape,
    SlideVideo, TABLE_HEADER_BG, TABLE_HEADER_FG, TABLE_RULE, line_path,
)
from . import shapes as _shapes


def effective_shape(obj) -> str:
    """A plain rectangle with rounded corners is drawn as a rounded rect."""
    if obj.shape == "rect" and getattr(obj, "corner", "sharp") == "rounded":
        return "rounded_rect"
    return obj.shape


def _inline_html(s: str) -> str:
    """Best-effort LaTeX inline → HTML for the canvas preview."""
    s = _html.escape(s)
    s = re.sub(r"\\textbf\{([^}]*)\}", r"<b>\1</b>", s)
    s = re.sub(r"\\textit\{([^}]*)\}", r"<i>\1</i>", s)
    s = re.sub(r"\\emph\{([^}]*)\}", r"<i>\1</i>", s)
    s = re.sub(r"\\textsuperscript\{([^}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"\\textsubscript\{([^}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\\(?:uline|underline)\{([^}]*)\}", r"<u>\1</u>", s)
    s = re.sub(r"\\sout\{([^}]*)\}", r"<s>\1</s>", s)
    s = re.sub(r"\\colorbox\[HTML\]\{([0-9A-Fa-f]{6})\}\{([^}]*)\}",
               r'<span style="background-color:#\1">\2</span>', s)
    # Keep inline-maths delimiters ($…$) visible: stripping them meant that
    # editing a box (and committing) silently dropped the $ and turned maths
    # into plain text. Showing the source lets it round-trip intact.
    # Escapes (\\% \\& \\_ …) stay as source here: the in-place editor
    # shows this, and whatever it shows is turned back into LaTeX on
    # commit — a bare % would comment out the rest of the line. Painting
    # resolves them (_pretty_inline_html).
    s = s.replace("\\\\", "<br>")
    return s


# ---- painting-only rendering of inline LaTeX (see latex_to_html) ----

_MATH_EXTRA = {
    "Rightarrow": "⇒", "Leftarrow": "⇐", "Leftrightarrow": "⇔",
    "rightarrow": "→", "to": "→", "leftarrow": "←", "mapsto": "↦",
    "times": "×", "cdot": "·", "approx": "≈", "sim": "∼", "infty": "∞",
    "pm": "±", "mp": "∓", "le": "≤", "ge": "≥", "leq": "≤", "geq": "≥",
    "neq": "≠", "ne": "≠", "equiv": "≡", "propto": "∝", "partial": "∂",
    "nabla": "∇", "hbar": "ℏ", "int": "∫", "iint": "∬", "oint": "∮",
    "sum": "∑", "prod": "∏", "in": "∈", "notin": "∉", "subset": "⊂",
    "cup": "∪", "cap": "∩", "forall": "∀", "exists": "∃", "degree": "°",
    "ldots": "…", "dots": "…", "cdots": "⋯", "circ": "∘", "ell": "ℓ",
    "langle": "⟨", "rangle": "⟩", "|": "‖", "prime": "′",
}
_MATH_FUNCS = {"sin", "cos", "tan", "ln", "log", "exp", "max", "min",
               "lim", "det", "sinh", "cosh", "tanh", "arg", "dim"}
_BLACKBOARD = {"R": "ℝ", "N": "ℕ", "Z": "ℤ", "Q": "ℚ", "C": "ℂ", "P": "ℙ"}
_SPACES = {",": "\u2009", ";": " ", ":": " ", " ": " ", "!": "",
           "quad": "\u2003", "qquad": "\u2003\u2003"}
_NAMED = {"red": "#FF0000", "green": "#00A000", "blue": "#0000FF",
          "orange": "#FF8000", "black": "#000000", "white": "#FFFFFF",
          "gray": "#808080", "purple": "#BF0040", "teal": "#008080",
          "cyan": "#00FFFF", "magenta": "#FF00FF", "brown": "#BF8040",
          "violet": "#800080", "olive": "#808000", "darkgray": "#404040"}
_symbol_glyphs: dict | None = None


def _math_glyphs() -> dict:
    global _symbol_glyphs
    if _symbol_glyphs is None:
        from . import symbols
        _symbol_glyphs = {latex[1:]: glyph
                          for latex, glyph in symbols.all_symbols()
                          if latex.startswith("\\") and len(glyph) <= 2}
        _symbol_glyphs.update(_MATH_EXTRA)
    return _symbol_glyphs


def _group(src: str, j: int) -> tuple[str, int]:
    """The {…} group (or single token) starting at *j*."""
    while j < len(src) and src[j] == " ":
        j += 1
    if j >= len(src):
        return "", j
    if src[j] == "{":
        depth = 0
        for k in range(j, len(src)):
            depth += {"{": 1, "}": -1}.get(src[k], 0)
            if depth == 0:
                return src[j + 1:k], k + 1
        return src[j + 1:], len(src)
    if src[j] == "\\":
        m = re.match(r"\\([A-Za-z]+|.)", src[j:])
        return m.group(0), j + len(m.group(0))
    return src[j], j + 1


_BINARY = {"=": " = ", "+": " + ", "-": " − ", "<": " &lt; ",
           ">": " &gt; "}
# Commands TeX spaces like binary operators / relations.
_SPACED_CMDS = {"times", "cdot", "approx", "pm", "mp", "le", "ge", "leq",
                "geq", "neq", "ne", "equiv", "sim", "propto", "to",
                "rightarrow", "Rightarrow", "leftarrow", "Leftarrow",
                "Leftrightarrow", "in", "notin", "subset"}


def math_to_html(src: str, top: bool = True) -> str:
    """Inline maths as readable HTML: italic variables, upright numbers
    and functions, Unicode symbols, sub/superscripts, a/b fractions, √.
    Relations and +/− get spaces at the top level, as TeX sets them."""
    glyphs = _math_glyphs()
    out: list[str] = []
    i = 0
    while i < len(src):
        c = src[i]
        if c == "\\":
            m = re.match(r"\\([A-Za-z]+|.)", src[i:])
            name = m.group(1)
            i += len(m.group(0))
            if name in ("frac", "dfrac", "tfrac"):
                a, i = _group(src, i)
                b, i = _group(src, i)
                # Brackets where a / b would be ambiguous: (a − b)/(c + d).
                fa, fb = math_to_html(a, False), math_to_html(b, False)
                fa = f"({fa})" if re.search(r"[-+]", a.strip()[1:]) else fa
                fb = f"({fb})" if re.search(r"[-+]", b.strip()[1:]) else fb
                out.append(f"{fa}/{fb}")
            elif name == "sqrt":
                a, i = _group(src, i)
                inner = math_to_html(a, False)
                out.append("√" + (inner if len(a) <= 1 else f"({inner})"))
            elif name == "mathbb":
                a, i = _group(src, i)
                out.append("".join(_BLACKBOARD.get(ch, ch) for ch in a))
            elif name in ("mathrm", "text", "textrm", "operatorname",
                          "mathsf", "textup"):
                a, i = _group(src, i)
                out.append(_html.escape(a))
            elif name in ("mathbf", "boldsymbol", "textbf"):
                a, i = _group(src, i)
                out.append(f"<b>{math_to_html(a, False)}</b>")
            elif name in ("left", "right", "displaystyle", "big", "Big",
                          "bigl", "bigr", "limits", "nolimits"):
                pass
            elif name in _MATH_FUNCS:
                nxt = src[i:].lstrip()[:1]
                out.append(name if nxt in ("(", "", "^", "_")
                           else name + "\u2009")
            elif name in _SPACES:
                out.append(_SPACES[name])
            elif name in glyphs:
                g = _html.escape(glyphs[name])
                out.append(f" {g} " if top and name in _SPACED_CMDS and out
                           else g)
            elif len(name) == 1:                 # \{ \% \& …
                out.append(_html.escape(name))
            else:
                out.append(_html.escape(name))
        elif c in "^_":
            a, i = _group(src, i + 1)
            tag = "sup" if c == "^" else "sub"
            out.append(f"<{tag}>{math_to_html(a, False)}</{tag}>")
        elif c.isalpha():
            out.append(f"<i>{c}</i>")
            i += 1
        elif c in "{} ":
            i += 1
        elif c == "'":
            out.append("′")
            i += 1
        elif top and c in _BINARY and out:      # not a leading sign
            out.append(_BINARY[c])
            i += 1
        elif c == "-":
            out.append("−")
            i += 1
        else:
            out.append(_html.escape(c))
            i += 1
    return "".join(out)


def _textcolor(s: str) -> str:
    """\\textcolor{name}{x} / \\textcolor[HTML]{RRGGBB}{x} → coloured span
    (on already-converted text)."""
    pat = re.compile(r"\\textcolor(?:\[HTML\])?\{([^}]*)\}\{")
    while True:
        m = pat.search(s)
        if not m:
            return s
        body, end = _group(s, m.end() - 1)
        spec = m.group(1)
        if re.fullmatch(r"[0-9A-Fa-f]{6}", spec):
            colour = "#" + spec
        else:
            colour = _NAMED.get(spec.split("!")[0], "#000000")
        s = (s[:m.start()] + f'<span style="color:{colour}">{body}</span>'
             + s[end:])


def _pretty_inline_html(s: str) -> str:
    """Text as it prints: maths rendered, escapes and dashes resolved."""
    parts = re.split(r"(?<!\\)\$(.+?)(?<!\\)\$|\\\((.+?)\\\)", s)
    out: list[str] = []
    for k, part in enumerate(parts):
        if part is None:
            continue
        if k % 3 == 0:                            # plain text
            t = _inline_html(part)
            t = t.replace("\\textbar{}", "|").replace("\\textbar", "|")
            t = t.replace("\\&amp;", "&amp;").replace("\\%", "%")
            t = t.replace("\\_", "_").replace("\\#", "#")
            t = t.replace("\\{", "{").replace("\\}", "}")
            t = t.replace("\\,", "\u2009").replace("\\;", " ")
            t = t.replace("\\ ", " ").replace("~", "\u00a0")
            t = t.replace("\\$", "$").replace("---", "—").replace("--", "–")
            # TeX's quote ligatures, as they print.
            t = (t.replace("``", "“").replace("''", "”")
                 .replace("&#x27;&#x27;", "”").replace("&#39;&#39;", "”"))
            t = t.replace("\\today", _today())
            out.append(t)
        else:                                     # $…$ or \(…\)
            out.append(math_to_html(part))
    return _textcolor("".join(out))


def _today() -> str:
    from datetime import date
    d = date.today()
    return f"{d:%B} {d.day}, {d.year}"


def _math_only(text: str) -> str | None:
    """If *text* is a single math expression ($…$, \\[…\\] or \\(…\\)),
    return the inner LaTeX; otherwise None."""
    t = (text or "").strip()
    if len(t) >= 2 and t.startswith("$") and t.endswith("$") \
            and "$" not in t[1:-1]:
        return t[1:-1].strip()
    if t.startswith("\\[") and t.endswith("\\]"):
        return t[2:-2].strip()
    if t.startswith("\\(") and t.endswith("\\)"):
        return t[2:-2].strip()
    return None


def _ce_sans(latex: str) -> str:
    """mhchem sets formulas in the text font (beamer's sans) with a long
    arrow; the canvas draws them the same way."""
    return (latex.replace("\\mathrm{", "\\mathsf{")
            .replace("\\rightarrow", "\\longrightarrow"))


def rewrap_math(original: str, latex: str) -> str:
    """Put *latex* back inside whichever delimiters *original* used, so
    re-editing a display equation doesn't silently demote it to inline."""
    t = (original or "").strip()
    if t.startswith("\\["):
        return f"\\[{latex}\\]"
    if t.startswith("\\("):
        return f"\\({latex}\\)"
    return f"${latex}$"


def latex_to_html(text: str, pretty: bool = False) -> str:
    """Render a text box's LaTeX-ish content as HTML so itemize/enumerate
    look like real bullet / numbered lists on the canvas — including nested
    sub-levels (an itemize/enumerate opened inside an \\item).

    *pretty* is for painting only: inline maths, escapes, dashes and
    colours are shown as they print. The in-place editor keeps it False,
    because what it shows is converted back to LaTeX on commit."""
    inline = _pretty_inline_html if pretty else _inline_html
    out: list[str] = []
    tags: list[str] = []        # open list tags, outermost first
    li_open: list[bool] = []    # is there an unclosed <li> at each level

    def close_li():
        if li_open and li_open[-1]:
            out.append("</li>")
            li_open[-1] = False

    def close_all():
        while tags:
            close_li()
            out.append(f"</{tags.pop()}>")
            li_open.pop()

    for raw in (text or "").split("\n"):
        s = raw.strip()
        mb = re.match(r"\\begin\{(itemize|enumerate)\}", s)
        if mb:
            tag = "ol" if mb.group(1) == "enumerate" else "ul"
            out.append(f"<{tag}>")          # nests inside the open <li> if any
            tags.append(tag)
            li_open.append(False)
            continue
        if re.match(r"\\end\{(itemize|enumerate)\}", s):
            close_li()
            if tags:
                out.append(f"</{tags.pop()}>")
                li_open.pop()
            continue
        if s.startswith("\\item") and tags:
            close_li()
            out.append(f"<li>{inline(s[len('\\item'):].strip())}")
            li_open[-1] = True
            continue
        close_all()
        out.append(f"<div>{inline(s)}</div>" if s else "<br>")
    close_all()
    return "".join(out) or "&nbsp;"


def _block_latex(block) -> str:
    """One QTextBlock -> LaTeX, wrapping bold/italic runs."""
    parts = []
    it = block.begin()
    seen = False
    while not it.atEnd():
        frag = it.fragment()
        if frag.isValid():
            seen = True
            t = frag.text()
            cf = frag.charFormat()
            f = cf.font()
            va = cf.verticalAlignment()
            if va == QTextCharFormat.AlignSuperScript:
                t = f"\\textsuperscript{{{t}}}"
            elif va == QTextCharFormat.AlignSubScript:
                t = f"\\textsubscript{{{t}}}"
            if f.underline():
                t = f"\\uline{{{t}}}"
            if f.strikeOut():
                t = f"\\sout{{{t}}}"
            if f.italic():
                t = f"\\textit{{{t}}}"
            if f.bold():
                t = f"\\textbf{{{t}}}"
            bg = cf.background()
            if bg.style() != Qt.NoBrush and bg.color().alpha() > 0:
                hexv = bg.color().name()[1:].upper()
                t = f"\\colorbox[HTML]{{{hexv}}}{{{t}}}"
            parts.append(t)
        it += 1
    return "".join(parts) if seen else block.text()


def document_to_latex(doc: QTextDocument) -> str:
    """Inverse of :func:`latex_to_html`: turn the rich edited document back
    into LaTeX — bullet/numbered lists become itemize/enumerate, bold and
    italic runs become \\textbf/\\textit. Other text passes through, so
    inline maths like ``$x^2$`` survives a round-trip."""
    lines: list[str] = []
    stack: list[str] = []        # open envs, one per nesting level
    _ENUM = (QTextListFormat.ListDecimal, QTextListFormat.ListLowerAlpha,
             QTextListFormat.ListUpperAlpha, QTextListFormat.ListLowerRoman,
             QTextListFormat.ListUpperRoman)

    def close_to(depth):
        while len(stack) > depth:
            lines.append(f"\\end{{{stack.pop()}}}")

    block = doc.begin()
    while block.isValid():
        tl = block.textList()
        text = _block_latex(block)
        if tl is not None:
            level = max(1, tl.format().indent())
            env = "enumerate" if tl.format().style() in _ENUM else "itemize"
            close_to(level)                       # leave deeper levels
            if len(stack) == level and stack[-1] != env:
                lines.append(f"\\end{{{stack.pop()}}}")
            while len(stack) < level:             # open up to this level
                lines.append(f"\\begin{{{env}}}")
                stack.append(env)
            lines.append("  " * level + f"\\item {text}")
        else:
            close_to(0)
            lines.append(text)
        block = block.next()
    close_to(0)
    return "\n".join(lines).strip("\n")


SCENE_H = 720.0                 # slide height in scene units (px)
# Turns a font's pt size into canvas pixels: px per pt on a default 16:9 slide (beamer's 9 cm high page); decks with
# another aspect get theirs from page_size_px.
FONT_SCALE = SCENE_H / (9.0 * 72.27 / 2.54)
HANDLE = 9.0                    # half-size of a resize handle, in px
SEL_FRAME = "#8C8C8C"           # PowerPoint's grey selection frame


def _draw_turn_arrow(painter, c: QPointF, r: float, colour, w: float):
    """A circular arrow (the turn sign) of radius *r* round *c*."""
    pen = QPen(colour, w)
    pen.setCapStyle(Qt.RoundCap)
    painter.setPen(pen)
    painter.setBrush(Qt.NoBrush)
    painter.drawArc(QRectF(c.x() - r, c.y() - r, 2 * r, 2 * r),
                    70 * 16, 280 * 16)
    a = math.radians(70)
    tip = QPointF(c.x() + r * math.cos(a), c.y() - r * math.sin(a))
    painter.setBrush(colour)
    painter.setPen(Qt.NoPen)
    s = r * 0.75
    painter.drawPolygon(QPolygonF([tip + QPointF(s * 0.9, -s * 0.1),
                                   tip + QPointF(-s * 0.5, -s * 0.8),
                                   tip + QPointF(-s * 0.3, s * 0.8)]))


_ROT_CURSOR = None


def rotate_cursor():
    """The mouse over a rotate handle: a circular arrow, as PowerPoint."""
    global _ROT_CURSOR
    if _ROT_CURSOR is None:
        from PySide6.QtGui import QCursor
        pm = QPixmap(48, 48)
        pm.setDevicePixelRatio(2.0)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing, True)
        c = QPointF(12, 12)
        _draw_turn_arrow(p, c, 7.5, QColor("white"), 4.2)   # white halo
        _draw_turn_arrow(p, c, 7.5, QColor("black"), 2.0)
        p.end()
        _ROT_CURSOR = QCursor(pm, 12, 12)
    return _ROT_CURSOR


def paint_handle(painter, c, radius: float = 5.0) -> None:
    """PowerPoint's resize handle: a small white disc, grey rim, a touch
    of shadow. (The hit area stays HANDLE wide.)"""
    painter.save()
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setPen(Qt.NoPen)
    painter.setBrush(QColor(0, 0, 0, 40))
    painter.drawEllipse(QPointF(c.x(), c.y() + 0.8), radius + 0.6,
                        radius + 0.6)
    pen = QPen(QColor("#7A7A7A"), 1)
    pen.setCosmetic(True)
    painter.setPen(pen)
    painter.setBrush(QColor(255, 255, 255))
    painter.drawEllipse(c, radius, radius)
    painter.restore()
MIN_PX = 24.0                   # smallest box dimension
ROT_OFF = 26.0                  # the rotate handle's distance above the box


def shift_held() -> bool:
    from PySide6.QtWidgets import QApplication
    return bool(QApplication.keyboardModifiers() & Qt.ShiftModifier)


def snap_45(fixed: QPointF, p: QPointF) -> QPointF:
    """*p* moved onto the nearest 0 / 45 / 90° ray from *fixed* (Shift
    while drawing a line, as PowerPoint)."""
    v = p - fixed
    n = math.hypot(v.x(), v.y())
    if n < 1e-9:
        return p
    a = round(math.atan2(v.y(), v.x()) / (math.pi / 4)) * (math.pi / 4)
    return QPointF(fixed.x() + n * math.cos(a), fixed.y() + n * math.sin(a))


def snap_angle(deg: float, fine: bool = False) -> float:
    """A dragged angle as PowerPoint gives it: in (-180, 180], whole
    degrees, held at 0 / 90 / 180 / -90 within 3°; *fine* (Shift) snaps to
    15° steps."""
    a = (deg + 180.0) % 360.0 - 180.0
    if fine:
        a = round(a / 15.0) * 15.0
    else:
        for t in (-180.0, -90.0, 0.0, 90.0, 180.0):
            if abs(a - t) <= 3.0:
                a = t
        a = round(a)
    if a <= -180.0:
        a += 360.0
    return float(a)

# WYSIWYG body font: beamer's own Latin Modern Sans (loaded from tectonic's
# cache by latex_fonts), so the canvas text has the PDF's shapes and widths.
# Calibri / Carlito are the closest stand-ins until the cache has the fonts;
# the trailing families keep it sane on other machines.
CANVAS_FONT_FAMILIES = ["Latin Modern Sans", "Calibri", "Carlito",
                        "Segoe UI", "Helvetica"]
SERIF_FONT_FAMILIES = ["Latin Modern Roman", "Georgia", "Times New Roman",
                       "serif"]
MONO_FONT_FAMILIES = ["Latin Modern Mono", "Consolas", "Courier New",
                      "monospace"]
# The deck-wide default family ("sf" or "rm"), following the theme's font
# choice: beamer's serif font theme sets the whole slide in Roman.
_body_family = "sf"


# A theme typeface's Qt family (e.g. "Carlito") drawn in front of the
# sans stack, so the canvas wraps text where the PDF does.
_body_typeface = ""


def set_body_family(family: str, typeface: str = "") -> None:
    global _body_family, _body_typeface
    _body_family = "rm" if family == "rm" else "sf"
    _body_typeface = typeface or ""


# The slide theme's text colour (Light: black, Dark: white): what a text
# box or table with no colour of its own is drawn in, as in the PDF.
_text_color = "#000000"


def set_text_color(hex_color: str) -> None:
    global _text_color
    _text_color = hex_color or "#000000"


def text_color(colour: str = "") -> str:
    """What a box's text colour draws as: "" and black mean the theme's
    text colour — the serializer writes no \\textcolor for them, so the
    PDF shows them white on a Dark slide."""
    if not colour or colour.upper() == "#000000":
        return _text_color
    return colour


def _sans_families() -> list[str]:
    return ([_body_typeface] if _body_typeface else []) + CANVAS_FONT_FAMILIES


# The theme's own itemize bullets, cut from the backdrop's probe pages
# (see bullets.py): {level: [(BulletGlyph, QImage), ...]}. Empty until a
# backdrop compile has run — the canvas then keeps Qt's plain discs.
_BULLETS: dict = {}


def set_bullet_glyphs(glyphs: dict) -> None:
    global _BULLETS
    _BULLETS = dict(glyphs or {})


def _bullet_for(level: int, size_pt: float):
    if not _BULLETS:
        return None
    entries = _BULLETS.get(level) or _BULLETS.get(max(_BULLETS))
    if not entries:
        return None
    return min(entries, key=lambda e: abs(e[0].size_pt - size_pt))


_BULLET_STYLES = (QTextListFormat.ListDisc, QTextListFormat.ListCircle,
                  QTextListFormat.ListSquare,
                  QTextListFormat.ListStyleUndefined)


def bullet_blocks(doc: QTextDocument) -> list:
    """(block, level) of every bulleted (not numbered) list item."""
    items = []
    block = doc.begin()
    while block.isValid():
        lst = block.textList()
        if lst is not None and lst.format().style() in _BULLET_STYLES:
            items.append((block, max(1, lst.format().indent())))
        block = block.next()
    return items


def hide_list_markers(doc: QTextDocument) -> bool:
    """Give bulleted lists the marker-less style (Qt draws nothing for it,
    and it still converts back to itemize) so the theme's bullets can be
    painted instead. Returns True if anything changed."""
    changed = False
    seen = set()
    block = doc.begin()
    while block.isValid():
        lst = block.textList()
        if lst is not None and id(lst) not in seen:
            seen.add(id(lst))
            fmt = lst.format()
            if fmt.style() in _BULLET_STYLES[:3]:
                fmt.setStyle(QTextListFormat.ListStyleUndefined)
                lst.setFormat(fmt)
                changed = True
        block = block.next()
    return changed


def _prepare_bullets(doc: QTextDocument, size_pt: float,
                     font_px: float) -> list:
    """Swap Qt's list markers for the theme's bullets: hide the markers,
    indent like beamer, and return the (block, level) pairs _draw_bullets
    paints next to."""
    if not _BULLETS:
        return []
    first = _bullet_for(1, size_pt)
    if first is not None and first[0].indent_em > 0:
        doc.setIndentWidth(first[0].indent_em * font_px)
    hide_list_markers(doc)
    return bullet_blocks(doc)


def themed_bullets() -> bool:
    """True once the theme's bullets are known (a backdrop compiled)."""
    return bool(_BULLETS)


def style_box_document(doc: QTextDocument, obj, text: str,
                       font_scale: float, editing: bool = False
                       ) -> tuple[float, list]:
    """Lay a text box's content into *doc* exactly as the canvas draws it
    — font, weight, colour, alignment, TeX spacing and the theme's
    bullets. Shared by the canvas painter and the in-place editor, so
    editing a box doesn't change how it looks. Returns (font_px, bullet
    blocks)."""
    font = canvas_font(max(6.0, obj.font_pt * font_scale))
    _apply_font_family(font, getattr(obj, "font_family", ""))
    font.setBold(obj.bold)
    font.setItalic(obj.italic)
    cs = float(getattr(obj, "char_spacing", 0.0) or 0.0)
    if cs:
        font.setLetterSpacing(QFont.AbsoluteSpacing, cs * font_scale)
    doc.setDefaultFont(font)
    align = {"center": Qt.AlignHCenter, "right": Qt.AlignRight,
             "justify": Qt.AlignJustify}.get(obj.align, Qt.AlignLeft)
    opt = QTextOption(align)
    opt.setWrapMode(QTextOption.WrapAtWordBoundaryOrAnywhere)
    doc.setDefaultTextOption(opt)
    colour = text_color(obj.color)
    doc.setHtml(f'<div style="color:{colour}">'
                f'{latex_to_html(text, pretty=not editing)}</div>')
    font_px = obj.font_pt * font_scale
    bullets = _prepare_bullets(doc, obj.font_pt, font_px)
    # Same leading as the serializer's \fontsize{pt}{lead}.
    spacing = max(0.5, float(getattr(obj, "line_spacing", 1.0) or 1.0))
    _apply_tex_spacing(doc, round(obj.font_pt * 1.2 * spacing) * font_scale,
                       font_scale)
    doc.setDocumentMargin(0)
    return font_px, bullets


# beamer's list spacing (beamerbaselocalstructure.sty), in pt: the gap
# before a list (\topsep) and between its items (\itemsep), per level.
_TOPSEP_PT = {1: 3.0}
_ITEMSEP_PT = {1: 3.0}
_NESTED_TOPSEP_PT = 2.0


def _list_level(block) -> int:
    lst = block.textList()
    return max(1, lst.format().indent()) if lst is not None else 0


def _apply_tex_spacing(doc: QTextDocument, lead_px: float,
                       pt_px: float) -> None:
    """Lay the text out with TeX's spacing instead of Qt's: lines exactly
    one baselineskip apart (the lead of the box's fontsize), and beamer's
    topsep / itemsep around and between list items."""
    prev = 0
    block = doc.begin()
    while block.isValid():
        level = _list_level(block)
        top = 0.0
        if level and level > prev:          # a list (or sub-list) opens
            top = _TOPSEP_PT.get(level, _NESTED_TOPSEP_PT)
        elif level and level == prev:       # next item, same level
            top = _ITEMSEP_PT.get(level, 0.0)
        elif level and level < prev:        # back out of a sub-list
            top = max(_NESTED_TOPSEP_PT, _ITEMSEP_PT.get(level, 0.0))
        elif prev and not level:            # text after a list
            top = _TOPSEP_PT.get(prev, _NESTED_TOPSEP_PT)
        fmt = block.blockFormat()
        fmt.setTopMargin(top * pt_px)
        fmt.setBottomMargin(0)
        fmt.setLineHeight(lead_px,
                          QTextBlockFormat.LineHeightTypes.FixedHeight.value)
        QTextCursor(block).setBlockFormat(fmt)
        prev = level
        block = block.next()


def _first_baseline_shift(doc: QTextDocument) -> float:
    """How far to move the laid-out text so its first baseline sits where
    TeX puts it: the tallest glyph of the first line touching the top of
    the box (plus any list topsep), not Qt's full font ascent below it."""
    doc.documentLayout().documentSize()     # Qt lays out lazily
    block = doc.begin()
    layout = block.layout() if block.isValid() else None
    if layout is None or layout.lineCount() == 0:
        return 0.0
    line = layout.lineAt(0)
    text = block.text()[line.textStart():line.textStart() + line.textLength()]
    it = block.begin()
    font = doc.defaultFont()
    if not it.atEnd():
        font = it.fragment().charFormat().font()
    tall = -QFontMetricsF(font).tightBoundingRect(text or "x").top()
    actual = layout.position().y() + line.y() + line.ascent()
    want = block.blockFormat().topMargin() + tall
    return want - actual


def _draw_bullets(painter, items: list, size_pt: float,
                  font_px: float) -> None:
    for block, level in items:
        hit = _bullet_for(level, size_pt)
        layout = block.layout()
        if hit is None or layout is None or layout.lineCount() == 0:
            continue
        g, img = hit
        line = layout.lineAt(0)
        pos = layout.position()
        text_x = pos.x() + line.x()
        baseline = pos.y() + line.y() + line.ascent()
        w, h = g.width_em * font_px, g.height_em * font_px
        painter.drawImage(
            QRectF(text_x - g.gap_em * font_px - w,
                   baseline - g.top_em * font_px, w, h), img)


def set_font_px(font: QFont, px: float) -> None:
    """Size *font* to *px* pixels, rounded to the nearest whole pixel
    (QFont only takes whole pixels; truncating made canvas text up to a
    few percent smaller than the PDF's, and a point size is converted at
    each device's own DPI, which on a Mac drew it far too big)."""
    font.setPixelSize(max(1, int(round(px))))


def canvas_font(pixel_size: float = 0, *, stretch: int = 0) -> QFont:
    """A QFont using the WYSIWYG body family stack, *pixel_size* pixels
    high (fractions kept)."""
    fams = SERIF_FONT_FAMILIES if _body_family == "rm" else _sans_families()
    f = QFont(fams[0])
    f.setFamilies(fams)
    if pixel_size:
        set_font_px(f, pixel_size)
    if stretch:
        f.setStretch(stretch)
    return f


def _apply_font_family(font: QFont, family: str) -> None:
    """Reflect a box's font on the canvas: beamer's own families
    (rm/sf/tt), a LaTeX font (its files from tectonic's cache — until
    they're there, the nearest generic family) or this computer's font."""
    from . import fonts
    if family and not fonts.is_generic(family):
        entry = fonts.LATEX_FONTS.get(family)
        if entry is None:                       # an installed font
            font.setFamilies([family] + _sans_families())
            return
        from . import latex_fonts
        qt = latex_fonts.box_font(family)
        if qt:
            font.setFamilies([qt] + _sans_families())
            return
        family = fonts.KIND_FALLBACK[entry[0]]
    if family == "rm":
        font.setFamilies(SERIF_FONT_FAMILIES)
        font.setStyleHint(QFont.Serif)
    elif family == "tt":
        font.setFamilies(MONO_FONT_FAMILIES)
        font.setStyleHint(QFont.Monospace)
    elif family == "sf":
        font.setFamilies(_sans_families())
        font.setStyleHint(QFont.SansSerif)

_ASPECT_RATIO = {              # width : height multiplier
    "169": 16 / 9, "1610": 16 / 10, "43": 4 / 3,
    "32": 3 / 2, "54": 5 / 4, "141": 1.41,
}

# Resize-handle ids, clockwise from top-left.
TL, T, TR, R, BR, B, BL, L = range(8)
_LEFT = {TL, L, BL}
_RIGHT = {TR, R, BR}
_TOP = {TL, T, TR}
_BOTTOM = {BL, B, BR}


def scene_width(aspect: str) -> float:
    return SCENE_H * _ASPECT_RATIO.get(aspect, 16 / 9)


_CM_TO_PT = 72.27 / 2.54
# beamer's paper height per aspectratio preset, in cm (beamer.cls). The
# canvas page is SCENE_H px high whatever the aspect, so px-per-pt — and
# with it every font size on the canvas — depends on the real height: a
# 16:9 slide is 9 cm, not the 9.6 cm of 4:3.
_BEAMER_H_CM = {"169": 9.0, "1610": 10.0, "43": 9.6, "32": 9.0,
                "54": 10.0, "141": 10.5}


def content_cm(deck) -> tuple[float, float]:
    """The width and height (cm) that an object's 0..1 fractions span:
    the slide's real size (beamer's paper) less the presentation's gap."""
    if deck.page_w_cm > 0 and deck.page_h_cm > 0:
        w, h = deck.page_w_cm, deck.page_h_cm
    else:
        h = _BEAMER_H_CM.get(deck.aspect, 9.0)
        w = h * _ASPECT_RATIO.get(deck.aspect, 16 / 9)
    g = getattr(deck, "gap", 0.0) or 0.0
    return w * (1 - 2 * g), h * (1 - 2 * g)


def page_size_px(aspect: str, w_cm: float = 0.0, h_cm: float = 0.0):
    """Return (page_w_px, page_h_px, font_scale). Height is fixed at
    SCENE_H; width follows the aspect or custom cm size. font_scale turns
    a pt font size into canvas pixels for the page's real height."""
    if w_cm > 0 and h_cm > 0:
        ratio = w_cm / h_cm
        h_pt = h_cm * _CM_TO_PT
    else:
        ratio = _ASPECT_RATIO.get(aspect, 16 / 9)
        h_pt = _BEAMER_H_CM.get(aspect, 9.0) * _CM_TO_PT
    return SCENE_H * ratio, SCENE_H, SCENE_H / h_pt


class BoxItem(QGraphicsObject):
    """A movable, eight-handle-resizable rectangle bound to a model
    object. Coordinates are 0..1 within the page's content area (page
    minus the deck's gap); this maps them to scene pixels. Subclasses
    paint the content."""

    geometryChanged = Signal()
    doubleClicked = Signal()
    lockToggled = Signal()

    def __init__(self, obj, page_w: float, page_h: float, gap: float = 0.0,
                 font_scale: float = FONT_SCALE):
        super().__init__()
        self.obj = obj
        self._pw = page_w
        self._ph = page_h
        self._gap = gap
        self._font_scale = font_scale
        self._hover = False
        cw, ch, ox, oy = self._content()
        self._rect = QRectF(0, 0, max(MIN_PX, obj.w * cw),
                            max(MIN_PX, obj.h * ch))
        self.setPos(ox + obj.x * cw, oy + obj.y * ch)
        self.setFlags(
            QGraphicsItem.ItemIsSelectable
            | QGraphicsItem.ItemSendsGeometryChanges)
        self.setAcceptHoverEvents(True)
        self._resize_handle: int | None = None
        self._press_scene = QPointF()
        self._start_rect = QRectF()
        self._start_pos = QPointF()
        self._rotating = False
        self._apply_lock()

    # Pictures and shapes turn with a handle above them, as PowerPoint.
    ROTATABLE = False

    def _rot_handle(self) -> QPointF | None:
        if not (self.ROTATABLE and self.isSelected()
                and getattr(self, "_crop", None) is None):
            return None
        return QPointF(self._rect.center().x(), self._rect.top() - ROT_OFF)

    def _angle(self) -> float:
        return (getattr(self.obj, "rotation", 0.0) or 0.0) \
            if self.ROTATABLE else 0.0

    def _unrot(self, pos: QPointF) -> QPointF:
        """*pos* in the box's own (unturned) frame: the frame and handles
        turn with the object, as PowerPoint's."""
        a = self._angle()
        if not a:
            return pos
        c = self._rect.center()
        t = math.radians(-a)
        dx, dy = pos.x() - c.x(), pos.y() - c.y()
        return QPointF(c.x() + dx * math.cos(t) - dy * math.sin(t),
                       c.y() + dx * math.sin(t) + dy * math.cos(t))

    def _turned_anchor(self, hd, x, y, w, h):
        """A turned box resized by handle *hd*: the new top-left (x, y) that
        keeps the opposite corner (or side middle) where it was on the
        slide, as PowerPoint."""
        t = math.radians(self._angle())
        cos, sin = math.cos(t), math.sin(t)

        def anchor(X, Y, W, H):
            ax = 0.0 if hd in _RIGHT else W if hd in _LEFT else W / 2
            ay = 0.0 if hd in _BOTTOM else H if hd in _TOP else H / 2
            dx, dy = ax - W / 2, ay - H / 2
            return (X + W / 2 + dx * cos - dy * sin,
                    Y + H / 2 + dx * sin + dy * cos)
        sr, sp = self._start_rect, self._start_pos
        ox, oy = anchor(sp.x(), sp.y(), sr.width(), sr.height())
        nx, ny = anchor(x, y, w, h)
        return x + ox - nx, y + oy - ny

    def snap_local(self) -> list:
        """Points other objects snap to, in item coords: the corners, the
        middle of each side and the centre — turned with the object."""
        r = self._rect
        c = r.center()
        pts = [r.topLeft(), r.topRight(), r.bottomRight(), r.bottomLeft(),
               QPointF(c.x(), r.top()), QPointF(r.right(), c.y()),
               QPointF(c.x(), r.bottom()), QPointF(r.left(), c.y())]
        a = self._angle()
        if a:
            t = math.radians(a)
            pts = [QPointF(c.x() + (p.x() - c.x()) * math.cos(t)
                           - (p.y() - c.y()) * math.sin(t),
                           c.y() + (p.x() - c.x()) * math.sin(t)
                           + (p.y() - c.y()) * math.cos(t)) for p in pts]
        return pts + [c]

    def _on_rot_handle(self, pos: QPointF) -> bool:
        pos = self._unrot(pos)
        c = self._rot_handle()
        return c is not None and (pos - c).manhattanLength() <= 14

    def _aspect_locked(self) -> bool:
        return False

    # Only boxes LaTeX can flow (text, pictures, tables) have a padlock;
    # shapes, lines and videos are always drawn where they are.
    LOCKABLE = True

    def _is_locked(self) -> bool:
        return self.LOCKABLE and bool(getattr(self.obj, "locked", True))

    def _apply_lock(self) -> None:
        """A locked box is beamer-controlled: it can be selected (to edit or
        unlock) but not dragged or resized."""
        self.setFlag(QGraphicsItem.ItemIsMovable, not self._is_locked())

    def _lock_rect(self) -> QRectF:
        """The old padlock toggle: gone — the slide decides (LaTeX layout
        on / off) and a box's role says what it is."""
        if True:
            return QRectF()
        s = 18.0
        r = self._rect
        return QRectF(r.right() - s - 5, r.top() + 5, s, s)

    # -- geometry --------------------------------------------------
    def boundingRect(self) -> QRectF:
        m = HANDLE + 1
        top = ROT_OFF + m if self.ROTATABLE else m
        if self._angle():
            # Turned: the frame and rotate handle swing round the centre.
            c = self._rect.center()
            rad = math.hypot(self._rect.width(), self._rect.height()) / 2 \
                + ROT_OFF + m
            return QRectF(c.x() - rad, c.y() - rad, 2 * rad, 2 * rad)
        return self._rect.adjusted(-m, -top, m, m)

    def _handle_rects(self) -> dict[int, QRectF]:
        r = self._rect
        cx, cy = r.center().x(), r.center().y()
        pts = {
            TL: (r.left(), r.top()), T: (cx, r.top()), TR: (r.right(), r.top()),
            R: (r.right(), cy), BR: (r.right(), r.bottom()),
            B: (cx, r.bottom()), BL: (r.left(), r.bottom()), L: (r.left(), cy),
        }
        return {h: QRectF(x - HANDLE, y - HANDLE, 2 * HANDLE, 2 * HANDLE)
                for h, (x, y) in pts.items()}

    def _handle_at(self, pos: QPointF) -> int | None:
        # Locked boxes can still be *resized* (e.g. to size a picture or set
        # a column's width) — they just can't be dragged to a new position.
        pos = self._unrot(pos)
        for h, rect in self._handle_rects().items():
            if rect.contains(pos):
                return h
        return None

    # -- mouse -----------------------------------------------------
    def hoverEnterEvent(self, event):
        self._hover = True
        self.update()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self._hover = False
        self.update()
        super().hoverLeaveEvent(event)

    def hoverMoveEvent(self, event):
        if self._lock_rect().contains(event.pos()):
            self.setCursor(Qt.PointingHandCursor)
            self.setToolTip(self.lock_tip_html())
            super().hoverMoveEvent(event)
            return
        self.setToolTip("")
        if self._on_rot_handle(event.pos()):
            self.setCursor(rotate_cursor())
            self.setToolTip("Drag to turn (Shift: 15° steps)")
            super().hoverMoveEvent(event)
            return
        h = self._handle_at(event.pos()) if self.isSelected() else None
        cursors = {
            TL: Qt.SizeFDiagCursor, BR: Qt.SizeFDiagCursor,
            TR: Qt.SizeBDiagCursor, BL: Qt.SizeBDiagCursor,
            T: Qt.SizeVerCursor, B: Qt.SizeVerCursor,
            L: Qt.SizeHorCursor, R: Qt.SizeHorCursor,
        }
        default = Qt.ArrowCursor if self._is_locked() else Qt.SizeAllCursor
        self.setCursor(cursors.get(h, default))
        super().hoverMoveEvent(event)

    def _lock_lines(self) -> tuple[str, list[str]]:
        """The padlock's help: a title and a few short lines."""
        free_only = type(self.obj).__name__ in ("SlideLine", "SlideShape",
                                                "SlideVideo")
        if free_only:
            if self._is_locked():
                return ("Locked", [
                    "It stays put: it can't be dragged by accident.",
                    "Click the padlock to unlock it."])
            return ("Unlocked", [
                "Drag it anywhere on the slide.",
                "Click the padlock to lock it in place."])
        if self._is_locked():
            return ("Locked to LaTeX", [
                "Beamer places this box in the slide's normal flow,",
                "one box after the other, as ordinary LaTeX text.",
                "It can't be dragged, but it can still be resized.",
                "Click the padlock to place it freely."])
        return ("Placed freely", [
            "The box stays exactly where you put it,",
            "at the same spot in the PDF.",
            "Click the padlock to let LaTeX place it",
            "in the slide's flow instead."])

    def lock_tip(self) -> str:
        """What the padlock means, as plain text (the status bar)."""
        title, lines = self._lock_lines()
        return f"{title}: " + " ".join(lines)

    def lock_tip_html(self) -> str:
        """The padlock's tooltip: a bold title over short lines."""
        from html import escape
        title, lines = self._lock_lines()
        colour = "#C43E1C" if self._is_locked() else "#2E7D32"
        body = "<br>".join(escape(x) for x in lines)
        return (f"<div style='padding:2px'><b style='color:{colour};"
                f"font-size:110%'>&#128274; {escape(title)}</b>"
                f"<br>{body}</div>") if self._is_locked() else (
                f"<div style='padding:2px'><b style='color:{colour};"
                f"font-size:110%'>&#128275; {escape(title)}</b>"
                f"<br>{body}</div>")

    def toggle_lock(self) -> None:
        self.obj.locked = not self._is_locked()
        self._apply_lock()
        self.update()
        self.lockToggled.emit()

    def mousePressEvent(self, event):
        # The lock badge is always visible, so it's always clickable — it's
        # the only control on a locked box.
        if self._lock_rect().contains(event.pos()):
            self.toggle_lock()
            event.accept()
            return
        if self._on_rot_handle(event.pos()):
            self._rotating = True
            event.accept()
            return
        h = self._handle_at(event.pos()) if self.isSelected() else None
        if h is not None:
            self._resize_handle = h
            self._press_scene = event.scenePos()
            self._start_rect = QRectF(self._rect)
            self._start_pos = self.pos()
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._rotating:
            c = self.mapToScene(self._rect.center())
            v = event.scenePos() - c
            if v.manhattanLength() > 1:
                ang = math.degrees(math.atan2(v.x(), -v.y()))
                self.obj.rotation = snap_angle(
                    ang, bool(event.modifiers() & Qt.ShiftModifier))
                self.update()
            return
        if self._resize_handle is None:
            super().mouseMoveEvent(event)
            return
        sp = event.scenePos()
        sc = self.scene()
        if hasattr(sc, "snap_point"):
            sp = sc.snap_point(sp, exclude=self)
        d = sp - self._press_scene
        if self._angle():
            t = math.radians(-self._angle())
            d = QPointF(d.x() * math.cos(t) - d.y() * math.sin(t),
                        d.x() * math.sin(t) + d.y() * math.cos(t))
        x, y = self._start_pos.x(), self._start_pos.y()
        w, h = self._start_rect.width(), self._start_rect.height()
        hd = self._resize_handle
        if hd in _LEFT:
            x += d.x(); w -= d.x()
        if hd in _RIGHT:
            w += d.x()
        if hd in _TOP:
            y += d.y(); h -= d.y()
        if hd in _BOTTOM:
            h += d.y()
        if w < MIN_PX:
            if hd in _LEFT:
                x = self._start_pos.x() + self._start_rect.width() - MIN_PX
            w = MIN_PX
        if h < MIN_PX:
            if hd in _TOP:
                y = self._start_pos.y() + self._start_rect.height() - MIN_PX
            h = MIN_PX
        # Locked aspect (e.g. pictures): corner drags keep the box ratio.
        keep = self._aspect_locked() or bool(
            event.modifiers() & Qt.ShiftModifier)
        if keep and hd in (TL, TR, BL, BR) \
                and self._start_rect.height() > 0:
            ratio = self._start_rect.width() / self._start_rect.height()
            h = max(MIN_PX, w / ratio)
            if hd in _TOP:
                y = self._start_pos.y() + self._start_rect.height() - h
        if self._angle():
            x, y = self._turned_anchor(hd, x, y, w, h)
        elif hasattr(sc, "smart_rect") and not keep:
            edges = ([*("l" if hd in _LEFT else "r" if hd in _RIGHT else "")]
                     + [*("t" if hd in _TOP else "b" if hd in _BOTTOM else "")])
            r = sc.smart_rect(QRectF(x, y, w, h), exclude=self, move=False,
                              edges=tuple(edges))
            if r.width() >= MIN_PX and r.height() >= MIN_PX:
                x, y, w, h = r.x(), r.y(), r.width(), r.height()
        self.prepareGeometryChange()
        self._rect = QRectF(0, 0, w, h)
        self.setPos(x, y)
        self.update()
        self._write_geometry()
        self.geometryChanged.emit()

    def mouseReleaseEvent(self, event):
        if self._rotating:
            self._rotating = False
            self.geometryChanged.emit()
            event.accept()
            return
        sc = self.scene()
        if hasattr(sc, "clear_guides"):
            sc.clear_guides()
        if sc is not None:
            sc._multi_start = None
        self._resize_handle = None
        self._write_geometry()
        self.geometryChanged.emit()
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        # PowerPoint-style: double-click edits the object in place.
        self.doubleClicked.emit()
        event.accept()

    def scene_rect(self) -> QRectF:
        """The box's rectangle in scene coordinates (for placing an
        in-place editor over it)."""
        return QRectF(self.pos().x(), self.pos().y(),
                      self._rect.width(), self._rect.height())

    def key_points(self):
        """Snap targets in scene coords — the four corners and the centre."""
        r = self._rect
        return [self.mapToScene(r.topLeft()), self.mapToScene(r.topRight()),
                self.mapToScene(r.bottomLeft()), self.mapToScene(r.bottomRight()),
                self.mapToScene(r.center())]

    def _content(self):
        """Content area in scene px: (width, height, origin_x, origin_y)."""
        g = self._gap
        return ((1 - 2 * g) * self._pw, (1 - 2 * g) * self._ph,
                g * self._pw, g * self._ph)

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemPositionHasChanged and self.scene() \
                and getattr(self.obj, "group", 0):
            self.scene().update()
        if change == QGraphicsItem.ItemPositionChange and self.scene():
            sc = self.scene()
            pos = value
            # Snap the top-left to the grid / other objects when enabled.
            if hasattr(sc, "snap_point"):
                pos = sc.snap_point(QPointF(value), exclude=self)
            if (hasattr(sc, "smart_rect") and sc.mouseGrabberItem() is self
                    and len(sc.selectedItems()) <= 1):
                pos = sc.smart_rect(QRectF(pos, self._rect.size()),
                                    exclude=self,
                                    points=[pos + p for p in
                                            self.snap_local()]).topLeft()
            elif (hasattr(sc, "smart_rect") and len(sc.selectedItems()) > 1
                    and sc.mouseGrabberItem() in sc.selectedItems()):
                pos = sc.snap_selection(self, QPointF(value))
            # Allow parking a box on the grey pasteboard around the slide (it
            # just won't render in the PDF) — clamp only to the scene rect so
            # it can't be dragged out of reach entirely.
            # Shift: straight across or straight down, as PowerPoint.
            start = getattr(sc, "_press_pos", {}).get(self)
            if start is not None and shift_held():
                if abs(pos.x() - start.x()) >= abs(pos.y() - start.y()):
                    pos = QPointF(pos.x(), start.y())
                else:
                    pos = QPointF(start.x(), pos.y())
            sr = sc.sceneRect()
            nx = min(max(sr.left(), pos.x()), sr.right() - self._rect.width())
            ny = min(max(sr.top(), pos.y()), sr.bottom() - self._rect.height())
            return QPointF(nx, ny)
        if change == QGraphicsItem.ItemPositionHasChanged:
            self._write_geometry()
            self.geometryChanged.emit()
        return super().itemChange(change, value)

    def _write_geometry(self) -> None:
        cw, ch, ox, oy = self._content()
        self.obj.x = round((self.pos().x() - ox) / cw, 4)
        self.obj.y = round((self.pos().y() - oy) / ch, 4)
        self.obj.w = round(self._rect.width() / cw, 4)
        self.obj.h = round(self._rect.height() / ch, 4)

    def sync_from_model(self) -> None:
        """Re-read geometry from the model (after spinbox edits)."""
        cw, ch, ox, oy = self._content()
        self.prepareGeometryChange()
        self._rect = QRectF(0, 0, max(MIN_PX, self.obj.w * cw),
                            max(MIN_PX, self.obj.h * ch))
        self.setPos(ox + self.obj.x * cw, oy + self.obj.y * ch)
        self.update()

    # -- painting helpers -----------------------------------------
    def _shows_empty_frame(self) -> bool:
        from .model import SlideText
        o = self.obj
        return isinstance(o, SlideText) and not (o.text or "").strip() \
            and not getattr(self, "_editing", False)

    def _paint_selection(self, painter):
        if not self.isSelected():
            # An unselected box shows no chrome at all — the slide reads like
            # the PDF. Hovering reveals a faint hairline + lock badge so empty
            # boxes are still discoverable and the lock stays clickable.
            # As PowerPoint: a box with something in it shows no frame
            # until clicked; only an EMPTY text box shows its outline (so it
            # can be found and typed into).
            if self._shows_empty_frame():
                pen = QPen(QColor(0, 0, 0, 70), 1, Qt.DashLine)
                pen.setCosmetic(True)
                painter.save()
                if self._angle():          # turned with the object
                    c = self._rect.center()
                    painter.translate(c)
                    painter.rotate(self._angle())
                    painter.translate(-c)
                painter.setPen(pen)
                painter.setBrush(Qt.NoBrush)
                painter.drawRect(self._rect)
                painter.restore()
            return
        # PowerPoint's selection: a thin grey frame, round white handles,
        # turned with the object.
        a = self._angle()
        if a:
            painter.save()
            c = self._rect.center()
            painter.translate(c)
            painter.rotate(a)
            painter.translate(-c)
        pen = QPen(QColor(SEL_FRAME), 1)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(self._rect)
        # Resize handles are shown even when locked (resize is allowed; only
        # moving is blocked), so a locked picture's size can be set.
        for rect in self._handle_rects().values():
            paint_handle(painter, rect.center())
        c = self._rot_handle()
        if c is not None:
            self._paint_rot_handle(painter, c)
        if a:
            painter.restore()
        self._paint_lock(painter)

    def _paint_rot_handle(self, painter, c: QPointF) -> None:
        """PowerPoint's rotate handle: a stem up from the box's top and a
        big round handle with a circular arrow in it."""
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        stem = QPen(QColor(SEL_FRAME), 1)
        stem.setCosmetic(True)
        painter.setPen(stem)
        painter.drawLine(QPointF(c.x(), self._rect.top()),
                         QPointF(c.x(), c.y() + 9))
        painter.setPen(QPen(QColor("#8A8A8A"), 1))
        painter.setBrush(QColor("white"))
        painter.drawEllipse(c, 9.0, 9.0)
        _draw_turn_arrow(painter, c, 5.0, QColor("#2B579A"), 1.8)
        painter.restore()

    def _paint_decoration(self, painter, border_only=False):
        """Box fill + border rectangle (sharp/rounded) with optional dash
        style, fill opacity and drop shadow. No-op unless a fill or border
        colour is set."""
        o = self.obj
        fill = "" if border_only else getattr(o, "fill", "")
        bc = getattr(o, "border_color", "")
        bw = getattr(o, "border_width", 1.0)
        rounded = getattr(o, "corner", "sharp") == "rounded"
        rad = getattr(o, "corner_radius", 4.0) * self._font_scale * 0.5
        if not fill and not bc:
            return
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)

        def _draw():
            if rounded:
                painter.drawRoundedRect(self._rect, rad, rad)
            else:
                painter.drawRect(self._rect)

        if getattr(o, "shadow", False):
            painter.save()
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(0, 0, 0, 55))
            painter.translate(3, 3)
            _draw()
            painter.restore()
        if fill:
            painter.setBrush(fill_brush(o, self._rect,
                                        getattr(o, "fill_opacity", 1.0)))
        else:
            painter.setBrush(Qt.NoBrush)
        if bc and bw > 0:
            pen = QPen(QColor(bc), max(1.0, bw * 1.5))
            pen.setStyle(_PEN_STYLE.get(getattr(o, "border_style", "solid"),
                                        Qt.SolidLine))
            painter.setPen(pen)
        else:
            painter.setPen(Qt.NoPen)
        _draw()
        painter.restore()

    def _paint_lock(self, painter):
        """A small, quiet padlock badge: a white disc with a grey line
        padlock — closed and orange when locked to LaTeX, open when placed
        freely. Click it to toggle."""
        if True:          # no padlock any more (see _lock_rect)
            return
        r = self._lock_rect()
        locked = self._is_locked()
        ink = QColor(196, 62, 28) if locked else QColor(110, 110, 110)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 30))
        painter.drawEllipse(r.translated(0, 0.8))
        painter.setBrush(QColor(255, 255, 255))
        rim = QPen(QColor(0, 0, 0, 70), 1)
        rim.setCosmetic(True)
        painter.setPen(rim)
        painter.drawEllipse(r)
        bw, bh = r.width() * 0.44, r.height() * 0.30
        body = QRectF(r.center().x() - bw / 2,
                      r.center().y() - bh / 2 + r.height() * 0.10, bw, bh)
        painter.setPen(Qt.NoPen)
        painter.setBrush(ink)
        painter.drawRoundedRect(body, 1.2, 1.2)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(ink, 1.4, Qt.SolidLine, Qt.RoundCap))
        sw = bw * 0.70
        sx = r.center().x() - sw / 2
        arc = QRectF(sx, body.top() - sw * 0.62, sw, sw)
        if locked:
            painter.drawArc(arc, 0, 180 * 16)
            painter.drawLine(QPointF(arc.left(), arc.center().y()),
                             QPointF(arc.left(), body.top()))
            painter.drawLine(QPointF(arc.right(), arc.center().y()),
                             QPointF(arc.right(), body.top()))
        else:
            painter.drawArc(arc.translated(sw * 0.55, -1), 0, 180 * 16)
            painter.drawLine(QPointF(arc.right() + sw * 0.55,
                                     arc.center().y() - 1),
                             QPointF(arc.right() + sw * 0.55,
                                     arc.center().y() + 1.5))
        painter.restore()


class TextBoxItem(BoxItem):
    # Where TeX put this box's text in the compiled PDF (text_check) — None
    # until a PDF of the slides exactly as they are has been read.
    _pdf_check = None
    _pdf_overflow = False

    def set_pdf_check(self, check, overflow: bool = False) -> None:
        if check is self._pdf_check and overflow == self._pdf_overflow:
            return
        self._pdf_check = check
        self._pdf_overflow = bool(overflow and check is not None)
        self.update()

    def boundingRect(self):
        # Allow text taller than the box (e.g. a big heading in a short box)
        # to render without being clipped or leaving paint artifacts — it
        # flows downward from the top, just like the textblock in the PDF.
        r = super().boundingRect()
        return QRectF(r.x(), r.y(), r.width(), r.height() * 2 + 40)

    def paint(self, painter, option, widget=None):
        obj: SlideText = self.obj
        # While this box is being edited, the floating editor shows its
        # content — don't also paint the box's own (overflowing) text, or it
        # appears doubled outside the box. Keep the selection chrome so the
        # handles still frame it.
        if getattr(self, "_editing", False):
            # The transparent in-place editor draws the text; keep the
            # box's fill / frame / block header under it so editing looks
            # exactly like the finished slide.
            self._paint_decoration(painter)
            if getattr(obj, "block", ""):
                self._paint_block(painter)
            self._paint_selection(painter)
            return
        self._paint_decoration(painter)

        # A pure math box ($…$, \[…\]) is rendered as real maths, like the
        # equation editor's preview, rather than shown as raw LaTeX.
        if self._paint_math_box(painter):
            self._paint_selection(painter)
            return

        # A beamer block: coloured title bar + tinted body, text sits below.
        body_top = self._rect.y()
        if getattr(obj, "block", ""):
            body_top = self._paint_block(painter)

        doc = QTextDocument()
        font_px, bullets = style_box_document(doc, obj, obj.text,
                                              self._font_scale)
        self._underline_misspelled(doc)
        inner = self._text_rect(body_top)
        tdir = getattr(obj, "text_dir", "horz")
        if tdir in ("rot90", "rot270") and not getattr(obj, "block", ""):
            self._paint_rotated(painter, doc, inner, tdir, font_px, bullets)
            self._paint_selection(painter)
            return
        cols = max(1, int(getattr(obj, "columns", 1) or 1))
        if cols > 1:
            self._paint_columns(painter, doc, inner, cols, font_px)
            self._paint_selection(painter)
            return
        self._wrap_like_tex(doc, inner.width(), font_px)
        shift = _first_baseline_shift(doc)
        valign = getattr(obj, "valign", "top")
        if valign in ("middle", "bottom") and not getattr(obj, "block", ""):
            spare = inner.height() - doc.size().height()
            if spare > 0:
                shift += spare / 2 if valign == "middle" else spare
        shift += self._pdf_baseline_fix(doc, inner, shift, font_px)

        # The slack _wrap_like_tex added must not move centred or
        # right-aligned lines off their place.
        slack = doc.textWidth() - inner.width()
        dx = {"center": -slack / 2, "right": -slack}.get(obj.align, 0.0)
        painter.save()
        painter.translate(inner.topLeft() + QPointF(dx, shift))
        # Clip generously below so glyphs/descenders and overflow aren't cut.
        painter.setClipRect(QRectF(-4 * font_px, -2,
                                   inner.width() + 8 * font_px,
                                   max(inner.height(), doc.size().height()) + 6))
        doc.drawContents(painter)
        _draw_bullets(painter, bullets, obj.font_pt, font_px)
        painter.restore()
        self._paint_pdf_flags(painter, doc)
        self._paint_selection(painter)

    def _wrap_like_tex(self, doc, width: float,
                       font_px: float = 0.0) -> None:
        """Wrap as TeX does. TeX may shrink the spaces of a line (up to a
        third of each) to keep a word on it, which Qt cannot; so a line
        that just fits in the PDF wrapped on the canvas (and TeX's line
        breaking can push a word down that Qt keeps). So once the compiled
        PDF is read, widen or narrow the wrap width just enough to make
        the same number of lines as TeX."""
        doc.setTextWidth(width)
        c = self._pdf_check
        if c is None or not c.count:
            # No PDF to compare with yet (or Visual only): allow what TeX
            # allows — each space of a line shrinking by up to 1/9 em —
            # so a line that just fits in the PDF is not wrapped here.
            n = self.canvas_line_count(doc)
            spaces = doc.toPlainText().count(" ")
            if n > 1 and spaces and font_px > 0:
                give = min(spaces * font_px / 9.0, width * 0.04)
                doc.setTextWidth(width + give)
                if self.canvas_line_count(doc) >= n:
                    doc.setTextWidth(width)
            return
        n = self.canvas_line_count(doc)
        step = width * 0.01
        k = 0
        while n > c.count and k < 8:          # TeX squeezed a word in
            k += 1
            doc.setTextWidth(width + step * k)
            n = self.canvas_line_count(doc)
        while n < c.count and k > -4:         # TeX pushed a word down
            k -= 1
            doc.setTextWidth(width + step * k)
            n = self.canvas_line_count(doc)
        if n != c.count:
            doc.setTextWidth(width)

    def _paint_math_box(self, painter) -> bool:
        """A box that is one equation ($…$, \\[…\\]) or one \\ce{…}
        reaction: drawn with kTeX's maths engine (Latin Modern Math, as
        the PDF) at the box's own font size and colour, placed as TeX
        places it — not a black picture stretched to the box."""
        obj = self.obj
        t = (obj.text or "").strip()
        from . import chemistry
        body = chemistry.unwrap_ce(t)
        display = t.startswith("\\[")
        if body is not None:
            latex = _ce_sans(chemistry.ce_to_mathtext(body))
        else:
            latex = _math_only(t)
            if latex is None:
                return False
            body = chemistry.unwrap_ce(latex)
            if body is not None:
                latex = _ce_sans(chemistry.ce_to_mathtext(body))
        try:
            from . import mathbox, mathlayout
            px = obj.font_pt * self._font_scale
            img = mathlayout.render_image(
                mathbox.parse_latex(latex), px, display, dpr=2.0, pad=0.0,
                ink=QColor(text_color(obj.color)), sans=True)
        except Exception:
            return False
        if img.isNull():
            return False
        w = img.width() / img.devicePixelRatio()
        h = img.height() / img.devicePixelRatio()
        r = self._text_rect()
        if display or getattr(obj, "align", "left") == "center":
            x = r.x() + (r.width() - w) / 2
        elif getattr(obj, "align", "left") == "right":
            x = r.right() - w
        else:
            x = r.x()
        y = r.y()
        painter.drawImage(QRectF(x, y, w, h), img)
        return True

    def _pdf_baseline_fix(self, doc, inner, shift, font_px) -> float:
        """How far to move the text so its first baseline sits exactly
        where TeX put it in the PDF (small drifts only: a big gap means the
        PDF line is not this box's)."""
        c = self._pdf_check
        if c is None or c.first_base is None or self.scene() is None:
            return 0.0
        block = doc.begin()
        layout = block.layout() if block.isValid() else None
        if layout is None or layout.lineCount() == 0:
            return 0.0
        line = layout.lineAt(0)
        canvas_base = (self.pos().y() + inner.top() + shift
                       + layout.position().y() + line.y() + line.ascent())
        pdf_base = c.first_base * self.scene().page_h
        dy = pdf_base - canvas_base
        return dy if abs(dy) <= 0.8 * font_px else 0.0

    def canvas_line_count(self, doc) -> int:
        doc.documentLayout().documentSize()     # lay out before counting
        n, block = 0, doc.begin()
        while block.isValid():
            lay = block.layout()
            if lay is not None and block.text().strip():
                n += lay.lineCount()
            block = block.next()
        return n

    def _paint_pdf_flags(self, painter, doc) -> None:
        """Mark what the PDF shows differently: text running out of the
        box (red dashed bottom edge) or wrapping into a different number of
        lines (orange dashed outline). The tooltip says which."""
        c = self._pdf_check
        if c is None:
            if self.toolTip().startswith("In the PDF"):
                self.setToolTip("")
            return
        tips = []
        r = self._rect
        if self._pdf_overflow:
            pen = QPen(QColor("#D13438"), 1.5, Qt.DashLine)
            painter.setPen(pen)
            painter.drawLine(r.bottomLeft(), r.bottomRight())
            tips.append("the text runs out of the bottom of this box — "
                        "make the box taller or the text smaller")
        n = self.canvas_line_count(doc)
        if n and c.count != n and not getattr(self.obj, "block", ""):
            painter.setPen(QPen(QColor("#E3A21A"), 1.0, Qt.DashLine))
            painter.setBrush(Qt.NoBrush)
            painter.drawRect(r)
            tips.append(f"it wraps into {c.count} lines, not {n} — "
                        "the PDF is what prints")
        old = self.toolTip()
        if not old or old.startswith("In the PDF"):
            new = ("In the PDF, " + "; ".join(tips)) if tips else ""
            if new != old:
                self.setToolTip(new)

    def _paint_rotated(self, painter, doc, inner, tdir, font_px, bullets):
        """Text Direction: the text runs up (90) or down (270) the box."""
        doc.setTextWidth(inner.height())
        shift = _first_baseline_shift(doc)
        painter.save()
        if tdir == "rot90":
            painter.translate(inner.left(), inner.bottom())
            painter.rotate(-90)
        else:
            painter.translate(inner.right(), inner.top())
            painter.rotate(90)
        painter.translate(0, shift)
        doc.drawContents(painter)
        _draw_bullets(painter, bullets, self.obj.font_pt, font_px)
        painter.restore()

    def _paint_columns(self, painter, doc, inner, cols, font_px):
        """Columns: the text flows down one column into the next, balanced
        as multicols does, drawn by clipping the laid-out text."""
        gap = 10 * self._font_scale            # multicols' \columnsep
        cw = max(10.0, (inner.width() - gap * (cols - 1)) / cols)
        doc.setTextWidth(cw)
        shift = _first_baseline_shift(doc)
        total = doc.size().height()
        lead = max(1.0, round(self.obj.font_pt * 1.2) * self._font_scale)
        per = max(lead, -(-total // cols))
        per = lead * (-(-per // lead))           # whole lines per column
        for k in range(cols):
            painter.save()
            painter.translate(inner.left() + k * (cw + gap),
                              inner.top() + shift - k * per)
            painter.setClipRect(QRectF(-font_px, k * per - shift, cw + font_px,
                                       per + 2))
            doc.drawContents(painter)
            painter.restore()

    def _block_header_h(self) -> float:
        return max(16.0, self.obj.font_pt * self._font_scale * 0.85)

    def _text_rect(self, body_top: float | None = None) -> QRectF:
        """Where the text lays out: flush with the box as textpos puts it,
        inset only for a framed box (tikz "inner sep=3pt") or a block."""
        obj = self.obj
        if body_top is None:
            body_top = self._rect.y()
            if getattr(obj, "block", ""):
                body_top += self._block_header_h()
        from .serializer import _has_frame
        pad = 3 * self._font_scale if _has_frame(obj) else 0.0
        if getattr(obj, "block", ""):
            pad = max(pad, 4.0)
        return QRectF(self._rect.x() + pad, body_top + pad,
                      self._rect.width() - 2 * pad,
                      self._rect.bottom() - body_top - 2 * pad)

    def text_scene_rect(self) -> QRectF:
        """_text_rect in scene coordinates (for the in-place editor)."""
        return self.mapRectToScene(self._text_rect())

    _BLOCK_COLORS = {"block": QColor("#3b5ba9"),
                     "alertblock": QColor("#b03a3a"),
                     "exampleblock": QColor("#2e7d4f"),
                     "theorem": QColor("#3b5ba9"),
                     "definition": QColor("#3b5ba9"),
                     "corollary": QColor("#3b5ba9"),
                     "lemma": QColor("#3b5ba9"),
                     "example": QColor("#2e7d4f"),
                     "proof": QColor("#6b7280"),
                     "fact": QColor("#3b5ba9")}
    # Environments whose title beamer prints as "Name." even without a title.
    _THEOREM_LABELS = {"theorem": "Theorem", "definition": "Definition",
                       "corollary": "Corollary", "lemma": "Lemma",
                       "example": "Example", "proof": "Proof",
                       "fact": "Fact"}

    def _paint_block(self, painter) -> float:
        """Draw the block's coloured title bar + tinted body; return the
        y where the body text should start."""
        obj = self.obj
        from .model import callout_kind, callout_color, callout_title
        if callout_kind(obj):
            return self._paint_callout(painter, QColor(callout_color(obj)),
                                       callout_title(obj))
        c = self._BLOCK_COLORS.get(obj.block, self._BLOCK_COLORS["block"])
        # Theorem-like environments always show a label (e.g. "Theorem"),
        # with the optional title in parentheses.
        if obj.block in self._THEOREM_LABELS:
            label = self._THEOREM_LABELS[obj.block]
            title = f"{label} ({obj.block_title})" if obj.block_title else label
        else:
            title = obj.block_title or ""
        bh = self._block_header_h()
        hdr = QRectF(self._rect.x(), self._rect.y(), self._rect.width(), bh)
        body = QRectF(self._rect.x(), hdr.bottom(), self._rect.width(),
                      max(0.0, self._rect.bottom() - hdr.bottom()))
        painter.save()
        painter.fillRect(body, QColor(c.red(), c.green(), c.blue(), 28))
        painter.fillRect(hdr, c)
        painter.setPen(QColor("#ffffff"))
        f = canvas_font(max(8, int(bh * 0.6)))
        f.setBold(True); painter.setFont(f)
        painter.drawText(hdr.adjusted(6, 0, -6, 0),
                         int(Qt.AlignVCenter | Qt.AlignLeft), title)
        painter.restore()
        return hdr.bottom()

    def _paint_callout(self, painter, c: QColor, title: str) -> float:
        """kTeX's Box: a rounded frame in its colour, a coloured title bar
        and a 7 % tint inside (the tcolorbox the serializer writes)."""
        bh = self._block_header_h()
        r = self._rect
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        tint = QColor(c); tint.setAlpha(255)
        body = QColor(int(255 - 0.07 * (255 - c.red())),
                      int(255 - 0.07 * (255 - c.green())),
                      int(255 - 0.07 * (255 - c.blue())))
        path = QPainterPath(); path.addRoundedRect(r, 3, 3)
        painter.fillPath(path, body)
        painter.save()
        painter.setClipPath(path)
        painter.fillRect(QRectF(r.x(), r.y(), r.width(), bh), c)
        painter.restore()
        painter.setPen(QPen(c, 1.2)); painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)
        painter.setPen(QColor("#ffffff"))
        f = canvas_font(max(8, int(bh * 0.6)))
        f.setBold(True); painter.setFont(f)
        painter.drawText(QRectF(r.x() + 6, r.y(), r.width() - 12, bh),
                         int(Qt.AlignVCenter | Qt.AlignLeft), title)
        painter.restore()
        return r.y() + bh

    def _underline_misspelled(self, doc):
        from . import spellcheck
        if getattr(self.scene(), "thumbnail", False):
            return                  # previews don't show spelling marks
        if not (spellcheck.enabled() and spellcheck.available()):
            return
        spans = spellcheck.misspelled_spans(doc.toPlainText())
        if not spans:
            return
        fmt = QTextCharFormat()
        fmt.setUnderlineStyle(QTextCharFormat.SpellCheckUnderline)
        fmt.setUnderlineColor(QColor(220, 40, 40))
        cur = QTextCursor(doc)
        for start, end in spans:
            cur.setPosition(start)
            cur.setPosition(end, QTextCursor.KeepAnchor)
            cur.mergeCharFormat(fmt)


def _mtime(path: str) -> float:
    import os
    try:
        return os.path.getmtime(path) if path else 0.0
    except OSError:
        return 0.0


def load_picture(path: str, pdf_width: int = 1600) -> QPixmap | None:
    """A picture box's image: any Qt-readable image, or the first page of
    a PDF (drawings and chemical structures are vector PDFs, so the slide
    stays sharp) rendered with PyMuPDF."""
    if not path:
        return None
    if path.lower().endswith(".pdf"):
        try:
            import pymupdf
            from PySide6.QtGui import QImage
            with pymupdf.open(path) as doc:
                page = doc[0]
                z = pdf_width / max(1.0, page.rect.width)
                pix = page.get_pixmap(matrix=pymupdf.Matrix(z, z), alpha=True)
                img = QImage(pix.samples, pix.width, pix.height, pix.stride,
                             QImage.Format_RGBA8888).copy()
            return QPixmap.fromImage(img)
        except Exception:
            return None
    pm = QPixmap(path)
    return pm if not pm.isNull() else None


class PictureBoxItem(BoxItem):
    ROTATABLE = True
    cropFinished = Signal()

    def __init__(self, obj, page_w, page_h, gap=0.0, font_scale=FONT_SCALE):
        super().__init__(obj, page_w, page_h, gap, font_scale)
        self._pix: QPixmap | None = None
        self._pix_path = None
        # Crop mode (PowerPoint's Crop): None, or what to restore on Escape
        # plus the whole picture's rectangle in scene coordinates.
        self._crop: dict | None = None
        self._crop_handle: int | None = None

    # -- crop, in place ---------------------------------------------
    def in_crop(self) -> bool:
        return self._crop is not None

    def start_crop(self) -> bool:
        """PowerPoint's Crop: the whole picture shows faded round the box,
        black crop handles on its edges; drag them, then Enter or a click
        elsewhere keeps the crop, Escape takes it back."""
        if self._crop is not None or not self.obj.path:
            return False
        o = self.obj
        kw = max(0.05, 1 - o.crop_l - o.crop_r)
        kh = max(0.05, 1 - o.crop_t - o.crop_b)
        fw, fh = self._rect.width() / kw, self._rect.height() / kh
        full = QRectF(self.pos().x() - o.crop_l * fw,
                      self.pos().y() - o.crop_t * fh, fw, fh)
        self.prepareGeometryChange()
        self._crop = {"full": full, "pos": QPointF(self.pos()),
                      "rect": QRectF(self._rect),
                      "crop": (o.crop_l, o.crop_t, o.crop_r, o.crop_b)}
        self.setFlag(QGraphicsItem.ItemIsMovable, False)
        self.setFlag(QGraphicsItem.ItemIsFocusable, True)
        self.setSelected(True)
        self.setFocus()
        self.update()
        return True

    def finish_crop(self, keep: bool = True) -> None:
        if self._crop is None:
            return
        c = self._crop
        self.prepareGeometryChange()
        if not keep:
            o = self.obj
            o.crop_l, o.crop_t, o.crop_r, o.crop_b = c["crop"]
            self._rect = QRectF(c["rect"])
            self.setPos(c["pos"])
        self._crop = None
        self._crop_handle = None
        self._apply_lock()
        self._write_geometry()
        self.update()
        self.geometryChanged.emit()
        self.cropFinished.emit()

    def _crop_drag(self, sp: QPointF) -> None:
        """Move the dragged crop edge(s) to *sp*, inside the picture."""
        full: QRectF = self._crop["full"]
        hd = self._crop_handle
        x0, y0 = self.pos().x(), self.pos().y()
        x1, y1 = x0 + self._rect.width(), y0 + self._rect.height()
        if hd in _LEFT:
            x0 = max(full.left(), min(sp.x(), x1 - MIN_PX))
        if hd in _RIGHT:
            x1 = min(full.right(), max(sp.x(), x0 + MIN_PX))
        if hd in _TOP:
            y0 = max(full.top(), min(sp.y(), y1 - MIN_PX))
        if hd in _BOTTOM:
            y1 = min(full.bottom(), max(sp.y(), y0 + MIN_PX))
        o = self.obj
        o.crop_l = round((x0 - full.left()) / full.width(), 4)
        o.crop_r = round((full.right() - x1) / full.width(), 4)
        o.crop_t = round((y0 - full.top()) / full.height(), 4)
        o.crop_b = round((full.bottom() - y1) / full.height(), 4)
        self.prepareGeometryChange()
        self._rect = QRectF(0, 0, x1 - x0, y1 - y0)
        self.setPos(x0, y0)
        self.update()

    # -- kTeX's 3D molecules and crystals: turn them on the slide --------
    TURN_3D = ("molecule3d", "crystal")
    turned3d = Signal(float, float)       # new theta, phi (degrees)
    _turn = None                          # None, or the drag in progress

    def _element3d(self):
        """(theta, phi) of a kTeX molecule / crystal picture, else None."""
        p = getattr(self.obj, "path", "") or ""
        if not p.endswith(".pdf"):
            return None
        cached = getattr(self, "_e3d_cache", None)
        if cached and cached[0] == p:
            return cached[1]
        got = None
        try:
            from pathlib import Path
            from .ktex_elements import read_sidecar
            sc = read_sidecar(Path(p))
            if sc and sc[0] in self.TURN_3D:
                d = sc[1]
                got = (float(d.get("theta", 60) or 0),
                       float(d.get("phi", 30) or 0))
        except Exception:
            got = None
        self._e3d_cache = (p, got)
        return got

    # -- kTeX's elements: a close button and in-place edits, as kTeX -----
    removeRequested = Signal()            # its "×" clicked
    checkToggled = Signal(int)            # a checklist tick clicked
    checkRetype = Signal(int, QRectF)     # an item's words double-clicked

    def _ktex(self):
        """(kind, data) of a kTeX element picture, else None."""
        p = getattr(self.obj, "path", "") or ""
        if not p.endswith(".pdf"):
            return None
        cached = getattr(self, "_ktex_cache", None)
        if cached and cached[0] == p:
            return cached[1]
        got = hits = None
        try:
            from pathlib import Path
            from .ktex_elements import read_sidecar, checklist_hits
            sc = read_sidecar(Path(p))
            if sc:
                got = (sc[0], sc[1])
                if sc[0] == "checklist":
                    hits = checklist_hits(Path(p), sc[1])
        except Exception:
            got = None
        self._ktex_cache = (p, got)
        self._check_hits = hits or []
        return got

    def _view_scale(self) -> float:
        sc = self.scene()
        views = sc.views() if sc is not None else []
        k = views[0].transform().m11() if views else 1.0
        return k if k > 0 else 1.0

    def _close_rect(self) -> QRectF | None:
        """kTeX's "×" at the element's top-right corner, inside it."""
        if self._ktex() is None or self._crop is not None:
            return None
        s = 20 / self._view_scale()
        r = self._rect
        return QRectF(r.right() - s - 4 / self._view_scale(),
                      r.top() + 4 / self._view_scale(), s, s)

    def _content_rect(self) -> QRectF:
        """Where the element's drawing is painted (keep_aspect, centred)."""
        r = self._rect
        pm = self._pixmap()
        if pm is None or not self.obj.keep_aspect or pm.height() <= 0:
            return QRectF(r)
        ratio = pm.width() / pm.height()
        tw, th = r.width(), r.height()
        if tw / th > ratio:
            tw = th * ratio
        else:
            th = tw / ratio
        return QRectF(r.center().x() - tw / 2, r.center().y() - th / 2,
                      tw, th)

    def _check_at(self, pos, part: str):
        """The checklist item whose tick (*part* "box") or words ("text")
        are under *pos*: (index, rect in item coordinates) or None."""
        info = self._ktex()
        if not info or info[0] != "checklist" or \
                getattr(self.obj, "rotation", 0.0):
            return None
        c = self._content_rect()
        for h in self._check_hits:
            x0, y0, x1, y1 = h[part]
            rr = QRectF(c.x() + x0 * c.width(), c.y() + y0 * c.height(),
                        (x1 - x0) * c.width(), (y1 - y0) * c.height())
            if rr.adjusted(-3, -3, 3, 3).contains(pos):
                return h["i"], rr
        return None

    def _paint_ktex_chrome(self, painter) -> None:
        """kTeX's element chrome: its name tag at the top-left and the "×"
        that removes it, while it is selected or under the mouse."""
        if not (self.isSelected() or getattr(self, "_hover", False)):
            return
        x = self._close_rect()
        if x is None:
            return
        k = self._view_scale()
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        pen = QPen(QColor("#C8C8C8"), 1)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(QColor("white"))
        painter.drawRoundedRect(x, 3 / k, 3 / k)
        pen = QPen(QColor("#555555"), 1.6)
        pen.setCosmetic(True)
        painter.setPen(pen)
        m = x.width() * 0.3
        painter.drawLine(x.topLeft() + QPointF(m, m),
                         x.bottomRight() - QPointF(m, m))
        painter.drawLine(QPointF(x.right() - m, x.top() + m),
                         QPointF(x.left() + m, x.bottom() - m))
        if self.isSelected():
            from .ktex_elements import name as _kname
            try:
                label = _kname(self._ktex()[0])
            except Exception:
                label = self._ktex()[0]
            f = painter.font()
            f.setPixelSize(max(1, round(10 / k)))
            painter.setFont(f)
            w = painter.fontMetrics().horizontalAdvance(label) + 10 / k
            tag = QRectF(self._rect.left() + 6 / k, self._rect.top() - 9 / k,
                         w, 14 / k)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor("#6D93CF"))
            painter.drawRoundedRect(tag, 2 / k, 2 / k)
            painter.setPen(QColor("white"))
            painter.drawText(tag, Qt.AlignCenter, label)
        painter.restore()

    def _turn_handle(self):
        """The 3D turn handle: the centre of a selected molecule."""
        if not self.isSelected() or self._element3d() is None:
            return None
        return self._rect.center()

    def mousePressEvent(self, event):
        if self._crop is None and event.button() == Qt.LeftButton:
            x = self._close_rect()
            if x is not None and (self.isSelected() or self._hover) and \
                    x.contains(event.pos()):
                event.accept()
                self.removeRequested.emit()
                return
            hit = self._check_at(event.pos(), "box")
            if hit is not None:
                event.accept()
                self.checkToggled.emit(hit[0])
                return
        c = self._turn_handle()
        if self._crop is None and c is not None and \
                event.button() == Qt.LeftButton and \
                (event.pos() - c).manhattanLength() <= 16:
            th, ph = self._element3d()
            self._turn = {"start": event.pos(), "theta": th, "phi": ph,
                          "now": (th, ph)}
            self.setCursor(rotate_cursor())
            event.accept()
            return
        if self._crop is None:
            return super().mousePressEvent(event)
        self._crop_handle = self._handle_at(event.pos())
        event.accept()

    def hoverMoveEvent(self, event):
        x = self._close_rect()
        if x is not None and x.contains(event.pos()):
            self.setCursor(Qt.PointingHandCursor)
            info = self._ktex()
            from .ktex_elements import name as _kname
            try:
                nm = _kname(info[0]).lower()
            except Exception:
                nm = "element"
            self.setToolTip(f"Remove the {nm}")
            return
        if self._check_at(event.pos(), "box") is not None:
            self.setCursor(Qt.PointingHandCursor)
            self.setToolTip("Click to tick or untick")
            return
        if self._check_at(event.pos(), "text") is not None:
            self.setToolTip("Double-click to retype this item")
        super().hoverMoveEvent(event)

    def mouseMoveEvent(self, event):
        if self._turn is not None:
            d = event.pos() - self._turn["start"]
            th = max(0.0, min(180.0, self._turn["theta"] + d.y() * 0.5))
            ph = (self._turn["phi"] - d.x() * 0.5) % 360
            self._turn["now"] = (round(th), round(ph))
            self.update()
            event.accept()
            return
        if self._crop is None:
            return super().mouseMoveEvent(event)
        if self._crop_handle is not None:
            self._crop_drag(event.scenePos())
        event.accept()

    def mouseReleaseEvent(self, event):
        if self._turn is not None:
            t, self._turn = self._turn, None
            self.unsetCursor()
            self.update()
            if t["now"] != (t["theta"], t["phi"]):
                self.turned3d.emit(*t["now"])   # redrawn at the new angle
            event.accept()
            return
        if self._crop is None:
            return super().mouseReleaseEvent(event)
        self._crop_handle = None
        event.accept()

    def mouseDoubleClickEvent(self, event):
        if self._crop is not None:          # as PowerPoint: done cropping
            self.finish_crop(True)
            event.accept()
            return
        hit = self._check_at(event.pos(), "text")
        if hit is not None:                 # retype the item in place
            event.accept()
            self.checkRetype.emit(hit[0], self.mapRectToScene(hit[1]))
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        if self._crop is not None and event.key() in (
                Qt.Key_Return, Qt.Key_Enter, Qt.Key_Escape):
            self.finish_crop(event.key() != Qt.Key_Escape)
            event.accept()
            return
        if self.trimming and event.key() in (
                Qt.Key_Return, Qt.Key_Enter, Qt.Key_Escape):
            self.finish_trim()
            event.accept()
            return
        super().keyPressEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemSelectedHasChanged and not value \
                and self._crop is not None:
            self.finish_crop(True)          # a click elsewhere keeps it
        return super().itemChange(change, value)

    def _paint_crop(self, painter) -> None:
        full = self._crop["full"].translated(-self.pos())
        pm = load_picture(self.obj.path)
        painter.save()
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        if pm is not None and not pm.isNull():
            painter.setOpacity(0.35)
            painter.drawPixmap(full, pm, QRectF(pm.rect()))
            painter.setOpacity(1.0)
            sx = pm.width() / full.width()
            sy = pm.height() / full.height()
            src = QRectF((self._rect.left() - full.left()) * sx,
                         (self._rect.top() - full.top()) * sy,
                         self._rect.width() * sx, self._rect.height() * sy)
            painter.drawPixmap(self._rect, pm, src)
        pen = QPen(QColor("#7A7A7A"), 1)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(full)
        painter.drawRect(self._rect)
        # Black crop handles: L-shapes at the corners, bars on the sides.
        r = self._rect
        k = min(14.0, r.width() / 4, r.height() / 4)
        pen = QPen(QColor("black"), 4)
        pen.setCapStyle(Qt.FlatCap)
        pen.setJoinStyle(Qt.MiterJoin)
        painter.setPen(pen)
        from PySide6.QtGui import QPolygonF
        for (cx, cy, dx, dy) in ((r.left(), r.top(), 1, 1),
                                 (r.right(), r.top(), -1, 1),
                                 (r.left(), r.bottom(), 1, -1),
                                 (r.right(), r.bottom(), -1, -1)):
            painter.drawPolyline(QPolygonF([
                QPointF(cx, cy + dy * k), QPointF(cx, cy),
                QPointF(cx + dx * k, cy)]))
        mx, my = r.center().x(), r.center().y()
        painter.drawLine(QPointF(mx - k / 2, r.top()),
                         QPointF(mx + k / 2, r.top()))
        painter.drawLine(QPointF(mx - k / 2, r.bottom()),
                         QPointF(mx + k / 2, r.bottom()))
        painter.drawLine(QPointF(r.left(), my - k / 2),
                         QPointF(r.left(), my + k / 2))
        painter.drawLine(QPointF(r.right(), my - k / 2),
                         QPointF(r.right(), my + k / 2))
        painter.restore()

    def _pixmap(self) -> QPixmap | None:
        # Keyed on the file's mtime too, so a drawing or chemical structure
        # re-saved under the same name shows its new content.
        from . import image_effects
        fx = image_effects.has_effects(self.obj)
        path = image_effects.baked_path(self.obj) if fx else self.obj.path
        key = (path, _mtime(self.obj.path))
        if key != self._pix_path:
            self._pix_path = key
            self._pix = load_picture(path or self.obj.path)
            self._baked = bool(fx and path)
        return self._pix

    def _pad(self):
        from . import image_effects
        return (image_effects.padding(self.obj)
                if getattr(self, "_baked", False) else (0.0, 0.0, 0.0, 0.0))

    def boundingRect(self) -> QRectF:
        # Glow and reflection paint beyond the box.
        r = super().boundingRect()
        pl, pt, pr, pb = self._pad()
        w, h = self._rect.width(), self._rect.height()
        r = r.adjusted(-pl * w, -pt * h, pr * w, pb * h)
        if self._crop is not None:
            m = HANDLE + 2
            r = r.united(self._crop["full"].translated(-self.pos())
                         .adjusted(-m, -m, m, m))
        return r

    def _aspect_locked(self):
        return bool(self.obj.keep_aspect)

    def _source_rect(self, pm: QPixmap) -> QRectF:
        """The kept (un-cropped) region of the source pixmap."""
        o = self.obj
        if getattr(self, "_baked", False):      # crop is baked in
            return QRectF(0, 0, pm.width(), pm.height())
        cl = max(0.0, min(0.9, getattr(o, "crop_l", 0.0)))
        ct = max(0.0, min(0.9, getattr(o, "crop_t", 0.0)))
        cr = max(0.0, min(0.9, getattr(o, "crop_r", 0.0)))
        cb = max(0.0, min(0.9, getattr(o, "crop_b", 0.0)))
        w, h = pm.width(), pm.height()
        return QRectF(cl * w, ct * h,
                      max(1.0, (1 - cl - cr) * w), max(1.0, (1 - ct - cb) * h))

    def paint(self, painter, option, widget=None):
        if self._crop is not None:
            self._paint_crop(painter)
            return
        self._paint_decoration(painter)
        pm = self._pixmap()
        if pm is not None:
            src = self._source_rect(pm)
            pl, pt, pr, pb = self._pad()
            if pl or pt or pr or pb:
                # Measure the aspect on the content, not the padding.
                src = QRectF(0, 0, src.width() / (1 + pl + pr),
                             src.height() / (1 + pt + pb))
            # Target rect inside the box, honouring the *cropped* aspect.
            if self.obj.keep_aspect and src.height() > 0:
                ratio = src.width() / src.height()
                tw, th = self._rect.width(), self._rect.height()
                if tw / th > ratio:
                    tw = th * ratio
                else:
                    th = tw / ratio
            else:
                tw, th = self._rect.width(), self._rect.height()
            cx = self._rect.x() + self._rect.width() / 2
            cy = self._rect.y() + self._rect.height() / 2
            target = QRectF(cx - tw / 2, cy - th / 2, tw, th)
            painter.save()
            painter.setOpacity(max(0.0, min(1.0, self.obj.opacity)))
            angle = getattr(self.obj, "rotation", 0.0)
            if angle:
                painter.translate(cx, cy)
                painter.rotate(angle)
                painter.translate(-cx, -cy)
            fh = getattr(self.obj, "flip_h", False)
            fv = getattr(self.obj, "flip_v", False)
            if fh or fv:
                painter.translate(cx, cy)
                painter.scale(-1 if fh else 1, -1 if fv else 1)
                painter.translate(-cx, -cy)
            painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
            if pl or pt or pr or pb:
                tw, th = target.width(), target.height()
                target = target.adjusted(-pl * tw, -pt * th, pr * tw, pb * th)
                src = QRectF(0, 0, pm.width(), pm.height())
            painter.drawPixmap(target, pm, src)
            painter.restore()
        else:
            # As the PDF prints it: an empty framed box (\\framebox, 0.4 pt)
            # — the hint to add a picture only while it is selected.
            painter.setPen(QPen(QColor(text_color("")),
                                0.4 * self._font_scale))
            painter.setBrush(Qt.NoBrush)
            painter.drawRect(self._rect)
            if self.isSelected():
                painter.setPen(QPen(QColor(150, 150, 150)))
                painter.drawText(self._rect, Qt.AlignCenter,
                                 "Double-click to add a picture")
        self._paint_selection(painter)
        self._paint_turn3d(painter)
        self._paint_ktex_chrome(painter)

    def _paint_turn3d(self, painter) -> None:
        """A selected molecule / crystal: PowerPoint's 3D-model handle in
        its centre (drag it to turn the model), and while turning, a
        trackball and the angles it will be redrawn at."""
        c = self._turn_handle()
        if c is None:
            return
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        if self._turn is not None:
            r = min(self._rect.width(), self._rect.height()) * 0.42
            pen = QPen(QColor("#2B579A"), 1.5, Qt.DashLine)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QColor(43, 87, 154, 25))
            painter.drawEllipse(c, r, r)
            painter.drawEllipse(c, r, r * 0.35)
            th, ph = self._turn["now"]
            txt = f"θ {th:.0f}°   φ {ph:.0f}°"
            f = painter.font()
            f.setPixelSize(13)
            f.setBold(True)
            painter.setFont(f)
            box = QRectF(c.x() - 70, self._rect.bottom() - 30, 140, 22)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(0, 0, 0, 170))
            painter.drawRoundedRect(box, 5, 5)
            painter.setPen(QColor("white"))
            painter.drawText(box, Qt.AlignCenter, txt)
        painter.setPen(QPen(QColor("#8A8A8A"), 1))
        painter.setBrush(QColor("white"))
        painter.drawEllipse(c, 13.0, 13.0)
        _draw_turn_arrow(painter, c, 7.0, QColor("#2B579A"), 2.0)
        painter.restore()


class VideoBoxItem(BoxItem):
    """A video box: shows the poster image if one is set, else a dark
    placeholder — always with a play-button badge and the filename so the
    canvas reads like PowerPoint's video frame. Double-click swaps the
    video file (handled by the window)."""

    LOCKABLE = False

    def __init__(self, obj, page_w, page_h, gap=0.0, font_scale=FONT_SCALE):
        super().__init__(obj, page_w, page_h, gap, font_scale)
        self._pix: QPixmap | None = None
        self._pix_path = None
        self._player = None
        self._video_item = None

    BAR = 34.0                 # PowerPoint's media bar, under the video
    _scrubbing = False

    def _badge(self) -> tuple[QPointF, float]:
        r = min(self._rect.width(), self._rect.height()) * 0.18
        return self._rect.center(), r

    def _aspect_locked(self) -> bool:
        return True                # a video keeps its proportions

    def _handle_rects(self):
        # Corners only: a video grows or shrinks as a whole (all eight
        # while it is being cropped).
        if getattr(self, "_crop", None) is not None:
            return super()._handle_rects()
        return {k: v for k, v in super()._handle_rects().items()
                if k in (TL, TR, BL, BR)}

    # -- Crop, on the video itself (as a picture's) ----------------------
    cropFinished = Signal()
    _crop = None
    _crop_handle = None
    _crop_frame = None
    in_crop = PictureBoxItem.in_crop
    finish_crop = PictureBoxItem.finish_crop
    _crop_drag = PictureBoxItem._crop_drag

    def start_crop(self, frame: QPixmap | None = None) -> bool:
        """Crop mode: the whole frame faded round the box, black handles
        on its edges; Enter, a double-click or a click elsewhere keeps
        it, Escape takes it back."""
        self.stop_play()
        self._crop_frame = frame
        return PictureBoxItem.start_crop(self)

    def _paint_crop(self, painter) -> None:
        full = self._crop["full"].translated(-self.pos())
        pm = self._crop_frame
        if pm is not None and not pm.isNull():
            from .video_player import adjust_image
            pm = adjust_image(pm, self.obj.brightness, self.obj.contrast)
        else:
            pm = QPixmap(max(1, int(full.width())), max(1, int(full.height())))
            pm.fill(QColor(38, 38, 38))
        painter.save()
        painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
        painter.setOpacity(0.35)
        painter.drawPixmap(full, pm, QRectF(pm.rect()))
        painter.setOpacity(1.0)
        sx = pm.width() / full.width()
        sy = pm.height() / full.height()
        painter.drawPixmap(self._rect, pm, QRectF(
            (self._rect.left() - full.left()) * sx,
            (self._rect.top() - full.top()) * sy,
            self._rect.width() * sx, self._rect.height() * sy))
        painter.restore()
        # the same black handles and outlines as a picture's crop
        saved = self.obj.path
        try:
            self.obj.path = ""        # PictureBoxItem's draws no picture
            PictureBoxItem._paint_crop(self, painter)
        finally:
            self.obj.path = saved

    def keyPressEvent(self, event):
        if self._crop is not None and event.key() in (
                Qt.Key_Return, Qt.Key_Enter, Qt.Key_Escape):
            self.finish_crop(event.key() != Qt.Key_Escape)
            event.accept()
            return
        if self.trimming and event.key() in (
                Qt.Key_Return, Qt.Key_Enter, Qt.Key_Escape):
            self.finish_trim()
            event.accept()
            return
        super().keyPressEvent(event)

    def mouseDoubleClickEvent(self, event):
        if self._crop is not None:
            self.finish_crop(True)
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    # -- The media bar and trim, drawn at screen size -------------------
    # As the slideshow's player: a 48 px bar, a big play button — the
    # same size on screen whatever the zoom (k = scene units per pixel).
    _trim_drag = None
    _dur_ms = 0
    _k = 1.0
    trimming = False          # Trim Video: the trim row over the bar

    def _set_k(self, painter) -> None:
        m = painter.worldTransform().m11() or 1.0
        k = 1.0 / abs(m)
        if abs(k - self._k) > 1e-3 * self._k:
            from PySide6.QtCore import QTimer
            def apply(k=k):
                # The item may be gone by the time the timer fires (the
                # slide was rebuilt, e.g. on a ribbon style swap).
                import shiboken6
                if not shiboken6.isValid(self):
                    return
                self.prepareGeometryChange()
                self._k = k
                self.update()
            QTimer.singleShot(0, apply)

    def start_trim(self) -> None:
        """Trim on the video itself: a row over its bar with the whole
        file, a green start and a red end marker to drag; Done, Enter,
        Escape or a click elsewhere closes it."""
        self.prepareGeometryChange()
        self.trimming = True
        self._duration()
        self.setSelected(True)
        self.setFocus()
        self.update()

    def finish_trim(self) -> None:
        if self.trimming:
            self.prepareGeometryChange()
            self.trimming = False
            self.update()

    def _duration(self) -> int:
        """The file's length in ms (read once, without playing it)."""
        p = self._player
        if p is not None and p.duration() > 0:
            self._dur_ms = int(p.duration())
        if not self._dur_ms and not getattr(self, "_probe", None) \
                and self.obj.path:
            try:
                import os
                from PySide6.QtCore import QUrl
                from PySide6.QtMultimedia import QMediaPlayer
                pr = QMediaPlayer()
                self._probe = pr

                def got(d, pr=pr):
                    if d > 0:
                        self._dur_ms = int(d)
                        self.update()
                pr.durationChanged.connect(got)
                pr.setSource(QUrl.fromLocalFile(os.path.abspath(
                    self.obj.path)))
            except Exception:
                self._probe = False
        return self._dur_ms

    def _trim_parts(self):
        """(row, strip, done button) rects of the trim row: under the
        video, no taller than its bar, so it hides none of the picture."""
        k = self._k
        r = self._bar_rect()                 # under the play bar
        row = QRectF(r.left(), r.bottom() + 4 * k, r.width(),
                     self.BAR * k)
        done = QRectF(row.right() - 62 * k, row.top() + 5 * k, 56 * k,
                      row.height() - 10 * k)
        strip = QRectF(row.left() + 14 * k, row.bottom() - 15 * k,
                       max(10 * k, done.left() - row.left() - 28 * k),
                       10 * k)
        return row, strip, done

    def _trim_x(self, ms: int) -> float:
        _r, strip, _d = self._trim_parts()
        d = self._duration()
        return strip.left() + (ms / d if d else 0) * strip.width()

    def _trim_marks(self):
        """(start x, end x) of the trim markers, or None (no length)."""
        from .model import video_trim_ms
        d = self._duration()
        if not d:
            return None
        a, b = video_trim_ms(self.obj, d)
        return self._trim_x(a), self._trim_x(b or d)

    def _bar_shown(self) -> bool:
        return bool(self.obj.path) and (
            self.isSelected() or getattr(self, "_hover", False)
            or self._player is not None or self.trimming)

    def _bar_rect(self) -> QRectF:
        r = self._rect
        k = self._k
        h = self.BAR * k
        # under the video, so the bar hides none of the picture
        return QRectF(r.left(), r.bottom() + 3 * k, r.width(), h)

    def _bar_parts(self):
        """(play button, scrubber, time) rects of the media bar."""
        k = self._k
        b = self._bar_rect()
        play = QRectF(b.left() + 4 * k, b.top(), self.BAR * k, b.height())
        tw = min(130.0 * k, b.width() * 0.38)
        time = QRectF(b.right() - tw - 10 * k, b.top(), tw, b.height())
        scrub = QRectF(play.right() + 8 * k, b.top(), max(
            10.0 * k, time.left() - play.right() - 18 * k), b.height())
        return play, scrub, time

    def boundingRect(self) -> QRectF:
        r = super().boundingRect()
        if self.obj.path:
            r = r.united(self._bar_rect().adjusted(-2, -2, 2, 2))
        if self.trimming:
            r = r.united(self._trim_parts()[0].adjusted(-2, -2, 2, 2))
        if self._crop is not None:
            m = HANDLE + 2
            r = r.united(self._crop["full"].translated(-self.pos())
                         .adjusted(-m, -m, m, m))
        return r

    def playing(self) -> bool:
        p = self._player
        if p is None:
            return False
        from PySide6.QtMultimedia import QMediaPlayer
        return p.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    def toggle_play(self) -> bool:
        """Play the video here on the slide, or pause / resume it."""
        try:
            from . import video_player
            if self._player is None:
                return video_player.canvas_player(self)
            if self.playing():
                self._player.pause()
            else:
                self._player.play()
            self.update()
            return self.playing()
        except Exception:
            return False

    def stop_play(self) -> None:
        from . import video_player
        video_player.stop_canvas_player(self)

    def _seek_to(self, x: float) -> None:
        p = self._player
        if p is None:
            self.toggle_play()
            p = self._player
        if p is None or p.duration() <= 0:
            return
        _play, scrub, _t = self._bar_parts()
        f = min(1.0, max(0.0, (x - scrub.left()) / scrub.width()))
        a, b = self._span()
        p.setPosition(int(a + f * (b - a)))
        self.update()

    def _bar_full(self) -> bool:
        """The trim row is open (the whole file, with its markers)."""
        return self.trimming and self._duration() > 0

    def _span(self) -> tuple[int, int]:
        """(start, end) ms of the part that plays (Trim Video)."""
        from .model import video_trim_ms
        p = self._player
        d = int(p.duration() or 0) if p is not None else 0
        d = d or self._dur_ms
        a, b = video_trim_ms(self.obj, d)
        return a, (b or d)

    def _big_button(self) -> tuple[QPointF, float]:
        """The big play button, 104 px across on screen as the
        slideshow's (smaller only when the video itself is small)."""
        c = self._rect.center()
        r = min(52.0 * self._k, min(self._rect.width(),
                                    self._rect.height()) * 0.3)
        return c, r

    def mousePressEvent(self, event):
        pos = event.pos()
        if self._crop is not None:
            self._crop_handle = self._handle_at(pos)
            event.accept()
            return
        if event.button() == Qt.LeftButton and self.obj.path:
            k = self._k
            if self.trimming:
                row, strip, done = self._trim_parts()
                if done.contains(pos):
                    self.finish_trim()
                    event.accept()
                    return
                marks = self._trim_marks()
                if marks and row.contains(pos):
                    which = min((abs(pos.x() - marks[0]), "start"),
                                (abs(pos.x() - marks[1]), "end"))
                    self._trim_drag = which[1]
                    self.mouseMoveEvent(event)
                    event.accept()
                    return
            play, scrub, _t = self._bar_parts()
            c, r = self._big_button()
            d = pos - c
            in_bar = self._bar_shown() and self._bar_rect().contains(pos)
            if (in_bar and play.contains(pos)) or (
                    not self.playing() and not in_bar
                    and (d.x() ** 2 + d.y() ** 2) ** 0.5 <= r):
                self.toggle_play()
                self.setSelected(True)
                event.accept()
                return
            if in_bar and scrub.contains(pos):
                self._scrubbing = True
                self._seek_to(pos.x())
                self.setSelected(True)
                event.accept()
                return
            if in_bar:
                event.accept()
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._trim_drag:
            _r, strip, _d = self._trim_parts()
            d = self._duration()
            f = min(1.0, max(0.0, (event.pos().x() - strip.left())
                             / strip.width()))
            sec = round(f * d / 1000, 2)
            o = self.obj
            end = o.trim_end or d / 1000
            if self._trim_drag == "start":
                o.trim_start = max(0.0, min(sec, end - 0.2))
            else:
                e = max(sec, o.trim_start + 0.2)
                o.trim_end = 0.0 if e >= d / 1000 - 0.02 else e
            if self._player is None:          # show the frame there
                try:
                    from . import video_player
                    video_player.canvas_player(self)
                except Exception:
                    pass
            if self._player is not None:
                self._player.pause()
                self._player.setPosition(int(
                    (o.trim_start if self._trim_drag == "start"
                     else (o.trim_end or d / 1000)) * 1000))
            self.update()
            event.accept()
            return
        if self._crop is not None:
            if self._crop_handle is not None:
                self._crop_drag(event.scenePos())
            event.accept()
            return
        if self._scrubbing:
            self._seek_to(event.pos().x())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._trim_drag:
            self._trim_drag = None
            self.geometryChanged.emit()        # one undo step
            event.accept()
            return
        if self._crop is not None:
            self._crop_handle = None
            event.accept()
            return
        if self._scrubbing:
            self._scrubbing = False
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _paint_big(self, painter) -> None:
        """The slideshow's big play button, while the video is paused."""
        if self.playing():
            return
        (c, r) = self._big_button()
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 140))
        painter.drawEllipse(c, r, r)
        painter.setBrush(QColor("#ffffff"))
        painter.drawPolygon(QPolygonF([
            QPointF(c.x() - r * 0.3, c.y() - r * 0.45),
            QPointF(c.x() - r * 0.3, c.y() + r * 0.45),
            QPointF(c.x() + r * 0.5, c.y())]))
        painter.restore()

    def _paint_caption(self, painter) -> None:
        """The captions (Playback ▸ Insert Captions) while it plays."""
        look = getattr(self, "_look", None)
        p = self._player
        if p is None or look is None or not look.cues:
            return
        from .model import caption_at
        text = caption_at(look.cues, int(p.position()))
        if not text:
            return
        k = self._k
        painter.save()
        ft = painter.font()
        ft.setPixelSize(max(1, int(18 * k)))
        painter.setFont(ft)
        r = self._rect
        box = painter.boundingRect(QRectF(r.left() + 8 * k, r.top(),
                                          r.width() - 16 * k, r.height()),
                                   Qt.AlignHCenter | Qt.TextWordWrap, text)
        box = box.adjusted(-8 * k, -3 * k, 8 * k, 3 * k)
        box.moveBottom(r.bottom() - 8 * k)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(0, 0, 0, 170))
        painter.drawRoundedRect(box, 4 * k, 4 * k)
        painter.setPen(QColor("white"))
        painter.drawText(box, Qt.AlignCenter | Qt.TextWordWrap, text)
        painter.restore()

    def current_ms(self) -> int:
        """Where the video is (ms into the file): its player's position,
        else the trimmed start."""
        if self._player is not None:
            return int(self._player.position())
        return int(self.obj.trim_start * 1000)

    def _paint_bar(self, painter) -> None:
        """The slideshow's media bar over the bottom of the video: play /
        pause, the position (drag or click it), the time played / left;
        with the trim row above it while trimming."""
        if not self._bar_shown():
            return
        from .video_player import _clock
        k = self._k
        p = self._player
        a, b = self._span()
        pos = max(0, (p.position() if p is not None else a) - a)
        dur = max(0, b - a)
        play, scrub, time = self._bar_parts()
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(30, 30, 30, 225))
        painter.drawRoundedRect(self._bar_rect(), 4 * k, 4 * k)
        painter.setBrush(QColor("white"))
        c = play.center()
        if self.playing():
            painter.drawRect(QRectF(c.x() - 9 * k, c.y() - 11 * k, 6 * k,
                                    22 * k))
            painter.drawRect(QRectF(c.x() + 3 * k, c.y() - 11 * k, 6 * k,
                                    22 * k))
        else:
            painter.drawPolygon(QPolygonF([
                QPointF(c.x() - 8 * k, c.y() - 12 * k),
                QPointF(c.x() - 8 * k, c.y() + 12 * k),
                QPointF(c.x() + 12 * k, c.y())]))
        y = scrub.center().y()
        painter.setBrush(QColor("#6B6B6B"))
        painter.drawRoundedRect(QRectF(scrub.left(), y - 4 * k,
                                       scrub.width(), 8 * k), 4 * k, 4 * k)
        f = pos / dur if dur > 0 else 0.0
        kx = scrub.left() + f * scrub.width()
        painter.setBrush(QColor("white"))
        painter.drawRoundedRect(QRectF(scrub.left(), y - 4 * k,
                                       kx - scrub.left(), 8 * k), 4 * k,
                                4 * k)
        # bookmarks: PowerPoint's little circles on the bar
        painter.setPen(QPen(QColor("white"), 1.5 * k))
        painter.setBrush(QColor("#F7C325"))
        for bm in self.obj.bookmarks:
            ms = bm * 1000
            if dur > 0 and a <= ms <= b:
                bx = scrub.left() + (ms - a) / dur * scrub.width()
                painter.drawEllipse(QPointF(bx, y), 5 * k, 5 * k)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("white"))
        painter.drawEllipse(QPointF(kx, y), 10 * k, 10 * k)
        painter.setPen(QColor("white"))
        ft = painter.font()
        ft.setPixelSize(max(1, int(18 * k)))
        painter.setFont(ft)
        painter.drawText(time, Qt.AlignVCenter | Qt.AlignRight,
                         f"{_clock(pos)} / −{_clock(max(0, dur - pos))}")
        painter.restore()
        if self._bar_full():
            self._paint_trim(painter)

    def _paint_trim(self, painter) -> None:
        """The trim row: the whole file, the kept part light, the cut
        parts dark, a green start and a red end marker with their times,
        the play position and Done."""
        k = self._k
        row, strip, done = self._trim_parts()
        x0, x1 = self._trim_marks()
        d = self._duration()
        o = self.obj

        def t(sec):
            return f"{int(sec // 60)}:{sec % 60:04.1f}"
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(30, 30, 30, 235))
        painter.drawRoundedRect(row, 6 * k, 6 * k)
        painter.setBrush(QColor("#555555"))
        painter.drawRoundedRect(strip, 4 * k, 4 * k)
        painter.setBrush(QColor("#D9D9D9"))
        painter.drawRect(QRectF(x0, strip.top(), x1 - x0, strip.height()))
        p = self._player
        if p is not None and d:
            px = strip.left() + p.position() / d * strip.width()
            painter.setBrush(QColor("#0F6CBD"))
            painter.drawRect(QRectF(px - 1.5 * k, strip.top() - 3 * k,
                                    3 * k, strip.height() + 6 * k))
        ft = painter.font()
        ft.setPixelSize(max(1, int(12 * k)))
        ft.setBold(True)
        painter.setFont(ft)
        for x, col, label in ((x0, "#2ECC40", "Start " + t(o.trim_start)),
                              (x1, "#FF4136", "End " + t(
                                  o.trim_end or d / 1000))):
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(col))
            painter.drawRoundedRect(QRectF(x - 5 * k, strip.top() - 4 * k,
                                           10 * k, strip.height() + 8 * k),
                                    3 * k, 3 * k)
            painter.setPen(QColor(col))
            w = 110 * k
            lx = min(max(x - w / 2, row.left() + 4 * k),
                     done.left() - w - 4 * k)
            painter.drawText(QRectF(lx, row.top(), w, 16 * k),
                             Qt.AlignCenter, label)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#0F6CBD"))
        painter.drawRoundedRect(done, 4 * k, 4 * k)
        painter.setPen(QColor("white"))
        ft.setPixelSize(max(1, int(14 * k)))
        painter.setFont(ft)
        painter.drawText(done, Qt.AlignCenter, "Done")
        painter.restore()

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemSelectedHasChanged and not value \
                and self._crop is not None:
            self.finish_crop(True)          # a click elsewhere keeps it
        if change == QGraphicsItem.ItemSelectedHasChanged and not value:
            self.finish_trim()
        if change == QGraphicsItem.ItemSceneHasChanged and value is None \
                and self._player is not None:
            from . import video_player
            video_player.stop_canvas_player(self)
        return super().itemChange(change, value)

    def _poster(self) -> QPixmap | None:
        if self.obj.poster != self._pix_path:
            self._pix_path = self.obj.poster
            pm = QPixmap(self.obj.poster) if self.obj.poster else QPixmap()
            self._pix = pm if not pm.isNull() else None
            self._look_key = None
        key = (self.obj.brightness, self.obj.contrast)
        if self._pix is not None and key != getattr(self, "_look_key", None):
            from .video_player import adjust_image
            self._look_key = key
            self._pix_look = adjust_image(self._pix, *key)
        return getattr(self, "_pix_look", None) if self._pix else None

    def paint(self, painter, option, widget=None):
        self._set_k(painter)
        if self._crop is not None:
            self._paint_crop(painter)
            return
        pm = self._poster() if self._player is None else None
        if self._player is not None:
            pass                     # the video plays under this painting
        elif pm is not None:
            painter.save()
            painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
            from .model import video_crop
            l, t, r, b = video_crop(self.obj)
            W, H = pm.width(), pm.height()
            painter.drawPixmap(self._rect, pm, QRectF(
                l * W, t * H, W * (1 - l - r), H * (1 - t - b)))
            painter.restore()
        else:
            painter.fillRect(self._rect, QColor(38, 38, 38))
        self._paint_big(painter)
        if self._player is not None:
            self._paint_caption(painter)
            self._paint_bar(painter)
            self._paint_selection(painter)
            return
        # Filename strip along the bottom (or a hint when no file yet).
        import os
        if self.obj.path:              # no file name over the video
            self._paint_bar(painter)
            self._paint_selection(painter)
            return
        label = "Video (double-click to choose a file)"
        painter.setPen(QPen(QColor(255, 255, 255)))
        f = painter.font()
        f.setPixelSize(max(9, int(self._rect.height() * 0.07)))
        painter.setFont(f)
        strip = QRectF(self._rect.x(), self._rect.bottom() - f.pixelSize() * 2,
                       self._rect.width(), f.pixelSize() * 2)
        painter.fillRect(strip, QColor(0, 0, 0, 110))
        painter.drawText(strip, Qt.AlignCenter, label)
        self._paint_selection(painter)


class TableBoxItem(BoxItem):
    """A grid of cells stretched to the box. Double-clicking a cell asks
    the window to edit that cell in place."""

    cellDoubleClicked = Signal(int, int)

    def _dims(self):
        rows = self.obj.rows or [[""]]
        nrows = len(rows)
        ncols = max((len(r) for r in rows), default=1)
        return rows, nrows, ncols

    def _cell_width(self, text: str, font: QFont) -> float:
        if "$" in text or "\\" in text:
            doc = QTextDocument()
            doc.setDocumentMargin(0)
            doc.setDefaultFont(font)
            doc.setHtml(_pretty_inline_html(text))
            return doc.idealWidth()
        return QFontMetricsF(font).horizontalAdvance(text)

    def _edges(self):
        """Column x edges and row y edges (item coordinates) as TeX's
        tabular lays the table out: each column as wide as its widest cell
        plus \\tabcolsep (6 pt) on both sides, each row one baselineskip
        (1.2 x the font size) high — not stretched to fill the box, so the
        canvas table is the PDF's."""
        obj = self.obj
        rows, nrows, ncols = self._dims()
        key = (repr(rows), obj.font_pt, self._font_scale, getattr(obj, "grid", ""),
               getattr(obj, "font_family", ""), obj.header)
        if getattr(self, "_edges_key", None) == key:
            return self._edges_val
        base = canvas_font(max(6.0, obj.font_pt * self._font_scale))
        _apply_font_family(base, getattr(obj, "font_family", ""))
        bold = QFont(base)
        bold.setBold(True)
        pad = 6.0 * self._font_scale
        widths = [0.0] * ncols
        for r in range(nrows):
            f = bold if (obj.header and r == 0) else base
            for c in range(ncols):
                t = rows[r][c] if c < len(rows[r]) else ""
                widths[c] = max(widths[c], self._cell_width(t, f))
        xs = [self._rect.x()]
        for w in widths:
            xs.append(xs[-1] + w + 2 * pad)
        row_h = round(obj.font_pt * 1.2) * self._font_scale
        grid = getattr(obj, "grid", "all")
        if grid in ("all", "horizontal") and getattr(obj, "border", True):
            row_h += getattr(obj, "rule_width", 0.8) * self._font_scale
        ys = [self._rect.y() + i * row_h for i in range(nrows + 1)]
        self._edges_key, self._edges_val = key, (xs, ys)
        return xs, ys

    def cell_scene_rect(self, r: int, c: int) -> QRectF:
        xs, ys = self._edges()
        return QRectF(self.pos().x() + xs[c], self.pos().y() + ys[r],
                      xs[c + 1] - xs[c], ys[r + 1] - ys[r])

    def _cell_at(self, pos: QPointF):
        xs, ys = self._edges()
        c = max(0, min(len(xs) - 2,
                       sum(1 for x in xs[1:-1] if pos.x() >= x)))
        r = max(0, min(len(ys) - 2,
                       sum(1 for y in ys[1:-1] if pos.y() >= y)))
        return r, c

    def mouseDoubleClickEvent(self, event):
        r, c = self._cell_at(event.pos())
        self.cellDoubleClicked.emit(r, c)
        event.accept()

    def paint(self, painter, option, widget=None):
        obj: SlideTable = self.obj
        rows, nrows, ncols = self._dims()
        xs, ys = self._edges()
        table = QRectF(xs[0], ys[0], xs[-1] - xs[0], ys[-1] - ys[0])
        grid = getattr(obj, "grid", "all")
        if not getattr(obj, "border", True) and grid == "all":
            grid = "none"
        striped = getattr(obj, "striped", False)
        stripe = QColor(getattr(obj, "stripe_color", "#F5F5F5") or "#F5F5F5")
        header_bg = QColor(getattr(obj, "header_bg", "") or TABLE_HEADER_BG)
        header_fg = QColor(getattr(obj, "header_fg", "") or TABLE_HEADER_FG)
        rule_col = QColor(getattr(obj, "rule_color", "") or TABLE_RULE)
        align = {"left": Qt.AlignLeft, "center": Qt.AlignHCenter,
                 "right": Qt.AlignRight}.get(getattr(obj, "align", "left"),
                                             Qt.AlignLeft)
        if getattr(obj, "fill", ""):
            painter.fillRect(table, QColor(obj.fill))
        # Row backgrounds: coloured header, optional zebra striping.
        for r in range(nrows):
            row_rect = QRectF(table.x(), ys[r], table.width(),
                              ys[r + 1] - ys[r])
            if obj.header and r == 0:
                painter.fillRect(row_rect, header_bg)
            elif striped and (r - (1 if obj.header else 0)) % 2 == 1:
                painter.fillRect(row_rect, stripe)
        # Grid lines per the chosen style.
        if grid != "none":
            painter.setPen(QPen(rule_col,
                                max(0.6, getattr(obj, "rule_width", 0.8)
                                    * self._font_scale * 0.6)))
            if grid == "all":
                for x in xs:
                    painter.drawLine(QPointF(x, table.top()),
                                     QPointF(x, table.bottom()))
            if grid in ("all", "horizontal"):
                for y in ys:
                    painter.drawLine(QPointF(table.left(), y),
                                     QPointF(table.right(), y))
            elif grid == "outer":
                painter.drawLine(table.topLeft(), table.topRight())
                painter.drawLine(table.bottomLeft(), table.bottomRight())
        base_font = canvas_font(max(6.0, obj.font_pt * self._font_scale))
        _apply_font_family(base_font, getattr(obj, "font_family", ""))
        for r in range(nrows):
            is_head = obj.header and r == 0
            font = QFont(base_font)
            font.setBold(is_head)
            painter.setFont(font)
            painter.setPen(QPen(header_fg if is_head
                                else QColor(text_color(obj.color))))
            for c in range(ncols):
                text = rows[r][c] if c < len(rows[r]) else ""
                cell = QRectF(xs[c], ys[r], xs[c + 1] - xs[c],
                              ys[r + 1] - ys[r])
                if "$" in text or "\\" in text:
                    _draw_rich_cell(painter, cell.adjusted(6 * self._font_scale, 0, -6 * self._font_scale, 0),
                                    text, font, painter.pen().color(), align)
                else:
                    painter.drawText(
                        cell.adjusted(6 * self._font_scale, 0, -6 * self._font_scale, 0),
                        int(Qt.AlignVCenter | align | Qt.TextDontClip),
                        text)
        self._paint_decoration(painter, border_only=True)
        self._paint_selection(painter)


def _draw_rich_cell(painter, rect: QRectF, text: str, font: QFont,
                    colour: QColor, align) -> None:
    """A table cell with LaTeX in it (maths, \\%, \\textcolor…), drawn as
    it prints and centred vertically like a plain cell."""
    doc = QTextDocument()
    doc.setDocumentMargin(0)
    doc.setDefaultFont(font)
    h_align = {Qt.AlignHCenter: "center", Qt.AlignRight: "right"}.get(
        align, "left")
    doc.setHtml(f'<div align="{h_align}" style="color:{colour.name()}">'
                f'{_pretty_inline_html(text)}</div>')
    # A tabular l/c/r column never wraps: never narrower than the text
    # (a rounding hair must not push a word onto the next row).
    doc.setTextWidth(-1)
    doc.setTextWidth(max(rect.width(), doc.idealWidth() + 1))
    dy = max(0.0, (rect.height() - doc.size().height()) / 2)
    painter.save()
    painter.translate(rect.x(), rect.y() + dy)
    doc.drawContents(painter)      # no clip: descenders may dip below
    painter.restore()


class LineBoxItem(BoxItem):
    """A line / arrow between two endpoints. Each end has its own handle and
    can be dragged anywhere (so the line can point in any direction); the
    box's (w, h) are the signed deltas from end 1 to end 2."""

    LOCKABLE = False

    def __init__(self, obj, page_w, page_h, gap=0.0, font_scale=FONT_SCALE):
        self._drag_end = None
        self._suppress_write = True
        super().__init__(obj, page_w, page_h, gap, font_scale)
        self._resync()
        self._suppress_write = False

    # Lines use their own endpoint handles, not the 8 box handles.
    def _handle_rects(self):
        return {}

    def _resync(self):
        # Place the item at the bounding-box top-left and size it to the
        # absolute extent, so a line in any direction matches its geometry.
        cw, ch, ox, oy = self._content()
        o = self.obj
        left, top = min(o.x, o.x + o.w), min(o.y, o.y + o.h)
        self.prepareGeometryChange()
        self._rect = QRectF(0, 0, abs(o.w) * cw, abs(o.h) * ch)
        prev = self._suppress_write
        self._suppress_write = True
        self.setPos(ox + left * cw, oy + top * ch)
        self._suppress_write = prev
        self.update()

    def sync_from_model(self):
        self._resync()

    def _endpoints_local(self):
        cw, ch, _, _ = self._content()
        o = self.obj
        left, top = min(o.x, o.x + o.w), min(o.y, o.y + o.h)
        p1 = QPointF((o.x - left) * cw, (o.y - top) * ch)
        p2 = QPointF((o.x + o.w - left) * cw, (o.y + o.h - top) * ch)
        return p1, p2

    def _curve_local(self):
        """All path points in item coordinates (ends + Bézier controls)."""
        cw, ch, _, _ = self._content()
        o = self.obj
        left, top = min(o.x, o.x + o.w), min(o.y, o.y + o.h)
        return [QPointF((px - left) * cw, (py - top) * ch)
                for px, py in line_path(o)]

    def _curve_path(self):
        pts = self._curve_local()
        path = QPainterPath(pts[0])
        if len(pts) == 2:
            path.lineTo(pts[1])
        for i in range(1, len(pts) - 2, 3):
            path.cubicTo(pts[i], pts[i + 1], pts[i + 2])
        return path

    def boundingRect(self) -> QRectF:
        r = super().boundingRect()
        if getattr(self.obj, "curve", None):
            m = HANDLE + 1 + max(4.0, self.obj.width_pt * self._font_scale * 4)
            r = r.united(self._curve_path().boundingRect().adjusted(
                -m, -m, m, m))
        return r

    def shape(self) -> QPainterPath:
        """Only the line itself is hit (a band a few px wide round it, and
        its end handles when selected) — never its bounding box, so two
        lines side by side can each be clicked."""
        from PySide6.QtGui import QPainterPathStroker
        o = self.obj
        if getattr(o, "route", "straight") == "elbow":
            from .model import elbow_points
            cw, ch, _, _ = self._content()
            left, top = min(o.x, o.x + o.w), min(o.y, o.y + o.h)
            pts = [QPointF((px - left) * cw, (py - top) * ch)
                   for px, py in elbow_points(o, cw / max(ch, 1e-6))]
            path = QPainterPath(pts[0])
            for q in pts[1:]:
                path.lineTo(q)
        else:
            path = self._curve_path()
        st = QPainterPathStroker()
        st.setWidth(max(10.0, o.width_pt * self._font_scale * 2 + 6))
        st.setCapStyle(Qt.RoundCap)
        out = st.createStroke(path)
        if self.isSelected():
            for rect in self._end_handles().values():
                out.addRect(rect)
        return out

    def _end_handles(self):
        p1, p2 = self._endpoints_local()
        h = HANDLE + 1
        return {"P1": QRectF(p1.x() - h, p1.y() - h, 2 * h, 2 * h),
                "P2": QRectF(p2.x() - h, p2.y() - h, 2 * h, 2 * h)}

    def _endpoint_at(self, pos):
        for key, rect in self._end_handles().items():
            if rect.contains(pos):
                return key
        return None

    # -- geometry write-back --------------------------------------
    def _write_geometry(self):
        # Whole-line move: derive end 1 (x, y) from the new bbox top-left,
        # keeping the signed deltas (w, h). Endpoint drags write directly.
        if self._drag_end is not None or getattr(self, "_suppress_write", False):
            return
        cw, ch, ox, oy = self._content()
        o = self.obj
        left = (self.pos().x() - ox) / cw
        top = (self.pos().y() - oy) / ch
        o.x = round(left + (0.0 if o.w >= 0 else -o.w), 4)
        o.y = round(top + (0.0 if o.h >= 0 else -o.h), 4)

    # -- mouse ----------------------------------------------------
    def mousePressEvent(self, event):
        if self._lock_rect().contains(event.pos()):
            self.toggle_lock()
            event.accept()
            return
        if self.isSelected():
            h = self._endpoint_at(event.pos())
            if h is not None:
                self._drag_end = h
                event.accept()
                return
        self._drag_end = None
        super().mousePressEvent(event)

    def key_points(self):
        p1, p2 = self._endpoints_local()
        return [self.mapToScene(p1), self.mapToScene(p2)]

    def snap_local(self) -> list:
        """A line snaps by its two ends and its middle."""
        p1, p2 = self._endpoints_local()
        return [p1, p2, (p1 + p2) / 2]

    def mouseMoveEvent(self, event):
        if self._drag_end is None:
            super().mouseMoveEvent(event)
            return
        sp = event.scenePos()
        sc = self.scene()
        if hasattr(sc, "snap_point"):
            sp = sc.snap_point(sp, exclude=self)
        cw, ch, ox, oy = self._content()
        o = self.obj
        if event.modifiers() & Qt.ShiftModifier:
            fxd, fyd = ((o.x, o.y) if self._drag_end == "P2"
                        else (o.x + o.w, o.y + o.h))
            sp = snap_45(QPointF(ox + fxd * cw, oy + fyd * ch), sp)
        fx = (sp.x() - ox) / cw
        fy = (sp.y() - oy) / ch
        # A connector: the end snaps onto a shape's connection point.
        from . import arrange as _arr
        shapes = [it.obj for it in (sc.items() if sc else [])
                  if isinstance(it, ShapeBoxItem)]
        hit = _arr.nearest_site(shapes, fx, fy, aspect=cw / ch)
        self.glue_target = hit
        if sc is not None:
            sc.connection_sites = [
                QPointF(ox + px * cw, oy + py * ch)
                for sh in shapes for px, py in
                (_arr.site(sh, k) for k in _arr.SIDES)]
            sc.update()
        if hit is not None:
            fx, fy = _arr.site(*hit)
        if self._drag_end == "P2":
            o.w = round(fx - o.x, 4)
            o.h = round(fy - o.y, 4)
        else:                            # dragging end 1; keep end 2 fixed
            p2x, p2y = o.x + o.w, o.y + o.h
            o.x, o.y = round(fx, 4), round(fy, 4)
            o.w, o.h = round(p2x - o.x, 4), round(p2y - o.y, 4)
        self._resync()
        self.geometryChanged.emit()

    def mouseReleaseEvent(self, event):
        if self._drag_end is not None:
            # Which end was dropped, and on which connection point (or
            # none): the window glues / unglues it.
            self.dropped_end = "end" if self._drag_end == "P2" else "start"
            self._drag_end = None
            sc = self.scene()
            if sc is not None:
                sc.connection_sites = []
                sc.update()
            self.geometryChanged.emit()
            self.dropped_end = None
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def hoverMoveEvent(self, event):
        over_lock = self._lock_rect().contains(event.pos())
        self.setToolTip(self.lock_tip_html() if over_lock else "")
        if over_lock:
            self.setCursor(Qt.PointingHandCursor)
        elif self.isSelected() and self._endpoint_at(event.pos()):
            self.setCursor(Qt.SizeAllCursor)
        else:
            self.setCursor(Qt.ArrowCursor if self._is_locked()
                           else Qt.SizeAllCursor)
        super(BoxItem, self).hoverMoveEvent(event)

    def _arrowhead(self, painter, frm, to, wpx):
        ang = math.atan2(to.y() - frm.y(), to.x() - frm.x())
        size = max(8.0, wpx * 4)
        a1, a2 = ang + math.radians(150), ang - math.radians(150)
        poly = QPolygonF([
            to,
            QPointF(to.x() + size * math.cos(a1), to.y() + size * math.sin(a1)),
            QPointF(to.x() + size * math.cos(a2), to.y() + size * math.sin(a2)),
        ])
        painter.setBrush(QColor(self.obj.color or "#000000"))
        painter.setPen(Qt.NoPen)
        painter.drawPolygon(poly)

    def paint(self, painter, option, widget=None):
        obj: SlideLine = self.obj
        p1, p2 = self._endpoints_local()
        wpx = max(1.0, obj.width_pt * self._font_scale)
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setOpacity(max(0.0, min(1.0, getattr(obj, "opacity", 1.0))))
        pen = QPen(QColor(obj.color or "#000000"))
        pen.setWidthF(wpx)
        pen.setCapStyle(Qt.RoundCap)
        pen.setStyle(_PEN_STYLE.get(getattr(obj, "style", "solid"),
                                    Qt.SolidLine))
        painter.setPen(pen)
        if getattr(obj, "route", "straight") == "elbow":
            from .model import elbow_points
            cw, ch, _, _ = self._content()
            left, top = min(obj.x, obj.x + obj.w), min(obj.y, obj.y + obj.h)
            pts = [QPointF((px - left) * cw, (py - top) * ch)
                   for px, py in elbow_points(obj, cw / ch)]
            painter.setBrush(Qt.NoBrush)
            pen.setJoinStyle(Qt.MiterJoin)
            painter.setPen(pen)
            painter.drawPolyline(QPolygonF(pts))
            if obj.arrow_end:
                self._arrowhead(painter, pts[-2], pts[-1], wpx)
            if obj.arrow_start:
                self._arrowhead(painter, pts[1], pts[0], wpx)
        elif getattr(obj, "curve", None):
            pts = self._curve_local()
            painter.setBrush(Qt.NoBrush)
            painter.drawPath(self._curve_path())
            # Arrowheads follow the curve's tangent at each end.
            if obj.arrow_end:
                self._arrowhead(painter, pts[-2], pts[-1], wpx)
            if obj.arrow_start:
                self._arrowhead(painter, pts[1], pts[0], wpx)
        else:
            painter.drawLine(p1, p2)
            if obj.arrow_end:
                self._arrowhead(painter, p1, p2, wpx)
            if obj.arrow_start:
                self._arrowhead(painter, p2, p1, wpx)
        painter.restore()
        self._paint_line_chrome(painter)

    def _paint_line_chrome(self, painter):
        """Endpoint handles when selected; lock badge on hover/selection."""
        if not self.isSelected():
            if getattr(self, "_hover", False):
                self._paint_lock(painter)
            return
        for p in self._endpoints_local():
            paint_handle(painter, p)
        self._paint_lock(painter)


_PEN_STYLE = {"solid": Qt.SolidLine, "dashed": Qt.DashLine,
              "dotted": Qt.DotLine}


def fill_brush(obj, rect, alpha: float = 1.0) -> QBrush:
    """The brush for an object's fill: a linear gradient from ``fill`` to
    ``fill2`` (top→bottom or left→right) when both are set, else the solid
    ``fill`` colour. *alpha* multiplies in the fill opacity."""
    c1 = QColor(obj.fill)
    c1.setAlphaF(max(0.0, min(1.0, alpha)))
    fill2 = getattr(obj, "fill2", "")
    if not fill2:
        return QBrush(c1)
    c2 = QColor(fill2)
    c2.setAlphaF(c1.alphaF())
    if getattr(obj, "gradient", "vertical") == "horizontal":
        g = QLinearGradient(rect.topLeft(), rect.topRight())
    else:
        g = QLinearGradient(rect.topLeft(), rect.bottomLeft())
    g.setColorAt(0.0, c1)
    g.setColorAt(1.0, c2)
    return QBrush(g)


class ShapeBoxItem(BoxItem):
    ROTATABLE = True

    """Any vector shape (rectangle, ellipse, polygon, arrow, star…) with
    editable fill / outline / corners / rotation."""

    LOCKABLE = False

    def snap_local(self) -> list:
        """A shape snaps by its own corners (a triangle's three, turned and
        flipped as drawn), the middle of each side and its centre; round
        shapes by their box's points."""
        from .shapes import outline
        obj = self.obj
        kind = outline(effective_shape(obj), getattr(obj, "points", None))
        if kind[0] not in ("poly", "rings", "open"):
            return super().snap_local()
        if kind[0] == "rings":
            ring = max(kind[1], key=len)
        else:
            ring = [tuple(p[:2]) for p in kind[1]]
        r = self._rect
        c = r.center()
        fh, fv = getattr(obj, "flip_h", False), getattr(obj, "flip_v", False)
        t = math.radians(obj.rotation or 0.0)
        pts = []
        for u, v in ring:
            if fh:
                u = 1 - u
            if fv:
                v = 1 - v
            x, y = r.x() + u * r.width(), r.y() + v * r.height()
            dx, dy = x - c.x(), y - c.y()
            pts.append(QPointF(c.x() + dx * math.cos(t) - dy * math.sin(t),
                               c.y() + dx * math.sin(t) + dy * math.cos(t)))
        closed = kind[0] != "open"
        mids = [(pts[i] + pts[(i + 1) % len(pts)]) / 2
                for i in range(len(pts) if closed else len(pts) - 1)]
        if len(pts) > 24:              # a drawn curve: its ends and box
            return super().snap_local()
        return pts + mids + [c]

    def shape(self) -> QPainterPath:
        """Hit only the shape's own outline (a triangle's three sides, a
        star's points), not its bounding box: a filled shape inside, an
        unfilled one or a scribble along its stroke; plus the handles when
        selected."""
        from PySide6.QtGui import QPainterPathStroker, QTransform
        obj = self.obj
        r = self._rect
        if self._ep is not None:
            out = QPainterPath()
            out.addRect(self.boundingRect())
            return out
        path = _shapes.qt_path(effective_shape(obj), r,
                               radius=6.0 * self._font_scale,
                               points=getattr(obj, "points", None))
        fh, fv = getattr(obj, "flip_h", False), getattr(obj, "flip_v", False)
        c = r.center()
        t = QTransform().translate(c.x(), c.y())
        if obj.rotation:
            t = t.rotate(obj.rotation)
        t = t.scale(-1 if fh else 1, -1 if fv else 1).translate(-c.x(),
                                                                -c.y())
        path = t.map(path)
        st = QPainterPathStroker()
        st.setWidth(max(10.0, obj.border_width * self._font_scale + 8))
        out = st.createStroke(path)
        if obj.fill and obj.shape != "scribble" or obj.text.strip():
            out = out.united(path)
        if self.isSelected():
            # The handles turn with the shape (so a turned shape can be
            # resized and turned again).
            hp = QPainterPath()
            for hr in self._handle_rects().values():
                hp.addRect(hr.adjusted(-2, -2, 2, 2))
            rc = self._rot_handle()
            if rc is not None:
                hp.addEllipse(rc, 11, 11)
            if obj.rotation:
                c = r.center()
                hp = QTransform().translate(c.x(), c.y()).rotate(
                    obj.rotation).translate(-c.x(), -c.y()).map(hp)
            out = out.united(hp)
        return out

    def paint(self, painter, option, widget=None):
        obj: SlideShape = self.obj
        r = self._rect
        painter.save()
        painter.setRenderHint(QPainter.Antialiasing, True)
        painter.setOpacity(max(0.0, min(1.0, getattr(obj, "opacity", 1.0))))
        if obj.rotation:
            c = r.center()
            painter.translate(c)
            painter.rotate(obj.rotation)
            painter.translate(-c)
        if obj.fill:
            painter.setBrush(fill_brush(obj, r))
        else:
            painter.setBrush(Qt.NoBrush)
        if obj.border_color and obj.border_width > 0:
            pen = QPen(QColor(obj.border_color))
            pen.setWidthF(max(1.0, obj.border_width * self._font_scale))
            pen.setStyle(_PEN_STYLE.get(getattr(obj, "style", "solid"),
                                        Qt.SolidLine))
            pen.setJoinStyle(Qt.MiterJoin)
            painter.setPen(pen)
        else:
            painter.setPen(Qt.NoPen)
        fh, fv = getattr(obj, "flip_h", False), getattr(obj, "flip_v", False)
        # TikZ's "rounded corners=6pt", as the serializer writes it.
        path = _shapes.qt_path(effective_shape(obj), r,
                               radius=6.0 * self._font_scale,
                               points=getattr(obj, "points", None))
        if fh or fv:
            from PySide6.QtGui import QTransform
            cx, cy = r.center().x(), r.center().y()
            t = QTransform().translate(cx, cy).scale(
                -1 if fh else 1, -1 if fv else 1).translate(-cx, -cy)
            path = t.map(path)
        painter.drawPath(path)
        from .model import accent_band
        band = accent_band(obj)
        if band:
            x0, y0, x1, y1 = band
            if fh:
                x0, x1 = 1 - x1, 1 - x0
            if fv:
                y0, y1 = 1 - y1, 1 - y0
            painter.save()
            painter.setClipPath(path)
            painter.fillRect(QRectF(r.x() + x0 * r.width(),
                                    r.y() + y0 * r.height(),
                                    (x1 - x0) * r.width(),
                                    (y1 - y0) * r.height()),
                             QColor(obj.accent))
            painter.restore()
            p2 = QPen(painter.pen())
            painter.setBrush(Qt.NoBrush)
            painter.setPen(p2)
            painter.drawPath(path)
        if obj.text.strip() and not getattr(self, "_editing", False):
            self._paint_shape_text(painter, r)
        painter.restore()
        if self._ep is not None:
            self._paint_edit_points(painter)
        else:
            self._paint_selection(painter)

    # -- Edit Points (PowerPoint): drag the outline's corners -------------
    _ep = None                  # None, or the index of the dragged point
    pointsEdited = Signal()

    def editing_points(self) -> bool:
        return self._ep is not None

    def start_edit_points(self) -> None:
        """Black squares on every point of the (freeform) outline; drag
        one to move it. A click elsewhere or Esc ends it."""
        self._ep = -1
        self.setFlag(QGraphicsItem.ItemIsMovable, False)
        self.setFlag(QGraphicsItem.ItemIsFocusable, True)
        self.setSelected(True)
        self.setFocus()
        self.update()

    def finish_edit_points(self) -> None:
        if self._ep is None:
            return
        self._ep = None
        self._apply_lock()
        self.update()
        self.pointsEdited.emit()

    def _point_xy(self) -> list:
        """(index in obj.points, QPointF in item coords) of every point."""
        r = self._rect
        return [(i, QPointF(r.x() + p[0] * r.width(),
                            r.y() + p[1] * r.height()))
                for i, p in enumerate(self.obj.points)
                if list(p) != [-1.0, -1.0]]

    def _paint_edit_points(self, painter) -> None:
        painter.save()
        pen = QPen(QColor("#202020"), 1)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(QColor("black"))
        for _i, c in self._point_xy():
            painter.drawRect(QRectF(c.x() - 3, c.y() - 3, 6, 6))
        painter.restore()

    def mousePressEvent(self, event):
        if self._ep is None:
            return super().mousePressEvent(event)
        hits = [(i, (c - event.pos()).manhattanLength())
                for i, c in self._point_xy()]
        hits = [h for h in hits if h[1] <= 9]
        self._ep = min(hits, key=lambda h: h[1])[0] if hits else -1
        event.accept()

    def mouseMoveEvent(self, event):
        if self._ep is None:
            return super().mouseMoveEvent(event)
        if self._ep >= 0:
            r = self._rect
            p = event.pos()
            self.prepareGeometryChange()
            self.obj.points[self._ep] = [
                round((p.x() - r.x()) / r.width(), 5),
                round((p.y() - r.y()) / r.height(), 5)] \
                + list(self.obj.points[self._ep][2:3])
            self.update()
        event.accept()

    def mouseReleaseEvent(self, event):
        if self._ep is None:
            return super().mouseReleaseEvent(event)
        if self._ep >= 0:
            from . import freeform
            freeform.normalise(self.obj)          # the box fits again
            self.sync_from_model()
            self.geometryChanged.emit()
        self._ep = -1
        event.accept()

    def contextMenuEvent(self, event):
        """PowerPoint's Edit Points menu: on a point Delete Point, Smooth
        Point / Corner Point; on the outline Add Point."""
        if self._ep is None:
            return super().contextMenuEvent(event)
        from PySide6.QtWidgets import QMenu
        from . import freeform
        pos = event.pos()
        hits = [(i, (c - pos).manhattanLength()) for i, c in self._point_xy()]
        hits = [h for h in hits if h[1] <= 9]
        m = QMenu()
        pts = self.obj.points
        if hits:
            i = min(hits, key=lambda h: h[1])[0]
            smooth = len(pts[i]) > 2 and bool(pts[i][2])
            a_smooth = m.addAction("Smooth Point")
            a_smooth.setCheckable(True)
            a_smooth.setChecked(smooth)
            a_corner = m.addAction("Corner Point")
            a_corner.setCheckable(True)
            a_corner.setChecked(not smooth)
            m.addSeparator()
            a_del = m.addAction("Delete Point")
            a_del.setEnabled(freeform.can_delete(pts, i, self.obj.shape))
            got = m.exec(event.screenPos())
            if got is a_smooth:
                pts[i] = list(pts[i][:2]) + [1]
            elif got is a_corner:
                pts[i] = list(pts[i][:2])
            elif got is a_del:
                del pts[i]
            else:
                event.accept()
                return
        else:
            r = self._rect
            u = (pos.x() - r.x()) / max(r.width(), 1e-6)
            v = (pos.y() - r.y()) / max(r.height(), 1e-6)
            a_add = m.addAction("Add Point")
            if m.exec(event.screenPos()) is not a_add:
                event.accept()
                return
            freeform.add_point(self.obj, u, v, r.width() / max(r.height(),
                                                               1e-6))
        self.prepareGeometryChange()
        freeform.normalise(self.obj)
        self.sync_from_model()
        self.geometryChanged.emit()
        self.update()
        event.accept()

    def mouseDoubleClickEvent(self, event):
        if self._ep is not None:
            self.finish_edit_points()
            event.accept()
            return
        super().mouseDoubleClickEvent(event)

    def keyPressEvent(self, event):
        if self._ep is not None and event.key() in (
                Qt.Key_Escape, Qt.Key_Return, Qt.Key_Enter):
            self.finish_edit_points()
            event.accept()
            return
        super().keyPressEvent(event)

    def boundingRect(self) -> QRectF:
        r = super().boundingRect()
        if self._ep is not None:                 # points dragged outside
            r = r.adjusted(-400, -400, 400, 400)
        return r

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemSelectedHasChanged and not value \
                and self._ep is not None:
            self.finish_edit_points()
        return super().itemChange(change, value)

    def _paint_shape_text(self, painter, r):
        """The shape's text, centred in it (as the PDF's TikZ node) — or,
        with a text_rect, laid out as the text box it prints as."""
        from PySide6.QtGui import QTextDocument, QTextOption
        from .model import shape_label, shape_text_color
        obj = self.obj
        label = shape_label(obj)
        if label is not None:
            tr = obj.text_rect
            paint_text_in(painter, label,
                          QRectF(r.x() + tr[0] * r.width(),
                                 r.y() + tr[1] * r.height(),
                                 tr[2] * r.width(), tr[3] * r.height()),
                          self._font_scale)
            return
        doc = QTextDocument()
        f = canvas_font(max(4.0, obj.font_size * self._font_scale))
        doc.setDefaultFont(f)
        opt = QTextOption(Qt.AlignHCenter)
        opt.setWrapMode(QTextOption.WordWrap)
        doc.setDefaultTextOption(opt)
        doc.setDocumentMargin(0)
        col = shape_text_color(obj)
        doc.setDefaultStyleSheet(f"body {{ color: {col}; }}")
        doc.setHtml(f"<body style='color:{col}'>"
                    + latex_to_html(obj.text) + "</body>")
        doc.setTextWidth(r.width() * 0.86)
        h = doc.size().height()
        painter.translate(r.center().x() - r.width() * 0.43,
                          r.center().y() - h / 2)
        doc.drawContents(painter)


def paint_text_in(painter, obj, rect: QRectF, font_scale: float) -> None:
    """Paint text box *obj*'s text into *rect* exactly as a TextBoxItem
    lays it out (TeX's first baseline, spacing, bullets, vertical place)."""
    doc = QTextDocument()
    font_px, bullets = style_box_document(doc, obj, obj.text, font_scale)
    doc.setTextWidth(rect.width())
    shift = _first_baseline_shift(doc)
    valign = getattr(obj, "valign", "top")
    if valign in ("middle", "bottom"):
        spare = rect.height() - doc.size().height()
        if spare > 0:
            shift += spare / 2 if valign == "middle" else spare
    slack = doc.textWidth() - rect.width()
    dx = {"center": -slack / 2, "right": -slack}.get(obj.align, 0.0)
    painter.save()
    painter.translate(rect.topLeft() + QPointF(dx, shift))
    doc.drawContents(painter)
    _draw_bullets(painter, bullets, obj.font_pt, font_px)
    painter.restore()


def make_item(obj, page_w, page_h, gap=0.0, font_scale=FONT_SCALE) -> BoxItem:
    if isinstance(obj, SlideText):
        return TextBoxItem(obj, page_w, page_h, gap, font_scale)
    if isinstance(obj, SlideVideo):
        return VideoBoxItem(obj, page_w, page_h, gap, font_scale)
    if isinstance(obj, SlideTable):
        return TableBoxItem(obj, page_w, page_h, gap, font_scale)
    if isinstance(obj, SlideLine):
        return LineBoxItem(obj, page_w, page_h, gap, font_scale)
    if isinstance(obj, SlideShape):
        return ShapeBoxItem(obj, page_w, page_h, gap, font_scale)
    return PictureBoxItem(obj, page_w, page_h, gap, font_scale)


class SlideScene(QGraphicsScene):
    def __init__(self, aspect="169"):
        super().__init__()
        self.aspect = aspect
        self.page_color = "#FFFFFF"   # current slide background
        # Optional page backdrop: a rendered image of the page (e.g. the live
        # themed slide) drawn in place of the flat page colour. None = plain.
        self.backdrop = None
        self.gap = 0.0
        self.page_w = scene_width(aspect)
        self.page_h = SCENE_H
        # Drawing aids (toggled from the View menu).
        self.show_grid = False
        self.snap_grid = False
        self.snap_objects = False
        # PowerPoint's guides: the presentation's list of [axis, 0..1]
        # (Deck.guides, shared), shown and dragged while show_guides.
        self.draw_guides: list = []
        # Connection points shown while a line's end is dragged.
        self.connection_sites: list = []
        self.show_guides = False
        self.guide_cm = (16.0, 9.0)      # the slide's size, for the label
        self._guide_drag = None
        self.grid_frac = 0.025        # grid spacing as a fraction of the page
        # PowerPoint's smart guides: while a box is dragged it snaps to the
        # page's centre / edges and to other boxes' edges and centres, and
        # a dashed line shows what it lines up with.
        self.smart_guides = True
        self._guides: list[tuple[float, float, float, float]] = []
        self._set_rect()
        # A selected group's frame spans all its objects: repaint it when
        # the selection changes or a grouped object moves.
        self.selectionChanged.connect(self.update)

    # ---------------- smart guides ----------------
    _GUIDE_PX = 6.0                   # snap distance, scene px

    def _guide_targets(self, exclude):
        """(x targets, y targets): each (value, span start, span end) —
        the page's edges and centre lines, then every other box's edges
        and centre."""
        pw, ph = self.page_w, self.page_h
        xs = [(0.0, 0.0, ph), (pw / 2, 0.0, ph), (pw, 0.0, ph)]
        ys = [(0.0, 0.0, pw), (ph / 2, 0.0, pw), (ph, 0.0, pw)]
        if self.show_guides:
            for axis, f in self.draw_guides:
                if axis == "v":
                    xs.append((f * pw, 0.0, ph))
                else:
                    ys.append((f * ph, 0.0, pw))
        for it in self.items():
            if it is exclude or not isinstance(it, BoxItem) \
                    or not it.isVisible() or it.isSelected():
                continue
            try:
                pts = [it.mapToScene(p) for p in it.snap_local()]
            except RuntimeError:
                continue
            top = min(p.y() for p in pts)
            bot = max(p.y() for p in pts)
            left = min(p.x() for p in pts)
            right = max(p.x() for p in pts)
            for p in pts:
                xs.append((p.x(), top, bot))
                ys.append((p.y(), left, right))
        return xs, ys

    @staticmethod
    def _best(values, targets, thr):
        """The shift (or None) that brings one of *values* onto the nearest
        target within *thr*."""
        best = None
        for v in values:
            for t, _a, _b in targets:
                d = t - v
                if abs(d) < thr and (best is None or abs(d) < abs(best)):
                    best = d
        return best

    def smart_rect(self, rect: QRectF, exclude=None, move=True,
                   edges=("l", "c", "r", "t", "m", "b"),
                   points=None) -> QRectF:
        """Snap *rect* (scene coords) to the guides and remember the lines
        to draw. *move*: shift the whole rect; else (a resize) move only
        the dragged *edges*."""
        self._guides = []
        if not self.smart_guides:
            return rect
        thr = self._GUIDE_PX
        xs_t, ys_t = self._guide_targets(exclude)
        r = QRectF(rect)
        xv = {"l": r.left(), "c": r.center().x(), "r": r.right()}
        yv = {"t": r.top(), "m": r.center().y(), "b": r.bottom()}
        if move and points:
            # The moving object's own corners and side middles (a turned
            # triangle's three corners, not its box).
            xs_v = [p.x() for p in points]
            ys_v = [p.y() for p in points]
        else:
            xs_v = [xv[k] for k in xv if k in edges]
            ys_v = [yv[k] for k in yv if k in edges]
        dx = self._best(xs_v, xs_t, thr)
        dy = self._best(ys_v, ys_t, thr)
        if move:
            r.translate(dx or 0.0, dy or 0.0)
        else:
            if dx is not None:
                if "l" in edges:
                    r.setLeft(r.left() + dx)
                if "r" in edges:
                    r.setRight(r.right() + dx)
            if dy is not None:
                if "t" in edges:
                    r.setTop(r.top() + dy)
                if "b" in edges:
                    r.setBottom(r.bottom() + dy)
        # Every target the snapped box now lines up with gets its line.
        if move and points:
            sh = QPointF(dx or 0.0, dy or 0.0)
            moved = [p + sh for p in points]
            for v in {p.x() for p in moved}:
                for t, a, b in xs_t:
                    if abs(t - v) < 0.5:
                        ys_ = [p.y() for p in moved]
                        self._guides.append((t, min(a, min(ys_)), t,
                                             max(b, max(ys_))))
            for v in {p.y() for p in moved}:
                for t, a, b in ys_t:
                    if abs(t - v) < 0.5:
                        xs_ = [p.x() for p in moved]
                        self._guides.append((min(a, min(xs_)), t,
                                             max(b, max(xs_)), t))
            self.update()
            return r
        for v in (r.left(), r.center().x(), r.right()):
            for t, a, b in xs_t:
                if abs(t - v) < 0.5:
                    self._guides.append((t, min(a, r.top()), t,
                                         max(b, r.bottom())))
        for v in (r.top(), r.center().y(), r.bottom()):
            for t, a, b in ys_t:
                if abs(t - v) < 0.5:
                    self._guides.append((min(a, r.left()), t,
                                         max(b, r.right()), t))
        self.update()
        return r

    _multi_start = None
    # Ctrl / Cmd (or Alt) held when a drag ends: leave a copy behind.
    # [(object, x, y) where it was before the drag].
    duplicateDragged = Signal(list)

    def mousePressEvent(self, event):
        # A guide is dragged when the press is on it and not on a box.
        g = self._guide_at(event.scenePos())
        if g is not None and event.button() == Qt.LeftButton and not any(
                isinstance(it, BoxItem) and it.isSelected()
                for it in self.items(event.scenePos())):
            if event.modifiers() & (Qt.ControlModifier | Qt.AltModifier):
                self.draw_guides.append(list(self.draw_guides[g]))
                g = len(self.draw_guides) - 1      # Ctrl-drag: a copy
            self._guide_drag = g
            event.accept()
            return
        super().mousePressEvent(event)
        sel = [it for it in self.selectedItems() if isinstance(it, BoxItem)]
        # Ctrl-click on an unselected box selects it only on release: the
        # box under the mouse is being dragged all the same.
        g = self.mouseGrabberItem()
        if isinstance(g, BoxItem) and g not in sel:
            sel.append(g)
        self._press_pos = {it: QPointF(it.pos()) for it in sel}
        self._press_model = [(it.obj, it.obj.x, it.obj.y) for it in sel
                             if hasattr(it.obj, "x")]

    def mouseMoveEvent(self, event):
        if self._guide_drag is not None:
            g = self.draw_guides[self._guide_drag]
            p = event.scenePos()
            g[1] = round(p.x() / self.page_w if g[0] == "v"
                         else p.y() / self.page_h, 4)
            self.update()
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._guide_drag is not None:
            g = self.draw_guides[self._guide_drag]
            self._guide_drag = None
            if not 0.0 <= g[1] <= 1.0:            # dragged off: removed
                self.draw_guides.remove(g)
            self.update()
            self.guidesChanged.emit()
            event.accept()
            return
        super().mouseReleaseEvent(event)
        start = getattr(self, "_press_model", None) or []
        self._press_pos = {}
        self._press_model = []
        if not (event.modifiers() & (Qt.ControlModifier | Qt.AltModifier
                                     | Qt.MetaModifier)):
            return
        moved = [(o, x, y) for o, x, y in start
                 if abs(o.x - x) > 1e-4 or abs(o.y - y) > 1e-4]
        if moved:
            self.duplicateDragged.emit(moved)

    def snap_selection(self, item, value: QPointF) -> QPointF:
        """A group (or several selected boxes) dragged together snaps as
        ONE box: the union of their rectangles lines up with the page's
        centre and edges and the other boxes, as a single box does. Every
        selected item gets the same correction, so they stay together."""
        sel = [it for it in self.selectedItems() if isinstance(it, BoxItem)]
        start = self._multi_start
        if start is None or item not in start[0] \
                or set(start[0]) != set(sel):
            pos0 = {it: QPointF(it.pos()) for it in sel}
            union = QRectF()
            for it in sel:
                union = union.united(it.scene_rect())
            start = self._multi_start = (pos0, union)
        pos0, union = start
        raw = value - pos0[item]
        moved = union.translated(raw)
        snapped = self.smart_rect(moved, exclude=item)
        return value + (snapped.topLeft() - moved.topLeft())

    def clear_guides(self):
        if self._guides:
            self._guides = []
            self.update()

    # -- PowerPoint's guides ---------------------------------------
    guidesChanged = Signal()

    def _guide_at(self, pos: QPointF, tol: float = 5.0):
        """Index of the guide under *pos* (scene px), or None."""
        if not self.show_guides:
            return None
        for i, (axis, f) in enumerate(self.draw_guides):
            d = abs(pos.x() - f * self.page_w) if axis == "v" \
                else abs(pos.y() - f * self.page_h)
            if d <= tol:
                return i
        return None

    def _paint_draw_guides(self, painter) -> None:
        if not self.show_guides or not self.draw_guides:
            return
        painter.save()
        pen = QPen(QColor("#8A8A8A"), 0, Qt.DashLine)
        pen.setCosmetic(True)
        painter.setPen(pen)
        pw, ph = self.page_w, self.page_h
        for axis, f in self.draw_guides:
            if axis == "v":
                painter.drawLine(QPointF(f * pw, -ph), QPointF(f * pw, 2 * ph))
            else:
                painter.drawLine(QPointF(-pw, f * ph), QPointF(2 * pw, f * ph))
        if self._guide_drag is not None:
            axis, f = self.draw_guides[self._guide_drag]
            cm = (f - 0.5) * (self.guide_cm[0] if axis == "v"
                              else self.guide_cm[1])
            text = f"{abs(cm):.2f}"
            painter.setPen(QColor("#202020"))
            p = (QPointF(f * pw + 6, 14) if axis == "v"
                 else QPointF(6, f * ph - 6))
            painter.drawText(p, text)
        painter.restore()

    def drawForeground(self, painter, rect):
        super().drawForeground(painter, rect)
        self._paint_group_frames(painter)
        self._paint_draw_guides(painter)
        if self.connection_sites:
            painter.save()
            painter.setRenderHint(QPainter.Antialiasing, True)
            pen = QPen(QColor("#2B579A"), 1)
            pen.setCosmetic(True)
            painter.setPen(pen)
            painter.setBrush(QColor("white"))
            for c in self.connection_sites:
                painter.drawEllipse(c, 4.0, 4.0)
            painter.restore()
        if not self._guides:
            return
        painter.save()
        pen = QPen(QColor("#E8582A"), 0, Qt.DashLine)
        pen.setCosmetic(True)
        painter.setPen(pen)
        for x1, y1, x2, y2 in self._guides:
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        painter.restore()

    def group_rects(self) -> dict:
        """{group id: scene rect} for every selected group: the region
        spanning all its objects, as PowerPoint frames a group."""
        sel = {getattr(getattr(i, "obj", None), "group", 0)
               for i in self.selectedItems()} - {0}
        out = {}
        if not sel:
            return out
        for it in self.items():
            gid = getattr(getattr(it, "obj", None), "group", 0)
            if gid not in sel:
                continue
            r = getattr(it, "_rect", None)
            r = it.mapRectToScene(r) if r is not None \
                else it.sceneBoundingRect()
            out[gid] = out[gid].united(r) if gid in out else r
        return out

    def _paint_group_frames(self, painter):
        rects = self.group_rects()
        if not rects:
            return
        painter.save()
        pen = QPen(QColor(SEL_FRAME), 0)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        for r in rects.values():
            r = r.adjusted(-4, -4, 4, 4)
            painter.drawRect(r)
            for c in (r.topLeft(), r.topRight(), r.bottomLeft(),
                      r.bottomRight(), QPointF(r.center().x(), r.top()),
                      QPointF(r.center().x(), r.bottom()),
                      QPointF(r.left(), r.center().y()),
                      QPointF(r.right(), r.center().y())):
                paint_handle(painter, c)
        painter.restore()

    # PowerPoint's grid: square cells of grid_cm, the slide's real width
    # in cm from page_cm() (set by the window). On the canvas only.
    grid_cm = 0.0
    page_cm = None

    def grid_step(self):
        if self.grid_cm > 0 and self.page_cm is not None:
            w_cm = self.page_cm()
            if w_cm > 0:
                s = self.grid_cm / w_cm * self.page_w
                return s, s
        return self.grid_frac * self.page_w, self.grid_frac * self.page_h

    def snap_point(self, pt, exclude=None):
        """Snap a scene point to the grid and/or nearby object key points
        (corners / centres / line ends), whichever is closer. No-op unless a
        snap mode is on."""
        if not (self.snap_grid or self.snap_objects):
            return pt
        x, y = pt.x(), pt.y()
        thr = 9.0
        nx, ny = x, y
        bdx = bdy = thr
        if self.snap_objects:
            for it in self.items():
                if it is exclude or not isinstance(it, BoxItem):
                    continue
                try:
                    kps = it.key_points()
                except RuntimeError:
                    continue
                for kp in kps:
                    if abs(kp.x() - x) < bdx:
                        nx, bdx = kp.x(), abs(kp.x() - x)
                    if abs(kp.y() - y) < bdy:
                        ny, bdy = kp.y(), abs(kp.y() - y)
        if self.snap_grid:
            gx, gy = self.grid_step()
            cx, cy = round(x / gx) * gx, round(y / gy) * gy
            if bdx >= thr and abs(cx - x) < thr:
                nx = cx
            if bdy >= thr and abs(cy - y) < thr:
                ny = cy
        return QPointF(nx, ny)

    def page_rect(self) -> QRectF:
        """The slide page itself (white area), independent of the scene rect
        which extends into a grey pasteboard so objects can be dragged off
        the slide."""
        return QRectF(0, 0, self.page_w, self.page_h)

    def _set_rect(self):
        # Surround the page with a generous pasteboard so a box / tool can be
        # parked outside the slide (it just won't render in the PDF). The view
        # still fits the page, so the pasteboard only appears when you drag
        # something out or zoom away.
        mx, my = 0.6 * self.page_w, 0.6 * self.page_h
        self.setSceneRect(-mx, -my, self.page_w + 2 * mx, self.page_h + 2 * my)

    def set_aspect(self, aspect):
        self.aspect = aspect
        self.page_w = scene_width(aspect)
        self.page_h = SCENE_H
        self._set_rect()

    def set_page(self, page_w, page_h, gap):
        self.page_w = page_w
        self.page_h = page_h
        self.gap = gap
        self._set_rect()

    def drawBackground(self, painter, rect):
        # Fill the whole exposed area (incl. the margins beyond the page)
        # with grey "desk", then lay the white page on top with a soft
        # shadow and a thin edge. Done here — not via the view's
        # backgroundBrush — because setting that brush stops the view from
        # ever calling this, leaving the page unpainted.
        # PowerPoint's light grey desk (near-black on the dark theme), with
        # a soft shadow under the slide.
        from . import desk
        painter.fillRect(rect, desk.desk_color())
        r = self.page_rect()
        views = self.views()
        zoom = views[0].transform().m11() if views else 1.0
        desk.paint_shadow(painter, r, 1.0 / zoom if zoom > 0 else 1.0)
        bd = getattr(self, "backdrop", None)
        if bd is not None and not bd.isNull():
            # A pre-rendered image of the themed page sits under the objects.
            painter.fillRect(r, QColor("#FFFFFF"))
            painter.save()
            painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
            painter.drawPixmap(r, bd, QRectF(bd.rect()))
            painter.restore()
        else:
            painter.fillRect(r, QColor(self.page_color or "#FFFFFF"))
        if self.show_grid:
            gx, gy = self.grid_step()
            painter.setPen(QPen(QColor(0, 0, 0, 28), 0))
            x = 0.0
            while x <= self.page_w + 0.5:
                painter.drawLine(QPointF(x, 0), QPointF(x, self.page_h))
                x += gx
            y = 0.0
            while y <= self.page_h + 0.5:
                painter.drawLine(QPointF(0, y), QPointF(self.page_w, y))
                y += gy
        if self.gap > 0:
            # Dashed guide showing the content "safe area".
            g = self.gap
            guide = QRectF(g * self.page_w, g * self.page_h,
                           (1 - 2 * g) * self.page_w, (1 - 2 * g) * self.page_h)
            painter.setPen(QPen(QColor(120, 160, 210), 0, Qt.DashLine))
            painter.drawRect(guide)


_IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".pdf",
               ".wmf", ".emf")
# File-dialog filter for pictures (Windows metafiles are converted).
IMAGE_FILTER = ("Images (*.png *.jpg *.jpeg *.pdf *.gif *.bmp *.webp "
                "*.wmf *.emf)")


def _dropped_image(mime) -> str | None:
    """A dropped/pasted image file's path — a WMF/EMF is converted to a
    PNG first (see metafile.py)."""
    if mime is not None and mime.hasUrls():
        for url in mime.urls():
            if url.isLocalFile() and url.toLocalFile().lower().endswith(_IMAGE_EXTS):
                from .metafile import ensure_raster
                return ensure_raster(url.toLocalFile()) or None
    return None


_VIDEO_EXTS = (".mp4", ".m4v", ".mov", ".avi", ".mkv", ".webm", ".wmv")


def _dropped_video(mime) -> str | None:
    """A dropped video file's path."""
    if mime is not None and mime.hasUrls():
        for url in mime.urls():
            if url.isLocalFile() and \
                    url.toLocalFile().lower().endswith(_VIDEO_EXTS):
                return url.toLocalFile()
    return None


# The header band along the top of the slide (beamer's headline, about
# 3.8ex of beamer's 11 pt on the page) — fraction of the slide height.
HEADER_BAND = 0.06


def furniture_slot(fx: float, fy: float):
    """Which header / footer box of the slide a point (fractions of the
    slide) is on — "date", "footer", "number" (PowerPoint's footer boxes,
    where serializer places them) or "header" (the band along the top) —
    with that box's rect in slide fractions, or None."""
    from .serializer import PPT_FOOTER_H, PPT_FOOTER_SLOTS, PPT_FOOTER_Y
    if not (0.0 <= fx <= 1.0 and 0.0 <= fy <= 1.0):
        return None
    if PPT_FOOTER_Y - 0.01 <= fy <= PPT_FOOTER_Y + PPT_FOOTER_H + 0.01:
        for name, x, w, _align in PPT_FOOTER_SLOTS:
            if x <= fx <= x + w:
                return name, QRectF(x, PPT_FOOTER_Y, w, PPT_FOOTER_H)
    if fy <= HEADER_BAND and 0.02 <= fx <= 0.98:
        return "header", QRectF(0.02, 0.0, 0.96, HEADER_BAND)
    return None


class SlideView(QGraphicsView):
    """Canvas view with mouse-wheel zoom (zoom around the cursor) and
    drag-and-drop of image files. Plain fit-to-window is the default;
    scrolling the wheel switches to free zoom, and fit_to_window() snaps
    back."""

    _MIN = 0.1
    _MAX = 12.0

    imageDropped = Signal(str, QPointF)   # (local path, scene position)
    videoDropped = Signal(str, QPointF)
    deleteRequested = Signal()            # Delete pressed with a selection
    # Arrow keys with a selection: (dx, dy, fine) — Alt / Ctrl for a hair.
    nudgeRequested = Signal(int, int, bool)
    # A stroke drawn in Scribble / Freeform mode: (scene points, mode).
    strokeDrawn = Signal(list, str)
    contextMenuRequested = Signal(object, object)   # (globalPos, scenePos)
    zoomChanged = Signal()                # zoomed, or fitted to the window
    # A header / footer box double-clicked: ("date" | "footer" | "number"
    # | "header", its rect in slide fractions).
    furnitureDoubleClicked = Signal(str, object)

    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self.setMouseTracking(True)
        self._hover_slot = None
        self.setRenderHint(QPainter.Antialiasing, True)
        self.setRenderHint(QPainter.TextAntialiasing, True)
        self.setRenderHint(QPainter.SmoothPixmapTransform, True)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QGraphicsView.AnchorViewCenter)
        self.setAcceptDrops(True)
        self.fit_mode = True
        # Drawing on the slide (Draw ▸ Scribble / Freeform): "" = off.
        self.draw_mode = ""
        self._stroke: list[QPointF] = []

    # -- drawing with the mouse, as PowerPoint's Scribble / Freeform -----
    def set_draw_mode(self, mode: str) -> None:
        """Start ("scribble" / "freeform") or stop ("") drawing: the next
        drag on the slide draws; Esc cancels."""
        self.draw_mode = mode
        self._stroke = []
        self.viewport().setCursor(Qt.CrossCursor if mode else Qt.ArrowCursor)
        self.setDragMode(QGraphicsView.NoDrag)
        self.viewport().update()

    def _draw_press(self, event) -> bool:
        if not self.draw_mode or event.button() != Qt.LeftButton:
            return False
        self._stroke = [self.mapToScene(event.position().toPoint())]
        event.accept()
        return True

    def _draw_move(self, event) -> bool:
        if not self.draw_mode:
            return False
        if self._stroke and event.buttons() & Qt.LeftButton:
            p = self.mapToScene(event.position().toPoint())
            if (p - self._stroke[-1]).manhattanLength() >= 1.5:
                self._stroke.append(p)
                self.viewport().update()
        event.accept()
        return True

    def _draw_release(self, event) -> bool:
        if not self.draw_mode:
            return False
        stroke, mode = self._stroke, self.draw_mode
        self.set_draw_mode("")             # one drawing, as PowerPoint
        if len(stroke) >= 2:
            self.strokeDrawn.emit(stroke, mode)
        event.accept()
        return True

    def mousePressEvent(self, event):
        if self._draw_press(event):
            return
        # Alt+click cycles selection down through overlapping boxes, so a
        # shape hidden under a text box can still be picked (the topmost box
        # otherwise swallows every click).
        if event.button() == Qt.LeftButton \
                and (event.modifiers() & Qt.AltModifier) and self.scene():
            sp = self.mapToScene(event.position().toPoint())
            stack = [it for it in self.scene().items(sp)
                     if isinstance(it, BoxItem)]   # topmost first
            if stack:
                cur = [it for it in stack if it.isSelected()]
                nxt = (stack[(stack.index(cur[0]) + 1) % len(stack)]
                       if cur else stack[0])
                self.scene().clearSelection()
                nxt.setSelected(True)
                event.accept()
                return
        super().mousePressEvent(event)

    def _slot_at(self, pos):
        """The header / footer box under a view point, when no object of
        the slide is there."""
        sc = self.scene()
        if sc is None or not hasattr(sc, "page_rect"):
            return None
        sp = self.mapToScene(pos)
        if any(isinstance(it, BoxItem) or it.isWidget()
               for it in sc.items(sp)):
            return None
        r = sc.page_rect()
        if r.width() <= 0 or r.height() <= 0:
            return None
        return furniture_slot((sp.x() - r.x()) / r.width(),
                              (sp.y() - r.y()) / r.height())

    def mouseDoubleClickEvent(self, event):
        # PowerPoint: double-click a footer (or the header) to change it.
        if event.button() == Qt.LeftButton:
            slot = self._slot_at(event.position().toPoint())
            if slot is not None:
                self.furnitureDoubleClicked.emit(slot[0], slot[1])
                event.accept()
                return
        super().mouseDoubleClickEvent(event)

    def mouseReleaseEvent(self, event):
        if self._draw_release(event):
            return
        super().mouseReleaseEvent(event)

    def mouseMoveEvent(self, event):
        if self._draw_move(event):
            return
        super().mouseMoveEvent(event)
        slot = (self._slot_at(event.position().toPoint())
                if not event.buttons() else None)
        name = slot[0] if slot else None
        if name != (self._hover_slot[0] if self._hover_slot else None):
            self._hover_slot = slot
            tips = {"date": "Date — double-click to change it",
                    "footer": "Footer — double-click to change it",
                    "number": "Slide number — double-click to change it",
                    "header": "Header — double-click to change it"}
            self.viewport().setToolTip(tips.get(name, ""))
            self.viewport().update()

    def leaveEvent(self, event):
        if self._hover_slot is not None:
            self._hover_slot = None
            self.viewport().update()
        super().leaveEvent(event)

    def drawForeground(self, painter, rect):
        super().drawForeground(painter, rect)
        if self._stroke and len(self._stroke) > 1:
            painter.save()
            painter.setRenderHint(QPainter.Antialiasing, True)
            pen = QPen(QColor("#2B579A"), 2)
            pen.setCosmetic(True)
            pen.setCapStyle(Qt.RoundCap)
            pen.setJoinStyle(Qt.RoundJoin)
            painter.setPen(pen)
            from PySide6.QtGui import QPolygonF
            pts = list(self._stroke)
            if self.draw_mode == "freeform":
                pts.append(pts[0])
            painter.drawPolyline(QPolygonF(pts))
            painter.restore()
        # The hovered header / footer box, outlined as PowerPoint shows a
        # placeholder.
        sc = self.scene()
        if self._hover_slot is None or sc is None:
            return
        pr = sc.page_rect()
        f = self._hover_slot[1]
        box = QRectF(pr.x() + f.x() * pr.width(),
                     pr.y() + f.y() * pr.height(),
                     f.width() * pr.width(), f.height() * pr.height())
        painter.save()
        pen = QPen(QColor("#8a8a8a"), 0, Qt.DashLine)
        pen.setCosmetic(True)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)
        painter.drawRect(box)
        painter.restore()

    def keyPressEvent(self, event):
        if self.draw_mode and event.key() == Qt.Key_Escape:
            self.set_draw_mode("")                 # cancel the drawing
            event.accept()
            return
        # Delete the selected object — but NOT while editing text: then the
        # inline editor is the scene's focus item and must get Delete itself.
        if event.key() == Qt.Key_Delete and self.scene() \
                and self.scene().selectedItems() \
                and self.scene().focusItem() is None:
            self.deleteRequested.emit()
            event.accept()
            return
        arrows = {Qt.Key_Left: (-1, 0), Qt.Key_Right: (1, 0),
                  Qt.Key_Up: (0, -1), Qt.Key_Down: (0, 1)}
        if event.key() in arrows and self.scene() \
                and self.scene().selectedItems() \
                and self.scene().focusItem() is None:
            dx, dy = arrows[event.key()]
            fine = bool(event.modifiers() & (Qt.AltModifier
                                             | Qt.ControlModifier
                                             | Qt.MetaModifier))
            self.nudgeRequested.emit(dx, dy, fine)
            event.accept()
            return
        super().keyPressEvent(event)

    def dragEnterEvent(self, event):
        md = event.mimeData()
        if _dropped_video(md) or _dropped_image(md):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        md = event.mimeData()
        if _dropped_video(md) or _dropped_image(md):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        video = _dropped_video(event.mimeData())
        if video:
            self.videoDropped.emit(
                video, self.mapToScene(event.position().toPoint()))
            event.acceptProposedAction()
            return
        path = _dropped_image(event.mimeData())
        if path:
            scene_pos = self.mapToScene(event.position().toPoint())
            self.imageDropped.emit(path, scene_pos)
            event.acceptProposedAction()
        else:
            super().dropEvent(event)

    def contextMenuEvent(self, event):
        scene_pos = self.mapToScene(event.pos())
        self.contextMenuRequested.emit(event.globalPos(), scene_pos)
        event.accept()

    def wheelEvent(self, event):
        delta = event.angleDelta().y()
        if delta == 0:
            return
        factor = 1.15 if delta > 0 else 1 / 1.15
        scale = self.transform().m11() * factor
        if scale < self._MIN or scale > self._MAX:
            event.accept()
            return
        self.fit_mode = False
        self.scale(factor, factor)
        event.accept()

    def zoom_by(self, factor):
        scale = self.transform().m11() * factor
        if self._MIN <= scale <= self._MAX:
            self.fit_mode = False
            self.scale(factor, factor)
            self.zoomChanged.emit()

    def resizeEvent(self, event):
        # Dragging the PDF frame's splitter resizes only this view, not the
        # window: keep the slide fitted then too.
        super().resizeEvent(event)
        if self.fit_mode:
            self.fit_to_window()

    def fit_to_window(self):
        scene = self.scene()
        if scene is not None:
            # Fit the slide page (not the wider pasteboard) so the slide stays
            # the focus; the grey margins appear only on zoom-out / drag-out.
            rect = (scene.page_rect() if hasattr(scene, "page_rect")
                    else scene.sceneRect())
            self.fitInView(rect, Qt.KeepAspectRatio)
            self.fit_mode = True
            self.zoomChanged.emit()


def thumbnail_dpr() -> float:
    """Pixel density for thumbnails: the screen's, and never below 2 — a
    supersampled thumbnail keeps small text readable even on 1x screens."""
    from PySide6.QtGui import QGuiApplication
    screen = QGuiApplication.primaryScreen()
    return max(2.0, screen.devicePixelRatio() if screen else 1.0)


def render_thumbnail(slide: Slide, deck, width_px: int = 160,
                     backdrop: QPixmap | None = None,
                     dpr: float | None = None,
                     with_master: bool = False) -> QPixmap:
    """Render *slide* to a small pixmap for the navigator — reuses the
    same item painting as the live canvas so the thumbnail matches.
    *backdrop* is the slide's themed page, drawn under the objects. The
    pixmap is *width_px* logical pixels wide, rendered at *dpr* (default
    thumbnail_dpr()) so it is sharp on high-resolution screens."""
    pw, ph, fs = page_size_px(deck.aspect, deck.page_w_cm, deck.page_h_cm)
    scene = SlideScene(deck.aspect)
    scene.set_page(pw, ph, deck.gap)
    from .model import theme_colours, backdrop_of
    under, lay_bg = backdrop_of(deck, slide) if with_master else ([], "")
    scene.page_color = slide.bg or lay_bg or theme_colours(deck)["bg"]
    if backdrop is not None and (slide.bg or lay_bg):
        backdrop = None     # the slide / layout colour wins over the theme
    scene.backdrop = backdrop
    scene.thumbnail = True
    # the master's and layout's furniture first, as the PDF draws it
    for obj in list(under) + list(slide.objects):
        item = make_item(obj, pw, ph, deck.gap, fs)
        item.setSelected(False)
        scene.addItem(item)
    dpr = dpr or thumbnail_dpr()
    height_px = int(width_px * ph / pw)
    pm = QPixmap(int(round(width_px * dpr)), int(round(height_px * dpr)))
    pm.setDevicePixelRatio(dpr)
    pm.fill(QColor("#FFFFFF"))
    painter = QPainter(pm)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setRenderHint(QPainter.TextAntialiasing, True)
    painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
    scene.render(painter, QRectF(0, 0, width_px, height_px), scene.page_rect())
    painter.end()
    return pm
