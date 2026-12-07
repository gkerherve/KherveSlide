"""Pre-cache exactly what kSlide compiles, for fast offline use.

KherveTeX's generic bundle download doesn't cache the beamer, textpos,
tikz or colortbl that kSlide emits, so the first real compile still hit
the network. This warms the tectonic cache with a presentation in each
slide theme (Light, Dark) plus all the packages, so once it's run online
every later compile is fully offline.
"""
from __future__ import annotations

import tempfile
from pathlib import Path

from .compiler import compile_tex, tectonic_available

# Every package / tikz library the serializer can emit, so warming caches
# them all (a deck using cropped images, shadows or tables then needs no net).
_PKGS = (
    "\\usepackage{lmodern}"
    "\\usepackage[absolute,overlay]{textpos}"
    "\\usepackage{graphicx}\\usepackage{tikz}"
    "\\usetikzlibrary{arrows.meta}\\usetikzlibrary{shadows}"
    "\\usepackage{adjustbox}\\usepackage{colortbl}\\usepackage{geometry}")
_BODY = ("\\begin{document}\\begin{frame}{T}Hi "
         "\\begin{itemize}\\item a\\end{itemize}\\end{frame}\\end{document}")


def _documents() -> list[tuple[str, str]]:
    docs = [("packages",
             "\\documentclass[aspectratio=169]{beamer}" + _PKGS
             + "\\geometry{papersize={20cm,12cm}}" + _BODY)]
    # The two slide themes, through the serializer itself.
    from .model import SLIDE_THEMES, Deck, Slide, SlideText
    from .serializer import serialize_deck
    for t in SLIDE_THEMES:
        docs.append((f"theme {t}", serialize_deck(Deck(theme=t, slides=[
            Slide(title="T", objects=[SlideText(
                text="\\begin{itemize}\\item a\\end{itemize}")])],
            foot_center="x"))))
    # Maths at every text size: a superscript in small text asks Latin
    # Modern for its smaller optical sizes (lmsy8, lmmi6…), which a big-
    # text document never loads — without this, "mol$^{-1}$" in a 12 pt
    # box failed to compile offline.
    maths = ("mol$^{-1}$, $x_2^{n}$, $\\frac{a}{b}$, $\\sqrt{\\alpha}$, "
             "$\\sum_{i=1}^{n} \\pm \\leq \\infty$, $\\mathbf{v}$, "
             "$\\mathcal{L}$")
    docs.append(("maths sizes", serialize_deck(Deck(slides=[Slide(
        title="T $x^2$", objects=[
            SlideText(text=maths, font_pt=pt, y=0.02 * i, h=0.05, w=0.9)
            for i, pt in enumerate((5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 16,
                                    18, 20, 24, 28, 32, 40, 48, 60))])]))))
    # The presentation typefaces (serializer.FONT_FAMILIES, set by a
    # PowerPoint import) are extra CTAN packages — warm them too.
    from .serializer import FONT_FAMILIES
    for key, (_label, pkg_lines) in FONT_FAMILIES.items():
        docs.append((f"font {key}",
                     "\\documentclass{beamer}" + _PKGS + "".join(pkg_lines)
                     + _BODY))
    # The builders: flowcharts (TikZ shape libraries) and chemistry
    # (mhchem reactions, chemfig structures).
    from . import chemfig, flowchart
    docs.append(("flowchart", flowchart.standalone_doc(
        flowchart.template_algorithm())))
    docs.append(("chemistry", chemfig.build_preview_doc(
        "\\chemfig{*6(=-=-=-)}\\quad\\ce{2H2 + O2 -> 2H2O}").replace(
        "\\usepackage{chemfig}",
        "\\usepackage{chemfig}\\usepackage[version=4]{mhchem}")))
    # kTeX's elements (Insert / Math / Science / Office): each one's own
    # packages — circuitikz, modiagram, quantikz, tkz-euclide, tikzlings…
    from . import ktex_elements
    if ktex_elements.available():
        for k in ktex_elements.kinds():
            if k in ktex_elements.PAGE_KINDS:
                continue
            docs.append((f"element {k}", ktex_elements.figure_doc(
                k, ktex_elements.defaults(k), 12)))
    return docs


def packages_cached() -> bool:
    """True when tectonic can compile a representative kSlide document
    from its LOCAL CACHE alone (``--only-cached``, no network).

    Lets the app notice an already-warmed cache — packages fetched on an
    earlier run, or by the sister app / another install sharing tectonic's
    cache — instead of relying solely on a per-machine settings flag (which is
    why a prior download "wasn't seen"). The tectonic cache persists on disk,
    so once warm it stays warm."""
    if not tectonic_available():
        return False
    wd = Path(tempfile.gettempdir()) / "kherveslide_cachecheck"
    tex = ("\\documentclass[aspectratio=169]{beamer}" + _PKGS
           + "\\geometry{papersize={20cm,12cm}}" + _BODY)
    return compile_tex(tex, wd, "probe", only_cached=True).ok


def download_offline(on_output=None, force=False) -> bool:
    """Warm tectonic's cache with a beamer doc for the core packages and every
    theme / colour theme, so later compiles are fully offline.

    Each doc that already compiles from the cache alone is skipped (a fast
    ``--only-cached`` probe), so this is idempotent and only fetches what's
    genuinely missing — it no longer bails out just because the *core* packages
    are cached (which left every theme un-warmed and still hitting the net).
    Pass ``force=True`` to re-warm everything regardless."""
    if not tectonic_available():
        return False
    wd = Path(tempfile.gettempdir()) / "kherveslide_warm"
    docs = _documents()
    n = len(docs)
    ok = True
    fetched = 0
    for i, (name, tex) in enumerate(docs, 1):
        # Skip docs already fully cached so we don't re-download them.
        if not force and compile_tex(tex, wd / "probe", "p", only_cached=True).ok:
            if on_output:
                on_output(f"[{i}/{n}] {name}: already cached")
            continue
        if on_output:
            on_output(f"[{i}/{n}] caching {name}…")
        # prefer_cached=False: the warm-up exists to DOWNLOAD, so go straight
        # to the network instead of the offline-first path every other compile
        # uses.
        if compile_tex(tex, wd, "warm", prefer_cached=False).ok:
            fetched += 1
        else:
            ok = False
    if on_output:
        if ok and fetched == 0:
            on_output("Offline cache already complete — nothing to download.")
        elif ok:
            on_output(f"Offline cache ready ({fetched} newly cached) — "
                      "compiling now works without internet.")
        else:
            on_output("Some packages could not be cached (check your "
                      "connection) — the rest are ready for offline use.")
    return ok
