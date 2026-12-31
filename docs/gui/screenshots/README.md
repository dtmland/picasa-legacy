# Screenshot collection (postponed)

> **Status: not started – deliberately postponed.** This folder is reserved for a
> large, systematic set of screenshots of every window, panel, dialog, menu,
> tool state and tooltip of Picasa 3. The GUI pages in [`../`](../README.md)
> currently describe the interface from the program's resources and layout files
> and from the archived references; screenshots will turn that text into
> verifiable, pixel-accurate evidence. **No images are checked in yet.**

## Why screenshots matter

* The written GUI specification gives sizes (panel widths, margins, button
  sizes, fonts) that were derived indirectly. A screenshot taken at a known
  window size lets each number be **verified (`V`) or corrected**.
* Many states (hover, pressed, disabled, empty library, drag-and-drop, progress
  overlays) are easiest to define by example.
* Icons, bitmaps and colours can be sampled once the screenshots exist.

## Planned scope

| Area | Examples | Matching spec page |
|---|---|---|
| Library | Folder view, Timeline, Search results, Tray, Right drawer / People / Places, empty states, Folder Manager | [`../library-window.md`](../library-window.md), [`../right-drawer.md`](../right-drawer.md) |
| Editor | Basic Fixes, Tuning, Effects tabs, every tool's states, Crop presets, Text, Retouch, Red-eye | [`../editor-layout.md`](../editor-layout.md) |
| Dialogs | Options (every tab), Import, Export, Print, Email, Upload, Backup, Properties, Find | [`../dialogs.md`](../dialogs.md), [`../options-dialog.md`](../options-dialog.md) |
| Menus | Every menu and sub-menu, every context menu, disabled variants | [`../menus.md`](../menus.md), [`../context-menus.md`](../context-menus.md) |
| Outputs | Slideshow, Collage, Movie, Gift CD, Web Albums, Photo Viewer | [`../../features/`](../../features/) |
| Misc | Splash/first-run, Welcome, notifications, tooltips, error dialogs | [`../dialogs.md`](../dialogs.md) |

## Capture protocol (to be followed once work starts)

1. **Environment.** Picasa 3.9 (final release line, 3.9.141) on Windows at 100 % display
   scaling, a clean user profile and a defined sample library.
   Record OS, build, language, DPI and colour depth with every batch.
2. **Window sizes.** Capture at the default size and at the minimum size, and at
   1280×800 and 1920×1080 where the layout is elastic.
3. **Whole-window shots** are PNG with no compression artefacts and no
   cursor, except where a hover/pressed state is the subject.
4. **Annotation is separate.** Keep the pristine screenshot and put measurement
   overlays in a second file; never overwrite the original.
5. **Measurements.** For every shot, list the pixel rectangle of each control in a
   sidecar `*.json` (`name`, `x`, `y`, `w`, `h`, `parent`), so the spec's tables can be
   generated or checked mechanically.
6. **Personal data.** Use only synthetic or licensed sample photos and invented
   names; do not commit anyone's private library, paths or face data.
7. **Licensing.** Screenshots of a proprietary program are documentation of
   behaviour; keep them to what is needed for interoperability research and note
   the provenance in the sidecar.

## Naming convention

```text
<area>/<page>__<state>__<win|dpi>.png
library/folder-view__default__1280x800-100.png
editor/tuning-tab__fill-light-hover__1280x800-100.png
dialogs/options__general-tab__default-100.png
```

Lower-case, `-` inside a word group, `__` between fields. A sidecar with the same
base name and the extension `.json` holds the measurements; a `.md` file with the
same base name may hold free-text notes.

## Directory layout

```text
screenshots/
  library/
  editor/
  dialogs/
  menus/
  outputs/
  misc/
  INDEX.md          generated: image → spec page → coverage status
```

## Coverage tracking

Each GUI spec page will gain a *Screenshots* table (`element` → `file` →
`verified?`), and `INDEX.md` will be generated from those tables so that
unverified geometry is easy to find. Until then the confidence tags in the
GUI pages (`V`, `S`, `I`, `?`; see [`../../00-conventions-and-sources.md`](../../00-conventions-and-sources.md))
tell you how much to trust each number.
