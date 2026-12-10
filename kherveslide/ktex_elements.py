"""kTeX's elements in kSlide: timeline, checklist, Gantt chart, charts,
Venn diagram, unit cells, mind maps, invoices… — about 125 kinds.

kTeX (the React app) draws each element from its settings in TypeScript;
``packaging/vendor_ktex.py`` bundles that code into ``ktex/elements.js``
and this module runs it in PySide6's QJSEngine, so kSlide's elements are
kTeX's, LaTeX for LaTeX. It also serves kTeX's ribbon (``ktex/ribbon.json``:
the same groups, labels, tooltips and menus), its icons (SVG text from
kTeX's own icon code, painted with QSvgRenderer) and each element's
settings type (``ktex/schema.json``) for the element editor.

An element on a slide is compiled once to a vector PDF placed as a picture
(as chemfig structures and flowcharts are); its settings sit beside it as
``<name>.ktex.json`` so a double-click reopens the editor.
"""
from __future__ import annotations

import copy
import json
import re
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent / "ktex"
SIDECAR = ".ktex.json"

# kTeX's command ids that insert an element with preset settings.
PRESETS: dict[str, tuple[str, dict]] = {
    "of_tree_family": ("tree", {"style": "family"}),
    "of_cal_month": ("calendar", {"view": "month"}),
    "of_cal_week": ("calendar", {"view": "week"}),
    "of_cal_day": ("calendar", {"view": "day"}),
}

# kTeX elements that are whole printed pages (positioned on the A4 sheet:
# business cards, labels, envelopes, tickets, a mail merge) — meaningless
# on a slide, so kSlide leaves them out.
PAGE_KINDS = {"cards", "envelope", "labels", "tickets", "mailmerge"}

# Icon colours: kTeX's CSS variables (index.css), light and dark.
_ICON_VARS = {
    False: {"ink": "#424242", "blue": "#2b579a", "paper": "#ffffff",
            "tint": "#dce8f7", "fg": "#222222", "accent": "#1a6dd8",
            "accent2": "#d96b00"},
    True: {"ink": "#d6d6d6", "blue": "#7aa7e8", "paper": "#3a3a3a",
           "tint": "#2f4a70", "fg": "#dddddd", "accent": "#6cb4ff",
           "accent2": "#f0a050"},
}


class ElementError(RuntimeError):
    pass


_engines: dict[int, object] = {}


def _js():
    """The QJSEngine with kTeX's bundle loaded — one per thread (a QObject
    stays with its thread; the offline warm-up runs on a worker)."""
    import threading
    tid = threading.get_ident()
    _engine = _engines.get(tid)
    if _engine is None:
        # kTeX's bundle hoists functions; Qt warns about each one.
        from PySide6.QtCore import QLoggingCategory
        QLoggingCategory.setFilterRules("qt.qml.usedbeforedeclared=false")
        from PySide6.QtQml import QJSEngine
        eng = QJSEngine()
        src = (HERE / "elements.js").read_text(encoding="utf-8")
        r = eng.evaluate(src, "elements.js")
        if r.isError():
            raise ElementError(f"kTeX's elements failed to load: "
                               f"{r.toString()}")
        _engine = _engines[tid] = eng
    return _engine


def _call(fn: str, *args):
    """kTeX.<fn>(*args) with JSON in and out."""
    eng = _js()
    js_args = ", ".join(json.dumps(a) for a in args)
    r = eng.evaluate(f"JSON.stringify(kTeX.{fn}({js_args}))")
    if r.isError():
        raise ElementError(f"{fn}: {r.toString()}")
    s = r.toString()
    return None if s in ("", "undefined") else json.loads(s)


def available() -> bool:
    try:
        _js()
        return True
    except Exception:   # noqa: BLE001 — no QtQml, missing bundle…
        return False


@lru_cache(maxsize=1)
def _defaults() -> dict:
    eng = _js()
    r = eng.evaluate("JSON.stringify(kTeX.DEFAULTS)")
    return json.loads(r.toString())


@lru_cache(maxsize=1)
def _names() -> dict:
    eng = _js()
    return json.loads(eng.evaluate("JSON.stringify(kTeX.WIDGET_NAMES)")
                      .toString())


def kinds() -> list[str]:
    return list(_defaults())


def name(kind: str) -> str:
    return _names().get(kind, kind.title())


def defaults(kind: str) -> dict:
    d = _defaults()
    if kind not in d:
        raise ElementError(f"no element {kind!r}")
    return copy.deepcopy(d[kind])


def latex(kind: str, data: dict) -> str:
    """The element's LaTeX, as kTeX writes it."""
    return _call("widgetLatex", kind, data) or ""


def widget_text(kind: str, data: dict) -> str:
    """kTeX's block text: '% kTeX <kind> {json}' then the LaTeX."""
    return _call("widgetText", kind, data) or ""


def preamble(kind: str, data: dict) -> tuple[list[str], str]:
    """([packages], definitions) the element needs."""
    pkgs, defs = _call("widgetPreamble", [widget_text(kind, data)])
    return list(dict.fromkeys(pkgs)), defs


def _usepackage(p: str) -> str:
    if p.startswith("["):
        opt, _, name_ = p[1:].partition("]")
        return f"\\usepackage[{opt}]{{{name_}}}"
    return f"\\usepackage{{{p}}}"


def figure_doc(kind: str, data: dict, width_cm: float) -> str:
    """A document drawing the element *width_cm* wide, in beamer's sans
    serif, on a tall page: compiled, then crop_pdf() trims the page to the
    element. (Not standalone — its float handling breaks kTeX's algorithm
    — nor preview's tightpage, which loses TikZ's ball shading.)"""
    pkgs, defs = preamble(kind, data)
    body = latex(kind, data)
    if kind == "sidebar":
        # kTeX floats it beside the next paragraph (wrapfig); on a slide
        # it is just the panel.
        body = re.sub(r"\\begin\{wrapfigure\}\{[a-z]\}\{[^}]*\}",
                      r"\\begin{minipage}{\\linewidth}", body)
        body = body.replace(r"\end{wrapfigure}", r"\end{minipage}")
        pkgs = [p for p in pkgs if p != "wrapfig"]
    w = max(2.0, float(width_cm))
    lines = [r"\documentclass{article}",
             f"\\usepackage[paperwidth={w + 2:.2f}cm,paperheight=150cm,"
             r"margin=1cm]{geometry}",
             r"\usepackage{fontspec}",
             r"\renewcommand{\familydefault}{\sfdefault}",
             r"\usepackage{amsmath,amssymb}",
             r"\usepackage{graphicx}",
             r"\pagestyle{empty}"]
    if "xcolor" in pkgs or "tikz" not in pkgs:
        pkgs = ["xcolor"] + [p for p in pkgs if p != "xcolor"]
    seen = set()
    for p in pkgs:
        if p in seen or p in ("graphicx", "fontspec", "geometry"):
            continue
        seen.add(p)
        lines.append(_usepackage(p))
    if defs:
        lines.append(defs)
    lines += [r"\begin{document}",
              r"\noindent",
              f"\\begin{{minipage}}[t]{{{w:.2f}cm}}",
              r"\setlength{\parindent}{0pt}",
              body.strip(),
              r"\end{minipage}",
              r"\end{document}", ""]
    return "\n".join(lines)


def crop_pdf(pdf: Path, margin_pt: float = 2.0) -> bool:
    """Trim *pdf*'s first page to what is drawn on it (plus a hair), and
    drop any other page. True if it was cropped."""
    import pymupdf
    pdf = Path(pdf)
    doc = pymupdf.open(str(pdf))
    try:
        if doc.page_count < 1:
            return False
        if doc.page_count > 1:
            doc.select([0])
        page = doc[0]
        box = pymupdf.Rect()
        for _kind, r in page.get_bboxlog():
            r = pymupdf.Rect(r)
            if r.is_empty or r.is_infinite or r.width > page.rect.width * 4:
                continue
            box |= r
        if box.is_empty:
            return False
        box = (box + (-margin_pt, -margin_pt, margin_pt, margin_pt)) \
            & page.rect
        # set_mediabox takes PDF coordinates (origin bottom-left).
        r = box * ~page.transformation_matrix
        page.set_mediabox(pymupdf.Rect(r).normalize())
        tmp = pdf.with_name(pdf.stem + ".crop.pdf")
        doc.save(str(tmp), garbage=3, deflate=True)
    finally:
        doc.close()
    tmp.replace(pdf)
    return True


# ---------------------------------------------------------------- sidecar

def sidecar_for(pdf: Path) -> Path:
    return pdf.with_name(pdf.stem + SIDECAR)


def read_sidecar(pdf: Path) -> tuple[str, dict, float] | None:
    """(kind, data, width_cm) of the element compiled to *pdf*, if any."""
    p = sidecar_for(Path(pdf))
    if not p.is_file():
        return None
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return str(d["kind"]), dict(d["data"]), float(d.get("width_cm", 12))
    except (ValueError, KeyError, TypeError):
        return None


def write_sidecar(pdf: Path, kind: str, data: dict, width_cm: float):
    sidecar_for(Path(pdf)).write_text(json.dumps(
        {"kind": kind, "data": data, "width_cm": round(width_cm, 2)},
        indent=1, ensure_ascii=False), encoding="utf-8")


# ---------------------------------------------------------------- ribbon

@lru_cache(maxsize=1)
def ribbon() -> dict:
    """kTeX's Insert / Math / Science / Office tabs and their commands."""
    return json.loads((HERE / "ribbon.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def schema() -> dict:
    return json.loads((HERE / "schema.json").read_text(encoding="utf-8"))


def command_kind(cid: str) -> tuple[str, dict] | None:
    """(kind, preset settings) a kTeX command inserts, or None when the
    command is not an element (a dialog kSlide has its own way of doing,
    or one it does not have)."""
    if cid in PRESETS:
        kind, preset = PRESETS[cid]
        return kind, dict(preset)
    for pre in ("ins_", "sci_", "of_"):
        if cid.startswith(pre):
            k = cid[len(pre):]
            if k in _defaults() and k not in PAGE_KINDS:
                return k, {}
    return None


def initial_data(cid: str) -> tuple[str, dict] | None:
    ck = command_kind(cid)
    if ck is None:
        return None
    kind, preset = ck
    data = defaults(kind)
    for k, v in preset.items():
        if k in data or k in schema().get(kind, {}).get("fields", {}):
            data[k] = v
    if kind == "notebook" and "date" in data:
        import datetime
        data["date"] = datetime.date.today().isoformat()
    return kind, data


def icon_svg(name_: str, arg: str | None = None, dark: bool = False) -> str:
    """kTeX's icon as SVG text, its colour variables filled in."""
    eng = _js()
    r = eng.evaluate(f"kTeX.iconSvg({json.dumps(name_)}, "
                     f"{json.dumps(arg or '')})")
    svg = "" if r.isError() else r.toString()
    for k, v in _ICON_VARS[dark].items():
        svg = svg.replace(f"var(--icon-{k})", v)
    return svg


def qicon(name_: str, arg: str | None = None, dark: bool = False):
    """A QIcon painted from kTeX's SVG icon (None if kTeX has none)."""
    from PySide6.QtCore import QByteArray, QRectF, Qt
    from PySide6.QtGui import QIcon, QPainter, QPixmap
    from PySide6.QtSvg import QSvgRenderer
    svg = icon_svg(name_, arg, dark)
    if not svg:
        return None
    rend = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    if not rend.isValid():
        return None
    icon = QIcon()
    for px in (16, 24, 32, 48, 64):
        pm = QPixmap(px, px)
        pm.fill(Qt.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.Antialiasing)
        rend.render(p, QRectF(0, 0, px, px))
        p.end()
        icon.addPixmap(pm)
    return icon


def checklist_hits(pdf: Path, data: dict) -> list[dict]:
    """Where each checklist item sits in its compiled *pdf*, so the canvas
    can tick it or retype it in place (as kTeX does on its page). One dict
    per item found: ``i`` (its index), ``box`` and ``text`` — (x0, y0, x1,
    y1) fractions of the page: the tick column left of the words, and the
    words themselves to the right edge."""
    import pymupdf
    items = list((data or {}).get("items") or [])
    out: list[dict] = []
    try:
        doc = pymupdf.open(str(pdf))
    except Exception:          # noqa: BLE001
        return out
    try:
        if not doc.page_count:
            return out
        page = doc[0]
        pr = page.rect
        if pr.width <= 0 or pr.height <= 0:
            return out
        words = page.get_text("words")      # x0 y0 x1 y1 word …
        used: set[int] = set()
        last_y = -1.0
        for i, it in enumerate(items):
            first = (str(it.get("text", "")).split() or [""])[0]
            hit = None
            for n, w in enumerate(words):
                if n in used or w[1] < last_y - 1:
                    continue
                if first and (w[4] == first or w[4].startswith(first[:6])):
                    hit = n
                    break
            if hit is None:
                continue
            used.add(hit)
            w = words[hit]
            last_y = w[1]
            y0, y1 = w[1] - pr.y0, w[3] - pr.y0
            x = w[0] - pr.x0
            # The row's words, up to the next line.
            right = max([v[2] for v in words
                         if abs(v[1] - w[1]) < 1.5 and v[0] >= w[0]] or [w[2]])
            # The tick sits in the 1.9em margin just left of the words.
            bx0 = max(0.0, x - (y1 - y0) * 2.2)
            out.append({
                "i": i,
                "box": (bx0 / pr.width, y0 / pr.height,
                        max(bx0 + 1, x - 1) / pr.width, y1 / pr.height),
                "text": (x / pr.width, y0 / pr.height,
                         (right - pr.x0) / pr.width, y1 / pr.height),
            })
    finally:
        doc.close()
    return out
