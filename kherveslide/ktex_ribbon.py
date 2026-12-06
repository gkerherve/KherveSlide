"""kTeX's element ribbons in kSlide: the Math, Science and Office tabs and
the element groups of Insert, built from kTeX's own ribbon model
(``ktex/ribbon.json``) — the same groups, labels, icons, tooltips and
drop-downs — plus inserting and editing the elements on a slide.

A command resolves to a kTeX element (most of them), to kSlide's own
action where kSlide already has one (Equation builder, Chemical reaction,
Chemical structure, Symbol, Flowchart, Drawing), or to nothing — a Word
feature with no place on a slide (page breaks, contents, citations,
theorems…) — and is left out; a group left empty is left out too.
"""
from __future__ import annotations

import re
from pathlib import Path

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMenu, QMessageBox

from . import ktex_elements as K

DEFAULT_WIDTH_CM = 12.0
# Groups of kTeX's tabs kSlide shows (the rest are Word-only: Pages,
# Contents, Links, Book; Numbers and Notation are inline maths).
SKIP_GROUPS = {"Pages", "Contents", "Links", "Book", "Numbers", "Notation"}
# Commands kSlide does its own way on Insert (Table, Picture, Drawing…).
_INSERT_OWN = {"table_menu", "figure", "callout", "ins_icon"}


def _clean(text: str) -> str:
    return (text or "").replace("&&", "\0").replace("&", "") \
        .replace("\0", "&").rstrip(".…").strip()


class KtexRibbon:
    """Builds kTeX's element actions for one SlideWindow."""

    def __init__(self, win):
        self.win = win
        self.data = K.ribbon()
        self.cmds = self.data["commands"]
        self.actions: dict[str, QAction] = {}

    # -- icons follow the light / dark theme
    def _icon(self, name, arg):
        win = self.win

        def factory():
            return K.qicon(name, arg, dark=bool(getattr(win, "_dark", False)))
        return factory

    def _own(self, cid: str):
        """kSlide's own action for a kTeX command, if it has one."""
        w = self.win
        own = {
            "equation_builder": getattr(w, "act_equation_builder", None),
            "chemistry": getattr(w, "act_chemistry", None),
            "chemfig": getattr(w, "act_chemfig", None),
            "flowchart": getattr(w, "act_flowchart", None),
        }
        if cid in own:
            return own[cid]
        if cid in ("symbol", "drawing"):
            key = f"_ktex_own_{cid}"
            a = getattr(w, key, None)
            if a is None:
                c = self.cmds.get(cid, {})
                a = QAction(_clean(c.get("text", cid.title())), w)
                fac = self._icon(c.get("icon", ""), c.get("iconArg"))
                ic = fac()
                if ic is not None:
                    a.setIcon(ic)
                    w._themed_icons.append((a, fac))
                a.triggered.connect(w._insert_symbol if cid == "symbol"
                                    else w._add_drawing)
                setattr(w, key, a)
            return a
        return None

    def action(self, cid: str) -> QAction | None:
        """The QAction for kTeX command *cid*, or None if kSlide has no
        use for it."""
        if cid in self.actions:
            return self.actions[cid]
        own = self._own(cid)
        if own is not None:
            return own
        c = self.cmds.get(cid)
        if c is None:
            return None
        w = self.win
        text = _clean(c.get("text", cid))
        menu = None
        if c.get("menu"):
            menu = self._menu(c["menu"])
            if menu is None:
                return None
        elif K.command_kind(cid) is None:
            return None
        fac = self._icon(c.get("icon", ""), c.get("iconArg"))
        icon = fac()
        if menu is not None:
            from .ribbon import menu_action
            a = menu_action(icon, text, menu, w) if icon is not None \
                else menu_action(K.qicon("element", "checklist"), text,
                                 menu, w)
        else:
            a = QAction(text, w)
            if icon is not None:
                a.setIcon(icon)
            a.triggered.connect(lambda _=False, i=cid: self.insert(i))
        if icon is not None:
            w._themed_icons.append((a, fac))
        tip = c.get("tooltip") or ""
        a.setToolTip(f"<b>{text}</b><br>{tip}" if tip else text)
        a.setStatusTip(tip or text)
        a.setObjectName(f"ktex_{cid}")
        self.actions[cid] = a
        return a

    def _menu(self, items) -> QMenu | None:
        m = QMenu(self.win)
        n = 0
        sep = False
        for it in items:
            if isinstance(it, str):
                sep = n > 0
                continue
            if it.get("items"):
                sub = self._menu(it["items"])
                if sub is None:
                    continue
                if sep:
                    m.addSeparator()
                    sep = False
                sub.setTitle(_clean(it.get("text", "")))
                ic = K.qicon(it.get("icon", ""), it.get("iconArg"),
                             dark=bool(getattr(self.win, "_dark", False)))
                if ic is not None:
                    sub.setIcon(ic)
                m.addMenu(sub)
                n += 1
                continue
            cid = it.get("command")
            if not cid:
                continue
            a = self.action(cid)
            if a is None:
                continue
            if sep:
                m.addSeparator()
                sep = False
            # The menu shows the item's own wording (kTeX's "Timeline"
            # inside Plan ▾), the action keeps its own.
            entry = m.addAction(a.icon(), _clean(it.get("text", a.text())))
            entry.setToolTip(a.toolTip())
            entry.setStatusTip(a.statusTip())
            entry.triggered.connect(a.trigger)
            n += 1
        return m if n else None

    # -- groups and tabs
    def group(self, spec: dict, skip=()):
        """(large actions, rows of actions) of kTeX group *spec*."""
        large = [a for a in (self.action(c) for c in spec.get("large") or []
                             if isinstance(c, str) and c not in skip) if a]
        rows = []
        for row in spec.get("rows") or []:
            r = [a for a in (self.action(c) for c in row
                             if isinstance(c, str) and c not in skip) if a]
            if r:
                rows.append(r)
        return large, rows

    def _spec(self, tab: str, label: str) -> dict:
        for t in self.data["tabs"]:
            if t["name"] == tab:
                for g in t["groups"]:
                    if g["label"] == label:
                        return g
        return {}

    def add_tab(self, rb, name: str):
        """kTeX's tab *name* (Math, Science, Office) on ribbon *rb*."""
        spec = next(t for t in self.data["tabs"] if t["name"] == name)
        tab = rb.add_tab(name)
        for g in spec["groups"]:
            if g["label"] in SKIP_GROUPS:
                continue
            large, rows = self.group(g)
            if not large and not rows:
                continue
            # A rows-only group of one row reads better as big buttons.
            if not large and len(rows) == 1 and len(rows[0]) <= 3:
                large, rows = rows[0], []
            tab.add_group(g["label"], large=large, rows=rows,
                          text=bool(g.get("text", True)))
        return tab

    def insert_groups(self, tab, own_illustrations=()):
        """kTeX's element groups on kSlide's Insert tab: its Tables &
        Boxes elements, Illustrations (kSlide's Shapes and Flowchart
        first) and Elements."""
        large, rows = self.group(self._spec("Insert", "Tables & Boxes"),
                                 _INSERT_OWN)
        if large or rows:
            tab.add_group("Boxes", large=large + [r[0] for r in rows
                                                  if len(r) == 1],
                          rows=[r for r in rows if len(r) > 1], text=True)
        large, rows = self.group(self._spec("Insert", "Illustrations"),
                                 _INSERT_OWN)
        tab.add_group("Illustrations", large=list(own_illustrations) + large,
                      rows=rows, text=True)
        large, rows = self.group(self._spec("Insert", "Elements"))
        if large or rows:
            tab.add_group("Elements", large=large, rows=rows, text=True)

    # -- inserting / editing on the slide
    def _width_cm(self) -> float:
        from .canvas import _ASPECT_RATIO, _BEAMER_H_CM
        d = self.win.deck
        if getattr(d, "page_w_cm", 0) and getattr(d, "page_h_cm", 0):
            return float(d.page_w_cm)
        return _BEAMER_H_CM.get(d.aspect, 9.0) * _ASPECT_RATIO.get(
            d.aspect, 16 / 9)

    def _themed(self, data: dict) -> dict:
        """A new element takes the presentation's main colour."""
        c = data.get("color")
        if isinstance(c, str) and re.fullmatch(r"[0-9A-Fa-f]{6}", c):
            try:
                data["color"] = self.win._theme_primary().lstrip("#").upper()
            except Exception:   # noqa: BLE001
                pass
        return data

    def insert(self, cid: str):
        got = K.initial_data(cid)
        if got is None:
            return
        kind, data = got
        slide_w = self._width_cm()
        self.edit(kind, self._themed(data),
                  min(DEFAULT_WIDTH_CM, slide_w * 0.8), item=None)

    def edit_item(self, item) -> bool:
        """Reopen the element a picture was compiled from. True if the
        picture is a kTeX element."""
        p = Path(item.obj.path or "")
        got = K.read_sidecar(p)
        if got is None:
            return False
        kind, data, width_cm = got
        self.edit(kind, data, width_cm, item=item)
        return True

    def edit(self, kind: str, data: dict, width_cm: float, item=None):
        from .element_editor import ElementDialog
        from .model import SlidePicture
        w = self.win

        def compile_fn(tex, out):
            ok, log = w._compile_figure_quiet(tex, Path(out))
            if ok:
                K.crop_pdf(Path(out))
            return ok, log
        dlg = ElementDialog(w, kind, data, width_cm, compile_fn=compile_fn)
        dlg.set_ok_text("OK" if item is not None else "Insert")
        if not dlg.exec():
            return
        data = dlg.data()
        if item is not None:
            pdf = Path(item.obj.path)
        else:
            d = w._figures_dir()
            n = 1
            while (d / f"{kind}_{n:03d}.pdf").exists():
                n += 1
            pdf = d / f"{kind}_{n:03d}.pdf"
        try:
            tex = K.figure_doc(kind, data, width_cm)
        except Exception as e:     # noqa: BLE001
            QMessageBox.warning(w, K.name(kind), f"kTeX could not draw it:"
                                f"\n\n{e}")
            return
        ok, log = w._compile_figure(tex, pdf)
        if not ok:
            QMessageBox.warning(w, K.name(kind),
                                "It could not be compiled:\n\n" + log[-1200:])
            return
        K.crop_pdf(pdf)
        K.write_sidecar(pdf, kind, data, width_cm)
        aspect = _pdf_aspect(pdf)
        slide_w = self._width_cm()
        from .canvas import _ASPECT_RATIO
        page_ratio = _ASPECT_RATIO.get(w.deck.aspect, 16 / 9)
        if getattr(w.deck, "page_w_cm", 0) and getattr(w.deck, "page_h_cm",
                                                       0):
            page_ratio = w.deck.page_w_cm / w.deck.page_h_cm
        if item is not None:
            o = item.obj
            # Keep where it is and how wide; the height follows the new
            # drawing.
            o.h = round(o.w * page_ratio / aspect, 4) if aspect else o.h
            item._pix_path = None
            w._reload_scene()
            w._touch_current()
            return
        pw = _pdf_width_cm(pdf) or width_cm
        ww = min(0.9, pw / slide_w)
        hh = ww * page_ratio / aspect if aspect else 0.4
        if hh > 0.8:                       # too tall: fit the slide
            ww, hh = ww * 0.8 / hh, 0.8
        obj = SlidePicture(path=str(pdf), x=round((1 - ww) / 2, 4),
                           y=round(max(0.05, (1 - hh) / 2), 4),
                           w=round(ww, 4), h=round(hh, 4),
                           keep_aspect=True, locked=False)
        w.slide.objects.append(obj)
        w._reload_scene()
        w._select_last()
        w._touch_current()


def _pdf_rect(pdf: Path):
    import pymupdf
    doc = pymupdf.open(str(pdf))
    try:
        return doc[0].rect if doc.page_count else None
    finally:
        doc.close()


def _pdf_aspect(pdf: Path) -> float:
    r = _pdf_rect(pdf)
    return (r.width / r.height) if r and r.height else 0.0


def _pdf_width_cm(pdf: Path) -> float:
    r = _pdf_rect(pdf)
    return r.width * 2.54 / 72 if r else 0.0
