# Menu bar of Picasa 3.9

The complete inventory of the main-window menu bar: the eight menus in order, every item with its exact
English label, mnemonic, accelerator text, command id, enable/check rules and one-line behaviour, plus the
toolbar-button → command mapping and the differences between Library, Editor and Viewer. Right-click menus are
on [`context-menus.md`](context-menus.md); all key bindings (including those that are not shown in any menu) are
on [`keyboard-shortcuts.md`](keyboard-shortcuts.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY], [WEB]
```

## 1. How to read this page

* `&` in a label marks the mnemonic (underlined letter). Underlines are hidden until **Alt** is pressed
  (Windows default). Labels are copied from the English string table as extracted from the binary; where the
  3.9.141 screen differs from the string table, the screen wins and the difference is noted.
* `Cmd` is the 16-bit WM_COMMAND id as `0x....`. It is an implementation cross-reference only. Ids marked `—`
  were not recovered. **The same label key can carry different ids in different menus** (e.g. `&Black and White`
  exists three times with three ids) and **one id can be reachable from two menus** (e.g. `0x9caa`); both
  situations are listed in section 11.
* `Conf` rates the label, order, id and presence of the row; the behaviour sentences are inferences (**I**) unless the Source column cites a behaviour page (`BEH`, `KEY`). **V** = the binary's menu table and the owner's screenshots of the real menu agree (or a runtime
  measurement shows it); **S** = a single static reading of the binary / string table; **I** = inferred from the label or
  the key name; **?** = open. Source keys used in the tables:

| Key | File (all under `PPY:`) |
|---|---|
| `CSV` | `picasa-menu-parancsok.csv` (labels + ids extracted from the menu record tables) |
| `GRP` | `picasa-menusor-csoportok.md` (order, separators, groups, widths – measured on screenshots **and** the binary) |
| `LEL` | `picasa-menu-leltar.md` (inventory, record format, accelerator field) |
| `BEH` | `picasa-menu-parancsok-viselkedes.md` (per-command behaviour) |
| `AUD` | `ui-audit-menus.md` |
| `KEY` | `picasa-gyorsbillentyuk.md` |
| `TBR` | `picasa-konyvtar-eszkoztar-viselkedes.md` (library toolbar) |
| `EGR` | `picasa-eger-es-kijeloles.md` |

* Features behind the commands are described in [`../features/`](../features/library-and-folders.md); each menu
  section below names its page(s).

## 2. Architecture of the menu bar

| Fact | Detail | Conf / Source |
|---|---|---|
| Native Win32 menus | The bar is built with `CreateMenu`/`SetMenu`, the drop-downs with `InsertMenuItem` (`MIIM_STATE`, `MIIM_SUBMENU`, `MIIM_TYPE`, plain strings). No owner-draw, no `LoadMenu`, no `RT_MENU` resource. They therefore take the **operating-system look** (classic or modern, DPI-scaled), not Picasa's own skin. Only the in-panel drop-down lists (`popuplist`) are Picasa-drawn. | S [LEL, EGR] |
| One builder | A single function builds the entire bar from static 20-byte records; the bar is built once, enable/check state is refreshed on every menu open (`WM_INITMENU` handler). | S [GRP] |
| Record layout (20 bytes) | `+0x00` label pointer · `+0x04` accelerator text (ASCII, or 0) · `+0x08` modifier mask (bit0 Shift, bit1 Alt, bit2 "no Ctrl" – a lookup key, **not** an icon) · `+0x0a` command id · `+0x0c` sub-menu pointer · `+0x10` sub-menu item count. An all-zero record is a separator. Array order = display order. | S [LEL, KEY] |
| No icons, no bitmaps | `MIIM_BITMAP` / `MIIM_CHECKMARKS` are never set; check marks are native, set on open with `CheckMenuItem`. | S [LEL] |
| Accelerator text is only a label | The text right of the tab (`Ctrl+N`, `F2` …) is drawn from the record; the key is **not** registered through the Win32 accelerator mechanism. The real handling is in Picasa's own key handler driven by `SHORTCUTS.XML` (see [`keyboard-shortcuts.md`](keyboard-shortcuts.md)). | S [KEY] |
| Dispatcher | One command dispatcher (`0x005cb990`, command base `0x9c42`) serves the menu bar, the context menus, toolbar buttons and the tray. | S [BEH] |
| Dynamic removal | The enabling routine calls `RemoveMenu` unconditionally for `Do&wnload Name Tags from Picasa Web Albums` (0x9e10) every time the Tools menu opens, so that item exists in the table but **a user never sees it**. | S [BEH §36.1] |
| 418 menu commands | 418 `ID_*` commands carry labels in the string table; 143 of them are in the menu bar (the rest live in context menus, panels and dialogs). | S [LEL] |
| Platform variants | Windows variants: `File ▸ Locate on Disk` (Mac: "Show in Finder"), `View ▸ My Computer / My Documents / My Pictures`, `Picture ▸ Properties`, `Create ▸ Export to TiVo(r) DVR...` (hidden). Mac/Linux variants are out of scope. | S [CSV, BEH §31] |

### 2.1 The eight menus – order, size and width

Order, from the screenshots of a real 3.9 install (all eight show the same bar): **File · Edit · View ·
Folder · Picture · Create · Tools · Help** (V [GRP §1]). The 4th title is **Folder** when a folder is the
active container and **Album** when an album is (see 6.2).

| Menu | Records | Items + separators | Width at 100 % DPI (px, observed) | Conf |
|---|---:|---|---:|---|
| File | 27 | 19 + 8 | 349 | V [GRP] |
| Edit | 14 | 11 + 3 | 286 | V [GRP] |
| View | 23 | 18 + 5 (screenshots show 7 separators – see Open questions) | 315 | V/? [GRP] |
| Folder | 17 | 12 + 5 | 313 | V [GRP] |
| Picture | 11 | 7 + 4 | 312 | V [GRP] |
| Create | 10 | 8 + 2 | 269 | V [GRP] |
| Tools | 18 | 13 + 4 (+1 never shown) | 253 | V [GRP] |
| Help | 13 | 10 + 3 | 272 | V [GRP] |

Widths scale linearly with the Windows DPI setting (File: 349 px at 100 %, proportionally wider at 125/150/175 %);
there is no fixed minimum width – each menu is as wide as its longest label + accelerator. Item height 16 px,
separator block 9 px (measured under Wine at 1280×1024) [GRP §3].

## 3. File menu (19 items, 9 groups)

Features: [library & folders](../features/library-and-folders.md), [import](../features/import.md),
[albums](../features/albums-and-collections.md), [export & sharing](../features/export-and-sharing.md),
[print](../features/print.md), [editing](../features/editing-tools.md).
Separators fall between the numbered groups; a group of one item is its own block.

| Grp | Label | Accel. | Cmd | Enabled / state | Behaviour | Conf / Source |
|---|---|---|---|---|---|---|
| 1 | `&New Album...` | Ctrl+N | 0x9d67 | always | Opens the **Album Properties** dialog (default name "Untitled"); OK creates an **empty** album – the current selection is *not* added. Same operation as the toolbar `newalbum` button. | V [GRP, TBR] |
| 2 | `Add Folder to Picasa...` | — | 0x9caa | greyed while the editor preview is active; same id as Tools ▸ Folder Manager | Opens the Folder Manager (watched / excluded folders). | V [GRP, BEH §36.2] |
| 2 | `Add &File to Picasa...` | Ctrl+O | 0xe101 | always | Choose a file on your computer to display in Picasa. | V [GRP; WEB¹] |
| 2 | `&Import From...` | Ctrl+M | 0x9c91 | always | Opens the Import view (the same panel the toolbar Import button opens). | V [GRP; WEB¹] |
| 2 | `Import from Google Photos...` | — | 0x9dfa | — | Online-import entry (id `ID_GETMYSTUFF`). The string table says "Import from Picasa Web Albums...", the 3.9.141 screen says "Import from Google Photos..." – **screen wins**. | V [GRP, CSV] |
| 3 | `&Open File(s) in an Editor` | Ctrl+Shift+O | 0x9c9b | greyed with no image selected | Opens the selected file(s) in the system's default opener/editor (measured: the OS opener showed the image). | V [GRP, KEY] |
| 4 | `Mo&ve to New Folder...` | — | — | greyed with no image selected | Moves the **selected pictures** into a new folder (it does not create an empty folder; key `ID_FILE_NEWFOLDER` is misleading). | S [BEH §31.1] |
| 4 | `&Rename...` | F2 | 0x9d4f | needs a selection | Opens **Rename Files**: "Please enter a new name for these files:", options *Include in filename: Date, Image resolution*, live "Example:". Same command as Picture ▸ Batch Edit ▸ Rename. | V [KEY §12.14] |
| 5 | `&Save` | Ctrl+S | 0xe103 | not greyed on the reference screenshot; Ctrl+S on an unmodified picture gives no visible change | Writes the edited image over the file; the original goes to `.picasaoriginals` (a "backup of this file will be made" notice appears). | V [GRP, KEY] |
| 5 | `Rever&t` | — | — | greyed when the picture is not revertable | File-level revert to the original version ("Revert to original version of file?"). Different from Picture ▸ `Undo &All Edits`. | S [BEH §34.3] |
| 6 | `Save &As...` | — | — | needs one image | Saves the (edited) picture under a new name. | S [CSV] / I |
| 6 | `Save a Cop&y` | — | 0x9dca | needs one image | Saves a copy and keeps the original in place. The keymap comment "Save a Copy" for Ctrl+S is outdated – Ctrl+S is Save. | V [GRP, KEY §2.4] |
| 6 | `Export Pi&cture to Folder...` | Ctrl+Shift+S | 0x9c81 | needs a selection / tray | Opens the Export panel (size, quality, destination). | V [GRP] |
| 7 | `&Locate on Disk` | Ctrl+Enter | 0x9c99 | needs a selection | Reveals the file in Windows Explorer. (Different id from Folder ▸ Locate on Disk, 0x9cba.) | V [GRP] |
| 7 | `&Delete from Disk...` | **Delete** | 0x9c9a | needs a selection | Deletes the selected files from disk after confirmation. The accelerator text is the literal English "Delete" even on the Hungarian UI; in grid and viewer context menus the same command shows **Ctrl+Delete**. | V [GRP, KEY §3.4] |
| 8 | `&Print...` | Ctrl+P | 0xe107 | needs a selection | Opens the Print view; Esc closes it. | V [GRP, KEY §12.14] |
| 8 | `&E-Mail...` | Ctrl+E | 0x9c97 | needs a selection | Sends the selected photos by e-mail. | V [GRP; WEB¹] |
| 8 | `Order Prin&ts...` | — | 0x9c98 | needs a selection | Online print ordering (`ID_FILE_EPROCESS`, dialog `orderprintsprefs`). | S [CSV, LEL] |
| 9 | `E&xit` | — | 0x9c41 | always | Quits Picasa. | V [GRP] |

¹ Corroborated by the community shortcut list (see [`keyboard-shortcuts.md`](keyboard-shortcuts.md) §10).
"Needs a selection" means the item is shown but greyed when no image is selected; on the reference screenshots (no
selection) the items marked greyed in [GRP] are *Open File(s) in an Editor*, *Move to New Folder...* and *Revert*.
The exact enable condition of the other items is not individually measured (I).

## 4. Edit menu (11 items, 4 groups)

Features: [albums & selection](../features/albums-and-collections.md), [editing](../features/editing-tools.md),
[tags & captions](../features/tags-captions-and-stars.md).

| Grp | Label | Accel. | Cmd | Enabled / state | Behaviour | Conf / Source |
|---|---|---|---|---|---|---|
| 1 | `Cu&t` | Ctrl+X | 0x9d39 | greyed without selection | Cut the selected **files** to the clipboard (in the library it also changes the tray status badge). | V [GRP, KEY §12.14] |
| 1 | `&Copy` | Ctrl+C | 0x9d3b | greyed without selection | Copy the selected files to the clipboard (no visible change). | V |
| 1 | `&Paste` | Ctrl+V | 0x9d3c | greyed without clipboard files | Paste files into the current folder. | V [GRP] / I |
| 2 | `C&opy All Effects` | — | 0x9d6f | needs a picture with edits | Copies the picture's whole effects chain (`filters=` list) to Picasa's **internal** buffer – not the Windows clipboard, so it does not work between two Picasa instances. | V [GRP, BEH] |
| 2 | `Paste All E&ffects` | — | 0x9d70 | needs internal buffer | Applies the buffered effects chain to the selection. | V |
| 3 | `Copy Text` | — | 0x9ded | enabled only when the first selected picture has a non-empty **Text-tool** layer (`text=`); a photo **caption does not count** | Copies the text layer to the internal buffer. No mnemonic. | V [GRP, BEH] |
| 3 | `Paste Text` | — | 0x9dee | enabled when the internal buffer holds a text layer (a layer just created with the Text tool counts) | Pastes a text layer onto the selection. | V |
| 4 | `Select &All` | Ctrl+A | 0x9cb8 | — | Selects all pictures **of the current folder only** (never the whole library). Library measurements: works only after the grid has focus (click a thumbnail). | V [GRP, KEY §12.16] |
| 4 | `Select &Starred` | — | 0x9d5b | — | Selects the starred pictures. No accelerator. | V [GRP] |
| 4 | `&Invert Selection` | Ctrl+I | 0x9c47 | — | Inverts the selection within the current folder. | V |
| 4 | `C&lear Selection` | Ctrl+D | 0x9c90 | greyed without selection | Clears the selection. | V |

* **There is no Undo/Redo item in Edit.** `eMenuEdit::ID_UNDO` / `ID_REDO` exist only as dead string-table
  entries; the table has no conditional rows, so the menu never changes shape. Undo lives in the editor's
  Undo button (`Undo`, or `Undo <effect>`), Picture ▸ `Undo &All Edits`, the text-field context menu and the
  *Undo Save* dialog. Ctrl+Z has **no handler** in the library, and no effect in the editor (measured) – see
  [`keyboard-shortcuts.md`](keyboard-shortcuts.md) §9. V [GRP, KEY §10.5]
* The Copy/Paste Text items use an unusual rule set that depends on the UI state (library grid vs editor
  preview); only the library and editor results above are measured, the remaining branches are static only (S).
* Mnemonics: `Copy Text`/`Paste Text` and `Select &Starred`'s accelerator are *absent* in the original – not typos.

## 5. View menu (18 items on screen)

Features: [library](../features/library-and-folders.md), [viewer & slideshow](../features/viewer-and-slideshow.md),
[timeline](../features/timeline.md), [tags](../features/tags-captions-and-stars.md),
[people](../features/faces-and-people.md), [places](../features/places-and-geotagging.md),
[search](../features/search-and-filtering.md).

Groups as shown on screenshots (a `✓` is a check mark; groups 2 is a radio set, 4 and 6 are independent checks):

| Grp | Label | Accel. | Cmd | State rule | Behaviour | Conf / Source |
|---|---|---|---|---|---|---|
| 1 | `&Library View` | — | 0x9d2a | greyed while already in the Library | Returns from the editor to the library grid. | V [GRP, CSV] |
| 2 | `S&mall Thumbnails` | Ctrl+1 | 0x9c9d | radio | Small grid thumbnails. | V |
| 2 | `&Normal Thumbnails` | Ctrl+2 | 0x9c9c | radio, **default checked** | Normal (large) grid thumbnails. | V |
| 2 | `&Edit View` | Ctrl+3 | 0x9c8f | radio-looking; with no image selected: Info dialog "You must select an image to edit." | Opens the picture editor (`thumbui/fullview`). Same key as Picture ▸ View and Edit (0x9ca0). | V [GRP, KEY, AUD] |
| 3 | `Properties` | — | 0x9d71 | — | Shows the right drawer's Properties page (`thumbui/properties_toggle`). No mnemonic. | V [BEH §37] |
| 3 | `&Tags` | Ctrl+T | 0x9d2c | — | Shows the Tags page (`thumbui/tags_toggle`). Ctrl+K does the same. | V [BEH §37, KEY] |
| 3 | `&People` | — | 0x9d6c | — | Shows the People page (`thumbui/people_toggle`). | V |
| 3 | `&Places` | — | 0x9d6d | — | Shows the Places page (`thumbui/places_toggle`). | V |
| 4 | `Show Edit Controls` | — | 0x9d6e | ✓, greyed in the Library | Toggles the editor's left drawer (`editpanel/toggle_left_drawer`). | V [GRP, BEH §37.3] |
| 5 | `&Slideshow` | Ctrl+4 | 0x9c9f | needs pictures | Starts the full-screen slideshow of the current selection / folder. | V |
| 5 | `Ti&meline` | Ctrl+5 | 0x9ccc | — | Full-screen Timeline show (`qshow`). | V |
| 6 | `Search &Options` | — | 0x9d2b | — | Shows the search bar's options row. | V [GRP] / S |
| 6 | `Small &Pictures` | — | 0x9cd8 | ✓ (checked by default) | Visibility filter: include small pictures in the library. Not related to thumbnail size. | V [GRP, CSV] |
| 6 | `&Hidden Pictures` | — | 0x9c9e | independent check; preference `Preferences\ShowHidden` | Shows hidden pictures/folders. Turning *Hide Folder* on (not this item) offers password protection, see [`context-menus.md`](context-menus.md) §6. | V [GRP, BEH §38] |
| 7 | `Use Color Management` | — | 0x9d72 | check | Colour-managed display. | V [GRP, CSV] |
| 7 | `&Display Mode` ▸ | — | — | submenu | See 5.1. | V |
| 8 | `Thumbnail &Caption` ▸ | — | — | submenu | See 5.2. | V |
| 8 | `&Folder View` ▸ | — | — | submenu | See 5.3. | V |

### 5.1 View ▸ Display Mode (11 items + 4 separators)

One radio group chooses how the picture surface is rendered; the last items are independent toggles. Items:

| Label | Cmd | Notes | Conf |
|---|---|---|---|
| `&16-bit (dithered)` | 0x9d18 | | S [CSV] |
| `&Projector Mode` | 0x9d19 | | S |
| `&Mac Gamma (1.6)` | 0x9d1a | | S |
| `&Sepia` | 0x9d1b | | S |
| `&Black and White` | 0x9d1c | label key shared with Picture ▸ Batch Edit (0x9d4c) and Tools ▸ Experimental ▸ Search for (0x9da9) | S |
| `Linear &Gamma (2.2)` | 0x9d1d | | S |
| `&24-bit` | 0x9d1e | | S |
| `&Automatic` | 0x9d1f | default; **no accelerator** | S |
| `&LCD Whitepoint` | 0x9d20 | | S |
| `&Show overflow pixels` | 0x9d55 | | S |
| `&Remote Desktop` | 0x9dbc | | S |

The separator grouping inside this submenu and the display-mode semantics are not covered by the sources used for
this page (see Open questions).

### 5.2 View ▸ Thumbnail Caption (5 radio items)

| Label | Cmd | Shows under each thumbnail |
|---|---|---|
| `&None` | 0x9d63 | nothing |
| `&Filename` | 0x9d64 | file name |
| `&Caption` | 0x9d65 | the photo caption |
| `&Tags` | 0x9de4 | the tags (**not** the same id as View ▸ Tags, 0x9d2c) |
| `&Resolution` | 0x9d66 | pixel dimensions |

Stored in the `captionmode` setting. V [BEH §29, §37.2]

### 5.3 View ▸ Folder View (3 radio items)

| Label | Cmd | Meaning | Conf |
|---|---|---|---|
| `&Flat Folder View` | 0x9db6 | folders as a flat list | V [GRP, CSV] |
| `&Tree View` | 0x9db9 | full directory tree | V |
| `&Simplified Tree View` | 0x9db8 | simplified hierarchy; checked per `Preferences\SimplifiedHierarchy`; the toolbar `flatview`/`folderview` pair writes the same key | V [TBR] |

The same three modes (plus sort, people-sort, root and thumbnail items) also appear in the library toolbar's
"▾" popup (section 9.2). Sorting commands of the folder list (`Sort by &Creation Date` …) are attached to the
**View** menu handle for their check marks but are *not* items of the View menu's top level (no screenshot
shows them; where they sit inside the Folder View submenu is open).

## 6. Folder / Album menu (12 items, 6 groups)

The fourth menu is labelled **F&older** (`ThumbUIOutput::FolderMenu`) when the active container is a folder and
**&Album** (`ThumbUIOutput::AlbumMenu`) when it is an album; the items below are those of the folder variant.
Features: [library & folders](../features/library-and-folders.md), [albums](../features/albums-and-collections.md),
[print](../features/print.md), [export](../features/export-and-sharing.md).

| Grp | Label | Accel. | Cmd | Behaviour | Conf / Source |
|---|---|---|---|---|---|
| 1 | `&Edit Description...` | — | 0x9c69 | Edits the folder's description. | V [GRP, CSV] |
| 1 | `&View Slideshow` | Ctrl+4 | 0x9c6d | Slideshow of the folder (different id from View ▸ Slideshow, 0x9c9f). | V |
| 2 | `Refresh &Thumbnails` | — | — (0x9c5e in People album) | Rebuilds the thumbnails of the folder. | V |
| 2 | `&Sort By` ▸ | — | — | Submenu: `&Date` 0x9cd4, `&Name` 0x9cd3, `&Size` 0x9cd5 (total bytes of the folder), `&Reverse order` 0xa0d0. Short labels – these are *not* the long View-menu sort labels. Sorts the **pictures inside the folder** (not the folders); `Date` is ascending (oldest first), `Reverse order` flips it. | V [BEH §30] |
| 3 | `&Hide` | — | — (the folder context menu's `&Hide Folder` uses 0x9c72) | Hides the whole folder: it is re-classified into the collection **Hidden Folders**; the first time a password is offered (button *Add Password* / *Don't Add Password*, check box *Do not ask me again.*). | V [BEH §32, §38] |
| 3 | `&Unhide` | — | — (the context menu's `&Unhide Folder` is dispatched as 0x9cd0) | Reverses it; returns the folder to the collection *Folders on Disk* (not to its earlier collection). The CSV gives the same id 0x9cd0 to Print Contact Sheet – unresolved. | ? [BEH §34.1, CSV] |
| 4 | `&Print Contact Sheet...` | Ctrl+Shift+P | 0x9cd0 | Opens the print view with the contact-sheet layout. | V [GRP, KEY] |
| 4 | `E&xport as HTML Page...` | — | 0x9c94 | Opens the web-page export dialog (`ID_FILE_EXPORTASWEBPAGE` → `webexport`). | V [CSV] |
| 5 | `&Locate on Disk` | Ctrl+Enter | 0x9cba | Reveals the folder in Explorer. | V |
| 5 | `&Remove from Picasa...` | — | 0x9cce | Stops watching the folder; the files stay on disk. | V [BEH §32.2] |
| 6 | `&Move...` | — | 0x9df4 | Moves the folder on disk (the context-menu variant says "&Move Folder…"). | V |
| 6 | `&Delete...` | — | 0x9d44 | Deletes the folder (to the Recycle Bin) after confirmation. | V |

Note: the `F2` record at address `0xd6e318` belongs to Picture ▸ Batch Edit, not to this menu. V [GRP]

## 7. Picture menu (7 items, 5 groups)

Features: [editing tools](../features/editing-tools.md), [effects](../features/effects.md),
[faces](../features/faces-and-people.md), [library](../features/library-and-folders.md).

| Grp | Label | Accel. | Cmd | Behaviour | Conf / Source |
|---|---|---|---|---|---|
| 1 | `&View and Edit` | Ctrl+3 | 0x9ca0 | Opens the picture editor. Info dialog "You must select an image to edit." if nothing is selected. | V |
| 1 | `&Batch Edit` ▸ | — | — | Submenu, see 7.1. | V |
| 2 | `Undo &All Edits` | — | 0x9d2d | Confirmation "Confirm" → *Remove Edits* / *No*. Removes `redeye`, `retouch`, `picnik` region tokens and the `filters=` chain; leaves a `backuphash`. From the library with one picture selected the **plural** text is shown (measured). | V [BEH §34.3] |
| 3 | `&Hide` | — | 0x9ca5 | Writes `hidden=yes` for the pictures; asks about removing online copies for synced pictures. | V [BEH §34.5] |
| 3 | `&Unhide` | — | 0x9ca4 | Removes `hidden`. Only the relevant one of the pair is usable (the other is greyed/removed). | V |
| 4 | `Reset &Faces` | — | 0x9e11 | Plain click: clears the face rectangles of the **selection** (no confirmation). **Ctrl+click**: deletes *all* face data and re-runs face detection on the library (warning). **Shift+click**: deletes all People albums and moves faces to *Unnamed* (warning). | V [BEH §34.4] |
| 5 | `Propert&ies` | Alt+Enter | 0x9ca8 | Opens the Properties (`imageproperties`) dialog. | V |

The CSV lists `Hide` twice with `0x9ca4` and gives the `Unhide` records no id; the dispatcher and the `RemoveMenu` call sites prove
**Hide = 0x9ca5, Unhide = 0x9ca4** (a known table anchoring trap) [BEH §34.1, §36.1].

### 7.1 Picture ▸ Batch Edit (14 actions + 5 separators)

| Grp | Label | Accel. | Cmd | Behaviour |
|---|---|---|---|---|
| 1 | `&Rename...` | F2 | 0x9d4f | Same as File ▸ Rename. |
| 2 | `R&otate Clockwise` | Ctrl+R | 0x9ca2 | +90° (stored as `rotate(1)`); background job. |
| 2 | `Rotate &Counterclockwise` | Ctrl+Shift+R | 0x9ca3 | −90° (`rotate(3)`). |
| 3 | `A&uto Contrast` | — | 0x9d49 | Auto contrast on all selected pictures. |
| 3 | `&Auto Color` | — | 0x9d48 | Auto colour. |
| 3 | `I'm Feeling &Lucky` | — | 0x9d5e | One-click enhance. |
| 4 | `&Sepia` | — | 0x9d4a | Sepia effect. |
| 4 | `S&harpen` | — | 0x9d4b | Sharpen. |
| 4 | `&Warmify` | — | 0x9d4d | Warmify. |
| 4 | `&Film Grain` | — | 0x9d4e | Film grain. |
| 4 | `&Black and White` | — | 0x9d4c | Black and white. |
| 4 | `Auto Red Eye Correction` | — | 0x9df1 | Auto red-eye (no mnemonic). |
| 5 | `Show Text` | — | 0x9deb | Shows the Text-tool layer of the pictures. |
| 5 | `Hide Text` | — | 0x9dec | Hides it. |

Conf: S [CSV, GRP]; the group split (1 | 2 | 3 | 4 | 5) is from the binary (5 separators); individual behaviour lines
for the effects are I (name + the key in the editor); see [effects](../features/effects.md) for the actual
filter definitions. Mnemonic duplicates inside the submenu (`&Sepia`, `&Black and White`, …) are as shipped.

## 8. Create, Tools and Help

### 8.1 Create menu (8 items, 3 groups)

Features: [collage](../features/collage.md), [movie](../features/movie.md), [export & sharing](../features/export-and-sharing.md),
[backup / CD](../features/backup.md).

| Grp | Label | Cmd | State | Behaviour | Conf / Source |
|---|---|---|---|---|---|
| 1 | `Set as &Desktop...` | 0x9cd2 | greyed without a selection | Opens the wallpaper dialog (`ID_WALLPAPER`). | V [GRP, BEH §38] |
| 1 | `Make a &Poster...` | 0x9d30 | — | Poster-size print layout; paper list depends on the language. | V [BEH §35.2] |
| 2 | `&Picture Collage...` | 0x9d62 | — | Opens the Collage panel (also reachable from the tray's collage button). | V [BEH §29] |
| 2 | `Add to &Screensaver...` | 0x9d5c | — | Adds the selection to the Picasa screensaver list (`]screensaver`, `#db3\saverlist.txt`). | V [BEH §35.3] |
| 2 | `Create a &Gift CD...` | 0x9d51 | — | Gift-CD export panel (shares `il_BurnPanel` with Back Up Pictures). | V [BEH §29] |
| 2 | `&Movie` ▸ | — | — | Submenu (8.1.1). | V |
| 3 | `Publish to &Blogger...` | — | — | Blog publishing (service is defunct; the item is shown). | V [GRP, BEH §30] |

`&Export to TiVo(r) DVR...` (0x9d61, `eMenuCreateWin::ID_TIVO`) is in the table but not shown on the reference screen
(conditional). S [CSV, GRP]

#### 8.1.1 Create ▸ Movie

| Label | Cmd | Input |
|---|---|---|
| `From Selection...` | 0x9d58 | current selection |
| `From Faces in Selection...` | 0x9d59 | faces in the selection |
| `From People Albums...` | 0x9d5a | People albums |

Three items per the binary table and the CSV; one audit note says two (Open questions). S [CSV, BEH §30]

### 8.2 Tools menu (13 visible items, 5 groups)

Features: [library](../features/library-and-folders.md), [backup](../features/backup.md),
[places & geotagging](../features/places-and-geotagging.md), [faces & people](../features/faces-and-people.md),
[web albums](../features/web-albums.md), [search](../features/search-and-filtering.md).

| Grp | Label | Cmd | State | Behaviour | Conf / Source |
|---|---|---|---|---|---|
| 1 | `&Folder Manager...` | 0x9caa | greyed while the editor preview is active | Watched/excluded folders (same id as File ▸ Add Folder to Picasa...). | V [GRP, BEH §36.2] |
| 1 | `&Upload Manager...` | 0x9d9d | greyed on the reference screen | Upload queue manager for web albums. | V |
| 1 | `People Manager...` | — | — | Opens the contact manager dialog (`contactmgr`). No mnemonic. | V [LEL] |
| 2 | `Configure Photo Viewer...` | 0x9df0 | same preview gate | Settings of the stand-alone Picasa Photo Viewer. | V |
| 2 | `Configure Screensaver...` | 0x9dc9 | same gate | Screensaver settings. | V |
| 3 | `&Back Up Pictures...` | 0x9d38 | same gate | Backup panel. | V |
| 3 | `Batch Upload...` | 0x9d3a | same gate | Batch upload (not in the binary's 3-item Upload submenu). | V |
| 3 | `Adjust &Date and Time...` | 0x9e0e | needs a selection (I) | Dialog *Adjust Photo Date - %d items*: radio "Adjust all photo dates by the amount" (relative) / "Set all photos to the same date and time" (absolute). | V [BEH, LEL] |
| 3 | *`Do&wnload Name Tags from Picasa Web Albums`* | 0x9e10 | **removed on every menu open** | Never visible (server gone since 2016). | V [BEH §36.1] |
| 4 | `U&pload` ▸ | — | — | Submenu below. | V |
| 4 | `&Geotag` ▸ | — | — | Submenu below. | V |
| 4 | `Experimental` ▸ | — | — | Submenu below. | V |
| 5 | `Configure Buttons...` | 0x9daf | same gate | Edit which buttons appear in the bottom button row. | V |
| 5 | `&Options...` | 0x9cab | always | The Options dialog ([`options-dialog.md`](options-dialog.md)). | V |

**Upload** (3 items in the binary; the string table has 5 keys, adding `ID_TOOLS_UPLOAD_ES` and `ID_TOOLS_BATCH_UPLOAD`):
`Upload to Google &Photos` 0x9df7 · `Upload to a Collaborative Web Album` 0x9df9 · `Upload to &YouTube` 0x9df8.
The update routine enables/greys 0x9df7 and 0x9df9; the online services behind them have been shut down (S [GRP, BEH §36.1]).

**Geotag** (4): `Geotag With Google Earth...` 0x9db4 (Ctrl+Shift+G in the library) · `View in Google Earth...` 0x9d9e ·
`Clear Geotags` 0x9db5 · `Export to Google Earth File` 0x9db0. Without Google Earth installed, Geotag shows a *Warning* dialog
(Learn More... / Cancel). V [GRP, KEY §12.14]

**Experimental** (9 items, in this order; no mnemonic on most): V [GRP #1794]

| # | Label | Cmd | Behaviour |
|---|---|---|---|
| 1 | `Publish via FTP...` | 0x9d54 | FTP publishing. |
| 2 | `Show Duplicate Files` | 0x9d57 | A **filter, not a dialog**: shows the search bar, switches on `searchoptions/dupesearch` and rebuilds the grid; duplicates appear in the main grid. |
| 3 | `Search for...` ▸ | — | Colour search: `&Red` 0x9db1 · `&Orange` 0x9da5 · `&Yellow` 0x9da6 · `&Green` 0x9da7 · `&Blue` 0x9da4 · `&Purple` 0x9da8 · `&Black and White` 0x9da9 (runs `color:black`). Uses the average-colour column of the thumbnail index. |
| 4 | `Save &search results...` | 0x9d52 | Saves the current search results. |
| 5 | `Show &tag as album...` | 0x9de3 | Shows a tag as an album. |
| 6 | `&Passport photo...` | 0x9def | Passport-photo layout. |
| 7 | `Delete empty online albums...` | 0x9e00 | Web-album housekeeping. |
| 8 | `Choose database location...` | 0x9e20 | Moves the database (dialog `move_database`). |
| 9 | `Write faces to XMP...` | 0x9e2a | Writes face tags into the files' XMP (dialog `write_all_facetags`). |

The Tools menu has **no** Find Faces and no face/duplicate-finder item at the top level; "Find Faces" does not exist in the
string table at all. V [GRP]

### 8.3 Help menu (10 items, 4 groups)

| Grp | Label | Accel. | Cmd | Behaviour | Conf |
|---|---|---|---|---|---|
| 1 | `&Help Contents and Index` | F1 | 0x9cac | Opens Help. | V |
| 1 | `&Keyboard Shortcuts` | — | — | Shows the keyboard-shortcut list (target not documented; probably a help page). | V/I [GRP, CSV] |
| 2 | `Picasa &Forums` | — | 0x9d93 | Opens the forums site. | V |
| 2 | `Online &ReadMe` | — | 0x9c54 | | V |
| 2 | `Release &Notes` | — | 0x9c57 | | V |
| 2 | `Privacy Policy` | — | 0x9c58 | no mnemonic | V |
| 2 | `Terms` | — | 0x9c59 | no mnemonic; shows the EULA | V |
| 2 | `&Uninstalling Picasa` | — | 0x9d94 | | V |
| 3 | `&Check for Updates` | — | 0x9c53 | | V |
| 4 | `&About Picasa` | — | 0x9c42 | Dialog `about`. | V |

(The Hungarian screen reads "Billentyűkódok" for Keyboard Shortcuts; the English label is `&Keyboard Shortcuts`.)

## 9. Toolbar and button → command mapping

### 9.1 Library toolbar and bars

| Control (internal name) | Tooltip / label | Fires on | Command / action | Enabled | Conf / Source |
|---|---|---|---|---|---|
| `thumbui/importbutton` | Import | press | Switches to the Import panel (no File-menu command; File ▸ `Import From...` Ctrl+M opens the same panel). | always | V [TBR] |
| `thumbui/newalbum` | "Create a new album" | release | Opens Album Properties – same as File ▸ New Album... (Ctrl+N). | always | V [TBR] |
| `thumbui/flatview`, `thumbui/folderview` | Folder view toggle | press | Mutually exclusive pair writing `Preferences\SimplifiedHierarchy`; shares a handler with the popup. | — | V [TBR] |
| `thumbui/folderviewpopup` | "▾" | **press** | Opens the View-options popup (9.2). | always | V [TBR, EGR] |
| `thumbui/webcambutton` | Webcam | release | Opens the `capturemoviepanelpopup` singleton window. | only when a webcam device exists | V [TBR] |
| `searchcontainer/searchbutton` | Search | press | Shows the green search bar and focuses the field (F3 / Ctrl+F). | — | V [EGR, KEY] |
| `thumbui/startoggle` | Star | — | Toggles the star of the selection (F4, Ctrl+8). | needs selection | V [KEY] |
| `thumbui/morethumbs` / `lessthumbs` | thumbnail size slider ends | press, **auto-repeat fast** | Grow/shrink thumbnails. | — | S [EGR] |
| Right-drawer toggles `properties_toggle`, `tags_toggle`, `people_toggle`, `places_toggle` | | press | The four View ▸ Properties/Tags/People/Places commands (0x9d71/0x9d2c/0x9d6c/0x9d6d). | — | V [BEH §37.3] |
| Header strip `play`, `create_movie`, `create_collage`, `select_star`, `sync_options` | | press | Slideshow, Movie, Collage, Select Starred, sync options. | — | S [EGR] |
| Tray buttons `scratchhold`, `scratchclear`, `addtobuttcon` | "Hold selected items", "Clear items from the selection", "Add selected items to an Album" | release | Hold selection; clear tray (confirmation); Add-to-Album menu. See [`photo-tray.md`](photo-tray.md). | — | V [EGR] |
| Bottom output row (left → right) | print, email, export, shop (order prints), hello (share), blog, collage, movie, `morebutton` (overflow list of the buttons that did not fit) | release | Print… (Ctrl+P), E-Mail… (Ctrl+E), Export…, Order Prints…, share, blog, `outputlayout/collage`, `makemovie`. Which buttons appear is configured by Tools ▸ Configure Buttons.... | — | S [EGR, BEH §29] |

Press-vs-release rule: controls that **switch a view or open a menu** fire on mouse-*down*; controls that **execute an
action** fire on mouse-*up* and only if the pointer is still over them. Details: [`mouse-and-selection.md`](mouse-and-selection.md) §2.

### 9.2 The library toolbar "▾" View-options popup

A native popup (handler `0x005e2000`) opened on mouse-down; check marks are computed when it opens. It is a **superset** of
View ▸ Folder View:

| Group | Item | Cmd | Check source |
|---|---|---|---|
| Sort folders | `Sort by &Creation Date` | 0x9c8b | sort mode 0 |
| | `Sort by &Recent Changes` | 0x9cbd | mode 1 (timestamp) |
| | `Sort by &Name` | 0x9c8c | mode 2 (case-insensitive) |
| | `Sort by &Size` | 0x9dc8 | mode 5 (sum of bytes, 64-bit) |
| | `Re&verse sort` | 0xa0cf | byte flag `albumlistflip` |
| Sort people | `Sort &People by Name` | 0x9e18 | `Preferences\peoplesort` = 0 |
| | `Sort People by &Amount` | 0x9e19 | 1 |
| | `Sort People by Top &10` | 0x9e38 | 2 |
| Folder-view mode | `&Flat Folder View` / `&Simplified Tree View` / `&Tree View` | 0x9db6 / 0x9db8 / 0x9db9 | `SimplifiedHierarchy`, tree flags |
| Root of the tree | `&Desktop` 0x9dba · `My &Pictures` 0x9e3a · `My Do&cuments` 0x9db7 · `My &Computer` 0x9dcb (Windows only; the `&Shortcuts` submenu groups the last three) | | root scope key: all / watched / mypics / mydocs / desktop |
| Thumbnails | `Show &Thumbnails in Library` | 0x9cd7 | `Preferences\ShowAlbumThumbnails2` (default off) |

Sort mode is stored as the whole mode number (0/1/2/5) under `Preferences\datesort`; "reverse" under `albumlistflip`.
Labels differ per menu for the same command (e.g. `ID_VIEWBYDATE` is "Sort by Creation Date" in the View handle and "Sort by Date" on
the left-panel popup). V [BEH §36.3–36.5; TBR]

## 10. Library vs Editor vs Viewer

| Aspect | Library (grid) | Editor (Edit View, Ctrl+3) | Viewer / slideshow (OneUp, Ctrl+4) | Conf |
|---|---|---|---|---|
| Menu bar | the eight menus above | the **same** menu bar; the update routine branches on the editor-preview state | none documented – the full-window viewer has only its right-click menu (17 items, [`context-menus.md`](context-menus.md) §3) | S/I [BEH, GRP] |
| `View ▸ Library View` | greyed (V) | enabled, returns to the grid (I) | – | V/I [GRP] |
| `View ▸ Show Edit Controls` | greyed (V) | enabled, toggles the left drawer (I) | – | V/I [GRP, BEH §37.3] |
| Folder Manager, Add Folder, Back Up Pictures, Batch Upload, Upload Manager, Configure Buttons/Photo Viewer/Screensaver | enabled | **greyed while the editor preview is active** | – | S [BEH §36.2] (polarity read from a flag byte, I) |
| `Copy Text` / `Paste Text` | grey unless a Text layer exists | enabled when a Text layer exists (measured in the editor) | – | V [GRP] |
| Selection-based items (Edit/File) | act on the library selection (one folder) | act on the open picture | – | I |
| Fourth menu | Folder or Album | Folder/Album (label follows the container) | – | I |

## 11. Shared / overloaded command ids

| Situation | Detail |
|---|---|
| `0x9caa` | File ▸ `Add Folder to Picasa...` **and** Tools ▸ `&Folder Manager...` |
| `0x9d4f` | File ▸ `&Rename...` **and** Picture ▸ Batch Edit ▸ `&Rename...` (F2) |
| `0x9c9a` | "Delete" in the File menu bar; shown as **Ctrl+Delete** in grid/viewer context menus (same command) |
| Ctrl+3 | View ▸ Edit View (0x9c8f) and Picture ▸ View and Edit (0x9ca0): two commands, one key |
| Ctrl+4 | View ▸ Slideshow (0x9c9f) and Folder ▸ View Slideshow (0x9c6d) |
| Ctrl+Enter | File ▸ Locate on Disk (0x9c99) and Folder ▸ Locate on Disk (0x9cba) |
| `&Black and White` | 0x9d1c (View ▸ Display Mode), 0x9d4c (Picture ▸ Batch Edit), 0x9da9 (Tools ▸ Experimental ▸ Search for) – one label key, three commands |
| `&Tags` | 0x9d2c (View ▸ Tags, drawer) vs 0x9de4 (Thumbnail Caption ▸ Tags) |
| `&Sepia` | 0x9d1b (Display Mode) vs 0x9d4a (Batch Edit) |
| `Refresh &Thumbnails` | folder-level vs People-album-level ids (0x9c5e in the People album menu) |
| Dispatcher base | `0x9c42` (About Picasa) is the first id; command ids run to `0xa0d0` |

## Open questions

1. **View menu separators**: the binary table has 23 records (18 items + 5 separators) but the screenshot grouping needs 7 (8 groups). One or two items may
   come from a second record block or the screenshot may show a state-dependent layout. The GRP header also says "19 items" while listing 18.
2. **Where the five folder-list sort items (`ID_VIEWBY*`) sit** in the menu bar (the check routine addresses the View menu handle but they are not
   top-level View items; probably in View ▸ Folder View) – needs a screenshot of that submenu.
3. **View ▸ Display Mode** separator grouping and semantics (modes, gamma values) – not covered here; see the display-modes material.
4. **Create ▸ Movie**: 3 items (CSV, inventory) vs 2 (audit note K.9).
5. **Tools ▸ Upload**: binary has 3 items, the string table 5 (`ID_TOOLS_UPLOAD_ES`, `ID_TOOLS_BATCH_UPLOAD`) – the two extra keys are not in the shipped table.
6. **Unhide ids**: 0x9cd0 is claimed both for Folder ▸ Unhide and for Print Contact Sheet; the true id of Unhide Folder is unconfirmed. (The inventory table `LEL` additionally attaches 0x9c94 to Print Contact Sheet; the CSV gives 0x9c94 to Export as HTML Page and 0x9cd0 to Print Contact Sheet, which is what this page uses.)
7. Exact **enable conditions** for most File/Edit items (what greys `Save As...`, `Save a Copy`, Print …) were not individually measured; only the items grey on the owner's no-selection
   screenshots are known.
8. `Import from Google Photos...` vs the string-table "Import from Picasa Web Albums...": which build/locale switched is unknown.
9. Whether the Viewer (full-screen slideshow) shows any menu bar at all.
10. The **Hidden Pictures** item's password behaviour: offer happens on *Hide Folder*, not on toggling View ▸ Hidden Pictures (S); the default state of `DoNotConfirmHiddenPwd` is unknown.

## Screenshots (planned)

* `gui/screenshots/menu-bar-closed.png` – main window, Library, no selection; measure menu-bar height, title positions, gaps (px at 100 % DPI).
* `gui/screenshots/menu-file.png`, `menu-edit.png`, `menu-view.png`, `menu-folder.png`, `menu-picture.png`, `menu-create.png`, `menu-tools.png`, `menu-help.png` – each opened with
  one image selected and again with none (greyed states); measure width, row height 16 px, separator height 9 px, accelerator column x.
* `gui/screenshots/menu-view-folderview-submenu.png` – to resolve where the sort items live (Open question 2).
* `gui/screenshots/menu-view-displaymode.png`, `menu-view-thumbcaption.png`, `menu-picture-batchedit.png`, `menu-tools-experimental.png`, `menu-tools-experimental-search.png`,
  `menu-tools-upload.png`, `menu-tools-geotag.png`, `menu-create-movie.png` – submenus.
* `gui/screenshots/toolbar-folderview-popup.png` – the "▾" popup in both root-scope states with check marks.
* `gui/screenshots/menu-editor-state.png` – File/Tools menus opened while in Edit View (greyed Folder Manager group).
* Same menus at 125 % and 150 % DPI to confirm proportional width scaling.
