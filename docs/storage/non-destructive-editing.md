# Non-destructive editing: edit, Save, Undo Save, Revert

How Picasa keeps edits as a recipe next to the picture, when it finally rewrites
the file, where the original goes, and what each undo command does to the file,
the `.picasa.ini` and the database. The recipe vocabulary itself is in
[`filters-reference.md`](filters-reference.md), the ini keys in
[`picasa-ini.md`](picasa-ini.md), the editor UI in
[`../features/editing-tools.md`](../features/editing-tools.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [OVW], [FBU], [MSV], [PPY]
```

Tags: `V` verified (two sources, or a measured run on a real Picasa 3.9),
`S` single source, `I` inferred, `?` unknown
([`../00-conventions-and-sources.md`](../00-conventions-and-sources.md)).
"Measured" below means observed on a running Picasa 3.9.141 with a 1024×256 test
JPEG, reading the folder, both inis and the database after each step
`[PPY:paritas-folyamat-7327.md]`. "Binary reading" means a reading of the
executable (function addresses given) that was not confirmed by a run.

## 1. The model in one page

A picture can be in one of four states. The state is *not* a flag in the ini; it
is the combination of what exists on disk.

| State | Picture file | `.picasaoriginals/<file>` | Main-folder ini section | Originals-folder ini section | DB flags |
|---|---|---|---|---|---|
| **Unedited** | original | – | none, or metadata only (star, caption…) | – | – |
| **Edited, not saved** | **original, unchanged** | – | `filters=…` (+ `crop=`, `rotate=`…) and `backuphash` | – | edited |
| **Saved** (File ▸ Save) | **new JPEG with the edits baked in** | the original bytes, original mtime | only `backuphash` (+ unrelated keys such as `star`) | the **previous** chain: `filters`, `moddate`, `width`, `height`, `text`, `textactive`, … | revertable |
| **Baked tool applied** (Retouch, Red-eye) | new JPEG, **written at Apply** | the original bytes | `filters=retouch=1;` + `backuphash` | `filters=retouch=1;` + `moddate`, `width`, `height`, `textactive=0` | revertable |

Consequences:

* Everything the user did before Save is **a text line in the ini**; the JPEG on
  disk is untouched and external programs see the unedited picture `V`.
* Save is the only step that rewrites pixels (apart from Retouch/Red-eye, §4) and
  it **always writes a JPEG** (§5.3).
* Whether a picture is "saved" is answered by the originals folder and the db
  `revertable` column, not by a key such as `saved=yes` (no such key exists in
  859 real inis) `V`.
* The db stores the same chain in `imagedata.filters` and the undone steps in
  `imagedata.redo`, plus `edited` and `revertable` columns; the ini is the
  persistent source and the db is rebuilt from it (`albumdata_inisync`; see
  [`picasa-ini.md`](picasa-ini.md) §9 and [`pmp-tables.md`](pmp-tables.md)).
  Status byte of an image record: bit 6 (`0x40`) = unsaved edit, bit 7 (`0x80`) =
  revertable `S[PPY: binary reading at 0x005cb1a0]`.

## 2. Editing (before Save)

### 2.1 What is written, and when

* **Apply** in a tool (Crop, Straighten, Red-eye, Retouch, Text, Tuning, an
  effect, a one-click button) writes the edit into the main-folder ini **at once**.
  A Straighten Apply followed by a Save dialog left unanswered already produced
  `filters=tilt=1,0.391249,0.000000;` and `backuphash=17619`, while the file was
  unchanged (32,017 bytes, mtime from before the run) `V` (measured).
* A **Crop** Apply produced three lines: `backuphash=29739`,
  `crop=rect64(370025009ebfdfff)`, `filters=crop64=1,370025009ebfdfff;` `V` (measured).
  The key order in the section is not stable (`backuphash` came before or after
  `filters` in different runs); a reader must not depend on it.
* Live previews, slider drags and a **Cancel** write nothing (the tool, reopened,
  is fresh: no stored spot, no stored slider) `V` (measured).
* Every edit re-stamps `backuphash` ([`picasa-ini.md`](picasa-ini.md) §6). An
  edit of the **Text** tool does not (`textactive` does not trigger a refresh).
* The edit also goes into the db record at once; the thumbnail is re-rendered
  from the chain ([`thumbnail-cache.md`](thumbnail-cache.md)).

### 2.2 Chain semantics while editing

* One-click and slider tools append an entry; the chain order is the order of the
  edits; duplicates are possible ([`filters-reference.md`](filters-reference.md) §2.3).
* **Straighten** does not edit the existing `tilt` entry: the tool reopens with
  its slider at the centre (the saved value is not reloaded), works on the
  **already straightened** picture, and a second Apply **appends a second
  `tilt` entry** (`filters=tilt=1,0.391249,0.000000;tilt=1,-0.399233,0.000000;`;
  both entries are kept, both applied in order) `V` (measured).
* **Crop** follows the update-in-place/append rule of
  [`filters-reference.md`](filters-reference.md) §2.4; the separate `crop=` key
  always mirrors the last `crop64`.
* **Text** lives in the `text=`/`textactive=` keys, **not** in `filters=`
  ([`picasa-ini.md`](picasa-ini.md) §7.5). It has **no** Undo/Redo entry: the
  buttons stay disabled after a text Apply `V` (measured). "Clear All" plus Apply
  removes both keys again `V`.
* The editor's **Undo** button is labelled after the last entry ("Undo
  Straighten", "Undo Crop", "Undo Retouches"); Redo is labelled the same way. The
  stack shown comes from `filters` (undo list) and `redo` (redo list) of the
  record `S[PPY: binary reading]`. Undone entries are kept in `redo=`; any new
  entry empties the redo list.

### 2.3 Which key holds which edit

| Edit | Where it is stored | Applied how |
|---|---|---|
| quarter-turn rotation (Picture ▸ Rotate Right/Left) | `rotate=rotate(N)`, N = 0–3 clockwise quarter turns, not in the chain | background job (`0x005eef30`, +90° or 270°) `S` |
| mirror | `flipped=flipped(N)` bitmask 1/2/3 | `S[PPY]` |
| free-angle straighten | `tilt` entry in the chain (angle × 0.2 rad) | chain |
| crop | `crop64` entry in the chain **and** the mirror key `crop=rect64(…)` | chain |
| red-eye, retouch | bare flags `redeye=1;` / `retouch=1;` in the chain; the pixel change is **baked into the file at Apply** (§4) | file |
| text overlay | `text=` + `textactive=` | after the chain `S` |
| everything else (Basic Fixes, Tuning, Effects) | chain | chain |
| video trim | `moviestart`/`movieend` chain entries ([`filters-reference.md`](filters-reference.md) §4.9) | player/export |

The geometry order when all are present is: original → flip → rotate → chain
(crop is a chain entry) `I[PPY]`.

Is the **chain's `crop64` or the key `crop=`** what the viewer/renderer reads? Not
settled: one export of a chain `crop64;Vignette` without a `crop=` key came out
uncropped (1600×1200). A writer should always write both, keeping them equal
(761 of 761 corpus pictures do) `?`.

### 2.4 Hidden and starred pictures

`hidden=yes` and `star=yes` are written and removed by Picture ▸ Hide/Unhide and
the star control. They are metadata, not edits; they do not touch the chain, do not
create `.picasaoriginals`, and survive Save, Undo Save and Revert `S`.

## 3. Save (File ▸ Save, Ctrl+S, "Save to Disk")

### 3.1 The prompt

Command `ID_FILE_SAVE` (`0xe103`, Ctrl+S). The dialog titled **Save** reads
"Save changes to disk? A backup of this file will be made.", with the check box
"Do not ask me again." (off by default), buttons **Save** (default) and **Cancel**
`V` (measured on several runs). Cancel writes nothing; the chain stays in the ini.
A "Save to Disk" button/menu in the library applies the same save to every edited
picture of the selection or folder `I[OVW]` (the entry point is not documented in
the sources).

When the selection contains non-JPEG pictures, a second dialog warns first:
`typechange1` "This file will be saved as JPEG." (one picture) or `typechangeX`
"Non-JPEG files will be saved as JPEG. Click Skip to leave these files alone."
`S[PPY: binary strings]`.

### 3.2 What Save does, in order

Binary path `CFileSaveThread` (`0x00539020`) → processor `0x00467ca0` `S[PPY]`;
the effects below were measured on a retouched, a straightened and a text-edited
picture:

1. **Resolve the originals folder** (§3.3) and create it if missing.
2. **Put the untouched file into it** under the same name (a move, or a copy that
   keeps the mtime; the two cannot be told apart from outside). The backup has
   the **original size and modification time** `V` (measured).
3. **Render** the picture with the whole chain, geometry and text applied and
   **encode it as a JPEG** (IJG encoder, `0x00467ca0` → `0x0046b9cf` →
   `0x009d63f0`): size changes (32,017 → 23,239 bytes for a straightened picture).
   The result **replaces the file under the same name**; there is no PNG/TIFF
   encoder in Picasa 3.9.
4. **Open the ini of the originals folder** (`.picasa.ini` inside it, `0x0046b49b`)
   and write the **previous** state of the picture's section there: `filters`
   (the full chain), and the keys `moddate` (the pre-save file time as FILETIME,
   [`picasa-ini.md`](picasa-ini.md) §6), `width`, `height`, `textactive`, and
   `text` when present; also the keys `crop`, `rotate`, `flipped` when set `S`.
   Order in the written section: `filters`, `moddate`, `width`, `height`, `text`,
   `textactive`.
5. **Rewrite the main-folder section**: the chain (`filters`), `redo`, `text` and
   `textactive` are **removed** `V` (measured for `filters`, `text`,
   `textactive`); `crop`, `rotate`, `flipped` move with them `S[binary]`;
   `backuphash` is re-stamped. A typical section after Save is just
   `backuphash=45837` (plus unrelated keys such as `star=yes`) `V`.
6. Update the db record (`revertable` bit set, `edited` bit cleared, new file
   size/time `S[binary]`); the editor's Undo button now reads **Undo Save** and
   Redo is disabled `V` (measured).

Measured example (synthetic test image, a text overlay saved; the text is
replaced by a placeholder of the same length):

```text
; main folder .picasa.ini, after Save
[gray_ramp.jpg]
backuphash=26742

; .picasaoriginals/.picasa.ini, after Save
[gray_ramp.jpg]
moddate=f06c8b392f7bdd01
width=1024
height=256
text=1;135;12;SampleText01;Times;0.316406,0.144531,0.033333,0.000000;v1,4294967295,4278190080,128.000000,1.000000,0.000000,1.000000,700,256,49152;;
textactive=1
```

Before the Save the `text=`/`textactive=` lines were in the main section. After a
straighten Save the originals section was
`filters=tilt=1,0.391249,0.000000;tilt=1,-0.399233,0.000000;` + `moddate` +
`width=1024` + `height=256` + `textactive=0` `V` (measured); `textactive=0` is
written even when the picture has no text.

### 3.3 The originals folder: name, lookup, collisions

| Fact | Detail | Conf |
|---|---|---|
| Names | hidden **`.picasaoriginals`** (54 of 181 corpus folders, folders dated 2009–2016) and the older visible **`Originals`** (127 folders, 2005–2009). One level, directly inside the picture's own folder. | V[PPY corpus] |
| Lookup (existing original) | `0x00462ba0`: try `.picasaoriginals`, if that candidate does not exist try `Originals`, if neither exists fall back to `.picasaoriginals` | S[binary] |
| A new Save | creates the hidden `.picasaoriginals` and puts `<same file name>` in it. A folder that already has an `Originals` folder (from Picasa 2) keeps using it | S |
| Content | one file per saved picture **with the same name**, plus one `.picasa.ini` that holds the *previous* state for every saved picture. `.THM` companions of videos are moved along with their movie | V/S |
| Ini inside | 52 corpus originals folders have a `.picasa.ini`: 172 sections with `filters=`, **0** with `redo=`, **0** with `backuphash=`; 26 of the 172 chains equal the chain in the parent folder's section, 146 differ or the parent section is gone | V[PPY] |
| Collisions | **no rule found**: what happens when a saved picture's name already exists in the originals folder (a second Save after Undo Save is not an issue because the copy is removed; a new file with the same name from elsewhere is) is unknown | ? |
| Attributes | the visible name `Originals` is a normal folder; `.picasaoriginals` is hidden by name (and, on Windows, by the hidden attribute `S`) | S |

A tool that reads a library must treat both folder names as "originals" and must
not index their content as photos ([`../features/library-and-folders.md`](../features/library-and-folders.md)).

### 3.4 Lossless or re-encoded?

* **Save always re-encodes**: there is no code path that copies the bytes of a
  JPEG with a metadata update only. All baked chain entries, text and geometry
  require a render; the IJG compressor is called unconditionally `V[binary]`.
* **Rotation alone.** For a *rotated-only* picture (no chain, no text) the sources
  show a **lossless libjpeg transform** in the e-mail/export engine (`0x00a3ca10`,
  90° steps; `rotate(n)` with n mod 4 ≠ 0), a full re-render for flip-only
  pictures, and a re-render at the configured `jpegquality` (default 85) for
  anything edited. Whether **Save** (as opposed to e-mail/export) uses the lossless
  transform for rotate-only pictures is **unknown** `?`; the editor's rotate path
  was not traced. The "Modified?" test (`0x004296a0`) returns 1 for an active text
  block, a non-empty `filters`, a valid `crop64` or `flipped(n>0)`, and 2 for
  `rotate(n)` with n mod 4 ≠ 0 `S`.
* Metadata written into the new JPEG by Save (Exif/IPTC/XMP preserved or rewritten)
  is described in [`metadata-interop.md`](metadata-interop.md) `?`.

## 4. Baked tools: Retouch and Red-eye write at Apply

`redeye` and `retouch` are the two tokens flagged **persist**. Unlike every other
edit, **their Apply writes the JPEG and the backup immediately**, without a Save:

* Measured on a 1024×256 JPEG: after one Retouch Apply and nothing else, the
  picture had grown from 32,017 to 32,178 bytes, `.picasaoriginals/<file>` held the
  original bytes with the original mtime, and **both** inis carried
  `filters=retouch=1;`:

  ```text
  ; main .picasa.ini
  [gray_ramp.jpg]
  backuphash=24536
  filters=retouch=1;

  ; .picasaoriginals/.picasa.ini
  [gray_ramp.jpg]
  filters=retouch=1;
  moddate=ea3589ad0a7bdd01
  width=1024
  height=256
  textactive=0
  ```

  `V` (measured; the infobar size changed on the Apply click itself).
* The flag in the main chain only marks the picture as baked. It has **no region
  data**; the corrected pixels are in the file. 113 corpus pictures carry a
  `redeye` chain together with a preserved original, which fits.
* Red-eye's own Apply was not measured; the persist flag, the corpus pairs and the
  same code path suggest identical behaviour `I`.
* **Undo Retouches** shows a modal **Confirm** dialog: "Retouch fixes cannot be
  recovered with redo. Are you sure you want to undo?", buttons **Undo** and **No**
  (default **No**). **No** changes nothing. **Undo** restores the original
  bytes and mtime, **deletes the backup**, **empties the originals ini to 0 bytes**
  (the file stays), leaves the main section with only `backuphash` and `moddate`
  (the restored file's FILETIME), clears `filters`/`edited`/`revertable` in the db,
  and **disables Redo** (label "Redo", greyed). A following Ctrl+S has nothing to save `V`
  (measured, high confidence).
* If a chain contains both baked and unbaked entries, Save writes the baked file again
  (`retouch=1;` stays in the originals chain as history) `I`.

## 5. Undoing a Save

### 5.1 Undo Save (the editor's undo button after a Save)

* Appears as the Undo label right after a Save ("Undo Save"); Redo stays disabled
  ("Redo Save" never appears) `V` (measured on four runs).
* **No confirmation dialog** `V`.
* Effect (measured on a text edit saved and then undone):
  the file is the pre-save file again (same size and **original mtime**); the
  `.picasaoriginals` copy is **gone**; the originals ini is **emptied to 0 bytes**;
  everything Save had moved there (`text=`, `textactive=1`, `moddate`) is **moved
  back to the main-folder section**; `backuphash` is re-stamped; the text is
  live on the picture again. A result section:

  ```text
  [gray_ramp.jpg]
  backuphash=45713
  text=1;135;14;SampleText02;Times;0.316406,0.144531,0.033333,0.000000;v1,4294967295,4278190080,128.000000,1.000000,0.000000,1.000000,400,0,49152;;
  textactive=1
  moddate=c479b1b73e7bdd01
  ```

  `moddate` here is the restored file's mtime as FILETIME; its main-section
  presence after an Undo Save is how a viewer can tell the section was restored
  `S`.
* This is the "Phase 3" of the project overview: **the edit parameters are kept**,
  so Picasa goes back to "edited, not saved". `V`
* The undo of a Save **of a chain edit** (Straighten, Crop…) was not measured: the
  button label and the ini content after it are `?`. By construction the chain
  returns to the main ini `I`.

### 5.2 File ▸ Revert

`ID_FILE_REVERT` (`0x9d9a`; also in the right-click menu of Folder, Album and
One-up views). Handler family `CThumbUI::FileRevert` (`0x0053b2e0`), prompt
"Revert to original version of file?". It is enabled only if the picture's status
byte has the **revertable** bit (a prior Save, so an original exists in
`.picasaoriginals` or `Originals`); it is greyed for an unedited or merely edited
picture, has **no shortcut**, and the editor panel has no Revert button
`S[PPY: binary]`.

It restores the original file, moves the saved chain back from the originals ini
and copies `moddate` back, as Undo Save does `S`. Differences between Revert and
Undo Save (confirmation, whether the edits survive) are `?`.

The context-menu command **Locate ▸ Original on Disk** (`locateorigondiskmenu_win`)
appears only for a single revertable picture and opens `.picasaoriginals` (or
`Originals`) with the original selected `S`.

### 5.3 Picture ▸ Undo All Edits (`ID_PICTURE_REVERT`, `0x9d2d`)

A different command that does **not** touch the originals folder (handler
`0x005ef3e0`). After a confirmation it removes the edit **tokens**: strips
`redeye`/`retouch`/`picnik` and then drops `filters=` (and `redo`) from the
section, and re-stamps `backuphash`. A measured run left only `backuphash=37968`
in the section `V` (measured).

* One picture: "This will remove all edits you have made to the current picture. Do
  you want to continue?" with **Remove Edits**; several pictures: a separate text
  and button; a movie: "Remove all movie edits?". Measured at runtime: even a single
  picture selected in the library shows the multi-picture wording, title
  "Confirm", buttons "Remove Edits"/"No", no "Do not ask again".
* Edits already baked into the file by Save, Retouch or Red-eye are **not**
  undone by it; use Undo Save / Revert for those `S`.
* Because `text`, `crop`, `rotate`, `flipped` are keys, not chain entries,
  whether they are also removed is `?`.

### 5.4 What "Revert" does *not* do

* It does not recompute `originhash`: the identity of the file is recorded **once at
  first discovery** and Save/Revert never re-hash the file `S[PPY: derived,
  disjoint from the 172 originals-ini sections]` ([`picasa-ini.md`](picasa-ini.md) §6).
* It does not delete `.picasaoriginals` itself or its `.picasa.ini` (0-byte inis are
  left behind) `V` (measured).

## 6. Crop, rotate, flip keys and the chain: how they relate

* `filters=` is the **recipe**; `crop=`, `rotate=`, `flipped=` are the geometry
  siblings, each is a section key of its own and each survives Save in the
  originals ini copy `S`.
* `crop=rect64(h)` mirrors the **last** `crop64` of the chain (761 of 761);
  there is no `crop=` without a `crop64`; the reverse can occur (a `crop64` and no
  key) and one export ignored such a crop `?`.
* `rotate(N)` is a quarter turn of the **original**; the chain never contains a
  rotation. Free rotation is `tilt` (≤ ±11.46°) in the chain.
* Rotating **without** other edits writes only `rotate=` and `backuphash`
  (the file is not touched until Save/export); `rotate(0)` stays after rotating
  back `S`.
* Because Save bakes everything, after Save the ini no longer has `crop`,
  `rotate`, `flipped`, `filters`; those exist only in the **originals** ini; they are
  restored to the main ini by Undo Save. A reader must not interpret the *absence*
  of `rotate=` after Save as "unrotated": the file is rotated physically.

## 7. Moving, renaming, deleting, external editing

| Situation | What happens | Conf |
|---|---|---|
| **Move/copy inside Picasa** (drag to another folder; handler `0x005ea420` → `0x00479870` → `0x00478780`) | opens both folders' inis, **writes the section into the destination ini**, and in the *move* branch **removes it from the source ini**; the `.picasaoriginals` copy and the `.THM` companion are handled by the same function; the empty source folder stays | S[PPY: binary] |
| **Rename inside Picasa** (F2, `rename.fen`, cmd `0x9d4f`) | the ini section is expected to be renamed; the originals-folder name is expected to follow; not documented | ? |
| **Delete from Disk** (cmd `0x9c9a`, Delete) | not documented; the section and the originals copy are expected to be removed with the file | ? |
| **File renamed/moved/deleted outside Picasa** | the section becomes an **orphan** (keeps the old file name); Picasa tracks files by name and mtime/size, not by content ([`picasa-ini.md`](picasa-ini.md) §9), so the edits are not found on the renamed file; the originals copy stays under the old name | I |
| **File replaced outside Picasa** (an external editor saves over it) | the db record is refreshed when the file's mtime changes (the rescan re-reads the file); the chain in the ini still applies to the **new** pixels, which can double-apply edits. A running Picasa also may not notice an ini edit until the image mtime changes | S[PPY] |
| **Edit in an external editor** (`ID_FILE_OPENINANEDITOR`, "Open File(s) in an Editor", Ctrl+Shift+O; also the Open With submenu) | needs an image selection; launches the external program on the file. What the ini and the originals folder do around it (does it back up the original first, does it clear the chain) is **not documented** | ? |
| **Backup (to disk/CD) and web upload** | do not write the edit recipe of the user's folder; backup uses its own `option_inifile` ini on the target ([`../features/backup.md`](../features/backup.md)) | S |

**Where this leaves a third-party tool**: treat the pair (file, section) as the
unit; when you move or rename a file also move or rename its ini section and,
if you want Undo Save to keep working, its entry in the originals-folder ini
and the same-named file in `.picasaoriginals`.

## 8. Save a Copy, exports and other outputs

* **Save a Copy / Export** render the chain into a **new** file; the picture's
  own section is **not** changed and no `.picasaoriginals` is created. The copy
  gets the name pattern `<name>-001.jpg`, `-002`… (`%s-%03lu`, up to 4096), sets
  Exif Software/Artist to "Picasa", XMP `dc:creator`/`xmp:ModifyDate`/
  `exif:DateTimeOriginal` and a Photoshop 3.0 (8BIM) block, and inherits the content
  key `originfast` of the source in the db; **no ini section is written for the
  copy** `S`.
* **Export to folder** has no output-format selector (size, JPEG quality, watermark,
  movie options); every picture is re-rendered JPEG through the same encoder
  (`CImageOutput::Execute`, `0x0073f320`). The export folder gets an ini with an
  `[encoding]` section only on the **export/CD path**, never for ordinary folders
  ([`picasa-ini.md`](picasa-ini.md) §5, §12).
* **Clipboard** (Ctrl+C) puts the current **preview bitmap** on the clipboard
  (window size unless 1:1), not the edited file `S`.
* **E-mail** (Picasa's own mail client mode) never sends the raw file: it renders
  at JPEG quality 85, 4:2:0 baseline (4:4:4 for non-JPEG sources), and uses a
  lossless 90° libjpeg transform for rotate-only JPEGs `S`.

## 9. Cross-check of `overview.md` §6.4

| §6.4 statement | Verdict | Evidence |
|---|---|---|
| Edits never touch the original file before Save; stored as a recipe in the folder's `.picasa.ini` (`Picasa.ini` in old versions) | **Corroborated** `V` | §2.1; `Picasa.ini` is the 2.x name (`picasa-ini.md` §2) |
| The ini is created/appended at the *moment of the edit* | **Corroborated** `V` | Apply writes it at once (§2.1) |
| Example `crop=rect(6867,b9a,908c,ed64)` | **Wrong format** | real forms are `crop=rect64(<hex>)` and `crop64=1,<hex>` (§2.3) |
| Example `filters=1` | **Wrong format** | a chain is `name=1[,p…];` repeated (`filters-reference.md` §2) |
| Picasa applies the ini on the fly; other programs see the unedited file | **Corroborated** `V` | §1 |
| "Save to Disk"/File ▸ Save commits; the **original is moved** to a hidden `.picasaoriginals`, an edited JPEG replaces it under the same name | **Corroborated** `V`, with a detail: the original is *copied* with its mtime preserved and the baked JPEG overwrites the file (not a move). Visible `Originals` folder is the pre-2009 name | §3.2–3.3 |
| Original lands in `.picasaoriginals/` created if missing | **Corroborated** `V` | §3.3 |
| "The `.picasa.ini` is updated to flag that the file has been saved" | **Not corroborated / wrong**: there is no saved flag; the chain and geometry keys **move to the originals-folder ini** and the main section keeps only `backuphash`; "saved" = originals copy + db `revertable` | §1, §3.2 |
| "Storage footprint doubles" | **Corroborated** (one extra full copy per saved picture) `S` | §3.3 |
| Undo Save / File ▸ Revert puts the original back | **Corroborated** `V` (original bytes and mtime are restored; backup removed) | §5 |
| "Picasa checks `.picasa.ini` to verify the original is cached" | **Not corroborated**; the db `revertable` bit decides whether Revert is offered | §5.2 |
| Undo Save "strips the saved status but retains the edit parameters" | **Corroborated** `V` for text edits; for chain edits `I` | §5.1 |
| After Undo Save, external programs see the unedited original, Picasa still shows the edits | **Corroborated** `V` | §5.1 |
| Edits Retouch/Red-eye wait for Save | **Contradicted**: they are baked at Apply (§4) | §4 |
| Save is always a JPEG | not stated in §6.4; added here `V` | §3.2 |

## 10. Open questions

1. **Originals-folder collisions**: what name does a second saved picture of the
   same file name get, and how is `Originals` vs `.picasaoriginals` chosen for a
   new save when both exist?
2. Does **Revert** (File menu) differ from **Undo Save**: confirmation, whether the
   edits survive, what happens to the ini of a chain edit?
3. Does **Save** use the lossless libjpeg transform for rotate-only JPEGs?
4. What exactly does an **external editor** round trip do to the ini, the db
   and `.picasaoriginals`?
5. **Rename/Delete from Disk** inside Picasa: what happens to the section and the
   backup?
6. What user action leaves **`redo=`** on disk, and does `backuphash` take part in
   the revert decision?
7. Is `crop=` or the chain's `crop64` authoritative for the renderer when they
   differ?
8. Does **Undo All Edits** also remove `text`, `crop`, `rotate` and `flipped`?
