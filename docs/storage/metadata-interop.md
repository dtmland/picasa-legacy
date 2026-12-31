# Metadata inside image files (EXIF, IPTC, XMP)

What Picasa 3 **reads from** and **writes into** the image files themselves,
as opposed to its own stores (`.picasa.ini`, the db3 catalogue,
`starlist.txt`): which EXIF/IPTC/XMP fields it understands, which of its own
concepts are mirrored into a file and when, what the JPEG saver does to the
metadata of a re-encoded file, how date taken, orientation, colour profiles,
RAW and video are handled, and a how-to (with pitfalls) for a tool that
migrates a Picasa library by combining the ini data with embedded metadata.

Status: Draft
Applies to: Picasa 3.x (3.9.141 unless stated) / Windows unless stated
Sources: [PPY:picasa-metaadat-tulajdonsagok.md] (dictionary, XMP chain,
saver measurements), [PPY:picasa-menu-parancsok-viselkedes.md] (Adjust Date),
[PPY:paritas-ellenorzes-archiv-1.md] (caption setter #7024, live runs),
[PPY:pmp-database.md] (thumbindex dates, video), [PPY:picasa-email-kuldes.md],
[PPY:picasa-megjelenitesi-modok.md], [PPY:picasa-ini-format.md], [P3M],
[MSV] (`metaSave` README sample), [JFR], [FBU], [OVW]

Related pages: [`../features/tags-captions-and-stars.md`](../features/tags-captions-and-stars.md)
(caption/keyword/date editing flows), [`../features/faces-and-people.md`](../features/faces-and-people.md)
(face regions, `PersistFaceToFile`), [`../features/places-and-geotagging.md`](../features/places-and-geotagging.md)
(GPS), [`picasa-ini.md`](picasa-ini.md), [`thumbindex-db.md`](thumbindex-db.md),
[`non-destructive-editing.md`](non-destructive-editing.md) (Save / Save a Copy),
[`../overview/supported-file-types.md`](../overview/supported-file-types.md),
[`../features/export-and-sharing.md`](../features/export-and-sharing.md),
[`../00-conventions-and-sources.md`](../00-conventions-and-sources.md).

Confidence tags: **V** verified (measurement, or two independent readings of
the binary), **S** single source, **I** inferred, **?** unknown or disputed.
`[PPY]` = the Hungarian research specs (binary analysis of Picasa3.exe plus
measurements); only original Picasa behaviour is described.

---

## 1. Summary

* Picasa's **own stores are authoritative**: ini + db3 + `starlist.txt` hold
  stars, crops, filters, rotation, faces, geotags and (for most files) captions
  and keywords. The image file is mostly an *input* (read at scan time) and is
  written to only on a few well-defined paths. V
* **Paths that write into a file**:
  1. *the caption setter* – writes IPTC 2:120 into the **original JPEG** (or a
     `.thm` side file) when the picture is a JPEG-type file;
  2. *Tools ▸ Adjust Date and Time* – rewrites EXIF `DateTimeOriginal` of the
     **original JPEG** in place;
  3. *the JPEG saver* – Save, Save a Copy, export, e-mail, web upload: writes a
     **new or replaced** JPEG with rebuilt EXIF/IPTC/XMP blocks;
  4. *the face writer* – XMP face regions when "Store name tags in photo" is on,
     inside path 3 or via an experimental command. V (1, 2, 3), S (4 trigger)
* A **Tags-panel keyword on a JPEG** probably goes to IPTC 2:25 inside the
  original as well (the only live measurement shows no `keywords=` line in the
  ini); the writer is not traced. S
* **Never written into any image file**: star, crop, filters, text overlay,
  rotation/flip (`rotate=`, `flipped=`), hide flag, album membership. V
* **No source mentions an XMP sidecar (`.xmp`) written by Picasa** (only
  third-party tools such as `picasa2xmp` create them); RAW files are never
  rewritten. A `.thm` side file is the only sidecar that is *written* (IPTC
  caption) and only if it already exists. S
* The JPEG saver **drops EXIF/XMP orientation and the ICC profile**, replaces
  the EXIF `DateTime` with the save time, and never mirrors EXIF into XMP. V
* No XMP `lr:` namespace is known to Picasa; Lightroom hierarchical keywords are
  not interpreted. V (binary byte-scan)

---

## 2. What Picasa reads

### 2.1 The property dictionary

All embedded metadata is read into one dictionary object, **`BinaryMetadata`**
(an integer-keyed hash). The key is **not** a standard tag number but an
internal property number:

* **key = the table `id` + 1** (`0` = "no property"); proven at four independent
  call sites (e.g. keys `0x8c/0x8d/0x8e` = GPSLatitudeRef/GPSLatitude/
  GPSLongitudeRef, `0xa/0xb` = Make/Model). V
* The key space is defined by two static tables in `Picasa3.exe`:

  | Table | Entries | Record | Content |
  |---|---:|---|---|
  | EXIF/TIFF descriptor table (`0x00c782f0`) | 176 | 28 bytes | IFD (IFD0, Exif, GPS, Interop, IFD1), tag number, type, count, key |
  | IPTC descriptor table (`0x00c77c24`) | 55 | 20 bytes | dataset number (record 2), min/max length, repeatable flag |

* The dictionary is filled from the image by the metadata module (`0x00a34f20`
  and `0x00a357a0`, JPEG reader `ytJPGInfo`), then queried through four typed
  getters (`GetString` `0x009f05c0` and three siblings; 143 call sites). V
* The standard tag/dataset *names* in the tables come from the public
  standards, not from the binary; the binary provides only the numbers. V

### 2.2 Selected keys with a known consumer

| Key | Field | Consumer | Conf |
|---|---|---|---|
| `0x37` (55) | EXIF `0x9003` DateTimeOriginal | image scanner `0x00427844` → first FILETIME of the thumbindex record (the "Date" of the library); web upload | V |
| `0x68` (104) | EXIF `0xa420` ImageUniqueID (ASCII 33) | scanner (two sites), web upload | V (reads); the purpose is not traced `?` |
| `0xe4` (228) | IPTC 2:120 Caption/Abstract (1–2000 bytes, repeatable) | scanner `0x00426ddd`; caption setter | V |
| `0xca` (202) | IPTC 2:25 Keywords (1–64 bytes each, repeatable) | JPEG saver; Properties panel *Keywords* row | V |
| `0xa`, `0xb` | EXIF Make, Model | web upload | V |
| `0x1c` | EXIF `0x0132` DateTime | JPEG saver (= save time); file-time restore after an in-place write | V |
| `0x1d` | EXIF `0x013b` Artist | JPEG saver (`Picasa` if absent) | V |
| `0x0d` | EXIF `0x0112` Orientation | JPEG saver (removed) | V |
| `0x2c` | ICC profile | JPEG saver, colour management | V |
| `0x4d`, `0x4e` | EXIF PixelX/YDimension (SOF size also lands here) | JPEG saver | V |
| `0xad`, `0xae` | Interop IFD `0x1001/0x1002` (size) | JPEG saver | V |
| `0x8b`–`0xa9` | GPS IFD tags | geotag label, JPEG saver | V ([`places-and-geotagging.md`](../features/places-and-geotagging.md)) |
| `0x131` | face regions (`RegionInfo`) | face writer `0x00485bd0` | V |
| `0xff` (255) | lens (from MakerNote, or XMP `aux:Lens` – the XMP value is loaded **first**) | Properties panel | S |

The Properties panel is **not** fed from the XMP schema register; it formats
the dictionary keys listed in the shipped `properties.xml` chain (details and
row order: [`../features/tags-captions-and-stars.md`](../features/tags-captions-and-stars.md) §7). V

### 2.3 IPTC (IIM record 2) datasets

All 55 datasets are in the table; with IIM length limits (min/max) and a
"repeatable" flag. The ones that matter:

| Dataset | Name | Key | Limits | Use in Picasa |
|---|---|---:|---|---|
| 2:120 | Caption/Abstract | `0xe4` | 1–2000 B, repeatable | **the Picasa caption** (read at scan, written by the caption setter and saver) |
| 2:25 | Keywords | `0xca` | 1–64 B each, repeatable | **the Picasa keywords** |
| 2:55 | Date Created | `0xd6` | 8 B | read into its own key; no known consumer `?` |
| 2:60, 2:62 | Time Created, Digital Creation Date | `0x38` | 11 / 8 B | share one key (see §2.4) |
| 2:63, 2:65 | Digital Creation Time, Originating Program | `0x39` | 11 / 1–32 B | share one key |
| 2:85, 2:118 | By-line Title, Contact | `0x1e`, `0x29` | 1–32 / 1–128 B | share keys with EXIF `HostComputer` / IPTC-NAA |

The limits are the IIM standard values; whether Picasa truncates a longer
caption or keyword on write is not known. `?`

### 2.4 Several sources, one key

Six IPTC rows (2:60, 2:62, 2:63, 2:65, 2:85, 2:118) carry a key that another
descriptor already uses, i.e. **the same internal property can be filled from
two different sources** (EXIF or IPTC). The spec explains why an image with IPTC
but no EXIF can still have a "date taken" in Picasa. Which source overwrites
which was **not measured**. S

⚠️ Source inconsistency: the spec's prose pairs IPTC 2:60/2:62 with EXIF
`DateTimeOriginal` and 2:63/2:65 with `DateTimeDigitized`, but its own EXIF
table lists key `0x38` = `0x9004` DateTimeDigitized and key `0x39` = `0x9101`.
By the table, 2:60/2:62 collide with **DateTimeDigitized**. The only measured
date-taken consumer reads key `0x37` (DateTimeOriginal), so the practical effect
is unresolved. ?

### 2.5 XMP reading and the namespace register

* The XMP engine is **Adobe XMP Core 5.1.2** (`ytXMPReader` / `ytXMPWriter`
  classes). It registers the **49 SDK namespaces** (`xml rdf dc xmp pdf
  photoshop album exif aux tiff png jpeg jp2k crs asf wav … xmpMM xmpDM … stRef
  stVer … Iptc4xmpCore … x iX`) plus **four of its own**: `MP`
  (`http://ns.microsoft.com/photo/1.2/`), `Iptc4xmpExt`
  (`http://iptc.org/std/Iptc4xmpExt/2008-02-29/`), `stArea`
  (`http://ns.adobe.com/xmp/sType/Area#`), `mwg-rs`
  (`http://www.metadataworkinggroup.com/schemas/regions/`). V
* Registering a namespace proves nothing about what is *written*: the whole SDK
  catalogue is registered at start-up. V
* **`lr:`** (`http://ns.adobe.com/lightroom/1.0/`) – zero occurrences in the
  10 MB executable ⇒ `lr:hierarchicalSubject` is **not** interpreted. V
* XMP **read** use that is evidenced: face regions (`mwg-rs` first, `MP` second;
  see [`../features/faces-and-people.md`](../features/faces-and-people.md) §9.3),
  `Iptc4xmpExt:PersonInImage` (UI label "Person Shown"), `aux:Lens`, and the
  Properties-panel rows. S
* Whether XMP `dc:description` / `dc:subject` are read **into** the Picasa
  caption/keywords is **not established** (the caption reader consults IPTC key
  `0xe4`). ?

---

## 3. What Picasa writes into image files

### 3.1 The write paths

| # | Trigger | Writer | Target | What changes | Conf |
|---|---|---|---|---|---|
| 1 | Edit a caption (viewer strip) on a JPEG-type file (type code 2) or a picture with a `.thm` side file | caption setter `0x00437cf0` → `0x009ed330` → `0x009eb290` | the **original** (temp file + replace) or the `.thm` | IPTC 2:120 set, or removed for an empty caption | V |
| 2 | Tools ▸ Adjust Date and Time on a JPEG | `AdjustTimeThread` workers `0x00490580` / `0x00490c10` → `0x009ed330` | the **original** (temp file + replace) | EXIF `DateTimeOriginal` (key `0x37`) | V |
| 3 | Save, Save a Copy, Export, e-mail/CD/web upload | JPEG renderer `0x0045cfa0` (`CThumbDB` vtable `+0x94`) → `0x009ed6e0` | the output file (`.tmp` then moved over the target) | EXIF/IPTC/XMP rebuilt (§3.3–3.5) | V |
| 4 | Face regions: option *Store name tags in photo* (`PersistFaceToFile`) during path 3, or *Tools ▸ Experimental ▸ Write faces to XMP…* | `0x00485bd0` | XMP packet of the output / selection | `mwg-rs`, `MP` regions | V (path 3), S (command) |
| 5 | Add a keyword to a JPEG in the Tags panel | not traced | probably the original's IPTC 2:25 | `keywords=` absent from the ini in the only live run | S |

Common to 1 and 2: the same low-level writer (`0x009ed330` → `0x009eb290`)
saves the file's creation/access/write times before the replacement and
**restores them** afterwards (for Adjust Date all three are restored: the EXIF
`DateTime` property is not in the property set), so a clean run leaves the
mtime unchanged. The restore is **not error-checked** (the `SetFileTime` result
is ignored), and the **file content hash does change.** V (Adjust Date), I
(caption path: same writer)

Failures are silent: if the file write fails the caption falls back to the ini
(`caption=`); for Adjust Date it falls back to `SetFileTime` (§5). V

### 3.2 Which files are written in place

* **Caption setter** (conditions, all V): the file branch is taken only if (a) the
  picture has a `.thm` side file **or** its record type code (`+0x18`) is `2`
  (JPEG in every observation), **and** (b) the file is not read-only
  (`0x00992d50`), **and** (c) the file is not inside an `iPhoto Library` /
  `Photos Library` (`Masters`/`Originals`). Otherwise the caption goes to the ini
  `caption=` key. Details: [`../features/tags-captions-and-stars.md`](../features/tags-captions-and-stars.md) §3.2.
* **Adjust Date** writes EXIF only for type-2 files and only if the EXIF write
  returns success; otherwise (PNG, other images, videos, EXIF failure) only the
  file **creation** time is set (§5). V
* **RAW, PNG, GIF, BMP, TIFF, video**: no in-place metadata write is known
  (caption → ini). S

### 3.3 The JPEG saver – measured output

Measured on 204 exports from 202 metadata-less synthetic sources and 2 camera
sources (one with Lightroom XMP), plus 186 source/export pairs (EXIF parsed
with an independent reader). The first column is the field in the output.

| Field | Result | Conf |
|---|---|---|
| EXIF `DateTime` (`0x0132`) | **save time**, overwriting the source value | V |
| EXIF `Software` (`0x0131`) | source value kept; if absent: `Picasa` | V |
| EXIF `Artist` (`0x013b`) | source value kept; if absent: `Picasa` | V |
| EXIF `ExifVersion` (`0x9000`) | source value kept; if absent: `0220` | V |
| EXIF `DateTimeOriginal` (`0x9003`) | source value kept; if absent: the **source file's mtime** (3229: exact match) | V |
| EXIF `PixelXDimension`/`PixelYDimension` | **output size** (204/204); added if absent | V |
| Interop IFD `0x1001/0x1002` | the **source** size (SOF size when the EXIF has none); `InteropVersion` `0100` if absent, `InteropIndex` not written | V |
| EXIF `ImageUniqueID` (`0xa420`) | 32 hex digits = hex16(`originfast`) ‖ hex16(`originslow`) – bit-exact in 186/186; **not** a file or pixel MD5; identical for all exports of one source | V |
| EXIF `Orientation` (`0x0112`) | **removed** if present (binary; no export with orientation was measured) | V (binary) / ? (runtime) |
| ICC profile (APP2) | **removed**: 0/204 outputs have one; converted to sRGB first only in the rare case of §7 | V |
| Other camera EXIF (38 fields in the camera sample: exposure, F-number, ISO, focal length, …) | **kept untouched** | V |
| Thumbnail (IFD1) | present only if **both output sides > 300 px** (long side 160 px, JPEG q85, 2×2-averaged then Lanczos); otherwise the IFD1 is emptied | V |
| APP13 (`Photoshop 3.0`) | **always** present (78 bytes in 204/204) | V |
| IPTC 2:120 Caption | **always** set from the Picasa caption (replaces the file's) | S |
| IPTC 2:25 Keywords | **union** of the source's and Picasa's keywords | S |
| GPS IFD | Picasa geotag written when it differs from the source's; `GPSVersionID` = `2,2,0,0` and `GPSAltitudeRef` = 0 filled if absent; an IFD with only its version tag is removed | S |
| Face regions | only with `PersistFaceToFile` (§4) | V |

Behaviour not measured: the output for a **non-JPEG source** (the saver reads
all source metadata into the property set when the source is not a type-2 file
or a `.thm`-paired video), an EXIF-vs-SOF size conflict (no such pair exists in
the corpus), an empty Picasa caption, and big-endian (`MM`) EXIF sources (a code
twin with a 99.1 % instruction match exists; all measured sources were `II`). ?

### 3.4 EXIF post-processing rule: fill what is missing, never overwrite

After the descriptor loop a post-processor adds or removes whole structures.
All writes are guarded by an existence check, so it **never overwrites an
existing value**. V

| IFD | Rule |
|---|---|
| IFD0 `Software` | write `Picasa` if absent |
| GPS | `GPSVersionID` 2,2,0,0 if absent; if `GPSVersionID` is the only tag, delete the **whole** GPS IFD and the IFD0 `0x8825` pointer; `GPSAltitudeRef` 0 if absent |
| Interop | `InteropVersion` `0100` if absent; delete the IFD if it holds only that tag |
| Exif | `ExifVersion` `0220` if absent; delete the IFD if it holds only that tag |
| IFD1 (when non-empty) | `Compression` 6, `XResolution` 72/1, `YResolution` 72/1, `ResolutionUnit` 2 if absent |

The pointers `0x8769`, `0x8825`, `0xa005` are only removed, never created.
IFD0 resolution tags are not touched. V

### 3.5 XMP written by the saver

* The existing XMP packet is **read, edited and re-serialised** by the SDK (a
  7,700-byte packet became 4,619 bytes). The XMP block is touched only when a
  gate on the property set is true; otherwise the writer returns
  `0xF4240` ("XMP unchanged"). V
* **Always added:** `xmp:ModifyDate` = save time. V
* **Preserved:** `aux:`, `crs:`, `photoshop:`, `xmpMM:` (and other namespaces)
  of the source. V
* **`exif:` namespace is emptied**: 69 of the 71 known `exif:` properties are
  *deleted* from the packet; only `exif:DateTimeOriginal` and
  `exif:DateTimeDigitized` can be written. Result: the 38 camera EXIF fields of
  the test file did **not** appear in the XMP; Picasa does **not mirror EXIF
  into XMP**. V
* **Metadata-less sources only:** `dc:creator` = `Picasa`, `exif:DateTimeOriginal`
  = the file's time. A camera source with `Artist` and `DateTimeOriginal` gets
  neither. V
* The 44 exports of two sets contained **only** the namespaces `xmp`, `exif`,
  `dc` – no `Iptc4xmpExt`, `PersonInImage`, `mwg-rs`, `MP`, `lightroom`. The
  sources had no **named faces**; with faces `mwg-rs`/`MP` are written (§4). V
* `tiff:Orientation` is **deleted** like the EXIF tag. V (binary)
* Whether the caption is written as `dc:description` and keywords as `dc:subject`
  by the 3.9 saver is **not shown** by these measurements (the saver's property
  list has no `dc:` entry); the `metaSave` README sample (§3.7) contains
  `Xmp.dc.description` next to the IPTC caption, so some build or path does
  write it. ?
* "Picasa-written" tell-tales: EXIF `Software` = `Picasa` (only when absent
  before), `Artist` = `Picasa`, `ImageUniqueID` (always present), APP13 of 78
  bytes, `xmp:ModifyDate`. They identify an export of a source that had no
  `Software`/`Artist`, but cannot prove Picasa touched a file that had its own. I

### 3.6 What the saver does not carry over

| Item | Fate | Conf |
|---|---|---|
| Orientation (EXIF and XMP), ICC | removed (§6, §7) | V |
| Source EXIF `DateTime` | replaced by the save time | V |
| MakerNote, extended-XMP segments, unknown APP1 segments | not analysed | ? |
| Picasa's own data (star, crop, filters, rotation, text overlay, hidden flag, albums, face data in db3) | never written into the output | V |
| ini section of the *copy* | none; "Save a copy" creates no ini section | V |

### 3.7 A Picasa-touched JPEG seen through exiv2 (`metaSave` sample)

The `metaSave` README ([MSV], built on [P3M]) prints one sample output file that
puts the db3, ini and embedded layers of a single image side by side (the README
elides other lines with `...`; the image and its values are the README's
example). The embedded part reads:

```
Exif.Image.Software:Picasa
Exif.Image.ExifTag:46
Exif.Photo.ExifVersion:2.20
Exif.Photo.DateTimeOriginal:1978:12:25 07:58:04
Iptc.Application2.DateCreated:1978-12-25
Iptc.Application2.TimeCreated:07:58:04+00:00
Iptc.Application2.Caption:Christmas 1978
Xmp.exif.DateTimeOriginal:1978-12-25T07:58:04+00:00
Xmp.dc.description:Christmas 1978
```

The same file's db3 layer shows `pmp.caption:Christmas 1978`, and its ini layer
shows `faces=`, `sfaces=`, `backuphash=` and `filters=` lines. The caption is
therefore present in the db3, in IPTC and in XMP. The sample does not show
whether an ini `caption=` also exists (lines are elided). The IPTC
`DateCreated`/`TimeCreated` and `dc:description` are not produced by the 3.9
saver measurements in §3.3/§3.5, so which Picasa version or path wrote them is
unknown. S

---

## 4. Face regions and the "Store name tags in photo" option

* Option text: **Options ▸ Name Tags ▸ "Store name tags in photo"**
  (registry value `Preferences\PersistFaceToFile`; default on). With it on, the
  saver (path 3) puts the faces into the XMP. S
* The packet content (`mwg-rs:Regions` with `stDim`/`stArea`, plus
  `MP:RegionInfo`) and what Picasa reads back are described in
  [`../features/faces-and-people.md`](../features/faces-and-people.md) §9.
  The named face is **not** written to `Iptc4xmpExt:PersonInImage` (binary
  analysis). V
* An original that is **only** named in the UI is not touched: names live in
  the ini (`faces=`) and db3. I
* Messages `Face tag write failed for: %s` and `… for read only file: %s` show
  that the face write can fail per file. S

---

## 5. Date taken and file times

**The date Picasa displays, sorts and builds the timeline from** is the first
FILETIME of the file's `thumbindex.db` record (record field `+4`;
[`thumbindex-db.md`](thumbindex-db.md)):

| Step | Rule | Conf |
|---|---|---|
| 1 | At the first scan the image reader looks up **only** key `0x37` = EXIF `DateTimeOriginal`. A parsable value is stored (converted local → UTC with `TzSpecificLocalTimeToSystemTime(NULL, …)`). | V |
| 2 | If key `0x37` is missing or not parsable, the first FILETIME stays equal to the **file's modification time** (confirmed: first = second FILETIME on 97 % of 33 PNGs, 100 % of 2,695 videos, 31–61 % of JPEGs). | V |
| 3 | `DateTimeDigitized` and `DateTime` are **not** consulted at that call site; a sentinel `949998.0` (OLE date ≈ year 4500) means "no date". | V |
| 4 | The value is **frozen** in the catalogue: later changes of the file or of its EXIF do not update it; the folder scanner refreshes only the second FILETIME (mtime) and the size. | V |

Consequence: a file whose EXIF date was edited by another tool after the first
scan keeps its old Picasa date; how to force a refresh is not documented. I

**Adjust Date and Time** ([`../features/tags-captions-and-stars.md`](../features/tags-captions-and-stars.md) §6.2)
combines the two systems:

| File | Effect |
|---|---|
| JPEG (type 2) with a successful EXIF write | EXIF `DateTimeOriginal` rewritten in the **original** (temp file + replace); file times restored; first FILETIME set |
| Everything else (PNG, other images, videos 8/10/11, failed write) | **only the file creation time** is set to the new date (`SetFileTime`, access/write times `NULL`) plus the first FILETIME in the catalogue |

No ini key is created either way. V

---

## 6. Orientation, rotation and mirroring

### 6.1 In-app rotation is non-destructive

* *Rotate left/right* writes `rotate=rotate(N)` (N = 0–3 quarter turns clockwise)
  and `backuphash` into the picture's ini section (measured: `rotate(1)` for
  right, `rotate(3)` for left); mirroring is `flipped(N)` and is applied
  **before** rotation. **The image file is not touched.** V
* The "Modified?" test (`0x004296a0`) returns 2 for `rotate(n)` with n mod 4 ≠ 0.
  Saving (§3) bakes the rotation into the pixels. S
  See [`non-destructive-editing.md`](non-destructive-editing.md) §6 for the
  geometry order.

### 6.2 EXIF `Orientation`

* The **only** observed treatment of EXIF `Orientation` (and XMP
  `tiff:Orientation`) is the saver's: an existing value is **deleted** from the
  output; none is written. The saver code has no orientation-dependent
  width/height swap. V (binary), no runtime measurement with an oriented source
* This implies that Picasa decodes the picture with the EXIF orientation already
  applied (otherwise deleting the tag would turn the picture sideways). I
  (the tint filter's callback does carry an "EXIF orientation" argument that
  matters only when its direction ≠ −1 – weak support S)
* Whether the **ini `rotate=`** is applied on top of the EXIF-oriented image (as
  I assume) or relative to the raw stored pixels was **not measured**. ?

### 6.3 Lossless rotation

* A **lossless libjpeg transform** (`0x00a3ca10`, caller `0x0045d485`) exists only
  in the e-mail/CD (`PrepareCollection`) export path, for JPEGs that are
  *rotate-only*, with a decode/re-encode fallback. S
* Whether *Save* of a rotate-only JPEG is lossless is unknown (the editor's rotate
  path was not traced). Everything else that is edited is re-rendered at
  `jpegquality` (default 85). S
* For a picture that is both rotated **and** mirrored the Gmail/e-mail branch is
  unknown. ?
* `overview.md` §3.3 ("rewrites the EXIF Orientation tag, lossless block
  rearrangement") is **not supported** for in-app rotation: nothing in the file
  changes. V

---

## 7. Colour profiles

* Colour management is **off by default**: `Preferences\EnableColorManagement`
  = 0. It is toggled by a menu check item (command `0x9d72`, handler
  `0x005c95a0`; the menu label is not recorded here). V
* The embedded profile is read into key `0x2c` only for RGB/GRAY profiles (and
  only when colour management is on).
* **On export** the profile is **always dropped** (0/204 outputs carry APP2). A
  conversion to the built-in sRGB (LittleCMS, perceptual intent, 8-bit BGRA,
  after resampling and before the q85 encode) happens **only if** colour
  management is on **and** the source is RGB/GRAY ICC **and** both output sides
  exceed 300 px. With the default setting it never runs. V
* So a wide-gamut source exported with default settings is saved **untagged**,
  i.e. an sRGB-assuming reader will show different colours. I

---

## 8. RAW files

* 27 RAW extensions are registered; decoding uses an embedded **dcraw v9.19**
  derivative ([`../overview/supported-file-types.md`](../overview/supported-file-types.md) §4). S
* Picasa's edits are recorded **only** in the folder's `.picasa.ini` (`filters=`,
  `crop64=`, `rotate=`, …); the RAW file is never rewritten. No `.xmp` sidecar
  is created. S
* The caption setter's file branch needs type code 2 (JPEG in every
  observation) or a `.thm`; a RAW file has neither, so its caption goes to the
  **ini branch** (`caption=`). I The ini documentation states the same for
  non-JPEG files [FBU]; the keyword path for RAW is S.
* The `[Picasa]` section carries a `rawversion` counter (global RAW-processing
  version; live value not validated – preserve it). ?
* Exporting a RAW file renders a JPEG through the saver (§3.3, "non-JPEG
  source" branch); what exactly lands in its EXIF is **not measured**. ?

---

## 9. Video

* A video has **no EXIF date**: its date is the file mtime at first scan
  (§5 step 2), or the first thumbindex FILETIME as changed by Adjust Date
  (then mirrored only in the file's **creation** time). V
* `moviestart`/`movieend` (trim) live in the ini `filters` data, not in the file. S
* **Geotag columns** (`lat`, `long`, `geoview`) exist for every record, but 0 of 86
  video sections in the ini corpus (and 0 of 2,712 video records in two
  catalogues) carry a geotag; whether video geotagging is possible is unmeasured. ?
* A **`.thm` thumbnail side file** next to a camcorder video: if it exists, the
  caption setter writes IPTC 2:120 **into the `.thm`**, not the video. S
* The type codes observed for videos are 8 (`.avi`), 10 (`.mp4 .mpg .mts`) and
  11 (`.wmv`). V

---

## 10. Other raster formats (PNG, GIF, BMP, TIFF)

* PNG: date = file mtime in 97 % of the sampled files (no EXIF date); caption →
  ini. S
* No in-place metadata write. Export converts to JPEG with the saver's rules for
  non-JPEG sources (unmeasured). The Gmail/e-mail path converts non-JPEG to
  `.jpg` when `convertnonjpeg` ≠ 0. S

---

## 11. Concept → field table

"Primary" = where Picasa reads and writes the datum; "File" = copy inside the
image file; "Export" = what the JPEG saver writes into the output.

| Picasa concept | Primary store | File (original) | Export (saver output) | Conf |
|---|---|---|---|---|
| Caption | JPEG: file IPTC 2:120; others / read-only / web-synced: ini `caption=`; db3 `caption` index | IPTC 2:120 (JPEG, in place; `.thm` if present) | IPTC 2:120 (+ XMP `dc:description` seen only in the `metaSave` sample) | V (IPTC), S (XMP) |
| Keywords ("tags") | db3 `tags` (+ ini `keywords=` for non-JPEG) | IPTC 2:25 (JPEG, observed end state) | IPTC 2:25, union with the source | S |
| Star | ini `star=yes` + `starlist.txt` | – | – | V |
| Hidden / screensaver flag | ini `hidden=yes`, `]screensaver` (`saverlist.txt`) | – | – | V |
| Date taken | thumbindex first FILETIME | EXIF `DateTimeOriginal` (0x9003) | same, or file mtime if absent | V |
| Rotation / mirroring | ini `rotate=`, `flipped=` | – (EXIF orientation read, never rewritten in place) | baked; Orientation deleted | V |
| Crop, filters, text | ini `filters=` (its `crop64=` entry holds the rect64), `rotate=`, `flipped=`, `text=` | – | baked | V |
| Geotag | ini `geotag=lat,lon`; db3 `lat`/`long`/`geoview` | EXIF GPS (read; the Picasa geotag is not written in place: I, open question) | EXIF GPS when it differs from the source | S |
| Faces (regions + names) | ini `faces=`, db3 face columns | XMP `mwg-rs`/`MP` read; written only on request | XMP `mwg-rs` + `MP` if `PersistFaceToFile` | V / S |
| People list | ini `[Contacts2]`, `contacts.xml` | – | – | V |
| Folder/album description | ini `description=` | – | – | V |
| Camera data (make, exposure, …) | – (read for the Properties panel) | EXIF | kept | V |
| Software / Artist | – | EXIF `Software`, `Artist` | `Picasa` when absent | V |
| Image identity | thumbindex/db3 content key (`originfast`/`originslow`) | EXIF `ImageUniqueID` | written (identical for all exports of a source) | V |
| Video trim | ini `filters` (`moviestart`/`movieend`) | – | – | S |

---

## 12. Conflicts and priorities that are known

| Situation | Rule | Conf |
|---|---|---|
| Named face in db3 vs. XMP region in the file | db3 wins; MWG regions override MP | V |
| Caption edit on a JPEG | file IPTC (original or `.thm`); ini `caption` is nulled (delete not confirmed) | V |
| Same IPTC/EXIF dictionary key from two sources (§2.4) | not measured | ? |
| EXIF vs ini for rotation / crop | independent: ini data is applied on top of the decoded image | I |
| Export: existing EXIF value vs Picasa's | existing `Software`, `Artist`, `ExifVersion`, `DateTimeOriginal` kept; `DateTime` replaced; `ImageUniqueID` kept if present (written only if absent) | V |
| Export: ICC, Orientation | removed | V |
| Export: caption, keywords, GPS | Picasa's data written; keywords merged; GPS overwritten if different | S |
| ini vs db3 for the same fact | the db3 is the live store; ini is a write-only output while Picasa runs (no re-read); in 2014 the Lightroom-plug-in author moved to the db3 because ini files were not always up to date | S [JFR] |

There is **no documented general EXIF > IPTC > XMP > ini priority**.

---

## 13. How-to: a migration tool that reads ini + embedded metadata

**Inputs to collect** (read-only; never modify Picasa's files):

1. The `.picasa.ini` (and legacy `Picasa.ini`) in every folder
   ([`picasa-ini.md`](picasa-ini.md) §3 for encoding: UTF-8; legacy non-UTF-8
   files exist; an `[encoding]` block occurs only in export folders); accept a
   BOM; CRLF line ends; section names are file names, **case-insensitive**.
2. `db3\starlist.txt` (stars; CRLF UTF-8, one absolute path per line) –
   **read it as well as `star=yes`**.
3. `[Contacts2]` / `contacts.xml` ([`contacts-xml.md`](contacts-xml.md)) and `faces=` for names.
4. The embedded EXIF/IPTC/XMP of the originals (below).
5. Optionally the thumbindex (the frozen date) and the PMP tables
   ([`pmp-tables.md`](pmp-tables.md)) for data that never reached the ini.

**Field extraction recipe (suggested; not Picasa's own rule)**

| Datum | Read order |
|---|---|
| Caption | JPEG: IPTC 2:120 (also `.thm`), then ini `caption=`; other types: ini `caption=`. Warn if both exist and differ. |
| Keywords | JPEG: IPTC 2:25; others: ini `keywords=` (split at `,`, trim); merge duplicates case-insensitively. |
| Star | ini `star=yes` **or** listed in `starlist.txt`. |
| Date taken | Picasa's own value: the thumbindex first FILETIME (when the catalogue is available); else EXIF `DateTimeOriginal`; else the file mtime. Videos: mtime/thumbindex only. For an unmodified JPEG the first two agree. |
| Orientation | EXIF `Orientation` for the pixels; then apply ini `rotate`/`flipped` – verify with a test picture (§6.2 open). |
| Crop, filters | the `filters=` chain (its `crop64=` entry is a rect64: 16 hex digits, left-pad, ÷65535); keep unknown tokens ([`filters-reference.md`](filters-reference.md)). |
| Geotag | ini `geotag=lat,lon`, else EXIF GPS ([`../features/places-and-geotagging.md`](../features/places-and-geotagging.md)). |
| Faces | ini `faces=` (named, confirmed), else XMP `mwg-rs`; match people by **name**, not by contact id. |

**Pitfalls**

* **Originals are modified by Picasa**: captions (IPTC), Adjust-Date (EXIF) and,
  for edited pictures, the file itself after *Save*; hashes and sizes differ from
  a pre-Picasa backup, and mtimes can too (the time restore after an in-place
  write is not error-checked). Do not dedupe by hash across a pre- and
  post-Picasa copy. V
* **JPEG captions/keywords are in the file**, not in the ini: reading only the
  ini loses them (the common omission). The ini `caption=` appears for
  non-JPEG, read-only and web-synced items (201 of the 208 `caption=` lines in
  the corpus sit in sections flagged as web-synced). V
* **Date taken is frozen in the catalogue**: EXIF may differ from Picasa's
  displayed date (adjusted dates for non-JPEGs and videos exist **only** in
  thumbindex + file creation time). V
* **Exports are not originals**: EXIF `DateTime` = export time, `Software`/
  `Artist` = `Picasa` when empty, Orientation and ICC removed, `ImageUniqueID`
  and an APP13 added; do not use an exported copy's EXIF as the source of the
  capture data without checking `DateTimeOriginal`. Beware sources without EXIF:
  their `DateTimeOriginal` in the export is the **source mtime**, not a capture
  time. V
* **Orientation/ICC loss** in exports: take capture orientation and colour from
  the original. V
* **`ffffffffffffffff`** in `faces=` is an **ignored** (rejected) face
  suggestion, not a suggestion awaiting confirmation; faces data may be absent
  (`facedata` off by default; absent `faces=` = unnamed). See the faces page. V
* **Contact ids are install-local**: match people by name. V
* **Preserve everything you do not understand**: unknown ini keys, sections such
  as `[Picasa]`, `[Contacts]`, `[.album:<id>]`, `[photoid]`, `[(null)]`; an unknown
  token in `filters=` silently drops all following edits in Picasa. S
* **A running Picasa does not re-read** an externally written ini, and it will
  rewrite it; write only while Picasa is closed. S
* **IPTC text encoding** is unmeasured (the `metaSave` sample shows a
  `CharacterSet` dataset without a printable value): decode as UTF-8 and fall back
  to Latin-1 when invalid. ?
* **IPTC limits** (caption 2000 B, keyword 64 B each) are IIM limits; do not
  assume Picasa wrote longer text correctly. ?
* **XMP `dc:subject`/`dc:description`** may exist in files saved by other tools or
  older Picasa builds; do not treat their absence as "no caption". I
* **Lightroom-written files**: Picasa ignores `lr:hierarchicalSubject`; the JFR
  plug-in creates face keywords under a parent "Picasa Faces" in Lightroom (it
  reads the db3, not the files). S [JFR]
* **Do not trust file mtimes** for ordering a migrated library: Adjust Date
  and in-place writes try to restore times, while the thumbindex first FILETIME
  is the real sort key. I

---

## 14. Claims in `overview.md` checked here

| Claim | Verdict |
|---|---|
| §2.2 (lines 50–52): tag/crop written to the ini first; DB rebuildable from sidecars | partly wrong: JPEG captions and (probably) keywords go **into the file's IPTC**; star/crop/filters/rotation exist only in ini/db3 (the "DB rebuildable from sidecars" is true for these only). |
| §3.3 (lines 86–93): lossless JPEG rotation rewriting the EXIF orientation | **unsupported** for in-app rotation (ini only); a lossless libjpeg transform exists only in the e-mail/CD export path; the saver deletes the orientation tag. |
| §5.1 (line 133): Neven Vision local recognition | outside this page; see the faces page (the vendor claim is unverified). |
| §5.2 (line 145): two-way web sync | not testable from file metadata; unverified. |
| §6.2 (line 176): copying folders preserves stars | true for ini `star=yes` (the folder ini travels with the folder); but `starlist.txt` is separate (not travelling). |

---

## Open questions

1. **Tags panel write target.** Which store does a Tags-panel keyword on a JPEG
   reach (IPTC 2:25 of the original, db3 `tags`, ini)? The writer behind
   `IKeywordUpdate` is not traced; the only measurement shows no ini line.
2. **IPTC/EXIF slot sharing** (§2.4): which EXIF property do IPTC 2:60/2:62/2:63/2:65
   share, and which source wins on read? The spec's prose and tables disagree.
3. **XMP `dc:description` / `dc:subject`**: written by the 3.9 saver? read into
   the Picasa caption/keywords? Does Picasa import face regions from file XMP at
   first scan?
4. **EXIF Orientation on decode**: does Picasa apply it, and is ini `rotate=`
   relative to the oriented or the stored pixels? No export of an oriented
   source was measured.
5. **Geotag write-back**: does naming a place ever write GPS into the original
   (as the saver does into the output)? Is camera EXIF GPS imported into
   `lat`/`long` at scan?
6. **Save in place vs export**: is the metadata policy of in-place *Save* (with
   `.picasaoriginals`) identical to the measured export policy? Same renderer
   (`0x0045cfa0`), but different property-set construction is not excluded.
7. **Non-JPEG sources and RAW**: what EXIF/XMP lands in an exported JPEG; what
   happens to GIF/BMP/TIFF metadata?
8. **IPTC text encoding** (1:90 CodedCharacterSet) and truncation limits.
9. **Meaning of type code 2** in the caption setter and Adjust Date (JPEG is the
   working reading), and whether video `.thm` pairs reliably receive captions.
