# CLAUDE.md — working conventions for KherveSlide

Project: KherveSlide — a dedicated WYSIWYG slide designer. **The app is
called kSlide everywhere people see it** (window title, Welcome, About,
splash, menus, messages, MCP texts, installer shortcuts, Dock/bundle
name); "KherveSlide" stays only in identifiers — the repo and updater,
QSettings keys, the per-user runtime folder, the `kherveslide` package and
the build / download file names the website links to. You drag,
resize and stack text/picture boxes freely on a slide; it produces
beamer LaTeX and compiles to PDF with tectonic. Sister project to
KherveTeX (kherveDOC); shares its look and engine but is its own app.

Stack: Python 3.12+, PySide6, tectonic (LaTeX engine).
Remote: https://github.com/gkerherve/KherveSlide

## Branching: `dev` is the working branch

All work goes on `dev`. `main` is the stable mainline that lags behind
`dev` until the user explicitly asks for a merge. Never work in a git
worktree or a throwaway branch — the user watches commits land on `dev`
in PyCharm's Git Log.

Workflow every change:
1. Confirm on `dev` (`git rev-parse --abbrev-ref HEAD` → `dev`).
2. Make the edits.
3. Run `py -m pytest tests/ -q` and verify all tests pass.
4. `git add` the specific files changed (avoid bare `git add -A`).
5. `git commit` with a HEREDOC message explaining the **why**.
6. `git push` — never skip. Report failures, don't retry destructively.

## Every message: bump the version, commit and push

After **every** message that touches the repo, set the version and end
with a commit + push to `origin/dev`. Never leave changes uncommitted.

As kTeX (since 2026-12-06, at the user's request): **the version is the
commit count.** `kherveslide/__init__.py` `__version__ = "N"` with
N = `git rev-list --count HEAD` + 1 (the commit being made); it shows as
`vN` — in the orange title bar ("kSlide vN — name"), the window title,
About, splash and the updater. `version_string()` reads the live count
from git, or the stamped `kherveslide/VERSION` in a frozen build. Every
commit subject starts with `vN: `. Commits before the switch keep their
old numbers (v0.1 to v0.184).

## Architectural invariants

- The **deck model** (`kherveslide/model.py`) is the single source of
  truth — JSON-serialisable, no Qt/LaTeX deps. The canvas, serializer
  and navigator all read/write through it. Geometry is normalized
  `0..1` fractions of the slide; z-order is list order.
- Never build beamer LaTeX outside `serializer.py`.
- Object positioning uses `textpos` (`absolute,overlay`) bound to
  `\paperwidth`/`\paperheight` so the canvas matches the PDF.
- Toolbar icons are drawn at runtime in `icons.py` with QPainter — do
  not ship PNG/SVG files (the one exception: kTeX's element icons come
  from kTeX's own icon code in `ktex/elements.js`, see below). Ribbon icons are KherveTeX's Office (Fluent) set — grey
  outlines, Office blue, one light fill, green "+" for new — ported as
  the "Office (Fluent)" section; slide-only icons (New Slide, Arrange,
  views…) follow the same style in the section after it. Never use a
  text glyph as a ribbon icon. `icons.py`, `themes.py`, `compiler.py`,
  `style_manager.py`, `preview.py`, `latex_view.py` — and the builders
  `equation_editor.py`, `math_widget.py`, `mathbox.py`, `mathlayout.py`,
  `chemistry.py`, `chemfig.py`, `drawing_dialog.py`, `paint/`,
  `khervepaint_link.py`, the `mcp_*` modules — are vendored from
  KherveTeX to keep the same look and engine; keep them in sync by hand
  when intentionally diverging.
- The light Fusion palette is intentional (the Windows dark theme made
  the icons invisible in KherveTeX).
- Tests in `tests/` cover model + serializer + templates. Any change to
  those modules must come with matching tests in the same commit.
- **Every user action must be undoable.** Undo/redo is a debounced
  snapshot history of the whole presentation (`SlideWindow._capture_state`
  pushes `deck_to_json(self.deck)`), driven from `_refresh_latex`. So any
  new action that mutates the presentation **must** funnel through the
  normal change path (`_touch_current` / `_reload_all` / `_refresh_latex`)
  so it is captured automatically — never mutate `self.deck` and repaint
  without going through one of those. Do not add a parallel "skip undo"
  path. The user-facing terminology is **"presentation"**, never "deck"
  (deck remains the internal class name only).

## kTeX's elements (Insert / Math / Science / Office)

The timeline, checklist, Gantt chart, charts, diagrams, unit cells, 3D
molecules, circuits, invoices… (~120 kinds) are **kTeX's own code**, not
a port: `packaging/vendor_ktex.py` bundles KherveTeX-React's
`src/core/widgets.ts` (+ its icons and ribbon model) with kTeX's rolldown
into `kherveslide/ktex/elements.js`, `ribbon.json` and `schema.json`
(each element's settings type, read from kTeX's TypeScript types).
`ktex_elements.py` runs the bundle in QJSEngine (PySide6.QtQml — so it
is NOT excluded from the installers; one engine per thread). Re-run the
vendor script when kTeX's elements change and commit the three files;
never edit them. `ktex_ribbon.py` builds the Math, Science and Office
tabs and Insert's Boxes / Illustrations / Elements groups from
`ribbon.json` (kTeX's labels, icons, tooltips, menus); a command that is
not an element maps to kSlide's own action (equation builder, chemistry,
chemfig, symbol, flowchart, drawing) or is left out (Word-only: page
breaks, contents, theorems…; and `PAGE_KINDS`, whole printed pages). An
element is compiled (article + geometry, then `crop_pdf` to its ink —
not standalone nor preview, which break kTeX's algorithm and TikZ's ball
shading) to `figures/<kind>_NNN.pdf`, placed as a SlidePicture, its
settings beside it in `<kind>_NNN.ktex.json`; double-click reopens
`element_editor.ElementDialog` (a form generated from schema.json + a
live preview). `offline.py` warms tectonic's cache with every element.
Selecting an element shows its own tab (`ktex_ribbon.ElementTab`: one
contextual tab rebuilt per kind, named as kTeX names it — Timeline,
Chart Design…, brought to the front as kTeX does): Edit…, kTeX's option
buttons, Colour, Arrange (kTeX's Move up/down mean document flow; on a
slide they are Bring Forward / Send Backward), Delete, Close. What each
option does comes from `ribbon.json`'s `options`, extracted by the vendor
script from kTeX's action one-liners (set / toggle / list) and its loops.
Every change compiles to a NEW `<kind>_NNN.pdf` so undo restores the old
drawing too.
On the canvas, as kTeX's page: a selected / hovered element shows its name
tag and a "×" that removes it (`PictureBoxItem._paint_ktex_chrome`); a
checklist's ticks toggle with a click and an item's words retype in place
on double-click (`ktex_elements.checklist_hits` finds them in the PDF;
`SlideWindow._toggle_check` / `_retype_check` recompile through `commit`).

## Layout

Window mirrors KherveTeX: the PowerPoint ribbon (Home, Insert, Draw,
Design, Slide Show, Review, then KherveTeX's Compile and History, View,
Help) over the Visual editor (slide thumbnails you can drag to reorder +
the live canvas). The left frame IS the compiled beamer PDF (a real
PdfPreview, `pdf_nav`): click a page to edit that slide in Visual, the
page being edited is outlined in orange, and selecting a slide scrolls
the PDF to it. There is NO PDF / Slides switch — the user wants the frame
to be just the PDF; the thumbnail list only stands in when no PDF can
exist (Visual only, no compiler, the master). The pages fit the frame's
width and the canvas re-fits on every resize, so dragging the splitter
shows the PDF bigger. The divider works like kTeX's PDF panel (on the
left instead of the right): a fold-arrow pill in its middle folds /
unfolds the frame (View > Show the PDF, Ctrl+B), dragging resizes it —
no header or strip above it. Moving / resizing a box shows PowerPoint's
smart guides (page edges and centre, other boxes' edges and centres;
`SlideScene.smart_rect`). There is no per-box padlock: Home ▸ Slides ▸ LaTeX Layout
(`Slide.free` False) lets LaTeX lay the whole slide out, each box by its
`role` (right-click ▸ Role: Title → \\frametitle, Subtitle →
\\framesubtitle, Content flows / columns, Placed freely stays put);
`model.sync_locks` derives `locked` from that. Shapes, lines and videos
are always placed where drawn. There is no PDF strip
beside the slide — the full viewer only shows in its own window (Detach
PDF, Ctrl+5). The user asked for exactly this; don't bring the strip back. As in KherveTeX there is no tab bar above the slide in
ribbon mode: View > Views switches Visual / Code (the live beamer source)
/ Console; Compile PDF, Auto-compile and ? are small icons at the right
of the tab row. Colours are PowerPoint's only (`ppt_colors.py`: Office
theme grid + standard colours for text / fill / tables; `themes.py`
holds just "PowerPoint" and "PowerPoint Dark" — the app's own look).
The SLIDE themes: **Light** (PowerPoint's look: white, black text,
round "•" bullets in the text colour, a \huge frame title, no bars),
**Dark** (#262626, white text), then accented PowerPoint-style ones the
user asked for (Slate, Ocean, Sunrise, Forest, Berry, Charcoal, Mint,
Sand, Midnight, Rose, Studio and two dozen more, 37 in all; Design >
Themes shows the first eight, More Themes ▾ all of them) — `model.SLIDE_THEMES`: colours plus one
quiet "deco" (side band, top / bottom bar, corner, frame) that
`serializer._theme_lines` draws as `\ksThemeDeco` behind every slide. No
beamer themes, colour themes, theme gallery / wizard / builder / import
— don't bring them back. Text coloured "" or #000000 follows the
theme's text colour (canvas `text_color`). Switch: Design > Themes, View
> Slide theme, and a Light / Dark switch at the right end of the status
bar (`view_bar.ThemeSwitch`). Old .kslide files map to Light (Dark when
their custom theme had a dark background). Header & Footer
(`header_footer.py`) places date / footer / slide number where
PowerPoint does (`serializer.PPT_FOOTER_SLOTS`), on every slide.

Start-up mirrors KherveTeX too: a runtime-painted splash
(`splash.py`), then the Welcome page — shown inside the window, not as a
dialog (`start_page.py`): a big blank slide in the slide area with new /
open / import, template and example cards, while the slides frame lists
recent files. It no longer asks how to work (the user removed the choice;
Visual + PDF side by side is the default). The layouts (`welcome.py`), worded as
KherveTeX: Visual + PDF side by side, Visual + PDF in its own window
(close it to dock back), or Visual only (PDF/console hidden, no
background compiles). Switch any time from View (Ctrl+4 / 5 / 6). The
user-facing name of the slide editor is "Visual", never "WYSIWYG". Help holds the Welcome page and the GitHub auto-updater
(`updater.py`, ported from KhervePlot: fast-forwards a clean checkout).
The Slideshow menu (`slideshow.py`) presents the compiled PDF — never
the Visual canvas — full screen, in a presenter view (slides on the
other screen; current + next slide, timer and clock here) or as current
+ next slide on two screens. Templates ▸ Example presentations
(`examples.py`) are complete decks built in code; the PowerPoint-style
ones (`examples_designed.py`: pitch, company overview, marketing plan,
thesis defence, workshop, dark QBR) come first and carry their design on
the slide itself — full-bleed colour, cards, no beamer bars or nav icons.
As kTeX, the status bar's left end is a "Recent files" combo. Videos never go through
LaTeX for playback: the PDF keeps a poster + file link, and
`video_player.py` (QtMultimedia — so it is NOT excluded from the
installers) plays them over the PDF page in the Slideshow
(`VideoOverlay`, from `SlideVideo.autoplay` / `loop`) and in place on the
Visual canvas (the play button, `canvas_player`).

The canvas is drawn to look like the PDF: text uses beamer's Latin
Modern faces from tectonic's cache (`latex_fonts.py`), and the theme's
own furniture (frame title, footers, numbers, background, master)
is a compiled backdrop — `serializer.serialize_backdrop` is the deck
with the objects removed, page *i* under slide *i*, followed by
"bullet probe" pages (a real itemize per size and level) from which
`bullets.py` cuts the theme's actual bullets for the canvas (probes are
black on white whatever the theme; the window tints them). Canvas text
follows TeX's spacing (first baseline = tallest glyph, fixed
baselineskip, beamer's topsep/itemsep), and px-per-pt uses beamer's real
paper height per aspect ratio (16:9 is 9 cm, not 9.6).

Above the ribbon sits PowerPoint's coloured title bar (`title_bar.py`;
on macOS it IS the window's title bar, beside the close / minimise /
zoom buttons — the native bar made transparent through the Objective-C
runtime for the hidden title / colour, and Qt 6.9+'s own
ExpandedClientAreaHint + NoTitleBarBackgroundHint for the full-size
content — never set the NSWindow style mask behind Qt's back, Qt resets
it on the next title change; on Windows 11 the native caption is
painted the same orange through DWM; re-applied on every show / state
change):
AutoSave, Home, Save, Undo, Redo and a "···" menu at the left, the
presentation's name in the middle, then at the right, as kTeX:
Comments, Send feedback, the coffee mug (Buy me a coffee, QR code), the
mode pill (Editing ▾: Editing / Reviewing — slides locked, comments
open / Viewing — read only), Share ▾ and, at the far right, a round
search button that opens Search tools (`corner.SearchPopup`: every
ribbon button with its Tab ▸ Group; Enter opens the tab and runs it).
Nothing sits between the title bar and the tabs — the user does not
want a gap there. The ribbon's right corner is icons only
(Visual, Code, Console | compile, auto-compile | ? ▾ help menu, Settings
gear) — no "Compile PDF" label, as in KherveTeX. The PDF frame's desk is
#777777 (kTeX's PDF panel), the slide area's #D1D4D8, each page with a
shadow (`desk.py`).
The slide thumbnails at the left are the compiled beamer PDF's pages
(falling back to drawn thumbnails while it is out of date). Double-click
the footer / header area on the slide to edit it in place (the number
slot opens Header & Footer). Review > Comments opens a Comments pane
(`comments_pane.py`); comments live in `Slide.comments` and are written
as `%` lines in the .tex. AutoSave writes the .kslide and .tex a few
seconds after each change, without a Git commit.

The ribbon's first tab is **File**: PowerPoint's backstage
(`backstage.py`, `Ribbon.add_file_tab` — the tab opens the view and the
ribbon stays on its tab), covering the window under the title bar: Home,
New, Open, Info, Save, Save As, Print, Share, Export, Close.

The Home tab mirrors PowerPoint's button for button: Clipboard (Paste,
Cut, Copy, Format Painter), Slides (New Slide, Layout, Reset, Section),
Font (A^/A˅, Clear Formatting, B I U S, x² x₂, Character Spacing, Change
Case, Highlight, Font Color), Paragraph (Bullets, Numbering, list level,
Line Spacing, Columns, Left/Centre/Right/Justify, Text Direction, Align
Text, SmartArt), Drawing (Picture, Shapes, Text Box, Arrange, Quick
Styles, Shape Fill, Shape Outline). The paragraph settings are
`SlideText` fields (line_spacing, char_spacing, valign, columns,
text_dir); underline / strike are ulem `\uline` / `\sout`, highlight is
`\colorbox[HTML]`; `Slide.layout` drives Reset and `Slide.section`
becomes beamer's `\section`.

Editing is in-place, PowerPoint-style — there is **no properties side
panel**. Double-click a text box to type into it (a floating editor
commits on focus-out / Escape); double-click a picture to swap the
image. Frequent text formatting (font size, bold/italic, alignment,
colours) is on a compact Format toolbar that tracks the selection;
deck/slide settings (title, author, theme, aspect, frame title,
background) live in the menus.

## The .kslide file

A .kslide is a zip (`kslide_file.py`): `presentation.json` (the deck),
`<name>.tex` (pointing at `media/`) and `media/` with every picture,
video, poster and kTeX element (+ its .ktex.json). Opening extracts the
media to the user's KherveSlide/open folder; old plain-JSON .kslide files
still open. The .kslide is the only file Save writes (no .tex beside it).

## Drawing tools (as PowerPoint)

Qt-free logic in `arrange.py` (Align / Distribute / nudge, connectors:
`SlideLine.start_to` / `end_to` = [shape uid, side], `reroute`) and
`freeform.py` (drawn shapes' `SlideShape.points`, rings split by
[-1, -1] and filled even-odd; `bake` for Edit Points); Merge Shapes in
`shape_ops.py` (QPainterPath booleans). Canvas: rotate handle, crop mode,
Shift (straight drags / proportions / 45° line ends), Ctrl-drag copies,
Scribble / Freeform drawing (`SlideView.draw_mode`), Edit Points,
`Deck.guides`. Every one ends in `_arranged` / `_touch_current`.

## Fonts (Home > Font)

`fonts.py` (Qt-free) is every font a box can use (`font_family`): ""
(the default: Latin Modern Sans, LaTeX's beamer font), sf / rm / tt,
`LATEX_FONTS` (~100 free fonts from tectonic's bundle, loaded by file name
with `\fontspec{stem}[Extension=…]` — they compile anywhere) and any other
name = an installed font (`\fontspec{Name}`). The serializer loads
`fontspec` [no-math] only when a box uses a named font. The canvas draws
LaTeX fonts from tectonic's cache (`latex_fonts.box_font`, fetched by a
tiny compile when missing) and installed fonts by name. `font_box.FontBox`
is the Font combo (sections, previews, type to find). Playfair Display is
left out: its licence forbids embedding in a PDF.

## Show in Visual / Code / PDF (as kTeX v728)

Right-click menus in all three views. `show_in.py` (Qt-free) maps a place
both ways: the serializer's `% Slide N` header gives the slide, the box's
lines found in that slide's source give the box, and inside it the word
plus its occurrence number. The PDF side reads the word under the click
by hit-testing each character's box (`PdfPreview.word_at`) and marks
words with `find_on_page`.

## Overleaf (as kTeX)

`overleaf.py` (Qt-free) + `overleaf_actions.py` (`OverleafSync`, the
window's `self.overleaf`) mirror kTeX's actions/overleaf.ts: the account's
Git token (keychain: keyring, else macOS `security`), a project link per
presentation (QSettings `overleaf/<path>`, AutoSync `#autosync`, interval
`overleaf/sync_minutes`). Send pushes `<main>.tex`, `<main>.kslide` and
the pictures (paths made project-relative); co-authors' edits are read
back by a 3-way compare against the stored base (frame titles, text-box
words, replaced pictures) and merged through `_reload_all` /
`_refresh_latex`, so they are undoable. Anything else is reported; Send
asks (AutoSync holds). Free plan: zip down / zip back. UI: title bar
(Save, .pdf, Overleaf switch + ▾, Sync), Compile ▸ Overleaf, File ▸
Share. Tests use a local bare repo as the server (`git_url` accepts
paths).

## Building a release (Windows + macOS)

Packaging mirrors KherveNoise. Both specs share `packaging/spec_common.py`
(data files, hidden imports, excludes) so the platforms cannot drift.

- Version: the commit count N (e.g. `194`), stamped into
  `kherveslide/VERSION` as `N+sha7` at build time (a frozen app has no
  `.git`; `version_string()` falls back to that file). Same number as the
  title bar.
- tectonic is bundled: `packaging/fetch_tectonic.py` downloads the official
  self-contained release binary into `build/tectonic/`. Never bundle a
  Homebrew tectonic — it links `/opt/homebrew` dylibs users don't have.
- macOS (on a Mac): `.venv/bin/pip install pyinstaller` then
  `.venv/bin/python packaging/build_macos.py` → `dist/kSlide.app` (the app
  people see is kSlide.app; its executable stays Contents/MacOS/KherveSlide)
  and `dist/KherveSlide-<ver>-macOS-<arch>.dmg`
  (+ stable `KherveSlide-macOS-<arch>.dmg`). Ad hoc signed, not notarised.
- Windows (on Windows): `python packaging/build_installer.py` → Inno installer
  `KherveSlide-Setup-<ver>.exe`, portable zip, stable `KherveSlide-Setup.exe`.
- CI builds everything from one tagged commit on `dev`:
  `git tag v<ver>` → `windows-build.yml`; `git tag macos-v<ver>` →
  `macos-build.yml` (arm64 + x86_64). Both only upload workflow artifacts;
  the GitHub release is created by hand.
- Linux (Debian / Ubuntu amd64, Raspberry Pi OS arm64), on Linux:
  `python packaging/build_deb.py` → `dist/KherveSlide_<ver>_<arch>.deb`
  (+ stable `KherveSlide-linux-<arch>.deb`). Installs to /opt/kherveslide
  with a `kherveslide` command, menu entry, icon and .kslide type; apt
  pulls the Qt runtime libraries from Depends. CI: `linux-build.yml`
  (same `v<ver>` tag as Windows), amd64 on ubuntu-22.04, arm64 on
  ubuntu-22.04-arm — it installs the .deb with apt and smoke-tests it.
- tectonic's package cache is REQUIRED in every installer:
  `fetch_tectonic.warm_cache()` builds build/tectonic_cache (every package,
  theme, font and example), the specs bundle it, and the frozen app copies
  it into the user's tectonic cache on first launch
  (`__main__._seed_tectonic_cache`; tectonic reports `<cache>/bundles`, the
  copy goes one level up). Without it a new PC could not compile at all.
- `packaging/smoke_test.py <exe>` checks VERSION, tectonic, data files,
  that the frozen app stays up, and — on an EMPTY tectonic cache — that the
  app seeds it and two example presentations compile with --only-cached.
