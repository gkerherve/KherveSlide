"""The long hover help of every ribbon button, as kTeX's.

Each button's tooltip is rich text: a bold title (and its shortcut), a few
plain sentences on what it does and how to use it, then what it becomes
in the beamer LaTeX / PDF. The texts live in ``ribbon_tips_data.py``
(``TIPS``), keyed by the button's label and its place in the ribbon
("Paste|Home ▸ Clipboard"); items of a button's drop-down menu are keyed
by "Item|Tab ▸ Group ▸ Button".
"""
from __future__ import annotations

from html import escape

from .ribbon_tips_data import TIPS


def tip_html(tip: dict, shortcut: str = "") -> str:
    """The rich tooltip for one entry of TIPS."""
    title = escape(tip.get("title", ""))
    if shortcut:
        title += f" <span style='color:#777777'>({escape(shortcut)})</span>"
    html = (f"<div style='max-width:360px'><b style='font-size:105%'>"
            f"{title}</b><p style='margin-top:4px'>"
            f"{escape(tip.get('what', ''))}</p>")
    latex = tip.get("latex", "")
    if latex:
        html += (f"<p style='color:#555555; margin-top:2px'><i>In the "
                 f"PDF:</i> {escape(latex)}</p>")
    return html + "</div>"


def key_of(tool: dict) -> str:
    return f"{tool['label']}|{tool['where']}"


def apply(ribbon) -> int:
    """Give every ribbon button (and drop-down item) its long help. Returns
    how many got one."""
    from .corner import ribbon_tools
    n = 0
    for t in ribbon_tools(ribbon, contextual_too=True):
        tip = TIPS.get(key_of(t))
        if not tip:
            continue
        a = t.get("action")
        if a is not None:                       # a drop-down menu item
            a.setToolTip(tip_html(tip, a.shortcut().toString()))
            for w in a.associatedObjects():
                if hasattr(w, "setToolTipsVisible"):
                    w.setToolTipsVisible(True)
        else:
            b = t["button"]
            da = b.defaultAction()
            if da is not None:      # Qt copies the action's tip on change
                if "How to use" in (da.toolTip() or ""):
                    continue        # already has kSlide's step-by-step help
                da.setToolTip(tip_html(tip, da.shortcut().toString()))
            else:
                b.setToolTip(tip_html(tip))
        n += 1
    return n
