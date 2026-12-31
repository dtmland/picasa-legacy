# `thumbindex.db` – the path index

`thumbindex.db` assigns a **slot number** to every file and folder Picasa has
ever indexed. It is the only place in the `db3` folder that connects database
rows to file-system paths: row *n* of every `imagedata_*.pmp` column, slot *n* of
every thumbnail cache and entry *n* of `thumbindex.db` all describe the same
file. This page specifies the byte layout and the path-resolution rules.

```text
Status:     Draft (layout verified on three independent catalogues)
Applies to: Picasa 3.x
Sources:    [XKI] [SBK] [PDR] [P3M] [PPY:pmp-database.md §8.1] [OBS]
```

> **Not to be confused with** `thumbs_index.db` / `thumbs2_index.db` / … – those
> are slot tables for the thumbnail caches and have a different layout; see
> [`thumbnail-cache.md`](thumbnail-cache.md). The names differ by one underscore;
> a parser for one fails immediately on the other (different magic).

## 1. Layout

Little-endian throughout.

```text
+0   uint32   magic  = 0x40466666           bytes 66 66 46 40 ("ffF@"); float32 3.1
+4   uint32   count  = N                    number of entries (slots)
+8   N × entry
```

Each **entry** is a NUL-terminated name followed by a fixed 30-byte tail:

| Offset (after the name's NUL) | Size | Field | Meaning |
|---:|---:|---|---|
| +0 | 8 | `created` | FILETIME (100 ns ticks since 1601-01-01 UTC); file creation time |
| +8 | 8 | `modified` | FILETIME; last-write time seen at scan time (see §4) |
| +16 | 4 | `size` | file size in bytes (`uint32`; files ≥ 4 GiB wrap, `?`) |
| +20 | 4 | `type` | **detected format code** (§3), not "file vs. folder" |
| +24 | 1 | `dirty` | the executable's diagnostic CSV labels it "needs to be rewritten"; every one of 121 593 JPEG entries examined had `0` `S[PPY]` |
| +25 | 1 | `valid` | CSV label "still valid"; `0` on free slots, and it makes the name self-contained (§2) |
| +26 | 4 | `parent` | slot of the containing folder, `0xFFFFFFFF` = none |

`V[XKI,PDR,SBK,PPY]` – four readers agree on the 30-byte tail. After the last
entry the file ends; a correct parse leaves **zero** unread bytes (verified on a
catalogue with 140 758 entries) `S[PPY]`.

`name` is **UTF-8**. For **files it is the bare file name** (`a.jpg`); for
**folders it is the complete path ending in a backslash** (`C:\Pictures\`).
Older write-ups claim that file entries hold the full path; they do not:
in two real catalogues no file entry contained a backslash `S[PPY]`.

### 1.1 Worked example

Eight entries (from [`thumbindex.json`](../../spec/testvectors/thumbindex.json)):

| Slot | name | type | valid | parent | Meaning |
|---:|---|---:|---:|---:|---|
| 0 | `C:\Pictures\` | 1 | 1 | `ffffffff` | folder |
| 1 | `a.jpg` | 2 | 1 | 0 | JPEG in slot 0 → `C:\Pictures\a.jpg` |
| 2 | `ä.png` | 14 | 1 | 0 | PNG, UTF-8 name `c3 a4 2e 70 6e 67` |
| 3 | *(empty)* | 0 | 0 | `ffffffff` | free slot |
| 4 | `D:\Archive\` | 1 | 1 | `ffffffff` | second folder |
| 5 | `clip.mp4` | 10 | 1 | 4 | video → `D:\Archive\clip.mp4` |
| 6 | `tpl` | 1001 | 1 | 1 | face-template row – the last field is **not a folder**; PDR/P3M read it as the slot of the real image (§5) |
| 7 | `orphan.jpg` | 2 | 1 | 77 | parent index out of range → treat as no parent |

The first bytes of slot 1, annotated:

```text
61 2e 6a 70 67 00            "a.jpg" NUL
00 40 5e 7b 76 c9 cc 01      created   FILETIME 129700000000000000
80 d6 f6 7b 76 c9 cc 01      modified  FILETIME 129700000010000000
39 30 00 00                  size      12345
02 00 00 00                  type      2 (JPEG)
00                           dirty     0
01                           valid     1
00 00 00 00                  parent    slot 0
```

## 2. Resolving a full path

The original decides from `type`/`valid`, not from the parent sentinel `S[PPY]`
(derived from the disassembled name-resolver):

```text
full_path(i):
    e = entry[i]
    if e.valid == 0:                     return e.name
    if e.type in {1, 5, 25, 1001}:       return e.name          # name is already a full path
    p = e.parent
    if p == 0xFFFFFFFF or p >= N or entry[p].type == 0:
                                         return e.name          # fall back, never fail
    return entry[p].name + e.name
```

* Type 1001 (face rows / templates) short-circuits **before** `parent` is read as
  a folder: the field is never a folder slot there (see "Face rows" in §5).
* A parent index outside the table, or pointing at a free slot, makes Picasa fall
  back to the name alone rather than raise an error. Readers should do the same.
* Paths are Windows paths with backslashes. On a non-Windows machine you need a
  *path remap* (replace the drive/root prefix) because all stored paths are
  absolute. Because only folder entries hold full paths, remapping a library means
  rewriting folder entries only – the reference library's `ThumbIndex.remap`
  does exactly that.
* Matching paths is **case-insensitive** on Windows. Case-fold when building a
  lookup table.

`parent == 0xFFFFFFFF` appears on exactly the entries of type 0, 1 and 5 (empty,
folder, broken folder) `S[PPY]`. On other entries the value is an ordinary slot.
Folders are not nested through `parent`: a sub-folder is a folder entry with its
own full path.

## 3. Type codes

The code is the **format Picasa detected from the file's contents**, not from its
extension: a `.png`-named JPEG is type 2. The code is the index of a 30-way switch
in the executable plus 2 `S[PPY]` (ten independent matches).

| Type | Meaning | Extensions registered | Conf |
|---:|---|---|---|
| 0 | empty / free slot | – | V |
| 1 | folder | – | V |
| 2 | JPEG | `.jpg .jpeg .jpe` | V |
| 3 | GIF | `.gif` | V |
| 5 | broken folder (walker could not process it) | – | S |
| 6 | BMP | `.bmp` | V |
| 7 | PSD | `.psd` | S |
| 8 | AVI | `.avi .divx` | V |
| 10 | MP4 / MOV / MPG / MTS | `.mov .mp4 .mpg .mpeg .ty` | V |
| 11 | WMV | `.wmv` | V |
| 12 | ASF | `.asf` | S |
| 13 | TIFF | `.tif .tiff` | V |
| 14 | PNG | `.png` | V |
| 15 / 16 / 17 | audio: MP3 / WAV / WMA | `.mp3 .wav .wma` | S |
| 18 | RAW (extension list built at run time) | dynamic | S |
| 19 | palette | `.pal` | S |
| 21 | URL shortcut | `.url` | S |
| 22 | TGA | `.tga` | V |
| 25 | structural (not a file format; exact role unknown) | – | S |
| 27 / 28 / 29 | `.txt` / `.cpp .h .cc` / `.ogg` | | S |
| 31 | WebP | `.webp` | V |
| 1000 | no/unknown extension (returned by the classifier; not seen stored) | – | S |
| 1001 | face-template entry (lives in the same slot space as images) | – | V |

`V` here means the value was actually observed stored in a catalogue; `S` means it
is derived from the extension table. Unknown codes should be preserved, never
rejected.

The reference library keeps a name table (`TYPE_NAMES`) for display and treats the
code as an opaque integer otherwise.

## 4. The two timestamps

The two FILETIMEs have been described differently:

| Source | First | Second |
|---|---|---|
| XKI, PDR | created / "creation date" | modified / date |
| PPY (CSV header in the executable) | `Creation Time` | `Access Time` |
| PPY (behaviour) | – | the **write/modification** time; the thumbnail checksum uses it and the staleness check relies on it |

Use `created` and `modified`. Treat them as local-independent UTC FILETIMEs;
see [`data-encodings.md`](data-encodings.md#3-filetime). Free slots carry `0` in
both fields.

## 5. Behavioural notes

* **Slots are stable and never shrink** while a catalogue lives; deleted files
  leave type-0 entries (an observed 5 325 of 140 758 in a large catalogue).
  Reusing a free slot for a new file is not documented `?`.
* **The file is opened at start-up** as part of loading `db3` (together with
  schema migration and the `thumbindex.tid` companion file) `S[PPY]`. Do not edit
  it while Picasa is running.
* **Face rows (reference rows).** Two descriptions agree once combined:
  PDR/P3M (2012–13 databases) read an entry with an *empty name* whose last field
  points at a real image as a "reference row": it carries the `facerect` and
  `personalbumid` of **one** person, and the real image row can have many such
  rows. PPY (3.9.141) found that the entries of type **1001** are exactly the
  occupied slots of `facetemplatesV2_index.db`, that their last field is never a
  folder, and that the original's parent lookup returns "none" for them. The
  working definition is therefore: *an entry with an empty name or type 1001
  whose last field is the slot of a real file is a face row for that file*.
  Validate the target (in range, a real file); see
  [`pmp-tables.md`](pmp-tables.md) §4.1 and
  [`faces-and-people.md`](../features/faces-and-people.md). The reference library
  implements this as `ThumbIndex.reference_target`.
* **Size of the field**: a 32-bit `size` cannot represent files ≥ 4 GiB; what
  Picasa stores for such files was not observed `?`.
* P3M treats `0xFF` as a name terminator in addition to `0x00`; this was needed
  for a fragile name decoder and is **not** a property of the format.

## 6. Implementation

* Python: [`picasa_legacy.thumbindex`](../../implementations/python/src/picasa_legacy/thumbindex.py)
  – `ThumbIndex.read/parse/dumps/write`, `full_path`, `find`, `files`,
  `folders`, `remap`. CLI: `picasa-legacy thumbindex <db3-dir-or-file>`.
* Vectors: [`thumbindex.json`](../../spec/testvectors/thumbindex.json) – the
  hexadecimal file plus decoded entries and expected full paths.
* Prior art (not used as code): `archive/PicasaDBReader`, `archive/picasa3meta`,
  `archive/Sbktech`; and the Haskell reader in the xkikeg/PicasaDB project.

## Open questions

* `?` Exactly when `dirty` is set and cleared.
* `?` Behaviour for files ≥ 4 GiB, and for paths that are not valid UTF-8.
* `?` The full role of type 25.
