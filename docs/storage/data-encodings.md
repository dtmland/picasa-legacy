# Data encodings

Small value formats that recur across Picasa's files: the packed `rect64`
rectangle, date/time representations, float formatting and colours. Page specs
for `.picasa.ini`, the PMP tables and the thumbnail caches link here instead of
repeating these rules.

```text
Status:     Draft
Applies to: Picasa 3.x
Sources:    [FBU] [P3M] [MSV] [PDR] [SBK] [PPY:picasa-ini-format.md, pmp-database.md] [OBS]
```

Test vectors for everything below live in [`spec/testvectors/`](../../spec/testvectors/)
(`rect64.json`, `variant_time.json`, `filetime.json`) and can be regenerated with
`spec/testvectors/generate.py`.

## 1. `rect64` – a packed rectangle

Used for the crop (`crop=`, `crop64=` filter), face regions (`faces=`,
`deferredregion`, `facerect`) and any other normalised rectangle.

### 1.1 Layout

A `rect64` is **four unsigned 16-bit fields packed into one 64-bit integer**,
written as hexadecimal text:

```text
rect64(  LLLL TTTT RRRR BBBB  )
         │    │    │    └── bottom edge   (hex digits 13–16)
         │    │    └─────── right edge    (hex digits  9–12)
         │    └──────────── top edge      (hex digits  5– 8)
         └───────────────── left edge     (hex digits  1– 4)
```

* The integer is **big-endian in the text**: the first 16 bits are *left*.
  As a `UINT64` PMP value (`facerect`, `crop64`) the same number is stored
  little-endian like every other integer, so the *hex text of the integer value*
  reads left-first.
* Each field is a **fraction of the full image dimension** in 1/65535 steps:
  `fraction = field / 65535`. The origin is the top-left corner; `right` and
  `bottom` are the far edges (not width and height).
* **The hex text has no fixed width.** Picasa prints the integer without
  leading zeros (observed in 15-digit values) `V[P3M,MSV]`. `rect64(5bf05d4f9bcfad1)` has 15
  digits and means `05bf 05d4 f9bc fad1`. **Readers must left-pad to 16
  digits**; writers *may* emit 16 digits, but the original omits the zeros, so a
  byte-exact round trip needs to preserve the text of unchanged values.
* A bare hex string without `rect64( )` appears in PMP columns and in the
  `crop64=` filter step; the encoding is identical.

### 1.2 Why 65535 and not 65536

Community write-ups (FBU gist, one VBA snippet) divide by 65536. P3M, MSV and PDR
divide by 65535, and the arithmetic decides the question: a rectangle that covers
the whole image on the right/bottom is written `…ffffffff`. With 65536 that edge
would decode to 0.99998 and never reach the image border; with 65535 it is
exactly 1.0 `V[P3M,MSV,PDR,OBS]`. This page uses 65535.

### 1.3 Decoding examples

| Text | Padded to 16 | Fields (L, T, R, B) | Fractions (6 dp) |
|---|---|---|---|
| `rect64(3f845bcb59418507)` | same | 16260, 23499, 22849, 34055 | 0.248112, 0.358572, 0.348653, 0.519646 |
| `rect64(5bf05d4f9bcfad1)` | `05bf05d4f9bcfad1` | 1471, 1492, 63932, 64209 | 0.022446, 0.022766, 0.975540, 0.979767 |
| `rect64(8c20842f6d7fed1)` | `08c20842f6d7fed1` | 2242, 2114, 63191, 65233 | 0.034211, 0.032258, 0.964233, 0.995392 |
| `rect64(7fed0000ffffffff)` | same | 32749, 0, 65535, 65535 | 0.499718, 0, 1, 1 |
| `rect64(0)` | `0000000000000000` | 0, 0, 0, 0 | empty |

The first row is a face from the FBU gist; rows 2 and 3 reproduce the numbers
printed by P3M and MSV for their documentation, which is how the 65535
divisor was checked.

### 1.4 To pixels

For an image of `W × H` pixels, `x = fraction × W`. No source documents how
Picasa rounds; PDR floors the left/top and right/bottom alike. Using that
(`floor`), the PDR blog's example – `67873bec9e1e933d` on a 3264 × 2448 photo –
gives `(1319, 573) → (2016, 1407)`, which matches its published values
`V[PDR]`. Implementations should expose the rounding mode.

The fractions are relative to the image the rectangle was recorded for. Where a
rectangle sits next to rotation or other geometry steps (for example inside a
`filters=` chain), consult [`non-destructive-editing.md`](non-destructive-editing.md)
for which image it refers to.

### 1.5 Special values

| Value | Meaning | Where |
|---|---|---|
| `ffffffffffffffff` in the *contact id* slot of a `faces=` entry | face the user **ignored** (not a contact; an older reading "suggested, unconfirmed" was contradicted by a live measurement on 3.9.141) `S[PPY]` | ini `faces=` – see [`picasa-ini.md`](picasa-ini.md#74-faces) |
| `0000000000000001` / UINT64 value `1` | face detection ran and found nothing: "no region" flag | `facerect` column – see [`pmp-tables.md`](pmp-tables.md) |
| `0` | no value / empty | PMP columns |

(Both rows describe the *flag* semantics only; the rectangle fields are not
meaningful in those cases.)

### 1.6 Encoding rules

```text
decode(text):  hex = strip "rect64(" and ")" ; hex.rjust(16, "0")
               L,T,R,B = int(hex[0:4],16) … int(hex[12:16],16)
               return L/65535, T/65535, R/65535, B/65535

encode(l,t,r,b): fields = round(v*65535) clamped to 0..65535
                 text   = "%x" % (L<<48 | T<<32 | R<<16 | B)    # no padding, like Picasa
```

`encode(0,0,1,1)` yields `ffffffff` (the upper 32 bits are zero), which is what
Picasa writes for "no crop".

## 2. Variant time (OLE date)

Dates in the database and in `[Picasa] date=` are **OLE Automation variant
times**: a 64-bit float counting **days since 1899-12-30 00:00:00**. The
fractional part is the time of day.

| Value | Instant |
|---|---|
| `0.0` | 1899-12-30 00:00:00 |
| `1.0` | 1899-12-31 00:00:00 |
| `3.25` | 1900-01-02 06:00:00 |
| `25569.0` | 1970-01-01 00:00:00 (the Unix epoch; the constant SBK and PDR subtract) |
| `40788.407998` | 2011-09-02 09:47:31.03 |

* PMP type `0x02` columns (`creation`, `modified`, `updated`, `tagdate`, … – see
  [`pmp-tables.md`](pmp-tables.md)) store the raw `double`.
* In the ini the value is printed with `%f`, i.e. **six decimals** – a resolution
  of about 0.09 s – for example `date=41132.446875` (2012-08-11 10:43:30)
  `V[PPY]`.
* **No time zone is stored.** Read the value as the wall-clock time of the
  machine that wrote it (EXIF `DateTimeOriginal` semantics) `I`.
* Negative values would denote dates before 1899-12-30, but Picasa's UI refuses
  dates before 1903-12-31 `V[SBK]`. For negative values the fractional part is
  **not** a simple offset in real OLE semantics (the time of day is the absolute
  fraction); implementations should convert with `timedelta(days=v)` only for
  `v ≥ 0` and treat negative values as unexpected `?`.
* `[.album:…]` sections use ISO 8601 dates instead. For `[Picasa] date=` the
  original writer emits variant time (format `date=%f`); a PicasaPy-style reader
  that also accepts an ISO date there is a tolerance, not documented Picasa
  behaviour `S[PPY]`.

## 3. FILETIME

`thumbindex.db` stores two 64-bit **FILETIME** values per entry: unsigned 100 ns
ticks since **1601-01-01 00:00:00 UTC** (Windows `FILETIME`).

```text
unix_seconds = filetime / 10_000_000 - 11_644_473_600
filetime     = (unix_seconds + 11_644_473_600) * 10_000_000
```

| FILETIME | Instant (UTC) |
|---|---|
| `0` | 1601-01-01 00:00:00 (treated as "unset") |
| `116444736000000000` | 1970-01-01 00:00:00 |
| `132539328000000000` | 2021-01-01 00:00:00 |

The thumbnail-cache checksum uses the raw FILETIME halves, not a decoded date;
see [`thumbnail-cache.md`](thumbnail-cache.md). Picasa's own diagnostic dump of
the scanner (`WriteDirscannerCSV`) prints the two time fields with `%f`; that is
a display detail of the dump, not of the file `S[PPY]`.

## 4. Number formatting in ini values

| Printf style | Where | Example | Notes |
|---|---|---|---|
| `%f` | most filter parameters, geotags, `date=` | `0.306743`, `-1.000000`, `33.770556` | **six decimals** in every observed value |
| `%g` | brush-stroke records of the `ReanimatedEyeColor` effect (the only place found) | `1e-005`, `1.23457e+006` | 6 significant digits; MSVC prints a **three-digit exponent** `S[PPY]` |
| `%d` / `%u` | counts, flags, ids | `1`, `4294967295` | |

Implications:

* The text is **lossy**: you cannot recover a float32 from six decimals. For byte
  exactness keep the original token for any value you did not change.
* Readers should accept `1`, `1.0`, `1.000000`, `1e-5` and `1e-005` alike; the
  decimal separator is always `.`, never a locale-dependent comma `V[PPY]`.
* Normalised parameters are mostly in `[0, 1]`; some, such as radii and angles,
  are in other units – see [`filters-reference.md`](filters-reference.md).

## 5. Colours

Two conventions occur:

| Convention | Where | Example | Meaning |
|---|---|---|---|
| **8 hex digits, lower-case** | colour parameters in filter text, e.g. the `finetune2` neutral colour and `Vignette` | `00000000`, `00e2e2e2` | the leading byte is **not** an alpha: in the observed recipes `00e2e2e2` is the RGB colour `#e2e2e2`, i.e. bytes are `00 RR GG BB` `S[PPY]` |
| **`0xAARRGGBB` dword** | PMP `imagedata_avgcolor` (`UINT32`): mean B, G, R, A of the thumbnail, each *truncated* (integer division) and packed `A<<24 \| R<<16 \| G<<8 \| B` | – | `S[PPY]` |
| **ARGB as unsigned decimal** | `text=` overlay entries (fill/outline colour) | `4294967295` (`ffffffff`), `4278190080` (`ff000000`) | here the first byte *is* alpha |

When you write a colour, use the same convention the surrounding key uses. The
meaning of each colour parameter is listed per filter in
[`filters-reference.md`](filters-reference.md) and for text in
[`picasa-ini.md`](picasa-ini.md#75-text-text-overlay).

## 6. Booleans and absent values

* Per-photo flags in `.picasa.ini` are written `yes` (e.g. `star=yes`) or as
  integer `1`; see [`picasa-ini.md`](picasa-ini.md) for the key list.
* An empty value (`key=`) is legal and is distinct from an absent key.

## 7. Implementation

| Format | Python module | Notes |
|---|---|---|
| `rect64` | [`picasa_legacy.rect64`](../../implementations/python/src/picasa_legacy/rect64.py) | `Rect64.parse`, `.to_hex(pad=False)`, `.to_pixels(w, h, rounding=…)`; keeps `ffff…` and `1` sentinels out of band |
| variant time, FILETIME | [`picasa_legacy.timeutil`](../../implementations/python/src/picasa_legacy/timeutil.py) | pure functions, no locale |
| colours / floats | in the ini and filter layers | [`filters.py`](../../implementations/python/src/picasa_legacy/filters.py) keeps tokens verbatim |

## Open questions

* `?` The exact rounding Picasa applies when it writes `rect64` from pixel
  coordinates (round vs. floor).
* `?` Whether `%f` uses the C locale on all Windows locales (no counter-example
  seen).
* `?` The full list of parameters printed with `%g`.
