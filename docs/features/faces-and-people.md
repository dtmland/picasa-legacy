# Faces and people (name tags)

How Picasa 3 finds faces, groups them, lets the user attach names ("name
tags"), suggests names, and where every piece of that is stored: the
`.picasa.ini` `faces=` key and `[Contacts2]` section, `contacts.xml`, the db3
PMP columns, the face-template cache, the optional XMP face regions written
into image files, and the registry switches that steer it all. It ends with
recipes for reading and exporting face data without Picasa.

Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY:picasa-arcfelismeres.md] (and its research logs), [PPY:pmp-database.md],
[PPY:picasa-imagedata-rekord.md], [PPY:picasa-ini-format.md],
[PPY:picasa-mappakezelo.md], [PPY:picasa-metaadat-tulajdonsagok.md],
[PDR], [P3M], [MSV], [FBU], [JFR], [SBK], [OVW]

Related pages: [`../storage/picasa-ini.md`](../storage/picasa-ini.md) (file
syntax), [`../storage/contacts-xml.md`](../storage/contacts-xml.md),
[`../storage/pmp-tables.md`](../storage/pmp-tables.md),
[`../storage/pmp-format.md`](../storage/pmp-format.md),
[`../storage/data-encodings.md`](../storage/data-encodings.md) (rect64),
[`../storage/metadata-interop.md`](../storage/metadata-interop.md) (XMP/EXIF
side), [`../gui/right-drawer.md`](../gui/right-drawer.md) (People panel
geometry), [`../gui/options-dialog.md`](../gui/options-dialog.md),
[`web-albums.md`](web-albums.md) (name-tag sync with web albums).

Confidence tags are explained in
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).

---

## 1. Vocabulary

| Term | Meaning in Picasa 3 | Conf |
|---|---|---|
| **Face** | A detected rectangle in one image (stored as a `rect64`, see §6.2). | V |
| **Unnamed face** | Detected by the background scan, no person assigned yet. Exists **only in the db3** – there is no `faces=` line for it. | V[PPY] |
| **Name tag** | A face with a person (contact) assigned. Stored in `.picasa.ini` `faces=` + db3. | V |
| **Person / people album** | One album per named person; internal token `]facealbum:<N>`. Shown under the *People* category. | V[PPY] |
| **Contact** | An entry that gives a person an id, a display name, an e-mail and optionally a Google (Gaia) id. Lives in `[Contacts2]` of the ini files and in `contacts.xml`. | V |
| **Suggestion** | A recognised-but-unconfirmed name proposed for an unnamed face; stored in the db3 only (`suggestionpersonalbumid`). | S[PPY] |
| **Ignored face** | A face the user moved out of the way (the "X" on a face tile). Stored as person id `ffffffffffffffff`. | V (live-measured, 3.9.141) |
| **Unnamed / Ignored album** | One album row that is shown as either `Unnamed` (`]unknownface`) or `Ignored` (`]ignoreface`); both undeletable. | V[PPY] |

---

## 2. Where face data lives (map)

| Place | What it holds | Persistence role | Conf |
|---|---|---|---|
| `<folder>/.picasa.ini` `faces=` | Named faces and ignored faces of each image: `rect64(...),<contact id>;...` | Portable, human-readable copy. **Never** holds unnamed faces. | V |
| `.picasa.ini` `[Contacts2]` (older: `[Contacts]`) | Contacts referenced by the `faces=` lines of that folder | Written together with `faces=` | V |
| `%LOCALAPPDATA%\Google\Picasa2\contacts\contacts.xml` | The master contact list (People Manager) | Contact master; ids are install-local | V[P3M,PPY] |
| `db3\imagedata_*.pmp` (face columns, §8) | All face rectangles (also unnamed), landmark data, quality, suggestions, person album per face | Live source of truth for the UI | V[PDR,PPY] |
| `db3\albumdata_*.pmp` | One row per person album (name, contact id, token) | | V[PPY] |
| `db3\facetemplatesV2_0.db` + `facetemplatesV2_index.db` | Per-face recognition templates (binary) | Cache; rebuilt by re-scan | S[PPY] |
| Image file XMP (`mwg-rs:Regions`, MS `MP:RegionInfo`) | Face regions + names, **only if** "Store face tags in image files" | Interchange with other software | V[PPY] (binary writer + measured) |
| `Picasa2Albums\frexcludefolders.txt` | Folders excluded from face detection | | V[PPY] |
| Registry `HKCU\Software\Google\Picasa\Picasa2\Preferences` | Thresholds and on/off switches (§5) | | V[PPY] |

Paths: the profile directory is covered in
[`../storage/profile-directory.md`](../storage/profile-directory.md). On Windows 7+
the db3 folder is `C:\Users\<USER>\AppData\Local\Google\Picasa2\db3`
[PDR]; on Mac it is `~/Library/Application Support/Google/Picasa3/db3` [SBK].

> **The ini is an output, not an input.** While Picasa runs, an externally
> edited `faces=` line is not re-read, and Picasa's next write of that folder's
> ini regenerates the section from the db3, discarding foreign edits
> (`[PPY:picasa-ini-format.md]`, S – measured on 3.9.141, see §12.3).

---

## 3. Lifecycle of a face

```text
background scan (BgFaceDetectThread)
        |  detect rectangle + landmarks (eyes, mouth), quality
        v
  unnamed face  (db3 only; "Unnamed" album; clustered into groups)
        |  user types a name / drags to a person / People Manager
        v
  named face  --> db3 + `faces=` in .picasa.ini + [Contacts2] + contacts.xml
        |  recognition run against known people
        v
  suggestion (db3 only): "Is this <name>?" style confirmation in the UI
        |  confirm              | remove/reject          | ignore (X)
        v                       v                        v
  named face              unnamed again          `ffffffffffffffff` (ignored)
```

Stage facts:

| Stage | Fact | Conf |
|---|---|---|
| Scan | A background thread; switch `BgFaceDetectThread` (default 1). Progress strings: `Scanning for faces…`, `Grouping faces, please wait…`, `Looking for other people…`, `%d Group(s), %d Face(s), %d to scan`. | V[PPY] (binary strings + live) |
| Folders excluded from detection get the sentinel `facerect = 1` for all their images (§8.4). | V[PPY] |
| Grouping | Unnamed faces are clustered into groups ("Unnamed groups of people:"); the header toggle *Group by face / Expand groups* switches the view. | V[PPY] |
| Recognition | Done **locally** by `plugins\Red.dll`; the results are written to `personalbumrecs*` columns and `facetemplatesV2_*`. Detector threshold, input size and recognition rate are **unknown** (§11). | V (locality), ? (numbers) |
| Suggestions | Created when the match score exceeds `FRSuggestionThreshold` (default 85). *Find more suggestions* uses `FRSuggestionThreshold/100 − 0.1`. | S[PPY] (binary constants) |
| Confirm | Moves the suggestion to a named face (writes `faces=` + contact). | S |
| Ignore | Face-level only; see §4.4. | V |
| Reset | `Reset &Faces` (§4.6). | V[PPY] |

> Several UI strings, thresholds and databases are binary-derived (single
> source: the PicasaPy analysis of `Picasa3.exe` 3.9.141). They are tagged `S`
> unless they were also seen in live behaviour (`V`).

---

## 4. User-visible behaviour

Panel geometry, colours and pixel sizes are in
[`../gui/right-drawer.md`](../gui/right-drawer.md); this section is behaviour only.

### 4.1 People panel (right drawer)

| Situation | Panel header | Conf |
|---|---|---|
| No selection / no face | `Who is in these photos?` | V |
| Selected photos contain named faces | `In this photo:` / `People in these photos:`; also `Also in these photos:` for the other people in the folder | V[PPY] |
| Unnamed faces present | rows with the face thumbnail, an **X** button and an `Add a name` text box | V (live) |
| Unnamed album open | `Unnamed groups of people:` (expanded) or `Unnamed people in these photos:` (grouped) | V[PPY] |
| Empty panel | `People who appear in the currently selected photos will be listed here.` + `Add a person manually` | V (live) |

* The header input "is there a named person" is a **snapshot**: after naming a
  face from the panel the editor header may keep `Who is in these photos?`
  until the next full refresh (e.g. changing the selection). [PPY, live #113, V]
* The first time the *Unnamed* album is opened a notice
  `Welcome to the Unnamed people album!` appears: *"To ignore a person, click
  the 'X' button on the face thumbnail."* [PPY, S]
* In the editor/viewer, **ignored faces have no frame and no `Add a name`
  caption**; the panel does not list them either (live-measured). A not-ignored
  unnamed face shows a frame and `Type a name` only after clicking on it.

### 4.2 People albums

* One album per named person, in the *People* collection, token
  `]facealbum:<N>` (§8.3). `Unnamed` and `Ignored` are one switchable album
  row; both are undeletable (`CThumbUI::DeleteFacesAlbum`; error
  `The found people album cannot be deleted.`).
* While the scan is running the *Unnamed* album's title is replaced by a
  "searching" title (internal key `unknownfacealbuminprogress`).
* **Person-album header bar** (`faceheaderpanel`): *Confirm all / Confirm*,
  *Remove*, *Ignore Selected*, *Find more suggestions*, *Show only
  suggestions*, `Suggestions:` label, a *face zoom / picture zoom* toggle
  (default face zoom, registry `PeopleAlbumUseFaceSrc` = 1), *set thumbnail*,
  *create face movie*. The *Unnamed* header toggles *Group by face / Expand
  groups* and *show unnamed / show ignored*. [PPY, S]
* Context menu of a person album: `Edit People Album…`, `Select All`,
  `Clear Selection`, `Invert Selection`, `Refresh Thumbnails`, `Sort Album By`,
  `Delete People Album`.
* Context menu of a photo inside a people album: `Move to &New Person…`,
  `&Move to People Album`, `&Set as People Album Thumbnail` (cmd `0x9e39`).
* *Create ▸ Movie* has `From Faces in Selection…` and `From People Albums…`.
* `&Add name tags` (`ID_ALBUM_FILTERFACES`, cmd `0x9e1c`) opens the right
  drawer's People panel.

### 4.3 Naming a face

* Type in the `Add a name` / `Type a name` field. If the name matches an
  existing contact, that contact is reused; otherwise the *People* dialog's
  *New Person* flow creates one. A duplicate name asks
  `You already have a person with the name '%s'. Are you sure you want to create a new person?`.
* Naming writes the contact first (`PersistContactToINI`), then the `faces=`
  line; if the contact write fails the face line is **not** written (error
  `PersistContactToINI failed: err %d`). [PPY, S – binary order]

### 4.4 Ignoring

* **Face-level only**: the **X** on a face tile or *Ignore Selected* in a
  people-album header. A **person-level** "ignore" does **not exist** – neither
  the person-album context menu nor the People dialog offers it (live-measured).
* Dialog: title `Ignore People`; text `Are you sure you want to move this person
  to the ignored people album?`; check box `Don't ask again, always ignore`;
  buttons `Ignore Person` / `Cancel`.
* Effect: the face's person id becomes `ffffffffffffffff` in `faces=`; the face
  moves to the `]ignoreface` view (*Ignored*); the viewer shows no frame.
  Live-measured (corrected 2026-09-27): `ffffffffffffffff` means **ignored**,
  not "unconfirmed suggestion" (see §6.4 for the older, contradicted reading).

### 4.5 Deleting a person

* Dialog `Remove People`: `Are you sure you want to delete the people album
  "X"?`, with the check box `Delete tagged faces from synced Picasa Web albums,
  too`; buttons `Delete Album` / `Cancel` (default Cancel). [PPY, V live]
* Measured effect: the `faces=` lines of that person disappear from the ini
  files; the `[Contacts2]` row **stays**; `albumdata_albumcontactids`, `…date`,
  `…inisync`, `…token`, `…uid`, `imagedata_backuphash` and
  `facetemplatesV2_0.db` change.

### 4.6 Reset Faces

| Gesture | Effect | Conf |
|---|---|---|
| `Tools ▸ Experimental ▸ Reset &Faces` (cmd `0x9e11`) | Resets the selection only (a confirm dialog appears if face data would be deleted) | S[PPY] |
| + **Ctrl** | `RemoveAllFaceData` | S[PPY] |
| + **Shift** | `ResetAllFaces` | S[PPY] |

The Ctrl/Shift variants are gated by a hidden internal flag; they may not be
available in every build. [PPY, S]

### 4.7 The People dialog (contacts)

`Tools ▸ People Manager…` opens the `People` dialog:

* **Left**: `Search:` box + list of people. **Buttons**: `Delete Person`,
  `New Person`.
* **Right**: the face thumbnail, `N Photos in Picasa`, `Name:`, `Email(s):`,
  a check box **`Sync Face Tags with Web Albums`**, `Revert`.
* **Bottom**: `Manage Online Contacts` (opens `https://www.google.com/contacts`),
  `Refresh Contacts`, `OK`, `Cancel`.
* Validation messages (string ids): `EmptyContactMsg`, `EmptyFullNameMsg`,
  `DupEmailMsg`, `DupNameMsg`, `UpdateFailed`, `DeleteSubjectWarning`, …
* Google-account contacts are loaded by `ContactManager::DownloadContacts`
  (needs a signed-in Google account – dead today). Contacts created locally carry
  `local_contact="1"` in `contacts.xml`; they have no Gaia id. [PPY, P3M, S]
* Contact source kinds therefore are **local** (created in Picasa) and
  **Google-synced**. Both live in the same `contacts.xml`; see
  [`../storage/contacts-xml.md`](../storage/contacts-xml.md).

### 4.8 Name tags and web albums

* `Tools ▸ Download Name Tags from Picasa Web Albums` (cmd `0x9e10`) exists in
  the binary but is **removed from the menu when it opens** (3.9.141). [PPY, S]
* Preference `FREnableUploads` (default 1) and the People-dialog check box
  `Sync Face Tags with Web Albums` show that name tags were meant to sync with
  Picasa Web Albums. The sync protocol itself is not documented here
  (see [`web-albums.md`](web-albums.md)). Tag: I.
* The legacy help article URL behind "Learn more…":
  `http://picasa.google.com/support/bin/answer.py?hl=%s&answer=156272` [PPY, S].

### 4.9 Folder Manager: "Face Detection On/Off"

The Folder Manager's `frexclude` toggle writes `frexcludefolders.txt` and
rewrites the db3 (§8.4). Its label is `Face Detection On` / `Face Detection Off`.
Turning it **off** for a folder asks: `Are you sure you want to remove all faces
and name tags from excluded folders?` (`CFolderMgrDialog::confirmfrexclude`).
[PPY, S]

---

## 5. Options and preferences

"Tools ▸ Options" has a *Name Tags* tab
(see [`../gui/options-dialog.md`](../gui/options-dialog.md)); the values live in the
registry key `HKCU\Software\Google\Picasa\Picasa2\Preferences`
(`[PPY:picasa-arcfelismeres.md §1.1]`, binary-verified by string/xref):

| Value | Meaning | Default | Conf |
|---|---|---|---|
| `BgFaceDetectThread` | Run face detection in the background | 1 | S |
| `FRAddSuggesetions` | Show/compute suggestions (the key name carries Google's typo "Suggesetions") | 1 | S |
| `PersistFaceToFile` | UI: **"Store face tags in image files"**; write XMP face regions when Picasa writes metadata into a JPEG | 1 | S |
| `FRSuggestionThreshold` | Suggestion confidence (UI drop-down) | 85 | S |
| `FRSortThreshold` | Threshold used when sorting suggestions | 85 | S |
| `FREnableUploads` | Allow uploading name tags | 1 | S |
| `FRWriteFaceDataINI` | Also write a `facedata=` line into the ini | **0** | S |
| `FRSuggestionSingleThreshold` | | 90 | S |
| `FRRecommendIncludeLimit` | | 50 | S |
| `FRRecommendShowLimit` | | 70 | S |
| `FRTemplateChecking` | Read when the detector DLL loads | n/a | S |
| `PeopleAlbumUseFaceSrc` | Person-album header toggle face/picture zoom | 1 | S |

* The threshold drop-downs have **10 steps, 50–95 in steps of 5**; default 85.
* `FRWriteFaceDataINI` gates **only** `facedata=`; `faces=` is always written
  (corrected 2026-10-01 in the source). `facedata` has 0 occurrences in an
  859-file corpus, which agrees with the default of 0. [PPY, V]

---

## 6. `.picasa.ini` storage

Syntax rules of the file (sections, CRLF, encoding, quirks) are in
[`../storage/picasa-ini.md`](../storage/picasa-ini.md). Face-relevant keys only:

### 6.1 The `faces=` key

```ini
[IMG_0001.jpg]
faces=rect64(502f02655e191250),a1b2c3d4e5f60718;rect64(27c00680d8ffdb3f),ffffffffffffffff
backuphash=31442

[Contacts2]
a1b2c3d4e5f60718=Jane Doe;jane@example.com;
```

(Synthetic ids/names; the rect64 values are from the `metaSave` sample and
the PPY test set.)

Grammar (V[PPY,FBU,P3M,PDR]):

```text
faces      := face { ";" face }
face       := "rect64(" HEX{8,16} ")" "," person
person     := HEX{1,16}         ; contact id, written lowercase, "%I64x", not padded
            | "ffffffffffffffff" ; ignored face
```

* One `faces=` line per image section; entries separated by `;`.
* The hex in `rect64()` is written **without leading zeros** (lengths 8–16
  occur: in the 859-file corpus of 9,411 face entries, 8,612 have 16 digits,
  the rest 15/14/12/11/10/8). **Left-pad to 16 digits** before decoding.
* `faces=` is written in the **metadata group** of the image section, in the
  order `caption`, `keywords`, `geotag`, **`faces`**, `originhash`, `star`,
  `onlinechecksum`, … (writer `0x007d55f0`; the corpus confirms the relative
  order of `caption` → `originhash` → `onlinechecksum`). [PPY, V]
* There is no `faces=` line for unnamed faces, and a manually drawn but unnamed
  rectangle is **never** saved. [PPY, V live]

### 6.2 Decoding `rect64`

`rect64` packs four 16-bit big-endian words, **high to low**: `left, top, right,
bottom`, each a fraction of the image width/height. Divisor **65535** (see
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md) §5 for the 65535 vs 65536
discrepancy). Full detail of the shared type:
[`../storage/data-encodings.md`](../storage/data-encodings.md).

Worked example from the PDR blog [PDR] (a 3264×2448 image):

```text
rect64 = 0x67873bec9e1e933d
words  = 0x6787 0x3bec 0x9e1e 0x933d = 26503 15340 40478 37693
norm   = 0.4044 0.2341 0.6177 0.5752      (÷65535)
pixels = (1320, 573) – (2016, 1408)       (round; the blog truncates to 1319,573 – 2016,1407)
```

The blog's per-component "hex" column does not match its own decimals (typos in
the post); the decimals are right. Second example: `rect64(502f02655e191250)` →
0.3132 0.0094 0.3676 0.0715.
A 15-digit entry `5bf05d4f9bcfad1` is `05bf05d4f9bcfad1` after left-padding.

### 6.3 `[Contacts2]` / `[Contacts]`

```ini
[Contacts2]
<16 hex id>=<full name>;<e-mail>;<Gaia id>
```

| Rule | Detail | Conf |
|---|---|---|
| Key | 16 hex digits = the 64-bit contact id (same id space as the `faces=` person field and `contacts.xml`) | V |
| Value | **Exactly 3** tokens separated by `;` (name; e-mail; Gaia id). Otherwise the entry is dropped with `Cannot restore .ini entry for contact, %llx, unexpected number of tokens in string.` `Name;;` = no e-mail, no Gaia id. | V[PPY binary + corpus] |
| Presence | The section is written into each folder's ini that contains `faces=` for that person: `[Contacts2]` in 244 of 859 files, `[Contacts]` in 197. | V[PPY corpus] |
| `[Contacts]` | Older section from the Google-account era: `<id>=<user>_lh,<id>`. A community comment [FBU] also reports `[Contacts2]` lines of the form `<id>=<user>_lh,<base64-like id>` for Google-linked contacts. | S[FBU] |
| Unknown id on load | Picasa creates an `<Unknown Person>` contact. | S[PPY] |
| Delete person | `faces=` lines go away, the `[Contacts2]` row **stays**. | V[PPY live] |

### 6.4 The person-id field – what each value means

| Value after the comma | Meaning | Written by | Conf |
|---|---|---|---|
| 1–16 hex digits matching a contact | Named face (confirmed) | the face writer `0x00484820` | V |
| `ffffffffffffffff` | **Ignored face** (loaded into the `]ignoreface` album, not drawn in the viewer) | the face writer when the face is ignored (the only source of `ffff…`) | V (live-measured; corrected 2026-09-27) |
| `0` | Legacy entries from a web-album name-tag download; the reader **drops** them; the writer never emits 0. 696 occurrences in the corpus. | download path | V[PPY corpus] |
| (no `faces=` line) | Unnamed | – | V |

**Contradiction:** the `fbuchinger.ini.comments` thread (2014) says
`ffffffffffffffff` is "a not yet confirmed suggestion" (and earlier PicasaPy
notes said "unassigned/unknown"). The live measurement on 3.9.141 shows it is
the **ignored** state; suggestions are not stored in the ini at all. Trust the
measurement; the older reading may reflect an earlier Picasa version.
[FBU: S, PPY: V]

### 6.5 What triggers an ini write

| Fact | Conf |
|---|---|
| `faces=` is written by the ini writer when the face set of an image changes (confirm, name, ignore, remove, reset). The exact timing relative to the db3 write is not measured. | ? |
| Writing `faces=` also refreshes the folder's `backuphash` for that image. | S[PPY] |
| Removing a person removes the `faces=` line in every folder. | V[PPY] |
| Any Picasa write of a folder's ini rewrites the whole section from the db3 (foreign keys are lost). | V[PPY] |

### 6.6 Corpus statistics (859 ini files, 46,893 key lines)

`faces` 4,973 lines (9,411 face entries; `ffff…` in 1,995; `0` in 696) · `star`
3,095 · `caption` 208 · `geotag` 84 · `[Contacts2]` in 244 files ·
`[Contacts]` in 197 files. [PPY:picasa-ini-format.md, S – one author's corpus]

---

## 7. `contacts.xml`

Location: `<profile>\contacts\contacts.xml`; the Backup panel copies it to
`backup.xml`; the loader reads `contacts.xml` or `backup.xml`.
Format and attributes (`id`, `name`, `modified_time`, `local_contact`, `display`,
nested `<subject user… sync_enabled>` for synced accounts) are documented in
[`../storage/contacts-xml.md`](../storage/contacts-xml.md); here only the
relations:

* The contact id in `contacts.xml` is the same 64-bit value as the `faces=`
  person field and as the `[Contacts2]` key, **but ids are install-dependent**: a
  fresh Picasa that reads foreign ini files creates its own contacts. Match
  people by **name** when merging (P3M does this).
* Version markers: a directory `#contacts` holds `frversion` = `1.5` and
  `contactsversion` = `1.0`; if they do not match the installed engine, Picasa
  shows `The face data needs to be updated. This will remove and rescan all of
  your faces.` The `[Picasa]` section of ini files also carries global version
  keys (`contactsversion`, `frversion`, `gpsversion`, `colorspaceversion`,
  `rawversion`) [PPY, S – executable-identified, not validated in a live ini].

---

## 8. db3 storage

(PMP container format: [`../storage/pmp-format.md`](../storage/pmp-format.md); the
column catalogue: [`../storage/pmp-tables.md`](../storage/pmp-tables.md).)

### 8.1 `imagedata` face columns

The imagedata record has **44 registered columns**; the face-related ones are:

| Column | PMP type | Role | Conf |
|---|---|---|---|
| `facerect` | u64 | **Mixed**: a real `rect64` where a confirmed region exists; `1` = flag "detection ran / folder excluded"; `0` = none. In one sample, 629 of 4,344 rows held real rects. | V[PPY] (corrected) |
| `facerectdata` | str | `"1"` (flag) or a readable landmark string, e.g. `conf(0.652),pan(-3.963),leye(0.036,0.745),reye(0.084,0.746),mouth(0.056,0.790)`; eye/mouth coordinates are relative 0..1, `conf` 0.098–0.652 and `pan` −9.55…+31.97 in the sample (`pan` is probably degrees of head turn, I) | V[PPY] (raw values) |
| `facequality` | u32 | Per-face quality score; 5000 is a significant cut-off (§8.5) | S |
| `personalbumid` | u32 | Person album row index (`N` of `]facealbum:<N>`) of the confirmed person | V |
| `suggestionpersonalbumid` | u32 | Suggested person (not confirmed) | S |
| `personalbumrecs`, `personalbumrecs2` | u32 | Recognition result, generation 1 / 2 (the `2` pair belongs to `facetemplatesV2`): **suggested** person-album row index; `0xFFFFFFFF` = no suggestion | S |
| `personalbumrecvalues`, `…values2` | u32 | Scores of the above (≈ 5100–6300 in the sample) | S |
| `peoplealbumchecksum` | u16 | Constant `34` on rows with face rects in the sample – a flag, not a hash | S |
| `albumpeoplechecksum` | u32 | Per-album checksum (§8.5) | S |
| `deferredface` | str | Multi-valued per-image list of `rect64,contactid` pairs (same pair syntax as `faces=`; `ffffffffffffffff` is the most frequent person value, 2,289 regions in the sample) | S[PPY] |
| `deferredregion` | str | Snapshot of the same regions with the **display names** as they were at tagging time; **not** rewritten when a contact is renamed (one id was found with two name spellings) | S[PPY] |
| `tagdate`, `fdbhash`, `backuphash` | double / u32 / u16 | Tag date; face-DB hash; ini hash (see [`../storage/picasa-ini.md`](../storage/picasa-ini.md)) | S |

Typical field types follow the PMP type codes (`0` str, `1` u32, `2` date
double, `3` byte, `4` u64, `5` u16, `6` string list, `7` int32; see
[`../storage/pmp-format.md`](../storage/pmp-format.md)). Member offsets in the in-memory
record (`personalbumid` +0xca0, `suggestionpersonalbumid` +0xd00, `facequality`
+0xd60, `facerect` +0xdc0, `deferredface` +0xe28, `deferredregion` +0xe88,
`facerectdata` +0xee8, …) are only useful for binary analysis.

### 8.2 Real rows vs virtual rows (how a person links to photos)

The PDR blog [PDR] describes the model this way: the real image row carries the
face rectangle(s) of the photo; for each person in it the db3 also holds a
**virtual image row** (one virtual row per person) that carries the person
reference (`personalbumid`) and is linked to the real row. Its example: virtual
row **268** → real row **266**. Person name = `albumdata.name` of the album row
named by `personalbumid`. [PDR: S]

What is **not** stated: which field links a virtual row to its real row
(`parent`/`aliasparents` are candidates, I), and how several rectangles of one
photo are held when `facerect` is a single u64 per row. The multi-valued string
columns `deferredface` / `deferredregion` (above) are the places where a
**list** of `rect64,contactid` pairs per image is stored; in one sample 1,588
rows had both columns filled and their rectangles matched bit-for-bit, and
98.2 % of the 3,104 paired regions gave an unambiguous contact-id → name
mapping. For importing, **`deferredface` + the contact table** is more reliable
than `deferredregion`. [PPY, S]
Rows correspond 1:1 with the rows of `thumbindex.db`
([`../storage/thumbindex-db.md`](../storage/thumbindex-db.md)); imagedata
`filetype` `1001` marks a face-template entry (the set of such rows equals the
used slots of `facetemplatesV2_index.db`). [PDR: V; PPY: S]

### 8.3 Person albums and special tokens

| Token | Meaning |
|---|---|
| `]facealbum:<N>` | Named person; `<N>` = the album **row index** (not stable across rebuilds) |
| `]unknownface` / `]ignoreface` | One row, two faces of the same record: `Unnamed` (sort key `0x5f` = 95) / `Ignored`; both in the `People` category; undeletable |

`albumdata_albumcontactids[N]` is the u64 contact id of person album `N` – the
same id as in `contacts.xml`. The `catdata` category rows (about ten) include
`People`. [PPY, PDR: V]

### 8.4 `frexcludefolders.txt` and the `facerect` flag

* File `Picasa2Albums\frexcludefolders.txt`: plain text, one **absolute folder
  path with a trailing backslash** per line (`"%s\n"` in the writer), rewritten
  completely on change. Observed sample: no sign prefix (paths only), e.g.
  `C:\Users\<user>\Pictures\`. A hypothesis in the source that the writer uses
  signed lines (`+`/`-`) for add/remove is **not** reflected in the sample. [PPY: V for the unprefixed shape; ?]
* Toggling a folder off sets `imagedata_facerect := 1` for its images, toggling on
  sets `facerect := 0` for the re-included ones (signed-extended to 64 bit in memory);
  the rectangle writer only writes when the stored value is 0, so `1`
  protects the image from re-detection. Hence turning detection off also
  **permanently flags** those images and drops their face/name data after the
  confirm dialog (§4.9). [PPY, S – binary]
* `Picasa2Albums` holds only `watchedfolders.txt` + `frexcludefolders.txt`
  (`scanlist.txt` is in `db3`).

### 8.5 `albumpeoplechecksum`

Algorithm (binary-derived, S[PPY]):

```text
acc = 0
for i in image indices ascending:
    if personalbumid[i] == album_row_index
       and (i >= len(facequality) or facequality[i] >= 5000):
        acc = rol32(acc, 7) XOR i
```

### 8.6 The face-template database

* `facetemplatesV2_0.db` (data) + `facetemplatesV2_index.db` (index); the V1
  names `facetemplates_0.db` / `facetemplates_index.db` are also known and
  explain the "The face data needs to be updated" migration question.
* Sample: 3,338 index slots, 430,132 B data + 40,076 B index; **4 bytes** if no
  face has ever been named.
* It is a cache of binary recognition templates; the person→face assignment is
  what matters and is stored in the db3 and the ini, not here. It cannot be used
  by any other recogniser. [PPY, S]

### 8.7 Profile files

`facetags.txt` (0 bytes in the samples), `starlist.txt`, `scanlist.txt`,
`saverlist.txt`, `tags.txt` – small lists generated from the db3; none is a
usable face source. [PPY, V sample]

---

## 9. Face tags inside image files (XMP)

Option **"Store face tags in image files"** = `PersistFaceToFile` (default **on**).

### 9.1 When Picasa writes them

* Only when Picasa **rewrites a JPEG** (export, *Save a copy*, edited-image save
  paths, e-mail/upload copies): the JPEG saver includes the regions if the flag is
  set. A face-tag write failure yields `Face tag write failed for: %s` or
  `Face tag write failed for read only file: %s`.
* The experimental menu entry **`Tools ▸ Experimental ▸ Write faces to XMP…`**
  (cmd `0x9e2a`) forces a write for the selection. [PPY, S – binary strings]
* The original file of an unedited image is not touched by just naming a face
  (the name goes to the ini + db3). Tag: I (consistent with measured exports;
  no direct measurement of in-place writes).

### 9.2 What is written (XMP packet content) – V[PPY] (writer analysis + measured export)

* `mwg-rs:Regions` with `mwg-rs:AppliedToDimensions` (`stDim:w`, `stDim:h`,
  `stDim:unit=pixel`) and a `mwg-rs:RegionList` of items with `mwg-rs:Name`,
  `mwg-rs:Type` = `Face`, `mwg-rs:Area` (`stArea:x`, `y`, `w`, `h`,
  `stArea:unit=normalized`).
* Microsoft Photo schema `MP:RegionInfo` / `MPReg` (`PersonDisplayName`,
  `Rectangle`) – the Windows Live Photo Gallery regions.
* **Not written**: `Iptc4xmpExt:PersonInImage`. (It is read, §9.3.)
* Namespaces registered by Picasa: `MP` = `http://ns.microsoft.com/photo/1.2/`,
  `mwg-rs`, `stArea`, `Iptc4xmpExt`.

MWG area convention reminder (standard, not Picasa-specific): `x`,`y` are the
**centre** of the region, `w`,`h` the size, all normalised to 0..1. Convert from
Picasa's `rect64` (left/top/right/bottom) with
`x = (left+right)/2`, `w = right-left`, etc. Tag: I (standard arithmetic; Picasa's
written values were not compared one-to-one here).

### 9.3 What is read from a file

Per region: the **name must be non-empty**, the rectangle non-degenerate, and
`Type` absent or equal to `Face` (case-insensitive). The name comes from MWG
`Name` or MP `PersonDisplayName`; an **MWG region supersedes MP**. The
Properties panel's `People Tags` row shows the names of **db3-named faces**,
overriding the file's XMP regions; unnamed faces are skipped; the same name
N times shows `Name (N)`. `Iptc4xmpExt:PersonInImage` is read too (UI label
`Person Shown`). [PPY, S]

Whether Picasa imports file XMP regions into its own database as name tags on
first scan is **not established** by the sources (see Open questions).

---

## 10. Recognition: what is actually known

| Claim | Evidence | Conf |
|---|---|---|
| Detection and recognition run **on the local machine** in `plugins\Red.dll` (entry `REDENTRY` → `CNevenVisionDLLInterface`), configured by `plugins\red.cfg` (2.2 MB, 75 serialized classes, 19,525 objects). | DLL/config analysis (class and file names) | V[PPY] |
| The processing chain (class names): `vfr_VdeFaceFinder` → `vlf_AdvancedDetector` → `vfr_VdeLandmarker` → `vde_LocalPoseDetector` → `vpf_EigenShapeMap` → red-eye → `vfr_FeatureVectorCreatorArr` → `vfr_SdkRelator` → `vfr_SowGrowStampClusterer` → `vfr_StdClusterRelator`. | class names only | S |
| The engine descends from the **Neven Vision** library (class prefix). Google acquired Neven Vision in 2006 – general knowledge, **not** in the project sources. | name evidence; acquisition I | S / I |
| Landmarks stored per face: left eye, right eye, mouth centre, pan, a confidence value (`facerectdata`). | measured columns | V[PPY] |
| Referenced model files `RELprec_442.rlt`, `CNVprec_442.emd`, `vrd_104.cfg` are **absent** from the install; the Red.dll analysed was labelled 3.7. | file listing | S |
| Detector threshold, input image size (a 960 px side was hypothesised), recognition accuracy | – | **unknown** |
| Template size per face and format of `facetemplatesV2_*` | only slot counts known | **unknown** |

**Fact-check of `overview.md` §5.1** ("facial geometry vectors (distances
between eyes, nose shape, etc.)"): partly supported – there are eye/mouth landmark
coordinates, an "EigenShape" stage and a "FeatureVector" stage. "Nose shape" and
"distances between eyes" are **not evidenced**; treat as unverified. The
statement that nothing is sent to Google servers for **detection** is
supported (local DLL); whether name tags/suggestions were uploaded is a
separate matter (§4.8). The claim that the central DB could be wiped and "face
tags" fully reconstructed from the sidecars is only **partly true**: named faces
survive in `faces=`, but unnamed faces, suggestions, recognition templates and
the people-album structure are in the db3 only (§6, §2).

---

## 11. Thresholds and numbers (measured or binary-derived)

| Quantity | Value | Conf |
|---|---|---|
| Default suggestion threshold | 85 (UI steps 50–95 by 5) | S |
| "Find more suggestions" | threshold/100 − 0.1 | S |
| `FRSuggestionSingleThreshold` | 90 | S |
| `FRRecommendIncludeLimit` / `FRRecommendShowLimit` | 50 / 70 | S |
| Quality cut-off used in `albumpeoplechecksum` | `facequality >= 5000` | S |
| `facerectdata` confidence range seen | 0.098 – 0.652 | S |
| `personalbumrecvalues` range seen | ≈ 5100 – 6300 | S |
| Effective detector/recogniser score semantics | – | ? |

---

## 12. Interoperability recipes

### 12.1 Read named faces from the ini files only (portable, minimal)

1. Walk the picture folders, parse each `.picasa.ini` (CRLF, possible UTF-8 BOM,
   section names are file names, case-insensitive).
2. Build `contacts = { id: (name, email, gaia) }` from `[Contacts2]` (and
   `[Contacts]`), ignoring entries that do not split into exactly 3 tokens.
3. For every image section with `faces=`, split on `;`, take `rect64(HEX)` +
   person. Skip person `0`. Treat `ffffffffffffffff` as *ignored* (skip, or
   report as ignored). Left-pad HEX to 16, decode with ÷65535.
4. Resolve the person id through the contacts of **the same folder's** ini first
   (a folder may only contain the contacts it uses), then through
   `contacts.xml`.

Limits: unnamed faces and suggestions are missing; if Picasa stopped writing to
that folder, or the user ran Picasa 3.9 with the default settings, the ini may be
**stale** — the Lightroom plug-in author changed to the db3 because "modern
Picasa versions did not always keep INI files up to date" [JFR]. Tag: S.

### 12.2 Read all faces from the db3 (what PDR and JFR do)

1. Parse `imagedata_*.pmp`, `albumdata_*.pmp`, `catdata_*.pmp` ([`../storage/pmp-format.md`](../storage/pmp-format.md))
   and `thumbindex.db` (file name per row, [`../storage/thumbindex-db.md`](../storage/thumbindex-db.md)).
2. The image file for row *i* is the thumbindex entry *i* (path + file name).
3. Decode `facerect` of the **real** row (ignore values `0`/`1`; `facerect` may
   only carry one rect – if a record has several faces, the full list comes from
   the `faces=`/`deferredface`-style lists, see the open question in §13).
4. For each **virtual** row, take `personalbumid`, the album row's `name`, and
   link virtual→real (e.g. 268 → 266) to attach the name to the image/rect.
5. Exclude rows for the `Unnamed`/`Ignored` albums if you want only named people.
6. Match images by **file path + name**. JFR (Lightroom plug-in) matches by
   filename+path, handles RAW+JPEG pairs (since its v24), puts face names as
   keywords under the parent keyword `Picasa Faces`, writes a per-image `Faces`
   count, and had to fix a parse bug that lost "approximately 1/16 of names".
   Lightroom keyword names are limited to 511 bytes in the plug-in. [JFR: S]

[PDR]'s Java tool dumps each PMP table to CSV and extracts faces with the
method above; its blog post is the primary description of the virtual-row
mechanism.

### 12.3 Pitfalls

| Pitfall | Why / what to do |
|---|---|
| Editing `faces=` in the ini of a running Picasa has no effect and may be overwritten | The ini is output; re-read is keyed on the ini's own mtime (match rate 99.5 % in measurements), written only by edit/save paths. Do edits with Picasa closed; touching the image mtime made Picasa re-read in one test but measurements conflict. [PPY, S] |
| Contact ids are install-local | match by name; do not trust that id 'a1…' means the same person on another PC |
| Old `faces=` entries with `,0` | drop; they come from the web-album download writer |
| rect64 hex shorter than 16 digits | left-pad with zeros |
| Divisor | 65535 (not 65536) |
| `ffffffffffffffff` | ignored, **not** "unknown person" and not "suggested" |
| Deleting a person removes `faces=` but keeps `[Contacts2]` | orphan contacts in the ini are normal |
| Unnamed faces are not in the ini | use the db3 route (§12.2) |
| `facedata=` is off by default | do not expect it |
| `[Contacts2]` value with ≠3 `;` tokens is dropped | when you write, keep exactly 3 tokens (`Name;;`) |
| Contacts for synced Google accounts have Gaia ids | do not invent them |
| Folder excluded from face detection | all its images have `facerect = 1` – "no faces" ≠ "has no face" |
| Faces in a *virtual row* | the same image can appear twice in the grid data model; do not double count |

### 12.4 Exporting faces to XMP (for other software)

1. Obtain `(name, rect, image size)` from the ini/db3 as above.
2. Convert `rect64` → normalised centre/size (§9.2) or keep corners.
3. Write `mwg-rs:Regions` into the file's XMP (or a sidecar). Include
   `AppliedToDimensions` (pixel size of the **un-rotated stored image**; mind
   EXIF orientation, which MWG applies to the regions) and one `RegionList` item per
   face with `Type=Face` and `Name`. Also write `MP:RegionInfo` if Windows
   tools must see them. Add `Iptc4xmpExt:PersonInImage` if you want
   name-only search in other tools (Picasa itself does not write it).
4. Tools reported by the community: the third-party script `bufemc/picasa2xmp`
   converts Picasa faces to XMP MWG-RS sidecars via exiv2/exiftool (named in
   [PPY]; not inspected here, I); the Lightroom plug-in [JFR] imports
   into Lightroom keywords instead of XMP.
5. Alternatively let Picasa do it: with `PersistFaceToFile` on, *Save a copy* /
   export produces JPEGs with MWG + MP regions; or use the experimental
   `Write faces to XMP…` command.

---

## 13. Known unknowns and edge cases

* **Multiple faces in `facerect`**: `facerect` is a single u64 per row; faces
  of one image beyond the first are represented by additional rows
  (virtual rows per person, §8.2) and `deferredface`. The precise
  relation between the real row's `facerect` and all rects is described by [PDR]
  as "real rows carry all face rects" – inconsistent with a single u64 per
  column; the PMP-level storage of several rects per real row is **unclear**.
* Moving/renaming a photo: faces follow `originhash` / `backuphash`; the
  recognition database is **not** rebuilt (S).
* The suggestion tile in the viewer ("Is this *name*?") – its exact wording and
  layout are not captured by the sources (open).
* Mac and Linux-Wine builds: same `Red.dll` family on Mac not examined.
* No evidence in the sources of a **person-level merge** command; merging two
  persons is done by *moving faces* (`Move to &New Person…` / `&Move to People
  Album`) or by editing the people album name to an existing one (the duplicate
  name warning appears). Tag: I.

---

## Open questions

1. **Several faces per image in the PMP**: how exactly the real row carries all
   rects when `facerect` is one u64 (see §13)? Needs a dump of a multi-face
   image's rows.
2. **Import of file XMP regions**: does Picasa turn regions read from a file
   into name tags/db3 faces on first scan or only display them in the Properties
   panel? (§9.3).
3. **Write timing**: when exactly are `faces=`, `[Contacts2]`, `contacts.xml`
   and the db3 written relative to each user action (confirm, ignore, People
   Manager OK)? (§6.5).
4. **Detector and recogniser numbers**: effective detection threshold, input
   size, recognition accuracy, template layout of `facetemplatesV2_*` (§10/§11).
5. **Suggestion UI**: exact wording/placement of the viewer's suggestion prompt;
   whether suggestions persist across restarts without the db3 (they are db3-only).
6. **`frexcludefolders.txt` line prefix**: unsigned in the sample; whether the
   writer ever emits `+`/`-` is unresolved (§8.4).
7. **Google-linked contacts** in `[Contacts2]`: the `<user>_lh,<base64-like>`
   value form reported by [FBU] has no second source.
8. **Neven Vision** acquisition date (2006) is general knowledge, not found in
   the project sources.
