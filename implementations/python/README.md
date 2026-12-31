# picasa-legacy (Python reference implementation)

A dependency-free Python library and command-line tool for reading **and
writing** the files of the legacy Google Picasa 3: `.picasa.ini`, the PMP
column database, `thumbindex.db`, the thumbnail caches and `contacts.xml`. It is
written from the specification in [`docs/`](../../docs/README.md) and checked
against the language-neutral vectors in [`spec/testvectors/`](../../spec/testvectors/).

* Python 3.9 or newer, **no third-party runtime dependencies**.
* Lossless by design: an unchanged `.picasa.ini` or `.pmp` file is written back
  byte for byte, and an edit touches only the changed line.
* Every writer replaces its target atomically (temporary file in the same folder, then
  rename), so a failed write never leaves a truncated file.
* **Never point a writer at files that a running Picasa has open.** Work on a
  copy, or close Picasa first. See [`docs/storage/pmp-format.md`](../../docs/storage/pmp-format.md#5-writing).

## Install

```bash
cd implementations/python
python -m venv .venv && . .venv/bin/activate
pip install -e ".[test]"    # the test extra only adds pytest
pytest                      # runs the unit tests and the shared test vectors
```

## Quick start

```python
from picasa_legacy import PicasaIni, Rect64, FilterChain

ini = PicasaIni.load(r"D:\Photos\2011\.picasa.ini")
photo = ini.photo("IMG_0001.JPG")
print(photo.star, photo.caption, photo.keywords)

photo.star = True                     # only that line changes
photo.keywords = ["holiday", "beach"]
ini.save(r"D:\Photos\2011\.picasa.ini")      # atomic; encoding, BOM and line endings preserved

box = Rect64.parse("rect64(5bf05d4f9bcfad1)")   # leading zeros are optional
print(box.to_pixels(3264, 2448))              # (73, 56, 3184, 2398); rounding="floor" is also available

chain = FilterChain.parse("crop64=1,45930000ba03defe;enhance=1;")
print([s.name for s in chain])
```

Reading the central database:

```python
from picasa_legacy import PicasaDb

db = PicasaDb.open(r"C:\Users\me\AppData\Local\Google\Picasa2\db3")
for img in db.images():                       # slot, full path, column values
    print(img.slot, img.path, img.data.get("width"), img.data.get("height"))
for face in db.face_regions():                # person name + rect64 per face
    print(face.path, face.person, face.rect)

jpeg = db.cache("thumbs2").blob(img.slot)     # raw 72-pixel JPEG bytes or None
```

## Command line

```text
picasa-legacy rect64-decode "rect64(3f845bcb59418507)" --size 4608x3456
picasa-legacy ini-photos  .picasa.ini            # typed summary as JSON
picasa-legacy ini-get     .picasa.ini IMG_1.JPG caption
picasa-legacy ini-set     .picasa.ini IMG_1.JPG caption "At the beach"
picasa-legacy filters-parse "crop64=1,45930000ba03defe;enhance=1;"
picasa-legacy pmp-tables  db3/                   # tables and columns
picasa-legacy pmp-table   db3/ imagedata --format csv
picasa-legacy thumbindex  db3/                   # slot, type, full path
picasa-legacy thumbs-extract db3/ thumbs2 --path "C:\Pics\a.jpg" -o a.jpg
picasa-legacy faces       db3/ --csv
```

`python -m picasa_legacy …` is equivalent. Errors print `error: …` to stderr
and exit with status 2.

## Modules

| Module | Purpose | Spec |
|---|---|---|
| `rect64` | packed relative rectangle (crop boxes, faces) | [`data-encodings.md`](../../docs/storage/data-encodings.md) |
| `timeutil` | variant time and FILETIME | [`data-encodings.md`](../../docs/storage/data-encodings.md) |
| `ini`, `picasaini` | lossless line model and typed accessors for `.picasa.ini` | [`picasa-ini.md`](../../docs/storage/picasa-ini.md) |
| `filters` | the `filters=` / `redo=` chain | [`filters-reference.md`](../../docs/storage/filters-reference.md) |
| `faces`, `contacts` | `faces=` regions, `contacts.xml` | [`contacts-xml.md`](../../docs/storage/contacts-xml.md) |
| `pmp` | `.pmp` column files and tables | [`pmp-format.md`](../../docs/storage/pmp-format.md) |
| `thumbindex` | `thumbindex.db` | [`thumbindex-db.md`](../../docs/storage/thumbindex-db.md) |
| `thumbcache` | `*_index.db` / `*_0.db`, checksums | [`thumbnail-cache.md`](../../docs/storage/thumbnail-cache.md) |
| `db` | joins the above for a `db3` directory | [`pmp-tables.md`](../../docs/storage/pmp-tables.md) |

## Behaviour choices where the format is silent

* `.picasa.ini`: the section name is the text between the first `[` and the last
  `]` (file names may contain brackets); keys split at the first `=`, are not
  trimmed and match case-insensitively; the **last** duplicate key wins; the
  **first** duplicate section wins. Duplicates are kept in the file, and an edit
  changes only the line it targets (keeping the key's original spelling).
* Face person id `ffffffffffffffff` means an *ignored* face (`Face.ignored`);
  `0` and empty ids are "no person"; `Face.has_person` is false for all three.
* New documents use CRLF line endings, like the original writer; existing files
  keep their dominant line ending. Undecodable bytes survive a round trip.
* `INT8` and `INT32` PMP columns are read **signed**; pass `signed=False` for the
  behaviour of older third-party readers.
* Parsing is strict by default (trailing bytes, truncation and bad magic raise
  `FormatError`); lenient variants return what could be read.

## Tests

`pytest` runs `tests/test_vectors.py` (the shared vectors – the same JSON a port
in another language should satisfy) and `tests/test_api.py` (behaviour, CLI and a
synthetic `db3` directory). Regenerate the vectors with
`python ../../spec/testvectors/generate.py`; `--check` verifies that the committed
files are current.
