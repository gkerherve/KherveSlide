"""LaTeX/Typst compilation and PDF page rendering.

`compile_tex` shells out to `tectonic`, `compile_typst` shells out to `typst`.
`render_pdf_pages` uses PyMuPDF to rasterize the resulting PDF into
QImage-ready pixel buffers.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


# \includegraphics[opts]{path} — capture the opts (optional, balanced
# brackets at depth 1) and the path (no nested braces). Tectonic resolves
# the path relative to the .tex file's directory, not via TEXINPUTS or
# cwd, so we rewrite relative paths to absolute against source_dir before
# writing the .tex into the temp build dir.
_INCLUDEGRAPHICS_RE = re.compile(
    r"\\includegraphics(\*?)(\[[^\]]*\])?\{([^}]+)\}")


# A tectonic failure whose log matches this is a MISSING RESOURCE the network
# could still supply — a class/style/font not in the offline cache — as opposed
# to an ordinary LaTeX error (undefined control sequence, missing $, runaway
# argument…) that the network can't fix. Only the former is worth a one-shot
# online retry; the latter must fail fast so a source typo doesn't hit the net.
# `File `x.sty' not found` / `.cls`/`.def`/`.fd`/`.tfm`… is the tell-tale that a
# bundle file was absent from the cache (missing IMAGES are handled separately,
# up front, by _rewrite_includegraphics, so they never reach here).
_MISSING_RESOURCE_RE = re.compile(
    r"File `[^']+\.(?:sty|cls|clo|def|fd|cfg|tex|ldf|enc|map|tfm|pfb|otf|ttf)'"
    r" not found|not found in the bundle|unable to open main file"
    # kSlide divergence: a font the PDF stage (xdvipdfmx) can't find
    # in the cache — e.g. lmss12 for 11-14 pt sans — is fetchable too.
    r"|Could not locate a virtual/physical font|unable to generate PK font"
    # An EMPTY cache (a fresh install) fails before any package is looked
    # up: tectonic cannot even build its LaTeX format offline. Without this
    # the app never went online and no slide ever compiled on a new PC.
    r'|failed to open input file "tectonic-format-'
    r"|no cached bundle|not cached and no network"
    r"|Cannot proceed without \.vf or \"physical\" font"
    r"|Font [^\n]* not loadable: Metric \(TFM\) file"
    r"|I did not find the tikz library")


# Files an imported beamer theme may ship beside its .sty (see compile_tex).
_THEME_ASSET_EXTS = {".png", ".jpg", ".jpeg", ".pdf", ".eps", ".tikz",
                     ".otf", ".ttf"}


def _log_wants_network(log: str) -> bool:
    """True when a failed offline compile looks like a fetchable missing
    package/font rather than a source-level LaTeX error."""
    return bool(_MISSING_RESOURCE_RE.search(log or ""))


def _empty_image_box(opts: str) -> str:
    r"""An empty framed box (never prints the file path) sized to the
    \includegraphics width/height options — drawn where an image would go when
    it's missing or skipped, so you see the slot without a path splattered
    across the slide."""
    wm = re.search(r"width=([^,\]]+)", opts or "")
    hm = re.search(r"height=([^,\]]+)", opts or "")
    w = wm.group(1).strip() if wm else r"0.3\paperwidth"
    h = hm.group(1).strip() if hm else r"0.2\paperheight"
    return (r"{\setlength{\fboxsep}{0pt}\framebox[" + w + r"]{\rule{0pt}{"
            + h + r"}}}")


_RERUN_RE = re.compile(
    r"Rerun to get|undefined references|Label\(s\) may have changed|"
    r"Rerun LaTeX|There were undefined")


def wants_rerun(log: str) -> bool:
    """LaTeX says one more pass would settle references / labels."""
    return bool(_RERUN_RE.search(log or ""))


def _picture_cache() -> Path:
    home = Path.home()
    if sys.platform == "darwin":
        base = home / "Library" / "Caches"
    elif os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA", home / "AppData/Local"))
    else:
        base = Path(os.environ.get("XDG_CACHE_HOME", home / ".cache"))
    return base / "KherveSlide" / "pictures"


def pdf_copy(png: Path) -> Path | None:
    """A lossless PDF copy of *png* (the same pixels), made once and kept:
    xdvipdfmx embeds a PDF without decoding and re-compressing the image,
    which is what made big / transparent PNGs slow (kTeX v591: 26 s →
    0.3 s). The page is the PNG's own size at its DPI, so a sized
    \\includegraphics draws it exactly as the PNG."""
    import hashlib
    try:
        st = png.stat()
    except OSError:
        return None
    key = hashlib.sha1(f"{png.resolve()}|{st.st_mtime_ns}|{st.st_size}"
                       .encode()).hexdigest()[:20]
    out = _picture_cache() / f"{key}.pdf"
    if out.is_file():
        return out
    try:
        import pymupdf
        img = pymupdf.open(str(png))
        data = img.convert_to_pdf()
        img.close()
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, out)
        return out
    except Exception:
        return None


def lossless_pictures(tex_source: str) -> str:
    """Every sized PNG \\includegraphics (absolute path) drawn from its
    lossless PDF copy instead."""
    def _sub(m: re.Match) -> str:
        star, opts, path = m.group(1), m.group(2) or "", m.group(3)
        if not path.lower().endswith(".png") or not (
                "width" in opts or "height" in opts or "scale" in opts):
            return m.group(0)
        p = Path(path)
        if not p.is_absolute() or not p.is_file():
            return m.group(0)
        c = pdf_copy(p)
        if c is None:
            return m.group(0)
        return (f"\\includegraphics{star}{opts}"
                f"{{{str(c).replace(chr(92), '/')}}}")
    return _INCLUDEGRAPHICS_RE.sub(_sub, tex_source)


def _rewrite_includegraphics(tex_source: str, source_dir: Path | None) -> str:
    r"""Resolve every `\includegraphics{path}` so the .tex compiles from a
    temp build dir. Three cases:

    - absolute existing path:   left untouched (works as-is)
    - relative path that exists under `source_dir`: rewritten to the
      absolute resolved path (forward slashes for LaTeX)
    - path that doesn't exist:  replaced with a framed placeholder
      box so the compile keeps going and the PDF shows the user where
      the missing image WOULD have been. Without this, tectonic's
      xdvipdfmx stage halts with "Image inclusion failed" — `-Z
      continue-on-errors` only catches TeX-level errors.
    """
    def _sub(m: re.Match) -> str:
        star, opts, path = m.group(1), m.group(2) or "", m.group(3)
        p = Path(path)
        if p.is_absolute():
            if p.exists():
                return m.group(0)
            return _empty_image_box(opts)
        if source_dir is None:
            return _empty_image_box(opts)
        resolved = (source_dir / path).resolve()
        if not resolved.exists():
            return _empty_image_box(opts)
        abs_path = str(resolved).replace("\\", "/")
        return f"\\includegraphics{star}{opts}{{{abs_path}}}"

    return _INCLUDEGRAPHICS_RE.sub(_sub, tex_source)


def _find_tectonic() -> str | None:
    """Locate the tectonic binary.

    Search order:
    1. Bundled inside the PyInstaller frozen app (ships with the installer).
    2. System PATH.
    3. Common install locations that may not be on PATH yet.
    """
    # Frozen PyInstaller bundle — tectonic ships inside it
    if getattr(sys, "frozen", False):
        name = "tectonic.exe" if sys.platform == "win32" else "tectonic"
        bundled = Path(sys._MEIPASS) / name
        if bundled.exists():
            return str(bundled)
    found = shutil.which("tectonic")
    if found:
        return found
    candidates = [
        Path.home() / "bin" / "tectonic.exe",
        Path.home() / "bin" / "tectonic",
        Path.home() / ".cargo" / "bin" / "tectonic.exe",
        Path.home() / "scoop" / "shims" / "tectonic.exe",
    ]
    for c in candidates:
        if c.exists():
            return str(c)
    return None


@dataclass
class CompileResult:
    ok: bool
    pdf_path: Path | None
    log: str           # stdout + stderr combined
    error: str | None  # short human-readable error, or None on success


def tectonic_available() -> bool:
    return _find_tectonic() is not None


def tectonic_cache_size_mb() -> float:
    """Return the approximate size of the tectonic cache in MB."""
    cache_dir = _tectonic_cache_dir()
    if cache_dir is None:
        return 0.0
    total = sum(f.stat().st_size for f in cache_dir.rglob("*") if f.is_file())
    return total / (1024 * 1024)


def default_tectonic_cache_dir() -> Path:
    """Tectonic's per-OS cache location, used when the binary can't be asked.
    (Synced from KherveTeX for the ported maths layout.)"""
    if sys.platform == "win32":
        return (Path.home() / "AppData" / "Local"
                / "TectonicProject" / "Tectonic" / "bundles")
    if sys.platform == "darwin":
        return (Path.home() / "Library" / "Caches"
                / "TectonicProject.Tectonic" / "bundles")
    base = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache"))
    return base / "Tectonic" / "bundles"


def query_tectonic_cache_dir(tectonic_path: str) -> Path | None:
    """Ask the tectonic binary where it caches bundle files."""
    try:
        kw: dict = dict(capture_output=True, text=True, encoding="utf-8",
                        errors="replace", timeout=10)
        if sys.platform == "win32":
            kw["creationflags"] = subprocess.CREATE_NO_WINDOW
        proc = subprocess.run(
            [tectonic_path, "-X", "show", "user-cache-dir"], **kw)
        lines = (proc.stdout or "").strip().splitlines()
        if proc.returncode == 0 and lines:
            return Path(lines[-1].strip())
    except Exception:
        pass
    return None


def _tectonic_cache_dir() -> Path | None:
    """Return the tectonic bundle cache directory, or None."""
    tectonic_path = _find_tectonic()
    if tectonic_path is None:
        return None
    try:
        kw: dict = dict(capture_output=True, text=True, encoding="utf-8",
                        errors="replace", timeout=10)
        if sys.platform == "win32":
            kw["creationflags"] = subprocess.CREATE_NO_WINDOW
        proc = subprocess.run(
            [tectonic_path, "-X", "show", "user-cache-dir"], **kw)
        d = proc.stdout.strip().splitlines()[-1].strip() if proc.stdout else ""
        if d and Path(d).is_dir():
            return Path(d)
    except Exception:
        pass
    # Fallback to known Windows location
    fallback = (Path.home() / "AppData" / "Local"
                / "TectonicProject" / "Tectonic" / "bundles")
    if fallback.is_dir():
        return fallback
    return None


def download_tectonic_bundle(on_output=None) -> tuple[bool, str]:
    """Pre-cache TeX packages for offline compilation.

    Compiles a series of small documents — one per document class that
    kherveDOC offers — plus a kitchen-sink package document.  Each file
    tectonic hasn't seen gets downloaded and cached locally.

    `on_output` is called with each status line for progress reporting.
    Returns (success, log_text).
    """
    tectonic_path = _find_tectonic()
    if tectonic_path is None:
        return False, "tectonic is not installed"

    import tempfile
    workdir = Path(tempfile.mkdtemp(prefix="khervedoc-bundle-"))

    # Packages every kherveDOC document may need.
    _COMMON_PACKAGES = r"""\usepackage{amsmath,amssymb,amsfonts,amsthm}
\usepackage{graphicx,xcolor,float,multicol}
\usepackage[a4paper]{geometry}
\usepackage{setspace,hyperref}
\usepackage{booktabs,longtable,tabularx,multirow}
\usepackage{caption,subcaption}
\usepackage{listings}
\usepackage{natbib}
\usepackage{cleveref}
\usepackage{pdfpages}
\usepackage{fancyhdr,titlesec,enumitem,parskip}
\usepackage{textcomp,fontenc}
\usepackage{mathtools,bm,siunitx}
\usepackage{tikz}
\usepackage{algorithm,algpseudocode}
\usepackage[normalem]{ulem}
\usepackage[colorinlistoftodos]{todonotes}
\usepackage{times,courier,helvet,charter,libertine}
"""
    _BODY = r"""\begin{document}
Hello $E=mc^2$.
\end{document}
"""

    # Each document class that kherveDOC's template dropdown offers.
    # Some need special options or cannot load the common package set.
    _CLASS_DOCS: list[tuple[str, str]] = [
        # Standard
        ("article", rf"\documentclass{{article}}" "\n" + _COMMON_PACKAGES + _BODY),
        ("report", rf"\documentclass{{report}}" "\n" + _COMMON_PACKAGES + _BODY),
        ("book", rf"\documentclass{{book}}" "\n" + _COMMON_PACKAGES + _BODY),
        ("letter", r"\documentclass{letter}" "\n"
         r"\begin{document}\begin{letter}{To}\opening{Hi}\closing{Bye}"
         r"\end{letter}\end{document}" "\n"),
        ("beamer", r"\documentclass{beamer}" "\n"
         r"\begin{document}\begin{frame}\frametitle{Hi}Hello\end{frame}"
         r"\end{document}" "\n"),
        ("memoir", rf"\documentclass{{memoir}}" "\n" + _COMMON_PACKAGES + _BODY),
        # KOMA-Script
        ("scrartcl", rf"\documentclass{{scrartcl}}" "\n" + _COMMON_PACKAGES + _BODY),
        ("scrreprt", rf"\documentclass{{scrreprt}}" "\n" + _COMMON_PACKAGES + _BODY),
        ("scrbook", rf"\documentclass{{scrbook}}" "\n" + _COMMON_PACKAGES + _BODY),
        ("scrlttr2", r"\documentclass{scrlttr2}" "\n"
         r"\begin{document}\begin{letter}{To}\opening{Hi}\closing{Bye}"
         r"\end{letter}\end{document}" "\n"),
        # Journal / conference
        ("elsarticle", r"\documentclass{elsarticle}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        ("IEEEtran", r"\documentclass{IEEEtran}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        ("revtex4-2", r"\documentclass{revtex4-2}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        ("achemso", r"\documentclass{achemso}" "\n"
         r"\title{T}\author{A}\begin{document}Hello\end{document}" "\n"),
        ("amsart", rf"\documentclass{{amsart}}" "\n" + _COMMON_PACKAGES + _BODY),
        ("llncs", r"\documentclass{llncs}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        ("acmart", r"\documentclass{acmart}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        ("svjour3", r"\documentclass{svjour3}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        ("sn-jnl", r"\documentclass{sn-jnl}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        ("mnras", r"\documentclass[fleqn,usenatbib]{mnras}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        ("aa", r"\documentclass{aa}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        # Thesis / long-form
        ("tufte-handout", r"\documentclass{tufte-handout}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        ("tufte-book", r"\documentclass{tufte-book}" "\n"
         r"\begin{document}Hello $E=mc^2$.\end{document}" "\n"),
        # Book
        ("amsbook", rf"\documentclass{{amsbook}}" "\n" + _COMMON_PACKAGES + _BODY),
        # Social-science / humanities
        ("apa7", r"\documentclass{apa7}" "\n"
         r"\title{T}\author{A}\begin{document}Hello\end{document}" "\n"),
        # CV / résumé
        ("moderncv", r"\documentclass{moderncv}" "\n"
         r"\moderncvstyle{classic}\name{A}{B}"
         r"\begin{document}\makecvtitle\end{document}" "\n"),
        ("europasscv", r"\documentclass{europasscv}" "\n"
         r"\begin{document}Hello\end{document}" "\n"),
        # Poster
        ("tikzposter", r"\documentclass{tikzposter}" "\n"
         r"\title{T}\author{A}\institute{I}"
         r"\begin{document}\maketitle"
         r"\begin{columns}\column{0.5}"
         r"\block{B}{Hello}\end{columns}\end{document}" "\n"),
        ("a0poster", r"\documentclass{a0poster}" "\n"
         r"\begin{document}Hello\end{document}" "\n"),
        # Exam
        ("exam", r"\documentclass{exam}" "\n"
         r"\begin{document}\begin{questions}"
         r"\question Why?\end{questions}\end{document}" "\n"),
        # Standalone
        ("standalone", r"\documentclass{standalone}" "\n"
         r"\usepackage{tikz}\begin{document}"
         r"\begin{tikzpicture}\draw(0,0)--(1,1);\end{tikzpicture}"
         r"\end{document}" "\n"),
    ]

    all_log: list[str] = []
    failed: list[str] = []
    total = len(_CLASS_DOCS)

    for idx, (name, source) in enumerate(_CLASS_DOCS, 1):
        if on_output is not None:
            on_output(f"[{idx}/{total}] Caching packages for {name}\u2026")
        tex_path = workdir / f"{name}.tex"
        tex_path.write_text(source, encoding="utf-8")
        try:
            kw: dict = dict(
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace")
            if sys.platform == "win32":
                kw["creationflags"] = subprocess.CREATE_NO_WINDOW
            proc = subprocess.Popen(
                [tectonic_path,
                 "-Z", "continue-on-errors",
                 "--keep-logs",
                 "--outdir", str(workdir),
                 str(tex_path)],
                **kw)
            for line in proc.stdout:
                all_log.append(line.rstrip())
            proc.wait()
            if proc.returncode != 0:
                failed.append(name)
        except Exception as exc:
            all_log.append(f"{name}: {exc}")
            failed.append(name)

    shutil.rmtree(workdir, ignore_errors=True)
    log = "\n".join(all_log)
    if failed:
        log += f"\n\nNote: {len(failed)} classes had compile errors " \
               f"(packages were still cached): {', '.join(failed)}"
    return True, log


def _strip_images(tex_source: str) -> str:
    r"""Replace every \includegraphics with an empty framed placeholder box so
    tectonic skips image embedding entirely — much faster for drafts. The box
    is sized to the image and never prints the file path."""
    def _sub(m: re.Match) -> str:
        return _empty_image_box(m.group(2) or "")
    return _INCLUDEGRAPHICS_RE.sub(_sub, tex_source)


_COMPILE_START     = "% ===== KHERVETEX COMPILE START ====="
_COMPILE_END       = "% ===== KHERVETEX COMPILE END ====="
_NOT_COMPILE_START = "% ===== KHERVETEX NOT COMPILE START ====="
_NOT_COMPILE_END   = "% ===== KHERVETEX NOT COMPILE END ====="


def _apply_compile_range(tex_source: str) -> str:
    r"""Keep only the body between compile-range markers.

    Everything in the preamble and \begin/\end{document} is preserved.
    Body lines outside the marked range are wrapped in \iffalse...\fi
    so LaTeX skips them entirely.  If no markers are found the source
    is returned unchanged.
    """
    lines = tex_source.split("\n")
    begin_doc = end_doc = -1
    start_marker = end_marker = -1
    for i, ln in enumerate(lines):
        stripped = ln.strip()
        if stripped.startswith(r"\begin{document}"):
            begin_doc = i
        elif stripped.startswith(r"\end{document}"):
            end_doc = i
        elif stripped == _COMPILE_START:
            start_marker = i
        elif stripped == _COMPILE_END:
            end_marker = i

    if start_marker == -1 and end_marker == -1:
        return tex_source
    if begin_doc == -1 or end_doc == -1:
        return tex_source

    body_start = begin_doc + 1
    body_end = end_doc  # exclusive

    # Determine the kept range within the body
    keep_from = start_marker + 1 if start_marker >= body_start else body_start
    keep_to = end_marker if end_marker > body_start else body_end

    result: list[str] = []
    # Preamble + \begin{document}
    result.extend(lines[:body_start])
    # Before the kept range → hide
    before = lines[body_start:keep_from]
    if any(ln.strip() for ln in before):
        result.append(r"\iffalse")
        result.extend(before)
        result.append(r"\fi")
    # Kept range
    result.extend(lines[keep_from:keep_to])
    # After the kept range → hide
    after = lines[keep_to:body_end]
    if any(ln.strip() for ln in after):
        result.append(r"\iffalse")
        result.extend(after)
        result.append(r"\fi")
    # \end{document} and anything after
    result.extend(lines[end_doc:])
    return "\n".join(result)


def _apply_not_compile_ranges(tex_source: str) -> str:
    r"""Hide content between each NOT COMPILE START/END marker pair.

    Multiple pairs are supported. Content between each pair is wrapped
    in \iffalse...\fi. Unpaired markers are ignored.
    """
    lines = tex_source.split("\n")
    # Collect all paired ranges
    starts: list[int] = []
    ends: list[int] = []
    for i, ln in enumerate(lines):
        stripped = ln.strip()
        if stripped == _NOT_COMPILE_START:
            starts.append(i)
        elif stripped == _NOT_COMPILE_END:
            ends.append(i)
    if not starts or not ends:
        return tex_source
    # Match each start with the nearest following end
    pairs: list[tuple[int, int]] = []
    used_ends: set[int] = set()
    for s in starts:
        for e in ends:
            if e > s and e not in used_ends:
                pairs.append((s, e))
                used_ends.add(e)
                break
    if not pairs:
        return tex_source
    # Build result, wrapping each pair in \iffalse..\fi
    result: list[str] = []
    prev = 0
    for s, e in sorted(pairs):
        result.extend(lines[prev:s])
        result.append(r"\iffalse")
        result.extend(lines[s:e + 1])
        result.append(r"\fi")
        prev = e + 1
    result.extend(lines[prev:])
    return "\n".join(result)


def compile_tex(
    tex_source: str,
    workdir: Path,
    basename: str = "document",
    source_dir: Path | None = None,
    skip_images: bool = False,
    use_compile_range: bool = False,
    on_line=None,
    only_cached: bool = False,
    prefer_cached: bool = True,
    fast: bool = False,
) -> CompileResult:
    """Write `tex_source` to `workdir/basename.tex` and compile with tectonic.

    `workdir` is created if missing. Returns a CompileResult; on failure the
    `log` field contains tectonic's full output for diagnosis.

    kSlide is an offline LaTeX app, so by default (`prefer_cached=True`)
    the compile runs against tectonic's LOCAL CACHE ONLY (`--only-cached`) and
    never touches the network. The one exception is self-healing: if the
    offline pass fails *because a package/font isn't cached yet* (e.g. a
    brand-new install whose warm-up hasn't finished, or a just-imported theme),
    we retry once with the network to fetch it — after which it stays cached
    and every later compile is offline again. A plain LaTeX error (a typo in
    the source) is NOT a missing resource, so it fails fast with no network
    round-trip. Set `prefer_cached=False` to always allow the network (used by
    the warm-up, which exists precisely to download); `only_cached=True` forces
    strict offline with no fallback (used by the cache-warmth probes).

    `source_dir`, when supplied, is the directory of the user's original
    document. It's added to TEXINPUTS so relative \\includegraphics paths
    (e.g. `Images/foo.png` next to the .tex) resolve even though we
    compile in a temp `workdir`. We also pass `-Z continue-on-errors`
    so a single missing image doesn't halt the whole preview — tectonic
    still emits the PDF with a "?" placeholder where the image would go.
    """
    workdir.mkdir(parents=True, exist_ok=True)
    # Copy auxiliary TeX files (.cls, .sty, .bst, .bib) from source_dir
    # into workdir so tectonic can find them — tectonic's bundle system
    # doesn't always honour TEXINPUTS for custom class files.
    if source_dir is not None and Path(source_dir).is_dir():
        for ext in ("*.cls", "*.sty", "*.bst", "*.bib"):
            for f in Path(source_dir).glob(ext):
                dest = workdir / f.name
                if not dest.exists():
                    shutil.copy2(f, dest)
        # Copy subdirectories (Fonts/, Images/, etc.) so relative paths
        # inside .cls files (e.g. ./Fonts/Lato/Lato-Regular) resolve.
        for child in Path(source_dir).iterdir():
            if child.is_dir() and not child.name.startswith("."):
                dest = workdir / child.name
                if not dest.exists():
                    shutil.copytree(child, dest)
    # User-imported theme/style files (e.g. a beamertheme<X>.sty pulled
    # from an Overleaf template) live in the style dirs; copy them in too,
    # since tectonic can't be trusted to honour TEXINPUTS for them. A
    # newer user copy replaces a stale workdir one.
    from . import style_manager
    for sd in style_manager.all_style_dirs():
        for f in sd.glob("*.sty"):
            dest = workdir / f.name
            if not dest.exists() or f.stat().st_mtime > dest.stat().st_mtime:
                shutil.copy2(f, dest)
        # kSlide divergence: an imported beamer theme (e.g. an
        # Overleaf zip) brings its logos / backgrounds, often in a
        # subfolder its .sty points at (\includegraphics{logos/x.png}).
        for f in sd.iterdir():
            dest = workdir / f.name
            if f.name.startswith(".") or dest.exists():
                continue
            if f.is_dir():
                shutil.copytree(f, dest)
            elif f.suffix.lower() in _THEME_ASSET_EXTS:
                shutil.copy2(f, dest)
    if skip_images:
        tex_source = _strip_images(tex_source)
    else:
        tex_source = _rewrite_includegraphics(tex_source, source_dir)
        if fast:
            tex_source = lossless_pictures(tex_source)
    if use_compile_range:
        tex_source = _apply_compile_range(tex_source)
        tex_source = _apply_not_compile_ranges(tex_source)
    tex_path = workdir / f"{basename}.tex"
    tex_path.write_text(tex_source, encoding="utf-8")

    tectonic_path = _find_tectonic()
    if tectonic_path is None:
        return CompileResult(
            ok=False,
            pdf_path=None,
            log="",
            error="tectonic is not installed or not on PATH. "
                  "Install it from https://tectonic-typesetting.github.io/",
        )

    env = os.environ.copy()
    # Build TEXINPUTS: source_dir (document's folder), then user styles,
    # then bundled styles, then tectonic's defaults.
    sep = ";" if os.name == "nt" else ":"
    texinputs_parts: list[str] = []
    if source_dir is not None and Path(source_dir).is_dir():
        texinputs_parts.append(str(Path(source_dir)))
    from . import style_manager
    for sd in style_manager.all_style_dirs():
        texinputs_parts.append(str(sd))
    if texinputs_parts:
        existing = env.get("TEXINPUTS", "")
        env["TEXINPUTS"] = sep.join(texinputs_parts) + sep + existing

    def _attempt(cache_only: bool) -> CompileResult:
        # A cache-only compile takes seconds; one that may download has to
        # allow for fetching the format and dozens of packages on a slow
        # line the first time (well over two minutes on a fresh install).
        limit = 120 if cache_only else 900
        cmd = [
            tectonic_path,
            "-Z", "continue-on-errors",
            "--keep-logs",
            "--synctex",
            "--outdir", str(workdir),
        ]
        if cache_only:
            # Compile using ONLY tectonic's local cache — never the network.
            cmd.append("--only-cached")
        if fast:
            # As kTeX: one pass, reusing the last compile's .aux kept in the
            # (persistent) workdir; a second pass only when LaTeX asks.
            cmd += ["-r", "0", "--keep-intermediates"]
        cmd.append(str(tex_path))
        if on_line is not None:
            # Streaming mode: read tectonic's output line by line so the caller
            # can report live progress (e.g. "downloading …" the first time).
            import threading
            popen_kw: dict = dict(
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace", env=env)
            if sys.platform == "win32":
                popen_kw["creationflags"] = subprocess.CREATE_NO_WINDOW
            try:
                sproc = subprocess.Popen(cmd, **popen_kw)
            except OSError as exc:
                return CompileResult(False, None, "", f"tectonic failed: {exc}")
            lines: list[str] = []
            timed_out = {"v": False}

            def _watch():
                try:
                    sproc.wait(timeout=max(limit, 180))
                except subprocess.TimeoutExpired:
                    timed_out["v"] = True
                    sproc.kill()

            watcher = threading.Thread(target=_watch, daemon=True)
            watcher.start()
            for raw in sproc.stdout:
                ln = raw.rstrip("\n")
                lines.append(ln)
                try:
                    on_line(ln)
                except Exception:
                    pass
            sproc.wait()
            watcher.join(timeout=1)
            returncode = sproc.returncode
            log = "\n".join(lines)
            if timed_out["v"]:
                return CompileResult(False, None, log,
                                     f"tectonic timed out after {max(limit, 180)}s")
            pdf_path = workdir / f"{basename}.pdf"
            if returncode == 0 and pdf_path.exists():
                return CompileResult(True, pdf_path, log, None)
            return CompileResult(
                ok=False, pdf_path=pdf_path if pdf_path.exists() else None,
                log=log, error=f"tectonic exited with code {returncode}")

        try:
            kw: dict = dict(capture_output=True, text=True, encoding="utf-8",
                            errors="replace", timeout=limit, env=env)
            if sys.platform == "win32":
                kw["creationflags"] = subprocess.CREATE_NO_WINDOW
            proc = subprocess.run(cmd, **kw)
        except subprocess.TimeoutExpired:
            return CompileResult(False, None, "",
                                 f"tectonic timed out after {limit}s")

        log = (proc.stdout or "") + (proc.stderr or "")
        pdf_path = workdir / f"{basename}.pdf"
        if proc.returncode == 0 and pdf_path.exists():
            return CompileResult(True, pdf_path, log, None)

        return CompileResult(
            ok=False,
            pdf_path=pdf_path if pdf_path.exists() else None,
            log=log,
            error=f"tectonic exited with code {proc.returncode}",
        )

    if fast:
        _plain_attempt = _attempt

        def _attempt(cache_only: bool) -> CompileResult:  # noqa: F811
            r = _plain_attempt(cache_only)
            for _ in range(2):              # as kTeX: at most two reruns
                if not wants_rerun(r.log):
                    break
                r = _plain_attempt(cache_only)
            return r

    # Strict offline: cache only, no network fallback (cache-warmth probes).
    if only_cached:
        return _attempt(cache_only=True)
    # Explicit network mode: the warm-up passes this to actually download.
    if not prefer_cached:
        return _attempt(cache_only=False)
    # Offline-first (the default for every in-app compile): try the local
    # cache; only reach for the network if the failure is a missing package
    # tectonic could fetch — not an ordinary LaTeX error in the source.
    res = _attempt(cache_only=True)
    # A missing package / font / TikZ library can still leave a PDF
    # (continue-on-errors), drawn without it — so "ok" alone isn't enough.
    if not _log_wants_network(res.log):
        return res
    if on_line is not None:
        try:
            on_line("note: a package isn't in the offline cache yet — "
                    "fetching it once from the network…")
        except Exception:
            pass
    online = _attempt(cache_only=False)
    # Offline with no network: keep the PDF we already have.
    return res if res.ok and not online.ok else online


# ======================= Typst compiler =======================

_TYPST_IMAGE_RE = re.compile(r'image\("([^"]+)"')


def _find_typst() -> str | None:
    """Locate the typst binary, falling back to common install locations
    that may not be on PATH yet (winget, cargo, scoop)."""
    found = shutil.which("typst")
    if found:
        return found
    candidates = [
        Path.home() / "bin" / "typst.exe",
        Path.home() / "bin" / "typst",
        Path.home() / ".cargo" / "bin" / "typst.exe",
        Path.home() / ".cargo" / "bin" / "typst",
        Path.home() / "scoop" / "shims" / "typst.exe",
    ]
    # winget installs into a versioned package dir
    winget_base = (Path.home() / "AppData" / "Local" / "Microsoft"
                   / "WinGet" / "Packages")
    if winget_base.is_dir():
        for pkg_dir in winget_base.glob("Typst.Typst_*"):
            for exe in pkg_dir.rglob("typst.exe"):
                candidates.append(exe)
    for c in candidates:
        if c.exists():
            return str(c)
    return None


def typst_available() -> bool:
    return _find_typst() is not None


def _rewrite_typst_images(typ_source: str, source_dir: Path | None) -> str:
    """Resolve relative image paths in Typst source to absolute."""
    def _sub(m: re.Match) -> str:
        path = m.group(1)
        p = Path(path)
        if p.is_absolute():
            if p.exists():
                return m.group(0)
            return f'rect(width: 100%, height: 2cm, stroke: 1pt, inset: 4pt)[missing: {path}]'
        if source_dir is None:
            return f'rect(width: 100%, height: 2cm, stroke: 1pt, inset: 4pt)[missing: {path}]'
        resolved = (source_dir / path).resolve()
        if not resolved.exists():
            return f'rect(width: 100%, height: 2cm, stroke: 1pt, inset: 4pt)[missing: {path}]'
        abs_path = str(resolved).replace("\\", "/")
        return f'image("{abs_path}"'
    return _TYPST_IMAGE_RE.sub(_sub, typ_source)


def _strip_typst_images(typ_source: str) -> str:
    """Replace image() calls with placeholder rects for fast drafts."""
    def _sub(m: re.Match) -> str:
        path = m.group(1).replace("\\", "/")
        return f'rect(width: 100%, height: 2cm, stroke: 0.5pt, inset: 4pt)[{path}]'
    return _TYPST_IMAGE_RE.sub(_sub, typ_source)


_TYPST_COMPILE_START     = "// ===== KHERVETEX COMPILE START ====="
_TYPST_COMPILE_END       = "// ===== KHERVETEX COMPILE END ====="
_TYPST_NOT_COMPILE_START = "// ===== KHERVETEX NOT COMPILE START ====="
_TYPST_NOT_COMPILE_END   = "// ===== KHERVETEX NOT COMPILE END ====="


def _apply_typst_compile_range(typ_source: str) -> str:
    """Keep only content between compile-range markers in Typst source.

    Uses /* ... */ block comments to hide excluded content.
    Typst has no preamble/document boundary like LaTeX, so markers
    apply to the whole file — #set rules before the first marker are
    always kept.
    """
    lines = typ_source.split("\n")
    start_marker = end_marker = -1
    for i, ln in enumerate(lines):
        stripped = ln.strip()
        if stripped == _TYPST_COMPILE_START:
            start_marker = i
        elif stripped == _TYPST_COMPILE_END:
            end_marker = i
    if start_marker == -1 and end_marker == -1:
        return typ_source

    # Find where #set rules end (preamble-equivalent)
    preamble_end = 0
    for i, ln in enumerate(lines):
        stripped = ln.strip()
        if stripped.startswith("#set ") or stripped.startswith("#show ") or stripped == "":
            preamble_end = i + 1
        else:
            break

    keep_from = start_marker + 1 if start_marker >= preamble_end else preamble_end
    keep_to = end_marker if end_marker > preamble_end else len(lines)

    result: list[str] = []
    result.extend(lines[:preamble_end])
    before = lines[preamble_end:keep_from]
    if any(ln.strip() for ln in before):
        result.append("/*")
        result.extend(before)
        result.append("*/")
    result.extend(lines[keep_from:keep_to])
    after = lines[keep_to:]
    if any(ln.strip() for ln in after):
        result.append("/*")
        result.extend(after)
        result.append("*/")
    return "\n".join(result)


def _apply_typst_not_compile_ranges(typ_source: str) -> str:
    """Hide content between NOT COMPILE marker pairs using /* ... */."""
    lines = typ_source.split("\n")
    starts: list[int] = []
    ends: list[int] = []
    for i, ln in enumerate(lines):
        stripped = ln.strip()
        if stripped == _TYPST_NOT_COMPILE_START:
            starts.append(i)
        elif stripped == _TYPST_NOT_COMPILE_END:
            ends.append(i)
    if not starts or not ends:
        return typ_source
    pairs: list[tuple[int, int]] = []
    used_ends: set[int] = set()
    for s in starts:
        for e in ends:
            if e > s and e not in used_ends:
                pairs.append((s, e))
                used_ends.add(e)
                break
    if not pairs:
        return typ_source
    result: list[str] = []
    prev = 0
    for s, e in sorted(pairs):
        result.extend(lines[prev:s])
        result.append("/*")
        result.extend(lines[s:e + 1])
        result.append("*/")
        prev = e + 1
    result.extend(lines[prev:])
    return "\n".join(result)


def compile_typst(
    typ_source: str,
    workdir: Path,
    basename: str = "document",
    source_dir: Path | None = None,
    skip_images: bool = False,
    use_compile_range: bool = False,
) -> CompileResult:
    """Write Typst source to workdir and compile with typst CLI."""
    workdir.mkdir(parents=True, exist_ok=True)
    if skip_images:
        typ_source = _strip_typst_images(typ_source)
    else:
        typ_source = _rewrite_typst_images(typ_source, source_dir)
    if use_compile_range:
        typ_source = _apply_typst_compile_range(typ_source)
        typ_source = _apply_typst_not_compile_ranges(typ_source)
    typ_path = workdir / f"{basename}.typ"
    typ_path.write_text(typ_source, encoding="utf-8")

    typst_path = _find_typst()
    if typst_path is None:
        return CompileResult(
            ok=False,
            pdf_path=None,
            log="",
            error="typst is not installed or not on PATH. "
                  "Install it from https://typst.app/",
        )

    pdf_path = workdir / f"{basename}.pdf"
    try:
        cmd = [typst_path, "compile", str(typ_path), str(pdf_path)]
        kw: dict = dict(capture_output=True, text=True, encoding="utf-8",
                        errors="replace", timeout=120)
        if sys.platform == "win32":
            kw["creationflags"] = subprocess.CREATE_NO_WINDOW
        proc = subprocess.run(cmd, **kw)
    except subprocess.TimeoutExpired:
        return CompileResult(False, None, "", "typst timed out after 120s")

    log = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode == 0 and pdf_path.exists():
        return CompileResult(True, pdf_path, log, None)

    return CompileResult(
        ok=False,
        pdf_path=pdf_path if pdf_path.exists() else None,
        log=log,
        error=f"typst exited with code {proc.returncode}",
    )


@dataclass
class RenderedPage:
    width: int
    height: int
    stride: int      # bytes per row
    rgb: bytes       # raw RGB888 samples


def render_pdf_pages(pdf_path: Path, dpi: int = 144) -> list[RenderedPage]:
    """Rasterize a PDF into RGB pixel buffers (one per page).

    Uses PyMuPDF (`pymupdf`). Caller wraps each buffer with QImage using
    Format_RGB888 and the supplied stride.
    """
    import pymupdf  # lazy import — non-GUI code paths skip the dependency

    pages: list[RenderedPage] = []
    with pymupdf.open(pdf_path) as pdf:
        zoom = dpi / 72.0
        matrix = pymupdf.Matrix(zoom, zoom)
        for page in pdf:
            pix = page.get_pixmap(matrix=matrix, alpha=False)
            pages.append(RenderedPage(
                width=pix.width,
                height=pix.height,
                stride=pix.stride,
                rgb=bytes(pix.samples),
            ))
    return pages
