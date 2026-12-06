"""Example presentations designed like PowerPoint's own templates:
full-bleed colour, section dividers, agenda, big numbers, cards, team
circles — the slide itself carries the design (no beamer title bars,
footers or navigation symbols).

Each deck is built from the model only (Qt-free); charts are drawn with
matplotlib into *assets* the first time, as in examples.py.
"""
from __future__ import annotations

from pathlib import Path

from .examples import (
    _arrow, _gantt, _items, _kit, _label, _shape, _t, _table, _themed,
)
from .model import Deck, Slide, SlideLine, SlidePicture

_AR = 16 / 9                     # a circle's height, in slide fractions


# ----------------------------------------------------------------- helpers
def _bg(colour):
    """A full-bleed background block."""
    return _shape("rect", 0.0, 0.0, 1.0, 1.0, colour)


def _circle(cx, cy, r, fill, border=""):
    """A true circle of radius *r* (in slide widths) centred on cx, cy."""
    return _shape("circle", cx - r, cy - r * _AR, 2 * r, 2 * r * _AR, fill,
                  border=border)


def _heading(text, colour, ink="#1A1A1A", sub=""):
    """The slide's own title: big bold text and a short accent bar."""
    out = [_t(text, 0.06, 0.07, 0.88, 0.12, 26, bold=True, color=ink),
           _shape("rect", 0.06, 0.2, 0.06, 0.012, colour)]
    if sub:
        out.append(_t(sub, 0.06, 0.24, 0.88, 0.07, 13, color="#6B6B6B"))
    return out


def _section(number, title, colour, light="#FFFFFF", note=""):
    """A section divider: colour all over, a big number and the title."""
    objs = [_bg(colour),
            _t(number, 0.08, 0.26, 0.3, 0.2, 60, bold=True, color=light),
            _shape("rect", 0.08, 0.52, 0.1, 0.012, light),
            _t(title, 0.08, 0.57, 0.84, 0.14, 32, bold=True, color=light)]
    if note:
        objs.append(_t(note, 0.08, 0.72, 0.84, 0.08, 15, color=light))
    return Slide(objects=objs)


def _card(x, y, w, h, title, body, colour, fill="#FFFFFF", badge="",
          pt=13):
    """A content card: tinted box, coloured top edge, an optional round
    badge (number or letter), a bold title and a short text."""
    objs = [_shape("rounded_rect", x, y, w, h, fill, border="#D9D9D9"),
            _shape("rect", x, y, w, 0.014, colour)]
    ty = y + 0.05
    if badge:
        objs += [_circle(x + 0.055, y + 0.11, 0.03, colour),
                 _label(badge, x + 0.025, y + 0.11 - 0.03 * _AR, 0.06,
                        0.06 * _AR, 16)]
        ty = y + 0.2
    objs += [_t(title, x + 0.025, ty, w - 0.05, 0.07, 14, bold=True,
                color=colour),
             _t(body, x + 0.025, ty + 0.08, w - 0.05, h - (ty - y) - 0.1,
                pt, color="#404040")]
    return objs


def _stat(x, y, w, value, caption, colour, value_pt=40, ink="#555555"):
    return [_t(value, x, y, w, 0.15, value_pt, bold=True, color=colour,
               align="center"),
            _t(caption, x, y + 0.16, w, 0.08, 13, color=ink,
               align="center")]


def _agenda(items, colour, ink="#1A1A1A", y0=0.3, step=0.14):
    objs = []
    for i, item in enumerate(items):
        y = y0 + i * step
        objs += [_circle(0.12, y + 0.045, 0.028, colour),
                 _label(f"{i + 1:02d}", 0.092, y + 0.045 - 0.028 * _AR,
                        0.056, 0.056 * _AR, 14),
                 _t(item, 0.18, y + 0.012, 0.7, 0.07, 20, color=ink),
                 SlideLine(x=0.18, y=y + 0.1, w=0.7, h=0.0,
                           color="#D9D9D9", width_pt=0.8)]
    return objs


def _person(cx, y, initials, name, role, colour):
    return [_circle(cx, y + 0.1, 0.06, colour),
            _label(initials, cx - 0.06, y + 0.1 - 0.06 * _AR, 0.12,
                   0.12 * _AR, 24),
            _t(name, cx - 0.11, y + 0.24, 0.22, 0.07, 15, bold=True,
               align="center"),
            _t(role, cx - 0.11, y + 0.31, 0.22, 0.07, 12, align="center",
               color="#6B6B6B")]


def _closing(title, line, colour, light="#FFFFFF", sub_colour=""):
    return Slide(objects=[
        _bg(colour),
        _t(title, 0.08, 0.34, 0.84, 0.16, 44, bold=True, color=light,
           align="center"),
        _t(line, 0.08, 0.56, 0.84, 0.08, 16, color=sub_colour or light,
           align="center"),
    ])


def _deck(title, author, slides, colour, dark=False):
    deck = Deck(title=title, author=author, aspect="169", slides=slides,
                nav_symbols=False)
    kit = _kit("Dark" if dark else "Minimal black & white", primary=colour,
               accent=colour, title_style="plain", footer_style="none")
    return _themed(deck, kit)


# ------------------------------------------------------------------ charts
def _biz_charts(assets: Path) -> dict[str, str]:
    """Charts for these decks, drawn once into *assets*."""
    assets.mkdir(parents=True, exist_ok=True)
    keys = ("mrr", "revenue", "channels", "qbr", "thesis")
    paths = {k: assets / f"designed_{k}.png" for k in keys}
    if all(p.exists() for p in paths.values()):
        return {k: str(p) for k, p in paths.items()}
    import matplotlib
    matplotlib.use("Agg")
    import numpy as np
    from matplotlib.figure import Figure

    def clean(ax, ink="#404040"):
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(ink)
        ax.tick_params(colors=ink)

    def save(fig, key):
        fig.savefig(paths[key], dpi=200, bbox_inches="tight",
                    transparent=True)

    # monthly recurring revenue, startup
    fig = Figure(figsize=(5.2, 3.2)); ax = fig.add_subplot()
    m = np.arange(1, 13)
    mrr = 4 * 1.32 ** m
    ax.fill_between(m, mrr, color="#F25C54", alpha=0.15)
    ax.plot(m, mrr, color="#F25C54", lw=2.6, marker="o", ms=4)
    ax.set_xticks(m, ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O",
                      "N", "D"])
    ax.set_ylabel("MRR (£k)")
    clean(ax); save(fig, "mrr")

    # yearly revenue, company overview
    fig = Figure(figsize=(5.2, 3.2)); ax = fig.add_subplot()
    yrs = ["2021", "2022", "2023", "2024", "2025"]
    rev = [42, 51, 63, 78, 94]
    bars = ax.bar(yrs, rev, color=["#9FB3C8"] * 4 + ["#00A3AD"], width=0.6)
    for b, v in zip(bars, rev):
        ax.text(b.get_x() + b.get_width() / 2, v + 2, f"£{v}M",
                ha="center", fontsize=10, color="#1B365D")
    ax.set_ylim(0, 110); ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    clean(ax); save(fig, "revenue")

    # channel mix donut, marketing plan
    fig = Figure(figsize=(3.6, 3.6)); ax = fig.add_subplot()
    share = [35, 25, 20, 12, 8]
    cols = ["#E4572E", "#17BEBB", "#FFC914", "#2E282A", "#76B041"]
    ax.pie(share, colors=cols, startangle=90, counterclock=False,
           wedgeprops=dict(width=0.38, edgecolor="white", linewidth=2))
    ax.text(0, 0, "£480k", ha="center", va="center", fontsize=20,
            fontweight="bold", color="#2E282A")
    ax.set_aspect("equal"); save(fig, "channels")

    # revenue vs target, dark QBR
    fig = Figure(figsize=(5.4, 3.2)); ax = fig.add_subplot()
    q = ["Q1", "Q2", "Q3", "Q4"]
    actual = [11.2, 12.8, 14.1, 15.6]
    target = [11.0, 12.5, 14.5, 15.0]
    x = np.arange(4)
    ax.bar(x - 0.18, target, 0.34, color="#3B4B5E", label="Target")
    ax.bar(x + 0.18, actual, 0.34, color="#E9B44C", label="Actual")
    ax.set_xticks(x, q)
    ax.set_ylabel("Revenue (£M)", color="#E8EDF2")
    ax.legend(frameon=False, labelcolor="#E8EDF2")
    clean(ax, "#E8EDF2"); save(fig, "qbr")

    # thesis result: model vs measurement
    fig = Figure(figsize=(5.0, 3.3)); ax = fig.add_subplot()
    t = np.linspace(0, 10, 200)
    ax.plot(t, 1 - np.exp(-t / 2.4), color="#22313F", lw=2.4,
            label="Model")
    ts = np.linspace(0.3, 9.6, 14)
    rng = np.random.default_rng(3)
    ax.plot(ts, 1 - np.exp(-ts / 2.4) + rng.normal(0, 0.025, ts.size),
            "o", color="#C9A227", label="Measured")
    ax.set_xlabel("Time (h)"); ax.set_ylabel("Conversion")
    ax.legend(frameon=False)
    clean(ax); save(fig, "thesis")
    return {k: str(p) for k, p in paths.items()}


def _pic(path, x, y, w, h):
    return SlidePicture(path=path, x=x, y=y, w=w, h=h, keep_aspect=True,
                        locked=False)


# =================================================== 1. startup pitch deck
def startup_pitch(assets: Path) -> Deck:
    c = _biz_charts(assets)
    ind, coral, sand = "#3D348B", "#F25C54", "#F7B267"
    s = []
    s.append(Slide(objects=[
        _shape("rect", 0.0, 0.0, 0.56, 1.0, ind),
        _circle(0.8, 0.3, 0.2, sand),
        _circle(0.68, 0.8, 0.12, coral),
        _circle(0.94, 0.86, 0.06, ind),
        _t("Brightpath", 0.07, 0.3, 0.46, 0.15, 44, bold=True,
           color="#FFFFFF"),
        _t("Tutoring that adapts to every child", 0.07, 0.48, 0.44, 0.12,
           18, color="#E8E6F5"),
        _shape("rect", 0.07, 0.66, 0.08, 0.012, sand),
        _t("Seed round  ·  2026", 0.07, 0.7, 0.44, 0.07, 13,
           color="#E8E6F5"),
    ]))
    s.append(Slide(objects=[
        *_heading("The problem", coral),
        _t("1 in 3 pupils leaves primary school behind in maths — and "
           "one-to-one tutoring costs £40 an hour.", 0.06, 0.28, 0.88,
           0.14, 20),
        *_card(0.06, 0.44, 0.27, 0.48, "Big classes",
               "30 pupils, one teacher: the slow and the fast both lose.",
               coral, badge="1"),
        *_card(0.365, 0.44, 0.27, 0.48, "Too expensive",
               "Private tutors are out of reach for most families.",
               coral, badge="2"),
        *_card(0.67, 0.44, 0.27, 0.48, "Rigid apps",
               "Worksheets on a screen ignore what a child gets wrong.",
               coral, badge="3"),
    ]))
    s.append(Slide(objects=[
        _shape("rect", 0.0, 0.0, 1.0, 0.36, ind),
        _t("Our solution", 0.06, 0.08, 0.88, 0.12, 26, bold=True,
           color="#FFFFFF"),
        _t("A tutor in every tablet: it listens, finds the gap and teaches "
           "exactly that.", 0.06, 0.2, 0.88, 0.1, 16, color="#E8E6F5"),
        *_card(0.06, 0.44, 0.27, 0.44, "Diagnose",
               "Five-minute check-in finds each child's real gaps.",
               ind, badge="A"),
        *_card(0.365, 0.44, 0.27, 0.44, "Teach",
               "Short lessons with worked examples, read aloud.",
               ind, badge="B"),
        *_card(0.67, 0.44, 0.27, 0.44, "Report",
               "Teachers and parents see progress every week.",
               ind, badge="C"),
    ]))
    rings = [(0.34, "#E8E6F5", "TAM", "£6.2bn", "UK tutoring"),
             (0.24, sand, "SAM", "£1.1bn", "online, ages 7–11"),
             (0.13, coral, "SOM", "£85M", "5-year target")]
    mk = []
    for r, col, *_ in rings:
        mk.append(_circle(0.3, 0.6, r * 0.62, col))
    for i, (r, col, name, value, what) in enumerate(rings):
        y = 0.3 + i * 0.2
        mk += [_shape("rect", 0.6, y, 0.012, 0.15, col if i else ind),
               _t(f"{name}  {value}", 0.63, y, 0.32, 0.07, 22, bold=True,
                  color=ind),
               _t(what, 0.63, y + 0.09, 0.32, 0.06, 13, color="#6B6B6B")]
    s.append(Slide(objects=[*_heading("Market size", coral), *mk]))
    tiers = [("Family", "£9", "per month", "1 child · weekly report"),
             ("Family+", "£15", "per month", "up to 3 children · live help"),
             ("School", "£4", "per pupil / year", "whole class · dashboard")]
    tc = []
    for i, (name, price, per, what) in enumerate(tiers):
        x = 0.06 + i * 0.305
        hot = i == 1
        tc += [_shape("rounded_rect", x, 0.3, 0.27, 0.56,
                      ind if hot else "#F4F3FA", border="" if hot else
                      "#D9D9D9"),
               _t(name, x, 0.35, 0.27, 0.07, 18, bold=True, align="center",
                  color="#FFFFFF" if hot else ind),
               _t(price, x, 0.45, 0.27, 0.15, 44, bold=True, align="center",
                  color=sand if hot else coral),
               _t(per, x, 0.61, 0.27, 0.06, 12, align="center",
                  color="#E8E6F5" if hot else "#6B6B6B"),
               _t(what, x + 0.02, 0.71, 0.23, 0.1, 13, align="center",
                  color="#FFFFFF" if hot else "#404040")]
    s.append(Slide(objects=[*_heading("Business model", coral), *tc]))
    s.append(Slide(objects=[
        *_heading("Traction", coral, sub="Twelve months since launch"),
        _pic(c["mrr"], 0.05, 0.32, 0.55, 0.6),
        *_stat(0.64, 0.34, 0.3, "38k", "active pupils", coral),
        *_stat(0.64, 0.6, 0.3, "+32\\%", "revenue month on month", ind),
    ]))
    team = [("AM", "Amira Malik", "CEO · ex-teacher"),
            ("JO", "Jonas Ortiz", "CTO · ML lead"),
            ("PC", "Priya Chen", "Head of learning"),
            ("TW", "Tom Walsh", "Growth")]
    tm = []
    for i, p in enumerate(team):
        tm += _person(0.17 + i * 0.22, 0.34, *p,
                      (ind, coral, sand, "#7A6FBF")[i])
    s.append(Slide(objects=[*_heading("The team", coral), *tm]))
    use = [("Product \\& AI", 45, coral), ("Schools sales", 30, sand),
           ("Content", 15, "#9A93D6"), ("Operations", 10, "#E8E6F5")]
    bars = []
    x = 0.5
    for i, (name, pc, col) in enumerate(use):
        y = 0.4 + i * 0.12
        bars += [_t(name, 0.5, y, 0.2, 0.06, 14, color="#FFFFFF"),
                 _shape("rect", 0.7, y + 0.01, 0.18 * pc / 45, 0.045, col),
                 _t(f"{pc}\\%", 0.7 + 0.18 * pc / 45 + 0.01, y, 0.08, 0.06,
                    13, color="#FFFFFF")]
    s.append(Slide(objects=[
        _bg(ind),
        _t("The ask", 0.06, 0.1, 0.4, 0.1, 22, color=sand, bold=True),
        _t("£1.5M", 0.06, 0.3, 0.42, 0.22, 60, bold=True, color="#FFFFFF"),
        _t("seed, for 18 months of runway to 150 schools", 0.06, 0.56,
           0.38, 0.14, 16, color="#E8E6F5"),
        _t("Use of funds", 0.5, 0.28, 0.44, 0.08, 16, bold=True,
           color=sand),
        *bars,
    ]))
    s.append(_closing("Thank you", "amira@brightpath.example  ·  "
                      "brightpath.example", coral))
    return _deck("Brightpath — seed pitch", "Brightpath", s, ind)


# ================================================== 2. company overview
def company_overview(assets: Path) -> Deck:
    c = _biz_charts(assets)
    navy, teal, light = "#1B365D", "#00A3AD", "#E6F4F5"
    s = []
    s.append(Slide(objects=[
        _bg(navy),
        _shape("rect", 0.0, 0.72, 1.0, 0.012, teal),
        _shape("rect", 0.72, 0.0, 0.28, 0.72, "#24446F"),
        _shape("rect", 0.86, 0.0, 0.14, 0.72, teal),
        _t("Northwind\nLogistics", 0.07, 0.18, 0.62, 0.3, 38, bold=True,
           color="#FFFFFF"),
        _t("Company overview", 0.07, 0.54, 0.62, 0.08, 20, color=teal),
        _t("Investor day  ·  March 2026", 0.07, 0.8, 0.6, 0.07, 14,
           color="#C9D6E3"),
    ]))
    s.append(Slide(objects=[
        *_heading("Agenda", teal, navy),
        *_agenda(["Who we are", "What we stand for", "Our journey",
                  "Results and outlook"], teal, navy),
    ]))
    s.append(_section("01", "Who we are", navy, note="Freight that "
                      "arrives when we say it will"))
    s.append(Slide(objects=[
        *_heading("About us", teal, navy),
        _t("We move goods for 1,200 retailers across Europe by road, "
           "rail and sea — with one booking and one tracking page.",
           0.06, 0.28, 0.44, 0.3, 15),
        _t(_items("Founded 2009 in Rotterdam", "Offices in 9 countries",
                  "Carbon-neutral fleet since 2024"),
           0.06, 0.62, 0.44, 0.3, 14),
        _shape("rounded_rect", 0.54, 0.28, 0.4, 0.62, light),
        *_stat(0.54, 0.3, 0.2, "2,400", "people", navy, 32),
        *_stat(0.74, 0.3, 0.2, "9", "countries", navy, 32),
        *_stat(0.54, 0.6, 0.2, "98\\%", "on-time delivery", teal, 32),
        *_stat(0.74, 0.6, 0.2, "£94M", "revenue 2025", teal, 32),
    ]))
    vals = [("Reliable", "We promise a time and we keep it."),
            ("Open", "Every shipment visible, every price clear."),
            ("Green", "Lowest-carbon route by default."),
            ("Human", "A named person for every customer.")]
    vc = []
    for i, (name, text) in enumerate(vals):
        vc += _card(0.06 + i * 0.225, 0.32, 0.2, 0.52, name, text,
                    (navy, teal, "#2E8B57", "#E07A1F")[i], badge=name[0])
    s.append(Slide(objects=[*_heading("What we stand for", teal, navy),
                            *vc]))
    tl = [SlideLine(x=0.06, y=0.55, w=0.88, h=0.0, color="#9FB3C8",
                    width_pt=3)]
    for i, (yr, what) in enumerate((("2009", "Founded with 3 lorries"),
                                    ("2013", "First rail corridor"),
                                    ("2017", "Sea freight added"),
                                    ("2021", "Tracking platform"),
                                    ("2024", "Carbon-neutral"))):
        x = 0.12 + i * 0.19
        up = i % 2 == 0
        tl += [_circle(x, 0.55, 0.018, teal if i == 4 else navy),
               _t(yr, x - 0.09, 0.36 if up else 0.62, 0.18, 0.07, 20,
                  bold=True, align="center", color=navy),
               _t(what, x - 0.09, 0.43 if up else 0.69, 0.18, 0.08, 12,
                  align="center", color="#555555")]
    s.append(Slide(objects=[*_heading("Our journey", teal, navy), *tl]))
    s.append(_section("02", "Results and outlook", teal))
    s.append(Slide(objects=[
        *_heading("Revenue keeps growing", teal, navy,
                  sub="Group revenue, £ million"),
        _pic(c["revenue"], 0.05, 0.32, 0.55, 0.6),
        _shape("rounded_rect", 0.64, 0.34, 0.3, 0.5, light),
        _t("+21\\%", 0.66, 0.38, 0.26, 0.12, 36, bold=True, color=teal),
        _t(_items("Five years of growth", "Rail now 30\\% of volume",
                  "2026 target: £110M"), 0.66, 0.53, 0.27, 0.3, 13),
    ]))
    s.append(Slide(objects=[
        _bg(navy),
        _t("Let's talk", 0.07, 0.3, 0.6, 0.14, 40, bold=True,
           color="#FFFFFF"),
        _shape("rect", 0.07, 0.47, 0.08, 0.012, teal),
        _t("investors@northwind.example\\\\+31 10 555 0100\\\\"
           "northwind.example", 0.07, 0.52, 0.6, 0.25, 16,
           color="#C9D6E3"),
        _shape("rect", 0.8, 0.0, 0.2, 1.0, teal),
    ]))
    return _deck("Northwind Logistics — company overview",
                 "Northwind Logistics", s, navy)


# ===================================================== 3. marketing plan
def marketing_plan(assets: Path) -> Deck:
    c = _biz_charts(assets)
    coral, teal, ink, sun = "#E4572E", "#17BEBB", "#2E282A", "#FFC914"
    s = []
    s.append(Slide(objects=[
        _shape("rect", 0.0, 0.0, 1.0, 1.0, "#FFF8F0"),
        _shape("triangle", 0.55, 0.0, 0.9, 1.0, coral),
        _shape("rect", 0.9, 0.0, 0.1, 1.0, coral),
        _circle(0.82, 0.62, 0.1, sun),
        _t("Spring launch", 0.07, 0.28, 0.6, 0.14, 40, bold=True,
           color=ink),
        _t("Marketing plan  ·  Q2 2026", 0.07, 0.45, 0.6, 0.08, 20,
           color=coral),
        _t("Brand \\& growth team", 0.07, 0.8, 0.5, 0.06, 13,
           color="#6B6B6B"),
    ]))
    goals = [("+25\\%", "website visits", coral),
             ("4,000", "new trial sign-ups", teal),
             ("£12", "cost per lead (was £19)", ink)]
    gc = []
    for i, (v, what, col) in enumerate(goals):
        x = 0.06 + i * 0.305
        gc += [_shape("rounded_rect", x, 0.32, 0.27, 0.46, col),
               _t(v, x, 0.4, 0.27, 0.15, 40, bold=True, align="center",
                  color="#FFFFFF"),
               _t(what, x + 0.02, 0.58, 0.23, 0.12, 15, align="center",
                  color="#FFFFFF")]
    s.append(Slide(objects=[*_heading("Goals for the quarter", coral, ink),
                            *gc]))
    pers = [("SK", "Sam, 34", "Busy team lead", "Wants: set-up in a day. "
             "Reads: LinkedIn, newsletters.", coral),
            ("RD", "Rita, 52", "Finance director", "Wants: clear pricing, "
             "security proof. Reads: trade press.", teal)]
    pc = []
    for i, (ini, name, role, need, col) in enumerate(pers):
        x = 0.06 + i * 0.46
        pc += [_shape("rounded_rect", x, 0.3, 0.42, 0.56, "#FFFFFF",
                      border="#D9D9D9"),
               _circle(x + 0.1, 0.45, 0.06, col),
               _label(ini, x + 0.04, 0.45 - 0.06 * _AR, 0.12, 0.12 * _AR,
                      24),
               _t(name, x + 0.19, 0.36, 0.21, 0.08, 20, bold=True,
                  color=ink),
               _t(role, x + 0.19, 0.44, 0.21, 0.07, 14, color=col),
               _t(need, x + 0.03, 0.62, 0.36, 0.2, 14, color="#404040")]
    s.append(Slide(objects=[*_heading("Who we talk to", coral, ink), *pc]))
    legend = [("Paid social", "35\\%", coral), ("Search", "25\\%", teal),
              ("Events", "20\\%", sun), ("Content", "12\\%", ink),
              ("Partners", "8\\%", "#76B041")]
    lg = []
    for i, (name, pc_, col) in enumerate(legend):
        y = 0.32 + i * 0.1
        lg += [_shape("rounded_rect", 0.56, y + 0.012, 0.03, 0.05, col),
               _t(name, 0.61, y, 0.22, 0.07, 16),
               _t(pc_, 0.84, y, 0.1, 0.07, 16, bold=True, color=col)]
    s.append(Slide(objects=[
        *_heading("Channel mix", coral, ink, sub="Budget split, Q2"),
        _pic(c["channels"], 0.1, 0.3, 0.36, 0.64), *lg]))
    tasks = [("Teaser videos", 0, 1.5, 1.0), ("Paid social", 1, 2.0, 0.3),
             ("Launch event", 1.5, 0.5, 0.2), ("Webinars", 2, 1.0, 0.0),
             ("Case studies", 1, 2.0, 0.25)]
    s.append(Slide(objects=[
        *_heading("Campaign calendar", coral, ink),
        *_gantt(tasks, 3, 0.06, 0.3, 0.88, 0.56,
                coral, "#FBE3DB", now=1.6),
    ]))
    s.append(Slide(objects=[
        *_heading("Budget", coral, ink),
        _table([["Channel", "April", "May", "June", "Total"],
                ["Paid social", "£40k", "£70k", "£58k", "£168k"],
                ["Search", "£35k", "£40k", "£45k", "£120k"],
                ["Events", "£10k", "£80k", "£6k", "£96k"],
                ["Content \\& partners", "£30k", "£32k", "£34k", "£96k"],
                ["\\textbf{Total}", "£115k", "£222k", "£143k",
                 "\\textbf{£480k}"]],
               0.06, 0.3, 0.88, 0.5, ink, pt=15, striped=True,
               stripe_color="#FFF1EC"),
    ]))
    kpis = [("Visits", "182k", "+27\\%"), ("Sign-ups", "4,310", "+31\\%"),
            ("Cost / lead", "£11.40", "−40\\%"),
            ("Email opens", "41\\%", "+6 pts"),
            ("Event leads", "620", "new"), ("Pipeline", "£2.3M", "+18\\%")]
    kc = []
    for i, (name, v, d) in enumerate(kpis):
        x = 0.06 + (i % 3) * 0.305
        y = 0.3 + (i // 3) * 0.3
        kc += [_shape("rounded_rect", x, y, 0.27, 0.25, "#FFF8F0",
                      border="#F1D5C9"),
               _t(name, x + 0.02, y + 0.03, 0.23, 0.06, 13,
                  color="#6B6B6B"),
               _t(v, x + 0.02, y + 0.08, 0.23, 0.1, 26, bold=True,
                  color=ink),
               _t(d, x + 0.02, y + 0.18, 0.23, 0.06, 13, bold=True,
                  color=teal)]
    s.append(Slide(objects=[*_heading("How we'll measure it", coral, ink),
                            *kc]))
    s.append(_closing("Let's launch", "Questions → brand@example.com",
                      coral))
    return _deck("Spring launch — marketing plan", "Brand team", s,
                 coral)


# ====================================================== 4. thesis defence
def thesis_defence(assets: Path) -> Deck:
    c = _biz_charts(assets)
    navy, gold, light = "#22313F", "#C9A227", "#F4F1E6"
    s = []
    s.append(Slide(objects=[
        _bg(navy),
        _shape("rect", 0.0, 0.0, 0.02, 1.0, gold),
        _t("PhD thesis defence", 0.08, 0.14, 0.8, 0.07, 15, color=gold),
        _t("Light-driven catalysts for cleaner hydrogen", 0.08, 0.24, 0.84,
           0.24, 34, bold=True, color="#FFFFFF"),
        _shape("rect", 0.08, 0.53, 0.1, 0.01, gold),
        _t("Dr-to-be Lena Hartmann", 0.08, 0.58, 0.8, 0.07, 18,
           color="#FFFFFF"),
        _t("Supervisor: Prof. A. Okafor  ·  School of Chemistry  ·  "
           "June 2026", 0.08, 0.66, 0.84, 0.07, 13, color="#B8C2CC"),
    ]))
    s.append(Slide(objects=[
        *_heading("Outline", gold, navy),
        *_agenda(["Motivation", "Research questions", "Method",
                  "Results", "Contributions and future work"], navy, navy,
                 y0=0.27, step=0.13),
    ]))
    s.append(Slide(objects=[
        *_heading("Why it matters", gold, navy),
        _t("Hydrogen today is made from natural gas: 10 kg of CO$_2$ for "
           "every kilogram.", 0.06, 0.28, 0.5, 0.2, 17),
        _t(_items("Sunlight could split water instead",
                  "Today's catalysts are rare or unstable",
                  "Goal: cheap, stable, visible-light active"),
           0.06, 0.56, 0.5, 0.35, 15),
        _shape("rounded_rect", 0.62, 0.28, 0.32, 0.62, light),
        *_stat(0.62, 0.31, 0.32, "95\\%", "from fossil fuels", navy, 40),
        *_stat(0.62, 0.6, 0.32, "830 Mt", "CO$_2$ a year", gold, 30),
    ]))
    rq = [("RQ1", "Can a titania–carbon nitride junction absorb visible "
           "light?"),
          ("RQ2", "Does the junction stop charges recombining?"),
          ("RQ3", "Is it stable over 100 hours of use?")]
    rc = []
    for i, (q, text) in enumerate(rq):
        y = 0.3 + i * 0.19
        rc += [_shape("rounded_rect", 0.06, y, 0.88, 0.15, light),
               _shape("rounded_rect", 0.06, y, 0.12, 0.15, navy),
               _label(q, 0.06, y, 0.12, 0.15, 18, color=gold),
               _t(text, 0.21, y + 0.045, 0.7, 0.08, 17, color=navy)]
    s.append(Slide(objects=[*_heading("Research questions", gold, navy),
                            *rc]))
    steps = ["Synthesis", "Characterise", "Test under light", "Model"]
    fl = []
    for i, name in enumerate(steps):
        x = 0.06 + i * 0.235
        fl += [_shape("rounded_rect", x, 0.4, 0.19, 0.2,
                      navy if i % 2 == 0 else gold),
               _label(name, x, 0.4, 0.19, 0.2, 13)]
        if i < len(steps) - 1:
            fl.append(_arrow(x + 0.195, 0.5, x + 0.23, 0.5, navy, 2.4))
    fl.append(_t("XRD · XPS · UV-vis · photocurrent · kinetic model",
                 0.06, 0.7, 0.88, 0.07, 15, align="center",
                 color="#6B6B6B"))
    s.append(Slide(objects=[*_heading("Method", gold, navy), *fl]))
    s.append(Slide(objects=[
        *_heading("Results", gold, navy,
                  sub="Hydrogen yield follows first-order kinetics"),
        _pic(c["thesis"], 0.05, 0.32, 0.55, 0.6),
        _t("\\[ X(t) = 1 - e^{-t/\\tau} \\]", 0.62, 0.36, 0.32, 0.12, 22,
           align="center"),
        _t("$\\tau = 2.4$ h: 3× faster than titania alone", 0.62, 0.5,
           0.32, 0.14, 14, align="center", fill=light, corner="rounded",
           valign="middle"),
        _t("Stable for 120 h", 0.62, 0.68, 0.32, 0.08, 18, bold=True,
           align="center", color=gold),
    ]))
    contrib = ["A visible-light junction made in one step",
               "Proof that it halves charge recombination",
               "A kinetic model others can reuse"]
    cc = []
    for i, text in enumerate(contrib):
        y = 0.32 + i * 0.16
        cc += [_circle(0.1, y + 0.045, 0.026, gold),
               _label(str(i + 1), 0.074,
                      y + 0.045 - 0.026 * _AR, 0.052, 0.052 * _AR, 14),
               _t(text, 0.16, y + 0.01, 0.78, 0.08, 19, color=navy)]
    cc.append(_t("Next: scale to a 10 cm² panel; test sea water.", 0.06,
                 0.82, 0.88, 0.07, 15, italic=True, color="#6B6B6B"))
    s.append(Slide(objects=[*_heading("Contributions", gold, navy), *cc]))
    s.append(_closing("Thank you", "Questions welcome", navy,
                      sub_colour=gold))
    return _deck("PhD thesis defence", "Lena Hartmann", s, navy)


# =================================================== 5. training workshop
def training_workshop(assets: Path) -> Deck:
    purple, mint, light = "#5B2A86", "#2EC4B6", "#F3EDF8"
    s = []
    s.append(Slide(objects=[
        _bg(purple),
        _circle(0.86, 0.2, 0.14, "#6E3A9C"),
        _circle(0.95, 0.75, 0.09, mint),
        _t("Workshop", 0.07, 0.2, 0.6, 0.08, 16, color=mint, bold=True),
        _t("Giving feedback that helps", 0.07, 0.3, 0.7, 0.24, 38,
           bold=True, color="#FFFFFF"),
        _t("Half-day session for new managers", 0.07, 0.68, 0.7, 0.08, 17,
           color="#E4D7F0"),
    ]))
    s.append(Slide(objects=[
        *_heading("Today's plan", mint, purple),
        _table([["Time", "Session"],
                ["09:00", "Why feedback goes wrong"],
                ["09:40", "The SBI model"],
                ["10:30", "Break"],
                ["10:45", "Practice in pairs"],
                ["11:45", "Wrap-up and next steps"]],
               0.06, 0.28, 0.6, 0.6, purple, pt=15, striped=True,
               stripe_color=light),
        _shape("rounded_rect", 0.7, 0.28, 0.24, 0.6, mint),
        _t("Bring", 0.72, 0.32, 0.2, 0.07, 18, bold=True, color="#FFFFFF"),
        _t(_items("A real situation", "An open mind", "Coffee"), 0.72,
           0.42, 0.21, 0.4, 14, color="#FFFFFF"),
    ]))
    objs = [("Notice", "what actually happened, not the story about it"),
            ("Say", "it clearly, soon and in private"),
            ("Agree", "one next step, together")]
    oc = []
    for i, (verb, text) in enumerate(objs):
        oc += _card(0.06 + i * 0.305, 0.3, 0.27, 0.58, verb, text,
                    purple if i != 1 else mint, fill=light, badge=str(i + 1),
                    pt=14)
    s.append(Slide(objects=[*_heading("By the end you can…", mint, purple),
                            *oc]))
    sbi = [("S", "Situation", "“In this morning's client call…”"),
           ("B", "Behaviour", "“…you interrupted Ana twice…”"),
           ("I", "Impact", "“…and she stopped sharing her ideas.”")]
    sc = []
    for i, (k, name, ex) in enumerate(sbi):
        y = 0.3 + i * 0.19
        sc += [_circle(0.11, y + 0.07, 0.045, purple),
               _label(k, 0.065, y + 0.07 - 0.045 * _AR, 0.09, 0.09 * _AR,
                      26),
               _t(name, 0.18, y + 0.02, 0.22, 0.08, 20, bold=True,
                  color=purple),
               _t(ex, 0.4, y + 0.025, 0.54, 0.08, 16, italic=True,
                  color="#404040")]
    s.append(Slide(objects=[*_heading("The SBI model", mint, purple), *sc]))
    s.append(Slide(objects=[
        *_heading("Do and don't", mint, purple),
        _shape("rounded_rect", 0.06, 0.28, 0.42, 0.6, "#E6F7F5"),
        _t("Do", 0.09, 0.31, 0.36, 0.08, 22, bold=True, color="#1E8C80"),
        _t(_items("Describe what you saw", "Ask for their view",
                  "Follow up within a week"), 0.09, 0.42, 0.37, 0.4, 16),
        _shape("rounded_rect", 0.52, 0.28, 0.42, 0.6, "#FBE9EB"),
        _t("Don't", 0.55, 0.31, 0.36, 0.08, 22, bold=True,
           color="#C0392B"),
        _t(_items("Guess at motives", "Save it all for the review",
                  "Sandwich it in praise"), 0.55, 0.42, 0.37, 0.4, 16),
    ]))
    s.append(_section("Exercise", "Practice in pairs", mint,
                      note="15 minutes each way — then swap"))
    opts = ["A. “You're always late.”",
            "B. “Monday you joined at 9:20.”",
            "C. “Some people think you don't care.”",
            "D. “Let's not talk about it.”"]
    qc = []
    for i, text in enumerate(opts):
        x = 0.06 + (i % 2) * 0.45
        y = 0.32 + (i // 2) * 0.24
        right = i == 1
        qc.append(_t(text, x, y, 0.42, 0.18, 15, fill=mint if right else
                     light, color="#FFFFFF" if right else purple,
                     corner="rounded", valign="middle", bold=right))
    s.append(Slide(objects=[
        *_heading("Quick quiz", mint, purple,
                  sub="Which one is SBI feedback?"), *qc]))
    s.append(_closing("Thank you!", "Slides and worksheet: "
                      "intranet / learning / feedback", purple,
                      sub_colour=mint))
    return _deck("Giving feedback that helps", "People team", s, purple)


# ====================================== 6. quarterly business review (dark)
def quarterly_review(assets: Path) -> Deck:
    c = _biz_charts(assets)
    bg, panel, gold, ink, soft = ("#1E2A38", "#2A3A4D", "#E9B44C",
                                  "#F2F5F8", "#A9B6C4")
    s = []

    def page(*objs):
        return Slide(objects=[_bg(bg), *objs])

    s.append(page(
        _shape("rect", 0.06, 0.3, 0.012, 0.3, gold),
        _t("Q4 business review", 0.1, 0.28, 0.8, 0.14, 40, bold=True,
           color=ink),
        _t("Fiscal year 2025  ·  Leadership team", 0.1, 0.46, 0.8, 0.08,
           18, color=soft),
        _t("Confidential", 0.1, 0.82, 0.4, 0.06, 12, color=gold)))
    summ = [("Growth", "Revenue £15.6M, 4\\% above target"),
            ("Customers", "212 new logos; churn down to 1.8\\%"),
            ("People", "41 hires; engagement 82\\%")]
    sc = []
    for i, (name, text) in enumerate(summ):
        x = 0.06 + i * 0.305
        sc += [_shape("rounded_rect", x, 0.32, 0.27, 0.5, panel),
               _shape("rect", x, 0.32, 0.27, 0.014, gold),
               _t(name, x + 0.025, 0.38, 0.22, 0.08, 20, bold=True,
                  color=gold),
               _t(text, x + 0.025, 0.48, 0.22, 0.25, 16, color=ink)]
    s.append(page(*_heading("Executive summary", gold, ink), *sc))
    kpis = [("Revenue", "£15.6M", "+11\\% q/q"), ("Gross margin", "71\\%",
            "+2 pts"), ("ARR", "£58M", "+38\\% y/y"),
            ("NPS", "54", "+7"), ("Churn", "1.8\\%", "−0.6 pts"),
            ("Cash", "£22M", "26 mo runway")]
    kc = []
    for i, (name, v, d) in enumerate(kpis):
        x = 0.06 + (i % 3) * 0.305
        y = 0.3 + (i // 3) * 0.3
        kc += [_shape("rounded_rect", x, y, 0.27, 0.25, panel),
               _t(name, x + 0.025, y + 0.03, 0.22, 0.06, 13, color=soft),
               _t(v, x + 0.025, y + 0.09, 0.22, 0.1, 28, bold=True,
                  color=ink),
               _t(d, x + 0.025, y + 0.19, 0.22, 0.05, 12, color=gold)]
    s.append(page(*_heading("Key numbers", gold, ink), *kc))
    s.append(page(*_heading("Revenue vs target", gold, ink),
                  _pic(c["qbr"], 0.06, 0.3, 0.56, 0.62),
                  _t(_items("Beat target three quarters of four",
                            "Q3 miss: one delayed enterprise deal",
                            "Q4 closed it plus two more"),
                     0.66, 0.36, 0.3, 0.45, 15, color=ink)))
    s.append(page(
        *_heading("Wins and challenges", gold, ink),
        _shape("rounded_rect", 0.06, 0.28, 0.42, 0.6, panel),
        _t("Wins", 0.09, 0.31, 0.3, 0.08, 22, bold=True, color="#7BD389"),
        _t(_items("Largest deal in our history", "EU data centre live",
                  "Support replies under 1 hour"), 0.09, 0.42, 0.37, 0.4,
           15, color=ink),
        _shape("rounded_rect", 0.52, 0.28, 0.42, 0.6, panel),
        _t("Challenges", 0.55, 0.31, 0.36, 0.08, 22, bold=True,
           color="#F28B82"),
        _t(_items("Hiring engineers is slow", "Mid-market sales cycle "
                  "lengthening", "Two key renewals in Q1"), 0.55, 0.42,
           0.37, 0.4, 15, color=ink)))
    pri = ["Launch the analytics add-on", "Hire 12 engineers",
           "Renew both key accounts", "Open the Berlin office"]
    pc = []
    for i, text in enumerate(pri):
        y = 0.3 + i * 0.14
        pc += [_t(f"{i + 1}", 0.06, y, 0.08, 0.1, 30, bold=True,
                  color=gold),
               _t(text, 0.15, y + 0.02, 0.78, 0.08, 20, color=ink),
               SlideLine(x=0.15, y=y + 0.11, w=0.78, h=0.0, color=panel,
                         width_pt=1)]
    s.append(page(*_heading("Priorities for Q1", gold, ink), *pc))
    s.append(page(
        _t("Thank you", 0.1, 0.34, 0.8, 0.16, 44, bold=True, color=gold,
           align="center"),
        _t("Discussion and questions", 0.1, 0.56, 0.8, 0.08, 18,
           color=soft, align="center")))
    return _deck("Q4 business review", "Leadership team", s, gold,
                 dark=True)


DESIGNED = [
    ("Startup pitch", "A seed pitch: problem, solution, market circles, "
     "pricing, traction, team and the ask", startup_pitch),
    ("Company overview", "Corporate navy and teal: agenda, section "
     "dividers, values, history timeline and revenue", company_overview),
    ("Marketing plan", "Goals, personas, channel donut, campaign calendar, "
     "budget and a KPI dashboard", marketing_plan),
    ("Thesis defence", "Outline, motivation, research questions, method "
     "flow, results with an equation, contributions", thesis_defence),
    ("Training workshop", "Agenda, objectives, the SBI model, do and "
     "don't, an exercise and a quiz", training_workshop),
    ("Quarterly business review (dark)", "Executive summary, KPI "
     "dashboard, revenue vs target, wins, priorities", quarterly_review),
]
