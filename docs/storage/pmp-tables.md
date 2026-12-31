# PMP tables: `imagedata`, `albumdata`, `catdata` (and the web-cache table)

This page is the **column catalogue** of Picasa's central database `db3/`: for
every column of the three PMP tables it gives the file name, the PMP type code,
the meaning and the value encoding, whether the column is legacy, and whether
Picasa 3.9 writes it. It also explains how rows of the different tables relate
(row index = `thumbindex.db` entry = row in every `imagedata_*.pmp` file),
what the "face rows" are, which kinds of rows `albumdata` has, what the
`catdata` categories are, and gives worked joins such as "which faces are in
image X?". The container format of a `.pmp` file and the layout of
`thumbindex.db` are **not** described here; see
[`pmp-format.md`](pmp-format.md) and [`thumbindex-db.md`](thumbindex-db.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [SBK], [PDR], [P3M], [XKI], [PPY:pmp-database.md], [PPY:picasa-imagedata-rekord.md],
         [PPY:picasa-arcfelismeres.md], [PPY:picasa-ini-format.md], [PPY:picasa-tartalomkulcs.md],
         [PPY:picasa-mappakezelo.md], [OBS]
```

Confidence tags (`V`/`S`/`I`/`?`) are explained in
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md). Most
facts below come from `PPY`, which analysed the Picasa 3.9 binary and
measured real databases and shows its evidence; where `PPY` gives a count it
is quoted as "measured on a real catalogue". No personal data from those
catalogues is reproduced: album names are replaced by row numbers and file
names by synthetic examples.

## 1. PMP reminder (five lines)

* One `.pmp` file = one **column** of one **table**: `<table>_<column>.pmp`
  (the name pattern is `%s_%s.%s` in the binary's `CPropertyMap`, which fits
  the community abbreviation "PMP" = *PropertyMap*). `V[PPY,PDR,SBK]`
* Header (20 bytes, little-endian): magic `CD CC CC 3F` (float32 1.6),
  `u16 type`, `u16 0x1332`, `u32 2`, `u16 type` (repeated), `u16 0x1332`,
  `u32 row count`; then `count` fixed-size values or `count` NUL-terminated
  strings. `V`
* `<table>_0` (4 bytes, magic only) is a **marker file**: the table exists.
  It is not a row counter. `V[SBK,PPY]`
* A table's length is that of its **longest** column; columns are created
  lazily, so any column file may be missing or shorter than the table, and a
  read past the end of a column means "undefined/empty". `V[SBK,PPY]`
* Details, parsing algorithm and edge cases: [`pmp-format.md`](pmp-format.md).

### 1.1 Type codes and signedness

The binary instantiates `CColumn<T, 1, 0x13320000 + code>`; the eight
constructors give the following mapping (`V[PPY]`, binary analysis):

| Code | C type | Bytes/row | Notes |
|---:|---|---:|---|
| `0x00` | NUL-terminated string | variable | 38 files in the measured install |
| `0x01` | `uint32` | 4 | |
| `0x02` | `double` | 8 | OLE variant time (days since 1899-12-30) when used for dates |
| `0x03` | **`int8`** (signed) | 1 | `SBK`/`PDR`/`P3M` read it unsigned; observed values are 0/1 |
| `0x04` | `uint64` | 8 | |
| `0x05` | `uint16` | 2 | |
| `0x06` | string (`char const*`) | variable | only `imagedata_tags` uses it; comma-separated list |
| `0x07` | **`int32`** (signed) | 4 | e.g. `edit_width` value `0xFFFFFFAA` is −86; `SBK`/`PDR`/`P3M` read it unsigned |

Sizes can be used to sanity-check a column: `albumdata_category.pmp` of 52 bytes
is `20 + 8×4` (eight `uint32` rows); `albumdata_date.pmp` of 84 bytes is
`20 + 8×8` (eight doubles); a `hascollage`/`unread` file of 28 bytes is
`20 + 8×1`. `I[OBS from PPY sizes]`

OLE variant time → Unix time: `unix_seconds = (value − 25569) × 86400`
(`SBK` uses the same 25569-day offset). Example: `45244.72859953704`
→ 2023-11-14 17:29:11 (no time zone is stored; the `backuphash` stamp is
computed from local time, section 3.6). `V`

## 2. The tables

| Table | Directory | Row = | Registered columns | Notes |
|---|---|---|---|---|
| `imagedata` | `db3/` | one `thumbindex.db` entry (file, folder, deleted slot or face row) | **44** constructor-registered in the 3.9 binary (registrar at `0x004127c0`), plus a handful observed on disk (section 3.2) | 59 `imagedata_*` files in the largest measured install; 32 in a small one `V[PPY]` |
| `albumdata` | `db3/` | one album (folder, user album, virtual album, people album) | 15 columns observed (section 5) | row index is **independent** of `imagedata` rows |
| `catdata` | `db3/` | one album *category* (the top-level groups of the folder tree) | 4 columns observed (section 6) | registered at `CThumbDB+0x760` |
| `cacheindex` | `cache/` (not `db3/`) | one cached HTTP response | 6 columns (section 7) | web feed cache, not part of the photo catalogue |

`PDR` lists the first three as "the Picasa database contains three tables"
and calls `catdata` "typically nearly empty" `S[PDR]`; the catalogue is in
fact small but never absent on a real install (section 6).

The thumbnail caches and `thumbindex.db` are **not** PMP tables even though
they live in the same folder; see [`thumbnail-cache.md`](thumbnail-cache.md)
and [`thumbindex-db.md`](thumbindex-db.md). The auxiliary text/binary files in
`db3/` (`starlist.txt`, `scanlist.txt`, `wordhash.dat`, ...) are inventoried in
[`profile-directory.md`](profile-directory.md).

## 3. `imagedata`

### 3.1 Row identity (read this first)

* **Row `i` of every `imagedata_<column>.pmp` describes entry `i` of
  `thumbindex.db`** (`i` counts entries from 0 in file order). The longest
  column, `imagedata_filetype`, had 140 758 rows = the number of
  `thumbindex.db` entries in a real catalogue. `V[PPY,P3M,PDR,SBK]`
* The same `i` is the slot number in the thumbnail caches (`thumbs`,
  `thumbs2`, `bigthumbs`, `previews`, `facetemplatesV2`); see
  [`thumbnail-cache.md`](thumbnail-cache.md). `V[PPY]`
* An entry is one of: a **folder** (`thumbindex` type 1, parent
  `0xFFFFFFFF`), a **file**, a **deleted/free slot** (type 0, empty name), a
  broken folder (type 5) or a **face row** (type 1001, section 4).
  Folder rows are real rows with (mostly empty) `imagedata` values and an
  empty thumbnail slot. `V[PPY]`
* **File name, size and timestamps are not (necessarily) PMP columns.** They
  live in `thumbindex.db` (name, two FILETIMEs, size, type, parent). A small
  real sample had no `name` column at all, although the binary registers one;
  whether `parent`, `size`, `creation`, `modified`, `updated` files exist on
  disk in 3.9 databases was not shown in any source. A reader should take
  paths from `thumbindex.db` and treat these six columns as optional. `?`
* Removed files keep their entry and are never compacted away: the
  slot arrays do not shrink (`PPY`), and `P3M` states that an entry of a
  removed file is not reused. Whether a free (type 0) slot is later recycled
  for a new file was not shown. `?`
* Path of row `i`: `thumbindex` gives `parent_name + own_name` (parent name
  ends in a backslash) for ordinary files, or the name alone for folders,
  `valid == 0` rows and types `{1, 5, 25, 1001}`; see
  [`thumbindex-db.md`](thumbindex-db.md). `V[PPY]`

### 3.2 Column catalogue

Legend. *Reg*: **R** = among the 44 columns registered by the Picasa 3.9
binary; **O** = observed in real `db3/` files but not in that list; **L** =
legacy (seen only in older installs or never written by 3.9). *W3.9*: whether
3.9 writes non-empty values (**Y** yes, **n** registered but never non-empty
in the samples, **L** legacy, **?** not shown). Offsets are the member offsets
inside the binary's `imagedata` object (`PPY`), useful only for matching the
numbering of the 44 columns. `Conf`: confidence tag.

| # | File `imagedata_<column>.pmp` | Code | Type | Reg | W3.9 | Meaning and encoding | Conf |
|---:|---|---|---|---|---|---|---|
| 1 | `parent` | 0x01 | u32 | R | ? | folder row index (`thumbindex` parent); presence on disk not shown, see 3.1 | ? |
| 2 | `name` | 0x00 | string | R | ? | file name; absent in the sampled 3.9 databases (names are in `thumbindex.db`) | ? |
| 3 | `filetype` | 0x01 | u32 | R | Y | format by **content**, same codes as `thumbindex.db` type (3.4); longest column | V |
| 4 | `fileflags` | 0x01 | u32 | R | Y | flag word; **bit meanings not decoded** | ? |
| 5 | `size` | 0x04 | u64 | R | ? | file size; real size is in `thumbindex.db`; presence not shown | ? |
| 6 | `creation` | 0x02 | double | R | ? | OLE variant time; presence not shown | ? |
| 7 | `modified` | 0x02 | double | R | ? | OLE variant time; presence not shown | ? |
| 8 | `updated` | 0x02 | double | R | ? | OLE variant time; presence not shown | ? |
| 9 | `width` | 0x01 | u32 | R | Y | pixel width of the **original** | V |
| 10 | `height` | 0x01 | u32 | R | Y | pixel height of the original | V |
| 11 | `rotate` | 0x00 | string | R | Y | rotation filter text, keeps the `rotate(N)` form (86 non-empty rows in a large catalogue); see [`picasa-ini.md`](picasa-ini.md) | V |
| 12 | `crop64` | 0x04 | u64 | R | Y | crop rectangle as packed `rect64` (3.5); `0` = none; 488 non-empty rows in a large catalogue | V |
| 13 | `flipped` | 0x00 | string | R | Y | flip flag text | S |
| 14 | `edit_width` | 0x07 | **i32** | R | Y | width of the edited image (not the file size); signed | V |
| 15 | `edit_height` | 0x07 | **i32** | R | Y | height of the edited image; signed | V |
| 16 | `caption` | 0x00 | string | R | Y | caption (5 non-empty rows in a large catalogue); mirrors the `caption=` ini key | S |
| 17 | `filters` | 0x00 | string | R | Y | applied filter chain (1 226 non-empty rows in a large catalogue); serialiser knows `rotate(%d)`, `rect64(%I64x)`, `redeye=1;`, `retouch=1;`, `picnik=1;`, and for videos `moviestart=`, `movieend=` | S |
| 18 | `text` | 0x00 | string | R | n | text overlay content; empty in all samples | S |
| 19 | `textactive` | 0x03 | i8 | R | n | text overlay active flag; always 0 in samples | S |
| 20 | `tags` | **0x06** | string | R | Y | keywords as a comma-separated list (342 non-empty rows in a large catalogue); the only type-0x06 column | V[XKI,PPY] |
| 21 | `edited` | 0x03 | i8 | R | Y | "has edits" flag | S |
| 22 | `revertable` | 0x03 | i8 | R | Y | something to revert to exists (`.picasaoriginals`); see [`non-destructive-editing.md`](non-destructive-editing.md) | S |
| 23 | `originslow` | 0x04 | u64 | R | Y | slow origin hash, `u64_le(MD5(whole file)[:8])` (3.6) | V |
| 24 | `originfast` | 0x04 | u64 | R | Y | fast origin hash over size + first/last bytes (3.6) | V |
| 25 | `uid64` | 0x04 | u64 | R | ? | "64-bit unique image id", web-oriented (binary string); value format **unmeasured** | ? |
| 26 | `aliasparents` | 0x01 | u32 | R | Y | image appears in several folders ("reference parents"); encoding unmeasured | ? |
| 27 | `lat` | 0x02 | double | R | Y | latitude in degrees (219 rows in a large catalogue) | V |
| 28 | `long` | 0x02 | double | R | Y | longitude in degrees | V |
| 29 | `colorspace` | 0x03 | i8 | R | Y | colour-space flag; schema version key `colorspaceversion` | S |
| 30 | `personalbumid` | 0x01 | u32 | R | Y | **albumdata row** of the person assigned to this (face) row; `0` = none (4.2) | V |
| 31 | `suggestionpersonalbumid` | 0x01 | u32 | R | Y | person album row *suggested* and awaiting confirmation | S |
| 32 | `facequality` | 0x01 | u32 | R | Y | face-detection quality score; ≥ 5000 counts as a member for the album checksum (5.4) | V |
| 33 | `facerect` | 0x04 | u64 | R | Y | **mixed**: `rect64` of the face, or sentinel `1` / `0` (3.5) | V |
| 34 | `deferredface` | 0x00 | string | R | Y | `rect64(<hex>),<contact_id>;...` face list with hashed contact ids (4.3) | V |
| 35 | `deferredregion` | 0x00 | string | R | Y | `rect64(<hex>),<Name>;...` face list with plain names (4.3) | V |
| 36 | `facerectdata` | 0x00 | string | R | Y | face landmarks `conf(..),pan(..),leye(x,y),reye(x,y),mouth(x,y)`; most rows hold the marker `1` | V |
| 37 | `personalbumrecs` | 0x01 | u32 | R | Y | suggested person album row (generation 1); `0xFFFFFFFF` = none | V |
| 38 | `personalbumrecvalues` | 0x01 | u32 | R | Y | score of that suggestion (about 5 100–6 300 measured) | V |
| 39 | `personalbumrecs2` | 0x01 | u32 | R | Y | as 37, generation `facetemplatesV2` | V |
| 40 | `personalbumrecvalues2` | 0x01 | u32 | R | Y | as 38, generation 2 | V |
| 41 | `peoplealbumchecksum` | 0x05 | u16 | R | Y | **not a checksum**: state/version flag, constant 34 (`0x22`) on the few rows that carry it | I |
| 42 | `tagdate` | 0x02 | double | R | Y | date of the last tag/keyword change (OLE variant time); 115 rows in a large catalogue | S |
| 43 | `fdbhash` | 0x01 | u32 | R | ? | hash of the face-DB record; formula unknown | ? |
| 44 | `backuphash` | 0x05 | u16 | R | Y | **timestamp stamp**, not a file hash (3.7) | V |
| — | `avgcolor` | 0x01 | u32 | O | Y | average colour `0xAARRGGBB` (3.8); the only column Picasa *computes* from pixels; present in all real databases | V |
| — | `geoview` | 0x00 | string | O | Y | KML `<LookAt>` snippet; non-empty exactly when `lat`/`long` are set (219 of 219 rows) | V |
| — | `redo` | 0x00 | string | O | n | empty in all samples (the `redo=` ini key exists, the column is not populated) | S |
| — | `onlinechecksum` | 0x00 | string | O/L | L | legacy online-service value, empty in all samples | S |
| — | `suppress` | ? | ? | L | L | present in an older install and in `P3M`'s 2012 sample; not in 3.9 | S[PPY,P3M] |
| — | `fileid` | ? | ? | L | L | only in `P3M`'s 2012 sample listing; nothing known | ? |
| — | `star` | — | — | L | L | **not a column**: 3.9 keeps stars in `db3/starlist.txt` (see [`profile-directory.md`](profile-directory.md)) | V |
| — | `<account>_lhlist` | 0x00 | string | L | L | online albums of the image for one Google account; match `imagedata_*_lhlist` (account name in the file name is personal data) | S[P3M,PPY] |

Notes on the catalogue:

* Column-set differences between installs: `tagdate`, `facequality` and the
  `personalbumrecs*` pair exist in newer 3.9 installs; `suppress` only in the
  older one. A 32-row small database (a fresh scan) had exactly 32
  `imagedata_*` columns, all listed above (`aliasparents`, `avgcolor`,
  `backuphash`, `colorspace`, `crop64`, `deferredface`, `deferredregion`,
  `edit_height`, `edit_width`, `edited`, `facequality`, `facerect`,
  `facerectdata`, `fileflags`, `filetype`, `filters`, `flipped`, `geoview`,
  `height`, `lat`, `long`, `originfast`, `peoplealbumchecksum`,
  `personalbumid`, `redo`, `revertable`, `rotate`,
  `suggestionpersonalbumid`, `tags`, `text`, `textactive`, `width`). `V[PPY]`
* A reader must never fail on an unknown `imagedata_*` file: the open
  `imagedata_<account>_lhlist` family shows that column names can contain
  an account name.
* `P3M`'s own list of 2012 column names (`aliasparents ... width`) is the
  oldest evidence that the column set predates 3.9; `P3M` reads types `0x03`,
  `0x05`, `0x07` as **unsigned** and the 8-byte type through a platform
  dependent `array('L')`; use the table above instead.

### 3.3 Dates

`creation`, `modified`, `updated` and `tagdate` are `double` OLE variant time:
days since 1899-12-30 00:00, fractional part = time of day, no zone stored
(the `backuphash` stamp uses local time; for the other columns this is not
stated). The `thumbindex.db` timestamps are different: two Windows FILETIMEs
(100 ns ticks since 1601-01-01 UTC). `V`

For a **video** the modification date has no PMP column and no ini key: it
lives in the first FILETIME of the `thumbindex.db` entry plus the NTFS
creation time. For an untouched video the two `thumbindex` FILETIMEs were
bit-equal in 2 695 of 2 695 (and 17 of 17) measured entries. `V[PPY]`
For stills the **first** FILETIME is the metadata capture date (EXIF
DateTimeOriginal), frozen at scan time, and the **second** is the file's
last-write time. See [`thumbindex-db.md`](thumbindex-db.md). `V[PPY]`

### 3.4 `filetype` codes (reminder)

`filetype` equals the `thumbindex.db` type, and is determined from the file
**content**, not the extension (33 `.png` files were type 2 = JPEG in a
large catalogue). The authoritative table is in
[`thumbindex-db.md`](thumbindex-db.md); the values seen in real catalogues:

| Code | Meaning | Code | Meaning |
|---:|---|---:|---|
| 0 | empty / free slot | 11 | WMV |
| 1 | folder | 13 | TIFF |
| 2 | JPEG | 14 | PNG |
| 3 | GIF | 22 | TGA |
| 5 | broken folder (scanner could not process it) | 25 | structural type in the name-resolution rule; not a file format, role unnamed |
| 6 | BMP | 31 | WebP |
| 7 | PSD `S` | 1001 | **face-template row** (not a file; section 4) |
| 8 | AVI | | |
| 10 | MP4 / MPG / MTS | | |

`V[PPY]` for 0–6, 8, 10, 11, 13, 14, 22, 31, 1001; 7 (PSD) and 25 are `S`.

### 3.5 `rect64` and the three rectangle columns

`crop64`, `facerect` and every `rect64(<hex>)` text are one 64-bit value:

```text
value = (m0 << 48) | (m1 << 32) | (m2 << 16) | m3          each m = 16 bit
left   = m0 / 65535     top    = m1 / 65535
right  = m2 / 65535     bottom = m3 / 65535                relative to the image
```

* Divide by **65535** (so `ffff` = 1.0). In text form the hex loses leading
  zeros (15-digit values occur): left-pad to 16 digits. `V` (conventions §5)
* The ini key is `rect64(<hex>)`; the column is the numeric value.
* Worked example (`PDR` blog): `0x67873bec9e1e933d` → `m = 26503, 15340,
  40478, 37693` → `0.4044, 0.2341, 0.6177, 0.5752`; on a 3264×2448 image that
  is roughly the box (1320, 573)–(2016, 1408). (The blog's decimal table and
  its printed hex disagree on one component; the hex above is self-consistent.)
* **`facerect` is a mixed column**, not a boolean: `V[PPY]`

| Value | Meaning |
|---|---|
| a valid `rect64` | face region stored for this row (629 such rows in one measured install) |
| exactly `1` (`0x0000000000000001`) | "processed, intentionally **no rectangle**": the face detector ran, or Folder Manager marked the folder as excluded from face recognition; protects the row from re-detection |
| `0` | not processed yet |

  Measured: one install had 7 044 `facerect` rows with only values 0/1; another
  had 4 344 rows = 629 real rectangles + 2 575 × `1` + 1 140 × `0`. The
  detector writes a value only when the current one is `0`, which is why `1`
  is sticky; the reader has three branches (`1` → empty rectangle, `0` →
  fallback, otherwise unpack). `PDR` skips rows equal to `0000000000000001`.
  Which rows (image rows or face rows) carry the 629 real rectangles is not
  stated (section 4.1). `?`

### 3.6 Hash columns

**`originfast`** (u64): `V[PPY, PPY:picasa-tartalomkulcs.md]` (verified on 10/10 and
12/12 files)

```text
FEJ   = min(size, 16834)                      # 16834 = 0x41C2
FAROK = 16834            if size > 33668      # 33668 = 0x8384
        size - FEJ       otherwise
digest   = MD5( uint32_le(size) ‖ first FEJ bytes ‖ last FAROK bytes )
originfast = u64_le(digest[0:8])
```

**`originslow`** (u64): `u64_le(MD5(whole file)[:8])` (18/18 verified). Used
as the collision resolver when two files share an `originfast`.
The `.picasa.ini` key `originhash=` is the 32 hex digits
`"%016x" % originfast + "%016x" % originslow` (16/16 on real files). Both
values describe the **origin**: a copy created by Picasa inherits the source
file's values (four copies shared one value), and the bytes hashed are those
seen the first time Picasa learns the file, not refreshed on every save. `V[PPY]`

**`backuphash`** (u16): not a file hash but a timestamp stamp. `V[PPY]`

```text
d = OLE_DATE(localtime(now))            # the double
w0, w1, w2, w3 = the four little-endian 16-bit words of d's 8 bytes
backuphash = w0 ^ w1 ^ w2 ^ w3          # written as %d in .picasa.ini
```

Example (computed from the formula, not from a Picasa file):
`d = 45244.72859953704` has words `63983, 20655, 6039, 16614`, so
`backuphash = 65073`. It is re-stamped when rotate, caption, keywords, faces,
crop and similar metadata change. The companion ini key
`BKTag <set name>-backuphash` records the value a backup set last copied;
equality means that file is up to date in that set. A folder's
`.picasa.ini` is stamped at once, so all sections of one file can share the
value. Whether it takes part in the Originals/restore logic is unknown. `?`
See [`picasa-ini.md`](picasa-ini.md) and [`../features/backup.md`](../features/backup.md).

### 3.7 `avgcolor`

`avgcolor` (u32) is the average colour of the image, the only column Picasa
derives from pixel data. `V[PPY]` (125 070 + 8 382 rows measured)

* Computed only for images with width ≥ 2 and height ≥ 2; `0` means "not
  computed".
* Per channel `k` of the BGRA pixel buffer: `avg[k] = floor(sum_of_bytes / N)`
  (integer, truncating).
* `value = (avg[3] << 24) | (avg[2] << 16) | (avg[1] << 8) | avg[0]`; in
  memory order BGRA, so the dword reads `0xAARRGGBB`.
* The alpha byte is `0xFF` in 125 070 rows and `0xFE` in 8 382 rows: a single
  non-opaque pixel truncates 255 to 254. Do not treat `0xFE` as meaningful.
* Examples: `0xFFACA190` = RGB (172, 161, 144); a synthetic grey-ramp test
  image gave `4286479998` = `0xFF7E7E7E`. Whether the full-resolution image or
  a thumbnail buffer is averaged was not measured. `?`

### 3.8 Geotag, rotation, edit columns

* `lat`/`long` are degrees as doubles. `geoview` holds a KML `<LookAt>`
  fragment with longitude, latitude, range, tilt and heading, written
  whenever a position is set; the ini key is `geotag=<lat>,<lon>` (`%lf,%lf`).
  Whether the two always agree numerically is untested. `?` Video geotag uses
  the same code path (0 of 2 712 measured videos had one).
* `edit_width`/`edit_height` are signed `int32` and describe the rendered edit,
  independently of `width`/`height`.
* `edited`, `revertable`, `flipped`, `colorspace`, `textactive` are small
  flags; their exact value sets were not tabulated beyond 0/1. `S`
* `rotate`, `filters`, `crop64`, `caption`, `tags` mirror the corresponding
  `.picasa.ini` keys; the database is a cache of them and Picasa rebuilds it
  from the ini files and EXIF/XMP when `db3/` is lost (see
  [`profile-directory.md`](profile-directory.md)).

## 4. Faces in `imagedata`

### 4.1 Where face data lives

There are **two representations** of faces and Picasa 3.9 keeps both:

1. **On the image row**: the text columns `deferredface`/`deferredregion`
   (all faces of the image) and the `facerect` sentinel `1`/`0` "face
   detection ran" (7 044 rows with only 0/1 in a catalogue without face rows).
2. **On dedicated face rows**: extra `thumbindex.db` entries of type **1001**
   that carry the per-face data: `facerect`, `personalbumid`, and (by the
   counts below) `facequality` and a 1 044-byte `facetemplatesV2` template
   blob. `PDR`/`P3M` call them "reference rows".

Evidence for the face rows:

* **PDR/P3M** (2012–2013 databases): a "reference row" has an **empty name**
  and a `thumbindex` pointer field ≠ `0xFFFFFFFF`; that pointer is the row
  index of the *real image*. The face's rectangle and person are read from the
  reference row (`facerect`, `personalbumid`) and attached to the real image;
  a real image can have many reference rows (one per face). The blog's
  example: virtual row 268 refers to real row 266. `P3M` builds the same
  `image_row → [face_rows]` map. `V[PDR,P3M]`
* **PPY** (3.9.141): the entries of `thumbindex` type 1001 are **not files**.
  In one catalogue the 1001 rows were exactly the 412 occupied slots of
  `facetemplatesV2_index.db` (set equality, 412 = 412), their pointer field
  does **not** point at a folder (the binary's parent lookup returns "none"
  for type 1001 *before* reading the pointer), and 412 rows had a non-zero
  `facequality`. In another catalogue (no faces named) there were no 1001
  rows, and every empty-name entry was a deleted file. `V[PPY]`

These two views are compatible: a type-1001 row with an empty name is the
"reference row" of `PDR`/`P3M`. Indirect support for "pointer = the image's
row": in one catalogue's `thumbs` index the face-crop slots 111–113 carry the
same checksum as the photo in slot 20, and slot 20 is what their pointer field
holds (see [`thumbnail-cache.md`](thumbnail-cache.md) §5). `S[PPY]` What `PPY`
did **not** verify is the rule itself: it only shows that the pointer of a
1001 row is not a folder, and `PPY` itself notes that the
in-memory link may be a different field. So: treat the `PDR`/`P3M` rule
as the working definition, and **validate** the target (it must be a non-folder,
non-1001, non-empty entry). `I[PDR,P3M,PPY]`

### 4.2 Face-related columns

| Column | Placement | Meaning |
|---|---|---|
| `facerect` | image rows (sentinel) and face rows (rectangle) `I` | see 3.5 |
| `personalbumid` | face rows (the binary's face query reads it only when `filetype == 1001`) | person's `albumdata` row; `0` = nobody; in one install all 115 non-zero values pointed at rows whose token is `]facealbum:<N>` (N = the same row) and none at `]unknownface` |
| `suggestionpersonalbumid` | face rows `I` | proposed person, confirmation pending (1 non-zero row measured) |
| `facequality` | face rows `I` | detection score; the 412 non-zero values equal the number of type-1001 rows (row identity not checked) |
| `personalbumrecs`, `…2` | face rows `I` | candidate person rows; `0xFFFFFFFF` = none |
| `personalbumrecvalues`, `…2` | face rows `I` | candidate scores, about 5 100–6 300 |
| `facerectdata` | face rows `I` | landmarks `conf(0.652),pan(-3.963),leye(x,y),reye(x,y),mouth(x,y)` in relative coordinates; most rows hold the marker `1` (2 565 of 2 977 non-empty rows in one install) |
| `deferredface`, `deferredregion` | image rows | section 4.3 |
| `peoplealbumchecksum` | n/a | constant 34 on 301 of 19 636 rows; 300 of 301 have a `facerect`; **not** a checksum |
| `fdbhash` | n/a | formula unknown |

The binary's face query returns `0` when the row's `filetype != 1001` and
otherwise the row's `personalbumid` (or `suggestionpersonalbumid` when asked
for the suggestion). The *Properties* dialog reads `personalbumid`,
`suggestionpersonalbumid`, `facequality`, `personalbumrecs`,
`personalbumrecvalues`, `facerectdata`, `width` and `height`; it does **not**
read `facerect`, `deferredface` or `deferredregion`. `S[PPY]`

### 4.3 `deferredface` and `deferredregion`

Both are `;`-separated lists of `rect64(<hex>),<id>` entries on the image row,
equivalent to the `faces=` line of `.picasa.ini` (see
[`picasa-ini.md`](picasa-ini.md) and
[`../features/faces-and-people.md`](../features/faces-and-people.md)).

| Column | Second component | Notes |
|---|---|---|
| `deferredface` | 16-hex **contact id**; `ffffffffffffffff` = unknown/unassigned; `0` = unfilled | the same `faces=` shape as the ini key, `0` fills a slot to keep positions aligned; `ffff…` marks an *ignored* face |
| `deferredregion` | the person's **plain name** | a snapshot: **not** rewritten when a contact is renamed |

Measured: one install had 10 175 non-empty `deferredregion` rows with 13 941
regions; in another, `deferredface` had 6 870 rows and 11 128 regions, of
which `ffffffffffffffff` was the commonest value (2 289 regions). On the
1 588 rows where both columns were populated the rectangles were
bit-identical (3 104 regions) and 98.2 % of them gave an unambiguous
`contact_id → name` map; duplicate contacts (one person, two ids) occur.
`V[PPY]` Contact ids are install-specific (see
[`contacts-xml.md`](contacts-xml.md)); import by **name**.

### 4.4 Worked join: which faces are in image X?

Input: the path `C:\Photos\Trip\img_0001.jpg` (synthetic).

```text
1. thumbindex.db: find the folder entry whose name is "C:\Photos\Trip\" -> row 10.
   Find the entry with parent == 10 and name == "img_0001.jpg"         -> row 11.
   (path of row i = name(parent(i)) + name(i); compare case-insensitively)
2. Inline faces (works without any face rows):
     deferredregion[11] = "rect64(1f40...),Alice;rect64(5a00...),Bob"
     deferredface[11]   = "rect64(1f40...),<id_A>;rect64(5a00...),<id_B>"
   Split on ';', then on the first ',' ; pad hex to 16 digits ; decode (3.5).
3. Face rows (the structured route):
     faces = [ j for j in rows
               if thumbindex.name[j] == "" and thumbindex.pointer[j] == 11
                  and filetype[j] == 1001 ]            # PDR/P3M reference rows
     for j in faces:
        facerect[j]       -> skip when value == 1 or 0  (no rectangle)
        personalbumid[j]  -> albumdata row p ; 0 means "no person"
        albumdata_name[p] -> person's name
        albumdata_albumcontactids[p] -> contact id (hex) -> contacts.xml name
        albumdata_token[p] -> "]facealbum:<p>" (or "]unknownface")
        facequality[j], facerectdata[j] -> detector quality and landmarks
4. Suggestions: personalbumrecs[j] (0xFFFFFFFF = none) with personalbumrecvalues[j].
```

Rules of thumb: take the *rectangle* from the image's `deferredface` /
`faces=` (always complete), the *name* from the person album row
(`albumdata_name`) or from `deferredregion`, and use face rows when you need
detection quality, landmarks or the `facetemplatesV2` thumbnail
(`thumbnail-cache.md`). `]facealbum:<N>` embeds the **row index** `N`, which
is installation-dependent and can shift on reindex; match persons by name or
contact id, never by `N` across catalogues. `V[PPY]`

### 4.5 Worked join: all images of person P

```text
p = row r of albumdata where token == "]facealbum:r" and name == "<person>"
members = [ i for i in imagedata rows if personalbumid[i] == p ]   # face rows
images  = { thumbindex.pointer[i] for i in members }               # their real images
```

`albumdata_albumpeoplechecksum[p]` is derived from exactly this member set
(section 5.4), so it detects a stale people album. `V[PPY]`

## 5. `albumdata`

One row per album-like object. Row index `r` is the slot index in
`albums_index.db` (the album cover thumbnail, see
[`thumbnail-cache.md`](thumbnail-cache.md)) and the target of
`imagedata_personalbumid`. It is **not** related to the `imagedata` row
numbers. Lengths measured on real catalogues: 144, 2 371 and 125 rows
(longest column). `V[PPY]`

### 5.1 Columns

| # | File `albumdata_<column>.pmp` | Code | Type | Meaning and encoding | Conf |
|---:|---|---|---|---|---|
| 1 | `name` | 0x00 | string | display name; for a folder album the folder title; for people albums the person's name | V |
| 2 | `token` | 0x00 | string | row kind, see 5.2 | V |
| 3 | `uid` | 0x00 | string | 32 hex digits; the suffix of `]album:<uid>` | S |
| 4 | `category` | 0x01 | u32 | **row index into `catdata`** (section 6) | V |
| 5 | `filename` | 0x00 | string | absolute folder path **with trailing `\`** for disk folders; empty for virtual albums | V |
| 6 | `date` | 0x02 | double | the folder's own date, OLE variant time (5.3) | V |
| 7 | `description` | 0x00 | string | free text (`.picasa.ini` `description`) | S |
| 8 | `location` | 0x00 | string | free text (`.picasa.ini` `location`) | S |
| 9 | `music` | 0x00 | string | exists as `albumdata_music.pmp`; value never observed | ? |
| 10 | `hascollage` | 0x03 | i8 | 1 when `PicasaCollage.cxf` exists in the folder; set at album load/save; 2 370 of 2 370 rows were 0 in one catalogue | V |
| 11 | `unread` | 0x03 | i8 | 1 for folders with newly imported images (330 of 2 366 rows); likely drives the bold folder name (unverified) | S |
| 12 | `inisync` | 0x04 | u64 | FILETIME of the folder's `.picasa.ini` last-write time (5.5) | V |
| 13 | `albumcontactids` | 0x04 | u64 | the **contact id** of a people album; hex equals `contacts.xml` `id=` (9 of 9) | V |
| 14 | `albumpeoplechecksum` | 0x01 | u32 | checksum of a people album's members (5.4) | V |
| 15 | `<account>_lh` | 0x04 | u64 | online (Lighthouse) album id for one account; match `albumdata_*_lh` | S[P3M,PPY] |

A fresh live database after the first scan had exactly the columns
`category, date, description, filename, hascollage, location, music, name,
token, uid, unread` (plus the marker `albumdata_0`). `V[PPY]` The people-album
columns (`albumcontactids`, `albumpeoplechecksum`) were not in that fresh
database, so they are probably created with the first person album. `I`

### 5.2 Row kinds (`token`)

| Token | Kind | Notes |
|---|---|---|
| `]album:<uid>` | folder album or user album | `uid` column repeats the 32-hex suffix; `filename` is set for folders. This is also the token of the matching `[.album:<token>]` section in `.picasa.ini` and of the manual-order entry in `wordhash.dat` (5.6) `S` |
| `]facealbum:<N>` | **person album** ("face album") | `N` equals this row's own index; `albumcontactids` holds the contact; `category` = People `V` |
| `]unknownface` | collector for unnamed faces | shown as "Unnamed"; `category` = People `V` |
| `]ignoreface` | collector for ignored faces | the same album row toggles between this and `]unknownface`; never observed in `db3/` `?` |
| `]star` | virtual album of starred photos | presumably filled from `starlist.txt` `I` |
| `]updated` | virtual album "recently updated" | `S` |
| `]screensaver` | screensaver list | `S` |
| `]search` | search results | `S` |
| `]history:email`, `]history:upload` | e-mail / upload history albums | `S` |
| `]web_…` | web albums | `S` |
| `]album:removed` | **tombstone** written by Folder Manager "Remove from Picasa"; images are not deleted | `S[PPY:picasa-mappakezelo.md]` |

Kinds of rows in practice: **folder albums** (`filename` ≠ empty, `category`
Folders on Disk or another folder category), **user albums**, **people
albums**, and **virtual albums** (no `filename`; `category` 0, Labels).
A measured small database had `category` 0 = virtual (starred, recently
updated, labels), 1 = one disk folder with a different classification,
2 = ordinary disk folder, 8 = People. `V[PPY]`

### 5.3 `date`

OLE variant time; equals the `[Picasa] date=` line of the folder's
`.picasa.ini` (written `date=%f`), e.g. `45244.72859953704`. It is **not**
the minimum or maximum of the images' dates. When a folder is first added,
Picasa's "auto date" command takes the earliest item time (initial value
949998.0 means "no date"; an empty album returns −1). Virtual albums carry
the database creation time. `V[PPY]`

### 5.4 `albumpeoplechecksum`

A rolling checksum over the face rows of a person album: `V[PPY]` (8 of 9
albums bit-exact; the ninth is explained as a stale stored value)

```text
acc = 0
for i in 0 .. rows-1  (ascending imagedata rows):
    if personalbumid[i] == album_row
       and (i >= len(facequality) or facequality[i] >= 5000):
        acc = rol32(acc, 7) ^ i
albumpeoplechecksum[album_row] = acc
```

It is written only when the value changes. The check detects that the member
set of a people album changed.

### 5.5 `inisync`

FILETIME of the `.picasa.ini` file at the time the database last synchronised
with it. If the ini is newer, Picasa re-reads the folder. 783 of 787 checkable
rows matched the actual ini last-write time to ≤ 2 ms; 27 rows held garbage
out-of-range values. Registry preference `Preferences\AlbumIniSync` controls
the behaviour. `V[PPY]` See [`picasa-ini.md`](picasa-ini.md).

### 5.6 Order of albums and of images

* **Album order in the tree** is computed, not stored: category priority
  (`catdata_catpri`, descending) → category name (lower-cased) → special
  tokens (`]album` rows sort after others, `]facealbum` rows after others,
  two person albums by the person sort) → the user's sort mode (date
  ascending/descending, size, name, colour, priority) → name (with a quirk
  for four-digit year prefixes 1800–2100) → lower row index first. `S[PPY]`
* **Manual image order inside an album** (the "priority" sort, drag-and-drop)
  is **not** a PMP column and not in `.picasa.ini`: it is stored in
  `db3/wordhash.dat` under the album's `]album:<uid>` entry as an ordered
  `uint32` list of **`thumbindex` row ids**. Position *n+1* is list element
  *n*. Record encoding: `pool_string_offset:u32, id_count:u32`, then
  `id_count × thumbindex_row:u32`. The order is therefore local to one
  catalogue and not portable through `.picasa.ini`. `V[PPY]` (three controlled
  snapshots plus writer/reader analysis). Details: [`profile-directory.md`](profile-directory.md).

## 6. `catdata`

Four columns, one row per **category** (the top-level groups of Picasa's
folder tree). `V[SBK,PPY]`

| File `catdata_<column>.pmp` | Code | Meaning | Conf |
|---|---|---|---|
| `name` | 0x00 string | category name; `catdata_name.pmp` of a small Windows sample was 136 bytes = 9 names | V |
| `catpri` | 1 byte/row, probably 0x03 | category priority 0–100, sorted **descending** in the tree | S (type code not stated) |
| `state` | 1 byte/row | per-category state (e.g. expanded); meaning not decoded | ? |
| `info` | 0x00 string | for **Hidden Folders**: the **unsalted MD5, hex-encoded, of the collection password**; the file appears only after a password was set | S[PPY] |

Built-in categories in file order:

| Row | Windows (`PPY`, 9 rows) | Mac 3.9.0.522 (`SBK`, 10 rows) |
|---:|---|---|
| 0 | Labels | Labels |
| 1 | Projects (internal) | Projects (internal) |
| 2 | Folders on Disk | Folders on Disk |
| 3 | Web Albums | **iPhoto Library** |
| 4 | Web Drive | Web Albums |
| 5 | Exported Pictures | Web Drive |
| 6 | Other Stuff | Exported Pictures |
| 7 | Hidden Folders | Other Stuff |
| 8 | People | Hidden Folders |
| 9 | (user collections follow) | People |

A larger real database had 20 rows (the built-ins plus user-created
collections), so a reader must not hard-code 9 or 10. The Mac list is the only
published 10-entry list; the Windows order is the one measured by `PPY`
(`V` for the 9 names: their NUL-terminated lengths plus the 20-byte header add
up to exactly the 136-byte file; `albumdata_category` = 8 for People matches).
`albumdata_category` selects a
category by **row index**; the measured Windows values are 0, 1, 2 and 8, and
`Hidden Folders` (7) occurred in no album row. Membership of the Hidden
Folders collection is authoritative in `.picasa.ini` (`P2category=Hidden
Folders`); the password hash lives only in `catdata_info.pmp`, so deleting
`db3/` loses the password. `S[PPY]`

## 7. The web-cache table `cacheindex` (in `cache/`)

A separate PMP table in the profile's `cache/` folder (not in `db3/`), one row
per cached HTTP response. `V[PPY]` (measured on a real profile)

| File `cacheindex_<column>.pmp` | Code | Meaning |
|---|---|---|
| `url` | 0x00 | request URL |
| `key` | 0x00 | cache key |
| `fn` | 0x00 | file name below `cache/feeds/` (MD5-shaped); the raw Atom XML is stored there |
| `etag` | 0x00 | HTTP ETag |
| `lastfetch` | 0x02 | time of last fetch (double, date-like) |
| `serial` | 0x01 | sequence number |

The profile's `network.log` showed only two endpoints (an update check and
the "Picasa readme" Atom feed); see [`profile-directory.md`](profile-directory.md).

## 8. Which columns does Picasa 3.9 write?

| Group | Columns | Remark |
|---|---|---|
| Created by a first scan | `filetype`, `width`, `height`, `avgcolor`, `originfast`, `edit_width`, `edit_height`, `facequality`, `facerect`, `facerectdata` (and `crop64`, `tags` in the same small run) | a fresh small database; the `_0` markers appear at start, the other files after the first scan; `fileflags` and `backuphash` appear in other samples and their trigger is not shown |
| On edit/tagging | `rotate`, `crop64`, `filters`, `flipped`, `edited`, `revertable`, `caption`, `tags`, `tagdate`, `lat`, `long`, `geoview`, `originslow` | sparse: only rows that have a value |
| Faces | `facerect`, `facerectdata`, `facequality`, `personalbumid`, `suggestionpersonalbumid`, `personalbumrecs*`, `deferredface`, `deferredregion`, `peoplealbumchecksum`, `fdbhash` | only after face detection |
| Registered but empty in all samples | `text`, `textactive`, `redo` | n |
| Legacy / not written | `star` (not a column), `suppress`, `onlinechecksum`, `fileid`, `<account>_lhlist`, `albumdata_<account>_lh` | online services were shut down |
| Unclear | `uid64`, `fdbhash`, `aliasparents`, `albumdata_music`, `catdata_state` | meaning unmeasured |

The Picasa 3.9 `Preferences\FRWriteFaceDataINI` option (default 0) gates the
optional `facedata` ini key; the database columns are written regardless. `S`

## Open questions

1. **`fileflags`**: bit meanings are undecoded. `?`
2. **`uid64`, `fdbhash`, `aliasparents`, `albumdata_music`, `catdata_state`**:
   value formats and semantics unmeasured. `?`
3. **Face-row linkage**: confirm that the pointer of a type-1001 row is the
   row index of the owning image in 3.9 databases (`PDR` says so for 2013
   databases, `PPY` only shows "not a folder"). Which rows carry the real
   `facerect` values (image rows or face rows)? `?`
4. **`catdata`**: the type code of `catpri`, the meaning of `state`, how the
   10-entry Mac list maps onto the 9-entry Windows list, and the meaning of
   `albumdata_category` 1 (a disk folder in "Projects (internal)"?). `?`
5. **`unread`** driving the bold folder name; **`hascollage`** is always 0 in
   the samples (set only when `PicasaCollage.cxf` exists). `?`
6. Whether `parent`, `size`, `creation`, `modified`, `updated`, `name` columns
   exist at all in 3.9 databases (the sample had none of them). `?`
7. Whether free (type 0) `thumbindex` rows are ever recycled for new files. `?`
8. Whether `lat`/`long` always agree with the `geoview` KML, and whether
   `avgcolor` is computed from the full image or from a thumbnail buffer. `?`
9. Source contradictions kept visible here: unsigned (`SBK`/`PDR`/`P3M`) versus
   signed (`PPY` binary) reading of types `0x03`/`0x07`; `facerect` as a
   boolean flag (an early `PPY` claim, retracted) versus the mixed column;
   `peoplealbumchecksum` is not a checksum (its name suggests otherwise);
   catdata has 10 (Mac, `SBK`) versus 9 (Windows, `PPY`) rows.
