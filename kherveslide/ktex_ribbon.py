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

    def insert_groups(self, tab, own_illustrations=(), own_boxes=()):
        """kTeX's element groups on kSlide's Insert tab: its Tables &
        Boxes elements, Illustrations (kSlide's Shapes and Flowchart
        first) and Elements."""
        large, rows = self.group(self._spec("Insert", "Tables & Boxes"),
                                 _INSERT_OWN)
        if large or rows:
            tab.add_group("Boxes", large=list(own_boxes) + large
                          + [r[0] for r in rows if len(r) == 1],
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
        self.commit(kind, dlg.data(), width_cm, item)

    def commit(self, kind: str, data: dict, width_cm: float, item=None):
        """Compile the element and put it on the slide (*item*: the picture
        it replaces, kept where it is and as wide). Goes through
        _touch_current, so it is undoable."""
        from .model import SlidePicture
        w = self.win
        # Always a new file: undo brings the old path — and with it the
        # old drawing — back.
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
            return False
        ok, log = w._compile_figure(tex, pdf)
        if not ok:
            QMessageBox.warning(w, K.name(kind),
                                "It could not be compiled:\n\n" + log[-1200:])
            return False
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
            o.path = str(pdf)
            # Keep where it is and how wide; the height follows the new
            # drawing — shrunk to stay on the slide.
            if aspect:
                h = o.w * page_ratio / aspect
                room = max(0.1, 1.0 - o.y)
                if h > room:
                    h = room
                    o.w = round(h * aspect / page_ratio, 4)
                o.h = round(h, 4)
            item._pix_path = None
            w._reload_scene()
            self._reselect(o)
            w._touch_current()
            return True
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
        return True

    def _reselect(self, obj):
        for it in getattr(self.win, "_items", []):
            if getattr(it, "obj", None) is obj:
                self.win.scene.clearSelection()
                it.setSelected(True)
                return it
        return None


class ElementTab:
    """The selected element's own tab, as kTeX shows it: Edit…, its
    options (kTeX's, doing what kTeX's do), Colour, Arrange, Delete /
    Close. One tab, rebuilt for each kind and named as kTeX names it."""

    # kTeX buttons kSlide does its own way.
    _EDIT = {"w_edit", "tl_add", "nb_add"}
    _SKIP = {"block_up", "block_down", "geo_points", "nb_templates"}

    def __init__(self, kr: KtexRibbon, rb):
        self.kr = kr
        self.rb = rb
        self.tab = rb.add_contextual_tab("Element", "element")
        self.kind = None
        self.item = None
        self._checks: list[tuple[QAction, dict]] = []
        self._ctx = {t["context"]: t for t in kr.data.get("context", [])}
        self.opts = kr.data.get("options", {})

    # -- what is selected
    def element_of(self, item):
        p = getattr(getattr(item, "obj", None), "path", "") or ""
        return K.read_sidecar(Path(p)) if p else None

    def show(self, item) -> bool:
        """Show *item*'s tab if it is an element; True if it is."""
        got = self.element_of(item)
        if got is None or got[0] not in self._ctx:
            self.item = None
            return False
        kind, data, _w = got
        self.item = item
        if kind != self.kind:
            self._build(kind)
        self._sync(data)
        return True

    # -- building
    def _build(self, kind: str):
        spec = self._ctx[kind]
        self.tab.clear()
        self._checks = []
        self.kind = kind
        idx = self.rb.indexOf(self.tab)
        self.rb.setTabText(idx, spec["name"])
        arrange_done = False
        title_done = not self._has_title(kind)
        for g in spec["groups"]:
            ids = list(g.get("large") or []) + [
                c for r in g.get("rows") or [] for c in r]
            if "block_up" in ids or "block_down" in ids:
                if not arrange_done:
                    self._arrange_group()
                    arrange_done = True
                continue
            large = [a for a in (self._act(c) for c in g.get("large") or [])
                     if a]
            rows = []
            for r in g.get("rows") or []:
                acts = [a for a in (self._act(c) for c in r) if a]
                if acts:
                    rows.append(acts)
            if not large and not rows:
                continue
            self.tab.add_group(g["label"], large=large, rows=rows,
                               text=bool(g.get("text", True)))
            if not title_done:
                # PowerPoint's Chart Title, right after the data: the
                # title is drawn in the compiled picture, so it cannot be
                # clicked into on the slide.
                self._title_group(kind)
                title_done = True
        if not title_done:
            self._title_group(kind)
        if not arrange_done:
            self._arrange_group()

    @staticmethod
    def _has_title(kind: str) -> bool:
        f = K.schema().get(kind, {}).get("fields", {}).get("title", {})
        return f.get("type") == "string"

    def _title_group(self, kind: str):
        from . import icons
        text = "Chart Title…" if kind == "chart" else "Title…"
        a = QAction(icons.frame_title(), text, self.tab)
        a.setObjectName("ktex_title")
        a.setToolTip(f"<b>{text}</b><br>Type the title shown on it "
                     "(leave it empty for none)")
        a.triggered.connect(self._ask_title)
        self.tab.add_group("Title", large=[a])

    def _ask_title(self):
        from PySide6.QtWidgets import QInputDialog
        if self.item is None:
            return
        got = self.element_of(self.item)
        if got is None:
            return
        _kind, data, _w = got
        text, ok = QInputDialog.getText(
            self.kr.win, "Chart Title" if self.kind == "chart" else "Title",
            "Title:", text=str(data.get("title", "") or ""))
        if ok and text != data.get("title", ""):
            self._apply({"op": "set", "field": "title", "value": text})

    def _arrange_group(self):
        from . import icons
        w = self.kr.win
        up = QAction(icons.to_front(), "Bring Forward", self.tab)
        up.triggered.connect(lambda: w._zorder("raise"))
        down = QAction(icons.to_back(), "Send Backward", self.tab)
        down.triggered.connect(lambda: w._zorder("lower"))
        self.tab.add_group("Arrange", large=[up, down])

    def _icon_of(self, c: dict):
        return K.qicon(c.get("icon", ""), c.get("iconArg"),
                       dark=bool(getattr(self.kr.win, "_dark", False)))

    def _new(self, cid: str, text: str | None = None):
        c = self.kr.cmds.get(cid, {})
        a = QAction(_clean(text or c.get("text", cid)), self.tab)
        ic = self._icon_of(c)
        if ic is not None:
            a.setIcon(ic)
        tip = c.get("tooltip")
        if tip:
            a.setToolTip(f"<b>{a.text()}</b><br>{tip}")
            a.setStatusTip(tip)
        a.setObjectName(f"ktex_{cid}")
        return a

    def _act(self, cid: str):
        if not isinstance(cid, str) or cid in self._SKIP:
            return None
        w = self.kr.win
        c = self.kr.cmds.get(cid, {})
        if cid in self._EDIT:
            a = self._new(cid)
            a.triggered.connect(self._edit)
            return a
        if cid == "w_delete":
            a = self._new(cid)
            a.triggered.connect(w._delete_selected)
            return a
        if cid == "w_close":
            a = self._new(cid)
            a.triggered.connect(w.scene.clearSelection)
            return a
        if cid == "w_color":
            return self._colour_action(c)
        op = self._op(cid)
        if op is not None:
            a = self._new(cid)
            a.setCheckable(op["op"] in ("set", "toggle", "list"))
            a.triggered.connect(lambda _=False, o=op: self._apply(o))
            self._checks.append((a, op))
            return a
        if c.get("menu"):
            m = self._menu(c["menu"])
            if m is None:
                return None
            from .ribbon import menu_action
            a = menu_action(self._icon_of(c) or K.qicon("element", "edit"),
                            _clean(c.get("text", cid)), m, self.tab)
            return a
        return None

    def _op(self, cid: str):
        if cid in self.opts:
            return self.opts[cid]
        if cid in ("ck_tick_all", "ck_untick_all"):
            return {"kind": "checklist", "op": "each", "field": "items",
                    "sub": "done", "value": cid == "ck_tick_all"}
        if cid == "nb_signature":
            return {"kind": "notebook", "op": "toggle", "field": "signature",
                    "default": False}
        if cid == "nb_witness":
            return {"kind": "notebook", "op": "toggle", "field": "witness",
                    "default": False}
        return None

    def _menu(self, items) -> QMenu | None:
        m = QMenu(self.tab)
        n = 0
        for it in items:
            if isinstance(it, str):
                if n:
                    m.addSeparator()
                continue
            if it.get("items"):
                sub = self._menu(it["items"])
                if sub is not None:
                    sub.setTitle(_clean(it.get("text", "")))
                    m.addMenu(sub)
                    n += 1
                continue
            op = self._op(it.get("command") or "")
            if op is None:
                continue
            a = m.addAction(_clean(it.get("text", "")))
            a.setCheckable(True)
            a.triggered.connect(lambda _=False, o=op: self._apply(o))
            self._checks.append((a, op))
            n += 1
        return m if n else None

    def _colour_action(self, c: dict):
        from PySide6.QtGui import QColor, QIcon, QPixmap
        m = QMenu(self.tab)
        for it in c.get("menu") or []:
            if isinstance(it, str):
                m.addSeparator()
                continue
            cmd = it.get("command") or ""
            if cmd == "w_color_custom":
                a = m.addAction(_clean(it.get("text", "Other colour")))
                a.triggered.connect(self._custom_colour)
            elif cmd.startswith("w_color_"):
                hexv = cmd[len("w_color_"):]
                pm = QPixmap(14, 14)
                pm.fill(QColor(f"#{hexv}"))
                a = m.addAction(QIcon(pm), _clean(it.get("text", hexv)))
                a.triggered.connect(lambda _=False, h=hexv: self._apply(
                    {"op": "set", "field": "color", "value": h.upper()}))
        from .ribbon import menu_action
        return menu_action(self._icon_of(c), _clean(c.get("text", "Colour")),
                           m, self.tab)

    def _custom_colour(self):
        from PySide6.QtGui import QColor
        from PySide6.QtWidgets import QColorDialog
        got = self.element_of(self.item) if self.item else None
        cur = (got[1].get("color") if got else "") or "1F6FB5"
        col = QColorDialog.getColor(QColor(f"#{str(cur).lstrip('#')}"),
                                    self.kr.win, "Colour")
        if col.isValid():
            self._apply({"op": "set", "field": "color",
                         "value": col.name()[1:].upper()})

    # -- doing
    @staticmethod
    def apply_op(data: dict, op: dict) -> dict:
        """kTeX's option *op* applied to *data* (in place, returned)."""
        f = op["field"]
        kind = op["op"]
        if kind == "set":
            data[f] = op["value"]
            for k, v in (op.get("also") or {}).items():
                data[k] = list(v) if isinstance(v, list) else v
        elif kind == "toggle":
            data[f] = not bool(data.get(f, op.get("default", False)))
        elif kind == "list":
            cur = list(data.get(f) or [])
            v = op["value"]
            data[f] = [x for x in cur if x != v] if v in cur else cur + [v]
        elif kind == "each":
            for row in data.get(f) or []:
                if isinstance(row, dict):
                    row[op["sub"]] = op["value"]
        return data

    def _apply(self, op: dict):
        if self.item is None:
            return
        got = self.element_of(self.item)
        if got is None:
            return
        kind, data, width = got
        self.apply_op(data, op)
        if self.kr.commit(kind, data, width, self.item):
            it = self.kr._reselect(self.item.obj) if self.item else None
            if it is not None:
                self.item = it
            self._sync(data)

    def _edit(self):
        if self.item is not None:
            self.kr.edit_item(self.item)

    def _sync(self, data: dict):
        """Tick the options the element has on."""
        for a, op in self._checks:
            try:
                f, kind = op["field"], op["op"]
                if kind == "set":
                    on = data.get(f) == op["value"]
                elif kind == "toggle":
                    on = bool(data.get(f, op.get("default", False)))
                elif kind == "list":
                    on = op["value"] in (data.get(f) or [])
                else:
                    continue
                a.setChecked(on)
            except RuntimeError:
                pass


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
