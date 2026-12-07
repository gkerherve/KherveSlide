"""kTeX's elements in the example presentations.

The user asked for the examples to show off what the Office, Math and
Science tabs make. Each example gets one or two extra slides (before its
closing slide) holding a real kTeX element — a KPI board, a SWOT, an org
chart, a gauge, a function plot, a 3D molecule… — compiled to a PDF and
placed as a picture with its settings beside it, so double-clicking it
opens the element's editor exactly as one inserted from the ribbon.

Always import this through ``kherveslide.examples`` (circular imports).
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path

from .model import Deck, Slide, SlideShape, SlideText, theme_colours

# name → [(slide title, kind, data overrides)]
_PLAN: dict[str, list[tuple[str, str, dict]]] = {
    "Startup pitch": [
        ("Traction at a glance", "kpi", {"rows": [
            ["Monthly revenue", "$84k", "+18% MoM"],
            ["Paying teams", "312", "+41 this month"],
            ["Net retention", "128%", "+6 pts"],
            ["CAC payback", "5 months", "-2 months"]]}),
        ("Where we stand", "swot", {"items": [
            "Product loved by early users\nFast shipping team",
            "Small sales team\nOne big customer = 20% of revenue",
            "Mid-market expansion\nEU launch",
            "Incumbents copying features\nLonger enterprise sales cycles"]})],
    "Company overview": [
        ("Leadership team", "orgchart", {"rows": [
            ["Alex Rivera", "Chief Executive", ""],
            ["Mina Patel", "Chief Operating Officer", "Alex Rivera"],
            ["Tom Becker", "Chief Technology Officer", "Alex Rivera"],
            ["Sara Lind", "Chief Financial Officer", "Alex Rivera"],
            ["Joe Kim", "Head of Operations", "Mina Patel"],
            ["Ines Duarte", "Head of Engineering", "Tom Becker"]]})],
    "Marketing plan": [
        ("Campaign mix", "chart", {"type": "pie", "title": "Budget share",
                                   "labels": ["Social", "Search", "Events",
                                              "Content", "PR"],
                                   "series": [{"name": "Budget",
                                               "values": [32, 25, 18, 15,
                                                          10]}]}),
        ("Launch roadmap", "steps", {"steps": [
            {"title": "Research", "text": "Know the audience"},
            {"title": "Message", "text": "One clear promise"},
            {"title": "Launch", "text": "All channels at once"},
            {"title": "Measure", "text": "Weekly dashboard"}]})],
    "Thesis defence": [
        ("Thesis map", "mindmap", {"text":
            "Thesis\n- Question\n-- Gap\n-- Hypothesis\n- Methods\n"
            "-- Synthesis\n-- Spectroscopy\n- Results\n-- Chapter 3\n"
            "-- Chapter 4\n- Outlook\n-- Papers\n-- Next steps"}),
        ("Progress over four years", "progress", {})],
    "Training workshop": [
        ("Before you leave today", "checklist", {"title": "Workshop goals",
            "items": [{"text": "Set up the tools", "done": True},
                      {"text": "Complete the guided exercise", "done": True},
                      {"text": "Try the challenge", "done": False},
                      {"text": "Fill in the feedback form", "done": False}]}),
        ("How did we do?", "rating", {"items": [
            {"label": "Content", "value": 4.5},
            {"label": "Pace", "value": 4},
            {"label": "Hands-on time", "value": 4.5},
            {"label": "Venue", "value": 3.5}]})],
    "Quarterly business review (dark)": [
        ("Cash bridge for the quarter", "waterfall", {}),
        ("Health check", "gauge", {"items": [
            {"label": "Pipeline cover", "value": 82},
            {"label": "Quota attained", "value": 94},
            {"label": "Budget used", "value": 71}]})],
    "Product launch": [
        ("How we compare", "compare", {"title": "Us vs the market",
            "options": "Ours, Rival A, Rival B", "rows": [
                ["Price per seat", "$12", "$18", "$15"],
                ["Offline mode", "yes", "no", "yes"],
                ["Real-time sync", "yes", "yes", "no"],
                ["Open API", "yes", "no", "no"]]})],
    "Sales kick-off": [
        ("Last year in numbers", "infographic", {
            "title": "A record year", "rows": [
                ["users", "2,400", "new customers"],
                ["star", "96 %", "renewals"],
                ["globe", "18", "countries"]]}),
        ("Targets by region", "chart", {"type": "bar", "title": "",
            "labels": ["North", "South", "East", "West"],
            "series": [{"name": "Last year", "values": [4.1, 3.2, 2.8, 3.6]},
                       {"name": "Target", "values": [4.8, 3.9, 3.4, 4.2]}]})],
    "New starter onboarding": [
        ("Your first week", "checklist", {"title": "Week one",
            "items": [{"text": "Laptop and accounts", "done": True},
                      {"text": "Meet your buddy", "done": True},
                      {"text": "Read the handbook", "done": False},
                      {"text": "First team stand-up", "done": False},
                      {"text": "Book your 30-day review", "done": False}]}),
        ("Who's who", "orgchart", {})],
    "Annual report": [
        ("The year in figures", "kpi", {}),
        ("Revenue by quarter", "chart", {"type": "line", "title": "",
            "labels": ["Q1", "Q2", "Q3", "Q4"],
            "series": [{"name": "2025", "values": [102, 110, 118, 121]},
                       {"name": "2026", "values": [115, 124, 131, 140]}]})],
    "Conference keynote (dark)": [
        ("Three ideas meet", "venn", {"sets": "Design, Data, People",
            "regions": "A: Craft\nB: Insight\nC: Empathy\nAB: Evidence\n"
                       "AC: Usability\nBC: Trust\nABC: Great products"})],
    "School lesson: the water cycle": [
        ("The cycle, step by step", "steps", {"steps": [
            {"title": "Evaporation", "text": "Sun heats the sea"},
            {"title": "Condensation", "text": "Vapour forms clouds"},
            {"title": "Precipitation", "text": "Rain and snow fall"},
            {"title": "Collection", "text": "Rivers return it"}]}),
        ("A water molecule", "molecule3d", {"name": "Water",
            "xyz": "O 0 0 0\nH 0.96 0 0\nH -0.24 0.93 0"})],
    "Project retrospective": [
        ("What went well — and not", "swot", {"titles": [
            "Went well", "Didn't go well", "Try next time", "Watch out"],
            "items": ["Daily stand-ups\nClear owner per task",
                      "Late scope changes\nTesting squeezed",
                      "Freeze scope two weeks out\nPair on reviews",
                      "Holiday cover\nSupplier delays"]})],
    "Lab group meeting": [
        ("Who is doing what", "progress", {"items": [
            {"label": "Sample prep (Ana)", "value": 90},
            {"label": "XPS runs (Ben)", "value": 60},
            {"label": "DFT (Chen)", "value": 35},
            {"label": "Paper draft (Dee)", "value": 10}]}),
        ("Lab safety", "risk", {})],
    "Event plan": [
        ("Run of the day", "steps", {"layout": "vertical", "steps": [
            {"title": "09:00 Doors", "text": "Registration and coffee"},
            {"title": "10:00 Keynote", "text": "Main hall"},
            {"title": "13:00 Workshops", "text": "Three rooms"},
            {"title": "17:00 Reception", "text": "Terrace"}]}),
        ("Budget", "waterfall", {"start": "Budget: 60", "end": "Left over",
            "rows": [["Venue", "-22"], ["Catering", "-14"],
                     ["Sponsors", "18"], ["Speakers", "-9"],
                     ["Tickets", "25"]]})],
    "Non-profit fundraising": [
        ("Your gift at work", "infographic", {"title": "Last year",
            "rows": [["users", "12,000", "people helped"],
                     ["book", "3,400", "school kits"],
                     ["globe", "9", "countries"]]}),
        ("Towards our goal", "gauge", {"style": "ring", "items": [
            {"label": "Raised so far", "value": 68}]})],
    "Research talk": [
        ("A spectrum", "plot", {}),
        ("Sample statistics", "stats", {})],
    "Lecture": [
        ("The unit circle", "unitcircle", {}),
        ("Two functions", "function", {})],
    "Project update": [
        ("Status", "gauge", {}),
        ("Risks", "risk", {"risks": "Supplier delay: 3, 4\n"
                           "Key person leaves: 2, 4\nScope creep: 4, 3\n"
                           "Budget overrun: 2, 3"})],
    "Maths seminar": [
        ("Solution set", "numberline", {}),
        ("A triangle", "geometry", {})],
    "Diagrams & workflows": [
        ("Mind map", "mindmap", {}),
        ("A decision tree", "tree", {})],
    "Lightning talk (dark)": [
        ("One number", "kpi", {"rows": [["Time saved", "6 h", "per week"],
                                         ["Errors", "-80%", "vs manual"]]})],
    "Project kick-off": [
        ("The plan", "steps", {}),
        ("Who does what", "orgchart", {})],
    "Materials science talk": [
        ("The crystal", "crystal", {}),
        ("Ethanol in 3D", "molecule3d", {})],
    "The Kherve tools": [
        ("The suite at a glance", "mindmap", {"text":
            "Kherve tools\n- Write\n-- kTeX\n-- kSlide\n- Analyse\n"
            "-- KherveFitting\n-- KherveSheet\n- Build\n-- KherveCAD\n"
            "-- KherveHouse"})],
    "XPS fitting tutorial": [
        ("A Ti 2p spectrum", "plot", {})],
    "Molecule to model": [
        ("Rock salt", "crystal", {}),
        ("Ethanol", "molecule3d", {"style": "spacefill"})],
}


def _main_colour(deck: Deck) -> str:
    fills = Counter(o.fill.upper() for s in deck.slides for o in s.objects
                    if isinstance(o, SlideShape) and o.fill
                    and o.fill.upper() not in ("#FFFFFF", "#000000"))
    return fills.most_common(1)[0][0] if fills else "#1F6FB5"


def _dark(deck: Deck, name: str) -> bool:
    if "(dark)" in name.lower():
        return True
    bg = theme_colours(deck)["bg"].lstrip("#")
    r, g, b = (int(bg[i:i + 2], 16) for i in (0, 2, 4))
    return r * .3 + g * .59 + b * .11 < 110


def add_elements(name: str, deck: Deck, assets: Path) -> Deck:
    """Put *name*'s element slides before its closing slide."""
    from .examples_science import _element
    plan = _PLAN.get(name)
    if not plan or not deck.slides:
        return deck
    colour = _main_colour(deck)
    dark = _dark(deck, name)
    ink = "#FFFFFF" if dark else "#262626"
    at = max(1, len(deck.slides) - 1)
    for title, kind, over in plan:
        from . import ktex_elements as K
        try:
            from PySide6.QtGui import QGuiApplication
            QGuiApplication.instance() or QGuiApplication([])
            data = dict(K.defaults(kind))
        except Exception:
            data = {}
        data.update(over)
        if "color" in data and kind != "rating":
            data["color"] = colour.lstrip("#")
        objs = _element(assets, kind, data, 16.0, 0.0, 0.0, 0.84)
        if not objs:
            continue
        pic = objs[0]
        top, room = 0.2, 0.74
        if pic.h > room:                       # too tall: scale down
            pic.w *= room / pic.h
            pic.h = room
        pic.x = (1 - pic.w) / 2
        pic.y = top + (room - pic.h) / 2
        card = SlideShape(shape="rect", corner="rounded", x=pic.x - 0.025,
                          y=pic.y - 0.03, w=pic.w + 0.05, h=pic.h + 0.06,
                          fill="#FFFFFF", border_color="#D9D9D9" if not dark
                          else colour, border_width=0.75)
        head = SlideText(text=title, x=0.06, y=0.05, w=0.88, h=0.1,
                         font_pt=28, bold=True, color=ink)
        rule = SlideShape(shape="rect", x=0.06, y=0.15, w=0.08, h=0.008,
                          fill=colour, border_color="")
        for o in (head, card, pic):
            o.locked = False
        deck.slides.insert(at, Slide(objects=[head, rule, card, pic],
                                     layout="Title Only",
                                     notes=f"Made with kTeX's {kind} "
                                           "element: double-click it to "
                                           "edit its settings."))
        at += 1
    return deck
