"""The .kslide file: one zip holding the whole presentation.

    presentation.json   every slide, box and setting (model.deck_to_json)
    <name>.tex          the beamer LaTeX, to read or compile elsewhere
    media/…             every picture, video, poster and kTeX element the
                        presentation uses (an element's .ktex.json with it)

Inside the zip the objects point at ``media/<name>``. Opening extracts the
media into a working folder and points the objects there, so the rest of
kSlide works on ordinary files. Old .kslide files (plain JSON, pictures
beside them) still open.

Qt-free.
"""
from __future__ import annotations

import copy
import hashlib
import os
import tempfile
import zipfile
from pathlib import Path

from .model import Deck, deck_from_json, deck_to_json
from .master_copy import _paths_of, layout_objects

JSON_NAME = "presentation.json"
MEDIA = "media/"


def _all_objects(deck: Deck) -> list:
    out = list(deck.master.objects) if deck.master else []
    for s in deck.slides:
        out += list(s.objects)
    return out + layout_objects(deck.layout_masters)


def work_root() -> Path:
    """Where opened presentations' media live while they are open: the
    user's own folder, not the system temp (which macOS empties)."""
    home = Path.home()
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA", home / "AppData/Local"))
    elif os.uname().sysname == "Darwin":
        base = home / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", home / ".local/share"))
    return base / "KherveSlide" / "open"


def work_dir(path: Path | str, root: Path | str | None = None) -> Path:
    """The working folder of the presentation at *path*: where its media
    are unpacked and new pictures go until they are saved into the
    .kslide (never a folder beside the file)."""
    path = Path(path)
    tag = hashlib.sha1(str(path.resolve()).encode()).hexdigest()[:12]
    return Path(root or work_root()) / f"{_stem(path)}_{tag}"


def is_zip(path: Path | str) -> bool:
    return zipfile.is_zipfile(str(path))


def save(deck: Deck, path: Path | str, tex="",
         src_dir: Path | str | None = None) -> str:
    """Write *deck* (its files read from where they are, relative paths
    against *src_dir*) as a .kslide zip at *path*; returns the JSON kept
    inside. *tex* is the LaTeX text, or a function making it from the
    presentation (given the copy pointing at media/, so the zip compiles
    on its own once unzipped). Written to a temporary file first, so a failed save never
    leaves a broken file."""
    path = Path(path)
    src = Path(src_dir) if src_dir else path.parent
    packed = copy.deepcopy(deck)
    names: dict[str, str] = {}          # file on disk → media/ name
    used: set[str] = set()
    fd, tmp_name = tempfile.mkstemp(suffix=".kslide", dir=str(path.parent))
    # Close mkstemp's handle at once: Windows will not replace or delete a
    # file that is still open, so every save there failed.
    os.close(fd)
    tmp = Path(tmp_name)
    try:
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
            for o in _all_objects(packed):
                for field, p in _paths_of(o):
                    f = Path(p)
                    if not f.is_absolute():
                        f = src / f
                    if not f.is_file():
                        continue            # missing: keep the path as it is
                    key = str(f.resolve())
                    if key not in names:
                        name = _unique(f.name, used)
                        zf.write(f, MEDIA + name)
                        side = f.with_suffix(".ktex.json")
                        if f.suffix == ".pdf" and side.is_file():
                            zf.write(side, MEDIA + Path(name).with_suffix(
                                ".ktex.json").name)
                        names[key] = MEDIA + name
                    setattr(o, field, names[key])
            text = deck_to_json(packed)
            zf.writestr(JSON_NAME, text)
            if callable(tex):
                try:
                    tex = tex(packed)
                except Exception:
                    tex = ""
            if tex:
                zf.writestr(_stem(path) + ".tex", tex)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()
    return text


def load(path: Path | str, work_root: Path | str | None = None) -> Deck:
    """The presentation in *path*: a .kslide zip (its media extracted into
    a working folder under *work_root*) or an old plain-JSON file."""
    path = Path(path)
    if not is_zip(path):
        return deck_from_json(path.read_text(encoding="utf-8"))
    work = work_dir(path, work_root or
                    Path(tempfile.gettempdir()) / "kherveslide_open")
    with zipfile.ZipFile(path) as zf:
        if JSON_NAME not in zf.namelist():
            raise ValueError(f"{path.name} is not a kSlide presentation")
        deck = deck_from_json(zf.read(JSON_NAME).decode("utf-8"))
        work.mkdir(parents=True, exist_ok=True)
        for n in zf.namelist():
            if n.startswith(MEDIA) and not n.endswith("/"):
                target = work / Path(n).name       # no folders: no escapes
                target.write_bytes(zf.read(n))
    for o in _all_objects(deck):
        for field, p in _paths_of(o):
            if p.startswith(MEDIA):
                setattr(o, field, str(work / Path(p).name))
    return deck


def _stem(path: Path) -> str:
    n = path.name
    for suf in (".kslide.json", ".kslide"):
        if n.endswith(suf):
            return n[:-len(suf)]
    return path.stem


def _unique(name: str, used: set[str]) -> str:
    stem, suf = Path(name).stem, Path(name).suffix
    cand, k = name, 2
    while cand in used or cand.endswith(".ktex.json"):
        cand = f"{stem}_{k}{suf}"
        k += 1
    used.add(cand)
    used.add(Path(cand).with_suffix(".ktex.json").name)
    return cand
