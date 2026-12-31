# PMP column files (`*.pmp`)

Picasa's central database is **column-oriented**: every column of every table
is its own small binary file named `<table>_<column>.pmp`. This page is the
byte-level specification of one such file and of how files are combined into
rows. What each *column* means is in [`pmp-tables.md`](pmp-tables.md); how rows
are tied to file paths is in [`thumbindex-db.md`](thumbindex-db.md).

```text
Status:     Draft
Applies to: Picasa 3.x (3.8 – 3.9.141); Windows and Mac files are identical
Sources:    [SBK] [PDR] [P3M] [XKI] [PPY:pmp-database.md] [OBS]
```

## 1. Where the files live

Picasa keeps its central database in a `db3` folder inside its per-user data
folder (see [`profile-directory.md`](profile-directory.md) for the per-OS
locations, e.g. `%LocalAppData%\Google\Picasa2\db3`). Besides `.pmp` files the
folder holds `thumbindex.db` and the thumbnail caches. Everything in it can be
rebuilt from the `.picasa.ini` files and the photos' embedded metadata, which
is how Picasa recovers from corruption: it deletes the `.pmp` files, keeps
`scanlist.txt`, `thumbindex.db` and `thumbs_index.db`, and rebuilds from the
ini files plus EXIF/XMP `S[PPY]`.

Tables seen in the wild: `imagedata`, `albumdata`, `catdata`. A file named
`<table>_0` (no extension, 4 bytes `CD CC CC 3F`, i.e. just the magic) acts as
a marker that the table exists `S[SBK]`.

## 2. File layout

All integers are **little-endian**. The header is exactly 20 bytes.

| Offset | Size | Field | Value / meaning |
|---:|---:|---|---|
| 0 | 4 | `magic` | `0x3FCCCCCD` – bytes `CD CC CC 3F` |
| 4 | 2 | `type` | value type, `0x00`–`0x07` (table below) |
| 6 | 2 | constant | `0x1332` |
| 8 | 4 | constant | `0x00000002` |
| 12 | 2 | `type` (again) | must equal the first `type` |
| 14 | 2 | constant | `0x1332` |
| 16 | 4 | `count` | number of values that follow |
| 20 | … | values | `count` packed values, no padding, no separators |

`V[SBK,PDR,P3M,XKI]`: four independent readers use exactly this header.

Observation `I`: `0x3FCCCCCD` is the IEEE-754 float32 `1.6`. PPY found the same
constant in the binary as a "version" float that Picasa writes at the start of
the thumbnail-cache indexes, and `thumbindex.db`'s magic `0x40466666` is the
float `3.1`. Treat the magic as an opaque constant; do not try to use it as a
version number.

### 2.1 Value types

| Type | Name (library) | Record | Size | Notes | Conf |
|---:|---|---|---:|---|---|
| `0x00` | `STRING` | NUL-terminated string | var | UTF-8 text; an empty string is a single `00` byte | V |
| `0x01` | `UINT32` | unsigned 32-bit | 4 | | V |
| `0x02` | `DOUBLE` | IEEE-754 float64 | 8 | almost always an OLE **variant-time** date (days since 1899-12-30) – see [`data-encodings.md`](data-encodings.md) | V |
| `0x03` | `INT8` | **signed** 8-bit | 1 | SBK/PDR/P3M read it unsigned; the binary's column template is `signed char` | S[PPY] |
| `0x04` | `UINT64` | unsigned 64-bit | 8 | packed `rect64` (`crop64`, `facerect`), 64-bit ids | V |
| `0x05` | `UINT16` | unsigned 16-bit | 2 | | V |
| `0x06` | `CSTRING` | NUL-terminated string | var | same encoding as `0x00`; content is a comma-separated list (e.g. `filters`-like data) | V (framing), S (list semantics) |
| `0x07` | `INT32` | **signed** 32-bit | 4 | other readers use unsigned; a stored `0xFFFFFFAA` is **−86**, not 4 294 967 210 | S[PPY] |

All eight type codes occur in real databases; the same analysis found the
template instances `CColumn<ytString>`, `<unsigned long>`, `<double>`,
`<signed char>`, `<unsigned __int64>`, `<unsigned short>`, `<char const*>`,
`<int>` for codes 0–7 respectively `S[PPY]`.

Strings: SBK wondered whether Unicode is supported. Evidence says **UTF-8**:
PDR re-decodes the bytes as UTF-8 and XKI/PPY decode them as UTF-8, and
non-ASCII names read correctly. Windows ANSI code pages were not observed
`V`. Implementations should decode with a tolerant error handler so damaged
bytes survive a round trip.

## 3. Rows and tables

* **Row *n* = value *n* of every file with the same `<table>_` prefix.**
  `imagedata` row 7273 is `value[7273]` of each `imagedata_*.pmp` `V[SBK]`.
* The row number is also the **slot number** in `thumbindex.db`: the file whose
  entry is slot *n* is described by row *n* `V[PPY, PDR]`. On a real 140 758-entry
  catalogue the longest `imagedata` column (`filetype`) had exactly 140 758
  values `S[PPY]`.
* **Columns are sparse and may have different lengths.** Picasa appends values
  only for rows that have one (e.g. `filters` 140 661 values, `facerect` 7 044,
  `tags` 124 993 in the same catalogue). Reading beyond the end of a column
  means *unset* – use the type's zero/empty value `V[SBK, PPY]`.
  A table's row count is the length of its **longest** column.
* Column file names may contain underscores (`imagedata_edit_width.pmp`) and,
  for per-account columns, other punctuation (`imagedata_<account>_lhlist.pmp`
  as seen in P3M's sample listing; the account name is part of the file name, so match by pattern). Split `<table>_<column>.pmp` at the **first** underscore.
* Not every column file exists on every installation; the set depends on the
  Picasa version and features used `V`.

## 4. Reading algorithm

```text
read_pmp(bytes):
    require len >= 20
    (magic, t1, k1, k2, t2, k3, count) = unpack("<I H H I H H I", bytes[0:20])
    require magic == 0x3FCCCCCD and k1 == 0x1332 and k2 == 2 and k3 == 0x1332 and t1 == t2
    require t1 in 0..7
    if t1 in (0, 6):
        pos = 20
        repeat count times:
            end = index of next 0x00 at or after pos      # missing => truncated file
            value = utf8(bytes[pos:end]); pos = end + 1
        require pos == len(bytes)                          # strict mode
    else:
        size = {1:4, 2:8, 3:1, 4:8, 5:2, 7:4}[t1]
        require len(bytes) - 20 == count * size            # strict mode
        value[i] = unpack_from("<?", bytes, 20 + i*size)   # ? = I d b Q H i
```

Notes that matter in practice:

* **Strict vs. lenient.** The Python reference implementation fails on trailing
  bytes or truncation by default and offers a lenient mode that returns the
  values that are present (useful when Picasa is writing the file).
  P3M raises a size error when the number of values read differs from `count`,
  which corresponds to strict mode.
* **Strings have no index.** Random access to string row *n* needs a scan; build
  an offset table once if you need many lookups.
* **Do not trust unknown type codes**; fail loudly rather than guessing sizes.

## 5. Writing

Writing is the exact inverse: emit the 20-byte header with the correct `count`,
then the packed values. Files read from disk re-serialise **bit-for-bit** with
the reference implementation, including strings that are not valid UTF-8.

Rules and cautions `I` (no source documents Picasa's own writer):

1. **Never write into a `db3` folder that a running Picasa has open.** Picasa
   writes its queues (`ioqueue\*.ioq`) out on exit and compacts obsolete records
   at exit `S[PPY]`; edits made behind its back may be lost or mixed with its
   next flush. A crash can leave index and file system out of step.
2. Keep every column of a table consistent with `thumbindex.db`: a row only
   exists if a slot exists. Slot arrays are observed never to shrink – freed
   slots stay in place as empty entries (type 0, name empty, FILETIMEs 0,
   parent `0xFFFFFFFF`) `S[PPY]`.
3. Prefer editing the **`.picasa.ini`** side files and letting Picasa rebuild its
   `.pmp` data. The database is a cache of the ini files and embedded metadata,
   not the master copy (see [`picasa-ini.md`](picasa-ini.md)).
4. Marker files (`<table>_0`) contain just the 4 magic bytes; they signal that
   the table exists and are **not** a row counter `S[PPY]`.

## 6. Worked example

An *illustrative* string column holding two values, `Labels` and `Folders on Disk` (constructed for this page, not taken from a real database):

```text
0000  cd cc cc 3f 00 00 32 13 02 00 00 00 00 00 32 13   ...?..2.......2.
0010  02 00 00 00 4c 61 62 65 6c 73 00 46 6f 6c 64 65   ....Labels.Folde
0020  72 73 20 6f 6e 20 44 69 73 6b 00                  rs on Disk.
```

| Bytes | Meaning |
|---|---|
| `cd cc cc 3f` | magic `0x3FCCCCCD` |
| `00 00` | type `0x0000` (string) |
| `32 13` | constant `0x1332` |
| `02 00 00 00` | constant `2` |
| `00 00` / `32 13` | type again / constant again |
| `02 00 00 00` | `count = 2` |
| `4c 61 62 65 6c 73 00` | `"Labels"` + NUL |
| `46 6f 6c … 6b 00` | `"Folders on Disk"` + NUL |

A `UINT32` column `[0, 1, 4294967295]`:

```text
0000  cd cc cc 3f 01 00 32 13 02 00 00 00 01 00 32 13   ...?..2.......2.
0010  03 00 00 00 00 00 00 00 01 00 00 00 ff ff ff ff   ................
```

More vectors (one per type, plus malformed files) are in
[`../../spec/testvectors/pmp.json`](../../spec/testvectors/pmp.json).

## 7. Date columns

`DOUBLE` columns hold variant time: `datetime = 1899-12-30 + value days`. SBK's
reader subtracts `25569` to reach the Unix epoch, which is the same offset.
`SBK` adds that negative values would mean days before 1899-12-30, but the
Picasa UI refuses dates earlier than 1903-12-31, so such values are not expected
in practice. The values have no time zone (local time of
the writer). See [`data-encodings.md`](data-encodings.md).

## 8. Discrepancies between sources

| Topic | Positions | Used here |
|---|---|---|
| Signedness of `0x03`, `0x07` | SBK, PDR, P3M: unsigned. PPY (template names in the binary, and a real `edit_width` value `-86`): signed | signed; reference library has `signed=False` for the old behaviour |
| Meaning of `0x06` | SBK: "string (possibly CSV)"; P3M: plain string; XKI parses it as one CSV row | NUL-terminated string; split on commas yourself if the column is documented as a list |
| Unicode in strings | SBK: unknown | UTF-8 |

## 9. Implementation

* Python: [`picasa_legacy.pmp`](../../implementations/python/src/picasa_legacy/pmp.py)
  (`parse_pmp`, `dumps_pmp`, `PmpTable`, CLI `picasa-legacy pmp-dump|pmp-table|pmp-tables`).
* Test vectors: [`pmp.json`](../../spec/testvectors/pmp.json).
* Prior art (read-only references, not used as code): `archive/picasa3meta/pmpinfo.py`,
  `archive/PicasaDBReader/src/PMPDB.java`, `archive/Sbktech/ReadPicasaDBrow.java`.

## Open questions

* `?` Does any Picasa version write the 4-byte marker file with extra content
  for non-empty tables? (SBK saw only the magic.)
* `?` Maximum `count` / file size Picasa tolerates; behaviour when a column is
  *longer* than `thumbindex.db`.
* `?` Exact rule by which Picasa decides to append to a column versus leave a
  row unset (affects whether "short column ⇒ default" is always valid).
