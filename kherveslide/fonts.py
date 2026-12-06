"""Every font a box can be set in, as PowerPoint's Font box offers.

Three kinds, in the order the Font box lists them:

* beamer's own Latin Modern — ``""`` (the presentation's default: Latin
  Modern Sans, LaTeX's standard beamer font), ``"sf"``, ``"rm"`` (Latin
  Modern Roman, the standard *article* font) and ``"tt"``;
* the LaTeX fonts — free typefaces that ship with the TeX distribution
  tectonic compiles with, so a presentation set in them compiles anywhere
  (Overleaf too). Their files come from tectonic's bundle; fontspec loads
  them by file name;
* this computer's fonts — any other name is an installed font, which
  XeTeX (tectonic's engine) finds through the system, as PowerPoint does.

Qt-free: the serializer writes the LaTeX, the canvas (``latex_fonts``)
draws the same faces."""
from __future__ import annotations

import re

#: The generic families (box ``font_family`` keys) → their label.
GENERIC = {
    "": "Latin Modern Sans (LaTeX default)",
    "sf": "Latin Modern Sans",
    "rm": "Latin Modern Roman",
    "tt": "Latin Modern Mono",
}
GENERIC_CMD = {"sf": "\\sffamily", "rm": "\\rmfamily", "tt": "\\ttfamily"}

SANS, SERIF, MONO, DISPLAY = "Sans", "Serif", "Mono", "Display"

# name -> (kind, file stem, extension, regular, bold, italic, bold italic)
# — the suffixes after the stem ("" for a style the font doesn't have).
_F = "-Regular", "-Bold", "-Italic", "-BoldItalic"
_f = "-regular", "-bold", "-italic", "-bolditalic"
_IT = "-Regular", "-Bold", "-RegularIt", "-BoldIt"
_RB = "-Regular", "-Bold", "", ""

LATEX_FONTS: dict[str, tuple] = {
    # --- sans serif
    "Alegreya Sans": (SANS, "AlegreyaSans", ".otf", *_F),
    "Andika": (SANS, "Andika", ".ttf", *_F),
    "Archivo": (SANS, "Archiv0", ".otf", *_F),
    "Arimo (Arial-like)": (SANS, "Arimo", ".ttf", *_F),
    "Cabin": (SANS, "Cabin", ".otf", *_F),
    "Cantarell": (SANS, "Cantarell", ".otf", *_RB),
    "Carlito (Calibri-like)": (SANS, "Carlito", ".ttf", *_F),
    "Chivo": (SANS, "Chivo", ".otf", *_F),
    "Clear Sans": (SANS, "ClearSans", ".ttf", *_F),
    "Cuprum": (SANS, "Cuprum", ".ttf", *_F),
    "Fira Sans": (SANS, "FiraSans", ".otf", *_F),
    "Gillius": (SANS, "GilliusADF", ".otf", *_F),
    "Go": (SANS, "Go", ".ttf", *_RB),
    "IBM Plex Sans": (SANS, "IBMPlexSans", ".otf", *_F),
    "IBM Plex Sans Condensed": (SANS, "IBMPlexSansCondensed", ".otf", *_F),
    "Inria Sans": (SANS, "InriaSans", ".otf", *_F),
    "Inter": (SANS, "Inter", ".otf", *_F),
    "Iwona": (SANS, "Iwona", ".otf", *_F),
    "Josefin Sans": (SANS, "JosefinSans", ".ttf", *_F),
    "Kp Sans": (SANS, "KpSans", ".otf", *_F),
    "Kurier": (SANS, "Kurier", ".otf", *_F),
    "Lato": (SANS, "Lato", ".ttf", *_F),
    "Libertinus Sans": (SANS, "LibertinusSans", ".otf",
                        "-Regular", "-Bold", "-Italic", ""),
    "Libre Franklin": (SANS, "LibreFranklin", ".otf", *_F),
    "Merriweather Sans": (SANS, "MerriweatherSans", ".otf", *_F),
    "Montserrat": (SANS, "Montserrat", ".otf", *_F),
    "Montserrat Alternates": (SANS, "MontserratAlternates", ".otf", *_F),
    "Mukta": (SANS, "Mukta", ".ttf", *_RB),
    "New Computer Modern Sans": (SANS, "NewCMSans10", ".otf",
                                 "-Regular", "-Bold", "-Oblique",
                                 "-BoldOblique"),
    "Noto Sans": (SANS, "NotoSans", ".ttf", *_F),
    "Nunito": (SANS, "Nunito", ".otf", *_F),
    "Open Sans": (SANS, "OpenSans", ".ttf", *_F),
    "Quattrocento Sans": (SANS, "QuattrocentoSans", ".ttf", *_F),
    "Raleway": (SANS, "Raleway", ".otf", "-Regular", "-Bold",
                "-Regular-Italic", "-Bold-Italic"),
    "Roboto": (SANS, "Roboto", ".otf", *_F),
    "Roboto Condensed": (SANS, "RobotoCondensed", ".otf", *_F),
    "Rosario": (SANS, "Rosario", ".otf", *_F),
    "Source Sans Pro": (SANS, "SourceSansPro", ".otf", *_IT),
    "TeX Gyre Adventor (Avant Garde)": (SANS, "texgyreadventor", ".otf",
                                        *_f),
    "TeX Gyre Heros (Helvetica)": (SANS, "texgyreheros", ".otf", *_f),
    "TeX Gyre Heros Condensed": (SANS, "texgyreheroscn", ".otf", *_f),
    "Universalis": (SANS, "UniversalisADFStd", ".otf", *_F),
    # --- serif
    "Alegreya": (SERIF, "Alegreya", ".otf", *_F),
    "Antykwa Toruńska": (SERIF, "AntykwaTorunska", ".otf", *_F),
    "Baskerville": (SERIF, "BaskervilleF", ".otf", *_F),
    "Berenis": (SERIF, "BerenisADFPro", ".otf", *_F),
    "Bitter": (SERIF, "Bitter", ".ttf", "-Regular", "-Bold", "-Italic", ""),
    "Caladea (Cambria-like)": (SERIF, "Caladea", ".ttf", *_F),
    "Charis SIL": (SERIF, "CharisSIL", ".ttf", *_F),
    "Cormorant Garamond": (SERIF, "CormorantGaramond", ".ttf", *_F),
    "Crimson Pro": (SERIF, "CrimsonPro", ".ttf", *_F),
    "Droid Serif": (SERIF, "DroidSerif", ".ttf", *_F),
    "EB Garamond": (SERIF, "EBGaramond", ".otf", *_F),
    "ET Book": (SERIF, "ETbb", ".otf", *_F),
    "Erewhon (Utopia)": (SERIF, "Erewhon", ".otf", *_F),
    "Garamond Libre": (SERIF, "GaramondLibre", ".otf", *_F),
    "Heuristica": (SERIF, "Heuristica", ".otf", *_F),
    "IBM Plex Serif": (SERIF, "IBMPlexSerif", ".otf", *_F),
    "Ibarra Real Nova": (SERIF, "IbarraRealNova", ".otf", *_F),
    "Inria Serif": (SERIF, "InriaSerif", ".otf", *_F),
    "Kp Roman": (SERIF, "KpRoman", ".otf", *_F),
    "Libertinus Serif": (SERIF, "LibertinusSerif", ".otf", *_F),
    "Libre Baskerville": (SERIF, "LibreBaskerville", ".ttf",
                          "-Regular", "-Bold", "-Italic", ""),
    "Libre Bodoni": (SERIF, "LibreBodoni", ".otf", *_F),
    "Libre Caslon": (SERIF, "LibreCaslonText", ".otf",
                     "-Regular", "-Bold", "-Italic", ""),
    "Merriweather": (SERIF, "Merriweather", ".otf", *_F),
    "New Computer Modern": (SERIF, "NewCM10", ".otf", *_F),
    "Noto Serif": (SERIF, "NotoSerif", ".ttf", *_F),
    "Old Standard": (SERIF, "OldStandard", ".otf", *_F),
    "Quattrocento": (SERIF, "Quattrocento", ".ttf", *_RB),
    "Roboto Slab": (SERIF, "RobotoSlab", ".otf", *_RB),
    "Source Serif Pro": (SERIF, "SourceSerifPro", ".otf", *_IT),
    "Spectral": (SERIF, "Spectral", ".ttf", *_F),
    "STIX Two": (SERIF, "STIXTwoText", ".otf", *_F),
    "Tempora": (SERIF, "Tempora", ".otf", *_F),
    "TeX Gyre Bonum (Bookman)": (SERIF, "texgyrebonum", ".otf", *_f),
    "TeX Gyre Pagella (Palatino)": (SERIF, "texgyrepagella", ".otf", *_f),
    "TeX Gyre Schola (Century)": (SERIF, "texgyreschola", ".otf", *_f),
    "TeX Gyre Termes (Times)": (SERIF, "texgyretermes", ".otf", *_f),
    "Theano Didot": (SERIF, "TheanoDidot", ".ttf", *_RB),
    "Tinos (Times-like)": (SERIF, "Tinos", ".ttf", *_F),
    "XCharter": (SERIF, "XCharter", ".otf",
                 "-Roman", "-Bold", "-Italic", "-BoldItalic"),
    # --- monospace
    "Anonymous Pro": (MONO, "AnonymousPro", ".ttf", *_F),
    "Cascadia Code": (MONO, "CascadiaCod3", ".otf", *_RB),
    "Fira Mono": (MONO, "FiraMono", ".otf", "-Regular", "-Bold",
                  "-Oblique", "-BoldOblique"),
    "Go Mono": (MONO, "GoMono", ".ttf", *_RB),
    "IBM Plex Mono": (MONO, "IBMPlexMono", ".otf", *_F),
    "Inconsolata": (MONO, "Inconsolatazi4", ".otf", *_RB),
    "Kp Mono": (MONO, "KpMono", ".otf", *_F),
    "Noto Sans Mono": (MONO, "NotoSansMono", ".ttf", *_RB),
    "Roboto Mono": (MONO, "RobotoMono", ".otf", *_F),
    "Source Code Pro": (MONO, "SourceCodePro", ".otf", *_IT),
    "TeX Gyre Cursor (Courier)": (MONO, "texgyrecursor", ".otf", *_f),
    "UM Typewriter": (MONO, "UMTypewriter", ".otf", *_F),
    # --- display and handwriting
    "Almendra": (DISPLAY, "Almendra", ".ttf", *_F),
    "Alpha Slab One": (DISPLAY, "AlphaSlabOne", ".otf", "-Regular", "", "",
                       ""),
    "Arvo": (DISPLAY, "Arvo", ".ttf", *_F),
    "Cinzel": (DISPLAY, "Cinzel", ".ttf", *_RB),
    "Comfortaa": (DISPLAY, "Comfortaa", ".ttf", *_RB),
    "Comic Neue": (DISPLAY, "ComicNeue", ".otf", "-Regular", "-Bold",
                   "-RegularItalic", "-BoldItalic"),
    "Forum": (DISPLAY, "Forum", ".otf", "-Regular", "", "", ""),
    "Lobster Two": (DISPLAY, "LobsterTwo", ".otf", *_F),
    "Marcellus": (DISPLAY, "Marcellus", ".ttf", "-Regular", "", "", ""),
    "Poiret One": (DISPLAY, "PoiretOne", ".ttf", *_RB),
}

#: What a box falls back to on the canvas while a LaTeX font's files are
#: not in tectonic's cache yet (before the first compile that uses it).
KIND_FALLBACK = {SANS: "sf", SERIF: "rm", MONO: "tt", DISPLAY: "sf"}


def is_generic(name: str) -> bool:
    return (name or "") in GENERIC


def label(name: str) -> str:
    """What the Font box shows for a box's ``font_family``."""
    return GENERIC.get(name or "", name or "")


def files(name: str) -> list[str]:
    """A LaTeX font's files (regular first), [] for any other name."""
    e = LATEX_FONTS.get(name)
    if e is None:
        return []
    _kind, stem, ext, *styles = e
    return [f"{stem}{s}{ext}" for s in styles if s]


def _clean(name: str) -> str:
    """A system font name, safe inside a LaTeX argument."""
    return re.sub(r"[{}\\%#$&^~\[\]]", "", name or "").strip()


def latex(name: str) -> str:
    """The command that sets a box in *name* (``""`` for the default)."""
    name = name or ""
    if name in GENERIC_CMD:
        return GENERIC_CMD[name]
    if name in GENERIC:
        return ""
    e = LATEX_FONTS.get(name)
    if e is not None:
        _kind, stem, ext, reg, bold, it, bi = e
        opts = [f"Extension={ext}", f"UprightFont=*{reg}"]
        if bold:
            opts.append(f"BoldFont=*{bold}")
        else:
            opts.append("AutoFakeBold=2")
        if it:
            opts.append(f"ItalicFont=*{it}")
        else:
            opts.append("AutoFakeSlant=0.2")
        if bi:
            opts.append(f"BoldItalicFont=*{bi}")
        return f"\\fontspec{{{stem}}}[{','.join(opts)}]"
    clean = _clean(name)
    return f"\\fontspec{{{clean}}}" if clean else ""


def needs_fontspec(names) -> bool:
    """True when any of *names* is a named font (LaTeX or system)."""
    return any(n and n not in GENERIC for n in names)


def is_portable(name: str) -> bool:
    """True when the font compiles on any machine (beamer's own faces and
    the LaTeX fonts), False for a font of this computer."""
    return is_generic(name) or name in LATEX_FONTS


def by_kind() -> dict[str, list[str]]:
    out: dict[str, list[str]] = {SANS: [], SERIF: [], MONO: [], DISPLAY: []}
    for name, e in LATEX_FONTS.items():
        out[e[0]].append(name)
    for v in out.values():
        v.sort(key=str.casefold)
    return out
