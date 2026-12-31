# Thumbnail and preview cache (`*_index.db` + `*_0.db`)

Picasa keeps rendered thumbnails, previews, album covers and face templates in
a family of **block files** inside `db3/`. Each store is a pair
`<name>_index.db` (a small index of three `uint32` arrays) and `<name>_0.db`
(the concatenated JPEG blobs). This page specifies the index layout, the
slot ↔ catalogue-row mapping, the checksum ("key") formula, the size tiers and
their fall-back order, retention and growth behaviour, what pixels are stored,
the album-cover format, and a recipe to extract the thumbnail of a file given
its path. It also **corrects** the seed-note claim that there is one
memory-mapped `thumbs.db`: there is no such file (section 1).
`thumbindex.db` (path → row index) is a different file with a different
format; see [`thumbindex-db.md`](thumbindex-db.md). The PMP columns are in
[`pmp-tables.md`](pmp-tables.md).

```text
Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [XKI], [PPY:pmp-database.md], [PPY:picasa-tartalomkulcs.md], [PPY:picasa-fo-ablak-elrendezes.md],
         [SBK], [P3M], [OBS]
```

Confidence tags are defined in
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md). The
numbers come from `PPY`, which measured real catalogues of 3 000 to 140 000
files and the Picasa 3.9 binary and shows its evidence; counts below are
quoted as measurements, not as properties of every installation.

## 1. There is no single `thumbs.db`

| Claim | Where | Status |
|---|---|---|
| "The `.db` files use the standard Windows `thumbs.db` format" | `SBK` | **Wrong**: not an OLE2 compound file; custom index + blob file |
| "Thumbnails are in one memory-mapped `thumbs.db`" | repository seed note `overview.md` §2.3 | **Wrong** on both counts: several stores, each a pair of files; no evidence of memory mapping |
| Files named `thumbs_index.db`, `thumbs_0.db`, `thumbs2_*`, `bigthumbs_*`, `previews_*`, `albums_*`, `facetemplatesV2_*` | `XKI`, `PPY`, real installs | **Correct** `V` |

The binary names its four photo stores by the logical file names `thumbs.db`,
`thumbs2.db`, `bigthumbs.db` and `previews.db`; the block-file class derives
`<base>_index.db` and `<base>_0.db` from such a name. That is probably where
the "thumbs.db" idea came from. `I[PPY]` The `_0` suffix hints at a possible
`_1`, `_2`, ... data file; no real database had more than `_0`. `?`

`thumbs_index.db` must also not be confused with **`thumbindex.db`** (the
path table, magic `66 66 46 40`) — completely different files.

## 2. The stores

All in `db3/`. "Slot space" is explained in section 4.

| Store | Files | Logical tag in binary | Longest side | Slot space | Content | Filled |
|---|---|---|---:|---|---|---|
| tiny thumbnails | `thumbs2_index.db`, `thumbs2_0.db` | `m_pinkyThumbs` | **72 px** | image rows | JPEG | eagerly, every image |
| small thumbnails | `thumbs_index.db`, `thumbs_0.db` | `m_thumbs` | **144 px** | image rows | JPEG | eagerly, every image |
| big thumbnails | `bigthumbs_index.db`, `bigthumbs_0.db` | `m_bigThumbs` | **288 px** | image rows (over-allocated) | JPEG | lazily, on demand |
| previews | `previews_index.db`, `previews_0.db` | `m_previewThumbs` | **640 px** | image rows (over-allocated) | JPEG | lazily, on demand |
| album covers | `albums_index.db`, `albums_0.db` | `m_albumThumbs` | about 72–119 px | **`albumdata` rows** | raw BGRA pile (not JPEG) | when album order changes |
| face templates | `facetemplatesV2_index.db`, `facetemplatesV2_*.db` (+ older `facetemplates_*`, generation 1) | – | – | image rows (type-1001 rows only) | 1 044-byte blobs | per detected face |
| profile photos | `profilephotos_0.db` | – | – | – | 4 bytes (magic only) = empty | – |

Member offsets in the binary: `m_thumbs` `+0x2178`, `m_pinkyThumbs` `+0x2224`,
`m_bigThumbs` `+0x22d0`, `m_previewThumbs` `+0x237c`, `m_albumThumbs`
`+0x2428`. `thumbs2` is the **smaller** tier ("pinky", 72 px), not the second
largest: the number in the file name is not the tier order. `V[PPY]`

Pixel sizes were **measured from the JPEG `SOF` markers** of the blobs: the
*longest side* is fixed per tier and the other side follows the aspect ratio
(a 2:3 portrait gives 96×144 in `thumbs` and 192×288 in `bigthumbs`). The
JPEGs are JFIF: the blob starts `FF D8 FF E0 00 10 4A 46 49 46`. `V[PPY]`

Other `CBlockFile` users sit next to these in `db3/` (not thumbnails): the
movie cache `makemoviecache.db`, the similarity database `distims.db`
(`CSimSearch`), and some album-token/geo-view storage. They share the same
class and the debug CSV switch; their payloads are not covered here
(see [`profile-directory.md`](profile-directory.md)). `S[PPY]`

## 3. The index file `<name>_index.db`

### 3.1 Layout

```text
offset  size   field
0       4      magic  CD CC CC 3F        (float32 1.6 = uint32 0x3FCCCCCD, same magic as PMP)
4       4      uint32 0                  (always 0; XKI asserts 4 zero bytes; PPY reads it as the
                                          length of an empty 0th array - same bytes)
8       4      uint32 n                  length of array 1
12      4n     uint32 checksum[n]        array 1 - "info" in XKI, "Checksum" in Picasa's own CSV
..      4      uint32 n                  same n
..      4n     uint32 offset[n]          array 2 - byte offset of the blob in <name>_0.db
..      4      uint32 n                  same n
..      4n     uint32 size[n]            array 3 - blob length; 0 = empty slot
```

* All integers little-endian. Total file size **= 20 + 12·n** bytes (4+4 for
  magic and zero, 3 × 4 for the three counts, 3 × 4·n for the arrays). Example:
  the small tier of a 3 338-file catalogue (`n = 3338`) is 40 076 bytes. `V`
* The three arrays have the same length; array positions are **slots**.
* **The data file `<name>_0.db` starts with the same 4-byte magic**
  `CD CC CC 3F`; the first blob sits at offset 4 (examples: an album cover of
  45 480 bytes at offset 4 gives a 45 484-byte file; 412 face templates of
  1 044 bytes give 430 132 = 4 + 412 × 1 044). A store with no blob is exactly
  4 bytes long (`profilephotos_0.db`, a fresh `facetemplatesV2_0.db`). `V[PPY]`
* `XKI`'s `splitThumbs.cpp` implements exactly this (asserts the magic and the
  four zero bytes, then reads three length-prefixed `uint32` vectors named
  `info`, `offset`, `size`) and writes `%010u.jpg` for every slot with
  non-zero size; `renameThumbs.py` renames those files using a path table
  produced from `thumbindex.db`. `V[XKI,PPY]`
* Picasa's writer (binary: `0x006b7fc0`, class `CBlockFile`, source file
  `.\thumblab\CBlockFile.cpp`) stores a count and then the elements for each
  array; files are opened `"wbS"`. A recovery routine exists
  (`CBlockFile::Restore`, error text `OpenBlock err=%d`), so Picasa itself
  tolerates a damaged store. `V[PPY]`
* A debug CSV with header `Size,Offset,Checksum` (`%d,%d,%d` per slot) is
  written when the registry value `Preferences ▸ Write blockfile CSV` is
  non-zero. Its column order differs from the file order. `V[PPY]`
* An earlier `PPY` reading ("20+12-byte records", "hash-based index",
  "`thumbs_index` is an alias of `thumbindex`") was **retracted** by `PPY`
  itself; the three-array layout above is the verified one.

Worked example, synthetic index with `n = 2` (slot 0 used, slot 1 empty):

```text
CD CC CC 3F  00 00 00 00
02 00 00 00  3C D2 5E 8A  00 00 00 00      checksum[0..1]   (slot 1: 0)
02 00 00 00  00 00 00 00  00 00 00 00      offset  [0..1]
02 00 00 00  E4 0B 00 00  00 00 00 00      size    [0..1]   slot 0 = 3 044 bytes
```

(file size 44 = 20 + 12·2; the data file must be at least 3 044 bytes long).

### 3.2 Size field and validity

* The **size** is a 24-bit quantity: use `size[i] & 0xFFFFFF` (maximum
  16 777 215); the upper 8 bits were 0 in more than 302 000 measured entries.
  `XKI`'s tool does not mask it. `V[PPY]`
* A slot is **used** when `size > 0`. It is **not** the same as `checksum ≠ 0`:
  nine album-cover slots had a size but a zero checksum. `V[PPY]`
* In all 28 measured stores the largest `offset + size` equals the length of
  the `_0.db` file exactly; blob ranges never overlap each other; gaps are
  free space left by replaced blobs. `V[PPY]`
* **Stale slots exist.** A slot can still carry `size > 0` while its byte range
  has since been overwritten by another blob. In one small catalogue 216 of
  1 030 used `previews` slots and 217 of 1 221 used `bigthumbs` slots were not
  valid JPEGs: 185 of them lay beyond the catalogue's last row and about 31
  pointed at a range near the start of the file that had been reused. In the
  large catalogue and in the `thumbs`/`thumbs2` stores of both, 0 slots were
  bad. A reader must check that `i < n` **and** that the blob starts with
  `FF D8` and ends with `FF D9`; this filter discarded no valid thumbnail.
  `V[PPY]`
* The arrays only **grow**: a store never shrinks, and deleted files leave
  their (possibly stale) slot behind. `V[PPY]`

## 4. Slot ↔ catalogue row mapping

**Slot `i` of the image stores = entry `i` of `thumbindex.db` = row `i` of every
`imagedata_*.pmp` column.** There is no hash lookup. `V[PPY]` Evidence, from
three independent measurements:

1. Occupied slots of `facetemplatesV2_index.db` (412) are, as a set, exactly the
   412 `thumbindex` entries of type 1001 (face rows).
2. **Empty slots are the folders**: all 134 empty slots of one catalogue and all
   7 301 of another are folder rows of `thumbindex.db`, and no non-folder row is
   empty (16 and 368 folders did receive a folder thumbnail).
3. Counts agree: `thumbs_index` `n` = 3 338 = `thumbindex` entries = the longest
   `imagedata` column. Geometry check: on 1 440 of 1 440 unedited photos the
   thumbnail's aspect ratio equals the `width`/`height` columns (the 240
   exceptions of a naive comparison were all face rows, whose crop has its own
   aspect ratio).

Catalogue examples (`n` of each index; same install in a row):

| Catalogue | `thumbindex` entries | `thumbs` | `thumbs2` | `bigthumbs` | `previews` | `albums` | `albumdata` rows |
|---|---:|---:|---:|---:|---:|---:|---:|
| A (large) | 140 758 | 140 755 | 140 755 | 273 921 | 273 921 | 2 371 | 2 371 |
| B (small, faces) | 3 338 | 3 338 | 3 338 | 6 169 | 5 971 | 144 | 144 |
| C (small copy) | 2 903 | 2 903 | 2 903 | 6 169 | 5 971 | 125 | 125 |

Consequences:

* `thumbs`/`thumbs2` may be a few slots **shorter** than the path table (140 755
  vs 140 758): **check `i < n`**.
* Face rows (type 1001) occupy slots in the image stores as well; their
  `thumbs` blob is the face crop, so its aspect ratio is not that of a photo.
  `S[PPY]`
* `bigthumbs`/`previews` are **over-allocated** (larger `n` than the number of
  catalogue entries) but share the same id space.
* `albums_index.db` is indexed by the **`albumdata` row**, not the image row.
  `V[PPY]`
* Row identity is **tombstone-stable**: deleted files keep their row and slot
  (`P3M`: not reused). Whether free rows are recycled is not shown (see
  [`pmp-tables.md`](pmp-tables.md) §3.1).

## 5. The checksum array ("key")

The first array is an **invalidation stamp**, not a content hash: it tells
Picasa whether the thumbnail is still fresh for the file as currently
recorded in the catalogue. It does **not** index the blob and is not needed to
read the cache; it is only needed to *write* entries Picasa will accept as
fresh. `V[PPY]` (formula decoded from the binary and matched against real data)

### 5.1 Mode 1 (files with a parent folder)

```text
path   = name(parent(i)) + name(i)                 # full path, parent name ends in "\"
h      = 0x12345678
for each byte c of UTF-8(path):                    # bytes, not UTF-16 code units
    if 'A' <= c <= 'Z': c += 0x20                  # ASCII lower-casing only
    if c >= 0x80:       c -= 256                   # SIGNED byte (movsx)
    h ^= ((h << 5) + c + (h >> 2))                 # 32-bit arithmetic
checksum = (h mod 1 000 231)
           ^ rol32(time_lo, 13) ^ rol32(time_hi, 17)
           ^ rol32(file_size, 18)
```

* `time` is the **second** FILETIME (`modified`) of the `thumbindex.db` entry
  (the file's last-write time, the one the scanner updates); the first
  FILETIME (`created`) gives 0 of 2 776 matches (see
  [`thumbindex-db.md`](thumbindex-db.md) §4). `file_size` is the entry's
  `size` field. `V[PPY]`
* **Worked example** (synthetic, computed from the formula, not compared with a
  real Picasa cache): path `C:\Photos\Trip\IMG_0001.JPG`, last-write FILETIME
  `0x01D9B8E05A3C7F10` (`time_lo = 0x5A3C7F10`, `time_hi = 0x01D9B8E0`), size
  `2 457 600`. `JS_hash = 1 932 072 139`, `mod 1 000 231 = 626 078`;
  checksum `= 0xFE2B85FC` (4 264 265 212). `OBS`
* The signed-byte rule matters for non-ASCII paths: without it only 36.5 %
  of the 133 089 file entries of the large catalogue matched exactly
  (48 605); with it 100 % on two small catalogues (2 776 and 2 354) and
  96.96 % (129 047) on the large one. The remaining 4 042 (3.04 %) matched in
  their time/size terms but not in the path hash: the files had been
  **moved** since the thumbnail was cached (98.4 % of them were matched
  against another existing folder as the old parent). A stale checksum with
  matching time and size therefore means "file moved". `V[PPY]`
* The stamp is identical in `thumbs` and `thumbs2` (3 338 of 3 338 slots; they
  share the slot space and are filled together) although their JPEGs differ,
  so it derives from the **source file**, not from the blob. The face-crop
  slots of a photo carry the same stamp as the photo (slots 111–113 and slot 20
  in one catalogue). `V[PPY]`
* The formula above was matched against the **`thumbs`** index. In the large
  catalogue the `previews` and `bigthumbs` stamps are identical to each other
  on all 14 531 used slots but never equal to the `thumbs` stamp (0 of 14 531),
  so those two stores use a different stamp variant that was **not decoded**
  (candidate: mode 2 below). `V[PPY]` for the measurement, `?` for the cause.
* Disproved readings: not a content hash (the same stamp over differing blobs
  in 217 of 217 groups; identical blobs with different stamps in 310 cases) and
  not a hash-table key (`stamp mod n == slot` held for 0 of 3 204 slots). `V[PPY]`
* A second hash routine in the binary (`0x006b9870`) tries all 25 whole-hour
  time-zone offsets from −12 h to +12 h. It is **not** the thumbnail
  checksum: its only caller belongs to the retired Picasa Web Albums sync and
  the `imagedata_onlinechecksum` column (see
  [`pmp-tables.md`](pmp-tables.md)). `PPY` §8.8. `V[PPY]`

### 5.2 Mode 2 (folders, free slots, entries without a parent)

```text
q        = (FILETIME + 5 000 000) / 10 000 000     # whole seconds, rounded
checksum = rol32(q_lo, 13) ^ rol32(q_hi, 17)       # no path, no size
```

Mode 2 is used when the caller passes 0, or the type is 0, or there is no
parent. It was **not** observed to explain any of the mismatches of mode 1
(0 of 615 and 0 of 4 042). `V[PPY]`

## 6. Tiers, fall-back and cost

### 6.1 Fall-back order (from the binary's request paths)

```text
small request (0x00425f60):  thumbs (144)  ->  [one unidentified step]  ->  thumbs2 (72)   ; falls DOWN (enlarges)
large request (0x00425df0):  bigthumbs (288) -> previews (640)          -> decode source ; falls UP (shrinks)
```

Which of the two small tiers is requested is a **boolean argument**
(`0x004290e0`, third parameter), not the requested pixel size; which UI
control sets it (perhaps the `largethumbs`/`smallthumbs` button pair of the
main window) was not verified. `V[PPY]` for the chains, `?` for the switch.
Only eight functions in the whole binary touch the four store members.

### 6.2 Retention: two policies, not four

| Policy | Stores | Behaviour |
|---|---|---|
| Eager | `thumbs2`, `thumbs` | one slot per image, 94.8 % of slots used in the large catalogue (133 454 of 140 755), 96.0 % in a small one |
| Lazy | `bigthumbs`, `previews` | filled on demand, 5.3 % used in the large catalogue (14 531 of 273 921), 19.8 % / 17.3 % in a small one |

Measured sizes (large catalogue; bytes per used entry; the median is close to
the mean for the small tiers):

| Store | Total | Bytes/entry (mean) | Median | Max |
|---|---:|---:|---:|---:|
| `thumbs2` (72) | 279 MB | 1 971 | 1 989 | 4 485 |
| `thumbs` (144) | 806 MB | 5 619 | 5 613 | 15 360 |
| `bigthumbs` (288) | 208 MB | 13 992 | 13 387 | 37 487 |
| `previews` (640) | 711 MB | 47 434 | 42 968 | 170 340 |

Small catalogue: previews 42.2 MB, thumbs 15.1 MB, bigthumbs 12.7 MB,
thumbs2 5.4 MB; mean bytes per entry 1 536 / 4 245 / 10 149 / 39 598 (tiny,
small, big, preview). Dead space (gaps from replaced blobs) was 2.6–7.0 % of
the data files. A fully filled large catalogue would need about 6.3 GB of
previews and 1.9 GB of big thumbnails (extrapolation for 133 454 images). `V[PPY]`,
the last sentence `I`.

Settings that affect the stores (registry `Preferences`): `Always Compact`,
`compactpercentage` (compaction), `AsynchronousPersist`, `ForceThumbUpdate`;
see [`profile-directory.md`](profile-directory.md). `S[PPY]`

## 7. What pixels are stored

* The blobs hold the **rendered, edited** image (crop, filters, rotation):
  among rows with a `crop64`, 42 thumbnails had the aspect ratio of the
  cropped result, 26 had the original ratio, and none had a different one.
  The 26 were explained as duplicate files (same name in two folders) whose
  cache entry was rebuilt for only one copy. `V[PPY]`
* Hence the cache is **not a source of truth**: a blob can be older than the
  current edit chain (`filters=`), and an original must come from the file
  (or `.picasaoriginals/`, see
  [`non-destructive-editing.md`](non-destructive-editing.md)). `V[PPY]`
* Face templates are a different kind of blob (section 8).

## 8. Album covers (`albums_*`) and face templates (`facetemplatesV2_*`)

### 8.1 `albums_0.db` blobs

Not JPEG. Each blob is a raw bitmap:

```text
uint32 width, uint32 height, then width*height*4 bytes BGRA
size == 8 + width*height*4         (37 of 37 live entries in one catalogue, 41 of 41 in another)
```

Longest side 72–119 px (example: 98×116 = 45 480 bytes). The bitmap is a
"photo pile" cover composed of the first up to four items of the album, shown
only when the preference `Preferences\ShowAlbumThumbnails2` is on (default 0).
`PPY` measured the construction as follows (`S`; not reproduced pixel-exact by
this repository):

* random generator: seed `= slot ^ 0x133475`, MSVCRT `rand`
  (`seed = seed*0x343FD + 0x269EC3`, `(seed >> 16) & 0x7FFF`);
* each photo rotated by a random angle of at most ±0.1 rad; the bottom photo
  is unrotated; offsets `tx = 4·i·ux`, `ty = −i·(4·r3 + 1)`;
* a drop shadow of radius 5.0 and opacity 0.6; the pile is centred at (72, 72).

The cover is validated against the album (stored checksum vs a fresh stamp,
`0x00423300`) and rebuilt (`0x00423500`) when the order of the album's first
four items changes. `S[PPY]`

### 8.2 `facetemplatesV2_*` blobs

One blob per face row (thumbindex type 1001); each blob is exactly **1 044
bytes** and the checksum array holds a constant `1`. The older generation
`facetemplates_*` (V1) coexists with V2 on some installs; the PMP columns
`personalbumrecs`/`personalbumrecvalues` (generation 1) and `…2` (V2) refer to
the two generations. Layout of the template itself: unknown. `V[PPY]` for sizes,
`?` for the content. See [`pmp-tables.md`](pmp-tables.md) §4 and
[`../features/faces-and-people.md`](../features/faces-and-people.md).

## 9. Recipe: extract the thumbnail of a file

Given the path of an image and the catalogue folder `db3/`:

```text
1. Parse thumbindex.db (thumbindex-db.md); build the list of entries.
   Find row i with  name(parent(i)) + name(i)  == path          (case-insensitive)
   (rows of type 1/5/25/1001 and rows with valid == 0 carry a full path in `name`).
2. Choose the store (tier): thumbs2 = 72 px, thumbs = 144, bigthumbs = 288, previews = 640.
   Use the fall-back order of section 6.1 if the slot is empty.
3. Read <store>_index.db:
       magic = bytes[0:4]  must be CD CC CC 3F ;  bytes[4:8] must be 0
       n1, checksum[] ; n2, offset[] ; n3, size[]   (n1 == n2 == n3)
4. if i >= n:  slot absent - fall back.
   sz  = size[i] & 0xFFFFFF
   if sz == 0:   slot empty - fall back.
5. Open <store>_0.db, seek to offset[i], read sz bytes.
6. Verify blob[0:2] == FF D8 and blob[-2:] == FF D9; otherwise the slot is stale - fall back.
7. The blob is a JFIF JPEG of the *edited* image; its longest side equals the tier size.
```

Optional freshness test: recompute the checksum of section 5.1 from the
`thumbindex.db` entry and compare it with `checksum[i]`; a mismatch (with
unchanged time/size) means the file moved, otherwise the file changed after
caching.

Mass extraction (`XKI`): `splitThumbs <index> <data> <outdir>` writes
`%010u.jpg` per slot; map slot numbers to paths with a table from
`thumbindex.db` (`renameThumbs.py`). Note that this tool does not mask the
size field and does not validate the JPEG.

## 10. `thumbindex.db` reminder (five lines)

The row index comes from `thumbindex.db` ([`thumbindex-db.md`](thumbindex-db.md)):
magic `66 66 46 40`; `uint32` entry count; then per entry a NUL-terminated
UTF-8 name, two `uint64` FILETIMEs (first = `created`, which `PPY` saw behave
like a frozen metadata date; second = `modified`, the last-write time the
scanner updates), `uint32` size, `uint32` type, a `dirty` byte, a `valid` byte
and a `uint32` parent (`0xFFFFFFFF` for folders and free slots). Folders and
types 1/5/25/1001 store a full path in `name`; other files store a bare name
that is appended to the parent's name. Entries are never removed; free slots
have type 0.

## Open questions

1. Which UI control selects the 72 px versus the 144 px small tier, and what is
   the "unidentified intermediate step" of the small-tier fall-back? `?`
2. Whether the checksum of the `thumbs*` stores is rechecked on every access
   or only when the scanner sees a changed file; whether Picasa tolerates a
   time-zone shift here as it does for `onlinechecksum`. `?`
3. Whether the album-cover stamp (`0x006c9d60`) covers every input the cover
   depends on; the exact photo-pile algorithm is described by `PPY` only. `?`
4. Whether data files `<name>_1.db`, `_2.db` ever exist (size limit of 16 MB
   per blob suggests the 24-bit field, but the data file itself can exceed
   16 MB: the measured previews file was 711 MB). `?`
5. The content of the 1 044-byte face-template blobs. `?`
6. Do other `CBlockFile` users (`makemoviecache.db`, `distims.db`) follow
   exactly the same index layout? (Same class, so presumably yes.) `I`
7. Behaviour when the catalogue is shrunk or compacted on exit (`Always
   Compact`, `compactpercentage`): not measured beyond "arrays only grow". `?`
8. The stamp variant used by `previews` and `bigthumbs` (section 5.1). `?`
