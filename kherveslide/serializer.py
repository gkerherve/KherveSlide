"""Serialize a WYSIWYG :class:`~kherveslide.model.Deck` to LaTeX.

Absolute placement uses the ``textpos`` package in ``absolute,overlay``
mode. The grid modules are bound to the whole slide::

    \\setlength{\\TPHorizModule}{\\paperwidth}
    \\setlength{\\TPVertModule}{\\paperheight}
    \\textblockorigin{0pt}{0pt}

so the model's ``0..1`` fractions drop straight into the (unstarred)
``textblock`` whose width and coordinates are both in module units::

    \\begin{textblock}{<w>}(<x>,<y>)   % w,x,y are fractions of the slide
        ...
    \\end{textblock}

A box at ``x=0.25`` sits a quarter across, ``w=0.5`` is half the slide
wide — exactly what the canvas drew. Frames are ``[plain]`` so the
theme's title bars / headlines / footlines don't fight the absolute
layout; the user composes the slide entirely from boxes.
"""
from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path

from . import fonts as _fonts
from . import image_effects as _image_effects
from . import shapes as _shapes
from .model import (
    Deck, Slide, SlideText, SlidePicture, SlideTable, SlideLine, SlideShape,
    SlideVideo, blend_over_white, line_path, TABLE_HEADER_BG, TABLE_HEADER_FG,
    TABLE_RULE, TABLE_CAPTION_FG, theme_colours, callout_kind, callout_color,
    accent_band,
    callout_title, backdrop_of,
)


def _hex_to_rgb_arg(hex_color: str) -> str:
    h = (hex_color or "").lstrip("#").strip()
    if len(h) != 6:
        return ""
    try:
        int(h, 16)
    except ValueError:
        return ""
    return h.upper()


_ASPECT_OPTS = {
    "169": "aspectratio=169",
    "1610": "aspectratio=1610",
    "43": "",            # beamer's native default
    "32": "aspectratio=32",
    "54": "aspectratio=54",
    "141": "aspectratio=141",
}


def _fmt(v: float) -> str:
    """Trim a fraction to 4 dp without trailing zeros."""
    return f"{v:.4f}".rstrip("0").rstrip(".") or "0"


def _is_struct_line(line: str) -> bool:
    s = line.lstrip()
    return (s.startswith("\\begin{") or s.startswith("\\end{")
            or s.startswith("\\item"))


def _apply_linebreaks(body: str) -> str:
    """Turn a user line break (Enter → newline between two plain text lines)
    into a LaTeX ``\\\\`` so it shows on a new line. An empty line between
    text lines becomes a visible blank line (``\\mbox{}``), as the canvas
    draws it — a bare blank line would only be a paragraph break with no
    gap. itemize/enumerate structure lines are left untouched."""
    lines = body.split("\n")
    if len(lines) <= 1:
        return body

    def plain(ln):
        return bool(ln.strip()) and not _is_struct_line(ln)

    # Empty lines inside a run of plain text are real (blank) lines.
    filled = list(lines)
    for i, ln in enumerate(lines):
        if ln.strip():
            continue
        before = next((x for x in reversed(lines[:i]) if x.strip()), "")
        after = next((x for x in lines[i + 1:] if x.strip()), "")
        if plain(before) and plain(after):
            filled[i] = "\\mbox{}"
    out = [filled[0]]
    for prev, cur in zip(filled, filled[1:]):
        out.append((" \\\\\n" if plain(prev) and plain(cur) else "\n") + cur)
    return "".join(out)


def _styled_text(obj: SlideText) -> str:
    """The inner (font/colour/weight/alignment-styled) content of a text
    box, sized to the block width."""
    body = _apply_linebreaks(obj.text or "")
    if obj.bold:
        body = f"\\textbf{{{body}}}"
    if obj.italic:
        body = f"\\textit{{{body}}}"
    color = _hex_to_rgb_arg(obj.color)
    if color and color != "000000":
        body = f"\\textcolor[HTML]{{{color}}}{{{body}}}"
    fam = _fonts.latex(getattr(obj, "font_family", ""))
    # Justify is TeX's own default: no ragged command at all.
    align_cmd = {"center": "\\centering", "right": "\\raggedleft",
                 "left": "\\raggedright", "justify": ""}.get(
                     obj.align, "\\raggedright")
    spacing = max(0.5, float(getattr(obj, "line_spacing", 1.0) or 1.0))
    lead = int(round(obj.font_pt * 1.2 * spacing))
    sized = f"\\fontsize{{{obj.font_pt}}}{{{lead}}}\\selectfont"
    cs = float(getattr(obj, "char_spacing", 0.0) or 0.0)
    if cs:
        # Character spacing: XeTeX (tectonic's engine) puts a kern between
        # every two letters; local to the box's group.
        sized += ("\\XeTeXinterchartokenstate=1"
                  f"\\XeTeXinterchartoks 0 0 {{\\kern{_fmt(cs)}pt}}")
    cols = int(getattr(obj, "columns", 1) or 1)
    if cols > 1:
        body = f"\\begin{{multicols}}{{{cols}}}{body}\\end{{multicols}}"
    return f"{align_cmd}{fam}{sized} {body}"


def _text_layout(obj: SlideText, content: str) -> str:
    """Align Text (top / middle / bottom in the box) and Text Direction
    (rotated 90 / 270 degrees), around the box's styled content."""
    tdir = getattr(obj, "text_dir", "horz")
    valign = getattr(obj, "valign", "top")
    height = f"{_fmt(obj.h)}\\TPVertModule"
    if tdir in ("rot90", "rot270"):
        # The text runs along the box's height; the box's width becomes
        # the rotated text's height.
        pos = {"middle": "c", "bottom": "b"}.get(valign, "t")
        inner = (f"\\parbox[b][{_fmt(obj.w)}\\TPHorizModule][{pos}]"
                 f"{{{height}}}{{{content}\\par}}")
        angle = "90" if tdir == "rot90" else "-90"
        return f"\\rotatebox{{{angle}}}{{{inner}}}"
    if valign in ("middle", "bottom"):
        pos = "c" if valign == "middle" else "b"
        return (f"\\parbox[t][{height}][{pos}]{{\\linewidth}}"
                f"{{\\vspace{{0pt}}{content}\\par}}")
    return content


# Coloured beamer blocks take their title as {title}; theorem-like
# environments (built into beamer) take it as [title].
_BLOCK_ENVS = {"block", "alertblock", "exampleblock"}
_THEOREM_ENVS = {"theorem", "definition", "corollary", "lemma", "example",
                 "proof", "fact"}
_ALL_BLOCK_ENVS = _BLOCK_ENVS | _THEOREM_ENVS


_NOTE_ESC = {"\\": "\\textbackslash{}", "{": "\\{", "}": "\\}",
             "$": "\\$", "&": "\\&", "#": "\\#", "%": "\\%",
             "_": "\\_", "^": "\\^{}", "~": "\\~{}"}


def _note_escape(text: str) -> str:
    """Plain speaker-note text made safe for LaTeX."""
    return "".join(_NOTE_ESC.get(ch, ch) for ch in text)


def _text_inner(obj: SlideText) -> str:
    content = _styled_text(obj)
    if not getattr(obj, "block", ""):
        content = _text_layout(obj, content)
    block = getattr(obj, "block", "")
    title = getattr(obj, "block_title", "") or ""
    if callout_kind(obj):
        # kTeX's Box: a titled tcolorbox in the box's colour.
        c = callout_color(obj).lstrip("#")
        t = callout_title(obj)
        content = (f"\\definecolor{{ksBox}}{{HTML}}{{{c}}}"
                   "\\begin{tcolorbox}[enhanced,colback=ksBox!7!white,"
                   "colframe=ksBox,coltitle=white,fonttitle=\\bfseries,"
                   f"title={{{t}}},arc=2pt,boxrule=0.8pt,left=6pt,right=6pt]"
                   f"{content}\\end{{tcolorbox}}")
    elif block in _BLOCK_ENVS:
        content = f"\\begin{{{block}}}{{{title}}}{content}\\end{{{block}}}"
    elif block in _THEOREM_ENVS:
        arg = f"[{title}]" if title else ""
        content = f"\\begin{{{block}}}{arg}{content}\\end{{{block}}}"
    if _has_frame(obj):
        # The \par must sit inside the node: TikZ closes its own group
        # around the node text before ending the paragraph, so without it
        # \centering/\raggedleft are already undone when the lines are set
        # and the box comes out justified (left-aligned, hyphenated).
        return _frame_wrap(f"{content}\\par", obj, "\\linewidth")
    return f"{{{content}\\par}}"


def _serialize_text(obj: SlideText) -> str:
    return (f"\\begin{{textblock}}{{{_fmt(obj.w)}}}({_fmt(obj.x)},{_fmt(obj.y)})\n"
            f"{_text_inner(obj)}\n"
            f"\\end{{textblock}}")


def _has_crop(obj: SlidePicture) -> bool:
    return any(getattr(obj, k, 0.0) > 0.0
               for k in ("crop_l", "crop_t", "crop_r", "crop_b"))


def _has_frame(obj) -> bool:
    return bool(_hex_to_rgb_arg(getattr(obj, "border_color", ""))
                or _hex_to_rgb_arg(getattr(obj, "fill", "")))


# Padding between a box frame and its content (the canvas insets text by
# the same 3pt — see TextBoxItem._text_rect).
_FRAME_PAD_PT = 3


def _frame_wrap(inner: str, obj, text_width: str | None = None) -> str:
    """Wrap *inner* in a tikz node giving the box a fill and/or a border
    rectangle (sharp or rounded). Returns *inner* unchanged if neither set."""
    bc = _hex_to_rgb_arg(getattr(obj, "border_color", ""))
    fc = _hex_to_rgb_arg(getattr(obj, "fill", ""))
    if not bc and not fc:
        return inner
    # Only text is inset from its frame; a picture or table fills the box
    # right up to the border line, as the canvas draws it.
    pad = _FRAME_PAD_PT if text_width else 0
    # outer sep=0 puts the node's anchors on the outline itself, which the
    # bounding-box reset below relies on.
    pre, opts = [], [f"inner sep={_fmt(pad)}pt", "outer sep=0pt"]
    if bc:
        pre.append(f"\\definecolor{{ksBorder}}{{HTML}}{{{bc}}}")
        w = _fmt(max(0.2, getattr(obj, "border_width", 1.0)))
        opts += [f"draw=ksBorder", f"line width={w}pt"]
        st = {"dashed": "dashed", "dotted": "dotted"}.get(
            getattr(obj, "border_style", "solid"))
        if st:
            opts.append(st)
    if fc:
        pre.append(f"\\definecolor{{ksBoxFill}}{{HTML}}{{{fc}}}")
        fc2 = _hex_to_rgb_arg(getattr(obj, "fill2", ""))
        if fc2:
            # Gradient box background (top→bottom or left→right).
            pre.append(f"\\definecolor{{ksBoxFillB}}{{HTML}}{{{fc2}}}")
            if getattr(obj, "gradient", "vertical") == "horizontal":
                opts += ["left color=ksBoxFill", "right color=ksBoxFillB"]
            else:
                opts += ["top color=ksBoxFill", "bottom color=ksBoxFillB"]
        else:
            opts.append("fill=ksBoxFill")
        fo = getattr(obj, "fill_opacity", 1.0)
        if fo < 1.0:
            opts.append(f"fill opacity={_fmt(fo)}")
    if getattr(obj, "corner", "sharp") == "rounded":
        opts.append(f"rounded corners={_fmt(getattr(obj, 'corner_radius', 4.0))}pt")
    if getattr(obj, "shadow", False):
        opts.append("drop shadow")
    if text_width:
        # The frame spans the box, as on the canvas: the 2 x inner sep
        # padding comes out of the text width instead of being added on
        # top of it (which pushed the frame 6pt past the box's right edge).
        opts.append(f"text width={text_width}-{_fmt(2 * _FRAME_PAD_PT)}pt")
    # TikZ counts half the stroke in the picture's size, which nudged the
    # frame right/down by half the border width. Resetting the bounding
    # box to the outline's centre line puts the stroke astride the box
    # edge, exactly like the canvas pen.
    return ("".join(pre) + "\\begin{tikzpicture}\n"
            f"\\node[{','.join(opts)}] (ksframe) {{{inner}}};\n"
            "\\pgfresetboundingbox\n"
            "\\path[use as bounding box] (ksframe.south west)"
            " rectangle (ksframe.north east);\n\\end{tikzpicture}")


def _picture_graphic(obj: SlidePicture, rel: str = "\\paperwidth",
                     rel_h: str = "\\paperheight",
                     width_expr: str | None = None) -> str:
    path = obj.path.replace("\\", "/")
    baked = _image_effects.baked_path(obj) if _image_effects.has_effects(obj) else ""
    if baked:
        # Effects (and the crop) are baked into one PNG; glow/reflection
        # pad it beyond the box, so grow it and shift it back by the pad.
        pl, pt, pr, pb = _image_effects.padding(obj)
        bw = width_expr or f"{_fmt(obj.w)}{rel}"
        opts = (f"width={_fmt(1 + pl + pr)}\\dimexpr {bw}\\relax,"
                f"height={_fmt(obj.h * (1 + pt + pb))}{rel_h}")
        if obj.keep_aspect:
            opts += ",keepaspectratio"
        graphic = f"\\includegraphics[{opts}]{{{baked.replace(chr(92), '/')}}}"
        out = _picture_finish(obj, graphic)
        if pl or pt:
            out = (f"\\vspace*{{-{_fmt(obj.h * pt)}{rel_h}}}\\noindent"
                   f"\\hspace*{{-{_fmt(pl)}\\dimexpr {bw}\\relax}}{out}")
        return out
    # width_expr overrides the box-fraction width (used to fill a column).
    w = width_expr or f"{_fmt(obj.w)}{rel}"
    opts = f"width={w},height={_fmt(obj.h)}{rel_h}"
    if obj.keep_aspect:
        opts += ",keepaspectratio"
    if _has_crop(obj):
        # adjustbox lets trim use \width/\height (the image's natural size),
        # so a fractional crop needs no knowledge of the pixel dimensions.
        # graphicx trim order is: left bottom right top.
        trim = (f"trim={{{_fmt(obj.crop_l)}\\width}} {{{_fmt(obj.crop_b)}\\height}} "
                f"{{{_fmt(obj.crop_r)}\\width}} {{{_fmt(obj.crop_t)}\\height}}")
        graphic = f"\\adjincludegraphics[{trim},clip,{opts}]{{{path}}}"
    else:
        graphic = f"\\includegraphics[{opts}]{{{path}}}"
    return _picture_finish(obj, graphic)


def _picture_finish(obj: SlidePicture, graphic: str) -> str:
    """Rotation and opacity, applied on top of the (baked) graphic."""
    if getattr(obj, "flip_h", False):
        graphic = f"\\reflectbox{{{graphic}}}"
    if getattr(obj, "flip_v", False):
        graphic = f"\\scalebox{{1}}[-1]{{{graphic}}}"
    angle = getattr(obj, "rotation", 0.0)
    if angle:
        graphic = f"\\rotatebox[origin=c]{{{_fmt(angle)}}}{{{graphic}}}"
    if obj.opacity < 1.0:
        # A TikZ node with opacity actually tints the image; the older
        # \transparent package silently no-op'd here (it printed its value
        # as literal text under tectonic) so the image stayed opaque.
        graphic = (f"\\begin{{tikzpicture}}\\node[opacity={_fmt(max(0.0, obj.opacity))},"
                   f"inner sep=0]{{{graphic}}};\\end{{tikzpicture}}")
    return graphic


def _picture_placeholder_box(width_expr: str, height_expr: str) -> str:
    r"""An empty framed box of the given width/height — the visual stand-in for
    a picture that has no image yet. Never prints a path."""
    return (r"{\setlength{\fboxsep}{0pt}\framebox[" + width_expr
            + r"]{\rule{0pt}{" + height_expr + r"}}}")


def _picture_placeholder(obj: SlidePicture) -> str:
    r"""Absolutely-placed empty box the size of the picture, shown where an
    image would go when none has been added."""
    box = _picture_placeholder_box(f"{_fmt(obj.w)}\\paperwidth",
                                   f"{_fmt(obj.h)}\\paperheight")
    return (f"\\begin{{textblock}}{{{_fmt(obj.w)}}}({_fmt(obj.x)},{_fmt(obj.y)})\n"
            f"{box}\n\\end{{textblock}}")


_TEX_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".pdf", ".eps"}


def _serialize_picture(obj: SlidePicture) -> str:
    # A format XeTeX can't include (gif, wmf...) would be read as TeX
    # source and wreck the compile — show the empty box instead.
    if not obj.path or Path(obj.path).suffix.lower() not in _TEX_IMAGE_EXTS:
        return _picture_placeholder(obj)
    return (f"\\begin{{textblock}}{{{_fmt(obj.w)}}}({_fmt(obj.x)},{_fmt(obj.y)})\n"
            f"{_frame_wrap(_picture_graphic(obj), obj)}\n"
            f"\\end{{textblock}}")


def _video_face(obj: SlideVideo) -> str:
    r"""What the video shows on the page: the poster image stretched to the
    box, or a dark player-style placeholder with a white play triangle.
    The placeholder is deliberately built from TEXT material (colorbox +
    parbox + an amssymb glyph), not tikz or \rule: xdvipdfmx sizes link
    annotations to the glyphs/images inside, so a drawn-only face loses
    its click area entirely (verified — the link vanishes from the PDF)."""
    h = f"{_fmt(obj.h)}\\TPVertModule"
    if obj.poster:
        poster = obj.poster.replace("\\", "/")
        if _has_crop(obj):
            # the same crop as the playing video (Video Format > Crop)
            trim = (f"trim={{{_fmt(obj.crop_l)}\\width}} "
                    f"{{{_fmt(obj.crop_b)}\\height}} "
                    f"{{{_fmt(obj.crop_r)}\\width}} "
                    f"{{{_fmt(obj.crop_t)}\\height}}")
            return (f"\\adjincludegraphics[{trim},clip,width=\\linewidth,"
                    f"height={h}]{{{poster}}}")
        return (f"\\includegraphics[width=\\linewidth,height={h}]"
                f"{{{poster}}}")
    return ("{\\setlength{\\fboxsep}{0pt}\\colorbox[HTML]{262626}"
            f"{{\\parbox[b][{h}][c]{{\\linewidth}}"
            "{\\centering\\textcolor{white}"
            "{\\Huge$\\blacktriangleright$}}}}")


def _serialize_video(obj: SlideVideo) -> str:
    r"""A click-to-play video area: a hyperref ``file:`` launch link over
    the poster/placeholder, so clicking it in the finished PDF opens the
    video in the system player. This is deliberately NOT beamer's
    ``\movie`` (the ``multimedia`` package): under tectonic's XeTeX +
    xdvipdfmx pipeline \movie is silently dropped, while a file: link
    survives as a real /Launch annotation (verified)."""
    if getattr(obj, "hide", False):
        # Hide During Show: nothing on the page; the Slideshow shows it
        # only while it plays.
        return "% hidden video (Hide During Show)"
    face = _video_face(obj)
    path = (obj.path or "").replace("\\", "/")
    if path:
        face = f"\\href{{file:{path}}}{{{face}}}"
    return (f"\\begin{{textblock}}{{{_fmt(obj.w)}}}({_fmt(obj.x)},{_fmt(obj.y)})\n"
            f"{face}\n\\end{{textblock}}")


_ALIGN_COL = {"left": "l", "center": "c", "right": "r"}


def _table_inner(obj: SlideTable) -> str:
    rows = obj.rows or [[""]]
    ncols = max((len(r) for r in rows), default=1)
    grid = getattr(obj, "grid", "all")
    if not getattr(obj, "border", True) and grid == "all":
        grid = "none"      # legacy border=False overrides the default grid
    a = _ALIGN_COL.get(getattr(obj, "align", "left"), "l")
    vbar = "|" if grid == "all" else ""
    colspec = vbar + vbar.join(a for _ in range(ncols)) + vbar
    full_hline = grid in ("all", "horizontal")
    outer_hline = grid in ("all", "horizontal", "outer")
    hrule = "\\hline\n" if full_hline else ""
    edge = "\\hline\n" if outer_hline else ""

    # Per-table colours, named after their hex so two differently-styled
    # tables on the same deck never clash (definecolor is global).
    def cname(prefix, hexv, fallback):
        h = _hex_to_rgb_arg(hexv) or fallback
        return f"ks{prefix}{h}", f"\\definecolor{{ks{prefix}{h}}}{{HTML}}{{{h}}}"

    head_n, head_d = cname("TH", getattr(obj, "header_bg", "#FCE4D6"), "FCE4D6")
    hfg_n, hfg_d = cname("TF", getattr(obj, "header_fg", "#C55A11"), "C55A11")
    rule_n, rule_d = cname("TR", getattr(obj, "rule_color", "#F4B183"), "F4B183")
    stripe_n, stripe_d = cname("TS", getattr(obj, "stripe_color", "#F5F5F5"),
                               "F5F5F5")
    defs = head_d + hfg_d + rule_d + stripe_d
    striped = getattr(obj, "striped", False)

    body = []
    for i, row in enumerate(rows):
        cells = list(row) + [""] * (ncols - len(row))
        if i == 0 and obj.header:
            cells = [f"\\textcolor{{{hfg_n}}}{{\\textbf{{{c}}}}}" for c in cells]
            line = f"  \\rowcolor{{{head_n}}}" + " & ".join(cells) + " \\\\"
        else:
            prefix = "  "
            if striped:
                bi = i - (1 if obj.header else 0)
                if bi % 2 == 1:
                    prefix = f"  \\rowcolor{{{stripe_n}}}"
            line = prefix + " & ".join(cells) + " \\\\"
        body.append(line)

    joiner = ("\n" + hrule) if full_hline else "\n"
    table = (f"\\begin{{tabular}}{{{colspec}}}\n{edge}"
             + joiner.join(body)
             + f"\n{edge}\\end{{tabular}}")
    color = _hex_to_rgb_arg(obj.color)
    if color and color != "000000":
        table = f"\\textcolor[HTML]{{{color}}}{{{table}}}"
    if obj.caption:
        table += ("\\\\[2pt]{\\footnotesize\\itshape"
                  f"\\textcolor{{ksTblCap}}{{{obj.caption}}}}}")
    lead = int(round(obj.font_pt * 1.2))
    sized = f"\\fontsize{{{obj.font_pt}}}{{{lead}}}\\selectfont"
    fam = _fonts.latex(getattr(obj, "font_family", ""))
    if fam:
        sized += fam
    rule_w = f"\\setlength{{\\arrayrulewidth}}{{{_fmt(obj.rule_width)}pt}}"
    return _frame_wrap(
        f"{{{defs}{rule_w}\\arrayrulecolor{{{rule_n}}} {sized} {table}}}", obj)


def _serialize_table(obj: SlideTable) -> str:
    return (f"\\begin{{textblock}}{{{_fmt(obj.w)}}}({_fmt(obj.x)},{_fmt(obj.y)})\n"
            f"{_table_inner(obj)}\n"
            f"\\end{{textblock}}")


def _flow_object(obj) -> str | None:
    """A locked object's representation in the standard beamer flow (beamer
    places it). Returns None for objects that have no flow form."""
    if isinstance(obj, SlideText):
        # A beamer-placed block honours its box width: when narrower than
        # the text column it is wrapped in a centred minipage so the block
        # is exactly as wide as it looks on the canvas. Plain (non-block)
        # text still flows full width.
        block = getattr(obj, "block", "")
        if block in _ALL_BLOCK_ENVS:
            w = max(0.15, min(1.0, obj.w))
            if w < 0.97:
                return ("\\par\\begin{center}\n"
                        f"\\begin{{minipage}}{{{_fmt(w)}\\textwidth}}\n"
                        f"{_text_inner(obj)}\n"
                        "\\end{minipage}\n\\end{center}\\medskip")
        # Leading \par: without it beamer swallows the first styled
        # paragraph when several are stacked in a [t] frame.
        return "\\par " + _text_inner(obj) + "\\medskip"
    if isinstance(obj, SlideTable):
        return "\\begin{center}" + _table_inner(obj) + "\\end{center}"
    if isinstance(obj, SlidePicture):
        if obj.path:
            inner = _frame_wrap(
                _picture_graphic(obj, "\\textwidth", "\\textheight"), obj)
        else:
            inner = _picture_placeholder_box(f"{_fmt(obj.w)}\\textwidth",
                                             f"{_fmt(obj.h)}\\textheight")
        return "\\begin{center}" + inner + "\\end{center}"
    return None


def _column_content(obj) -> str | None:
    """A locked object's content when it sits inside a beamer column —
    sized to the column (\\linewidth), no full-width centring."""
    if isinstance(obj, SlideText):
        return _text_inner(obj)
    if isinstance(obj, SlideTable):
        return _table_inner(obj)
    if isinstance(obj, SlidePicture):
        if obj.path:
            # Fill the column width (the box width already set the column
            # size), capping the height to the box's slide-fraction.
            return _frame_wrap(_picture_graphic(obj, rel_h="\\textheight",
                                                width_expr="\\linewidth"), obj)
        return _picture_placeholder_box("\\linewidth",
                                        f"{_fmt(obj.h)}\\textheight")
    return None


def _h_disjoint(a, b) -> bool:
    return a.x + a.w <= b.x + 1e-6 or b.x + b.w <= a.x + 1e-6


def _group_rows(objs: list) -> list[list]:
    """Cluster locked objects into visual rows. Objects whose vertical
    extents overlap *and* that sit side by side (no horizontal overlap)
    share a row → they become beamer columns. Everything else is its own
    row and simply flows."""
    rows: list[list] = []
    for o in sorted(objs, key=lambda o: (round(o.y, 3), o.x)):
        for row in rows:
            top = min(m.y for m in row)
            bot = max(m.y + m.h for m in row)
            v_overlap = o.y < bot - 0.02 and (o.y + o.h) > top + 0.02
            if v_overlap and all(_h_disjoint(o, m) for m in row):
                row.append(o)
                break
        else:
            rows.append([o])
    rows.sort(key=lambda row: min(m.y for m in row))
    return rows


def _serialize_flow(objs: list) -> list[str]:
    """Lay out locked objects as standard beamer flow, turning side-by-side
    groups into columns."""
    parts: list[str] = []
    for row in _group_rows(objs):
        if len(row) == 1:
            block = _flow_object(row[0])
            if block:
                parts.append(f"  % {_obj_label(row[0])}")
                parts.append(block)
            continue
        row = sorted(row, key=lambda o: o.x)
        parts.append(f"  % {len(row)} columns")
        parts.append("\\begin{columns}[t]")
        for o in row:
            content = _column_content(o)
            if content is None:
                continue
            w = max(0.1, min(0.92, o.w))
            parts.append(f"  \\begin{{column}}{{{_fmt(w)}\\textwidth}}  % {_obj_label(o)}")
            parts.append(content)
            parts.append("  \\end{column}")
        parts.append("\\end{columns}")
    return parts


# Theme typefaces (PowerPoint's "theme fonts"): key → (display name,
# preamble lines). All packages are on CTAN so tectonic fetches them on
# first use. Serif faces also switch beamer to its serif font theme,
# otherwise beamer keeps typesetting in the sans default and the package
# appears to do nothing. Emitted AFTER \usepackage{lmodern} (lmodern
# resets the default families, so it must not come last).
FONT_FAMILIES: dict[str, tuple[str, list[str]]] = {
    "helvetica": ("Helvetica / Arial-like",
                  ["\\usepackage[scaled=0.95]{helvet}",
                   "\\renewcommand{\\familydefault}{\\sfdefault}"]),
    "fira": ("Fira Sans", ["\\usepackage[sfdefault]{FiraSans}"]),
    "sourcesans": ("Source Sans Pro",
                   ["\\usepackage[default]{sourcesanspro}"]),
    "lato": ("Lato", ["\\usepackage[default]{lato}"]),
    "opensans": ("Open Sans", ["\\usepackage[default]{opensans}"]),
    "roboto": ("Roboto", ["\\usepackage[sfdefault]{roboto}"]),
    # Metric-compatible with Calibri (PowerPoint's default), so imported
    # decks wrap their lines where PowerPoint does.
    "carlito": ("Carlito (Calibri-like)",
                ["\\usepackage[sfdefault,lf]{carlito}"]),
    "times": ("Times (serif)",
              ["\\usepackage{newtxtext}", "\\usefonttheme{serif}"]),
    "palatino": ("Palatino (serif)",
                 ["\\usepackage{newpxtext}", "\\usefonttheme{serif}"]),
    "charter": ("Charter (serif)",
                ["\\usepackage{XCharter}", "\\usefonttheme{serif}"]),
}

def _font_family_lines(font: str) -> list[str]:
    """Preamble lines for the presentation's typeface. They must land
    after ``lmodern``."""
    entry = FONT_FAMILIES.get(font or "")
    return list(entry[1]) if entry else []


def _theme_lines(deck) -> list[str]:
    """The slide theme — PowerPoint's own look, light or dark: a plain
    page in the theme's background, titles, text and bullets ("•") in its
    text colour, the accent for what beamer calls structure (block titles,
    links). No title bar, no head or foot line."""
    c = theme_colours(deck)
    lines = ["\\usetheme{default}"]
    for name, key in (("ksBg", "bg"), ("ksText", "text"),
                      ("ksAccent", "accent"), ("ksMuted", "muted")):
        lines.append(f"\\definecolor{{{name}}}{{HTML}}"
                     f"{{{_hex_to_rgb_arg(c[key])}}}")
    lines += [
        "\\setbeamercolor{background canvas}{bg=ksBg}",
        "\\setbeamercolor{normal text}{fg=ksText,bg=ksBg}",
        "\\setbeamercolor{structure}{fg=ksAccent}",
        "\\setbeamercolor{frametitle}{fg=ksText}",
        # PowerPoint's titles are big (44 pt on its 33.9 cm slide).
        "\\setbeamerfont{frametitle}{size=\\huge}",
        "\\setbeamercolor{title}{fg=ksText}",
        "\\setbeamercolor{subtitle}{fg=ksMuted}",
        "\\setbeamercolor{author}{fg=ksMuted}",
        "\\setbeamercolor{date}{fg=ksMuted}",
        "\\setbeamercolor{institute}{fg=ksMuted}",
        "\\setbeamercolor{page number in head/foot}{fg=ksMuted}",
        # PowerPoint's bullet: a round "•" in the text colour (beamer's
        # circle is a maths bullet; Latin Modern Sans' \\textbullet is
        # square).
        "\\setbeamertemplate{itemize items}[circle]",
    ]
    for item in ("itemize item", "itemize subitem", "itemize subsubitem",
                 "enumerate item", "enumerate subitem",
                 "enumerate subsubitem"):
        lines.append(f"\\setbeamercolor{{{item}}}"
                     "{use=normal text,fg=normal text.fg}")
    # The theme's decoration, as a command: slides that set their own
    # background layer (master, behind shapes) draw it first too.
    deco = _THEME_DECO.get(c.get("deco", ""))
    if deco:
        lines.append("\\newcommand{\\ksThemeDeco}{\\begin{tikzpicture}"
                     "\\useasboundingbox (0,0) rectangle "
                     "(\\paperwidth,\\paperheight);" + deco
                     + "\\end{tikzpicture}}")
        lines.append("\\setbeamertemplate{background}{\\ksThemeDeco}")
    else:
        lines.append("\\newcommand{\\ksThemeDeco}{}")
    return lines


# Each theme's decoration, drawn behind every slide (in TikZ, the page's
# bottom-left at the origin).
_THEME_DECO = {
    "left": "\\fill[ksAccent] (0,0) rectangle (0.18,\\paperheight);",
    "right": "\\fill[ksAccent] (\\paperwidth-0.25cm,0) rectangle "
             "(\\paperwidth,\\paperheight);",
    "top": "\\fill[ksAccent] (0,\\paperheight-0.12cm) rectangle "
           "(\\paperwidth,\\paperheight);",
    "bottom": "\\fill[ksAccent] (0,0) rectangle (\\paperwidth,0.12);",
    "corner": "\\fill[ksAccent] (\\paperwidth,0) -- "
              "(\\paperwidth-1.6cm,0) -- (\\paperwidth,1.6) -- cycle;",
    "frame": "\\draw[ksAccent,line width=0.6pt] (0.2,0.2) rectangle "
             "(\\paperwidth-0.2cm,\\paperheight-0.2cm);",
    "band": "\\fill[ksAccent] (0,0) rectangle (\\paperwidth,0.45);",
    "double": "\\fill[ksAccent] (0,\\paperheight-0.08cm) rectangle "
              "(\\paperwidth,\\paperheight);"
              "\\fill[ksAccent] (0,0) rectangle (\\paperwidth,0.08);",
    "circle": "\\begin{scope}\\clip (0,0) rectangle "
              "(\\paperwidth,\\paperheight);"
              "\\fill[ksAccent!30] (\\paperwidth,\\paperheight) "
              "circle (2.2);\\fill[ksAccent] (\\paperwidth,"
              "\\paperheight) circle (1.1);\\end{scope}",
    "diagonal": "\\fill[ksAccent] (0,0) -- (2.6,0) -- (0,1.3) -- cycle;"
                "\\fill[ksAccent!40] (2.6,0) -- (3.2,0) -- (0,1.6) -- "
                "(0,1.3) -- cycle;",
    "dots": "\\foreach \\i in {0,1,2} \\fill[ksAccent] "
            "(\\paperwidth-0.5cm-\\i*0.35cm,\\paperheight-0.45cm) "
            "circle (0.09);",
    "bracket": "\\fill[ksAccent] (0.08,\\paperheight-0.08cm) rectangle "
               "(1.4,\\paperheight-0.16cm);\\fill[ksAccent] "
               "(0.08,\\paperheight-0.08cm) rectangle "
               "(0.16,\\paperheight-1.4cm);",
    "split": "\\fill[ksAccent] (0,0) rectangle (0.28,\\paperheight);"
             "\\fill[ksAccent!35] (0.28,0) rectangle (0.34,\\paperheight);",
}


_DASH_TIKZ = {"dashed": ", dashed", "dotted": ", dotted"}


# Lines and shapes are placed inline via textpos (NOT a page-absolute
# "overlay,remember picture" tikz layer, which always paints on top of
# everything regardless of source order). Drawing them in local tikz
# coordinates inside a textblock makes them obey the same source-order
# z-stacking as every other box, so raise / lower / send-behind work.

def _serialize_line(obj: SlideLine, gap: float, idx: int) -> str:
    colour = _hex_to_rgb_arg(obj.color) or "000000"
    hs = max(0.3, getattr(obj, "head_size", 1.0))
    head = f"{{Stealth[length={_fmt(2.4 * hs)}mm]}}"
    if obj.arrow_start and obj.arrow_end:
        arrow = f", {head}-{head}"
    elif obj.arrow_end:
        arrow = f", -{head}"
    elif obj.arrow_start:
        arrow = f", {head}-"
    else:
        arrow = ""
    dash = _DASH_TIKZ.get(getattr(obj, "style", "solid"), "")
    op = getattr(obj, "opacity", 1.0)
    opacity = f", draw opacity={_fmt(op)}" if op < 1.0 else ""
    # Endpoints may run in any direction, so place the textblock at the
    # bounding-box corner with a positive width and draw between the two ends
    # as box-fractions (a textblock width can't be negative).
    left, top = min(obj.x, obj.x + obj.w), min(obj.y, obj.y + obj.h)
    bw, bh = abs(obj.w), abs(obj.h)
    f1x = 0.0 if bw == 0 else (obj.x - left) / bw
    f2x = 0.0 if bw == 0 else (obj.x + obj.w - left) / bw
    f1y = 0.0 if bh == 0 else (obj.y - top) / bh
    f2y = 0.0 if bh == 0 else (obj.y + obj.h - top) / bh
    wlen, hlen = "\\linewidth", f"{_fmt(bh)}\\TPVertModule"

    def loc(fx, fy):
        return f"({_fmt(fx)}\\linewidth,-{_fmt(fy * bh)}\\TPVertModule)"

    path = f"{loc(f1x, f1y)} -- {loc(f2x, f2y)}"
    pts = line_path(obj)
    if getattr(obj, "route", "straight") == "elbow":
        # An elbow connector: square bends, all inside the ends' box.
        from .model import elbow_points
        path = " -- ".join(
            loc(0.0 if bw == 0 else (px - left) / bw,
                0.0 if bh == 0 else (py - top) / bh)
            for px, py in elbow_points(obj))
    elif len(pts) > 2:
        # A curve: absolute offsets (it may bulge outside the ends' box).
        def at(px, py):
            return (f"({_fmt(px - left)}\\TPHorizModule,"
                    f"-{_fmt(py - top)}\\TPVertModule)")
        path = at(*pts[0])
        for i in range(1, len(pts) - 2, 3):
            path += (f" .. controls {at(*pts[i])} and {at(*pts[i + 1])}"
                     f" .. {at(*pts[i + 2])}")
    pic = (
        f"\\begin{{tikzpicture}}\n"
        f"\\useasboundingbox (0,0) rectangle ({wlen},-{hlen});\n"
        f"\\draw[line width={_fmt(obj.width_pt)}pt,color=ksline{idx}"
        f"{arrow}{dash}{opacity}] {path};\n"
        f"\\end{{tikzpicture}}")
    return (f"\\definecolor{{ksline{idx}}}{{HTML}}{{{colour}}}\n"
            f"\\begin{{textblock}}{{{_fmt(bw)}}}({_fmt(left)},{_fmt(top)})\n"
            f"{pic}\n\\end{{textblock}}")


def _eff_shape(obj: SlideShape) -> str:
    if obj.shape == "rect" and getattr(obj, "corner", "sharp") == "rounded":
        return "rounded_rect"
    return obj.shape


def _shape_tikz(obj: SlideShape, idx: int, pt, center: str,
                xr: str, yr: str) -> tuple[str, str, str]:
    """Build (color-defs, path-options, path-body) for a shape from its
    normalised outline. *pt(nx, ny)* formats a box-relative point as a tikz
    coordinate; *center*/*xr*/*yr* size the ellipse case."""
    kind = _shapes.outline(_eff_shape(obj), getattr(obj, "points", None))
    if getattr(obj, "flip_h", False) or getattr(obj, "flip_v", False):
        # A mirror image: every outline point reflected in the box.
        _pt0 = pt
        fh, fv = getattr(obj, "flip_h", False), getattr(obj, "flip_v", False)

        def pt(nx, ny):  # noqa: F811
            return _pt0(1 - nx if fh else nx, 1 - ny if fv else ny)
    defs, opts = "", []
    if obj.fill:
        defs += (f"\\definecolor{{ksfill{idx}}}{{HTML}}"
                 f"{{{_hex_to_rgb_arg(obj.fill) or 'ffffff'}}}%\n")
        if getattr(obj, "fill2", ""):
            # Gradient fill: tikz shades between the two colours, top→bottom
            # (vertical) or left→right (horizontal).
            defs += (f"\\definecolor{{ksfillb{idx}}}{{HTML}}"
                     f"{{{_hex_to_rgb_arg(obj.fill2) or 'ffffff'}}}%\n")
            if getattr(obj, "gradient", "vertical") == "horizontal":
                opts += [f"left color=ksfill{idx}", f"right color=ksfillb{idx}"]
            else:
                opts += [f"top color=ksfill{idx}", f"bottom color=ksfillb{idx}"]
        else:
            opts.append(f"fill=ksfill{idx}")
    if obj.border_color and obj.border_width > 0:
        defs += (f"\\definecolor{{ksshape{idx}}}{{HTML}}"
                 f"{{{_hex_to_rgb_arg(obj.border_color) or '000000'}}}%\n")
        opts.append(f"draw=ksshape{idx}")
        opts.append(f"line width={_fmt(obj.border_width)}pt")
        st = {"dashed": "dashed", "dotted": "dotted"}.get(
            getattr(obj, "style", "solid"))
        if st:
            opts.append(st)
    if obj.opacity < 1.0:
        opts.append(f"opacity={_fmt(obj.opacity)}")
    if kind[0] == "rect" and kind[1]:
        opts.append("rounded corners=6pt")
    if obj.rotation:
        opts.append(f"rotate around={{{_fmt(-obj.rotation)}:{center}}}")
    if kind[0] == "ellipse":
        body = f"{center} ellipse [x radius={xr}, y radius={yr}]"
    elif kind[0] == "rect":
        body = f"{pt(0, 0)} rectangle {pt(1, 1)}"
    elif kind[0] == "curves":              # smooth Edit Points: Béziers
        opts.append("even odd rule")
        parts = []
        for closed, start, segs in kind[1]:
            b = pt(*start)
            for c1, c2, p in segs:
                b += (f" .. controls {pt(*c1)} and {pt(*c2)} .. "
                      f"{pt(*p)}")
            parts.append(b + (" -- cycle" if closed else ""))
        body = " ".join(parts)
    elif kind[0] == "rings":               # a merged shape with holes
        opts.append("even odd rule")
        body = " ".join(" -- ".join(pt(nx, ny) for nx, ny in r) + " -- cycle"
                        for r in kind[1])
    elif kind[0] == "open":                # a scribble: no closing edge
        body = " -- ".join(pt(nx, ny) for nx, ny in kind[1])
    else:
        body = " -- ".join(pt(nx, ny) for nx, ny in kind[1]) + " -- cycle"
    band = accent_band(obj)
    if band:
        # The accent band: filled inside the shape's outline, then the
        # outline drawn again on top of it.
        defs += (f"\\definecolor{{ksaccent{idx}}}{{HTML}}"
                 f"{{{_hex_to_rgb_arg(obj.accent) or 'FFB000'}}}%\n")
        rot = ([o for o in opts if o.startswith("rotate around")]
               + [o for o in opts if o.startswith("opacity")])
        rnd = [o for o in opts if o.startswith("rounded")]
        x0, y0, x1, y1 = band
        draw = [o for o in opts if o.startswith(("draw=", "line width"))
                or o in ("dashed", "dotted")]
        tail = (f";\n\\begin{{scope}}[{', '.join(rot)}]"
                f"\\clip[{', '.join(rnd)}] {body};"
                f"\\fill[ksaccent{idx}] {pt(x0, y0)} rectangle {pt(x1, y1)};"
                "\\end{scope}")
        if draw:
            tail += f"\n\\path[{', '.join(draw + rot + rnd)}] {body}"
        else:
            tail += f"\\path {pt(0, 0)}"    # the caller's closing ";"
        body += tail
    return defs, ", ".join(opts), body


def _shape_text_node(obj, idx: int, center: str, width: str):
    """PowerPoint's text inside a shape: a centred TikZ node over it, in
    the shape's text colour and size. ("", "") when the shape has none."""
    text = (getattr(obj, "text", "") or "").strip()
    if not text:
        return "", ""
    from .model import shape_text_color
    col = _hex_to_rgb_arg(shape_text_color(obj)) or "000000"
    pt = max(4.0, float(getattr(obj, "font_size", 18.0) or 18.0))
    rot = f", rotate={_fmt(-obj.rotation)}" if obj.rotation else ""
    defs = f"\\definecolor{{ksshapetext{idx}}}{{HTML}}{{{col}}}\n"
    body = text.replace("\n\n", "\\par ").replace("\n", "\\\\ ")
    node = (f"\\node[align=center, text width={width}, "
            f"text=ksshapetext{idx}, inner sep=0pt{rot}] at {center} "
            f"{{\\fontsize{{{_fmt(pt)}}}{{{_fmt(pt * 1.2)}}}\\selectfont "
            f"{body}}};\n")
    return defs, node


def _serialize_shape(obj: SlideShape, gap: float, idx: int) -> str:
    wlen, hlen = "\\linewidth", f"{_fmt(obj.h)}\\TPVertModule"

    def pt(nx, ny):
        return (f"({_fmt(nx)}\\linewidth,"
                f"-{_fmt(ny * obj.h)}\\TPVertModule)")

    center = pt(0.5, 0.5)
    xr, yr = "0.5\\linewidth", f"{_fmt(0.5 * obj.h)}\\TPVertModule"
    defs, opts, body = _shape_tikz(obj, idx, pt, center, xr, yr)
    from .model import shape_label
    label = shape_label(obj)
    tdefs, node = (("", "") if label is not None else
                   _shape_text_node(obj, idx, center, "0.86\\linewidth"))
    pic = (f"\\begin{{tikzpicture}}\n"
           f"\\useasboundingbox (0,0) rectangle ({wlen},-{hlen});\n"
           f"\\path[{opts}] {body};\n{node}"
           f"\\end{{tikzpicture}}")
    defs += tdefs
    return (defs +
            f"\\begin{{textblock}}{{{_fmt(obj.w)}}}({_fmt(obj.x)},{_fmt(obj.y)})\n"
            f"{pic}\n\\end{{textblock}}"
            + ("\n" + _serialize_text(label) if label is not None else ""))


# --- "behind" variants: page-absolute tikz drawn in the frame background
# template, which is the only layer beneath beamer-placed (flow) content.
# Used when a line/shape is sent below a beamer-placed box in the stack.

def _serialize_line_bg(obj: SlideLine, gap: float, idx: int) -> str:
    span = 1 - 2 * gap
    px1, py1 = gap + obj.x * span, gap + obj.y * span
    px2, py2 = gap + (obj.x + obj.w) * span, gap + (obj.y + obj.h) * span
    colour = _hex_to_rgb_arg(obj.color) or "000000"
    hs = max(0.3, getattr(obj, "head_size", 1.0))
    head = f"{{Stealth[length={_fmt(2.4 * hs)}mm]}}"
    if obj.arrow_start and obj.arrow_end:
        arrow = f", {head}-{head}"
    elif obj.arrow_end:
        arrow = f", -{head}"
    elif obj.arrow_start:
        arrow = f", {head}-"
    else:
        arrow = ""
    dash = _DASH_TIKZ.get(getattr(obj, "style", "solid"), "")
    op = getattr(obj, "opacity", 1.0)
    opacity = f", draw opacity={_fmt(op)}" if op < 1.0 else ""
    nw = "current page.north west"

    def at(x, y):
        return (f"([xshift={_fmt(gap + x * span)}\\paperwidth,"
                f"yshift=-{_fmt(gap + y * span)}\\paperheight]{nw})")
    if getattr(obj, "route", "straight") == "elbow":
        from .model import elbow_points
        path = " -- ".join(at(x, y) for x, y in elbow_points(obj))
    else:
        path = (f"([xshift={_fmt(px1)}\\paperwidth,yshift=-{_fmt(py1)}\\paperheight]{nw}) -- "
                f"([xshift={_fmt(px2)}\\paperwidth,yshift=-{_fmt(py2)}\\paperheight]{nw})")
    return (
        f"\\definecolor{{ksline{idx}}}{{HTML}}{{{colour}}}%\n"
        f"\\begin{{tikzpicture}}[remember picture,overlay]\n"
        f"\\draw[line width={_fmt(obj.width_pt)}pt,color=ksline{idx}"
        f"{arrow}{dash}{opacity}] {path};\n"
        f"\\end{{tikzpicture}}")


def _serialize_shape_bg(obj: SlideShape, gap: float, idx: int) -> str:
    span = 1 - 2 * gap
    nw = "current page.north west"

    def pt(nx, ny):
        x = gap + (obj.x + nx * obj.w) * span
        y = gap + (obj.y + ny * obj.h) * span
        return (f"([xshift={_fmt(x)}\\paperwidth,"
                f"yshift=-{_fmt(y)}\\paperheight]{nw})")

    center = pt(0.5, 0.5)
    xr = f"{_fmt(0.5 * obj.w * span)}\\paperwidth"
    yr = f"{_fmt(0.5 * obj.h * span)}\\paperheight"
    defs, opts, body = _shape_tikz(obj, idx, pt, center, xr, yr)
    from .model import shape_label
    label = shape_label(obj)
    if label is not None:
        r = obj.text_rect
        tdefs = ""
        node = (f"\\node[anchor=north west, inner sep=0pt] at "
                f"{pt(r[0], r[1])} {{\\begin{{minipage}}[t]"
                f"{{{_fmt(label.w * span)}\\paperwidth}}"
                f"{_text_inner(label)}\\end{{minipage}}}};\n")
    else:
        tdefs, node = _shape_text_node(
            obj, idx, center, f"{_fmt(0.86 * obj.w * span)}\\paperwidth")
    return (defs + tdefs +
            "\\begin{tikzpicture}[remember picture,overlay]\n"
            f"\\path[{opts}] {body};\n{node}"
            "\\end{tikzpicture}")


def _overlay_behind(obj, gap: float, counter: list) -> str | None:
    """A line/shape rendered into the frame background (behind flow)."""
    if isinstance(obj, SlideLine):
        block = _serialize_line_bg(obj, gap, counter[0])
        counter[0] += 1
        return block
    if isinstance(obj, SlideShape):
        block = _serialize_shape_bg(obj, gap, counter[0])
        counter[0] += 1
        return block
    return None


def _master_background_block(master, gap: float, counter: list) -> list[str]:
    """Render the master slide's objects as the bottom background layer of a
    frame — painted behind the slide's own content. Master objects are always
    absolute (never flowed, whatever their ``locked`` flag): text / pictures /
    tables via textpos, lines / shapes via the overlay (remember picture) tikz
    emitters, same as a slide's own "behind" shapes. List order = z-order, so
    later master objects paint on top of earlier ones (but all under the
    slide). ``counter`` is the deck-wide index shared with the slide so line /
    shape colour names never collide."""
    blocks: list[str] = []
    for o in getattr(master, "objects", []):
        if isinstance(o, SlideLine):
            blocks.append(_serialize_line_bg(o, gap, counter[0]))
            counter[0] += 1
        elif isinstance(o, SlideShape):
            blocks.append(_serialize_shape_bg(o, gap, counter[0]))
            counter[0] += 1
        elif isinstance(o, SlideText):
            blocks.append(_serialize_text(o))
        elif isinstance(o, SlideTable):
            blocks.append(_serialize_table(o))
        elif isinstance(o, SlidePicture):
            blocks.append(_serialize_picture(o))
    return [b for b in blocks if b]


def _overlay_object(obj, gap: float, counter: list) -> str | None:
    """An unlocked object's absolutely-positioned (textpos / tikz) form."""
    if isinstance(obj, SlideText):
        return _serialize_text(obj)
    if isinstance(obj, SlideTable):
        return _serialize_table(obj)
    if isinstance(obj, SlideLine):
        block = _serialize_line(obj, gap, counter[0])
        counter[0] += 1
        return block
    if isinstance(obj, SlideShape):
        block = _serialize_shape(obj, gap, counter[0])
        counter[0] += 1
        return block
    if isinstance(obj, SlidePicture):
        return _serialize_picture(obj) or None
    if isinstance(obj, SlideVideo):
        return _serialize_video(obj)
    return None


# beamer's clickable prev/next (and section/doc) navigation glyphs.
_NAV_SYMBOLS = (
    "\\insertslidenavigationsymbol\\insertframenavigationsymbol"
    "\\insertsubsectionnavigationsymbol\\insertsectionnavigationsymbol"
    "\\insertdocnavigationsymbol\\insertbackfindforwardnavigationsymbol")


def _nav_symbols_block(gap: float, lifted: bool = False) -> str:
    """Overlay beamer's navigation symbols at the bottom-right corner of the
    frame. We place them ourselves (instead of relying on the theme footline)
    so they appear even on the plain frames free positioning uses."""
    span = 1 / (1 - 2 * gap) if gap < 0.5 else 1.0
    off = -gap / (1 - 2 * gap) if gap < 0.5 else 0.0
    x = off + 0.50 * span
    # Just above PowerPoint's footer boxes when they are in use.
    y = off + (0.875 if lifted else 0.93) * span
    w = 0.48 * span
    return (f"\\begin{{textblock}}{{{_fmt(w)}}}({_fmt(x)},{_fmt(y)})\n"
            f"\\raggedleft{{{_NAV_SYMBOLS}}}\n"
            f"\\end{{textblock}}")


_OBJ_LABEL = {SlideText: "text box", SlidePicture: "picture",
              SlideTable: "table", SlideLine: "line / arrow",
              SlideShape: "shape", SlideVideo: "video"}


def _obj_label(obj) -> str:
    return _OBJ_LABEL.get(type(obj), "object")


# PowerPoint's "From Right" moves the new slide leftwards: PDF angle 180.
_TRANS_DIR = {"From Right": 180, "From Left": 0, "From Bottom": 90,
              "From Top": 270}


def transition_lines(slide) -> list[str]:
    r"""The slide's transition and auto-advance as beamer's \trans…
    commands (PDF page transitions, which full-screen PDF viewers such as
    Acrobat play; Preview and browsers ignore them)."""
    from .model import transition_of
    kind, opt, sec = transition_of(slide)
    out = []
    d = f"duration={_fmt(sec)}"
    di = _TRANS_DIR.get(opt)
    if kind == "fade":
        out.append(f"\\transfade[{d}]")
    elif kind == "dissolve":
        out.append(f"\\transdissolve[{d}]")
    elif kind in ("push", "wipe", "reveal", "cover", "glitter"):
        cmd = {"push": "transpush", "wipe": "transwipe",
               "reveal": "transuncover", "cover": "transcover",
               "glitter": "transglitter"}[kind]
        out.append(f"\\{cmd}[{d},direction={di}]")
    elif kind == "split":
        hv = "vertical" if opt.startswith("Vertical") else "horizontal"
        io = "out" if opt.endswith("Out") else "in"
        out.append(f"\\transsplit{hv}{io}[{d}]")
    elif kind in ("shape", "zoom"):
        out.append(f"\\transbox{'in' if opt == 'In' else 'out'}[{d}]")
    elif kind == "blinds":
        out.append(f"\\transblinds{opt.lower()}[{d}]")
    after = float(getattr(slide, "advance_after", 0.0) or 0.0)
    if after > 0:
        out.append(f"\\transduration{{{_fmt(after)}}}")
    return out


def _serialize_slide(slide: Slide, plain: bool = True, gap: float = 0.0,
                     counter: list | None = None,
                     page_number: str = "none",
                     nav_symbols: bool = False, index: int = 0,
                     master=None, footer=None) -> str:
    if counter is None:
        counter = [0]
    # [t] top-aligns the flowed (locked) content so a tall heading isn't
    # pushed off-screen by beamer's default vertical centering.
    opts = ("plain," if plain else "") + "t"
    bar = "% " + "=" * 70
    head = f"% Slide {index + 1}" + (f" - {slide.title}" if slide.title else "")

    def _is_flow(o) -> bool:
        return (getattr(o, "locked", True)
                and getattr(o, "role", "") != "free"
                and not isinstance(o, (SlideLine, SlideShape, SlideVideo)))

    # A slide LaTeX lays out: its Title / Subtitle boxes become beamer's
    # \frametitle / \framesubtitle (placed by the theme), not boxes.
    heads = {}
    if not getattr(slide, "free", True):
        for o in slide.objects:
            r = getattr(o, "role", "")
            if r in ("title", "subtitle") and isinstance(o, SlideText) \
                    and r not in heads:
                heads[r] = o
    head_ids = {id(o) for o in heads.values()}

    # beamer renders ALL absolutely-placed (textpos / tikz overlay) content
    # above the flow body, so a line/shape that the user sent *below* a
    # beamer-placed box can't sit behind it inline. Those "behind" shapes are
    # drawn in the frame's background template instead — the one layer under
    # the flow body. "Behind" = a line/shape whose stack index is lower than
    # the first beamer-placed object.
    objs = [o for o in slide.objects if id(o) not in head_ids]
    first_flow = next((k for k, o in enumerate(objs) if _is_flow(o)), None)
    behind = []
    if first_flow is not None:
        behind = [o for k, o in enumerate(objs)
                  if k < first_flow and isinstance(o, (SlideLine, SlideShape))]
    behind_ids = {id(o) for o in behind}

    # The slide's own background COLOUR is set via beamer's "background canvas"
    # colour — the true bottom layer, painted behind every bit of frame content
    # (flow body included). A textpos \colorbox overlay can't do this: textpos
    # blocks are placed in a late shipout stage and paint ON TOP of the body,
    # so the old overlay covered the text. Scoped to this frame with a group.
    bg = _hex_to_rgb_arg(blend_over_white(slide.bg, slide.bg_alpha))
    bg_canvas = []
    if bg:
        cname = f"ksbg{index}"
        # [default] resets any theme-level shading template so this slide's
        # flat colour actually shows (a shading ignores the bg beamercolor).
        bg_canvas = [f"\\definecolor{{{cname}}}{{HTML}}{{{bg}}}",
                     f"\\setbeamercolor{{background canvas}}{{bg={cname}}}",
                     "\\setbeamertemplate{background canvas}[default]"]

    # The frame background TEMPLATE (drawn behind the flow body, over the
    # canvas) carries the master slide and this slide's "behind" shapes.
    master_blocks = _master_background_block(master, gap, counter) if master else []
    parts = [bar, head, bar]
    if getattr(slide, "section", ""):
        # A PowerPoint section starting here: beamer's \section (the
        # navigation bars and outlines list it).
        parts.append(f"\\section{{{slide.section}}}")
    # Speaker notes: beamer's \note, left out of the slides themselves.
    notes = (getattr(slide, "notes", "") or "").strip()
    if notes:
        parts.append("\\note{" + "\\par ".join(
            _note_escape(p) for p in notes.splitlines() if p.strip()) + "}")
    # Review comments stay in the source, never on the slide.
    for c in getattr(slide, "comments", []):
        who = ", ".join(x for x in (c.author, c.date[:10]) if x)
        text = " ".join(c.text.split())
        parts.append(f"% Comment{f' ({who})' if who else ''}: {text}")
    tmpl_parts = list(master_blocks)
    for o in behind:
        blk = _overlay_behind(o, gap, counter)
        if blk:
            tmpl_parts.append(blk)
    scoped = bool(bg_canvas or tmpl_parts)
    if scoped:
        parts.append("{%  scoped: slide background colour + behind-content layer")
        parts.extend(bg_canvas)
        if tmpl_parts:
            parts.append("\\setbeamertemplate{background}{%")
            parts.append("\\ksThemeDeco")
            parts.extend(tmpl_parts)
            parts.append("}")
    parts.append(f"\\begin{{frame}}[{opts}]")
    parts += [f"  {t}" for t in transition_lines(slide)]
    title = (_head_text(heads["title"].text) if "title" in heads
             else slide.title)
    if title:
        parts.append(f"  \\frametitle{{{title}}}")
    if "subtitle" in heads:
        parts.append(f"  \\framesubtitle{{"
                     f"{_head_text(heads['subtitle'].text)}}}")
    # Emit objects in list order so the stack order on the slide matches the
    # canvas (raise / lower / bring-to-front actually move things): later
    # source = drawn on top. A run of consecutive beamer-placed objects flows
    # in the frame body (and side-by-side ones become columns); free objects,
    # lines and shapes are placed absolutely inline at their list position.
    i = 0
    while i < len(objs):
        if id(objs[i]) in behind_ids:
            i += 1                       # already drawn in the background
            continue
        if _is_flow(objs[i]):
            run = []
            while i < len(objs) and _is_flow(objs[i]):
                run.append(objs[i])
                i += 1
            flow = _serialize_flow(run)
            if flow:
                parts.append("\n  % beamer-placed content "
                             "(flows in the frame body)")
                parts.extend(flow)
        else:
            block = _overlay_object(objs[i], gap, counter)
            if block:
                parts.append(f"\n  % {_obj_label(objs[i])} (free-positioned)")
                parts.append(block)
            i += 1
    if footer is None and page_number and page_number != "none":
        footer = ("", "", _page_number_macro(page_number))
    if footer and any(footer):
        # PowerPoint's date / footer / slide-number boxes, on every slide
        # (plain or not) at PowerPoint's own place.
        parts.append("\n  % footer: date (left), footer (centre), "
                     "slide number (right)")
        parts.append(_footer_block(footer, gap))
    if nav_symbols and plain:
        # Plain frames drop beamer's native symbols along with the footline,
        # so overlay them here; decorated frames show the native ones instead.
        parts.append("\n  % navigation symbols (bottom-right)")
        parts.append(_nav_symbols_block(gap, bool(footer and any(footer))))
    parts.append("\\end{frame}")
    if scoped:
        parts.append("}")     # close the scoped-background group
    return "\n".join(parts)


def _head_text(text: str) -> str:
    """A Title / Subtitle box's text as one line for \\frametitle: list
    wrappers and \\item dropped, lines joined."""
    import re
    t = re.sub(r"\\(begin|end)\{(itemize|enumerate)\}", "", text or "")
    t = t.replace("\\item", "")
    return " ".join(x.strip() for x in t.splitlines() if x.strip())


def _page_number_macro(mode: str) -> str:
    """The beamer counters for the slide number: just the frame number, or
    'frame / total'. Empty when off."""
    if mode == "number":
        return "\\insertframenumber"
    if mode == "of_total":
        return "\\insertframenumber\\,/\\,\\inserttotalframenumber"
    return ""


# PowerPoint's footer placeholders (Office theme, any slide size): date at
# the bottom-left, footer text in the middle, slide number at the
# bottom-right — fractions of the slide, (x, width, alignment).
PPT_FOOTER_Y = 0.92685          # top of the three boxes
PPT_FOOTER_H = 0.05324          # their height
PPT_FOOTER_SLOTS = (
    ("date", 0.06875, 0.225, "\\raggedright"),
    ("footer", 0.33125, 0.3375, "\\centering"),
    ("number", 0.70625, 0.225, "\\raggedleft"),
)


def footer_slots(deck) -> tuple[str, str, str]:
    """What the date, footer and number boxes hold (LaTeX), as PowerPoint's
    Header & Footer sets them: the date slot is foot_left, the footer is
    foot_center, and the number box carries foot_right and the slide
    number. Empty strings for boxes that are off."""
    fl = getattr(deck, "foot_left", "")
    fc = getattr(deck, "foot_center", "")
    fr = getattr(deck, "foot_right", "")
    num = _page_number_macro(getattr(deck, "page_number", "none"))
    if num:
        fr = f"{fr}\\quad {num}" if fr else num
    return fl, fc, fr


def _footer_block(slots, gap: float) -> str:
    """The footer boxes of one slide, placed where PowerPoint puts them:
    small grey text just above the bottom edge, whatever the theme."""
    span = 1 / (1 - 2 * gap) if gap < 0.5 else 1.0
    off = -gap / (1 - 2 * gap) if gap < 0.5 else 0.0
    # Vertically centred in PowerPoint's box, as its placeholders are.
    y = off + (PPT_FOOTER_Y + PPT_FOOTER_H / 2 - 0.012) * span
    out = []
    for text, (_name, x, w, align) in zip(slots, PPT_FOOTER_SLOTS):
        if not text:
            continue
        out.append(f"\\begin{{textblock}}{{{_fmt(w * span)}}}"
                   f"({_fmt(off + x * span)},{_fmt(y)})\n"
                   f"{align}{{\\tiny\\color{{ksMuted}}{text}}}\n"
                   f"\\end{{textblock}}")
    return "\n".join(out)


def _header_footer_lines(deck) -> list[str]:
    """The header line (a beamer headline, shown when frames aren't
    [plain]) and, when any PowerPoint footer box is in use, an empty
    footline: the boxes are placed on each slide where PowerPoint puts them
    (see _footer_block), so the theme's own footline must not show a second
    footer under them."""
    lines: list[str] = []
    header = getattr(deck, "header", "")
    if header:
        lines += [
            "\\setbeamertemplate{headline}{%",
            "\\begin{beamercolorbox}[wd=\\paperwidth,ht=2.6ex,dp=1.2ex,"
            "leftskip=1.5ex,rightskip=1.5ex]{section in head/foot}%",
            f"{header}\\hfill\\end{{beamercolorbox}}}}",
        ]
    fl, fc, fr = footer_slots(deck)
    if fl or fc or fr:
        lines.append("\\setbeamertemplate{footline}{}")
    return lines


def serialize_deck(deck: Deck) -> str:
    aspect = _ASPECT_OPTS.get(deck.aspect, "aspectratio=169")
    class_opts = f"[{aspect}]" if aspect else ""

    custom_size = deck.page_w_cm > 0 and deck.page_h_cm > 0
    bar = "% " + "=" * 70
    lines = [bar,
             "% Beamer presentation - generated by kSlide.",
             "% Edit freely; the source is regenerated when you change a slide.",
             bar,
             f"\\documentclass{class_opts}{{beamer}}",
             "",
             "% --- theme & packages ---"]
    if custom_size:
        lines.append("\\usepackage{geometry}")
        lines.append(
            f"\\geometry{{papersize={{{_fmt(deck.page_w_cm)}cm,"
            f"{_fmt(deck.page_h_cm)}cm}}}}")
    lines += _theme_lines(deck)
    # lmodern: scalable fonts for the arbitrary \fontsize sizes the boxes use.
    lines.append("\\usepackage{lmodern}")
    # The theme's typeface must load after lmodern (which resets the
    # default families) to actually take effect.
    lines += _font_family_lines(getattr(deck, "font", ""))
    # Scan the slides AND the master together, so a package (tikz / adjustbox /
    # colortbl / shadows) is pulled in even when only the master needs it.
    _all_objs = [o for s in deck.slides for o in s.objects]
    _all_objs += list(getattr(deck, "master", Slide()).objects)
    # A box set in a named font (a LaTeX font or one of this computer's):
    # fontspec loads it (no-math keeps beamer's maths as it is). A theme
    # typeface package may have loaded fontspec already.
    if _fonts.needs_fontspec(getattr(o, "font_family", "") for o in _all_objs):
        lines.append("\\ifdefined\\fontspec\\else"
                     "\\usepackage[no-math]{fontspec}\\fi")
    # Chemistry typed into boxes (the chemistry editor writes \ce{…};
    # chemfig structures are normally placed as compiled pictures).
    _texts = " ".join(
        [getattr(o, "text", "") or "" for o in _all_objs]
        + [c for o in _all_objs if isinstance(o, SlideTable)
           for row in o.rows for c in row])
    if "\\ce{" in _texts or "\\pu{" in _texts:
        lines.append("\\usepackage[version=4]{mhchem}")
    if "\\chemfig" in _texts:
        lines.append("\\usepackage{chemfig}")
    if "\\uline{" in _texts or "\\sout{" in _texts:
        # Underline / strikethrough that still break across lines.
        lines.append("\\usepackage[normalem]{ulem}")
    if any(isinstance(o, SlideText) and getattr(o, "columns", 1) > 1
           for o in _all_objs):
        lines.append("\\usepackage{multicol}")
    if any(isinstance(o, SlideVideo) and not o.poster for o in _all_objs):
        # the ▶ glyph on the video placeholder
        lines.append("\\usepackage{amssymb}")
    if any(callout_kind(o) for o in _all_objs):
        lines.append("\\usepackage[skins]{tcolorbox}")     # kTeX's Boxes
    needs_tikz = any(isinstance(o, (SlideLine, SlideShape)) or _has_frame(o)
                     for o in _all_objs)
    needs_opacity = any(isinstance(o, SlidePicture) and o.opacity < 1.0
                        for o in _all_objs)
    needs_shadow = any(getattr(o, "shadow", False) for o in _all_objs)
    if theme_colours(deck).get("deco") and not (needs_tikz or needs_opacity):
        lines.append("\\usepackage{tikz}")      # the theme's decoration
    if needs_tikz or needs_opacity:
        # tikz also drives image opacity (a node with opacity= tints it).
        lines.append("\\usepackage{tikz}")
    if needs_tikz:
        lines.append("\\usetikzlibrary{arrows.meta}")
        if needs_shadow:
            lines.append("\\usetikzlibrary{shadows}")
    if any((isinstance(o, SlidePicture) or (isinstance(o, SlideVideo)
                                             and o.poster))
           and _has_crop(o) for o in _all_objs):
        # adjustbox supplies \adjincludegraphics with \width-relative trim.
        lines.append("\\usepackage{adjustbox}")
    if any(isinstance(o, SlideTable) for o in _all_objs):
        lines.append("\\usepackage{colortbl}")
        for name, hexv in (("ksTblHead", TABLE_HEADER_BG),
                           ("ksTblHeadFg", TABLE_HEADER_FG),
                           ("ksTblRule", TABLE_RULE),
                           ("ksTblCap", TABLE_CAPTION_FG)):
            lines.append(f"\\definecolor{{{name}}}{{HTML}}{{{_hex_to_rgb_arg(hexv)}}}")
    lines += [
        "\\usepackage[absolute,overlay]{textpos}",
        "\\usepackage{graphicx}",
    ]
    # The content "gap": inset the textpos grid so 0..1 maps inside the
    # page minus the margin, matching the canvas.
    g = max(0.0, min(0.45, deck.gap))
    span = _fmt(1 - 2 * g)
    lines += [
        f"\\setlength{{\\TPHorizModule}}{{{span}\\paperwidth}}",
        f"\\setlength{{\\TPVertModule}}{{{span}\\paperheight}}",
        f"\\textblockorigin{{{_fmt(g)}\\paperwidth}}{{{_fmt(g)}\\paperheight}}",
    ]
    # Navigation symbols. On decorated frames beamer already shows them at the
    # bottom-right, so we leave its template alone — the native, single-command
    # behaviour, with no per-frame overlay. We only clear the template (and
    # re-insert the symbols per frame via textpos) for plain frames, where
    # beamer drops them along with the footline; or clear it outright to hide
    # them when the user turned them off.
    # beamer shrinks nested list items to a fixed \small / \footnotesize
    # (10 / 8 pt) whatever the box's \fontsize, so a sub-item in a 24 pt box
    # came out tiny. Keep the box's size, as the canvas shows it.
    lines += ["\\setbeamerfont{itemize/enumerate subbody}{size=\\relax}",
              "\\setbeamerfont{itemize/enumerate subsubbody}{size=\\relax}"]
    if not (deck.nav_symbols and not deck.plain_frames):
        lines.append("\\setbeamertemplate{navigation symbols}{}")
    lines += _header_footer_lines(deck)
    if deck.title:
        lines.append(f"\\title{{{deck.title}}}")
    if deck.author:
        lines.append(f"\\author{{{deck.author}}}")
    lines += ["", "\\begin{document}"]
    counter = [0]
    slots = footer_slots(deck)
    for i, slide in enumerate(deck.slides):
        if getattr(slide, "hidden", False):
            continue              # hidden: not in the PDF / slideshow
        lines.append("")          # blank line between slides
        # PowerPoint's "Don't show on title slide": the first slide.
        foot = (("", "", "") if i == 0 and getattr(deck, "hf_skip_title",
                                                     False) else slots)
        # Behind the slide: the main master, then its layout's master
        # (PowerPoint's order); the layout's background when it has none.
        objs, lay_bg = backdrop_of(deck, slide)
        if lay_bg and not slide.bg:
            slide = replace(slide, bg=lay_bg)
        lines.append(_serialize_slide(slide, deck.plain_frames, g, counter,
                                      getattr(deck, "page_number", "none"),
                                      deck.nav_symbols, i,
                                      master=Slide(objects=objs) if objs
                                      else None,
                                      footer=foot))
    lines += ["", "\\end{document}"]
    return "\n".join(lines) + "\n"


# Bullet probes: extra pages at the end of the backdrop PDF, each holding a
# real itemize at one font size — level 1, 2 and 3 on rows at the fractions
# below — so the canvas can copy the theme's actual bullets (shape, colour,
# size and offset from the text) instead of guessing them.
PROBE_SIZES = (11, 18, 28, 40)         # pt; the canvas scales the nearest
PROBE_LEVELS = 3
_PROBE_X, _PROBE_W = 0.04, 0.6         # textblock column (module units)
_PROBE_ROWS = (0.04, 0.36, 0.68)       # textblock tops (module units)
_PROBE_ROW_H = 0.3


def probe_cell(deck: Deck, level: int) -> tuple[float, float, float, float]:
    """Where bullet probe *level* (1-based) sits on its page, as fractions
    of the page: (x0, y0, x1, y1). Mirrors the textpos grid of
    serialize_deck (the deck's gap insets the modules)."""
    g = max(0.0, min(0.45, deck.gap))
    span = 1 - 2 * g
    y = _PROBE_ROWS[level - 1]
    return (g + (_PROBE_X - 0.02) * span, g + y * span,
            g + (_PROBE_X + _PROBE_W) * span, g + (y + _PROBE_ROW_H) * span)


def probe_list_left(deck: Deck) -> float:
    """x of the probe lists' left edge, as a fraction of the page."""
    g = max(0.0, min(0.45, deck.gap))
    return g + _PROBE_X * (1 - 2 * g)


def _probe_frame(size: int) -> list[str]:
    lead = int(round(size * 1.2))
    lines = ["{%  bullet probe (kSlide canvas) — not a slide",
             "\\setbeamercolor{background canvas}{bg=white}",
             # Black on white whatever the theme: the canvas tints the
             # bullet with the theme's text colour.
             "\\setbeamercolor{normal text}{fg=black,bg=white}",
             "\\setbeamercolor{itemize/enumerate body}{fg=black}",
             "\\setbeamercolor{itemize/enumerate subbody}{fg=black}",
             "\\setbeamercolor{itemize/enumerate subsubbody}{fg=black}",
             "\\setbeamertemplate{background canvas}[default]",
             "\\setbeamertemplate{background}{}",
             "\\setbeamertemplate{navigation symbols}{}",
             "\\begin{frame}[plain,noframenumbering]"]
    for level in range(1, PROBE_LEVELS + 1):
        y = _PROBE_ROWS[level - 1]
        # Outer levels get an empty label so only the probed bullet inks.
        body = "\\item x"
        for _ in range(level - 1):
            body = f"\\item[] \\begin{{itemize}}{body}\\end{{itemize}}"
        lines += [
            f"\\begin{{textblock}}{{{_fmt(_PROBE_W)}}}"
            f"({_fmt(_PROBE_X)},{_fmt(y)})",
            f"{{\\raggedright\\color{{black}}"
            f"\\fontsize{{{size}}}{{{lead}}}\\selectfont "
            f"\\begin{{itemize}}{body}\\end{{itemize}}\\par}}",
            "\\end{textblock}"]
    lines += ["\\end{frame}", "}"]
    return lines


NO_MASTER_MARK = "% KherveSlide backdrop without the master\n"


def serialize_backdrop(deck: Deck, master: bool = True,
                       edit_layout: str | None = None, at: int = 0) -> str:
    """The presentation with every slide's own objects removed — only what
    the beamer theme draws around them is left: the frame title bar,
    headline / footline, slide numbers, navigation symbols, background and
    the master slide. Page *i* of its PDF is the "empty" themed slide *i*;
    the canvas lays it under the editable boxes so the Visual page looks
    like the LaTeX one. Each frame keeps an invisible ``\\mbox{}`` so an
    empty slide still ships out a page and the page numbers line up.

    After the slides come one bullet-probe page per PROBE_SIZES entry
    ([plain,noframenumbering], so the slide count is unchanged).

    With *master* False the master slide's objects are left out too (and
    the source starts with NO_MASTER_MARK): the page under the canvas
    while the master itself is being edited there. With *edit_layout*,
    the layout master of that name is being edited: page *at* becomes a
    slide of that layout, the main master behind it, without the layout's
    own objects (they are on the canvas)."""
    from .model import LayoutMaster
    # Every slide — hidden ones too — so page i stays slide i.
    slides = [Slide(objects=[], title=s.title, bg=s.bg, bg_alpha=s.bg_alpha,
                    free=s.free, layout=s.layout,
                    hide_master=s.hide_master)
              for s in deck.slides]
    layouts = list(getattr(deck, "layout_masters", []) or [])
    if edit_layout is not None:
        layouts = [replace(lm, slide=replace(lm.slide, objects=[]))
                   if lm.name == edit_layout else lm for lm in layouts]
        if 0 <= at < len(slides):
            slides[at] = Slide(layout=edit_layout)
    bare = replace(deck, slides=slides, layout_masters=layouts)
    if not master:
        bare = replace(bare, master=Slide(), layout_masters=[
            replace(lm, slide=replace(lm.slide, objects=[]))
            if isinstance(lm, LayoutMaster) else lm for lm in layouts])
    tex = serialize_deck(bare)
    if not master:
        tex = NO_MASTER_MARK + tex
    tex = tex.replace("\\end{frame}", "  \\mbox{}\n\\end{frame}")
    probes = []
    for size in PROBE_SIZES:
        probes += [""] + _probe_frame(size)
    return tex.replace("\n\\end{document}",
                       "\n" + "\n".join(probes) + "\n\n\\end{document}")


def deck_typeface(deck: Deck) -> str:
    """The presentation's FONT_FAMILIES key ("" = beamer's Latin Modern);
    the canvas draws its text in that face when it can load it."""
    return getattr(deck, "font", "") or ""


def deck_body_family(deck: Deck) -> str:
    """"rm" when the presentation's typeface is a serif one, else "sf" —
    beamer's sans default. The canvas follows it."""
    entry = FONT_FAMILIES.get(deck_typeface(deck))
    if entry and "\\usefonttheme{serif}" in entry[1]:
        return "rm"
    return "sf"


# ---- Home > Font helpers: whole-box formatting on a box's LaTeX source ----

_STRUCT_RE = re.compile(r"\s*\\(begin|end)\{(itemize|enumerate)\}")


def wrap_text_runs(text: str, cmd: str, arg: str = "") -> str:
    """Wrap every line of *text* in ``\\cmd{arg}{…}`` (``\\cmd{…}`` with no
    arg), leaving list structure alone and keeping ``\\item`` outside — the
    whole-box form of Underline, Strikethrough and Highlight."""
    out = []
    for ln in (text or "").split("\n"):
        if not ln.strip() or _STRUCT_RE.match(ln):
            out.append(ln)
            continue
        m = re.match(r"(\s*\\item\s*)(.*)$", ln)
        lead, body = (m.group(1), m.group(2)) if m else ("", ln)
        if not body.strip():
            out.append(ln)
            continue
        out.append(f"{lead}\\{cmd}{arg}{{{body}}}")
    return "\n".join(out)


# Inline commands Clear Formatting removes (keeping their text); the ones
# taking a colour first have that argument dropped too.
_CLEAR_CMDS = ("textbf", "textit", "emph", "uline", "sout", "underline",
               "textsuperscript", "textsubscript", "textsc", "texttt")
_CLEAR_COLOUR_CMDS = ("textcolor", "colorbox")


def _brace_end(s: str, i: int) -> int:
    """Index just past the {…} group opening at s[i]."""
    depth = 0
    for k in range(i, len(s)):
        if s[k] == "{" and (k == 0 or s[k - 1] != "\\"):
            depth += 1
        elif s[k] == "}" and (k == 0 or s[k - 1] != "\\"):
            depth -= 1
            if depth == 0:
                return k + 1
    return len(s)


def clear_inline_format(text: str) -> str:
    """Home > Clear All Formatting on the source: drop bold / italic /
    underline / strike / scripts / colour / highlight commands and keep
    the words (lists and maths stay)."""
    names = "|".join(_CLEAR_CMDS + _CLEAR_COLOUR_CMDS)
    pat = re.compile(r"\\(" + names + r")(\[[^\]]*\])?\{")
    s = text or ""
    while True:
        m = pat.search(s)
        if not m:
            return s
        start = m.end() - 1
        if m.group(1) in _CLEAR_COLOUR_CMDS:        # skip the colour arg
            nxt = _brace_end(s, start)
            if nxt >= len(s) or s[nxt] != "{":
                s = s[:m.start()] + s[nxt:]
                continue
            start = nxt
        end = _brace_end(s, start)
        s = s[:m.start()] + s[start + 1:end - 1] + s[end:]


def change_case(text: str, mode: str) -> str:
    """Home > Change Case: sentence, lower, upper, title or toggle — on the
    words only, never on LaTeX commands or maths."""
    parts = re.split(r"(\\[A-Za-z]+\*?|\$[^$]*\$|\\\(.*?\\\)|\\\[.*?\\\])",
                     text or "", flags=re.S)
    words = [p if k % 2 else None for k, p in enumerate(parts)]
    # Sentence case needs to know where sentences start across parts.
    start = [True]

    def conv(seg: str) -> str:
        if mode == "upper":
            return seg.upper()
        if mode == "lower":
            return seg.lower()
        if mode == "toggle":
            return seg.swapcase()
        if mode == "title":
            return re.sub(r"[A-Za-z][A-Za-z']*",
                          lambda m: m.group(0)[0].upper()
                          + m.group(0)[1:].lower(), seg)
        out = []                                  # sentence
        for ch in seg:
            if ch.isalpha():
                out.append(ch.upper() if start[0] else ch.lower())
                start[0] = False
            else:
                if ch in ".!?\n":
                    start[0] = True
                out.append(ch)
        return "".join(out)

    return "".join(p if words[k] is not None else conv(p)
                   for k, p in enumerate(parts))
