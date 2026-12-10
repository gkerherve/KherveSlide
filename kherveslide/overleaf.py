"""Work on a presentation with co-authors on Overleaf, as kTeX does
(KherveTeX-React src/core/overleaf.ts, overleafCli.ts, overleafMerge.ts).

Overleaf keeps every project in a git repository (https://git.overleaf.com/
<project id>), reachable with the user name "git" and a Git authentication
token from Overleaf's account settings. Sending writes the presentation as
beamer LaTeX (main .tex, its pictures, and the .kslide it came from) into a
local clone of that repository and pushes it; getting pulls what co-authors
changed and brings it back into the slides.

What comes back: kSlide writes every slide as a frame and every free text
box as a textpos block, so an edit a co-author makes on Overleaf to a slide
title or to the words of a text box is read back into that slide and box
(a three-way merge against what was last sent: what only they changed comes
in, what only you changed stays, a box you both changed takes theirs, and
Ctrl+Z brings yours back). A picture file they replaced comes in too.
Anything else they change (a new frame, the preamble, a moved box) cannot
be read back into slides: it is reported, and a send asks before writing
over it (Overleaf keeps it in its History).

Overleaf's git access needs a plan that includes it. On a free plan the
same files go up as a zip through Overleaf's "Upload project" (Download for
Overleaf) and come back as the zip Overleaf downloads (Menu > Download >
Source).

Qt-free: the git command line does the work (the token travels in an HTTP
header for that one command, never in .git/config).
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import os
import re
import shutil
import subprocess
import zipfile
from dataclasses import dataclass, field, replace
from pathlib import Path, PurePosixPath

from .model import (
    Deck, SlidePicture, SlideText, SlideVideo, deck_from_json, deck_to_json,
)

GIT_HOST = "https://git.overleaf.com/"
BRANCH = "master"
ACCOUNT_SETTINGS = "https://www.overleaf.com/user/settings"
PROJECTS = "https://www.overleaf.com/project"
_ID_RE = re.compile(r"\b([0-9a-f]{24})\b")
# Overleaf refused an upload because the project changed after it was
# fetched (a co-author typed in between): fetch again and send once more.
PUSH_REFUSED = re.compile(r"rejected|non-fast-forward|fetch first|"
                          r"failed to push|stale info|not the first parent",
                          re.I)
_AUTH_RE = re.compile(r"401|403|auth|credential|"
                      r"could not read (Username|Password)", re.I)
_NOT_FOUND_RE = re.compile(r"404|not found|does not appear", re.I)
MESSAGE = "Update from kSlide"


class OverleafError(Exception):
    """A message for the user: what went wrong and what to do about it."""


# ------------------------------------------------------------------ links

def git_url(link: str) -> str:
    """The project's git address from whatever the user pasted: the
    browser link (overleaf.com/project/<id>), the git link, or the bare id.
    Anything else is taken as a git address as it is (a test server)."""
    link = (link or "").strip()
    if not link:
        raise OverleafError("Paste the link of your Overleaf project.")
    m = _ID_RE.search(link)
    if m and ("overleaf.com" in link or link == m.group(1)):
        return GIT_HOST + m.group(1)
    # Share > Copy sharing link (overleaf.com/<token>, /read/<token>) only
    # invites people; git needs the project's own id.
    if "overleaf.com" in link:
        raise OverleafError(
            "That is a sharing link, not the project link. Open the project "
            "on overleaf.com and copy the address from the browser bar "
            "(https://www.overleaf.com/project/…).")
    if "://" in link or link.startswith(("/", "\\")) \
            or re.match(r"^[A-Za-z]:[\\/]", link):    # a path (Windows too)
        return link
    raise OverleafError(
        "That does not look like an Overleaf project link. Open the project "
        "on overleaf.com and copy the address from the browser.")


def web_url(link: str) -> str:
    """The project's page on overleaf.com (for Open in Overleaf)."""
    m = _ID_RE.search(link or "")
    return f"{PROJECTS}/{m.group(1)}" if m else PROJECTS


def project_label(link: str) -> str:
    """A short name for the project in messages: its id's first 8."""
    m = _ID_RE.search(link or "")
    return f"project {m.group(1)[:8]}…" if m else (link or "")


def cache_key(link: str) -> str:
    return hashlib.sha1(link.encode("utf-8")).hexdigest()[:12]


def explain(exc: Exception | str) -> OverleafError:
    text = str(exc)
    if _AUTH_RE.search(text):
        return OverleafError(
            "Overleaf did not accept the token. Create a Git authentication "
            "token in Overleaf (Account Settings > Git Integration) and "
            "paste it again (Set up Overleaf). Git access needs an Overleaf "
            "plan that includes it; on a free plan use Download for "
            "Overleaf instead.")
    if _NOT_FOUND_RE.search(text):
        return OverleafError(
            "Overleaf could not find that project. Check the link, and that "
            "the token belongs to the project's owner or an invited "
            "collaborator (people who only have the sharing link cannot "
            "use git).\n\nGit said: " + text.strip().split("\n")[-1])
    return OverleafError(f"Overleaf: {text}")


def refused(exc: OverleafError) -> str:
    """"token" or "link" when Overleaf refused that one (the next Send
    asks for it again), else ""."""
    msg = str(exc)
    if re.search(r"did not accept the token", msg, re.I):
        return "token"
    if re.search(r"could not find that project|Paste the link|sharing link|"
                 r"does not look like an Overleaf", msg, re.I):
        return "link"
    return ""


# -------------------------------------------------------------------- git

def git_available() -> bool:
    return shutil.which("git") is not None


def _git(cwd: Path | None, args: list[str], token: str = "",
         step=None) -> str:
    if not git_available():
        raise OverleafError(
            "Overleaf works through Git, and Git is not installed on this "
            "computer. Install it (git-scm.com), or use Download for "
            "Overleaf (.zip).")
    auth = []
    if token:
        b64 = base64.b64encode(f"git:{token}".encode()).decode()
        auth = ["-c", f"http.extraHeader=Authorization: Basic {b64}"]
    cmd = ["git", *auth, *(["-C", str(cwd)] if cwd else []), *args]
    if step:
        step(args[0])
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=300,
                           env=env,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired as exc:
        raise OverleafError("Overleaf did not answer in 5 minutes: check "
                            "your connection and try again.") from exc
    if r.returncode != 0:
        raise RuntimeError((r.stderr or r.stdout).strip()
                           or f"git {args[0]} failed")
    return r.stdout.strip()


def _remote_branch(folder: Path, want: str, token: str) -> str:
    """The branch the Overleaf project is on: older projects use master,
    newer ones main, and Overleaf refuses a push that would add a branch."""
    out = _git(folder, ["ls-remote", "--symref", "origin", "HEAD",
                        f"refs/heads/{want}"], token)
    if re.search(rf"\srefs/heads/{re.escape(want)}$", out, re.M):
        return want
    m = re.search(r"^ref: refs/heads/(\S+)\s+HEAD", out, re.M)
    return m.group(1) if m else want


def open_project(link: str, token: str, folder: Path, step=None) -> Path:
    """A working copy of the project in *folder*, up to date with Overleaf:
    an existing clone of the same project is fetched and force-checked-out,
    anything else there is replaced by a fresh clone."""
    url = git_url(link)
    try:
        if (folder / ".git").exists():
            if _git(folder, ["remote", "get-url", "origin"]) == url:
                _git(folder, ["fetch", "origin"], token, step)
                remote = BRANCH
                try:
                    _git(folder, ["rev-parse", "--verify", "--quiet",
                                  f"origin/{remote}"])
                except RuntimeError:
                    head = ""
                    try:
                        head = _git(folder, ["symbolic-ref", "--quiet",
                                             "--short",
                                             "refs/remotes/origin/HEAD"])
                    except RuntimeError:
                        pass
                    refs = _git(folder, ["for-each-ref",
                                         "--format=%(refname:short)",
                                         "refs/remotes/origin/"]).split("\n")
                    any_ref = head or next(
                        (r for r in refs
                         if r.startswith("origin/") and r != "origin/HEAD"),
                        "")
                    remote = any_ref.replace("origin/", "", 1) or BRANCH
                _git(folder, ["checkout", "--force", "--detach",
                              f"origin/{remote}"])
                # Overleaf is the truth: a commit it refused earlier must
                # not stay on the local branch.
                _git(folder, ["update-ref", f"refs/heads/{BRANCH}",
                              f"origin/{remote}"])
                return folder
            shutil.rmtree(folder, ignore_errors=True)
        folder.parent.mkdir(parents=True, exist_ok=True)
        try:
            _git(None, ["clone", "--branch", BRANCH, url, str(folder)],
                 token, step)
        except RuntimeError as exc:
            # A project whose git branch is not master: its default one.
            if not re.search(r"remote branch .* not found", str(exc), re.I):
                raise
            shutil.rmtree(folder, ignore_errors=True)
            _git(None, ["clone", url, str(folder)], token, step)
    except RuntimeError as exc:
        raise explain(exc) from exc
    return folder


def head_commit(folder: Path) -> str | None:
    try:
        return _git(folder, ["rev-parse", "--verify", "--quiet", "HEAD"])
    except (RuntimeError, OverleafError):
        return None


def authors_since(folder: Path, since: str | None) -> list[str]:
    """Who changed the project on Overleaf since commit *since* (kSlide's
    own sends left out)."""
    rng = [f"{since}..HEAD"] if since else ["-1", "HEAD"]
    try:
        out = _git(folder, ["log", "--format=%an", *rng])
    except (RuntimeError, OverleafError):
        try:
            out = _git(folder, ["log", "--format=%an", "-1", "HEAD"])
        except (RuntimeError, OverleafError):
            out = ""
    names = []
    for n in out.split("\n"):
        n = n.strip()
        if n and n != "kSlide" and n not in names:
            names.append(n)
    return names


def push(folder: Path, token: str, message: str = MESSAGE,
         step=None) -> tuple[bool, str | None]:
    """Commit everything in the working copy and push it. (False, head)
    when Overleaf already has this version."""
    try:
        _git(folder, ["add", "--all"])
        tree = _git(folder, ["write-tree"])
        try:
            head_tree = _git(folder, ["rev-parse", "--verify", "--quiet",
                                      "HEAD^{tree}"])
        except RuntimeError:
            head_tree = None
        if head_tree == tree:
            return False, head_commit(folder)
        head = head_commit(folder)
        ident = []
        try:
            _git(folder, ["var", "GIT_COMMITTER_IDENT"])
        except RuntimeError:
            ident = ["-c", "user.name=kSlide", "-c", "user.email=kslide@local"]
        sha = _git(folder, [*ident, "commit-tree", tree,
                            *(["-p", head] if head else []), "-m", message])
        ref = f"refs/heads/{BRANCH}"
        _git(folder, ["update-ref", ref, sha])
        branch = _remote_branch(folder, BRANCH, token)
        _git(folder, ["push", "origin", f"{ref}:refs/heads/{branch}"],
             token, step)
        _git(folder, ["checkout", "--force", "--detach", sha])
        return True, sha
    except RuntimeError as exc:
        raise explain(exc) from exc


# ---------------------------------------------------------------- project

def main_tex(folder: Path) -> Path | None:
    """The project's main file: the root .tex that starts a document,
    preferring main.tex as Overleaf does."""
    if (folder / "main.tex").exists():
        return folder / "main.tex"
    for path in sorted(folder.glob("*.tex")):
        if "\\documentclass" in path.read_text(encoding="utf-8",
                                               errors="ignore"):
            return path
    return None


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace") \
        .replace("\r\n", "\n").replace("\r", "\n")


def is_starter(tex: str) -> bool:
    """Overleaf's own new-project main.tex (nothing written in it yet)."""
    m = re.search(r"\\begin\{document\}(.*)\\end\{document\}", tex, re.S)
    body = m.group(1) if m else tex
    body = re.sub(r"\\(maketitle|section\{Introduction\})|%.*$", "", body,
                  flags=re.M)
    return len(body.strip()) < 40


def _all_objects(deck: Deck):
    for s in deck.slides:
        yield from s.objects
    yield from deck.master.objects


def _media_fields(obj) -> list[str]:
    if isinstance(obj, SlidePicture):
        return ["path"]
    if isinstance(obj, SlideVideo):
        return ["poster"]
    return []


def _sha(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()


@dataclass
class Project:
    """What goes to Overleaf: main .tex, the .kslide, and the pictures
    (path in the project -> file on this computer)."""
    tex: str
    deck: Deck
    files: dict[str, Path] = field(default_factory=dict)
    # path in the project -> where it lives for the open presentation
    local: dict[str, Path] = field(default_factory=dict)


def project_for(deck: Deck, src_dir: Path | None) -> Project:
    """The presentation as an Overleaf project: picture paths made
    relative to the project (a picture outside the presentation's folder
    goes to figures/), then the beamer source written from that copy."""
    from .serializer import serialize_deck
    sent = copy.deepcopy(deck)
    files: dict[str, Path] = {}
    local: dict[str, Path] = {}
    taken: set[str] = set()
    for obj in _all_objects(sent):
        if isinstance(obj, SlideVideo):
            # Videos never go to Overleaf: only their poster picture. The
            # link keeps just the file's name, not this computer's path.
            obj.path = Path(obj.path).name if obj.path else ""
            obj.captions = ""
        for attr in _media_fields(obj):
            p = getattr(obj, attr, "") or ""
            if not p:
                continue
            path = Path(p)
            if not path.is_absolute() and src_dir is not None:
                path = Path(src_dir) / path
            if not path.is_file():
                continue
            rel = None
            if src_dir is not None:
                try:
                    rel = path.resolve().relative_to(
                        Path(src_dir).resolve()).as_posix()
                except ValueError:
                    rel = None
            if rel is None or rel.startswith(".."):
                name = path.name
                rel = f"figures/{name}"
                n = 1
                while rel in taken and files.get(rel) != path:
                    rel = f"figures/{path.stem}_{n}{path.suffix}"
                    n += 1
            taken.add(rel)
            files[rel] = path
            local[rel] = path
            setattr(obj, attr, rel)
            # kTeX elements carry their settings beside the PDF.
            side = path.with_name(path.stem + ".ktex.json")
            if side.is_file():
                srel = str(PurePosixPath(rel).with_name(side.name))
                files[srel] = side
                local[srel] = side
    return Project(serialize_deck(sent), sent, files, local)


def write_project(project: Project, folder: Path, main_name: str,
                  previous: list[str] = ()) -> list[str]:
    """Write *project* into the working copy *folder*: <main>.tex,
    <main>.kslide and the pictures. Pictures kSlide sent before that this
    send does not write (a picture removed) are taken away; a co-author's
    own files are never touched. Returns the paths written."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{main_name}.tex").write_text(project.tex, encoding="utf-8")
    (folder / f"{main_name}.kslide").write_text(deck_to_json(project.deck),
                                                encoding="utf-8")
    written = [f"{main_name}.tex", f"{main_name}.kslide"]
    for rel, src in project.files.items():
        dest = folder / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or dest.read_bytes() != src.read_bytes():
            shutil.copyfile(src, dest)
        written.append(rel)
    keep = set(written)
    for rel in previous:
        if rel not in keep and ".." not in rel and rel != "" \
                and not rel.endswith((".tex", ".kslide")) \
                and (folder / rel).is_file():
            (folder / rel).unlink()
    return written


def project_zip(project: Project, out: Path, stem: str) -> None:
    """Download for Overleaf: the project as a zip to upload on a free
    plan (New Project > Upload Project)."""
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{stem}.tex", project.tex)
        zf.writestr(f"{stem}.kslide", deck_to_json(project.deck))
        for rel, src in project.files.items():
            zf.write(src, rel)


def unpack_zip(zip_path: Path, into: Path) -> Path:
    """An Overleaf source zip unpacked into *into*; the project's folder
    (a zip may hold the project in a folder of its own)."""
    if into.exists():
        shutil.rmtree(into, ignore_errors=True)
    into.mkdir(parents=True)
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            parts = PurePosixPath(info.filename).parts
            if info.is_dir() or ".." in parts or info.filename.startswith("/"):
                continue
            dest = into.joinpath(*parts)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(zf.read(info))
    top = [p for p in into.iterdir() if not p.name.startswith("__MACOSX")]
    if len(top) == 1 and top[0].is_dir():
        return top[0]
    return into


# ------------------------------------------------------------------- base

@dataclass
class Base:
    """What was last sent to (or got from) the project: the main .tex as
    Overleaf then had it, the presentation it was written from (pictures
    relative to the project), the pictures' hashes, and the commit."""
    tex: str
    deck: Deck
    pictures: dict[str, str] = field(default_factory=dict)
    commit: str | None = None

    def to_json(self) -> str:
        return json.dumps({"tex": self.tex,
                           "deck": json.loads(deck_to_json(self.deck)),
                           "pictures": self.pictures,
                           "commit": self.commit}, ensure_ascii=False)

    @staticmethod
    def from_json(text: str) -> "Base | None":
        try:
            d = json.loads(text)
            return Base(str(d["tex"]),
                        deck_from_json(json.dumps(d["deck"])),
                        dict(d.get("pictures") or {}), d.get("commit"))
        except (ValueError, KeyError, TypeError):
            return None


def base_for(project: Project, tex: str, folder: Path | None = None,
             commit: str | None = None) -> Base:
    pics = {}
    for rel, src in project.files.items():
        f = (folder / rel) if folder is not None else src
        if f.is_file():
            pics[rel] = _sha(f)
    return Base(tex, copy.deepcopy(project.deck), pics, commit)


# ------------------------------------------------------- reading back

_FRAME_RE = re.compile(r"\\begin\{frame\}.*?\\end\{frame\}", re.S)
_TB_RE = re.compile(r"(\\begin\{textblock\}\{[^}\n]*\}\([^)\n]*\)\n)"
                    r"(.*?)(\n\\end\{textblock\})", re.S)
_TITLE_RE = re.compile(r"^[ \t]*\\frametitle\{(.*)\}[ \t]*$", re.M)
_SENTINEL = "KSLIDEOVERLEAFTEXT"


def _unbreak(body: str) -> str:
    """Undo serializer._apply_linebreaks: ' \\\\' line ends and \\mbox{}
    blank lines back to the newlines the box holds."""
    lines = body.replace(" \\\\\n", "\n").split("\n")
    return "\n".join("" if ln == "\\mbox{}" else ln for ln in lines)


def text_of_block(obj: SlideText, inner: str) -> str | None:
    """The box text that serializes to *inner* (a textblock's content),
    or None when it cannot be told."""
    from .serializer import _text_inner
    probe = _text_inner(replace(obj, text=_SENTINEL))
    if probe.count(_SENTINEL) != 1:
        return None
    pre, post = probe.split(_SENTINEL)
    if not (inner.startswith(pre) and inner.endswith(post)) \
            or len(inner) < len(pre) + len(post):
        return None
    mid = inner[len(pre):len(inner) - len(post)]
    for cand in (mid, _unbreak(mid)):
        if _text_inner(replace(obj, text=cand)) == inner:
            return cand
    return None


@dataclass
class Edit:
    slide: int              # index in the base deck
    obj: int | None         # object index, None for the slide title
    before: str
    after: str


@dataclass
class Reading:
    """What co-authors changed on Overleaf since *base*: the edits kSlide
    can put back into the slides, and what it cannot (described)."""
    edits: list[Edit] = field(default_factory=list)
    other: list[str] = field(default_factory=list)


def _visible(deck: Deck) -> list[int]:
    return [i for i, s in enumerate(deck.slides)
            if not getattr(s, "hidden", False)]


def read_changes(base: Base, their_tex: str) -> Reading:
    """Compare Overleaf's main .tex with the one last sent."""
    from .serializer import _serialize_text
    out = Reading()
    if their_tex == base.tex:
        return out
    bf, tf = _FRAME_RE.findall(base.tex), _FRAME_RE.findall(their_tex)
    if _FRAME_RE.sub("", base.tex) != _FRAME_RE.sub("", their_tex):
        out.other.append("the preamble or text between slides")
    if len(bf) != len(tf):
        out.other.append("slides added or removed")
        return out
    shown = _visible(base.deck)
    for k, (b, t) in enumerate(zip(bf, tf)):
        if b == t:
            continue
        si = shown[k] if k < len(shown) else None
        if si is None:
            out.other.append(f"slide {k + 1}")
            continue
        slide = base.deck.slides[si]
        bt, tt = _TITLE_RE.search(b), _TITLE_RE.search(t)
        if (bt is None) != (tt is None):
            out.other.append(f"the title of slide {si + 1}")
        elif bt and bt.group(1) != tt.group(1):
            if bt.group(1) == slide.title:
                out.edits.append(Edit(si, None, slide.title, tt.group(1)))
            else:
                out.other.append(f"the title of slide {si + 1}")
        bb, tb = _TB_RE.findall(b), _TB_RE.findall(t)
        skel_b = _TB_RE.sub("", _TITLE_RE.sub("", b))
        skel_t = _TB_RE.sub("", _TITLE_RE.sub("", t))
        if len(bb) != len(tb) or skel_b != skel_t:
            out.other.append(f"slide {si + 1} (besides its text)")
            if len(bb) != len(tb):
                continue
        blocks = {}
        for oi, o in enumerate(slide.objects):
            if isinstance(o, SlideText):
                blocks.setdefault(_serialize_text(o), oi)
        for (bh, bi, be), (th, ti, te) in zip(bb, tb):
            if (bh, bi, be) == (th, ti, te):
                continue
            oi = blocks.get(bh + bi + be)
            if oi is None or bh != th:
                out.other.append(f"a box on slide {si + 1}")
                continue
            obj = slide.objects[oi]
            new = text_of_block(obj, ti)
            if new is None:
                out.other.append(f"a box on slide {si + 1}")
                continue
            out.edits.append(Edit(si, oi, obj.text, new))
    return out


@dataclass
class Merged:
    applied: int = 0        # their edits put into the slides
    clashes: int = 0        # boxes you both changed: theirs kept
    lost: int = 0           # their edits whose box is gone here
    pictures: int = 0       # picture files that came in


def _find_text(deck: Deck, e: Edit, base: Base):
    """The box (or slide, for a title) of edit *e* in *deck*: at the same
    place if it is still there, else the one with the same text."""
    if e.obj is None:
        if e.slide < len(deck.slides) and len(deck.slides) == len(
                base.deck.slides):
            return deck.slides[e.slide]
        return next((s for s in deck.slides if s.title == e.before), None)
    bobj = base.deck.slides[e.slide].objects[e.obj]
    if e.slide < len(deck.slides):
        objs = deck.slides[e.slide].objects
        if e.obj < len(objs) and isinstance(objs[e.obj], SlideText):
            o = objs[e.obj]
            if (o.x, o.y, o.w) == (bobj.x, bobj.y, bobj.w) \
                    or o.text in (e.before, e.after):
                return o
    for s in deck.slides:
        for o in s.objects:
            if isinstance(o, SlideText) and o.text == e.before:
                return o
    return None


def merge_into(deck: Deck, base: Base, reading: Reading) -> Merged:
    """Put their edits into *deck* (the open presentation), in place."""
    m = Merged()
    for e in reading.edits:
        target = _find_text(deck, e, base)
        if target is None:
            m.lost += 1
            continue
        attr = "title" if e.obj is None else "text"
        ours = getattr(target, attr)
        if ours == e.after:
            continue
        if ours != e.before:
            m.clashes += 1
        setattr(target, attr, e.after)
        m.applied += 1
    return m


def changed_pictures(base: Base, folder: Path) -> list[str]:
    """Picture files (paths in the project) co-authors replaced on
    Overleaf since *base*."""
    out = []
    for rel, sha in base.pictures.items():
        f = folder / rel
        if f.is_file() and _sha(f) != sha:
            out.append(rel)
    return out


def bring_pictures(base: Base, folder: Path, project: Project) -> int:
    """Copy the pictures co-authors replaced over this presentation's own
    files — unless that file was changed here too (yours stays)."""
    n = 0
    for rel in changed_pictures(base, folder):
        dest = project.local.get(rel)
        if dest is None or not dest.is_file():
            continue
        if _sha(dest) != base.pictures[rel]:
            continue
        shutil.copyfile(folder / rel, dest)
        n += 1
    return n


def kslide_in(folder: Path, main: Path) -> Deck | None:
    """The presentation kSlide sent with this project (<main>.kslide)."""
    p = main.with_suffix(".kslide")
    if not p.is_file():
        return None
    try:
        return deck_from_json(p.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return None
