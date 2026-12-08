"""Templates and example presentations built on real slide masters.

Each design is a PowerPoint-style template: its furniture (bands, bars,
corner shapes, rules) lives on the presentation's master, drawn behind
every slide, and its Title and Section divider layouts have their own
layout masters (a full colour background, the main master hidden), as
PowerPoint's Slide Master view holds them. The slides themselves only
carry their words.

Qt-free.
"""
from __future__ import annotations

from pathlib import Path

from .model import Deck, LayoutMaster, Slide, SlideShape, SlideText


def _shape(kind, x, y, w, h, fill, opacity=1.0):
    return SlideShape(shape=kind, x=x, y=y, w=w, h=h, fill=fill,
                      border_color="", border_width=0.0, opacity=opacity)


def _text(text, x, y, w, h, pt, *, bold=False, color="", align="left",
          role="", valign="top"):
    return SlideText(x=x, y=y, w=w, h=h, text=text, font_pt=pt, bold=bold,
                     color=color, align=align, role=role, valign=valign)


# (name, main colour, accent, deco, dark)
DESIGNS = [
    ("Corporate Blue", "#1F4E79", "#2E75B6", "top_bar", False),
    ("Academic Crimson", "#8B1A2B", "#C0504D", "side_band", False),
    ("Modern Teal", "#0F6E6E", "#2BA6A6", "bottom_wave", False),
    ("Coral Studio", "#D9534F", "#F0AD4E", "corner", False),
    ("Minimal Grey", "#404040", "#7F7F7F", "frame", False),
    ("Night Indigo", "#3B3F8F", "#7C83FD", "glow", True),
    ("Forest Green", "#2E6B30", "#70AD47", "side_band", False),
    ("Royal Purple", "#5B2C83", "#9B59B6", "top_bar", False),
]


def _master_objects(deco, colour, accent, dark):
    """The furniture behind every content slide."""
    if deco == "top_bar":
        return [_shape("rect", 0, 0, 1, 0.035, colour),
                _shape("rect", 0, 0.035, 1, 0.008, accent),
                _shape("rect", 0.06, 0.93, 0.88, 0.003, "#BFBFBF")]
    if deco == "side_band":
        return [_shape("rect", 0, 0, 0.025, 1, colour),
                _shape("rect", 0.025, 0, 0.006, 1, accent)]
    if deco == "bottom_wave":
        return [_shape("rect", 0, 0.94, 1, 0.06, colour),
                _shape("ellipse", 0.7, 0.9, 0.4, 0.2, accent, 0.6)]
    if deco == "corner":
        return [_shape("right_triangle", 0.88, 0, 0.12, 0.2, accent, 0.8),
                _shape("circle", 0.93, -0.06, 0.12, 0.2133, colour, 0.9)]
    if deco == "frame":
        return [_shape("rect", 0.03, 0.05, 0.94, 0.003, colour),
                _shape("rect", 0.03, 0.95, 0.94, 0.003, colour)]
    # glow (dark)
    return [_shape("circle", -0.1, 0.7, 0.3, 0.5333, accent, 0.25),
            _shape("rect", 0.06, 0.2, 0.08, 0.008, accent)]


def _title_master(deco, colour, accent, dark):
    bg = "#14152B" if dark else colour
    objs = [_shape("circle", 0.62, -0.2, 0.55, 0.98, accent, 0.35),
            _shape("rect", 0.08, 0.62, 0.12, 0.01, accent if not dark
                   else "#FFFFFF")]
    return Slide(bg=bg, hide_master=True, objects=objs)


def _section_master(deco, colour, accent, dark):
    bg = "#1E2045" if dark else accent
    return Slide(bg=bg, hide_master=True, objects=[
        _shape("rect", 0, 0.88, 1, 0.12, colour, 0.6)])


def _slide_title(text, ink):
    return _text(text, 0.06, 0.07, 0.86, 0.12, 28, bold=True, color=ink,
                 role="title", valign="middle")


def _bullets(lines, ink, x=0.06, y=0.25, w=0.86, h=0.62, pt=20):
    body = "\\begin{itemize}\n" + "\n".join(
        f"  \\item {l}" for l in lines) + "\n\\end{itemize}"
    return _text(body, x, y, w, h, pt, color=ink)


class _Builder:
    """Slides in one design: title, section, bullets, two columns,
    big statement, closing."""

    def __init__(self, design):
        self.name, self.colour, self.accent, self.deco, self.dark = design
        self.ink = "#F2F2F2" if self.dark else "#1A1A1A"
        self.soft = "#C8C8C8" if self.dark else "#595959"

    def title(self, title, subtitle, author=""):
        objs = [_text(title, 0.08, 0.3, 0.7, 0.3, 40, bold=True,
                      color="#FFFFFF", role="title", valign="middle"),
                _text(subtitle, 0.08, 0.66, 0.7, 0.1, 20, color="#FFFFFF",
                      role="subtitle")]
        if author:
            objs.append(_text(author, 0.08, 0.8, 0.7, 0.07, 14,
                              color="#FFFFFF"))
        return Slide(layout="Title", objects=objs)

    def section(self, number, title):
        return Slide(layout="Section divider", objects=[
            _text(number, 0.08, 0.22, 0.3, 0.2, 60, bold=True, valign="middle",
                  color="#FFFFFF"),
            _text(title, 0.08, 0.46, 0.84, 0.16, 36, bold=True,
                  color="#FFFFFF", role="title", valign="middle")])

    def bullets(self, title, lines):
        return Slide(layout="Title + content", objects=[
            _slide_title(title, self.ink), _bullets(lines, self.ink)])

    def columns(self, title, left_head, left, right_head, right):
        o = [_slide_title(title, self.ink)]
        for x, head, lines in ((0.06, left_head, left),
                               (0.52, right_head, right)):
            o += [_shape("rounded_rect", x, 0.25, 0.42, 0.64,
                         "#26284F" if self.dark else "#F2F2F2"),
                  _shape("rect", x, 0.25, 0.42, 0.012, self.accent),
                  _text(head, x + 0.02, 0.29, 0.38, 0.08, 18, bold=True,
                        color=self.accent if self.dark else self.colour),
                  _bullets(lines, self.ink, x + 0.01, 0.38, 0.4, 0.48, 16)]
        return Slide(layout="Two columns", objects=o)

    def statement(self, title, big, caption):
        return Slide(layout="Title only", objects=[
            _slide_title(title, self.ink),
            _text(big, 0.06, 0.32, 0.88, 0.26, 66, bold=True,
                  color=self.accent if self.dark else self.colour,
                  align="center", valign="middle"),
            _text(caption, 0.12, 0.62, 0.76, 0.12, 20, color=self.soft,
                  align="center")])

    def closing(self, title, line):
        return Slide(layout="Title", objects=[
            _text(title, 0.08, 0.34, 0.7, 0.22, 44, bold=True,
                  color="#FFFFFF", role="title", valign="middle"),
            _text(line, 0.08, 0.66, 0.7, 0.08, 18, color="#FFFFFF")])

    def deck(self, title, author, slides, template=""):
        d = Deck(title=title, author=author, aspect="169", slides=slides,
                 theme="Dark" if self.dark else "Light", nav_symbols=False,
                 page_number="number", template=template)
        d.master.objects = _master_objects(self.deco, self.colour,
                                           self.accent, self.dark)
        d.layout_masters = [
            LayoutMaster(name="Title", slide=_title_master(
                self.deco, self.colour, self.accent, self.dark)),
            LayoutMaster(name="Section divider", slide=_section_master(
                self.deco, self.colour, self.accent, self.dark))]
        return d


def design(name):
    for d in DESIGNS:
        if d[0] == name:
            return _Builder(d)
    raise KeyError(name)


# ------------------------------------------------------------ templates
def template_deck(name: str) -> Deck:
    """A starter presentation in the design *name*: one slide of each
    layout, ready to fill in."""
    b = design(name)
    return b.deck("Presentation title", "Author", [
        b.title("Presentation Title", "Subtitle", "Author · Date"),
        b.bullets("Agenda", ["First point", "Second point", "Third point"]),
        b.section("01", "Section title"),
        b.bullets("Slide title", ["Your text here", "A second point",
                                  "A third point"]),
        b.columns("Comparison", "Option A", ["Point", "Point"],
                  "Option B", ["Point", "Point"]),
        b.statement("Key number", "42\\%", "What the number means"),
        b.closing("Thank you", "Questions?"),
    ], template=f"{name} (master)")


def template_names() -> list[str]:
    return [f"{d[0]} (master)" for d in DESIGNS]


# ------------------------------------------------------------- examples
def strategy(_assets: Path) -> Deck:
    b = design("Corporate Blue")
    return b.deck("Strategy 2027", "Leadership team", [
        b.title("Strategy 2027", "Where we play and how we win",
                "Leadership offsite"),
        b.bullets("Agenda", ["Where we are", "Where we are going",
                             "Three bets", "What it takes"]),
        b.section("01", "Where we are"),
        b.statement("Growth this year", "+18\\%",
                    "Revenue growth, ahead of a market growing 6\\%"),
        b.columns("Strengths and gaps", "Strengths",
                  ["Loyal customers", "Strong brand", "Healthy margins"],
                  "Gaps", ["Slow releases", "Few partners abroad"]),
        b.section("02", "Three bets"),
        b.bullets("Our three bets", ["Double down on the core product",
                                     "Open two new regions",
                                     "Build a partner network"]),
        b.closing("Let's build it", "Questions and discussion"),
    ])


def seminar(_assets: Path) -> Deck:
    b = design("Academic Crimson")
    return b.deck("Thin films that clean themselves", "Research group", [
        b.title("Thin films that clean themselves",
                "Photocatalytic TiO$_2$ coatings", "Department seminar"),
        b.bullets("Outline", ["Motivation", "Method", "Results",
                              "Outlook"]),
        b.section("1", "Motivation"),
        b.bullets("Why self-cleaning surfaces?",
                  ["Glass and facades get dirty fast",
                   "Cleaning costs water, energy and money",
                   "TiO$_2$ breaks down dirt under UV light"]),
        b.section("2", "Results"),
        b.statement("Dirt removed in 4 h of sunlight", "93\\%",
                    "Anatase film, 120 nm, annealed at 450\\,°C"),
        b.columns("Anatase or rutile?", "Anatase",
                  ["Band gap 3.2 eV", "More active"],
                  "Rutile", ["Band gap 3.0 eV", "More stable"]),
        b.closing("Thank you", "Questions welcome"),
    ])


def lecture(_assets: Path) -> Deck:
    b = design("Modern Teal")
    return b.deck("Introduction to statistics", "Lecture 3", [
        b.title("Introduction to statistics", "Lecture 3: the normal "
                "distribution", "First year"),
        b.bullets("Today you will learn", ["What a distribution is",
                                           "The bell curve",
                                           "The 68–95–99.7 rule"]),
        b.section("1", "Distributions"),
        b.bullets("The normal distribution",
                  ["Symmetric about its mean $\\mu$",
                   "Spread set by $\\sigma$",
                   "$f(x)=\\frac{1}{\\sigma\\sqrt{2\\pi}}"
                   "e^{-(x-\\mu)^2/2\\sigma^2}$"]),
        b.statement("Within one $\\sigma$ of the mean", "68\\%",
                    "of the values of a normal distribution"),
        b.closing("Next week", "Sampling and the central limit theorem"),
    ])


def roadmap(_assets: Path) -> Deck:
    b = design("Coral Studio")
    return b.deck("Product roadmap", "Product team", [
        b.title("Product roadmap", "The next twelve months", "Product team"),
        b.columns("Now and next", "Now (Q1–Q2)",
                  ["Faster start-up", "Dark mode", "Shared folders"],
                  "Next (Q3–Q4)", ["Offline mode", "Public API",
                                   "Team admin"]),
        b.section("Q1", "Faster start-up"),
        b.statement("Start-up time", "0.8 s", "down from 3.1 s"),
        b.bullets("What we will not do", ["A second app for tablets",
                                          "Custom themes per user"]),
        b.closing("Thanks!", "Feedback to the product team"),
    ])


def team_update(_assets: Path) -> Deck:
    b = design("Minimal Grey")
    return b.deck("Team update", "Engineering", [
        b.title("Team update", "Week 14", "Engineering"),
        b.bullets("Done this week", ["Release 4.2 shipped",
                                     "Login bug fixed",
                                     "Two new starters onboarded"]),
        b.columns("Next week", "Build", ["Search filters", "Export"],
                  "Fix", ["Slow reports", "Flaky tests"]),
        b.statement("Open bugs", "12", "down from 31 a month ago"),
        b.closing("That's all", "Questions in the team channel"),
    ])


def keynote(_assets: Path) -> Deck:
    b = design("Night Indigo")
    return b.deck("The quiet future", "Keynote", [
        b.title("The quiet future", "Why calm technology wins",
                "Opening keynote"),
        b.statement("Notifications a day", "146",
                    "the average phone, and most of them unwanted"),
        b.section("1", "Less, but better"),
        b.bullets("Three rules", ["Interrupt only when it matters",
                                  "Show, don't shout",
                                  "Let people finish"]),
        b.closing("Make it quiet", "Thank you"),
    ])


EXAMPLES = [
    ("Strategy offsite (master)", "Corporate Blue master: title and "
     "section layouts, strengths and gaps, three bets", strategy),
    ("Research seminar (master)", "Academic Crimson master: outline, "
     "results, a big number and a comparison", seminar),
    ("Statistics lecture (master)", "Modern Teal master: objectives, "
     "formulas and the 68% rule", lecture),
    ("Product roadmap (master)", "Coral Studio master: now and next, "
     "a headline number, what we won't do", roadmap),
    ("Team update (master)", "Minimal Grey master: done, next, open bugs",
     team_update),
    ("Keynote (dark, master)", "Night Indigo master: big statements on a "
     "dark design", keynote),
]
