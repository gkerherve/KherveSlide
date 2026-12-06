"""Show in Visual / Code / PDF, as kTeX (v728): from any of the three
views to the same place in another — the slide, the box, and inside it
the very word.

Qt-free. Each slide's source starts with the serializer's "% Slide N"
header, so a place in the source is found by its slide, then by the box
whose words it falls in; inside a box the place is carried by its word
and which occurrence of that word it is (a caret after the third "the" of
a box lands after the third "the")."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .model import Deck, SlidePicture, SlideTable, SlideText

_HEAD = re.compile(r"^% Slide (\d+)(?: - .*)?$", re.M)
_WORD = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*", re.U)


@dataclass
class Place:
    slide: int                 # index in the presentation
    obj: int | None = None     # index in the slide's objects
    word: str = ""             # the word (or "" for the whole box)
    nth: int = 0               # which occurrence of the word in the box


# ------------------------------------------------------------- the source

def slide_spans(tex: str) -> dict[int, tuple[int, int]]:
    """Slide index -> (start, end) of its source (hidden slides have none)."""
    heads = list(_HEAD.finditer(tex))
    out = {}
    for k, m in enumerate(heads):
        end = heads[k + 1].start() if k + 1 < len(heads) else \
            _end_of_document(tex, m.end())
        out[int(m.group(1)) - 1] = (m.start(), end)
    return out


def _end_of_document(tex: str, start: int) -> int:
    i = tex.find("\\end{document}", start)
    return i if i >= 0 else len(tex)


def slide_at(tex: str, pos: int) -> int | None:
    for si, (a, b) in slide_spans(tex).items():
        if a <= pos < b:
            return si
    return None


def _needles(obj) -> list[str]:
    """What of *obj* appears word for word in the source, longest first."""
    if isinstance(obj, SlideText):
        lines = [re.sub(r"^\\item\b\s*", "", ln.strip())
                 for ln in (obj.text or "").split("\n")]
        return [ln for ln in lines
                if ln and not re.match(r"\\(begin|end)\{", ln)]
    if isinstance(obj, SlideTable):
        return [c.strip() for row in obj.rows for c in row if c.strip()]
    if isinstance(obj, SlidePicture) and obj.path:
        return [obj.path.replace("\\", "/").rsplit("/", 1)[-1]]
    return []


def object_spans(tex: str, deck: Deck, si: int
                 ) -> list[tuple[int, int, int]]:
    """(object index, start, end) of the boxes of slide *si* found in the
    source, in source order. A box spans from its first line's words to
    its last line's."""
    span = slide_spans(tex).get(si)
    if span is None or si >= len(deck.slides):
        return []
    a, b = span
    out = []
    taken: list[tuple[int, int]] = []
    for oi, obj in enumerate(deck.slides[si].objects):
        needles = _needles(obj)
        if not needles:
            continue
        start = end = None
        cur = a
        for n in needles:
            i = tex.find(n, cur, b)
            while i >= 0 and any(s <= i < e for s, e in taken):
                i = tex.find(n, i + 1, b)
            if i < 0:
                continue
            if start is None:
                start = i
            end = i + len(n)
            cur = end
        if start is not None:
            taken.append((start, end))
            out.append((oi, start, end))
    out.sort(key=lambda t: t[1])
    return out


def word_at(text: str, pos: int) -> tuple[str, int, int]:
    """The word at (or just before) *pos* in *text*: (word, start, end)."""
    for m in _WORD.finditer(text):
        if m.start() <= pos <= m.end():
            return m.group(0), m.start(), m.end()
        if m.start() > pos:
            break
    return "", pos, pos


def _nth(text: str, word: str, upto: int) -> int:
    """How many times *word* occurs (as a word) in text[:upto]."""
    return sum(1 for m in _WORD.finditer(text[:upto]) if m.group(0) == word)


def _find_nth(text: str, word: str, nth: int, start: int = 0,
              end: int | None = None) -> int:
    end = len(text) if end is None else end
    k = 0
    for m in _WORD.finditer(text, start, end):
        if m.group(0) == word:
            if k == nth:
                return m.start()
            k += 1
    return -1


def place_in_source(tex: str, deck: Deck, pos: int,
                    sel_end: int | None = None) -> Place | None:
    """Code ▸ Show in …: the place of caret *pos* (or a selection's start)."""
    si = slide_at(tex, pos)
    if si is None:
        return None
    word, ws, _we = word_at(tex, pos)
    for oi, a, b in object_spans(tex, deck, si):
        if a <= pos <= b:
            if not word:
                return Place(si, oi)
            return Place(si, oi, word, _nth(tex[a:b], word, ws - a))
    return Place(si, None, word, 0)


def source_range(tex: str, deck: Deck, place: Place
                 ) -> tuple[int, int] | None:
    """Visual / PDF ▸ Show in Code: the text to select in the source."""
    spans = slide_spans(tex)
    if place.slide not in spans:
        return None
    a, b = spans[place.slide]
    if place.obj is not None:
        for oi, s, e in object_spans(tex, deck, place.slide):
            if oi == place.obj:
                if place.word:
                    i = _find_nth(tex, place.word, place.nth, s, e)
                    if i >= 0:
                        return i, i + len(place.word)
                return s, e
    if place.word:
        i = _find_nth(tex, place.word, 0, a, b)
        if i >= 0:
            return i, i + len(place.word)
    title = deck.slides[place.slide].title
    if title:
        i = tex.find(title, a, b)
        if i >= 0:
            return i, i + len(title)
    return a, a


# ------------------------------------------------------------- the slide

def box_text(obj) -> str:
    if isinstance(obj, SlideText):
        return obj.text or ""
    if isinstance(obj, SlideTable):
        return "\n".join(" ".join(r) for r in obj.rows)
    return ""


def place_of_word(deck: Deck, si: int, word: str) -> Place:
    """PDF ▸ Show in …: the first box of slide *si* holding *word* (the
    slide title counts as none)."""
    if word and 0 <= si < len(deck.slides):
        for oi, obj in enumerate(deck.slides[si].objects):
            text = box_text(obj)
            if any(m.group(0) == word for m in _WORD.finditer(text)):
                return Place(si, oi, word, 0)
    return Place(si, None, word, 0)


def word_in_box(obj, pos: int) -> tuple[str, int]:
    """The word at *pos* of a box's text and its occurrence number."""
    text = box_text(obj)
    word, ws, _ = word_at(text, pos)
    return word, (_nth(text, word, ws) if word else 0)


def nth_in_box(obj, word: str, nth: int) -> int:
    """Where the *nth* *word* starts in a box's text (-1 if not there)."""
    return _find_nth(box_text(obj), word, nth)


def pdf_words(deck: Deck, place: Place) -> str:
    """What to look for in the PDF: the word, else the box's (or the
    slide title's) first words."""
    if place.word:
        return place.word
    if place.obj is not None and place.slide < len(deck.slides):
        obj = deck.slides[place.slide].objects[place.obj]
        plain = " ".join(m.group(0) for m in _WORD.finditer(
            re.sub(r"\\[A-Za-z]+\*?", " ", box_text(obj))))
        if plain:
            return " ".join(plain.split()[:3])
    if place.slide < len(deck.slides):
        return deck.slides[place.slide].title
    return ""


def pdf_page(deck: Deck, si: int) -> int | None:
    """The PDF page of slide *si* (hidden slides have none)."""
    if not 0 <= si < len(deck.slides) or deck.slides[si].hidden:
        return None
    return sum(1 for s in deck.slides[:si] if not s.hidden)


def slide_of_page(deck: Deck, page: int) -> int | None:
    k = -1
    for i, s in enumerate(deck.slides):
        if not s.hidden:
            k += 1
            if k == page:
                return i
    return None
