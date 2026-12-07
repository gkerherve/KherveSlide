"""Ten more PowerPoint-style example presentations, built like
examples_designed.py: full-bleed colour, cards, big numbers, shapes and
arrows — the slide itself carries the design (no beamer bars).

Qt-free; the one chart is drawn with matplotlib into *assets* the first
time and left out if matplotlib is missing.
"""
from __future__ import annotations

from pathlib import Path

from .examples import _arrow, _eq, _items, _label, _shape, _t, _table
from .examples_designed import (
    _AR, _agenda, _bg, _card, _circle, _closing, _deck, _heading, _person,
    _pic, _section, _stat,
)
from .model import Slide, SlideLine


# ----------------------------------------------------------------- helpers
def _flow(steps, colours, y=0.4, h=0.2, x0=0.06, width=0.88, pt=13,
          arrow="#555555", notes=None, note_colour="#555555"):
    """Boxes left to right joined by arrows, an optional note under each."""
    n = len(steps)
    gap = 0.045
    w = (width - gap * (n - 1)) / n
    out = []
    for i, name in enumerate(steps):
        x = x0 + i * (w + gap)
        out += [_shape("rounded_rect", x, y, w, h, colours[i % len(colours)]),
                _label(name, x, y, w, h, pt)]
        if notes:
            out.append(_t(notes[i], x, y + h + 0.04, w, 0.16, 11,
                          align="center", color=note_colour))
        if i < n - 1:
            out.append(_arrow(x + w + 0.006, y + h / 2, x + w + gap - 0.006,
                              y + h / 2, arrow, 2.2))
    return out


def _timeline(events, line, dot, ink, note="#555555", y=0.55, hot=-1,
              hot_dot=""):
    """A horizontal line with dots; labels alternate above and below."""
    out = [SlideLine(x=0.06, y=y, w=0.88, h=0.0, color=line, width_pt=3)]
    n = len(events)
    step = 0.8 / (n - 1)
    for i, (when, what) in enumerate(events):
        x = 0.1 + i * step
        up = i % 2 == 0
        out += [_circle(x, y, 0.018, hot_dot if i == hot and hot_dot
                        else dot),
                _t(when, x - 0.09, y - 0.28 if up else y + 0.07, 0.18, 0.07,
                   18, bold=True, align="center", color=ink),
                _t(what, x - 0.09, y - 0.2 if up else y + 0.15, 0.18, 0.12,
                   11, align="center", color=note)]
    return out


def _checks(items, colour, x, y, ink="#1A1A1A", step=0.1, pt=15,
            done=(), w=0.8):
    """A checklist: a square per line, ticked ones filled."""
    out = []
    for i, text in enumerate(items):
        yy = y + i * step
        ticked = i in done
        out += [_shape("rounded_rect", x, yy + 0.008, 0.026, 0.026 * _AR,
                       colour if ticked else "#FFFFFF", border=colour)]
        if ticked:
            out.append(_label("\\checkmark", x, yy + 0.008, 0.026,
                              0.026 * _AR, 12))
        out.append(_t(text, x + 0.045, yy + 0.008, w, 0.06, pt,
                      color=ink))
    return out


def _bar_rows(rows, x, y, scale, colour, ink, step=0.11, label_w=0.22,
              value_fmt="{}"):
    """Horizontal bars with a label at the left and the value at the end."""
    out = []
    top = max(v for _n, v, *_ in rows)
    for i, (name, v, *col) in enumerate(rows):
        yy = y + i * step
        bw = scale * v / top
        out += [_t(name, x, yy, label_w, 0.06, 14, color=ink),
                _shape("rect", x + label_w, yy + 0.008, bw, 0.045,
                       col[0] if col else colour),
                _t(value_fmt.format(v), x + label_w + bw + 0.01, yy, 0.1,
                   0.06, 13, bold=True, color=ink)]
    return out


def _card4(*a, **kw):
    """_card for four across: a smaller title so one word fits."""
    objs = _card(*a, **kw)
    objs[-2].font_pt = 11
    return objs


def _chart(assets: Path) -> dict[str, str]:
    """The annual report's revenue chart; {} without matplotlib."""
    path = assets / "more_annual.png"
    if path.exists():
        return {"annual": str(path)}
    try:
        assets.mkdir(parents=True, exist_ok=True)
        import matplotlib
        matplotlib.use("Agg")
        from matplotlib.figure import Figure
    except Exception:
        return {}
    fig = Figure(figsize=(6.4, 3.6), dpi=150)
    ax = fig.add_subplot(111)
    years = ["2021", "2022", "2023", "2024", "2025"]
    rev = [212, 236, 251, 274, 301]
    ax.bar(years, rev, color=["#B8C4CE"] * 4 + ["#2F5D62"], width=0.6)
    for i, v in enumerate(rev):
        ax.text(i, v + 5, str(v), ha="center", fontsize=10, color="#333333")
    ax.set_ylim(0, 340)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.tick_params(left=False, labelleft=False, colors="#404040")
    fig.tight_layout()
    fig.savefig(path, transparent=True)
    return {"annual": str(path)}


# ===================================================== 1. product launch
def product_launch(assets: Path) -> Deck:
    ink, lime, sky, soft = "#14213D", "#A7E05A", "#3FA7D6", "#EEF6FB"
    s = []
    s.append(Slide(objects=[
        _bg(ink),
        _circle(0.78, 0.5, 0.2, sky),
        _circle(0.78, 0.5, 0.13, ink),
        _circle(0.78, 0.5, 0.05, lime),
        _t("Introducing", 0.07, 0.24, 0.5, 0.07, 18, color=lime, bold=True),
        _t("Orbit One", 0.07, 0.33, 0.5, 0.16, 48, bold=True,
           color="#FFFFFF"),
        _t("The pocket speaker that follows you from room to room",
           0.07, 0.52, 0.48, 0.14, 18, color="#C9D3E6"),
        _t("Launch briefing  ·  September 2026", 0.07, 0.8, 0.5, 0.06,
           13, color="#8796B3"),
    ]))
    s.append(Slide(objects=[
        *_heading("Agenda", sky, ink),
        *_agenda(["The product", "Who it is for", "Launch plan",
                  "Pricing and targets"], sky, ink),
    ]))
    s.append(_section("01", "The product", sky,
                      note="Small enough for a pocket, loud enough for "
                           "a party"))
    feats = [("Hand-off", "Music moves with you to the next speaker "
              "automatically."),
             ("Battery", "A full day and night on one charge, "
              "USB-C fast charging."),
             ("Waterproof", "IP67: rain, pool and kitchen sink are "
              "fine."),
             ("Quiet", "Turns itself down when a phone call comes "
              "in.")]
    fc = []
    for i, (t, b) in enumerate(feats):
        fc += _card4(0.06 + i * 0.225, 0.3, 0.2, 0.56, t, b,
                    (sky, ink, lime, "#F28F3B")[i], badge=str(i + 1))
    s.append(Slide(objects=[*_heading("Key features", sky, ink), *fc]))
    s.append(Slide(objects=[
        *_heading("Who it is for", sky, ink),
        *_person(0.22, 0.3, "UP", "Urban renters",
                 "small flats, many rooms", sky),
        *_person(0.5, 0.3, "FA", "Families", "kitchen to garden", ink),
        *_person(0.78, 0.3, "OA", "Outdoor fans", "beach, park, camping",
                 "#F28F3B"),
        _t("Ages 22–45  ·  already own a smart speaker  ·  stream daily",
           0.06, 0.78, 0.88, 0.07, 15, align="center", color="#6B6B6B"),
    ]))
    s.append(Slide(objects=[
        *_heading("Launch plan", sky, ink),
        *_flow(["Teaser", "Pre-orders", "Launch day", "In stores"],
               [ink, sky, lime, "#F28F3B"], y=0.36,
               notes=["Social clips and waitlist, week -6",
                      "Early-bird price, week -3",
                      "Live stream and press reviews",
                      "1,400 retail doors, week +2"]),
    ]))
    s.append(Slide(objects=[
        _bg(soft),
        *_heading("Pricing and targets", sky, ink),
        _shape("rounded_rect", 0.06, 0.3, 0.36, 0.58, ink),
        _t("£79", 0.06, 0.38, 0.36, 0.18, 60, bold=True, color=lime,
           align="center"),
        _t("launch price\\\\£69 for pre-orders", 0.08, 0.6, 0.32, 0.14,
           16, color="#FFFFFF", align="center"),
        *_stat(0.46, 0.32, 0.24, "250k", "units in year one", sky),
        *_stat(0.7, 0.32, 0.24, "38\\%", "gross margin", ink),
        *_stat(0.46, 0.6, 0.24, "4.5/5", "review score goal", "#F28F3B"),
        *_stat(0.7, 0.6, 0.24, "12", "launch countries", sky),
    ]))
    s.append(_closing("Turn it up", "launch@orbit.example  ·  "
                      "\\#OrbitOne", ink, sub_colour=lime))
    return _deck("Orbit One — product launch", "Orbit Audio", s, ink)


# ===================================================== 2. sales kick-off
def sales_kickoff(assets: Path) -> Deck:
    red, char, gold, light = "#C8102E", "#2B2D42", "#F4B942", "#F6F6F8"
    s = []
    s.append(Slide(objects=[
        _bg(char),
        _shape("rect", 0.0, 0.0, 0.025, 1.0, red),
        _shape("rect", 0.62, 0.0, 0.38, 1.0, red),
        _t("2027", 0.66, 0.36, 0.3, 0.2, 60, bold=True, color="#FFFFFF",
           align="center"),
        _t("Sales\\\\kick-off", 0.07, 0.2, 0.5, 0.28, 40, bold=True,
           color="#FFFFFF"),
        _t("One team, one number", 0.07, 0.54, 0.5, 0.08, 20, color=gold),
        _t("Hartwell Systems  ·  January", 0.07, 0.8, 0.5, 0.06, 13,
           color="#B8BCCB"),
    ]))
    s.append(Slide(objects=[
        *_heading("2026 in review", red, char),
        *_stat(0.06, 0.32, 0.28, "£48M", "bookings, 112\\% of plan", red),
        *_stat(0.36, 0.32, 0.28, "640", "new customers", char),
        *_stat(0.66, 0.32, 0.28, "94\\%", "renewal rate", red),
        _shape("rounded_rect", 0.06, 0.64, 0.88, 0.2, light),
        _t("Best quarter ever in Q4 — every region hit its number.",
           0.08, 0.64, 0.84, 0.2, 18, valign="middle", align="center",
           color=char),
    ]))
    s.append(_section("01", "Targets for 2027", red,
                      note="£60M bookings: +25\\% on last year"))
    s.append(Slide(objects=[
        *_heading("Territories and quotas", red, char),
        _table([["Territory", "Lead", "Accounts", "Quota", "Growth"],
                ["North", "R. Pike", "310", "£14M", "+18\\%"],
                ["South", "D. Asante", "280", "£13M", "+22\\%"],
                ["Central", "M. Ferro", "240", "£12M", "+30\\%"],
                ["Enterprise", "K. Lund", "60", "£15M", "+28\\%"],
                ["Partners", "S. Okoye", "—", "£6M", "+35\\%"],
                ["\\textbf{Total}", "", "890", "\\textbf{£60M}",
                 "\\textbf{+25\\%}"]],
               0.06, 0.28, 0.88, 0.6, char, pt=15, striped=True,
               stripe_color=light),
    ]))
    s.append(Slide(objects=[
        *_heading("Where the growth comes from", red, char),
        *_bar_rows([("New logos", 5.2, red), ("Upsell", 3.8, char),
                    ("New products", 2.1, gold), ("Price", 0.9, "#8D99AE")],
                   0.06, 0.34, 0.26, red, char, step=0.13, label_w=0.24,
                   value_fmt="£{}M"),
        _shape("rounded_rect", 0.7, 0.32, 0.24, 0.5, char),
        _t("£12M", 0.7, 0.38, 0.24, 0.12, 34, bold=True, color=gold,
           align="center"),
        _t("extra bookings\\\\needed in 2027", 0.72, 0.54, 0.2, 0.14, 14,
           color="#FFFFFF", align="center"),
    ]))
    tiers = [("Silver", "100\\%", "of quota", "Accelerator 1.2×"),
             ("Gold", "120\\%", "of quota", "Accelerator 1.5× + trip"),
             ("Platinum", "150\\%", "of quota", "Accelerator 2× + "
              "President's Club")]
    tc = []
    for i, (name, pc, per, what) in enumerate(tiers):
        x = 0.06 + i * 0.305
        hot = i == 2
        col = ("#8D99AE", gold, red)[i]
        tc += [_shape("rounded_rect", x, 0.3, 0.27, 0.56,
                      char if hot else light,
                      border="" if hot else "#D9D9D9"),
               _shape("rect", x, 0.3, 0.27, 0.02, col),
               _t(name, x, 0.36, 0.27, 0.07, 20, bold=True, align="center",
                  color="#FFFFFF" if hot else char),
               _t(pc, x, 0.46, 0.27, 0.14, 40, bold=True, align="center",
                  color=col),
               _t(per, x, 0.61, 0.27, 0.06, 12, align="center",
                  color="#B8BCCB" if hot else "#6B6B6B"),
               _t(what, x + 0.02, 0.7, 0.23, 0.12, 13, align="center",
                  color="#FFFFFF" if hot else "#404040")]
    s.append(Slide(objects=[*_heading("Incentive tiers", red, char), *tc]))
    s.append(Slide(objects=[
        *_heading("The first 90 days", red, char),
        *_flow(["Plan accounts", "Pipeline x3", "Close Q1"],
               [char, red, gold], y=0.36, h=0.18, pt=15,
               notes=["Territory plans signed by 31 Jan",
                      "Three times quota in pipeline by March",
                      "£13M booked by 31 March"]),
    ]))
    s.append(_closing("Let's go win", "Questions → sales-ops@hartwell"
                      ".example", red))
    return _deck("Sales kick-off 2027", "Hartwell Systems", s, red)


# ============================================== 3. new starter onboarding
def onboarding(assets: Path) -> Deck:
    teal, peach, ink, light = "#0F7173", "#F2A65A", "#22333B", "#EAF4F4"
    s = []
    s.append(Slide(objects=[
        _bg(light),
        _shape("rect", 0.0, 0.0, 0.45, 1.0, teal),
        _circle(0.22, 0.5, 0.13, peach),
        _label("Hi!", 0.09, 0.5 - 0.06, 0.26, 0.12, 44),
        _t("Welcome to\\\\Fernleaf", 0.5, 0.16, 0.45, 0.28, 36, bold=True,
           color=ink),
        _t("Your first week, the people you will meet and the tools you "
           "will use", 0.5, 0.5, 0.42, 0.14, 16, color="#52616B"),
        _shape("rect", 0.5, 0.75, 0.08, 0.012, peach),
        _t("People team  ·  New starter onboarding", 0.5, 0.79, 0.45,
           0.06, 12, color="#52616B"),
    ]))
    s.append(Slide(objects=[
        *_heading("What we do", peach, ink),
        _t("Fernleaf designs garden kits that let anyone grow food on a "
           "balcony.", 0.06, 0.28, 0.88, 0.1, 15, color=ink),
        *_card(0.06, 0.42, 0.27, 0.46, "Make it simple",
               "If a kit needs a manual, we have not finished it.", teal,
               badge="1"),
        *_card(0.365, 0.42, 0.27, 0.46, "Grow together",
               "Ask early, share what you learn, help freely.", teal,
               badge="2"),
        *_card(0.67, 0.42, 0.27, 0.46, "Leave it greener",
               "Every choice weighs its footprint.", teal, badge="3"),
    ]))
    s.append(Slide(objects=[
        *_heading("Your first week", peach, ink),
        _table([["Day", "Morning", "Afternoon"],
                ["Mon", "Welcome breakfast", "Laptop and accounts"],
                ["Tue", "Company story", "Meet your team"],
                ["Wed", "Product tour", "Shadow a colleague"],
                ["Thu", "Tools training", "First small task"],
                ["Fri", "Q\\&A with founders", "Check-in with manager"]],
               0.06, 0.28, 0.88, 0.6, teal, pt=15, striped=True,
               stripe_color=light),
    ]))
    s.append(Slide(objects=[
        *_heading("Who's who", peach, ink),
        *_person(0.17, 0.32, "NB", "Noor Baptiste", "Your manager", teal),
        *_person(0.39, 0.32, "EV", "Eli Varga", "Your buddy", peach),
        *_person(0.61, 0.32, "HS", "Hana Sato", "People partner", ink),
        *_person(0.83, 0.32, "OM", "Owen Mbeki", "IT help", "#6A994E"),
    ]))
    tools = [("Chat", "Team channels and quick questions"),
             ("Wiki", "How-tos, policies, the handbook"),
             ("Tracker", "Tasks, sprints and requests"),
             ("Calendar", "Meetings, leave, room booking")]
    tc = []
    for i, (name, what) in enumerate(tools):
        y = 0.3 + i * 0.15
        tc += [_shape("rounded_rect", 0.06, y, 0.88, 0.12, light),
               _shape("rounded_rect", 0.06, y, 0.18, 0.12, teal),
               _label(name, 0.06, y, 0.18, 0.12, 16),
               _t(what, 0.27, y, 0.65, 0.12, 16, color=ink,
                  valign="middle")]
    s.append(Slide(objects=[*_heading("Tools you will use", peach, ink),
                            *tc]))
    s.append(Slide(objects=[
        *_heading("Your first 90 days", peach, ink),
        *_flow(["Learn", "Contribute", "Own"], [teal, peach, ink],
               y=0.36, h=0.18, pt=18,
               notes=["Days 1–30: meet people, learn the product",
                      "Days 31–60: ship your first project",
                      "Days 61–90: own an area end to end"]),
    ]))
    s.append(Slide(objects=[
        *_heading("Before Friday", peach, ink),
        *_checks(["Sign your contract and policies", "Set up two-factor "
                  "sign-in", "Book a coffee with your buddy",
                  "Add your photo to the directory",
                  "Read the handbook's first chapter"], teal, 0.08, 0.3,
                 ink, step=0.11, pt=17, done=(0, 1), w=0.5),
        _circle(0.78, 0.55, 0.12, peach),
        _label("5", 0.66, 0.45, 0.24, 0.12, 48),
        _t("small things", 0.66, 0.6, 0.24, 0.06, 14, color="#FFFFFF",
           align="center", bold=True),
    ]))
    s.append(_closing("Glad you're here", "people@fernleaf.example  ·  "
                      "ask anything, any time", teal, sub_colour=peach))
    return _deck("Welcome to Fernleaf", "People team", s, teal)


# ======================================================= 4. annual report
def annual_report(assets: Path) -> Deck:
    c = _chart(assets)
    pine, stone, ink, light = "#2F5D62", "#A7C4BC", "#2B2B2B", "#F3F5F4"
    s = []
    s.append(Slide(objects=[
        _shape("rect", 0.0, 0.0, 0.06, 1.0, pine),
        _t("Annual report 2025", 0.12, 0.3, 0.8, 0.14, 40, bold=True,
           color=ink),
        _shape("rect", 0.12, 0.47, 0.1, 0.01, pine),
        _t("Calder \\& Moss Group", 0.12, 0.52, 0.8, 0.08, 20,
           color=pine),
        _t("Presented to shareholders  ·  April 2026", 0.12, 0.8, 0.8,
           0.06, 13, color="#7A7A7A"),
    ]))
    s.append(Slide(objects=[
        *_heading("Contents", pine, ink),
        *_agenda(["The year in numbers", "Our segments",
                  "Financial review", "Outlook for 2026"], pine, ink),
    ]))
    s.append(Slide(objects=[
        *_heading("The year in numbers", pine, ink),
        *_stat(0.06, 0.3, 0.28, "£301M", "revenue, +10\\%", pine, 34),
        *_stat(0.36, 0.3, 0.28, "£42M", "operating profit", ink, 34),
        *_stat(0.66, 0.3, 0.28, "14.0\\%", "operating margin", pine, 34),
        SlideLine(x=0.06, y=0.58, w=0.88, h=0.0, color="#D9D9D9",
                  width_pt=0.8),
        *_stat(0.06, 0.62, 0.28, "31.2p", "earnings per share", ink, 32),
        *_stat(0.36, 0.62, 0.28, "12.5p", "dividend, +8\\%", pine, 32),
        *_stat(0.66, 0.62, 0.28, "3,150", "colleagues", ink, 32),
    ]))
    rev = [_heading("Five years of growth", pine, ink,
                    sub="Revenue, £ million")]
    objs = [*rev[0]]
    if c:
        objs.append(_pic(c["annual"], 0.05, 0.32, 0.56, 0.6))
    else:
        objs += _bar_rows([("2021", 212), ("2022", 236), ("2023", 251),
                           ("2024", 274), ("2025", 301)], 0.06, 0.34, 0.36,
                          stone, ink, label_w=0.1)
    objs += [_shape("rounded_rect", 0.64, 0.32, 0.3, 0.62, light),
             _t("+9\\%", 0.67, 0.36, 0.24, 0.12, 36, bold=True,
                color=pine),
             _t("average growth a year since 2021", 0.67, 0.5, 0.24, 0.1,
                13, color="#555555"),
             _t(_items("Organic growth only", "All segments grew"),
                0.67, 0.64, 0.25, 0.2, 12)]
    s.append(Slide(objects=objs))
    segs = [("Building", "£142M", "47\\% of revenue · +7\\%"),
            ("Water", "£98M", "33\\% of revenue · +15\\%"),
            ("Services", "£61M", "20\\% of revenue · +9\\%")]
    sc = []
    for i, (name, v, what) in enumerate(segs):
        x = 0.06 + i * 0.305
        sc += [_shape("rounded_rect", x, 0.3, 0.27, 0.54, light),
               _shape("rect", x, 0.3, 0.27, 0.014, (pine, stone, ink)[i]),
               _t(name, x + 0.025, 0.36, 0.22, 0.07, 15, bold=True,
                  color=ink),
               _t(v, x + 0.025, 0.46, 0.22, 0.12, 34, bold=True,
                  color=pine),
               _t(what, x + 0.025, 0.62, 0.22, 0.12, 12, color="#555555")]
    s.append(Slide(objects=[*_heading("Our segments", pine, ink), *sc]))
    s.append(Slide(objects=[
        *_heading("Financial summary", pine, ink, sub="£ million"),
        _table([["", "2024", "2025", "Change"],
                ["Revenue", "274.1", "301.3", "+9.9\\%"],
                ["Gross profit", "96.0", "108.5", "+13.0\\%"],
                ["Operating profit", "36.4", "42.2", "+15.9\\%"],
                ["Net debt", "58.0", "44.7", "−22.9\\%"],
                ["Free cash flow", "24.8", "31.6", "+27.4\\%"]],
               0.06, 0.32, 0.88, 0.54, pine, pt=15, striped=True,
               stripe_color=light),
    ]))
    s.append(Slide(objects=[
        *_heading("Outlook for 2026", pine, ink),
        *_card(0.06, 0.3, 0.27, 0.54, "Grow water",
               "Two new plants; target +15\\% in water systems.", pine,
               badge="1"),
        *_card(0.365, 0.3, 0.27, 0.54, "Protect margin",
               "Energy hedged to 2027; pricing reviewed twice a year.",
               pine, badge="2"),
        *_card(0.67, 0.3, 0.27, 0.54, "Cut carbon",
               "−30\\% scope 1 and 2 emissions against 2022.", pine,
               badge="3"),
    ]))
    s.append(Slide(objects=[
        _bg(pine),
        _t("Thank you", 0.08, 0.34, 0.84, 0.16, 44, bold=True,
           color="#FFFFFF", align="center"),
        _t("investors@caldermoss.example", 0.08, 0.56, 0.84, 0.08, 16,
           color=stone, align="center"),
    ]))
    return _deck("Annual report 2025", "Calder & Moss Group", s, pine)


# ==================================== 5. conference keynote (dark)
def keynote(assets: Path) -> Deck:
    bg, mag, cyan, ink, soft = ("#0B0B12", "#FF3E7F", "#3DDCFF", "#F5F5F7",
                                "#8A8A9A")
    s = []

    def page(*objs):
        return Slide(objects=[_bg(bg), *objs])

    s.append(page(
        _circle(0.82, 0.3, 0.16, "#1A1A28"),
        _circle(0.9, 0.78, 0.07, mag),
        _t("Build less.", 0.08, 0.3, 0.7, 0.14, 48, bold=True, color=ink),
        _t("Ship more.", 0.08, 0.45, 0.7, 0.14, 48, bold=True, color=mag),
        _t("Keynote  ·  FutureStack Summit 2026", 0.08, 0.76, 0.7, 0.06,
           14, color=soft)))
    s.append(page(
        _t("Every team we met", 0.08, 0.3, 0.84, 0.1, 28, color=soft,
           align="center"),
        _t("had too many ideas", 0.04, 0.42, 0.92, 0.14, 34, bold=True,
           color=ink, align="center"),
        _t("and too little time.", 0.08, 0.6, 0.84, 0.1, 28, color=cyan,
           align="center")))
    s.append(page(
        _t("73\\%", 0.08, 0.2, 0.84, 0.3, 96, bold=True, color=mag,
           align="center"),
        _t("of features are rarely or never used", 0.08, 0.56, 0.84, 0.08,
           22, color=ink, align="center"),
        _t("survey of 1,200 product teams", 0.08, 0.68, 0.84, 0.06, 13,
           color=soft, align="center")))
    s.append(page(
        _t("01", 0.08, 0.26, 0.3, 0.2, 60, bold=True, color=cyan),
        _shape("rect", 0.08, 0.52, 0.1, 0.012, cyan),
        _t("Three rules", 0.08, 0.57, 0.84, 0.14, 36, bold=True,
           color=ink)))
    rules = [("Cut", "Say no to nine ideas to do the tenth well.", mag),
             ("Ship", "Small and weekly beats big and yearly.", cyan),
             ("Listen", "Watch five users before writing a line.", ink)]
    rc = []
    for i, (word, line, col) in enumerate(rules):
        y = 0.18 + i * 0.24
        rc += [_t(word, 0.08, y, 0.3, 0.16, 44, bold=True, color=col),
               _t(line, 0.4, y + 0.04, 0.52, 0.1, 20, color=soft)]
    s.append(page(*rc))
    s.append(page(
        *_flow(["Idea", "Prototype", "Five users", "Ship", "Measure"],
               ["#1A1A28", "#24243A", "#2E2E4A", mag, cyan], y=0.38,
               h=0.2, pt=12, arrow=soft),
        _t("One loop. One week.", 0.08, 0.7, 0.84, 0.1, 26, bold=True,
           color=ink, align="center")))
    s.append(page(
        _t("“", 0.08, 0.12, 0.1, 0.2, 96, bold=True, color=mag),
        _t("The best feature is the one you didn't build.", 0.16, 0.3,
           0.78, 0.3, 30, bold=True, color=ink),
        _t("— a tired engineer, at 2 a.m.", 0.16, 0.7, 0.7, 0.06, 16,
           color=soft)))
    s.append(page(
        _t("Build less.", 0.08, 0.3, 0.84, 0.14, 48, bold=True, color=ink,
           align="center"),
        _t("Thank you", 0.08, 0.5, 0.84, 0.1, 28, color=mag,
           align="center"),
        _t("@futurestack  ·  slides at futurestack.example", 0.08, 0.72,
           0.84, 0.06, 14, color=soft, align="center")))
    return _deck("Build less. Ship more.", "FutureStack Summit", s, mag,
                 dark=True)


# ================================================ 6. lesson: water cycle
def water_cycle(assets: Path) -> Deck:
    blue, sun, leaf, navy, sky = ("#1E88E5", "#FFB300", "#43A047",
                                  "#0D3B66", "#E3F2FD")
    s = []
    s.append(Slide(objects=[
        _bg(sky),
        _circle(0.84, 0.22, 0.09, sun),
        _shape("ellipse", 0.55, 0.3, 0.22, 0.12, "#FFFFFF"),
        _shape("ellipse", 0.62, 0.25, 0.18, 0.12, "#FFFFFF"),
        _shape("rect", 0.0, 0.8, 1.0, 0.2, blue),
        _t("The water\\\\cycle", 0.07, 0.18, 0.5, 0.28, 40, bold=True,
           color=navy),
        _t("Where does rain come from?", 0.07, 0.54, 0.5, 0.08, 20,
           color=blue),
        _t("Science  ·  Year 5", 0.07, 0.86, 0.5, 0.06, 15,
           color="#FFFFFF", bold=True),
    ]))
    s.append(Slide(objects=[
        *_heading("Today we will learn", sun, navy),
        *_checks(["Name the four stages of the water cycle",
                  "Explain what evaporation means",
                  "Draw the cycle with arrows",
                  "Say why the cycle matters to us"], blue, 0.08, 0.32,
                 navy, step=0.12, pt=19, w=0.8),
    ]))
    stages = [("Evaporation", "The sun warms water and it rises as "
               "vapour.", sun),
              ("Condensation", "Vapour cools high up and forms "
               "clouds.", "#90A4AE"),
              ("Precipitation", "Drops get heavy and fall as rain or "
               "snow.", blue),
              ("Collection", "Water gathers in rivers, lakes and the "
               "sea.", leaf)]
    sc = []
    for i, (n, b, col) in enumerate(stages):
        sc += _card4(0.06 + i * 0.225, 0.3, 0.2, 0.56, n, b, col,
                    badge=str(i + 1), pt=12)
    s.append(Slide(objects=[*_heading("Four stages", sun, navy), *sc]))
    # the cycle as a ring of four boxes with arrows going round
    bw, bh = 0.24, 0.13
    pos = [(0.38, 0.27), (0.68, 0.5), (0.38, 0.75), (0.08, 0.5)]
    cols = [sun, "#90A4AE", blue, leaf]
    names = ["Evaporation", "Condensation", "Precipitation", "Collection"]
    cy = []
    for (x, y), col, n in zip(pos, cols, names):
        cy += [_shape("rounded_rect", x, y, bw, bh, col),
               _label(n, x, y, bw, bh, 15)]
    cy += [_arrow(0.62, 0.36, 0.72, 0.49, navy, 2.6),
           _arrow(0.78, 0.64, 0.63, 0.78, navy, 2.6),
           _arrow(0.37, 0.82, 0.22, 0.64, navy, 2.6),
           _arrow(0.2, 0.49, 0.37, 0.35, navy, 2.6),
           _circle(0.5, 0.57, 0.06, "#FFFFFF", border=blue),
           _label("Sun", 0.44, 0.57 - 0.05, 0.12, 0.1, 14, color=navy)]
    s.append(Slide(objects=[_bg(sky), *_heading("Round and round", sun,
                                                navy), *cy]))
    s.append(Slide(objects=[
        *_heading("Did you know?", sun, navy),
        *_stat(0.06, 0.32, 0.28, "97\\%", "of Earth's water is salty sea",
               blue),
        *_stat(0.36, 0.32, 0.28, "9 days", "a drop stays in the air",
               sun),
        *_stat(0.66, 0.32, 0.28, "4 billion", "years the cycle has run",
               leaf, 34),
        _shape("rounded_rect", 0.06, 0.66, 0.88, 0.18, sky),
        _t("The water you drink today may once have been drunk by a "
           "dinosaur!", 0.08, 0.66, 0.84, 0.18, 17, valign="middle",
           align="center", color=navy),
    ]))
    qs = [("1", "What makes water evaporate?"),
          ("2", "What are clouds made of?"),
          ("3", "Name two kinds of precipitation."),
          ("4", "Where does rain water go next?")]
    qc = []
    for i, (n, q) in enumerate(qs):
        x = 0.06 + (i % 2) * 0.45
        y = 0.3 + (i // 2) * 0.3
        qc += [_shape("rounded_rect", x, y, 0.43, 0.27,
                      (sun, blue, leaf, "#8E24AA")[i]),
               _t(f"Q{n}", x + 0.025, y + 0.03, 0.1, 0.08, 22, bold=True,
                  color="#FFFFFF"),
               _t(q, x + 0.025, y + 0.12, 0.38, 0.12, 15, color="#FFFFFF")]
    s.append(Slide(objects=[*_heading("Quick quiz", sun, navy), *qc]))
    s.append(Slide(objects=[
        _bg(blue),
        _circle(0.85, 0.22, 0.08, sun),
        _t("Great work!", 0.08, 0.34, 0.84, 0.16, 40,
           bold=True, color="#FFFFFF", align="center"),
        _t("Homework: draw the water cycle in your garden or street",
           0.08, 0.56, 0.84, 0.08, 17, color="#FFFFFF", align="center"),
    ]))
    return _deck("The water cycle", "Year 5 Science", s, blue)


# ================================================ 7. project retrospective
def retrospective(assets: Path) -> Deck:
    plum, green, amber, ink, light = ("#4A306D", "#2A9D8F", "#E9A23B",
                                      "#262626", "#F5F2F8")
    s = []
    s.append(Slide(objects=[
        _bg(plum),
        _shape("rect", 0.0, 0.74, 1.0, 0.26, "#3B2657"),
        _t("Project Lantern", 0.07, 0.24, 0.8, 0.14, 40, bold=True,
           color="#FFFFFF"),
        _t("Retrospective", 0.07, 0.42, 0.8, 0.08, 22, color=amber),
        _t("Customer portal rebuild  ·  February–November 2026", 0.07,
           0.82, 0.8, 0.06, 14, color="#D6CCE4"),
    ]))
    s.append(Slide(objects=[
        *_heading("How we got here", amber, plum),
        *_timeline([("Feb", "Kick-off and discovery"),
                    ("Apr", "Design signed off"),
                    ("Jun", "Beta to 50 customers"),
                    ("Sep", "Migration weekend"),
                    ("Nov", "Old portal switched off")],
                   "#C9BEDA", plum, plum, hot=4, hot_dot=amber),
    ]))
    s.append(Slide(objects=[
        *_heading("By the numbers", amber, plum),
        *_stat(0.06, 0.32, 0.22, "9", "months, 1 over plan", plum, 32),
        *_stat(0.28, 0.32, 0.22, "104\\%", "of budget", amber, 32),
        *_stat(0.5, 0.32, 0.22, "−61\\%", "support tickets", green, 32),
        *_stat(0.72, 0.32, 0.22, "4.6", "customer rating", plum, 32),
        _shape("rounded_rect", 0.06, 0.66, 0.88, 0.18, light),
        _t("Late, slightly over budget — and customers love it.", 0.08,
           0.66, 0.84, 0.18, 18, valign="middle", align="center",
           color=plum),
    ]))
    cols = [("Went well", green, ["Weekly demos kept trust high",
                                  "Beta found 80\\% of bugs",
                                  "Migration had no downtime"]),
            ("To improve", amber, ["Scope grew after sign-off",
                                   "Testing squeezed at the end",
                                   "Two hand-overs lost context"]),
            ("Puzzles", "#8E7DBE", ["Why did search take 3 sprints?",
                                    "Who owns the design system?"])]
    cc = []
    for i, (name, col, lines) in enumerate(cols):
        x = 0.06 + i * 0.305
        cc += [_shape("rounded_rect", x, 0.28, 0.27, 0.62, light),
               _shape("rounded_rect", x, 0.28, 0.27, 0.1, col),
               _label(name, x, 0.28, 0.27, 0.1, 17),
               _t(_items(*lines), x + 0.015, 0.42, 0.25, 0.44, 13,
                  color=ink)]
    s.append(Slide(objects=[*_heading("What we learned", amber, plum),
                            *cc]))
    s.append(_section("02", "Actions", amber, note="Small, owned and "
                      "dated"))
    s.append(Slide(objects=[
        *_heading("Actions", amber, plum),
        _table([["Action", "Owner", "By"],
                ["Freeze scope at design sign-off", "Product lead", "Jan"],
                ["Testing in every sprint, not at the end", "QA lead",
                 "Jan"],
                ["Hand-over checklist for leavers", "Delivery manager",
                 "Feb"],
                ["Name an owner for the design system", "Head of design",
                 "Feb"]],
               0.06, 0.3, 0.88, 0.5, plum, pt=15, striped=True,
               stripe_color=light),
    ]))
    s.append(_closing("Thank you, team", "Cake in the kitchen at 4 pm",
                      plum, sub_colour=amber))
    return _deck("Project Lantern — retrospective", "Delivery team", s,
                 plum)


# =================================================== 8. lab group meeting
def lab_meeting(assets: Path) -> Deck:
    navy, teal, coral, light = "#1D3557", "#2A9D8F", "#E76F51", "#EDF6F9"
    s = []
    s.append(Slide(objects=[
        _bg(navy),
        _circle(0.82, 0.32, 0.05, teal),
        _circle(0.9, 0.5, 0.035, coral),
        _circle(0.78, 0.6, 0.03, "#A8DADC"),
        SlideLine(x=0.82, y=0.32, w=0.08, h=0.18, color="#A8DADC",
                  width_pt=2),
        SlideLine(x=0.82, y=0.32, w=-0.04, h=0.28, color="#A8DADC",
                  width_pt=2),
        _t("Group meeting", 0.07, 0.22, 0.6, 0.07, 16, color=teal,
           bold=True),
        _t("Enzyme kinetics of\\\\a new lipase variant", 0.07, 0.3, 0.66,
           0.3, 28, bold=True, color="#FFFFFF"),
        _t("Progress update  ·  Biocatalysis lab  ·  week 48", 0.07, 0.72,
           0.65, 0.06, 14, color="#A8DADC"),
    ]))
    s.append(Slide(objects=[
        *_heading("Aims", coral, navy),
        *_card(0.06, 0.3, 0.27, 0.54, "Express",
               "Produce the L231F variant in E. coli at >20 mg/L.", teal,
               badge="1"),
        *_card(0.365, 0.3, 0.27, 0.54, "Measure",
               "Get $K_m$ and $k_{cat}$ against the wild type.", teal,
               badge="2"),
        *_card(0.67, 0.3, 0.27, 0.54, "Explain",
               "Link any change to the active-site structure.", teal,
               badge="3"),
    ]))
    s.append(Slide(objects=[
        *_heading("Method", coral, navy),
        *_flow(["Clone", "Express", "Purify", "Assay", "Fit"],
               [navy, teal, navy, teal, coral], y=0.36, h=0.18, pt=14,
               arrow=navy,
               notes=["site-directed mutagenesis", "37 °C, IPTG 0.5 mM",
                      "Ni-NTA, then SEC", "pNP-butyrate, 405 nm",
                      "non-linear least squares"]),
    ]))
    s.append(Slide(objects=[
        *_heading("Model", coral, navy,
                  sub="Initial rates follow Michaelis–Menten kinetics"),
        _shape("rounded_rect", 0.06, 0.32, 0.88, 0.32, light),
        _eq("v_0 = \\frac{k_{cat}\\,[E]_0\\,[S]}{K_m + [S]}", 0.06, 0.33,
            0.88, 0.28, 28, color=navy),
        _t(_items("$K_m$: substrate concentration at half $V_{max}$",
                  "$k_{cat}/K_m$: catalytic efficiency"),
           0.08, 0.7, 0.84, 0.2, 15, color=navy),
    ]))
    s.append(Slide(objects=[
        *_heading("Results", coral, navy, sub="Mean ± s.d., n = 3"),
        _table([["Enzyme", "$K_m$ (mM)", "$k_{cat}$ (s$^{-1}$)",
                 "$k_{cat}/K_m$"],
                ["Wild type", "0.42 ± 0.03", "18.1 ± 0.9", "43"],
                ["L231F", "0.19 ± 0.02", "24.6 ± 1.2", "129"],
                ["L231A", "0.88 ± 0.07", "9.4 ± 0.6", "11"]],
               0.06, 0.34, 0.6, 0.4, navy, pt=14, striped=True,
               stripe_color=light),
        _shape("rounded_rect", 0.7, 0.34, 0.24, 0.4, coral),
        _t("3×", 0.7, 0.38, 0.24, 0.14, 44, bold=True, color="#FFFFFF",
           align="center"),
        _t("more efficient than the wild type", 0.72, 0.56, 0.2, 0.14, 13,
           color="#FFFFFF", align="center"),
    ]))
    s.append(Slide(objects=[
        *_heading("Next steps", coral, navy),
        *_checks(["Repeat assay at 25 and 45 °C",
                  "Crystallise L231F",
                  "MD simulation of the active site",
                  "Draft figures for the paper"], teal, 0.08, 0.32, navy,
                 step=0.12, pt=16, done=(0,), w=0.5),
        _shape("rounded_rect", 0.62, 0.32, 0.32, 0.46, light),
        _t("Help needed", 0.65, 0.36, 0.26, 0.07, 16, bold=True,
           color=coral),
        _t("Beamtime slot in January — who is going?", 0.65, 0.46, 0.26,
           0.26, 15, color=navy),
    ]))
    s.append(_closing("Questions?", "Data and notebook on the group "
                      "drive  ·  /kinetics/L231F", navy, sub_colour=teal))
    return _deck("Lipase variant kinetics", "Biocatalysis lab", s, navy)


# ========================================================= 9. event plan
def event_plan(assets: Path) -> Deck:
    violet, orange, ink, light = "#3A0CA3", "#F77F00", "#1B1B2F", "#F1EEFB"
    s = []
    s.append(Slide(objects=[
        _bg(violet),
        _shape("rect", 0.68, 0.0, 0.32, 1.0, orange),
        _t("14–15\\\\MAY", 0.7, 0.34, 0.28, 0.3, 40, bold=True,
           color="#FFFFFF", align="center"),
        _t("Open Data\\\\Days 2027", 0.07, 0.18, 0.58, 0.3, 38, bold=True,
           color="#FFFFFF"),
        _t("Event plan for the organising committee", 0.07, 0.54, 0.56,
           0.14, 17, color="#D8CCF5"),
        _t("Lakeside Conference Centre  ·  600 guests", 0.07, 0.8, 0.58,
           0.06, 13, color="#D8CCF5"),
    ]))
    s.append(Slide(objects=[
        *_heading("Agenda", orange, ink),
        *_agenda(["Venue", "Programme", "Budget", "Checklist"], violet,
                 ink),
    ]))
    s.append(Slide(objects=[
        *_heading("Venue", orange, ink),
        _t("Lakeside Conference Centre — ten minutes from the station, "
           "step-free throughout.", 0.06, 0.28, 0.44, 0.2, 16, color=ink),
        _t(_items("Main hall, 650 seats", "Four break-out rooms",
                  "Exhibition foyer for 20 stands"), 0.06, 0.52, 0.44,
           0.32, 15, color=ink),
        _shape("rounded_rect", 0.54, 0.28, 0.4, 0.6, light),
        *_stat(0.54, 0.31, 0.2, "650", "seats", violet, 32),
        *_stat(0.74, 0.31, 0.2, "5", "rooms", violet, 32),
        *_stat(0.54, 0.6, 0.2, "10 min", "from the station", orange, 26),
        *_stat(0.74, 0.6, 0.2, "100\\%", "step-free", orange, 32),
    ]))
    s.append(Slide(objects=[
        *_heading("Programme — day one", orange, ink),
        _table([["Time", "Main hall", "Break-out rooms"],
                ["09:00", "Registration and coffee", "—"],
                ["10:00", "Opening keynote", "—"],
                ["11:15", "Panel: open data in cities", "Workshops A–D"],
                ["13:00", "Lunch and exhibition", "—"],
                ["14:00", "Lightning talks", "Hack tables"],
                ["17:30", "Drinks by the lake", "—"]],
               0.06, 0.28, 0.88, 0.62, violet, pt=14, striped=True,
               stripe_color=light),
    ]))
    s.append(Slide(objects=[
        *_heading("Budget", orange, ink, sub="£186k in total"),
        *_bar_rows([("Venue", 62, violet), ("Catering", 48, orange),
                    ("AV and stream", 31, violet),
                    ("Speakers' travel", 22, orange),
                    ("Marketing", 14, violet), ("Contingency", 9,
                                                "#9D8DF1")],
                   0.06, 0.32, 0.3, violet, ink, step=0.1, label_w=0.22,
                   value_fmt="£{}k"),
        _shape("rounded_rect", 0.74, 0.32, 0.2, 0.5, light),
        _t("£310", 0.74, 0.38, 0.2, 0.12, 30, bold=True, color=violet,
           align="center"),
        _t("per guest, against £420 ticket", 0.76, 0.54, 0.16, 0.2, 12,
           color=ink, align="center"),
    ]))
    s.append(Slide(objects=[
        *_heading("Road to the event", orange, ink),
        *_timeline([("Nov", "Venue booked"), ("Jan", "Call for talks"),
                    ("Feb", "Tickets on sale"), ("Mar", "Programme out"),
                    ("May", "Event days")],
                   "#C9C1EA", violet, ink, hot=4, hot_dot=orange),
    ]))
    s.append(Slide(objects=[
        *_heading("Checklist", orange, ink),
        *_checks(["Venue contract signed", "Caterer chosen",
                  "Keynote speaker confirmed", "Live-stream supplier",
                  "Badges and lanyards printed",
                  "Volunteer rota"], violet, 0.08, 0.3, ink, step=0.1,
                 pt=16, done=(0, 1, 2)),
        _circle(0.76, 0.55, 0.13, violet),
        _label("3 / 6", 0.63, 0.47, 0.26, 0.12, 36),
        _t("done", 0.63, 0.62, 0.26, 0.06, 15, color="#FFFFFF",
           align="center"),
    ]))
    s.append(_closing("See you there", "team@opendatadays.example",
                      violet, sub_colour=orange))
    return _deck("Open Data Days 2027 — event plan", "Organising "
                 "committee", s, violet)


# =================================================== 10. fundraising
def fundraising(assets: Path) -> Deck:
    green, sun, earth, ink, light = ("#1B4332", "#F4A261", "#95D5B2",
                                     "#1A1A1A", "#F1F8F4")
    s = []
    s.append(Slide(objects=[
        _bg(green),
        _circle(0.8, 0.5, 0.18, "#2D6A4F"),
        _circle(0.8, 0.5, 0.1, earth),
        _t("Clear Springs", 0.07, 0.26, 0.6, 0.14, 40, bold=True,
           color="#FFFFFF"),
        _t("Clean water for every village school", 0.07, 0.44, 0.55,
           0.12, 20, color=earth),
        _shape("rect", 0.07, 0.66, 0.08, 0.012, sun),
        _t("2027 appeal", 0.07, 0.7, 0.5, 0.06, 15, color="#FFFFFF"),
    ]))
    s.append(Slide(objects=[
        *_heading("Our mission", sun, green),
        _t("No child should miss lessons to fetch water.", 0.06, 0.29, 0.88,
           0.12, 19, bold=True, color=green),
        _t("We build wells and rain tanks at rural schools, train local "
           "teams to keep them running, and teach hygiene in the "
           "classroom.", 0.06, 0.46, 0.6, 0.3, 16, color=ink),
        _shape("rounded_rect", 0.7, 0.46, 0.24, 0.36, light),
        _t("Since 2014", 0.7, 0.5, 0.24, 0.07, 15, bold=True,
           color=green, align="center"),
        _t("412", 0.7, 0.58, 0.24, 0.1, 30, bold=True, color=sun,
           align="center"),
        _t("schools in 6 countries", 0.7, 0.7, 0.24, 0.07, 15, color=ink,
           align="center"),
    ]))
    s.append(Slide(objects=[
        _bg(light),
        *_heading("Our impact so far", sun, green),
        *_stat(0.06, 0.32, 0.28, "412", "schools with water", green),
        *_stat(0.36, 0.32, 0.28, "158k", "children reached", sun),
        *_stat(0.66, 0.32, 0.28, "+21\\%", "girls' attendance", green),
        *_stat(0.06, 0.62, 0.28, "96\\%", "wells still working", sun, 32),
        *_stat(0.36, 0.62, 0.28, "1,300", "local technicians", green, 32),
        *_stat(0.66, 0.62, 0.28, "6", "countries", sun, 32),
    ]))
    s.append(Slide(objects=[
        *_heading("How it works", sun, green),
        *_flow(["Listen", "Build", "Train", "Hand over"],
               [green, "#2D6A4F", "#40916C", sun], y=0.36, h=0.18, pt=16,
               arrow=green,
               notes=["The village chooses the site", "Well or tank in "
                      "six weeks", "Two technicians per school",
                      "Run by the community, checked for 10 years"]),
    ]))
    s.append(Slide(objects=[
        *_heading("Where each £1 goes", sun, green),
        *_bar_rows([("Building wells", 68, green),
                    ("Training", 14, "#40916C"),
                    ("Hygiene lessons", 9, earth),
                    ("Fundraising", 6, sun), ("Running costs", 3,
                                              "#B7B7A4")],
                   0.06, 0.32, 0.3, green, ink, step=0.11, label_w=0.22,
                   value_fmt="{}p"),
        _shape("rounded_rect", 0.74, 0.32, 0.2, 0.5, green),
        _t("91p", 0.74, 0.38, 0.2, 0.12, 36, bold=True, color=sun,
           align="center"),
        _t("of every £1 reaches a school", 0.76, 0.54, 0.16, 0.2, 13,
           color="#FFFFFF", align="center"),
    ]))
    gifts = [("£25", "Hygiene kit for a classroom"),
             ("£150", "Trains a local technician"),
             ("£2,500", "A rain tank for a whole school")]
    gc = []
    for i, (v, what) in enumerate(gifts):
        x = 0.06 + i * 0.305
        hot = i == 2
        gc += [_shape("rounded_rect", x, 0.3, 0.27, 0.52,
                      green if hot else light,
                      border="" if hot else "#D9D9D9"),
               _t(v, x, 0.38, 0.27, 0.14, 34, bold=True, align="center",
                  color=sun if hot else green),
               _t(what, x + 0.02, 0.58, 0.23, 0.14, 15, align="center",
                  color="#FFFFFF" if hot else ink)]
    s.append(Slide(objects=[*_heading("What your gift does", sun, green),
                            *gc]))
    s.append(Slide(objects=[
        _bg(sun),
        _t("Help us reach\\\\100 more schools", 0.04, 0.16, 0.92, 0.28, 34,
           bold=True, color=green, align="center"),
        _t("Target: £750,000 by June 2027", 0.08, 0.48, 0.84, 0.08, 20,
           color=ink, align="center"),
        _shape("rounded_rect", 0.25, 0.64, 0.5, 0.12, green),
        _label("Donate at clearsprings.example", 0.25, 0.64, 0.5, 0.12,
               15),
    ]))
    s.append(_closing("Thank you", "hello@clearsprings.example  ·  "
                      "registered charity", green, sub_colour=earth))
    return _deck("Clear Springs — 2027 appeal", "Clear Springs", s, green)


MORE = [
    ("Product launch", "A consumer gadget: features, audience, launch "
     "flow, price and targets", product_launch),
    ("Sales kick-off", "Last year, territories and quotas, growth bars, "
     "incentive tiers, first 90 days", sales_kickoff),
    ("New starter onboarding", "Welcome, values, first-week schedule, "
     "who's who, tools and a checklist", onboarding),
    ("Annual report", "Sober and light: the year in numbers, revenue, "
     "segments, financials and outlook", annual_report),
    ("Conference keynote (dark)", "Big statements, few words: a hook, "
     "one number, three rules and a quote", keynote),
    ("School lesson: the water cycle", "Objectives, four stages, the "
     "cycle with arrows, fun facts and a quiz", water_cycle),
    ("Project retrospective", "Timeline, numbers, went well / to "
     "improve / puzzles and an action table", retrospective),
    ("Lab group meeting", "Aims, method flow, the Michaelis–Menten "
     "model, a results table and next steps", lab_meeting),
    ("Event plan", "Venue, programme table, budget bars, road map and "
     "the organisers' checklist", event_plan),
    ("Non-profit fundraising", "Mission, impact numbers, how it works, "
     "where £1 goes and a call to action", fundraising),
]
