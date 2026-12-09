"""Carry objects to another presentation with their files.

A picture, a video or a kTeX element is a path to a file beside its
presentation (figures/…). Copying the master to another kSlide window, or
saving a presentation as a template, must take those files along, or the
copy shows empty frames once it is somewhere else. Two ways:

- :func:`pack` / :func:`unpack` put the files *inside* the data (base64),
  for the clipboard between two kSlide windows (Copy Master / Paste Master);
- :func:`copy_files` copies them into a folder and points the objects at
  the copies, for templates.

Qt-free.
"""
from __future__ import annotations

import base64
import json
import shutil
from dataclasses import asdict
from pathlib import Path

from .model import Slide, SlidePicture, SlideVideo, _build_slide

# Object fields holding a file path.
_PATH_FIELDS = {SlidePicture: ("path",), SlideVideo: ("path", "poster", "captions")}


def _paths_of(obj) -> list[tuple[str, str]]:
    """(field, path) of every file *obj* uses."""
    out = []
    for cls, fields in _PATH_FIELDS.items():
        if isinstance(obj, cls):
            for f in fields:
                p = getattr(obj, f, "") or ""
                if p:
                    out.append((f, p))
    return out


def _resolve(p: str, src_dir: Path | None) -> Path:
    q = Path(p)
    if not q.is_absolute() and src_dir is not None:
        q = src_dir / q
    return q


def layout_objects(layouts) -> list:
    """Every object of these layout masters: graphics and placeholders."""
    out: list = []
    for lm in layouts or []:
        out += list(lm.slide.objects) + list(lm.placeholders)
    return out


def pack(slide: Slide, src_dir: Path | None = None, layouts=()) -> str:
    """*slide* (the master) and the *layouts*' masters as JSON text holding
    their files' bytes."""
    files: dict[str, str] = {}
    for o in list(slide.objects) + layout_objects(layouts):
        for _f, p in _paths_of(o):
            src = _resolve(p, src_dir)
            if p in files or not src.is_file():
                continue
            files[p] = base64.b64encode(src.read_bytes()).decode()
            side = src.with_suffix(".ktex.json")
            if src.suffix == ".pdf" and side.is_file():
                files[p[:-4] + ".ktex.json"] = base64.b64encode(
                    side.read_bytes()).decode()
    return json.dumps({"kslide_master": 1, "slide": asdict(slide),
                       "layouts": [asdict(lm) for lm in layouts or []],
                       "files": files})


def unpack(text: str, dest: Path) -> Slide | None:
    """The master from :func:`pack`'s text (see :func:`unpack_all`)."""
    got = unpack_all(text, dest)
    return got[0] if got else None


def unpack_all(text: str, dest: Path):
    """(master, layout masters) from :func:`pack`'s text, their files
    written into *dest* (new names when one is taken) and their objects
    pointed at them; None when the text is not a packed master."""
    from .model import _build_layout_master
    try:
        data = json.loads(text)
    except (ValueError, TypeError):
        return None
    if not isinstance(data, dict) or "slide" not in data:
        return None
    slide = _build_slide(data["slide"])
    layouts = [_build_layout_master(x) for x in data.get("layouts") or []
               if isinstance(x, dict)]
    files = data.get("files") or {}
    dest.mkdir(parents=True, exist_ok=True)
    moved: dict[str, str] = {}
    for old, b64 in files.items():
        if old.endswith(".ktex.json"):
            continue                       # written with its PDF below
        target = _free(dest / Path(old).name)
        target.write_bytes(base64.b64decode(b64))
        side = old[:-4] + ".ktex.json" if old.endswith(".pdf") else None
        if side and side in files:
            target.with_suffix(".ktex.json").write_bytes(
                base64.b64decode(files[side]))
        moved[old] = str(target)
    _repoint(list(slide.objects) + layout_objects(layouts), moved)
    return slide, layouts


def copy_files(objects, dest: Path, src_dir: Path | None = None) -> None:
    """Copy every file *objects* use into *dest* and point them there."""
    dest.mkdir(parents=True, exist_ok=True)
    moved: dict[str, str] = {}
    for o in objects:
        for _f, p in _paths_of(o):
            if p in moved:
                continue
            src = _resolve(p, src_dir)
            if not src.is_file():
                continue
            target = _free(dest / src.name)
            shutil.copyfile(src, target)
            side = src.with_suffix(".ktex.json")
            if src.suffix == ".pdf" and side.is_file():
                shutil.copyfile(side, target.with_suffix(".ktex.json"))
            moved[p] = str(target)
    _repoint(objects, moved)


def _repoint(objects, moved: dict[str, str]) -> None:
    for o in objects:
        for f, p in _paths_of(o):
            if p in moved:
                setattr(o, f, moved[p])


def _free(path: Path) -> Path:
    """*path*, or path_2, path_3… when it exists already."""
    if not path.exists():
        return path
    for n in range(2, 10000):
        cand = path.with_name(f"{path.stem}_{n}{path.suffix}")
        if not cand.exists():
            return cand
    return path
