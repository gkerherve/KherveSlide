# kSlide User Guide

kSlide is a slide designer that works like PowerPoint: you drag, resize
and stack text, pictures and shapes freely on a slide. Behind the
scenes your presentation is written as LaTeX **beamer** and compiled to
a PDF, so you get PowerPoint's ease with LaTeX's typesetting: real
equations, consistent themes, and a PDF that looks the same on every
computer.

Press **F1** at any time to open this guide. The list of headings on the
left jumps to a section; the search box finds a word.

## If you know PowerPoint

Most things are where you expect them:

| In PowerPoint | In kSlide |
|---------------|-----------|
| The coloured title bar with AutoSave, Save, Undo | The same, at the top of the window |
| File (backstage) | **File** tab: Home, New, Open, Info, Save, Save As, Print, Share, Export, Close |
| Home, Insert, Draw, Design, Slide Show, Review, View, Help | The same tabs, button for button where possible |
| Slide thumbnails at the left | The **compiled PDF** at the left: click a page to edit that slide |
| Normal / Slide Sorter / Slide Master | View ▸ Presentation Views and Master Views |
| Format Painter, Quick Styles, Shape Fill / Outline | Home ▸ Clipboard and Drawing, Draw ▸ Shape Styles |
| Smart guides while dragging | The same: page edges and centre, other boxes' edges and centres |

What is new: the **Math**, **Science** and **Office** tabs (kTeX's
elements), the **Compile** and **History** tabs, and the small
**padlock** on each box that says whether you place it or LaTeX does.

## Getting started

### The Welcome page

When kSlide starts, the Welcome page covers the window, like
PowerPoint's start screen:

- **The orange rail** at the left: **Home**, **New**, **Open** and
  **Back** (to the presentation that was open, also `Esc`).
- **Search** — finds a template, an example or a recent file by name.
- **Themes** — a row of pictures: **Blank Presentation**, the templates
  and the example presentations. **More themes →** shows them all.
- **Recommended** — the presentation you last edited, one click away.
- **Recents** — a table of your recent presentations with when you last
  opened them. Click one to open it.
- **How do you want to work?** — see *Ways of working* below.
- **Cancel** / **Create** — choose a theme or template, then Create.

Untick *Show this page when kSlide starts* to skip it. The **? ▾** menu
at the right of the ribbon (or Help ▸ Welcome) brings it back.

You can also open a presentation by **dragging a `.kslide` file onto the
window**; a `.pptx` dropped the same way is imported.

### Ways of working

| Mode | What you see | Shortcut |
|------|--------------|----------|
| **Visual + PDF side by side** | The compiled PDF at the left, the slide you edit beside it, updated as you work. | `Ctrl+4` |
| **Visual + PDF in its own window** | The PDF and console in a separate window (put it on a second screen). Close it to dock it back. | `Ctrl+5` |
| **Visual only** | Just the slides and the editor, like PowerPoint. Nothing compiles while you work. | `Ctrl+6` |

Switch at any time from the **View** tab.

## The window

### The title bar

The orange bar at the top is PowerPoint's (on a Mac it is the window's
own title bar, beside the close / minimise / zoom buttons).

At the left:

- **AutoSave** — when on, the presentation is saved a few seconds after
  each change.
- **Home** (back to the Welcome page), **Save**, **Undo**, **Redo** and
  **···** for more commands.
- The **Overleaf** switch and **Sync** (see *Overleaf*).

In the middle: the presentation's name and the version of kSlide.

At the right:

- **Comments** — opens the Comments pane.
- **Send feedback**, and the **coffee mug** (Buy me a coffee).
- **Editing ▾** — the mode:
  - *Editing*: as usual.
  - *Reviewing*: the slides are locked, comments stay open.
  - *Viewing*: read only.
- **Share ▾** — Overleaf, send a copy, export.
- The round **search** button — **Search tools**: type what you want
  ("bullets", "theme", "print"); every ribbon button is listed with its
  *Tab ▸ Group*. `Enter` opens the tab and runs the command.

### The ribbon

The tabs, from left to right: **File**, **Home**, **Insert**, **Math**,
**Science**, **Office**, **Draw**, **Design**, **Slide Show**,
**Review**, **Compile**, **History**, **View** and **Help**. Selecting a
shape, picture, table or element adds its own tab (Shape Format,
Picture Format, Table Design, Timeline, Chart Design…), as PowerPoint
does.

The icons at the right end of the tab row:

- **Visual**, **Code**, **Console** — the three views (see below).
- **Compile** (compile now) and **Auto-compile** (on / off).
- **? ▾** — *User guide* (`F1`), *Keyboard shortcuts*, *Welcome page*,
  *Check for updates*, *About kSlide*.
- The **Settings** gear — the **Preferences** window: *General*,
  *View*, *Proofing*, *Save*, *Overleaf*, *User Information* and
  *Updates*.

Hover over any button for its help: what it does, how to use it, and
what it becomes in the PDF.

On macOS the menu bar at the top of the screen repeats the ribbon's
commands as classic menus: **File**, **Edit**, **View**, **Slide**,
**Insert**, the **Compiler** menu (compile, auto-compile, packages), the
**Slideshow** menu (present the PDF full screen or in presenter view),
the **Git** menu (version history), **AI** and **Help**.

### The PDF frame and the slide area

- **The left frame is the compiled PDF**, on a grey desk. It scrolls
  smoothly; **click a page to edit that slide**. The slide you are
  editing is outlined in orange, and choosing a slide scrolls the PDF to
  it. Before anything is compiled (or in Visual only) it shows slide
  thumbnails instead; drag them to reorder.
- **The divider** between the frame and the slide: drag it to make the
  PDF bigger, or click the small arrow in its middle to fold the frame
  away and back (`Ctrl+B`, View ▸ Show the PDF).
- **The slide area** (light grey) holds the slide you are editing. It is
  drawn to look like the PDF: same fonts, the theme's colours, footer
  and bullets.
- **Views** (View ▸ Views, or the corner icons): **Visual** is the slide
  editor; **Code** is the live beamer source of the whole presentation;
  **Console** is the LaTeX log of the last compile — look here when the
  PDF does not appear.
- **Detach PDF** (`Ctrl+5`) shows the full PDF viewer in its own window.
- **The status bar**, as in PowerPoint: *Recent files* at the left,
  *Slide 3 of 12*, the views, the **slideshow** button, the zoom and,
  at the right end, the **Light / Dark** switch.

### Normal, Slide Sorter and Slide Master

- **Normal** — one slide in the Visual editor.
- **Slide Sorter** — every slide as a mini page. Click to go to a
  slide, double-click to edit it, drag to reorder, right-click for the
  slide menu.
- **Slide Master** — the template behind every slide. A logo, line,
  text or picture put on it shows on all slides, behind their own
  content. An orange bar says you are in the master; **Close Master
  View** goes back.

## File: the backstage

The **File** tab covers the window under the title bar, as in
PowerPoint. `Esc` or the ← arrow goes back to the slides.

- **Home** — new, and your recent presentations.
- **New** — Blank Presentation and a picture of every template and
  example presentation.
- **Open** — browse, recent files, Import PowerPoint, an Overleaf .zip.
- **Info** — where it is saved, number of slides, theme, Overleaf link.
- **Save** (`Ctrl+S`) and **Save As** (`Ctrl+Shift+S`).
- **Print** — see *Printing*.
- **Share** — Overleaf, send a copy.
- **Export** — PDF, PowerPoint, LaTeX, Overleaf .zip.
- **Close**.

A presentation is saved as a `.kslide` file, with a `.tex` copy beside
it.

## Slides

- **Add a slide**: Home ▸ **New Slide** (its arrow offers the layouts,
  with a picture of each).
- **Layout** applies a layout; **Reset** puts the placeholders back
  where the layout has them; **Section** starts a section (beamer's
  `\section`).
- **Right-click a slide** (in the PDF frame or the Slide Sorter) to add
  a slide after it, duplicate, move, hide / show or delete it.
- **Move a slide**: drag it in the Slide Sorter or the thumbnails, or
  `Ctrl+Shift+↑` / `↓`.
- **Hide a slide**: it stays in the presentation, faded, but is left out
  of the PDF and the slideshow.
- **Background**: Design ▸ **Format Background** / **Clear Background**.

## Text

- **Add a text box**: Home ▸ Drawing ▸ **Text Box**, Insert ▸ Text, or
  Draw ▸ Text Box. Click or drag on the slide.
- **Type into a box**: double-click it. Click outside it (or press
  `Esc`) when you are done. There is no properties panel: everything is
  on the ribbon.
- **Home ▸ Font**: font, size, A^ / A˅, Clear Formatting, **B** *I*
  U S, x² x₂, Character Spacing, Change Case, Highlight, Font Colour.
- **Home ▸ Paragraph**: Bullets, Numbering, list level, Line Spacing,
  Columns, alignment, Text Direction, Align Text, SmartArt.
- **Fonts**: the default is Latin Modern Sans, beamer's own font. Then
  about a hundred **LaTeX fonts** (Fira Sans, Lato, Roboto, Inter, EB
  Garamond, TeX Gyre Pagella…) that compile on any machine, Overleaf
  included, and last **this computer's fonts**, which only compile where
  they are installed. Type part of a name to find one.
- **Bullets** are PowerPoint's round “•” in the text colour. `Tab` /
  `Shift+Tab` on a bullet makes it a sub-bullet or back.
- **Maths in text**: type it between dollar signs, e.g. `$E = mc^2$`.
- **Colours** are PowerPoint's: the Office theme grid and the standard
  colours. Text left black follows the slide theme (white on dark
  themes).

## Selecting and placing objects

- A selected object has PowerPoint's look: a thin grey frame with round
  handles. Drag to move, drag a handle to resize.
- **Smart guides** appear while you move or resize: red lines when an
  edge or centre lines up with the slide or another object.
- **Select several**: drag a rectangle around them, or `Ctrl`-click
  (`⌘`-click on a Mac).

### The padlock: Locked to LaTeX or Placed freely

Every object has a small padlock badge:

- **Placed freely** (open, green) — the object lands in the PDF exactly
  where you put it. This is how every new box starts.
- **Locked to LaTeX** (closed, red) — beamer places it in the normal
  flow of the slide, as plain LaTeX would.

Click the padlock (or right-click ▸ **Lock position**) to switch. Hover
it for an explanation; the status bar says the same.

## Shapes, lines and drawing: the Draw tab

The **Draw** tab holds:

- **Drawing Tools**: **Draw** (freehand), **Line**, **Arrow**.
- **Shapes**: rectangles, ellipses, arrows, stars, callouts…, and
  **Flowchart**.
- **Text**: **Text Box** and **Edit Shape Text**.
- **Picture**.
- **Shape Styles**: **Quick Styles**, **Fill**, **Outline**.
- **Arrange**: **Group** (`Ctrl+G`), **Ungroup** (`Ctrl+Shift+G`),
  **Bring Forward**, **Send Backward** and the Arrange menu (front, back,
  align, distribute).

**Groups**: select several objects (Shift+click or drag a box round
them) and press **Group**. A selected group shows one frame round all
its objects; click any member to select the whole group and move it.

**Shapes hold text**, as in PowerPoint: double-click a shape (or Draw ▸
**Edit Shape Text**) and type. The text is centred in the shape and
moves with it.

Other tools:

- **Tables**: Insert ▸ Table — pick the size; double-click a cell to
  type. The Table Design and Layout tabs offer styles, header row, rows
  and columns. With the table selected, Home ▸ Font sets the font of the
  whole table.
- **Grid and snapping**: View ▸ Show grid (`Ctrl+'`), Snap to grid, Snap
  to objects.
- **Copy / Paste / Duplicate**: `Ctrl+C` / `Ctrl+V` / `Ctrl+D`, also
  between two kSlide windows. **Format Painter** copies the look of one
  object onto another.

## Pictures, video and drawings

- **Picture**: Insert ▸ Picture, or drag an image file onto the slide.
- **The Picture Format tab** appears when a picture is selected, as
  kTeX's Picture tab:
  - **Adjust**: **Corrections** (brightness, contrast, sharpen / soften),
    **Color** (saturation, temperature, grayscale, sepia, washout, black
    and white, duotone), **Artistic Effects**, **Transparency** (even, or
    fading from one side), **Change Picture** (another file, same place
    and look) and **Reset Picture** (back to the picture as inserted).
  - **Picture Styles**: **Picture Border** (weight, colour, dashes),
    **Picture Effects** (shadow, glow, soft edges, reflection) and
    **Picture Shape** (rectangle, rounded rectangle, oval).
  - **Arrange**: Bring Forward, Send Backward, Arrange, and **Rotate**
    (90° right or left, **Flip Vertical**, **Flip Horizontal**).
  - **Size**: **Crop** / Remove Crop, **Size** (a share of the slide
    width, fill the slide, lock the aspect ratio, or exact values in
    Size…) and **Edit Picture**.
- **Edit Picture** (double-click a picture): crop by dragging the frame,
  turn by any angle, and every effect with sliders and a live result. A
  transparent picture is shown on white. **Reset all effects** starts
  again. Your original file is never changed: effects are baked into a
  copy.
- **Video**: Insert ▸ Video — shown with a poster image; in the PDF it
  is a click-to-play link.
- **Drawing**: Insert ▸ Drawing opens the drawing editor (shapes,
  arrows, dimensions, electrical, optics, maths and labware symbols). It
  is placed as a sharp vector picture; double-click to edit it again.

## Boxes

**Insert ▸ Boxes ▸ Box** adds kTeX's coloured boxes with a title bar:
**Note** (blue), **Tip** (green), **Information** (teal), **Important**
(purple), **Warning** (orange), **Danger** (red), **Key points**
(slate), or **Custom name and colour…**. Type into a box like any text
box.

Selecting a box shows the **Box** tab (beside Shape Format):

- **Type**: switch to another kind; the text stays.
- **Style**: **Name & Colour…**, **Title…** (the words in the title
  bar), **Colour…** (frame, title bar and tint).
- **Arrange**: Bring Forward, Send Backward.
- **Box**: **Remove box** keeps the text as an ordinary text box;
  **Delete box** deletes both.

In the PDF a box is a `tcolorbox`.

## Equations and chemistry

- **Equation builder** (`Ctrl+Shift+E`): build the equation visually —
  fractions, integrals, matrices, Greek letters — or type LaTeX.
  Double-click the box to edit it.
- **Chemical reaction** (`Ctrl+Shift+R`): reactions written the mhchem
  way, e.g. `2H2 + O2 -> 2H2O`, with a live preview.
- **Chemical structure** (`Ctrl+Shift+T`): molecules drawn with chemfig
  (rings, bonds, wedges); double-click to edit.

## Elements: Math, Science and Office

kSlide has kTeX's elements, on the same ribbons as kTeX:

- **Insert ▸ Boxes, Illustrations, Elements**: checklist, spreadsheet,
  diagrams (mind map, tree, UML, folder tree), charts (quick chart,
  Gantt, gauges), pull quote, sidebar, QR code and barcode, code
  listing, rating…
- **Math**: annotated equation, algorithm, function plot, statistics,
  Venn diagram, number line, geometry, unit circle, 3D shapes…
- **Science**: 3D molecule, unit cell, reaction scheme, MO diagram,
  hazard labels, Bohr model, circuit, ray diagram, Feynman diagram,
  energy levels, and the Fields menus…
- **Office**: agenda, action items, calendar, certificate, timeline,
  progress bars, steps, risk matrix, safety signs, finance (budget, KPI
  cards, waterfall…) and business (org chart, SWOT, comparison,
  infographic…).

Clicking one opens its editor: its settings on the left, a live preview
on the right. **Insert** puts it on the slide as a sharp picture; drag
and resize it like any picture. Double-click it to change its settings.

Selecting an element opens its own tab (Timeline, Chart Design,
Checklist…): **Edit…**, its options in one click, **Colour**, **Bring
Forward / Send Backward**, **Delete** and **Close**. A chart's title is
set there too (Chart Design ▸ Chart Title…). Every change can be undone.

## Flowcharts

The **Flowchart** builder (`Ctrl+Shift+F`, Draw ▸ Flowchart) builds a
LaTeX (TikZ) flowchart by clicking:

- **Click a shape** in the palette — start / end, process, decision,
  input / output, document, data, sub-process, connector, note — to add
  it after the selected box, joined by an arrow.
- **Drag** boxes to move them (they snap to a grid); **Ctrl / ⌘-click**
  another box to draw an arrow to it; **Delete** removes the selection.
- **Edit** the text of a box or the label of an arrow (*Yes*, *No*…) in
  the panel on the right; LaTeX maths is welcome, `\\` starts a new line.
- **Arrow**, **Line** and **Curve** tools; **Arrowheads**, **Reverse
  direction**, **Leaves from** / **Arrives at** and **Bend** shape each
  link.
- **Direction** (top to bottom or left to right), **Colours**, **Tidy
  up** and **Start from** (ready-made charts).
- The preview is compiled with LaTeX — exactly what lands on the slide.
  **Show LaTeX** gives the TikZ code.

The chart is placed as a sharp picture; double-click it to edit again.
Its TikZ code is saved beside the presentation
(`figures/flowchart_001.tikz`).

## Design: themes, size and background

### Themes

kSlide has **37 slide themes**: **Light** (PowerPoint's own look:
white, black text, round bullets, a big title) and **Dark**, then
coloured themes with their own decorations — Slate, Ocean, Sunrise,
Forest, Berry, Charcoal, Mint, Sand, Midnight, Rose, Studio, Harbour,
Ember, Lagoon, Meadow, Plum, Citrus, Graphite, Coral, Arctic,
Terracotta, Emerald, Lavender, Copper, Sky, Crimson, Olive, Neon, Peach,
Navy, Steel, Sunset, Paper, Aqua and Monochrome.

- **Design ▸ Themes** shows the first few; **More Themes ▾** lists them
  all with a picture of each.
- **View ▸ Slide theme** offers the same list.
- The **Light / Dark switch** at the right end of the status bar flips
  between the two plain themes.

A theme applies to the whole presentation; `Ctrl+Z` switches back. Text
with no colour of its own follows the theme; a colour you picked stays.
Presentations made with an older kSlide open in Light (or Dark if they
had a dark background).

### Other Design settings

- **Slide Size** — 16:9, 4:3, or a custom size.
- **Format Background** / **Clear Background** — one slide's colour.
- **Frame Title** — show or hide the slide titles.
- **Navigation Symbols** — beamer's little navigation icons at the
  bottom right. They are **off** by default; switch them on here.

### Headers and footers

**Insert ▸ Header & Footer** places the date, a footer text and the
slide number where PowerPoint does, on every slide. **Double-click the
footer area** of a slide to edit it in place (the number opens Header &
Footer).

## Templates and examples

- **File ▸ New** or the Welcome page's Themes: Blank Presentation, the
  templates, and the example presentations — complete talks (pitch,
  company overview, marketing plan, thesis defence, workshop, a dark
  quarterly review, a research talk, a lecture…). Open one, see how it
  is built, change anything.
- **Save current presentation as template…** turns your presentation
  into a template.

## Compiling and the PDF

- The PDF compiles by itself shortly after each change (in the two PDF
  modes). The **Auto-compile** icon turns this on or off; **Compile**
  (`Ctrl+R`) compiles now. Both are also on the Compile tab.
- **Skip images** (Compile ▸ Options) compiles faster with placeholder
  boxes instead of pictures.
- Compile ▸ Output: **Export PDF**, **Export LaTeX**, **Export
  PowerPoint**.
- Compiling works **offline**: the installer ships the tectonic engine
  and the LaTeX packages kSlide uses. A package not in the bundle is
  downloaded the first time it is needed, then kept.

### Show in Visual, Code and PDF

Right-click to jump to the same place in another view:

- **Visual** (a box): **Show in Code** selects its text in the source;
  **Show in PDF** marks it on its page.
- **Code**: **Show in Visual** opens the box and selects the word you
  right-clicked; **Show in PDF** marks that word on the page.
- **PDF**: **Show in Visual** / **Show in Code** go to the word you
  right-clicked.

## Printing

**File ▸ Print** (`Ctrl+P`) shows the settings beside a live preview:

- **Layout**: *Full page slides* or *Handouts* with 2, 3, 4, 6 or 9
  slides per page (3 per page has lines for notes).
- **Print**: all slides, the current slide, or a list such as `1-3, 5`.
- **Colour** or **Greyscale**, a thin **frame** round each slide, and
  the **title, date and page numbers** on every page.
- **Print…** opens the system print window; **Save as PDF…** keeps the
  pages as a PDF.

What is printed is the compiled PDF; hidden slides are left out.

## Export to PowerPoint

**File ▸ Export ▸ PowerPoint (.pptx)** asks how the slides should
arrive:

- **Editable** (recommended): titles, text boxes, pictures, tables,
  shapes, lines and videos become real PowerPoint objects. The theme is
  each slide's background, so it looks like the PDF. Equations and
  pictures with effects come in as exact pictures.
- **Exact look**: every slide is one picture, identical to the PDF.

PowerPoint fonts stand in for LaTeX's Latin Modern, so a line may break
in a slightly different place.

## Slideshow

Present the compiled PDF from the **Slide Show** tab:

| Command | What happens | Shortcut |
|---------|--------------|----------|
| **Play from Start** | Full screen from slide 1. | `F5` |
| **Play from Current Slide** | Full screen from the slide you are on. | `Shift+F5` |
| **Presenter View** | The slides on the other screen; on yours, the current and next slide, a timer and the clock. | `Alt+F5` |
| **In a Window** | A resizable window with a player bar — handy in a video call. `F` toggles full screen. | |

**Speaker notes**: type what you want to say in the **Notes** pane
under the slide ("Click to add notes"). Drag the line above it to make
it taller; View ▸ **Notes** or the **Notes** button in the status bar
shows or hides it. The Presenter View shows the current slide's notes;
the audience never sees them. In the LaTeX they are beamer's `\note`.

**Monitor** chooses the screen the slides go on; a mode shows the
current slide on one screen and the next on the other.

**Set Up ▸ Rehearse Timings / Automatic slideshow** plays the slides by
themselves (kiosk, poster session): seconds per slide, once or in a
loop, full screen, window or presenter view. `S` pauses and resumes.

During the show: `→`, `Space`, `Page Down` or a click go forward; `←`,
`Page Up` or a right-click go back; `Home` / `End`; type a number and
`Enter` to jump; `B` / `W` blank the screen black / white; `Esc` ends.

## Review: spelling, comments, finding text

- Misspelt words are underlined in red; right-click one for suggestions.
  Review ▸ **Spelling** (`F7`) goes through the whole presentation; the
  language is in Preferences ▸ Proofing.
- **Comments** (Review, or the title bar) opens the Comments pane: add a
  comment to a slide, reply, resolve. Comments are kept in the `.tex` as
  LaTeX comments.
- **Find** (`Ctrl+F`, Home ▸ Editing) finds text across all slides.

## Saving and version history

- **Save** (`Ctrl+S`) writes the `.kslide` and a `.tex` copy.
  **AutoSave** (title bar) does it a few seconds after each change.
- **Every action can be undone** with `Ctrl+Z` and redone with `Ctrl+Y`
  — theme changes, element edits and Overleaf merges included.
- **History** tab — every save records a version, so you can go back:
  version history, branches, and a copy on GitHub / GitLab.

## Overleaf

A kSlide presentation is beamer LaTeX, so co-authors can work on it on
overleaf.com.

- **Set up Overleaf…** (Compile ▸ Overleaf, File ▸ Share, the ▾ beside
  the title bar's Overleaf switch, or Preferences ▸ Overleaf) — paste
  your Overleaf account's Git token (Account Settings ▸ Git Integration).
  You do this once; it is kept in your keychain.
- **Link to Overleaf project…** — paste the project's address. Each
  presentation has its own project.
- **Sync** (title bar, or Compile ▸ Overleaf) — saves, brings in what
  co-authors changed, then sends your changes.
- **The Overleaf switch** in the title bar is AutoSync: the same every
  minute (or 2, 5, 10 minutes, from its ▾).
- What comes back into the slides: slide titles, the words of text
  boxes, and pictures co-authors replaced. Other edits are reported, and
  sending asks before writing over them. If you both changed the same
  box, theirs is kept and `Ctrl+Z` brings yours back.
- **Free Overleaf plan** (no Git): File ▸ Share ▸ *Download for
  Overleaf (.zip)*, and *Get changes from an Overleaf .zip* to bring
  edits back.

## AI assistant (Claude)

**AI ▸ Connect to Claude…** lets an assistant such as Claude Desktop or
Claude Code work on the open presentation — add slides, write and lay
out content, change the theme, check each slide as a picture. Tick *Let
assistants connect*, press **Connect** next to your application and
restart it. Choose how much it may do (*Read only*, *Edit* or *Full*).
Everything it changes can be undone with `Ctrl+Z`.

## Preferences and updates

The **Settings** gear (right of the ribbon) opens Preferences:

- **General**, **View** — start-up, Welcome page, how you work.
- **Proofing** — spelling and its language.
- **Save** — AutoSave and where files go.
- **Overleaf** — your token and sync interval.
- **User Information** — your name, used as author and on comments.
- **Updates** — check for a newer kSlide on GitHub, or update
  automatically in the background (kSlide offers to restart).

**? ▾ ▸ Check for updates** checks now.

## Keyboard shortcuts

**? ▾ ▸ Keyboard shortcuts** lists them all. The main ones:

| Action | Shortcut |
|--------|----------|
| New / Open / Save / Save As | `Ctrl+N` / `Ctrl+O` / `Ctrl+S` / `Ctrl+Shift+S` |
| New window | `Ctrl+Shift+N` |
| Undo / Redo | `Ctrl+Z` / `Ctrl+Y` |
| Copy / Cut / Paste / Duplicate | `Ctrl+C` / `Ctrl+X` / `Ctrl+V` / `Ctrl+D` |
| Group / Ungroup | `Ctrl+G` / `Ctrl+Shift+G` |
| Find / Spelling | `Ctrl+F` / `F7` |
| Compile now | `Ctrl+R` |
| Print | `Ctrl+P` |
| Equation / Chemical reaction / Chemical structure | `Ctrl+Shift+E` / `Ctrl+Shift+R` / `Ctrl+Shift+T` |
| Flowchart | `Ctrl+Shift+F` |
| Move slide up / down | `Ctrl+Shift+↑` / `Ctrl+Shift+↓` |
| Fold / unfold the PDF frame | `Ctrl+B` |
| Show grid | `Ctrl+'` |
| Side by side / PDF window / Visual only | `Ctrl+4` / `Ctrl+5` / `Ctrl+6` |
| Slide show / from current slide / presenter view | `F5` / `Shift+F5` / `Alt+F5` |
| This guide | `F1` |

On a Mac, `Ctrl` is `⌘`.

## Troubleshooting

- **The PDF does not appear** — open the **Console** (corner icon or
  View ▸ Views) for the LaTeX message. A missing package is downloaded
  the first time you are online.
- **A box sits elsewhere in the PDF** — it is probably *Locked to
  LaTeX*; click its padlock to place it freely.
- **Text looks slightly different on the slide and in the PDF** — the
  PDF is the reference.
- **Nothing can be edited** — check the title bar's mode: *Reviewing*
  and *Viewing* lock the slides; choose *Editing*.
- **A font of this computer does not compile elsewhere** — pick one of
  the LaTeX fonts instead; they compile anywhere, Overleaf included.
