# Tags, captions and stars

How Picasa 3 stores and edits the small per-photo descriptors: the **star**
(a single yes/no flag), the **caption**, **keywords** ("tags", including the Tags
panel and its ten *quick tags*), the folder/album **description** text, and the
**date taken** with the *Adjust Date and Time* tool, plus the read-only
*Properties* panel. For each one the page says *where it is persisted* (the
`.picasa.ini`, the db3, `starlist.txt`, or the image file's EXIF/IPTC/XMP) and
which copy wins when they disagree.

Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY:picasa-metaadat-tulajdonsagok.md], [PPY:picasa-ini-format.md],
[PPY:pmp-database.md], [PPY:paritas-ellenorzes-archiv-1.md] (caption-editing
flow, #7024), [PPY:paritas-ellenorzes.md], [PPY:picasa-menu-parancsok-viselkedes.md],
[PPY:picasa-beviteli-mezok.md], [PPY:picasa-gyorsbillentyuk.md],
[PPY:jobb-fiok-meretek.md], [FBU], [P3M], [MSV], [IMG], [OVW]

Related pages: [`../storage/picasa-ini.md`](../storage/picasa-ini.md) (key
syntax and §8 "where each datum lives"), [`../storage/pmp-tables.md`](../storage/pmp-tables.md),
[`../storage/thumbindex-db.md`](../storage/thumbindex-db.md) (timestamps),
[`../storage/metadata-interop.md`](../storage/metadata-interop.md) (EXIF/IPTC/XMP
details, concept → field table), [`search-and-filtering.md`](search-and-filtering.md),
[`faces-and-people.md`](faces-and-people.md), [`places-and-geotagging.md`](places-and-geotagging.md),
[`../gui/right-drawer.md`](../gui/right-drawer.md) (Tags/Properties panel
geometry), [`../gui/keyboard-shortcuts.md`](../gui/keyboard-shortcuts.md).

Confidence tags: **V** verified (measurement or several sources), **S** single
source, **I** inferred, **?** unknown. `[PPY]` = the Hungarian research specs
(binary analysis of 3.9.141 plus corpus/catalogue measurements). Only original
Picasa behaviour is described.

---

## 1. Summary table – what is stored where

| Datum | `.picasa.ini` (per folder) | db3 (central) | In the image file | Conf |
|---|---|---|---|---|
| **Star** | `star=yes` (absent = no star; never `no`) | `db3\starlist.txt`: one absolute path per line. **No** `imagedata_star` column in 3.9 | nothing written (no EXIF/XMP rating) | V |
| **Caption** | `caption=<text>` – the target for **non-JPEG** files and for JPEGs that cannot be written (read-only, §3.1) | `imagedata_caption` (string; sparse) | **JPEG: IPTC 2:120 Caption/Abstract written into the file itself** at edit time (and again at export); XMP `dc:description` only in the `metaSave` sample | V (binary + corpus), S (XMP) |
| **Keywords** | `keywords=a,b,c` (comma list); a JPEG that was tagged through the Tags panel showed **no** `keywords=` line | `imagedata_tags` (comma list; the only type-`0x06` column); `tagdate` = time of last change | JPEG: IPTC 2:25 Keywords (end state observed; the writer itself is not traced); merged with the source's at export | S |
| **Quick-tag slots** | – | – | registry `Preferences\quicktags::*` (not in the image) | S |
| **Folder / album description** | `[Picasa] description=`, `[.album:…] description=` | `albumdata_*` | – | V |
| **Text overlay** | `text=` + `textactive` | `imagedata_text` (empty in the samples) | – | S (see [`editing-tools.md`](editing-tools.md)) |
| **Date taken** | none (an adjusted date is **not** written to the ini) | `thumbindex.db` 1st FILETIME (frozen at first scan) | EXIF `DateTimeOriginal` (some IPTC date/time datasets share a dictionary key with an EXIF date, unresolved: [`../storage/metadata-interop.md`](../storage/metadata-interop.md) §2.4); *Adjust Date* rewrites it in the original JPEG | V |
| **Properties panel** | – | shows thumbindex date, db3 face names and the file's metadata keys; stores nothing | – | S |

Where the ini/db3/file contents contradict each other nothing in the sources
says which one the program prefers *in general*; the known precedence rules are
collected in §9.

---

## 2. Stars

### 2.1 Model

* There is **exactly one star level**: starred or not. No 1–5 rating, no colour
  label, no flag set. `[PPY]` found no other value than `yes`. V
* The ini reader knows a second key, **`rating`** (parsed with `atol`; non-zero
  switches on the same internal `]star` token), but the writer **never emits
  it** and no sample has it. A leftover of older versions: meaning unknown. ?
* Related per-photo flags with the same shape: `hidden=yes` (internal token
  `]hidden`) and `screensaver=yes` (`]screensaver`). S

### 2.2 Persistence

| Copy | Form | Conf |
|---|---|---|
| `.picasa.ini` | `star=yes` in the image's section. 3,095 lines in the corpus. The reader treats only the exact value `yes` as true. | V |
| `db3\starlist.txt` | Plain text, UTF-8, **CRLF**, **one absolute path per line**, local and UNC paths mixed. 50 lines in a 3,338-image catalogue. Persister functions `0x0041ba40` / `0x004a82d0`. | V |
| `db3\saverlist.txt` | Same list format for the screensaver selection; a non-empty example is not measured. | S |
| `imagedata_star.pmp` | **Absent** from the 65 real `.pmp` columns of the sample 3.9 catalogue (a legacy column; the star is not a db3 column in 3.9). | V |
| File metadata | Nothing: no `xmp:Rating`, no EXIF rating is written by the saver. | S (absence in the saver tables) |

A tool that imports stars must therefore read **both** `star=yes` in the ini
files and `starlist.txt`. The ini copy is the portable one: it travels with the
folder; the list holds absolute paths and does not survive a move. The
`immich-go` parser reads only `star` (`== "yes"`) and `caption` from the ini
and does not look at `starlist.txt`. [IMG, V] See also the
[ini page](../storage/picasa-ini.md) §8.

Measured in a live run of the original (`[PPY:paritas-ellenorzes-archiv-1.md]`):
toggling a star on gave `[<file>.jpg]` + `star=yes`; toggling it off again
**removed the `star=` line but kept the (now empty) section header**. V

### 2.3 UI

| Gesture | Effect | Conf |
|---|---|---|
| **F4** (library view) | toggles the star of the selected pictures (`thumbui/startoggle`); a yellow star appears on the thumbnail and the left list gains a virtual album **Starred Photos (N)**. Measured live under Wine. | V |
| Ctrl+8 | table entry for the same toggle (`0x005e81e0`, `stars/yes` / `stars/no`) – in the library view it did **not** change the star in the live run (maybe only in the viewer). | V (observation) / ? |
| Edit ▸ **Select Starred** (`ID_SELECTSTAR`, "Csillagozottak kijelölése") | selects all starred pictures | S |
| Search bar toggle **Starred** (`searchcontainer/starsearch`) | restricts the grid to `]star` pictures | S |

Search toggles: [`search-and-filtering.md`](search-and-filtering.md). Writing
sequence of a star toggle (ini write + `backuphash` refresh vs list rewrite) is
not captured. ?

---

## 3. Captions

### 3.1 Persistence

| Where | Evidence | Conf |
|---|---|---|
| **IPTC 2:120 Caption/Abstract in the image file** (JPEG) | the caption setter (`CThumbDB` virtual slot `+0x50`, `0x00437cf0`) puts property `0xe4` into a metadata packet and writes it into the file through `0x009ed330` (an empty caption removes the property). IPTC 2:120 is max 2,000 bytes, repeatable. The scanner reads it back (`0x00426ddd`). With a `.thm` side file present, the IPTC goes into the `.thm` instead. Corpus: only 5 of 16,970 `jpg` sections have a `caption=` line. | V (binary + corpus) |
| `.picasa.ini` `caption=<text>` | used when the file write is *not* done: types for which the file branch of §3.2 does not apply, or a **read-only** file (attribute test `0x00992d50`). Written by the common ini-key writer `0x00454770` (5th argument 1 = refresh `backuphash`). 208 lines in an 859-file / 17,577-section corpus: `jpg` 5 of 16,970 sections, `bmp` 193 of 410, `mp4` 8 of 52, `mpg` 2 of 29 – all of the `jpg`/`mp4`/`mpg` ones and 186 of the `bmp` ones are in sections that carry `onlinechecksum` or `IIDLIST` (web-album-synced items). | V (binary + corpus) |
| db3 `imagedata_caption` (string) | 5 non-empty values in a 3,338-image catalogue | V |
| XMP `dc:description` | in the `metaSave` sample of a captioned JPEG ([MSV]); not traced in the single-photo setter, so it may belong to the *export* path only | S |
| EXIF `ImageDescription` (0x010e) | the tag is in Picasa's dictionary; no evidence that Picasa reads or writes it for captions | ? |

The `metaSave` sample (a JPEG with a caption, [MSV]) lists, in this order:
`pmp.caption`, `Exif.Image.Software:Picasa`, `Iptc.Application2.Caption`,
`Xmp.dc.description` and **no `ini.caption` line**, although its `ini.*` block
shows crop/faces/filters. That agrees with "JPEG caption: db3 + file, not ini".

### 3.2 Where a caption edit goes (the single-picture setter)

Flow of `0x00437cf0`, measured on 3.9.141 (`[PPY:paritas-ellenorzes-archiv-1.md]`
#7024). A caption is always set for **one** picture at a time:

1. If the new text is byte-identical to the old one, nothing is written. V
2. The in-memory text and the text/search index are updated **before** any
   file write. S
3. File write branch – taken when *(a `.thm` side file exists **or** the image
   record's type code `+0x18` is `2`)* **and** the file is not read-only **and**
   the image is not inside an `iPhoto Library`/`Photos Library` (`Masters`,
   `Originals`): IPTC `0xe4` is written into the `.thm` if it exists, else into
   the image itself, via a temporary file. On success the `caption` key of the
   ini section is **nulled** (presumably deleted – not confirmed), and
   `backuphash` is refreshed. V (flow), ? (null = delete)
4. Otherwise the caption goes to the ini: `caption=` + `backuphash` (`0x00454770`).
   V
5. Images inside an iPhoto/Photos library cannot be edited at all (the field is
   read-only; the setter writes nothing). S
6. A failed file write returns an error code that the caller **discards**; there
   is no message. A failed ini write is equally silent. V
7. No undo record is created by this path (whether Edit ▸ Undo covers captions
   is open). ?

The meaning of type code `2` is not stated in the sources; the *Adjust Date*
tool treats catalogue type 2 as the JPEG case (§6.2), so "JPEG" is the working
reading. I

So the field-note claim "JPEG: IPTC, not the ini" ([FBU], repeated in the
research notes on the ini format) holds for the normal case. The 208
`caption=` lines are almost all web-synced items (201 of them carry
`onlinechecksum`/`IIDLIST`); what the 7 other `bmp` sections are, and why web-synced items
keep a local caption, is not explained. A reproduction of the read-only case
is missing.

Consequence for a tool: read **all** of IPTC `2:120` (also from a `.thm`
side file), ini `caption=` and, when a catalogue is available, the db3
column; for JPEGs trust the file first (§9).

### 3.3 Editing in the UI

* The only caption editor is the **bottom strip of the viewer/editor (edit
  panel)**: `editpanel/caption` (type `CTextCaptionNode`, placeholder text
  *Make a caption!*), the toggle `editpanel/captionbutton` (tip *Show/Hide
  Caption*, state in `Preferences\LastCaptionButton`) and the trash button
  `editpanel/captiontrash` (tip *Delete this caption*; disabled while the caption
  is empty). The grid thumbnails and the Properties panel only **display**
  captions. V (binary/string reading)
* **Enter** saves; **Esc** discards and restores the stored text; a click
  outside the field or focus moving elsewhere **saves**; a common "edit gate"
  (`0x005f8d80`, 14 callers, among them the save thread and the Ctrl+F9 step)
  commits a pending caption before tool changes, focus changes and saves. V
* **Typing starts a caption**: with the viewer in focus, a printable key
  (0x21–0xFE, no Ctrl, not Space/Tab, no tool active) is appended to the caption
  and the field enters edit mode; Backspace deletes the last character; a
  straight `"` is replaced by U+201C. If the strip is hidden, typing
  switches it back on. S
* **Delete** asks (`IDS_CONFIRM_CAPTION_TRASH`) *"Biztosan törli a kép
  feliratát?"* in the Hungarian resource (the English text is not in the
  sources), buttons "delete caption" / "No", title = the application's
  confirm title; only *yes* deletes. V (binary) / ? (EN wording)
* Pasting over a non-editing caption that already has text asks for
  confirmation (`CTextEditNode::confirm`, button *Replace*) and saves at once;
  pasting while editing inserts without question. S
* Two commands look like caption commands but are not: *Edit ▸ Copy Text /
  Paste Text* (`ID_EDIT_COPYTEXT` `0x9ded`, `ID_EDIT_PASTETEXT` `0x9dee`)
  handle the **Text tool layer**; *Edit Folder Description…*
  (`ID_ALBUM_EDITCAPTIONS` `0x9c69`) edits a folder/album description (§5). V
* Whether the video caption is editable and where it is stored: not established
  (the keyboard path is not blocked for video). ?
* Whether surrounding spaces are trimmed on save is not known (a helper is
  called on the text, its effect is unresolved). ?
* The ini value is stored raw on one line; how a multi-line caption is encoded
  is unknown. ? Values must not be trimmed by a reader (`[IMG]` does not).
* Old ini files may be non-UTF-8 (no `[encoding]` header): a "lossy" re-save by a
  third-party tool turns accented characters into U+FFFD, irreversibly. This
  is a tooling pitfall, not Picasa behaviour. S
* When the ini is *read* (`0x00456610`), the whole caption value is handed to
  the same `CThumbDB` slot `+0x50` as one item, whereas `keywords=` is split at
  commas and each element handed to slot `+0x5c`. V (binary); what the slots do
  with the text (word splitting for search) is unresolved
  ([`search-and-filtering.md`](search-and-filtering.md)).
* **View ▸ Thumbnail Caption** has five radio modes – `ID_CAPNONE` (None),
  `ID_CAPFILE` (Filename), `ID_CAPFULL` (Caption), `ID_CAPRES` (Resolution),
  `ID_CAPTAG` (Tags) – stored in `Preferences\captionmode` (default `0`); display
  only. The numeric value per mode is not captured. The slideshow has its own
  caption display (`oneup/caption`). S
* A caption change refreshes the ini section's `backuphash`. V

---

## 4. Keywords ("tags")

### 4.1 Persistence

| Where | Detail | Conf |
|---|---|---|
| `.picasa.ini` `keywords=` | comma-separated, e.g. `keywords=beer,empanadas,keyword with spaces`. The reader splits at `0x2c` and hands each element to the `CThumbDB` slot `+0x5c` (§3.3). Spaces are legal. A keyword that itself contains a comma has no known escape: the Tags panel's Add field splits typed text at commas, so such a tag cannot be created through the UI. The key does **not** occur among the high-count keys of the corpus (fewer than 42 lines, perhaps 0). In the one measured original run, tagging a JPEG left **no `keywords=` line** (only a `backuphash`). | S |
| db3 `imagedata_tags` | the keyword list, comma-separated; 342 non-empty rows in a 3,338-image catalogue; the only column of type `0x06` | V |
| db3 `imagedata_tagdate` | OLE variant time of the last tag change; 115 rows | S |
| IPTC 2:25 Keywords (key `0xca`) | the Properties panel's *Keywords* row reads key `0xca`; the JPEG saver **merges** the source file's keywords with Picasa's (union) when exporting; the measured end state of a Tags-panel edit on a JPEG (no ini line) is consistent with a write into the file, but the writer behind the panel's add path was not traced | S |
| XMP `dc:subject` | the XMP builder is fed the refreshed keys; whether `dc:subject` is written is inferred (the ini page of this repo lists it) | I |
| Hierarchical keywords (`lr:hierarchicalSubject`) | the `lr:` namespace is **not** registered by Picasa; Lightroom keyword trees are not interpreted | V (namespace list) |

A `BKTag %s` string in the binary is a *backup set name*, not a keyword
([`backup.md`](backup.md)). V

### 4.2 The Tags panel (Ctrl+T)

The right-drawer **Tags** panel (View ▸ Tags, `ID_CAPTAG` = cmd `0x9d2c`,
shortcut **Ctrl+T**; **Ctrl+K** also opens it in the live test) has:

| Control | Text (EN) | Behaviour | Conf |
|---|---|---|---|
| Label | `Type in a tag to add:` | – | V |
| Input field with autocomplete (`TagPanel::AutoComplete`) + add button | button tip `Add tag to the currently selected items`; Enter adds without the button | the text is **split at commas**; every non-empty token is added separately. Empty text → modal help (`TagPanel::notify_notext`): *Type in a tag (word or phrase) in the text box to the left of the button you just pressed. Then press the button again to add the tag to the selected items. (TIP: Press `<ENTER>` after you type in your tag to automatically add the tag without pressing the button)*. If some tokens fail: *Some of the text you entered could not be added as a tag.* (what makes a token fail is not known) | V |
| Info line | `Tags in %s:` (one picture), `Tags in the current selection:`, `Tags in the current selection (whole album):` | the choice follows the selection (the exact "whole album" predicate is unresolved) | V / ? |
| Tag list (`taglist`) | one row per tag of the selection, each with a remove button, tip `Remove this tag from the selected items`; a quick-tag button's tip is `Add tag: %s` (`TagPanel::tip_fmt`) | the order is derived from the disassembly only (count descending, then tag name reversed) – unverified | V / I |
| Quick Tags | label `Quick Tags:`, ten buttons, a gear (`quick_config`, tip `Configure Quick Tags`) | see §4.3 | V |

* **Mass tagging confirmation:** applying a tag to **more than 30** items asks
  (`CThumbUI::keyword_warning_fmt`): *You have a fairly large number of items
  selected. Are you sure you want to apply this tag to all %d items?*
  (measured at function level: count 30 → no question, 31 → question; the
  routine returns before touching any item when the answer is No). V
* The autocomplete candidates come from the library's tag set **loaded once**
  when the panel is initialised (`0x00639c00` → `0x00437380`); tagging does
  not refresh the list, so a tag created this session may be missing from
  suggestions until the panel is re-created. V (binary reading)
* The panel itself does not say where the data goes: the add path
  (`0x0063bed0` → `CThumbUI::IKeywordUpdate` slot `0x0065b4b0` → `0x0065b590` /
  indexer `0x004d9aa0`) does not reach an IPTC or ini serialiser in the traced
  code, so the concrete writer is **unresolved**. A live run of the original
  that added a tag to a JPEG ended with a `backuphash` line and **no**
  `keywords=` line in the ini. After an add or remove the panel is told only
  `selection_changed`. ?
* The **Properties** panel's *Keywords* row (dictionary key `0xca` = IPTC
  Keywords) has a context-menu item *Edit Tags* (`PropertiesPanel::edit_keywords`,
  cmd `0x9d2c`) that **toggles the Tags panel**; it does not open a modal
  dialog. S

Geometry of the panel: [`../gui/right-drawer.md`](../gui/right-drawer.md).

### 4.3 Quick tags

* Ten slots, laid out 2 · 3 · 2 · 3. Registry (all under
  `Preferences`): `quicktags::tag0` … `tag9` (value `]empty` = an empty slot,
  shown as `?`), `quicktags::enable_recents` (default `1`: *Reserve top two
  buttons for recently used tags*), `quicktags::recent0`, `quicktags::recent1`.
  S
* Clicking an **empty** slot (value `]empty`) opens the *Configure Quick Tags*
  dialog (`QuickTagConfigDlg`, edit boxes `edit_0`–`edit_9`, OK/Cancel and
  **Autofill empty boxes above with commonly used tags**, one-shot with no
  stored setting); tooltip `Click to configure quick tags`. V
* Clicking a filled slot adds that tag to the selection (same add path as the
  input field, including the >30 confirmation: quick tags raise `quicktag_%d`
  events that run into the same add routine `0x0063bed0`). V (binary path)
* With *recents* on (`enable_recents` ≠ 0, default when the key is missing), the
  first two buttons show `recent0`/`recent1` and slots 2–9 show `tag2`…`tag9`.
  Every add through the panel calls the recents helper (`0x0063c120`): if the tag
  is already in slot 0 or 1 nothing moves; otherwise the old slot 0 slides to
  slot 1, the new tag becomes slot 0 and the old slot 1 drops out. Only the two
  `recent%d` keys are written, never the ten `tag%d`. With *recents* off the
  helper is not called. S
* **Autofill** (one-shot; no persistent setting) fills the *empty* edit boxes from
  the library tag list, skips tags that are already there or duplicated, and
  starts at box 0 or box 2 depending on the *recents* checkbox. S
* The dialog's check box is worded *Reserve top two buttons for recently used
  tags*; its OK/Cancel save or discard `tag0`…`tag9` and `enable_recents`. S

### 4.4 Quick sanity facts

| Fact | Conf |
|---|---|
| Keywords are the user-visible name of Picasa "tags"; the same word appears in the `tags` column, the search token and the Tags panel. | I |
| Face names are stored as face rectangles + contacts (`faces=`, `[Contacts2]`), not as keywords; no source shows a keyword write for a named face. The Lightroom plug-in JFR *creates* Lightroom keywords for them under a parent keyword **Picasa Faces** ([`faces-and-people.md`](faces-and-people.md)). | I / V (JFR) |
| `Iptc4xmpExt:PersonInImage` is not written for named faces. | V ([PPY:picasa-metaadat-tulajdonsagok.md], §E "a named face does NOT go under PersonInImage") |

---

## 5. Descriptions and other text fields

| Field | Where | Meaning | Conf |
|---|---|---|---|
| `[Picasa] description=` | folder section | the folder's description text ("folder caption") | V[FBU,IMG] |
| `[.album:<token>] description=` | album section | album description | V[FBU] |
| `[Picasa] name=` / `[.album:…] name=` | – | display names, not captions | V |
| `[Picasa] location=`, `[.album] location=` | – | free-text *place* label, unrelated to `geotag=` ([`places-and-geotagging.md`](places-and-geotagging.md)) | V |
| `text=` + `textactive=` | image section | the text-overlay of the *Text* tool (a length-prefixed string); not a caption | S ([`editing-tools.md`](editing-tools.md)) |
| EXIF `ImageDescription`, XMP `dc:title` | file | no use found | ? |

---

## 6. Date taken

### 6.1 The date Picasa uses

The library "Date" sort, the *File Date* row of the Properties panel and the
timeline use the **first of the two FILETIMEs of the `thumbindex.db` record**
(record offset `+4`):

* value = EXIF **`DateTimeOriginal`** (0x9003; dictionary key `0x37`) of the file;
  if the file has none, the **file's modification time**; for a video (no EXIF
  date) the mtime at scan (2,695/2,695 equal in a sample);
* it is **frozen at the first scan** and never refreshed by the folder scanner;
  only the *Adjust Date and Time* tool changes it;
* IPTC 2:60 (TimeCreated) / 2:62 (DigitalCreationDate) and 2:63
  (DigitalCreationTime) / 2:65 (OriginatingProgram) share a dictionary key with
  an EXIF date property (`DateTimeOriginal` or `DateTimeDigitized`; the two
  descriptions of the dictionary disagree by one entry, see
  [`../storage/metadata-interop.md`](../storage/metadata-interop.md) §2.4), and
  which value wins is not measured (IPTC 2:55 DateCreated has its own key);
* the sentinel `949998.0` (OLE date 4501-01-01) means "no date";
* local ↔ UTC conversion uses the machine time zone at the moment of the
  conversion (`TzSpecificLocalTimeToSystemTime(NULL, …)`), so the stored FILETIME
  is UTC but displayed local time depends on the zone in force.
  V

The second FILETIME (`+0x0c`) is the **file mtime** (the CSV header "Access
Time" in some tools is a misnomer), refreshed with the file size (`+0x14`) at
each scan. Measurements: the first field matched capture times embedded in file
names 59.5 % (seconds) / 91.8 % (minute) of the time, the second 25.4 %.
Details and the record layout: [`../storage/thumbindex-db.md`](../storage/thumbindex-db.md). V

### 6.2 Tools ▸ Adjust Date and Time…

Command `ID_TOOLS_ADJUST_TIMESTAMP` (`0x9e0e`), dialog resource `offsettime.fen`,
worker `AdjustTimeThread`. Title `Adjust Photo Date - %d items` (more than one
item); progress text `Setting photo dates`. Controls: `currentdate`,
`currenttime`, `newdate`, `newtime`, a thumbnail and the radio group
`adjust_type`. V

| Mode | Label (EN) | Effect |
|---|---|---|
| `relative` | *Adjust all photo dates by the amount* | add the same delta to every selected picture |
| `absolute` | *Set all photos to the same date and time* | all pictures get the new date/time. A **single** selected picture always takes this branch. |

What is written (binary reading, S for the details):

1. Both workers set the metadata property `0x37` = EXIF `DateTimeOriginal`.
2. **JPEG** (catalogue type 2): the *source file's* EXIF is rewritten through a
   temporary file (`.tmp`) that replaces the original (`0x009ed330` →
   `0x009eb290` → `0x00994400`). The file's create/access/write times are saved
   and restored, so the file times do **not** change. Only `DateTimeOriginal` is
   in the property set: `DateTime` (0x0132) and the XMP date are not touched
   by this tool.
3. **Fallback** (non-JPEG types, videos, or a failed EXIF write): `SetFileTime`
   sets only the file's **creation time** to the new date (access/write times
   unchanged). Catalogue types handled: 2, 3, 6–18, 21–24, 26, 27–29, 31 and
   1001; video types are 8 (.avi), 10 (.mp4/.mpg/.mts), 11 (.wmv).
4. In every case the record's **first FILETIME** in `thumbindex.db` is rewritten
   (offset setter `0x004ef3c0`: `+4 += Δ·10⁷`; absolute setter `0x004ef5a0`), so the
   library re-sorts immediately.
5. No `.picasa.ini` key is written by this operation (statement about the
   observed call chain). The db3 `imagedata` columns are not mentioned in the
   chain either. I

So the original JPEG **is modified in place** by this tool – as it is by a
caption edit (§3.2) – unlike the usual non-destructive Picasa edits (crop,
filters, rotation); whether a `.picasaoriginals` backup is made for these
metadata writes is not stated. ?

Menu geometry and wording: [`../gui/menus.md`](../gui/menus.md).

---

## 7. The Properties panel (read-only)

The right-drawer **Properties** panel (title `PropertiesPanel::title`; opened
with Alt+Enter) consists of a header text and a
single list (`propertieslist`); it has no inputs, only a context menu on the
*Keywords* row (§4.2). [`../gui/right-drawer.md`](../gui/right-drawer.md) holds
the geometry.

* Rows are produced only from the `runtime/properties.xml` chain, in that
  order; the shipped file has 44 elements (6 with `hide="1"`). The panel
  collects the values of all 335 metadata keys but prints only the chain
  elements; a row is **omitted** if the formatter fails or the first value is
  empty. Several values for one label are merged into one row with an expand
  arrow; the same value repeated *N* times is shown as `"%s (%d)"`. V
* The panel is **not** fed from the 14-compartment XMP schema table of the XMP
  reader; a binary scan of its construction function found no reference to it. V
* Numbers are printed with `%.3g` when 0.01 ≤ value ≤ 999, otherwise `%g`; the
  C runtime rounds exact halves away from zero (22.25 → `22.3`). V
* Rows documented in detail (position = 1-based place of the element in the
  shipped `properties.xml`):

| Pos. | Row | Source / rule | Conf |
|---:|---|---|---|
| 9 | **File Date** | the 1st thumbindex FILETIME (§6.1), formatted with the user's locale (`VarBstrFromDate`; date only at midnight); needs the file to be reachable | V |
| 15 | **CCD Width** | computed = `max(W,H) · unit_mm / FocalPlaneXResolution`, `unit_mm`: 1 → 25.4, 2 → 25.4, 3 → 10, 4 → 1, 5 → 0.001; no unit shown; row hidden if an input is missing or the result is 0 | V |
| 17 | **Aperture** | EXIF `ApertureValue` (0x9202) as the *raw APEX number*, `%.3g` | V |
| 28 | **JPEG Quality** | *estimated* from the JPEG DQT tables (IJG scaling: `5000/avg` if avg > 100, else `(200−avg)/2`; the last table wins) + a sampling suffix `(444)`, `(422)` or `(411)`; 4:2:0 is mislabelled `411`. A signed-read bug gives no row for estimates below about 38. | V |
| 30 | **People Tags** | names of named faces: from the **db3** first, otherwise from the file's XMP regions (MWG region wins over MP); unnamed faces are skipped; the same name twice → `Name (2)` | V ([`faces-and-people.md`](faces-and-people.md)) |

The *Keywords* row (dictionary key `0xca`) also exists; its position and its
exact data source (file IPTC vs. db3 vs. ini) are not given. ? The other rows
(modified date, orientation, make/model, exposure, focal length, F number,
embedded thumbnail, GPS latitude, white balance, …) come from the same chain;
only the five above are documented in detail in the sources.

---

## 8. Hiding, other per-photo flags (for completeness)

`hidden=yes` (Picture ▸ Hide / Unhide: Hide writes the key, Unhide deletes it),
`screensaver=yes`, `suppress` (reader group "metadata"). All are in the ini and
the corresponding internal tokens are `]hidden`, `]screensaver`. S
([`../storage/picasa-ini.md`](../storage/picasa-ini.md) §7).

---

## 9. Conflicts and priorities (what is known)

| Situation | Rule | Conf |
|---|---|---|
| Named face in db3 vs. XMP face region in the file | **db3 wins**; XMP names are shown only when the db3 has no named face | V |
| MWG region vs. MP region in the same XMP | the first MWG region clears the key; MP regions are then skipped (**MWG wins**) | V |
| Caption edit on a JPEG (viewer strip) | written **in place** into the original's IPTC 2:120 (or into a `.thm` side file); ini `caption` nulled; read-only file → ini instead | V |
| Caption edit on other types / read-only files | ini `caption=` | V |
| Export (JPEG saver): caption | the Picasa caption is written into IPTC 2:120, replacing the file's; behaviour for an **empty** Picasa caption is not measured | S |
| Export: keywords | **merge** (union) of the source's IPTC keywords and Picasa's | S |
| Export: `DateTimeOriginal` | kept if present; absent → source file mtime (measured on 202 sources without metadata); `DateTime` (0x0132) = export time | V (measured) |
| Export: GPS | the Picasa geotag overwrites the file's GPS when they differ ([`places-and-geotagging.md`](places-and-geotagging.md)) | S |
| Export: orientation, ICC | EXIF/XMP orientation and the ICC profile are **removed** (rotation is baked into the pixels) | V ([`../storage/metadata-interop.md`](../storage/metadata-interop.md)) |
| ini vs. db3 for the same fact | the db3 is the live store; the ini is an output file that a running Picasa does not re-read; the Lightroom plug-in author moved from the ini to the database in 2014 because "modern Picasa versions did not always keep INI files up to date" | S [JFR] |
| ini `caption=` vs. the file's IPTC caption when both exist (e.g. web-synced item) on display | **not established** | ? |
| IPTC 2:60/2:62 vs. an EXIF date | not established (shared dictionary key; which EXIF property is unresolved) | ? |
| Star in ini vs. `starlist.txt` | both are written; which wins on disagreement is not established | ? |

There is **no general EXIF > IPTC > XMP > ini priority rule** documented for
Picasa; the table lists every case that was actually traced.

---

## 10. Recipe: reading the descriptors without Picasa

1. **Stars:** union of `star=yes` (all ini files) and the lines of `starlist.txt`
   (match by absolute path, case-insensitive on Windows).
2. **Captions:** read the file's IPTC 2:120 (also from a `.thm` side file when
   present) and XMP `dc:description`, the ini `caption=` and, when a catalogue is
   available, the db3 column. For JPEG the IPTC copy is the one Picasa itself
   writes; the ini copy exists mainly for non-JPEG, read-only and web-synced
   items. Keep both if they differ. Do not trim.
3. **Keywords:** union of ini `keywords=` (split at `,`), IPTC 2:25, XMP
   `dc:subject`, and the db3 `tags` list when a catalogue is read. Deduplicate
   case-insensitively; keep the original case. Do not treat face names as keywords.
4. **Date taken:** EXIF `DateTimeOriginal`; else the file mtime. If the library was
   edited with *Adjust Date and Time*, the file's EXIF already carries the new
   date (JPEG), whereas for other formats only the creation time and the
   thumbindex changed – look at the thumbindex's first FILETIME as the
   authoritative "Picasa date".
5. **Do not** expect a geotag or a star in the *file* unless the file was
   exported; captions and keywords of JPEGs *are* in the file.

### Pitfalls

| Pitfall | Why |
|---|---|
| Reading only `star=yes` | misses stars kept only in `starlist.txt` |
| Reading only the ini for captions | JPEG captions normally live only in IPTC (and the db3) |
| Treating the first FILETIME as a file time | it is the metadata date frozen at first scan |
| Splitting keywords on `;` or `/` | the separator is `,`; no hierarchy exists |
| Trimming or case-folding caption values | spaces can be meaningful |
| Writing an ini while Picasa runs | not re-read; may be overwritten ([`../storage/picasa-ini.md`](../storage/picasa-ini.md)) |
| Expecting `rating=` | read-only legacy key, never written |
| Modifying originals' metadata | Picasa itself rewrites IPTC (captions) and EXIF (Adjust Date) in place; a migration tool that compares file hashes or mtimes will see changes |

---

## 11. Claims in `overview.md` checked here

| `overview.md` statement | Verdict |
|---|---|
| §2.2 (lines 50–52): "added a tag … Picasa wrote the change there [the ini] first"; the central DB can be rebuilt from the sidecars | **Partly wrong for tags/captions**: for JPEG both are written into the file's IPTC (caption: V; tag: end state observed), not the ini; the ini carries them for non-JPEG, read-only and web-synced items. Stars (`star=yes`), crops and named faces are in the ini; the `starlist.txt` copy, unnamed faces, suggestions, templates and the person-album structure are not. |
| §5.2 (line 145): two-way caption/geotag sync with the web | **Unverified** in every source; see [`web-albums.md`](web-albums.md). |
| §6.2 (line 176): copying photo folders preserves starred photos | **True** for the ini copy (`star=yes`); the `starlist.txt` entry is an absolute path and is not portable. |

---

## Open questions

1. **What does the Tags panel's add/remove write for a JPEG** – IPTC 2:25 in the
   file, the ini, the db3 `tags` column – and is XMP `dc:subject` written? Only
   the end state (no `keywords=` line) was observed. (§4.2)
2. **Caption setter:** what does the record type code `2` stand for, is the
   nulled ini `caption` key really deleted, is whitespace trimmed, can a video
   caption be edited, and is Edit ▸ Undo aware of captions? (§3.2, §3.3)
3. Why do web-synced items (201 of the 208 `caption=` lines) carry a local
   `caption=` line? (§3.1)
4. Is `starlist.txt` rewritten on each toggle or periodically, is the ini written
   with it, and which wins on disagreement? (§2.2)
5. What does *Adjust Date and Time* do to db3 `imagedata` columns, and is a
   `.picasaoriginals` backup made before the EXIF rewrite? Which EXIF date
   property do IPTC 2:60/2:62 share a key with, and which value wins when both
   exist? (§6; `metadata-interop.md` §2.4)
6. Meaning of the reader-only `rating` key; data source of the Properties
   panel's *Keywords* row. (§2.1, §7)
7. Escape rules for multi-line captions and for keywords containing commas.
   (§3.3, §4.1)
