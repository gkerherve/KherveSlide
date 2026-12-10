"""Eight PowerPoint-style SCIENCE example presentations, built like
examples_more.py: full-bleed colour, cards, big numbers, diagrams drawn
from shapes and arrows, and real curves drawn with matplotlib.

Qt-free; the charts are drawn into *assets* the first time (left out if
matplotlib is missing).
"""
from __future__ import annotations

import sys
from pathlib import Path

from .examples import _arrow, _eq, _items, _label, _shape, _t, _table
from .examples_designed import (
    _AR, _agenda, _bg, _card, _circle, _closing, _deck, _heading, _pic,
    _section, _stat,
)
from .examples_more import _bar_rows, _checks, _flow
from .model import Deck, Slide, SlideLine, SlidePicture


_TECTONIC = Path(__file__).resolve().parent.parent / "build" / "tectonic" \
    / "tectonic"


def _element(assets: Path, kind, data, width_cm, x, y, w, fallback=()):
    """One of kTeX's elements, compiled once to assets/figures/<kind>_NNN.pdf
    (cropped, with its .ktex.json beside it so double-click re-edits it)
    and placed *w* wide at x, y. *fallback* objects stand in when kTeX's
    engine or a compiler is missing."""
    try:
        from . import ktex_elements as K
        from PySide6.QtGui import QGuiApplication
        QGuiApplication.instance() or QGuiApplication([])
        if not K.available():
            return list(fallback)
        d = assets / "figures"
        d.mkdir(parents=True, exist_ok=True)
        import hashlib
        import json
        key = hashlib.sha1(json.dumps([kind, data, width_cm],
                                      sort_keys=True).encode()).hexdigest()
        n = int(key[:6], 16) % 1000
        pdf = d / f"{kind}_{n:03d}.pdf"
        if not pdf.exists():
            import shutil
            import subprocess
            import tempfile
            exe = (str(_TECTONIC) if _TECTONIC.exists()
                   else shutil.which("tectonic"))
            if not exe:
                return list(fallback)
            with tempfile.TemporaryDirectory() as tmp:
                tex = Path(tmp) / "el.tex"
                tex.write_text(K.figure_doc(kind, data, width_cm),
                               encoding="utf-8")
                kw = {}
                if sys.platform == "win32":
                    # tectonic is a console program: without this every
                    # figure flashes a terminal while the start page loads.
                    kw["creationflags"] = subprocess.CREATE_NO_WINDOW
                subprocess.run([exe, "-X", "compile", "--only-cached",
                                "el.tex"], cwd=tmp, capture_output=True,
                               timeout=180, **kw)
                out = Path(tmp) / "el.pdf"
                if not out.exists():
                    return list(fallback)
                shutil.copy(out, pdf)
            K.crop_pdf(pdf)
            K.write_sidecar(pdf, kind, data, width_cm)
        import pymupdf
        doc = pymupdf.open(str(pdf))
        r = doc[0].rect
        doc.close()
        h = w * _AR * r.height / r.width
    except Exception:
        return list(fallback)
    return [SlidePicture(path=str(pdf), x=x, y=y, w=w, h=h,
                         keep_aspect=True, locked=False)]


# ----------------------------------------------------------------- helpers
def _dark_heading(text, colour, ink, sub="", sub_colour="#9AA3B8"):
    """_heading for dark slides: light title, accent bar, soft subtitle."""
    out = [_t(text, 0.06, 0.07, 0.88, 0.12, 26, bold=True, color=ink),
           _shape("rect", 0.06, 0.2, 0.06, 0.012, colour)]
    if sub:
        out.append(_t(sub, 0.06, 0.24, 0.88, 0.07, 13, color=sub_colour))
    return out


def _line(x1, y1, x2, y2, color, width=1.5, **kw):
    return SlideLine(x=x1, y=y1, w=x2 - x1, h=y2 - y1, color=color,
                     width_pt=width, **kw)


def _callout(x, y, w, h, value, caption, fill, value_colour="#FFFFFF",
             ink="#FFFFFF", value_pt=34, cap_pt=12):
    """A coloured block holding one big number and a caption."""
    vh = value_pt * 0.0047
    return [_shape("rounded_rect", x, y, w, h, fill),
            _t(value, x, y + 0.03, w, vh, value_pt, bold=True,
               color=value_colour, align="center"),
            _t(caption, x + 0.015, y + 0.04 + vh, w - 0.03,
               h - vh - 0.06, cap_pt, color=ink, align="center")]


def _title(kicker, title, sub, author, kc, tc, sc, ac, w=0.52):
    """The title slide's text: kicker, a two-line 32 pt title, a subtitle
    and the author line, stacked so they never meet."""
    return [_t(kicker, 0.07, 0.2, w, 0.06, 15, bold=True, color=kc),
            _t(title, 0.07, 0.28, w, 0.3, 32, bold=True, color=tc),
            _t(sub, 0.07, 0.61, w, 0.14, 16, color=sc),
            _t(author, 0.07, 0.84, w, 0.06, 12, color=ac)]


def _quiz(qs, colours, ink="#FFFFFF"):
    out = []
    for i, q in enumerate(qs):
        x = 0.06 + (i % 2) * 0.45
        y = 0.3 + (i // 2) * 0.3
        out += [_shape("rounded_rect", x, y, 0.43, 0.27, colours[i]),
                _t(f"Q{i + 1}", x + 0.025, y + 0.03, 0.1, 0.08, 22,
                   bold=True, color=ink),
                _t(q, x + 0.025, y + 0.12, 0.38, 0.13, 15, color=ink)]
    return out


def _mpl():
    """(Figure, numpy) or None without matplotlib."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import numpy as np
        from matplotlib.figure import Figure
    except Exception:
        return None
    return Figure, np


def _style(ax, ink="#404040", grid=""):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(ink)
    ax.tick_params(colors=ink, labelsize=10)
    ax.xaxis.label.set_color(ink)
    ax.yaxis.label.set_color(ink)
    if grid:
        ax.grid(True, color=grid, lw=0.6, alpha=0.7)
        ax.set_axisbelow(True)


def _charts(assets: Path, key: str, draw) -> str:
    """Draw one chart into assets/sci_<key>.png once; "" on failure."""
    path = assets / f"sci_{key}.png"
    if path.exists():
        return str(path)
    lib = _mpl()
    if lib is None:
        return ""
    assets.mkdir(parents=True, exist_ok=True)
    try:
        fig = draw(*lib)
        fig.savefig(path, dpi=200, bbox_inches="tight", transparent=True)
    except Exception:
        return ""
    return str(path)


def _maybe_pic(path, x, y, w, h):
    return [_pic(path, x, y, w, h)] if path else []


# ===================================================== 1. climate science
def _co2_chart(Figure, np):
    fig = Figure(figsize=(6.0, 3.4))
    ax = fig.add_subplot()
    t = np.arange(1958.2, 2025.95, 1 / 12)
    # Mauna Loa-like record: quadratic trend + seasonal cycle.
    trend = 315.0 + 0.78 * (t - 1958) + 0.0128 * (t - 1958) ** 2
    seas = 3.0 * np.sin(2 * np.pi * (t - 0.28)) + 0.8 * np.sin(
        4 * np.pi * (t - 0.1))
    ax.plot(t, trend + seas, color="#D1495B", lw=1.0)
    ax.plot(t, trend, color="#0B3C5D", lw=2.0)
    ax.axhline(280, color="#8A9BA8", lw=1, ls="--")
    ax.text(1960, 284, "pre-industrial, 280 ppm", color="#5C6B77",
            fontsize=9)
    ax.set_ylim(270, 440)
    ax.set_xlim(1956, 2027)
    ax.set_ylabel("CO$_2$ (ppm)")
    ax.set_xlabel("Year")
    _style(ax, "#33475B", grid="#DCE4EA")
    return fig


def climate_briefing(assets: Path) -> Deck:
    navy, red, amber, sea, light = ("#0B3C5D", "#D1495B", "#EDAE49",
                                    "#00798C", "#EEF4F7")
    co2 = _charts(assets, "co2", _co2_chart)
    s = []
    s.append(Slide(objects=[
        _bg(navy),
        _circle(0.8, 0.5, 0.2, sea),
        _circle(0.8, 0.5, 0.2, "", border="#FFFFFF"),
        _shape("ellipse", 0.66, 0.34, 0.2, 0.18, "#3FA34D", opacity=0.8),
        _shape("ellipse", 0.78, 0.56, 0.12, 0.16, "#3FA34D", opacity=0.8),
        _shape("rect", 0.6, 0.88, 0.4, 0.02, red),
        _shape("rect", 0.6, 0.9, 0.4, 0.02, amber),
        *_title("Policy briefing", "Climate science:\\\\where we stand",
                "The evidence, the physics and the choices to 2100",
                "Dr Maren Holt  ·  Earth Systems Institute", amber,
                "#FFFFFF", "#C5D6E3", "#8FA9BF"),
    ]))
    s.append(Slide(objects=[
        *_heading("Agenda", red, navy),
        *_agenda(["The evidence", "Why the planet warms",
                  "Regional impacts", "Scenarios to 2100"], sea, navy),
    ]))
    s.append(_section("01", "The evidence", sea,
                      note="Sixty-seven years of continuous measurement"))
    s.append(Slide(objects=[
        *_heading("Carbon dioxide keeps rising", red, navy,
                  sub="Monthly mean CO$_2$ at a remote Pacific "
                      "observatory, and its trend"),
        *_maybe_pic(co2, 0.04, 0.31, 0.6, 0.62),
        *_callout(0.68, 0.31, 0.26, 0.19, "425 ppm", "annual mean, 2024",
                  light, red, "#33475B", 22),
        *_callout(0.68, 0.515, 0.26, 0.19, "+52\\%", "above pre-industrial",
                  light, sea, "#33475B", 22),
        *_callout(0.68, 0.72, 0.26, 0.19, "+1.2 °C", "warming, 2014–2023",
                  navy, amber, "#FFFFFF", 22),
    ]))
    s.append(_section("02", "Why the planet warms", red,
                      note="An energy budget slightly out of balance"))
    # energy-balance diagram (global means, W m^-2)
    space, atm, ground = "#E3ECF3", "#BFD7EA", "#7A9E57"
    sun, ir = "#E8A317", "#D1495B"
    eb = [
        *_heading("Earth's energy budget", red, navy,
                  sub="Global annual means in W m$^{-2}$"),
        _shape("rect", 0.06, 0.3, 0.64, 0.1, space),
        _t("Space", 0.48, 0.315, 0.2, 0.05, 11, bold=True,
           color="#5C6B77"),
        _shape("rect", 0.06, 0.48, 0.64, 0.14, atm),
        _t("Atmosphere, clouds", 0.48, 0.495, 0.22, 0.05, 11,
           bold=True, color=navy),
        _shape("rect", 0.06, 0.82, 0.64, 0.08, ground),
        _t("Surface", 0.075, 0.835, 0.2, 0.05, 11, bold=True,
           color="#FFFFFF"),
        _circle(0.1, 0.35, 0.03, sun),
        # incoming solar, straight down to the surface
        _arrow(0.16, 0.33, 0.16, 0.81, sun, 3.5),
        _t("340\\\\sunlight", 0.17, 0.66, 0.1, 0.1, 11, bold=True,
           color="#9A6A00"),
        # reflected
        _arrow(0.27, 0.62, 0.27, 0.31, sun, 2.0, style="dashed"),
        _t("100\\\\reflected", 0.28, 0.66, 0.1, 0.1, 11, bold=True,
           color="#9A6A00"),
        # outgoing longwave
        _arrow(0.46, 0.48, 0.46, 0.31, ir, 3.0),
        _t("239 heat out", 0.47, 0.41, 0.15, 0.05, 11, bold=True,
           color=ir),
        # surface emission
        _arrow(0.55, 0.81, 0.55, 0.63, ir, 3.5),
        _t("398\\\\surface", 0.42, 0.69, 0.12, 0.1, 11, bold=True,
           color=ir, align="right"),
        # back radiation
        _arrow(0.64, 0.63, 0.64, 0.81, ir, 3.0, style="dashed"),
        _t("342\\\\back", 0.65, 0.69, 0.06, 0.1, 11, bold=True,
           color=ir),
        *_callout(0.75, 0.3, 0.19, 0.6, "+0.9", "W m$^{-2}$ kept: "
                  "340 in, 339 out. Over 90\\% of it warms the ocean.",
                  navy, amber, value_pt=30, cap_pt=13),
    ]
    s.append(Slide(objects=eb))
    impacts = [("Arctic", "Summer sea ice down 13\\% per decade.", sea),
               ("Mediterranean", "Longer droughts and fire seasons.", red),
               ("South Asia", "Heavier monsoon rain, humid heat.", amber),
               ("Islands", "Rising seas and storm surges.", navy)]
    ic = []
    for i, (t, b, col) in enumerate(impacts):
        objs = _card(0.06 + i * 0.225, 0.3, 0.2, 0.56, t, b, col,
                     badge=str(i + 1))
        objs[-2].font_pt = 12
        objs[-1].font_pt = 11
        ic += objs
    s.append(Slide(objects=[
        *_heading("Regional impacts", red, navy,
                  sub="Observed changes, IPCC AR6 assessment"), *ic]))
    s.append(Slide(objects=[
        *_heading("Milestones in climate science", red, navy),
        *_element(assets, "timeline", {
            "layout": "horizontal", "color": "0B3C5D", "events": [
                {"date": "1896", "title": "Arrhenius",
                 "text": "CO2 doubling would warm the Earth."},
                {"date": "1958", "title": "Keeling curve",
                 "text": "Continuous CO2 record begins."},
                {"date": "1988", "title": "IPCC founded",
                 "text": "Science assessed for governments."},
                {"date": "2015", "title": "Paris Agreement",
                 "text": "Well below 2 C, aim for 1.5 C."},
                {"date": "2023", "title": "Global stocktake",
                 "text": "Transition away from fossil fuels."}]},
            12, 0.06, 0.36, 0.88),
    ]))
    s.append(Slide(objects=[
        *_heading("Scenarios to 2100", red, navy,
                  sub="Warming in 2081–2100 vs 1850–1900; sea-level "
                      "rise by 2100"),
        _table([["Scenario", "Emissions path", "Warming",
                 "Sea level (m)"],
                ["SSP1-1.9", "Net zero CO$_2$ around 2050", "1.4 °C",
                 "0.28–0.55"],
                ["SSP1-2.6", "Net zero CO$_2$ around 2075", "1.8 °C",
                 "0.32–0.62"],
                ["SSP2-4.5", "Roughly current policies", "2.7 °C",
                 "0.44–0.76"],
                ["SSP3-7.0", "Emissions double by 2100", "3.6 °C",
                 "0.55–0.90"],
                ["SSP5-8.5", "Fossil-fuelled growth", "4.4 °C",
                 "0.63–1.01"]],
               0.06, 0.33, 0.88, 0.56, navy, pt=14, striped=True,
               stripe_color=light),
    ]))
    s.append(Slide(objects=[
        _bg(light),
        *_heading("Key messages", red, navy),
        *_card(0.06, 0.3, 0.27, 0.56, "It is us",
               "Humans caused essentially all warming since 1850.", red,
               badge="1", pt=12),
        *_card(0.365, 0.3, 0.27, 0.56, "Every 0.1 °C",
               "Each tenth avoided means fewer extremes.", sea,
               badge="2", pt=12),
        *_card(0.67, 0.3, 0.27, 0.56, "Net zero",
               "Warming stops only at net zero CO$_2$.", navy,
               badge="3", pt=12),
    ]))
    s.append(_closing("Thank you", "m.holt@esi.example  ·  "
                      "Earth Systems Institute", navy, sub_colour=amber))
    return _deck("Climate science briefing", "Earth Systems Institute", s,
                 navy)


# ======================================================== 2. cell biology
def _cycle_chart(Figure, np):
    fig = Figure(figsize=(3.4, 3.4))
    ax = fig.add_subplot()
    hours = [11, 8, 4, 1]
    cols = ["#5E3C99", "#1B998B", "#E84855", "#F9C80E"]
    ax.pie(hours, colors=cols, startangle=90, counterclock=False,
           wedgeprops=dict(width=0.36, edgecolor="white", linewidth=2.5))
    ax.text(0, 0.08, "24 h", ha="center", va="center", fontsize=22,
            fontweight="bold", color="#2B2140")
    ax.text(0, -0.2, "one cycle", ha="center", va="center", fontsize=11,
            color="#6B6080")
    ax.set_aspect("equal")
    return fig


def cell_biology(assets: Path) -> Deck:
    purple, teal, pink, yellow, ink, light = (
        "#5E3C99", "#1B998B", "#E84855", "#F9C80E", "#2B2140", "#F4F1FA")
    cyc = _charts(assets, "cycle", _cycle_chart)
    s = []
    s.append(Slide(objects=[
        _bg(purple),
        _shape("ellipse", 0.58, 0.16, 0.38, 0.68, "#7B5AB8"),
        _shape("ellipse", 0.6, 0.2, 0.34, 0.6, "#F4F1FA", opacity=0.15),
        _shape("ellipse", 0.71, 0.37, 0.12, 0.24, pink),
        _shape("ellipse", 0.745, 0.44, 0.04, 0.08, "#9E2A3A"),
        _shape("ellipse", 0.63, 0.62, 0.07, 0.06, yellow),
        _shape("ellipse", 0.85, 0.28, 0.06, 0.05, yellow),
        _shape("ellipse", 0.86, 0.6, 0.05, 0.08, teal),
        *_title("Biology 101  ·  Lecture 6", "Inside\\\\the cell",
                "Organelles, their jobs, and how one cell becomes two",
                "Prof. Lena Okafor  ·  Life Sciences", yellow, "#FFFFFF",
                "#E2D8F3", "#C9B8E8", w=0.48),
    ]))
    s.append(Slide(objects=[
        *_heading("Today", pink, ink),
        *_agenda(["The eukaryotic cell", "Organelles and their jobs",
                  "The cell cycle and mitosis",
                  "Check your understanding"], purple, ink),
    ]))
    s.append(_section("01", "The eukaryotic cell", teal,
                      note="Membrane-bound compartments, each with a job"))
    # cell diagram
    cx, cy = 0.33, 0.6
    cell = [
        *_heading("An animal cell", pink, ink),
        _shape("ellipse", 0.06, 0.27, 0.54, 0.68, "#FDF3E1",
               border="#C98B2B"),
        # rough ER: thin curved-ish sheets near the nucleus
        _shape("rounded_rect", 0.36, 0.43, 0.1, 0.022, "#8CC7C0"),
        _shape("rounded_rect", 0.37, 0.48, 0.11, 0.022, "#8CC7C0"),
        _shape("rounded_rect", 0.36, 0.53, 0.1, 0.022, "#8CC7C0"),
        # nucleus + nucleolus
        _shape("ellipse", 0.2, 0.42, 0.15, 0.27, "#D9C8F0",
               border=purple),
        _shape("ellipse", 0.25, 0.5, 0.05, 0.09, purple),
        # Golgi: stacked flattened sacs
        _shape("rounded_rect", 0.4, 0.69, 0.1, 0.02, pink),
        _shape("rounded_rect", 0.41, 0.725, 0.08, 0.02, pink),
        _shape("rounded_rect", 0.42, 0.76, 0.06, 0.02, pink),
        # mitochondria
        _shape("ellipse", 0.13, 0.74, 0.08, 0.06, "#F28C28",
               border="#B85E00"),
        _shape("ellipse", 0.47, 0.34, 0.07, 0.055, "#F28C28",
               border="#B85E00"),
        _shape("ellipse", 0.24, 0.82, 0.07, 0.055, "#F28C28",
               border="#B85E00"),
        # lysosomes
        _circle(0.15, 0.4, 0.014, teal),
        _circle(0.53, 0.6, 0.012, teal),
        # ribosomes
        *[_circle(x, y, 0.004, "#333333") for x, y in
          ((0.39, 0.41), (0.43, 0.465), (0.47, 0.465), (0.4, 0.515),
           (0.31, 0.75), (0.34, 0.8), (0.19, 0.62), (0.52, 0.42))],
    ]
    labels = [("Plasma membrane", 0.58, 0.36, "#C98B2B"),
              ("Nucleus (DNA)", 0.32, 0.45, purple),
              ("Nucleolus", 0.28, 0.545, purple),
              ("Rough ER", 0.46, 0.49, "#1B7F78"),
              ("Lysosome", 0.53, 0.6, teal),
              ("Golgi apparatus", 0.5, 0.735, pink),
              ("Mitochondrion", 0.31, 0.85, "#B85E00")]
    for i, (name, px, py, col) in enumerate(labels):
        ly = 0.3 + i * 0.09
        cell += [_line(px, py, 0.7, ly + 0.03, "#8A8A8A", 0.8),
                 _circle(px, py, 0.004, "#555555"),
                 _shape("rect", 0.7, ly + 0.005, 0.008, 0.05, col),
                 _t(name, 0.72, ly, 0.24, 0.06, 14, color=ink)]
    s.append(Slide(objects=cell))
    s.append(Slide(objects=[
        *_heading("Key terms", pink, ink),
        _table([["Organelle", "Structure", "Function"],
                ["Nucleus", "Double membrane, pores", "Holds the DNA"],
                ["Mitochondrion", "Folded inner membrane", "Makes ATP"],
                ["Rough ER", "Sheets with ribosomes", "Builds proteins"],
                ["Golgi apparatus", "Stack of flat sacs",
                 "Sorts and ships proteins"],
                ["Lysosome", "Bag of enzymes", "Digests waste"],
                ["Ribosome", "rRNA and protein", "Reads mRNA"]],
               0.06, 0.28, 0.88, 0.62, purple, pt=14, striped=True,
               stripe_color=light),
    ]))
    s.append(_section("02", "The cell cycle and mitosis", pink,
                      note="One cell becomes two genetically identical "
                           "daughters"))
    s.append(Slide(objects=[
        *_heading("The cell cycle", pink, ink,
                  sub="A typical human cell in culture"),
        *_maybe_pic(cyc, 0.06, 0.3, 0.34, 0.6),
        *[o for i, (ph, hrs, what, col) in enumerate([
            ("G$_1$", "11 h", "the cell grows", purple),
            ("S", "8 h", "DNA is copied", teal),
            ("G$_2$", "4 h", "checks, gets ready", pink),
            ("M", "1 h", "mitosis, division", yellow)])
          for o in (_shape("rounded_rect", 0.46, 0.32 + i * 0.14, 0.06,
                           0.1, col),
                    _label(ph, 0.46, 0.32 + i * 0.14, 0.06, 0.1, 15,
                           color=ink if col == yellow else "#FFFFFF"),
                    _t(hrs, 0.54, 0.335 + i * 0.14, 0.1, 0.07, 18,
                       bold=True, color=ink),
                    _t(what, 0.64, 0.345 + i * 0.14, 0.3, 0.07, 15,
                       color="#555555"))],
    ]))
    s.append(Slide(objects=[
        *_heading("Mitosis in four phases", pink, ink),
        *_flow(["Prophase", "Metaphase", "Anaphase", "Telophase",
                "Cytokinesis"],
               [purple, "#7B5AB8", teal, "#14776B", pink], y=0.36, h=0.17,
               pt=12, arrow=ink,
               notes=["Chromosomes condense; spindle forms",
                      "Chromosomes line up at the equator",
                      "Sister chromatids pulled apart",
                      "Nuclear envelopes re-form",
                      "Cytoplasm splits into two cells"]),
        _shape("rounded_rect", 0.06, 0.76, 0.88, 0.12, light),
        _t("Memory aid: \\textbf{PMAT}, then cytokinesis", 0.08, 0.76, 0.84, 0.12, 15, valign="middle",
           align="center", color=ink),
    ]))
    s.append(Slide(objects=[
        *_heading("Check your understanding", pink, ink),
        *_quiz(["Which organelle makes most of the cell's ATP?",
                "Name the phase where chromosomes line up.",
                "What is the job of the Golgi apparatus?",
                "Why must DNA be copied in S phase?"],
               [purple, teal, pink, "#3E2A66"]),
    ]))
    s.append(_closing("Thank you", "Next week: meiosis  ·  reading: "
                      "chapter 12", purple,
                      sub_colour=yellow))
    return _deck("Inside the cell", "Department of Life Sciences", s,
                 purple)


# =================================================== 3. quantum (dark)
_Q_BG = "#0D1021"


def _wavefn_chart(Figure, np):
    fig = Figure(figsize=(4.6, 3.6))
    ax = fig.add_subplot()
    x = np.linspace(0, 1, 400)
    cols = ["#4CC9F0", "#9D7CFF", "#FFD166"]
    for n, col in zip((1, 2, 3), cols):
        e = n ** 2
        psi = np.sqrt(2) * np.sin(n * np.pi * x)
        ax.axhline(e, color="#3A4066", lw=0.8, ls="--")
        ax.fill_between(x, e, e + 1.1 * psi, color=col, alpha=0.18)
        ax.plot(x, e + 1.1 * psi, color=col, lw=2.2)
        ax.text(1.04, e, f"n = {n}", color=col, va="center", fontsize=11)
    ax.axvline(0, color="#EDEFF7", lw=3)
    ax.axvline(1, color="#EDEFF7", lw=3)
    ax.set_xlim(-0.05, 1.2)
    ax.set_ylim(-0.5, 11.2)
    ax.set_xticks([0, 0.5, 1], ["0", "L/2", "L"])
    ax.set_yticks([1, 4, 9], ["$E_1$", "$4E_1$", "$9E_1$"])
    ax.set_xlabel("position x")
    _style(ax, "#AEB4CC")
    ax.spines["left"].set_visible(False)
    return fig


def _slit_chart(Figure, np):
    fig = Figure(figsize=(1.6, 4.0))
    ax = fig.add_axes([0, 0, 1, 1])
    y = np.linspace(-1, 1, 600)
    beta = 7 * y
    inten = np.cos(np.pi * 6 * y) ** 2 * np.sinc(beta / np.pi) ** 2
    img = np.tile(inten[:, None], (1, 60))
    ax.imshow(img, cmap="magma", aspect="auto", extent=(0, 0.5, -1, 1))
    ax.plot(0.52 + 0.45 * inten, y, color="#4CC9F0", lw=1.6)
    ax.set_xlim(0, 1)
    ax.set_ylim(-1, 1)
    ax.axis("off")
    return fig


def quantum_seminar(assets: Path) -> Deck:
    bg, violet, cyan, gold, ink, soft, panel = (
        _Q_BG, "#9D7CFF", "#4CC9F0", "#FFD166", "#EDEFF7", "#8D93AB",
        "#171B33")
    wf = _charts(assets, "wavefn", _wavefn_chart)
    ds = _charts(assets, "slit", _slit_chart)

    def page(*objs):
        return Slide(objects=[_bg(bg), *objs])

    s = []
    s.append(page(
        _circle(0.78, 0.5, 0.17, "", border="#2C3160"),
        _circle(0.78, 0.5, 0.11, "", border="#3B4280"),
        _circle(0.78, 0.5, 0.04, violet),
        _circle(0.95, 0.5, 0.012, cyan),
        _circle(0.78, 0.5 - 0.11 * _AR, 0.012, gold),
        _circle(0.67, 0.5, 0.012, cyan),
        *_title("Graduate seminar", "Waves of\\\\probability",
                "A first look at quantum mechanics",
                "Dr Ilya Moreau  ·  Theoretical Physics", cyan, ink,
                violet, soft)))
    s.append(page(
        *_dark_heading("Outline", violet, ink),
        *_agenda(["The Schrödinger equation", "A particle in a box",
                  "Wavefunctions and probability",
                  "The double-slit experiment"], "#4B3C99", ink)))
    s.append(page(
        _t("01", 0.08, 0.26, 0.3, 0.2, 60, bold=True, color=cyan),
        _shape("rect", 0.08, 0.52, 0.1, 0.012, cyan),
        _t("Wave mechanics", 0.08, 0.57, 0.84, 0.14, 32, bold=True,
           color=ink),
        _t("Particles described by a wavefunction $\\Psi(x,t)$", 0.08,
           0.72, 0.84, 0.08, 15, color=soft)))
    s.append(page(
        *_dark_heading("The Schrödinger equation", violet, ink),
        _shape("rounded_rect", 0.06, 0.28, 0.88, 0.3, panel),
        _t("time-dependent", 0.08, 0.3, 0.3, 0.05, 12, bold=True,
           color=cyan),
        _eq("i\\hbar\\,\\frac{\\partial \\Psi}{\\partial t} = "
            "-\\frac{\\hbar^2}{2m}\\,\\frac{\\partial^2 \\Psi}"
            "{\\partial x^2} + V(x)\\,\\Psi", 0.06, 0.34, 0.88, 0.2, 20,
            color=ink),
        _shape("rounded_rect", 0.06, 0.62, 0.42, 0.3, panel),
        _t("stationary states", 0.08, 0.64, 0.3, 0.05, 12, bold=True,
           color=gold),
        _eq("\\hat{H}\\,\\psi = E\\,\\psi", 0.06, 0.7, 0.42, 0.16, 24,
            color=ink),
        _shape("rounded_rect", 0.52, 0.62, 0.42, 0.3, panel),
        _t("Born rule", 0.54, 0.64, 0.3, 0.05, 12, bold=True,
           color=violet),
        _t("$|\\psi(x)|^2\\,dx$: the chance of finding the particle "
           "between $x$ and $x+dx$.", 0.54, 0.71, 0.38, 0.18, 14,
           color=ink)))
    # particle in a box: energy levels E_n = n^2 E_1
    lv = [_line(0.1, 0.3, 0.1, 0.9, ink, 3), _line(0.44, 0.3, 0.44, 0.9,
                                                    ink, 3),
          _line(0.1, 0.9, 0.44, 0.9, ink, 3)]
    for n, col in ((1, cyan), (2, violet), (3, gold), (4, "#FF7AA2")):
        y = 0.88 - 0.035 * n * n
        lv += [_line(0.12, y, 0.42, y, col, 2.4),
               _t(f"$n={n}$", 0.46, y - 0.03, 0.07, 0.06, 13, color=col),
               _t(f"$E_{n} = {n * n}E_1$" if n > 1 else "$E_1$", 0.535,
                  y - 0.03, 0.13, 0.06, 13, color=soft)]
    lv += [_t("$V=\\infty$", 0.0, 0.32, 0.1, 0.06, 12, color=soft,
              align="center"),
           _shape("rounded_rect", 0.67, 0.3, 0.27, 0.6, panel),
           _eq("E_n = \\frac{n^2\\pi^2\\hbar^2}{2mL^2}", 0.67, 0.33, 0.27,
               0.18, 20, color=ink),
           _t(_items("Energy is quantised", "Levels grow as $n^2$",
                     "$E_1 > 0$: never at rest"),
              0.685, 0.55, 0.25, 0.32, 12, color=ink)]
    s.append(page(*_dark_heading("A particle in a box", violet, ink,
                                 sub="Infinite square well of width L"),
                  *lv))
    s.append(page(
        *_dark_heading("Wavefunctions", violet, ink,
                       sub="$\\psi_n(x) = \\sqrt{2/L}\\,\\sin(n\\pi x/L)$, "
                           "drawn at their energies"),
        *_maybe_pic(wf, 0.05, 0.3, 0.5, 0.64),
        _t("Nodes", 0.6, 0.34, 0.34, 0.06, 17, bold=True, color=cyan),
        _t("$\\psi_n$ has $n-1$ nodes where the particle is never "
           "found.", 0.6, 0.41, 0.34, 0.12, 14, color=ink),
        _t("Classical limit", 0.6, 0.58, 0.34, 0.06, 17, bold=True,
           color=gold),
        _t("At large $n$, $|\\psi_n|^2$ averages to a flat, classical "
           "distribution.", 0.6, 0.65, 0.34, 0.16, 14, color=ink)))
    s.append(page(
        *_dark_heading("A real atom: hydrogen", violet, ink,
                       sub="$E_n = -13.6\\,\\mathrm{eV}/n^2$; a photon "
                           "carries the difference", sub_colour=soft),
        _shape("rounded_rect", 0.06, 0.29, 0.5, 0.64, "#F4F5FB"),
        *_element(assets, "levels", {
            "color": "3A2D8F",
            "levels": "n = 1: -13.6\nn = 2: -3.40\nn = 3: -1.51\n"
                      "n = 4: -0.85\nn = 5: -0.54\nn = \u221e: 0",
            "transitions": "3 \u2192 2: H\u03b1 656 nm\n"
                           "4 \u2192 2: H\u03b2 486 nm\n"
                           "2 \u2192 1: Lyman \u03b1"},
            11, 0.09, 0.31, 0.44),
        _t("Balmer lines", 0.62, 0.34, 0.32, 0.06, 17, bold=True,
           color="#FF7AA2"),
        _t("Drops to $n = 2$ give visible light: H$\\alpha$ is the red "
           "glow of nebulae.", 0.62, 0.41, 0.32, 0.2, 14, color=ink),
        _t("Lyman series", 0.62, 0.64, 0.32, 0.06, 17, bold=True,
           color=cyan),
        _t("Drops to $n = 1$ emit ultraviolet light.",
           0.62, 0.71, 0.32, 0.16, 14, color=ink)))
    s.append(page(
        _t("02", 0.08, 0.26, 0.3, 0.2, 60, bold=True, color=gold),
        _shape("rect", 0.08, 0.52, 0.1, 0.012, gold),
        _t("Interference", 0.08, 0.57, 0.84, 0.14, 32, bold=True,
           color=ink),
        _t("One particle at a time — and still a pattern", 0.08, 0.72,
           0.84, 0.08, 15, color=soft)))
    # double-slit diagram
    sx, bx, scr = 0.12, 0.34, 0.6
    dsl = [_circle(sx, 0.6, 0.02, gold),
           _t("electron\\\\source", sx - 0.06, 0.73, 0.12, 0.1, 11,
              color=soft, align="center"),
           _shape("rect", bx, 0.3, 0.015, 0.2, "#5A6190"),
           _shape("rect", bx, 0.54, 0.015, 0.12, "#5A6190"),
           _shape("rect", bx, 0.7, 0.015, 0.2, "#5A6190"),
           _t("two slits", bx - 0.05, 0.92, 0.12, 0.05, 11, color=soft,
              align="center")]
    for k in range(3):
        dx = 0.05 + 0.05 * k
        dsl.append(_shape("ellipse", sx + dx - 0.006, 0.6 - 0.06 - 0.06 * k,
                          0.012, 0.12 + 0.12 * k, "", border="#3B4280"))
    for yy in (0.52, 0.68):
        dsl.append(_line(sx + 0.02, 0.6, bx, yy, gold, 1.2,
                         style="dashed"))
        for ty in (0.36, 0.48, 0.6, 0.72, 0.84):
            dsl.append(_line(bx + 0.015, yy, scr, ty, "#3B4280", 0.6))
    dsl += [*_maybe_pic(ds, scr, 0.3, 0.12, 0.6),
            _t("screen", scr - 0.01, 0.92, 0.1, 0.05, 11, color=soft),
            _shape("rounded_rect", 0.75, 0.3, 0.19, 0.6, panel),
            _t("Fringe spacing", 0.75, 0.33, 0.19, 0.06, 12, bold=True,
               color=cyan, align="center"),
            _eq("\\Delta y = \\frac{\\lambda L}{d}", 0.75, 0.4, 0.19,
                0.13, 18, color=ink),
            _t("$\\lambda = h/p$. Watch the slits and the fringes "
               "vanish.", 0.765, 0.63, 0.16, 0.26, 12, color=ink)]
    s.append(page(*_dark_heading("The double-slit experiment", gold, ink),
                  *dsl))
    tk = []
    for i, (word, line, col) in enumerate([
            ("Quantised", "Bound particles take only certain energies.",
             cyan),
            ("Probabilistic", "$|\\psi|^2$ gives odds, not certainties.",
             violet),
            ("Wave-like", "Amplitudes add, so particles interfere.",
             gold)]):
        y = 0.3 + i * 0.2
        tk += [_shape("rounded_rect", 0.06, y, 0.88, 0.16, panel),
               _shape("rect", 0.06, y, 0.012, 0.16, col),
               _t(word, 0.09, y + 0.045, 0.3, 0.08, 20, bold=True,
                  color=col),
               _t(line, 0.4, y + 0.055, 0.53, 0.08, 15, color=ink)]
    s.append(page(*_dark_heading("Three take-aways", violet, ink), *tk))
    s.append(page(
        _t("Questions?", 0.08, 0.32, 0.84, 0.16, 44, bold=True, color=ink,
           align="center"),
        _shape("rect", 0.45, 0.52, 0.1, 0.012, violet),
        _t("Problem set 3 due Friday  ·  i.moreau@itp.example", 0.08,
           0.58, 0.84, 0.07, 16, color=soft, align="center")))
    return _deck("Waves of probability", "Institute for Theoretical "
                 "Physics", s, violet, dark=True)


# ===================================================== 4. drug discovery
def _dose_chart(Figure, np):
    fig = Figure(figsize=(5.4, 3.5))
    ax = fig.add_subplot()
    conc = np.logspace(-1, 4, 300)                 # nM
    rng = np.random.default_rng(7)
    pts = np.logspace(-0.5, 3.7, 10)
    for name, ic50, h, col in (("KX-101", 420, 1.0, "#9BB0C8"),
                               ("KX-204", 38, 1.2, "#18A999"),
                               ("KX-317", 6.5, 1.1, "#F26B5B")):
        f = lambda c: 100 / (1 + (c / ic50) ** h)
        ax.plot(conc, f(conc), color=col, lw=2.4,
                label=f"{name}  (IC$_{{50}}$ {ic50:g} nM)")
        ax.errorbar(pts, f(pts) + rng.normal(0, 2.5, pts.size), yerr=4,
                    fmt="o", ms=4.5, color=col, capsize=2, lw=1)
    ax.axhline(50, color="#B0B8C4", lw=0.8, ls="--")
    ax.set_xscale("log")
    ax.set_ylim(-8, 112)
    ax.set_xlabel("Concentration (nM)")
    ax.set_ylabel("Enzyme activity (\\%)".replace("\\", ""))
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    _style(ax, "#14325C", grid="#E3EAF0")
    return fig


def drug_discovery(assets: Path) -> Deck:
    navy, teal, coral, light, grey = ("#14325C", "#18A999", "#F26B5B",
                                      "#EEF5F7", "#6B7A8C")
    dose = _charts(assets, "dose", _dose_chart)
    s = []
    s.append(Slide(objects=[
        _bg(navy),
        _shape("hexagon", 0.66, 0.24, 0.13, 0.26, teal),
        _shape("hexagon", 0.785, 0.38, 0.13, 0.26, "#1F4A80"),
        _shape("hexagon", 0.66, 0.52, 0.13, 0.26, coral),
        _line(0.79, 0.37, 0.82, 0.42, "#FFFFFF", 2),
        *_title("R\\&D portfolio review", "From target\\\\to medicine",
                "The discovery pipeline and our kinase programme",
                "Dr Priya Nandakumar  ·  Halden Therapeutics", teal,
                "#FFFFFF", "#BFD0E4", "#8FA6C2"),
    ]))
    s.append(Slide(objects=[
        *_heading("Agenda", coral, navy),
        *_agenda(["The pipeline and its attrition", "Programme KX: "
                  "potency", "Choosing a candidate", "Decision and "
                  "next steps"], teal, navy),
    ]))
    s.append(_section("01", "The pipeline", teal,
                      note="Long, costly — and most compounds fail"))
    stages = [("Discovery", "10,000", "compounds screened", navy),
              ("Preclinical", "≈ 250", "tested in cells and animals",
               "#1F4A80"),
              ("Phase I", "≈ 5", "safety, 20–100 volunteers", teal),
              ("Phase II", "52\\%", "advance from Phase I", "#14907F"),
              ("Phase III", "29\\%", "advance from Phase II", coral),
              ("Approval", "1", "medicine reaches patients", "#C94F41")]
    pc = []
    for i, (name, num, what, col) in enumerate(stages):
        x = 0.06 + i * 0.148
        hgt = 0.34 - i * 0.035
        y = 0.5 - hgt / 2
        pc += [_shape("pentagon_arrow", x, y, 0.15, hgt, col),
               _label(name, x, y, 0.13, hgt, 12),
               _t(num, x, 0.7, 0.13, 0.07, 18, bold=True, color=col,
                  align="center"),
               _t(what, x, 0.77, 0.13, 0.12, 11, color=grey,
                  align="center")]
    s.append(Slide(objects=[
        *_heading("The attrition funnel", coral, navy,
                  sub="10–15 years and about \\$2.6 bn per approved drug, "
                      "including failures"),
        *pc]))
    s.append(_section("02", "Programme KX", coral,
                      note="Three inhibitors of a cancer kinase"))
    s.append(Slide(objects=[
        *_heading("Potency: dose–response", coral, navy,
                  sub="Kinase activity vs inhibitor concentration, mean "
                      "± s.d. of n = 3"),
        *_maybe_pic(dose, 0.04, 0.3, 0.58, 0.64),
        _shape("rounded_rect", 0.66, 0.3, 0.28, 0.3, light),
        _eq("y = \\frac{100}{1 + ([I]/\\mathrm{IC}_{50})^{h}}", 0.66,
            0.32, 0.28, 0.16, 14, color=navy),
        _t("Hill fit: IC$_{50}$, slope $h$", 0.66, 0.51, 0.28, 0.06,
           12, color=grey, align="center"),
        *_callout(0.66, 0.63, 0.28, 0.28, "65×", "more potent than "
                  "KX-101", coral, value_pt=28),
    ]))
    s.append(Slide(objects=[
        *_heading("Candidate comparison", coral, navy),
        _table([["Property", "Target", "KX-101", "KX-204", "KX-317"],
                ["IC$_{50}$ (nM)", "< 50", "420", "38", "6.5"],
                ["Selectivity (fold)", "> 100", "12", "140", "310"],
                ["Solubility (µg/mL)", "> 50", "180", "95", "64"],
                ["Half-life, rat (h)", "> 4", "1.2", "3.1", "6.8"],
                ["hERG IC$_{50}$ (µM)", "> 30", "> 30", "8", "> 30"],
                ["Verdict", "", "Drop", "Back-up",
                 "\\textbf{Advance}"]],
               0.06, 0.28, 0.88, 0.6, navy, pt=14, striped=True,
               stripe_color=light),
    ]))
    s.append(Slide(objects=[
        _bg(light),
        *_heading("Recommendation", coral, navy),
        _shape("rounded_rect", 0.06, 0.3, 0.4, 0.56, navy),
        _t("Advance", 0.06, 0.36, 0.4, 0.08, 20, color=teal,
           align="center", bold=True),
        _t("KX-317", 0.06, 0.45, 0.4, 0.14, 44, bold=True,
           color="#FFFFFF", align="center"),
        _t("to IND-enabling studies", 0.06, 0.63, 0.4, 0.07, 16,
           color="#BFD0E4", align="center"),
        *_checks(["GLP toxicology, two species", "Scale-up to 2 kg",
                  "Biomarker assay validated", "Pre-IND meeting, Q3"],
                 teal, 0.52, 0.34, navy, step=0.12, pt=16, done=(2,),
                 w=0.38),
    ]))
    s.append(_closing("Questions?", "p.nandakumar@halden"
                      ".example  ·  Halden Therapeutics", navy,
                      sub_colour=teal))
    return _deck("From target to medicine", "Halden Therapeutics", s,
                 navy)


# ===================================================== 5. life of stars
def _hr_chart(Figure, np):
    fig = Figure(figsize=(5.4, 3.9))
    ax = fig.add_subplot()
    rng = np.random.default_rng(11)
    # main sequence: L ~ T^~7 in solar units around the Sun
    t = 10 ** rng.uniform(np.log10(3000), np.log10(35000), 260)
    lum = (t / 5772) ** 7.0 * 10 ** rng.normal(0, 0.25, t.size)
    lum = np.clip(lum, 1e-4, 4e5)
    ax.scatter(t, lum, s=10, c=t, cmap="RdYlBu", vmin=3000, vmax=20000,
               alpha=0.9, lw=0)
    gt = rng.uniform(3500, 5200, 50)
    gl = 10 ** rng.uniform(1.3, 3.0, 50)
    ax.scatter(gt, gl, s=22, c="#F08A4B", alpha=0.9, lw=0)
    st = rng.uniform(3500, 25000, 18)
    sl = 10 ** rng.uniform(4.6, 5.7, 18)
    ax.scatter(st, sl, s=34, c=st, cmap="RdYlBu", vmin=3000, vmax=20000,
               lw=0)
    wt = rng.uniform(6000, 30000, 30)
    wl = 10 ** rng.uniform(-3.8, -2.2, 30)
    ax.scatter(wt, wl, s=12, c="#DDE6F5", lw=0)
    ax.scatter([5772], [1], s=140, c="#FFC857", edgecolors="white",
               lw=1.5, zorder=5)
    ax.annotate("Sun", (5772, 1), (2.9e3, 0.03), color="#FFC857",
                fontsize=11, fontweight="bold",
                arrowprops=dict(arrowstyle="-", color="#FFC857", lw=1))
    for txt, xy, col in (("Main sequence", (2.3e4, 2e2), "#9CC9F2"),
                         ("Giants", (4.2e3, 3e3), "#F08A4B"),
                         ("Supergiants", (1.4e4, 1.6e6), "#F3F6FB"),
                         ("White dwarfs", (1.6e4, 2e-4), "#DDE6F5")):
        ax.text(*xy, txt, color=col, fontsize=10, ha="center")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(40000, 2500)
    ax.set_ylim(5e-5, 1e7)
    ax.set_xticks([30000, 10000, 5000, 3000],
                  ["30 000", "10 000", "5 000", "3 000"])
    ax.minorticks_off()
    ax.set_xlabel("Surface temperature (K)")
    ax.set_ylabel("Luminosity (Sun = 1)")
    _style(ax, "#C9D4E8")
    return fig


def life_of_stars(assets: Path) -> Deck:
    navy, gold, orange, blue, ink, soft, panel = (
        "#0B1D3A", "#FFC857", "#F08A4B", "#5DA9E9", "#F3F6FB", "#9FB0CC",
        "#132A50")
    hr = _charts(assets, "hr", _hr_chart)

    def page(*objs):
        return Slide(objects=[_bg(navy), *objs])

    s = []
    stars = [(0.62, 0.15, 0.004), (0.9, 0.12, 0.003), (0.7, 0.86, 0.003),
             (0.95, 0.7, 0.004), (0.58, 0.62, 0.002), (0.86, 0.9, 0.002),
             (0.66, 0.4, 0.002), (0.97, 0.36, 0.002)]
    s.append(page(
        *[_circle(x, y, r, "#FFFFFF") for x, y, r in stars],
        _circle(0.8, 0.5, 0.15, orange),
        _circle(0.8, 0.5, 0.11, gold),
        _circle(0.8, 0.5, 0.06, "#FFF1C1"),
        *_title("Planetarium nights", "The life\\\\of stars",
                "From gas clouds to white dwarfs and black holes",
                "Dr Amara Lindqvist  ·  Northfield Observatory", gold, ink,
                soft, soft, w=0.5)))
    s.append(page(
        *_dark_heading("Tonight", gold, ink),
        *_agenda(["How big is \"big\"?", "Sorting the stars",
                  "Birth, life and death", "What you can see tonight"],
                 orange, ink)))
    sc = []
    for i, (v, cap, col) in enumerate([
            ("8 min 20 s", "for sunlight to reach Earth", gold),
            ("4.24", "light-years to the nearest star", blue),
            ("100–400\\,bn", "stars in the Milky Way", orange),
            ("10 bn yr", "the Sun's life on the main sequence", gold),
            ("1.4 $M_\\odot$", "most a white dwarf can weigh", blue),
            ("13.8 bn yr", "age of the Universe", orange)]):
        x = 0.06 + (i % 3) * 0.305
        y = 0.3 + (i // 3) * 0.31
        sc += [_shape("rounded_rect", x, y, 0.27, 0.27, panel),
               _t(v, x, y + 0.045, 0.27, 0.1, 22, bold=True, color=col,
                  align="center"),
               _t(cap, x + 0.02, y + 0.16, 0.23, 0.09, 13, color=soft,
                  align="center")]
    s.append(page(*_dark_heading("A sense of scale", gold, ink), *sc))
    s.append(page(
        *_dark_heading("Sorting the stars", gold, ink,
                       sub="The Hertzsprung–Russell diagram: brightness "
                           "against temperature",
                       sub_colour=soft),
        *_maybe_pic(hr, 0.04, 0.3, 0.56, 0.66),
        _t("Main sequence", 0.64, 0.31, 0.3, 0.06, 16, bold=True,
           color=blue),
        _t("90\\% of stars, burning hydrogen.", 0.64, 0.37, 0.3, 0.12,
           13, color=ink),
        _t("Giants", 0.64, 0.52, 0.3, 0.06, 16, bold=True, color=orange),
        _t("Old stars swollen up: cool but huge.", 0.64, 0.58, 0.3,
           0.12, 13, color=ink),
        _t("White dwarfs", 0.64, 0.73, 0.3, 0.06, 16, bold=True,
           color="#DDE6F5"),
        _t("Hot, Earth-sized embers.", 0.64, 0.79, 0.3, 0.08, 13,
           color=ink)))
    s.append(page(
        _t("02", 0.08, 0.26, 0.3, 0.2, 60, bold=True, color=gold),
        _shape("rect", 0.08, 0.52, 0.1, 0.012, gold),
        _t("Birth, life and death", 0.08, 0.57, 0.84, 0.14, 32,
           bold=True, color=ink),
        _t("Mass decides everything", 0.08, 0.72, 0.84, 0.08, 15,
           color=soft)))
    lc = [_t("Sun-like star", 0.06, 0.28, 0.4, 0.06, 15, bold=True,
             color=gold),
          *_flow(["Nebula", "Main sequence", "Red giant",
                  "Planetary nebula", "White dwarf"],
                 ["#2A3F66", "#C79A2A", orange, "#7D5BA6", "#5E6F8F"],
                 y=0.35, h=0.16, pt=10, arrow=soft),
          _t("Massive star  (more than 8 $M_\\odot$)", 0.06, 0.58, 0.5,
             0.06, 15, bold=True, color=blue),
          *_flow(["Nebula", "Main sequence", "Red supergiant",
                  "Supernova", "Neutron star"],
                 ["#2A3F66", "#3C7DC4", "#C4473A", "#E0A100", "#1B1B2F"],
                 y=0.65, h=0.16, pt=10, arrow=soft),
          _t("billions of years  →", 0.06, 0.88, 0.4, 0.05, 11,
             color=soft),
          _t("only millions of years  ·  the heaviest leave a black hole",
             0.4, 0.88, 0.54, 0.05, 11, color=soft, align="right")]
    s.append(page(*_dark_heading("Two ways to live", gold, ink), *lc))
    s.append(page(
        *_dark_heading("We are made of star stuff", gold, ink,
                       sub="Fusion in stars builds the elements up to "
                           "iron",
                       sub_colour=soft),
        _shape("rounded_rect", 0.06, 0.32, 0.88, 0.3, "#F3F6FB"),
        *_element(assets, "element", {"elements": "H, He, C, O, Fe",
                                      "show_mass": True},
                  16, 0.09, 0.345, 0.82),
        _t("Big Bang", 0.12, 0.68, 0.3, 0.06, 14, bold=True, color=blue,
           align="center"),
        _t("hydrogen and helium", 0.12, 0.74, 0.3, 0.06, 12, color=soft,
           align="center"),
        _t("Red giants", 0.43, 0.68, 0.3, 0.06, 14, bold=True,
           color=orange, align="center"),
        _t("helium makes C and O", 0.43, 0.74, 0.3, 0.06, 12,
           color=soft, align="center"),
        _t("Massive stars", 0.7, 0.68, 0.22, 0.06, 14, bold=True,
           color=gold, align="center"),
        _t("fusion ends at iron", 0.7, 0.74, 0.22, 0.06, 12,
           color=soft, align="center")))
    s.append(page(
        *_dark_heading("Star colours tell temperatures", gold, ink),
        _table([["Class", "Colour", "Surface (K)", "Example"],
                ["O", "Blue", "> 30 000", "Zeta Puppis"],
                ["B", "Blue-white", "10 000–30 000", "Rigel"],
                ["A", "White", "7 500–10 000", "Sirius"],
                ["F", "Yellow-white", "6 000–7 500", "Procyon"],
                ["G", "Yellow", "5 200–6 000", "the Sun"],
                ["K", "Orange", "3 700–5 200", "Arcturus"],
                ["M", "Red", "< 3 700", "Betelgeuse"]],
               0.06, 0.28, 0.58, 0.64, "#2A3F66", pt=12, striped=True,
               stripe_color="#E8EEF8", fill="#FFFFFF"),
        _shape("rounded_rect", 0.7, 0.28, 0.24, 0.64, panel),
        _t("Remember it", 0.71, 0.32, 0.22, 0.06, 13, bold=True,
           color=gold, align="center"),
        _t("Oh Be A Fine\\\\Girl/Guy,\\\\Kiss Me", 0.71, 0.42, 0.22,
           0.24, 17, bold=True, color=ink, align="center"),
        _t("hottest to coolest", 0.71, 0.76, 0.22, 0.06, 12, color=soft,
           align="center")))
    sky = [("Betelgeuse", "Red supergiant in Orion's shoulder", orange),
           ("Rigel", "Blue supergiant at Orion's foot", blue),
           ("Orion Nebula", "A star nursery, visible in binoculars",
            "#B48EE0"),
           ("Sirius", "Brightest star of the night sky", "#DDE6F5")]
    kc = []
    for i, (name, what, col) in enumerate(sky):
        y = 0.3 + i * 0.15
        kc += [_circle(0.1, y + 0.05, 0.018, col),
               _t(name, 0.15, y + 0.01, 0.25, 0.07, 18, bold=True,
                  color=col),
               _t(what, 0.42, y + 0.02, 0.52, 0.07, 15, color=ink)]
    s.append(page(*_dark_heading("What you can see tonight", gold, ink,
                                 sub="Look south after 9 pm",
                                 sub_colour=soft), *kc))
    s.append(page(
        *[_circle(x, y, r, "#FFFFFF") for x, y, r in stars],
        _t("Clear skies!", 0.08, 0.32, 0.84, 0.16, 44, bold=True,
           color=gold, align="center"),
        _t("Telescopes on the roof after the talk  ·  "
           "northfield-observatory.example", 0.08, 0.56, 0.84, 0.07, 15,
           color=soft, align="center")))
    return _deck("The life of stars", "Northfield Observatory", s, gold,
                 dark=True)


# =================================================== 6. reaction kinetics
def _conc_chart(Figure, np):
    fig = Figure(figsize=(5.2, 3.5))
    ax = fig.add_subplot()
    t = np.linspace(0, 10, 300)
    a0, k = 1.0, 0.3
    zero = np.clip(a0 - 0.1 * t, 0, None)
    first = a0 * np.exp(-k * t)
    second = a0 / (1 + k * a0 * t * 1.0)
    ax.plot(t, zero, color="#2EC4B6", lw=2.4, label="zero order")
    ax.plot(t, first, color="#3D2C8D", lw=2.4, label="first order")
    ax.plot(t, second, color="#E85D75", lw=2.4, label="second order")
    th = np.log(2) / k
    ax.plot([th, th], [0, 0.5], color="#3D2C8D", lw=1, ls=":")
    ax.plot([0, th], [0.5, 0.5], color="#3D2C8D", lw=1, ls=":")
    ax.text(th + 0.15, 0.03, "$t_{1/2}$", color="#3D2C8D", fontsize=11)
    ax.set_xlabel("Time (min)")
    ax.set_ylabel("[A] (mol L$^{-1}$)")
    ax.set_ylim(0, 1.05)
    ax.set_xlim(0, 10)
    ax.legend(frameon=False, fontsize=10)
    _style(ax, "#2A2350", grid="#E6E2F3")
    return fig


def _profile_chart(Figure, np):
    fig = Figure(figsize=(5.2, 3.6))
    ax = fig.add_subplot()
    x = np.linspace(0, 1, 400)
    r, p = 1.0, 0.35
    base = r + (p - r) / (1 + np.exp(-(x - 0.5) * 18))
    ts = base + 1.6 * np.exp(-((x - 0.5) / 0.11) ** 2)
    cat = base + 0.8 * np.exp(-((x - 0.5) / 0.13) ** 2)
    ax.plot(x, ts, color="#3D2C8D", lw=2.6, label="uncatalysed")
    ax.plot(x, cat, color="#2EC4B6", lw=2.2, ls="--", label="catalysed")
    peak = ts.max()
    ax.annotate("", (0.3, peak), (0.3, r),
                arrowprops=dict(arrowstyle="<->", color="#E85D75", lw=1.6))
    ax.text(0.27, (peak + r) / 2, "$E_a$", color="#E85D75", fontsize=14,
            ha="right", va="center")
    ax.plot([0.08, 0.5], [peak, peak], color="#E85D75", lw=0.8, ls=":")
    ax.annotate("", (0.88, p), (0.88, r),
                arrowprops=dict(arrowstyle="<->", color="#555555", lw=1.4))
    ax.text(0.9, (p + r) / 2, "$\\Delta H$", color="#555555", fontsize=13,
            va="center")
    ax.plot([0.7, 0.92], [r, r], color="#999999", lw=0.8, ls=":")
    ax.text(0.03, r + 0.08, "reactants", fontsize=10, color="#2A2350")
    ax.text(0.8, p - 0.17, "products", fontsize=10, color="#2A2350")
    ax.text(0.5, peak + 0.08, "transition state", fontsize=10,
            ha="center", color="#3D2C8D")
    ax.set_ylim(0, peak + 0.4)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("Reaction coordinate")
    ax.set_ylabel("Energy")
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    _style(ax, "#2A2350")
    return fig


def reaction_kinetics(assets: Path) -> Deck:
    indigo, pink, teal, light, ink, grey = ("#3D2C8D", "#E85D75",
                                            "#2EC4B6", "#F3F0FF",
                                            "#1E1A33", "#6B6585")
    conc = _charts(assets, "conc", _conc_chart)
    prof = _charts(assets, "profile", _profile_chart)
    s = []
    s.append(Slide(objects=[
        _bg(indigo),
        _shape("rect", 0.6, 0.0, 0.4, 1.0, "#2E2070"),
        _t("\\ce{2N2O5 -> 4NO2 + O2}", 0.62, 0.3, 0.36, 0.1, 16,
           color="#FFFFFF", align="center"),
        _t("$\\mathrm{rate} = k\\,[\\mathrm{N_2O_5}]$", 0.62, 0.45, 0.36,
           0.1, 20, color=teal, align="center"),
        _t("$k = A\\,e^{-E_a/RT}$", 0.62, 0.6, 0.36, 0.1, 20, color=pink,
           align="center"),
        *_title("Physical chemistry  ·  Lecture 9",
                "Reaction\\\\kinetics",
                "How fast, and why temperature matters",
                "Dr Tomás Ferreira  ·  Chemistry", teal, "#FFFFFF",
                "#D4CCF5", "#B3A8E6", w=0.48),
    ]))
    s.append(Slide(objects=[
        *_heading("Outline", pink, ink),
        *_agenda(["Rate laws and reaction order", "Integrated rate laws",
                  "Temperature: the Arrhenius equation",
                  "A worked example"], indigo, ink),
    ]))
    s.append(_section("01", "Rate laws", indigo,
                      note="Measured, not read off the balanced equation"))
    s.append(Slide(objects=[
        *_heading("The rate law", pink, ink),
        _shape("rounded_rect", 0.06, 0.28, 0.88, 0.24, light),
        _eq("\\mathrm{rate} = -\\frac{d[\\mathrm{A}]}{dt} = "
            "k\\,[\\mathrm{A}]^{m}\\,[\\mathrm{B}]^{n}", 0.06, 0.3, 0.88,
            0.2, 22, color=indigo),
        *_card(0.06, 0.56, 0.27, 0.34, "Rate constant $k$",
               "Fixed at one temperature.", indigo, pt=13),
        *_card(0.365, 0.56, 0.27, 0.34, "Orders $m$, $n$",
               "Found by experiment, not stoichiometry.", pink, pt=13),
        *_card(0.67, 0.56, 0.27, 0.34, "Overall order",
               "$m + n$: usually 0, 1 or 2.", teal, pt=13),
    ]))
    s.append(Slide(objects=[
        *_heading("Integrated rate laws", pink, ink),
        _table([["Order", "Rate law", "Integrated form", "Half-life",
                 "Straight line"],
                ["0", "$k$", "$[\\mathrm{A}] = [\\mathrm{A}]_0 - kt$",
                 "$[\\mathrm{A}]_0/2k$", "$[\\mathrm{A}]$ vs $t$"],
                ["1", "$k[\\mathrm{A}]$",
                 "$\\ln[\\mathrm{A}] = \\ln[\\mathrm{A}]_0 - kt$",
                 "$\\ln 2/k$", "$\\ln[\\mathrm{A}]$ vs $t$"],
                ["2", "$k[\\mathrm{A}]^2$",
                 "$1/[\\mathrm{A}] = 1/[\\mathrm{A}]_0 + kt$",
                 "$1/k[\\mathrm{A}]_0$", "$1/[\\mathrm{A}]$ vs $t$"]],
               0.06, 0.3, 0.88, 0.4, indigo, pt=14, striped=True,
               stripe_color=light),
        _shape("rounded_rect", 0.06, 0.76, 0.88, 0.12, light),
        _t("Only a first-order half-life is independent of the starting "
           "concentration.", 0.08, 0.76, 0.84, 0.12, 15, valign="middle",
           align="center", color=ink),
    ]))
    s.append(Slide(objects=[
        *_heading("Concentration against time", pink, ink,
                  sub="Same $[\\mathrm{A}]_0 = 1$ mol L$^{-1}$; "
                      "$k$ = 0.1, 0.3 and 0.3 in each order's units"),
        *_maybe_pic(conc, 0.05, 0.3, 0.56, 0.64),
        _t("Reading the curves", 0.64, 0.34, 0.32, 0.06, 14, bold=True,
           color=indigo),
        _t(_items("Zero order: a straight line to zero",
                  "First order: equal half-lives",
                  "Second order: a long, slow tail"),
           0.65, 0.42, 0.3, 0.4, 14, color=ink),
    ]))
    s.append(_section("02", "Temperature", pink,
                      note="Why a 10 °C rise can double a rate"))
    s.append(Slide(objects=[
        *_heading("The Arrhenius equation", pink, ink),
        _shape("rounded_rect", 0.06, 0.29, 0.38, 0.22, light),
        _eq("k = A\\,e^{-E_a/RT}", 0.06, 0.31, 0.38, 0.18, 26,
            color=indigo),
        _shape("rounded_rect", 0.06, 0.55, 0.38, 0.22, light),
        _eq("\\ln k = \\ln A - \\frac{E_a}{R}\\cdot\\frac{1}{T}", 0.06,
            0.565, 0.38, 0.19, 16, color=indigo),
        _t("$E_a$: activation energy\\\\$R$ = 8.314 J K$^{-1}$ "
           "mol$^{-1}$", 0.06, 0.8, 0.38, 0.12, 13, color=grey),
        *_maybe_pic(prof, 0.5, 0.28, 0.46, 0.66),
    ]))
    steps = [("1", "Data",
              "$k_2/k_1 = 2$\\\\$T_1$ = 298.15 K, $T_2$ = 308.15 K"),
             ("2", "Two-point form",
              "$\\ln\\dfrac{k_2}{k_1} = \\dfrac{E_a}{R}"
              "\\left(\\dfrac{1}{T_1} - \\dfrac{1}{T_2}\\right)$"),
             ("3", "Solve",
              "$E_a = \\dfrac{8.314 \\times 0.693}"
              "{1.088 \\times 10^{-4}}$ J mol$^{-1}$")]
    wc = []
    for i, (n, t, b) in enumerate(steps):
        y = 0.3 + i * 0.2
        wc += [_circle(0.09, y + 0.06, 0.025, indigo),
               _label(n, 0.065, y + 0.06 - 0.025 * _AR, 0.05,
                      0.05 * _AR, 16),
               _t(t, 0.14, y + 0.03, 0.2, 0.06, 15, bold=True,
                  color=indigo),
               _t(b, 0.34, y, 0.4, 0.16, 14, color=ink)]
    s.append(Slide(objects=[
        *_heading("Worked example", pink, ink,
                  sub="What activation energy doubles a rate between 25 "
                      "and 35 °C?"),
        *wc,
        *_callout(0.78, 0.32, 0.16, 0.5, "53", "kJ mol$^{-1}$", pink,
                  value_pt=40, cap_pt=15),
    ]))
    s.append(_closing("Questions?", "Problem sheet 4  ·  "
                      "t.ferreira@chem.example", indigo,
                      sub_colour=teal))
    return _deck("Reaction kinetics", "School of Chemistry", s, indigo)


# ===================================================== 7. ecology field
_SPECIES = [("Meadow buttercup", 64, 12), ("Yorkshire fog", 52, 88),
            ("Bramble", 48, 0), ("Ribwort plantain", 31, 57),
            ("Red clover", 27, 41), ("Common bent", 22, 96),
            ("Selfheal", 19, 23), ("Bluebell", 17, 0),
            ("Creeping thistle", 9, 34), ("Germander speedwell", 8, 6)]


def _abund_chart(Figure, np):
    fig = Figure(figsize=(5.6, 3.6))
    ax = fig.add_subplot()
    names = [n for n, _a, _b in _SPECIES][::-1]
    a = np.array([v for _n, v, _b in _SPECIES][::-1])
    b = np.array([v for _n, _a, v in _SPECIES][::-1])
    y = np.arange(len(names))
    ax.barh(y + 0.2, a, 0.38, color="#1F4E3D", label="Woodland edge")
    ax.barh(y - 0.2, b, 0.38, color="#C9A227", label="Grazed grassland")
    ax.set_yticks(y, names, fontsize=9)
    ax.set_xlabel("Individuals counted (6 transects)")
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    _style(ax, "#2E3B33", grid="")
    ax.xaxis.grid(True, color="#DDE5D8", lw=0.6)
    ax.set_axisbelow(True)
    return fig


def ecology_field(assets: Path) -> Deck:
    forest, moss, sand, sky, ink, light, gold = (
        "#1F4E3D", "#7FB069", "#E6C79C", "#4A90A4", "#1A1A1A", "#F3F7F0",
        "#C9A227")
    ab = _charts(assets, "abund", _abund_chart)
    s = []
    s.append(Slide(objects=[
        _bg(forest),
        _shape("triangle", 0.6, 0.38, 0.2, 0.5, "#2E6B52"),
        _shape("triangle", 0.72, 0.28, 0.24, 0.6, moss),
        _shape("triangle", 0.86, 0.46, 0.14, 0.42, "#2E6B52"),
        _shape("rect", 0.55, 0.88, 0.45, 0.12, "#173B2E"),
        _circle(0.64, 0.2, 0.04, sand),
        *_title("MSc field course  ·  2026",
                "Plant diversity\\\\at Hollin Moor",
                "Woodland edge vs grazed grassland",
                "R. Achebe, J. Lindgren, S. Moreno", sand, "#FFFFFF",
                "#CFE3D6", "#A9C8B5", w=0.5),
    ]))
    s.append(Slide(objects=[
        *_heading("Agenda", gold, forest),
        *_agenda(["The study site", "Method: belt transects",
                  "Species and diversity", "Results and conclusions"],
                 moss, ink),
    ]))
    s.append(Slide(objects=[
        *_heading("The study site", gold, forest),
        _t("An upland reserve where oak woodland meets sheep-grazed "
           "grassland.", 0.06, 0.29, 0.46, 0.2, 15, color=ink),
        _t(_items("Two habitats, same week", "260–310 m, north-facing",
                  "1.2 ewes per hectare"),
           0.06, 0.52, 0.46, 0.3, 15, color=ink),
        _shape("rounded_rect", 0.56, 0.29, 0.38, 0.6, light),
        *_stat(0.56, 0.32, 0.19, "42 ha", "reserve area", forest, 28),
        *_stat(0.75, 0.32, 0.19, "12", "transects", moss, 28),
        *_stat(0.56, 0.6, 0.19, "120", "quadrats", sky, 28),
        *_stat(0.75, 0.6, 0.19, "2,009", "plants counted", gold, 28),
    ]))
    s.append(_section("01", "Method", moss,
                      note="Same effort in each habitat, so counts "
                           "compare fairly"))
    s.append(Slide(objects=[
        *_heading("Belt-transect method", gold, forest),
        *_flow(["Lay 100 m tape", "Quadrat every 10 m",
                "Identify species", "Count and cover", "Repeat 6×"],
               [forest, "#2E6B52", moss, sky, gold], y=0.32, h=0.16,
               pt=12, arrow=forest,
               notes=["random start, compass bearing",
                      "1 m × 1 m frame, 10 per transect",
                      "field guide + photo check",
                      "individuals and \\% cover",
                      "per habitat, same week"]),
        _shape("rounded_rect", 0.06, 0.74, 0.88, 0.14, light),
        _t("Woodland edge: transects run parallel to the trees, 5 m in "
           "from the canopy.", 0.08, 0.74, 0.84, 0.14, 15,
           valign="middle", align="center", color=forest),
    ]))
    s.append(Slide(objects=[
        *_heading("Species abundance", gold, forest,
                  sub="Ten most common species, total of six transects "
                      "per habitat"),
        *_maybe_pic(ab, 0.04, 0.3, 0.62, 0.64),
        *_callout(0.7, 0.32, 0.24, 0.27, "18", "edge species",
                  forest, sand, value_pt=30),
        *_callout(0.7, 0.62, 0.24, 0.27, "11", "grassland species",
                  gold, "#FFFFFF", value_pt=30),
    ]))
    s.append(Slide(objects=[
        *_heading("Measuring diversity", gold, forest,
                  sub="Shannon index: richness and evenness together"),
        _shape("rounded_rect", 0.06, 0.32, 0.5, 0.26, light),
        _eq("H' = -\\sum_{i=1}^{S} p_i \\ln p_i", 0.06, 0.34, 0.5, 0.22,
            26, color=forest),
        _shape("rounded_rect", 0.06, 0.62, 0.5, 0.24, light),
        _eq("J = \\frac{H'}{\\ln S}", 0.06, 0.63, 0.5, 0.21, 24,
            color=forest),
        _t("$p_i$", 0.62, 0.34, 0.08, 0.06, 18, bold=True, color=gold),
        _t("share of individuals in species $i$", 0.7, 0.345, 0.25, 0.1,
           14, color=ink),
        _t("$S$", 0.62, 0.48, 0.08, 0.06, 18, bold=True, color=gold),
        _t("number of species (richness)", 0.7, 0.485, 0.25, 0.1, 14,
           color=ink),
        _t("$J$", 0.62, 0.64, 0.08, 0.06, 18, bold=True, color=gold),
        _t("evenness: 1 when all species are equally common", 0.7, 0.645,
           0.25, 0.16, 14, color=ink),
    ]))
    s.append(Slide(objects=[
        *_heading("Field season plan", gold, forest),
        *_element(assets, "gantt", {
            "periods": 12, "unit": "Week", "grid": True, "color": "1F4E3D",
            "tasks": [{"name": "Site survey and permits", "start": 1,
                       "end": 2},
                      {"name": "Woodland-edge transects", "start": 3,
                       "end": 5},
                      {"name": "Grassland transects", "start": 3,
                       "end": 5},
                      {"name": "Specimen identification", "start": 4,
                       "end": 7},
                      {"name": "Data entry and checks", "start": 6,
                       "end": 9},
                      {"name": "Diversity analysis", "start": 8,
                       "end": 11},
                      {"name": "Report submitted", "start": 12,
                       "end": 12, "milestone": True}]},
            16, 0.06, 0.32, 0.88),
    ]))
    s.append(Slide(objects=[
        *_heading("Results", gold, forest,
                  sub="Mean of six transects; difference in $H'$ by "
                      "Hutcheson's t-test"),
        _table([["Habitat", "Species", "Plants", "$H'$", "$J$"],
                ["Woodland edge", "18", "412", "2.41", "0.83"],
                ["Wet flush", "15", "377", "2.28", "0.84"],
                ["Grazed grassland", "11", "530", "1.62", "0.68"]],
               0.06, 0.32, 0.88, 0.32, forest, pt=15, striped=True,
               stripe_color=light),
        *_card(0.06, 0.68, 0.43, 0.22, "Edge vs grassland",
               "$t$ = 9.7,  $p < 0.001$", forest, pt=13),
        *_card(0.51, 0.68, 0.43, 0.22, "Grassland",
               "Two grasses: 35\\% of plants", gold, pt=13),
    ]))
    s.append(Slide(objects=[
        _bg(light),
        *_heading("Conclusions", gold, forest),
        *_checks(["Woodland edge holds 64\\% more species",
                  "Grazing favours a few tolerant grasses",
                  "Edges are worth protecting as a buffer",
                  "Next: repeat in spring for woodland flowers"],
                 moss, 0.08, 0.32, forest, step=0.13, pt=17,
                 done=(0, 1, 2), w=0.8),
    ]))
    s.append(_closing("Thank you", "Data and R scripts: "
                      "upland-ecology.example/hollin", forest,
                      sub_colour=sand))
    return _deck("Plant diversity at Hollin Moor", "Upland Ecology Group",
                 s, forest)


# ========================================================= 8. neuroscience
def _ap_chart(Figure, np):
    fig = Figure(figsize=(5.4, 3.5))
    ax = fig.add_subplot()
    t = np.linspace(0, 6, 1200)
    v = np.full_like(t, -70.0)
    # stimulus ramp to threshold
    m = (t > 0.8) & (t <= 1.2)
    v[m] = -70 + 15 * (t[m] - 0.8) / 0.4
    # depolarisation
    m = (t > 1.2) & (t <= 1.55)
    v[m] = -55 + 95 * np.sin((t[m] - 1.2) / 0.35 * np.pi / 2) ** 2
    # repolarisation to undershoot
    m = (t > 1.55) & (t <= 2.4)
    v[m] = 40 - 120 * np.sin((t[m] - 1.55) / 0.85 * np.pi / 2) ** 1.4
    # recovery
    m = t > 2.4
    v[m] = -70 - 10 * np.exp(-(t[m] - 2.4) / 0.9)
    ax.axhline(-55, color="#E85D9C", lw=1, ls="--")
    ax.axhline(-70, color="#9AA8B8", lw=1, ls=":")
    ax.plot(t, v, color="#00B4D8", lw=2.8)
    ax.text(5.9, -52, "threshold  −55 mV", color="#D62D7A", fontsize=9,
            ha="right")
    ax.text(5.9, -67, "resting  −70 mV", color="#5C6B7A", fontsize=9,
            ha="right")
    ax.annotate("Na$^+$ in", (1.42, 10), (0.25, 20), fontsize=10,
                color="#1B263B",
                arrowprops=dict(arrowstyle="->", color="#1B263B", lw=1))
    ax.annotate("K$^+$ out", (1.95, 0), (2.7, 20), fontsize=10,
                color="#1B263B",
                arrowprops=dict(arrowstyle="->", color="#1B263B", lw=1))
    ax.annotate("undershoot", (2.5, -79.5), (3.2, -95), fontsize=10,
                color="#1B263B",
                arrowprops=dict(arrowstyle="->", color="#1B263B", lw=1))
    ax.set_ylim(-100, 50)
    ax.set_xlim(0, 6)
    ax.set_xlabel("Time (ms)")
    ax.set_ylabel("Membrane potential (mV)")
    _style(ax, "#1B263B", grid="#E3ECF2")
    return fig


def _rate_chart(Figure, np):
    fig = Figure(figsize=(3.6, 3.5))
    ax = fig.add_subplot()
    rng = np.random.default_rng(5)
    ctrl = rng.normal(12.4, 2.6, 14)
    drug = rng.normal(7.7, 2.1, 14)
    for i, (d, col) in enumerate(((ctrl, "#9AA8B8"), (drug, "#00B4D8"))):
        ax.bar(i, d.mean(), 0.6, color=col, alpha=0.85)
        ax.errorbar(i, d.mean(), yerr=d.std(ddof=1) / np.sqrt(d.size),
                    color="#1B263B", capsize=6, lw=1.6)
        ax.scatter(i + rng.uniform(-0.17, 0.17, d.size), d, s=16,
                   color="#1B263B", alpha=0.7, zorder=3, lw=0)
    top = max(ctrl.max(), drug.max()) + 1.5
    ax.plot([0, 0, 1, 1], [top, top + 0.6, top + 0.6, top],
            color="#1B263B", lw=1.2)
    ax.text(0.5, top + 0.9, "***", ha="center", fontsize=14,
            color="#1B263B")
    ax.set_xticks([0, 1], ["Control", "KN-7"])
    ax.set_ylabel("Firing rate (Hz)")
    ax.set_ylim(0, top + 3)
    _style(ax, "#1B263B")
    return fig


def neuroscience_talk(assets: Path) -> Deck:
    navy, cyan, mag, amber, light, ink, grey = (
        "#1B263B", "#00B4D8", "#D62D7A", "#FFB703", "#EEF6FA", "#1B263B",
        "#5C6B7A")
    ap = _charts(assets, "ap", _ap_chart)
    rate = _charts(assets, "rate", _rate_chart)
    s = []
    s.append(Slide(objects=[
        _bg(navy),
        _circle(0.74, 0.5, 0.06, cyan),
        _line(0.69, 0.42, 0.6, 0.28, cyan, 3),
        _line(0.7, 0.58, 0.62, 0.74, cyan, 3),
        _line(0.66, 0.5, 0.56, 0.5, cyan, 3),
        _line(0.8, 0.5, 0.97, 0.5, cyan, 4),
        _circle(0.97, 0.5, 0.012, mag),
        _circle(0.6, 0.28, 0.008, amber),
        _circle(0.62, 0.74, 0.008, amber),
        *_title("Research seminar", "Quieting\\\\busy neurons",
                "A K$^+$-channel opener in a model of epilepsy",
                "Dr Hana Kobayashi  ·  Neural Circuits", cyan, "#FFFFFF",
                "#C3D3E6", "#8FA6C2", w=0.5),
    ]))
    s.append(Slide(objects=[
        *_heading("Outline", mag, ink),
        *_agenda(["Background: how neurons fire", "Methods",
                  "Results", "Conclusions and next steps"], cyan, ink),
    ]))
    s.append(_section("01", "Background", cyan,
                      note="Electrical signals in one cell"))
    # neuron diagram
    nd = [*_heading("Anatomy of a neuron", mag, ink)]
    scx, scy = 0.18, 0.58
    for dx, dy in ((-0.1, -0.2), (-0.12, 0.0), (-0.09, 0.2),
                   (0.0, -0.25), (0.01, 0.25)):
        ex, ey = scx + dx, scy + dy
        nd += [_line(scx, scy, ex, ey, "#7FA7C9", 3),
               _line(ex, ey, ex - 0.03, ey - 0.05, "#7FA7C9", 1.6),
               _line(ex, ey, ex - 0.035, ey + 0.04, "#7FA7C9", 1.6)]
    nd += [_circle(scx, scy, 0.055, "#9CC5E4", border=navy),
           _circle(scx, scy, 0.02, navy),
           _shape("rect", 0.235, 0.575, 0.5, 0.012, "#7FA7C9")]
    for k in range(5):
        nd.append(_shape("rounded_rect", 0.27 + k * 0.09, 0.553, 0.07,
                         0.056, amber, border="#C98A00"))
    for dy in (-0.12, 0.0, 0.12):
        nd += [_line(0.735, 0.58, 0.8, 0.58 + dy, "#7FA7C9", 2),
               _circle(0.81, 0.58 + dy, 0.014, mag)]
    labels = [("Dendrites: receive inputs", 0.06, 0.25, 0.08, 0.37),
              ("Soma and nucleus", 0.12, 0.86, 0.18, 0.64),
              ("Myelin sheath", 0.27, 0.42, 0.305, 0.553),
              ("Node of Ranvier", 0.43, 0.82, 0.355, 0.587),
              ("Axon terminals", 0.66, 0.3, 0.81, 0.46)]
    for text, lx, ly, px, py in labels:
        nd += [_line(px, py, lx + 0.02, ly + 0.065 if ly < 0.5 else ly,
                     "#8A8A8A", 0.8),
               _t(text, lx, ly, 0.34, 0.06, 13, color=ink)]
    nd += [_arrow(0.5, 0.68, 0.7, 0.68, mag, 2.2),
           _t("signal travels this way", 0.5, 0.69, 0.26, 0.05, 11,
              color=mag)]
    s.append(Slide(objects=nd))
    s.append(Slide(objects=[
        *_heading("The action potential", mag, ink,
                  sub="An all-or-nothing spike, about 2 ms long"),
        *_maybe_pic(ap, 0.04, 0.3, 0.58, 0.64),
        *_card(0.66, 0.31, 0.28, 0.27, "Rise",
               "Na$^+$ channels open past threshold.",
               cyan, pt=12),
        *_card(0.66, 0.61, 0.28, 0.27, "Fall",
               "K$^+$ channels open; $V$ falls.",
               mag, pt=12),
    ]))
    s.append(Slide(objects=[
        *_heading("The membrane as a circuit", mag, ink,
                  sub="Hodgkin–Huxley's picture: a capacitor in parallel "
                      "with ion-channel batteries"),
        *_element(assets, "circuit", {
            "layout": "parallel", "color": "1B263B",
            "components": "capacitor $C_m$\n"
                          "resistor $g_{Na}$\nresistor $g_{K}$\n"
                          "resistor $g_{L}$"},
            14, 0.06, 0.33, 0.5),
        _t("Capacitor", 0.6, 0.31, 0.34, 0.06, 16, bold=True, color=cyan),
        _t("The lipid bilayer stores charge.", 0.6, 0.37, 0.34,
           0.12, 13, color=ink),
        _t("Conductances", 0.6, 0.51, 0.34, 0.06, 16, bold=True,
           color=mag),
        _t("Na$^+$, K$^+$ and leak channels.", 0.6, 0.57, 0.34, 0.08, 13,
           color=ink),
        _shape("rounded_rect", 0.6, 0.68, 0.34, 0.22, light),
        _eq("C_m\\frac{dV}{dt} = -\\sum_i g_i\\,(V - E_i)", 0.6, 0.69,
            0.34, 0.14, 16, color=ink),
    ]))
    s.append(_section("02", "Methods and results", mag,
                      note="Does opening Kv7 channels calm hyperexcitable "
                           "neurons?"))
    s.append(Slide(objects=[
        *_heading("Methods", mag, ink),
        *_flow(["Brain slices", "Patch clamp", "Drug wash-in",
                "Analysis"],
               [navy, "#2B4C7E", cyan, mag], y=0.32, h=0.16, pt=14,
               arrow=navy,
               notes=["mouse hippocampus, 300 µm",
                      "whole-cell, CA1 pyramidal cells",
                      "KN-7, 10 µM, 10 min",
                      "blind to condition"]),
        _shape("rounded_rect", 0.06, 0.7, 0.88, 0.18, light),
        _t("$n$ = 14 cells from 6 mice per group  ·  paired design  ·  "
           "two-sided t-test, $\\alpha$ = 0.05", 0.08, 0.7, 0.84, 0.18,
           15, valign="middle", align="center", color=ink),
    ]))
    s.append(Slide(objects=[
        *_heading("Results", mag, ink,
                  sub="Firing during a 1 s, 200 pA current step "
                      "(mean ± s.e.m.)"),
        *_maybe_pic(rate, 0.04, 0.29, 0.34, 0.66),
        _table([["Measure", "Control", "KN-7", "$p$"],
                ["Rate (Hz)", "12.4 ± 0.7", "7.7 ± 0.6", "< 0.001"],
                ["Threshold (mV)", "−51.8 ± 0.6", "−47.2 ± 0.7",
                 "< 0.001"],
                ["Rest $V_m$ (mV)", "−68.9 ± 0.5", "−72.4 ± 0.6",
                 "0.002"],
                ["Spike (mV)", "96.1 ± 1.4", "95.3 ± 1.5", "0.71"]],
               0.4, 0.31, 0.54, 0.38, navy, pt=10, striped=True,
               stripe_color=light),
        *_stat(0.42, 0.72, 0.26, "−38\\%", "firing rate", mag, 30),
        *_stat(0.68, 0.72, 0.26, "+4.6", "mV higher threshold", cyan, 30),
    ]))
    s.append(Slide(objects=[
        _bg(light),
        *_heading("Conclusions", mag, ink),
        *_card(0.06, 0.3, 0.27, 0.56, "Less firing",
               "KN-7 cuts firing by a third; spikes keep their shape.",
               cyan, badge="1", pt=12),
        *_card(0.365, 0.3, 0.27, 0.56, "How",
               "It hyperpolarises cells and raises the spike "
               "threshold.", mag, badge="2", pt=12),
        *_card(0.67, 0.3, 0.27, 0.56, "Next",
               "Test on seizures in vivo, and Kv7 knock-out controls.",
               navy, badge="3", pt=12),
    ]))
    s.append(_closing("Thank you", "h.kobayashi@ncc.example  ·  Centre "
                      "for Neural Circuits", navy, sub_colour=cyan))
    return _deck("Quieting overactive neurons", "Centre for Neural "
                 "Circuits", s, navy)


SCIENCE = [
    ("Climate science briefing", "CO$_2$ record, Earth's energy budget, "
     "regional impacts and warming scenarios to 2100", climate_briefing),
    ("Cell biology lecture", "An animal cell drawn from shapes, key "
     "terms, the cell cycle, mitosis and a quiz", cell_biology),
    ("Quantum physics seminar (dark)", "Schrödinger equation, particle "
     "in a box, wavefunctions and the double slit", quantum_seminar),
    ("Drug discovery pipeline", "Pipeline attrition, a dose–response "
     "chart and a candidate comparison table", drug_discovery),
    ("Astronomy: the life of stars", "Scale, an HR diagram, the star "
     "life cycle and spectral classes; dark navy", life_of_stars),
    ("Chemistry: reaction kinetics", "Rate laws, integrated forms, "
     "Arrhenius, an energy profile and a worked example",
     reaction_kinetics),
    ("Ecology field study", "Study site, transect method, species "
     "abundance, Shannon diversity and results", ecology_field),
    ("Neuroscience research talk", "A neuron from shapes, the action "
     "potential, methods, results with stats", neuroscience_talk),
]
