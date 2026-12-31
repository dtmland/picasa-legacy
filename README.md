# picasa-legacy

A best-effort, evidence-based **specification of the legacy Google Picasa 3 desktop
application**, plus **modern, dependency-free libraries** for reading and writing
the files Picasa created.

Picasa was retired in 2016, but millions of photo libraries still carry its
`.picasa.ini` files, its `db3` database, its face tags and its non-destructive edit
history. This project documents all of that precisely enough to migrate, repair
or re-implement it.

## What is here

| Part | Where | State |
|---|---|---|
| **Feature set**, organised into documents | [`docs/features`](docs/features) | written, 18 pages |
| **File formats**: `.picasa.ini`, filters, PMP database, `thumbindex.db`, thumbnail caches, `contacts.xml`, embedded metadata | [`docs/storage`](docs/storage) | written, 11 pages, with byte-level layouts and worked examples |
| **Database storage mechanism** (how rows, slots and paths tie together; life cycle) | [`pmp-tables.md`](docs/storage/pmp-tables.md), [`thumbindex-db.md`](docs/storage/thumbindex-db.md), [`profile-directory.md`](docs/storage/profile-directory.md) | written |
| **GUI map**: windows, panels, dialogs, menus, shortcuts, pixel geometry | [`docs/gui`](docs/gui) | written from the program's resources and layout files |
| **Screenshots** of every window and state | [`docs/gui/screenshots`](docs/gui/screenshots/README.md) | **postponed** – plan and capture protocol only |
| **Reference implementation** (Python library + CLI) | [`implementations/python`](implementations/python) | working, 90+ tests |
| **Language-neutral test vectors** | [`spec/testvectors`](spec/testvectors) | working |
| Third-party references this started from | [`archive`](archive), [`overview.md`](overview.md), [`ini/`](ini) | read-only seed material |

Start at the [documentation map](docs/README.md). Every claim carries a confidence
tag (`V` verified · `S` single source · `I` inferred · `?` unknown) and a source
reference; see [`docs/00-conventions-and-sources.md`](docs/00-conventions-and-sources.md),
which also lists where the sources disagree and how each disagreement was resolved.

## Quick start (Python)

```bash
cd implementations/python
python -m venv .venv && . .venv/bin/activate
pip install -e ".[test]"
pytest
```

```python
from picasa_legacy import PicasaIni, PicasaDb

ini = PicasaIni.load("Holiday/.picasa.ini")
ini.photo("IMG_0001.JPG").star = True       # only that line of the file changes
ini.save("Holiday/.picasa.ini")

db = PicasaDb.open("Picasa2/db3")           # a copy – never a live database
for face in db.face_regions():
    print(face.path, face.person, face.rect.to_pixels(4000, 3000))
```

```bash
picasa-legacy ini-photos Holiday/.picasa.ini
picasa-legacy pmp-tables Picasa2/db3
picasa-legacy thumbs-extract Picasa2/db3 thumbs2 --path 'C:\Pics\a.jpg' -o a.jpg
```

See [`implementations/python/README.md`](implementations/python/README.md).

**Safety:** do not write into a `db3` folder or `.picasa.ini` that a running
Picasa has open, and keep backups. The libraries are lossless (unchanged files are
written back byte for byte) but the formats were reverse-engineered.

## How the evidence was gathered

* Community write-ups and code in [`archive/`](archive) (a `.picasa.ini` gist with
  its comment thread, `picasa3meta`, `metaSave`, `PicasaDBReader`, an immich-go
  parser, a Lightroom plug-in README, a blog post).
* The PicasaPy project's research notes, which were derived from analysis of
  Picasa 3.9's executable, resource pack and sample data (cited, summarised in our
  own words; PicasaPy design decisions are excluded).
* The `xkikeg/PicasaDB` reader for the thumbnail index.
* Our own reconciliation: where sources disagree, the docs say so and justify the
  choice. Machine-checkable facts become test vectors.

## Roadmap

1. Screenshot collection and pixel-measurement sidecars (postponed; see the plan).
2. More implementations against the shared test vectors (a Go port is the next
   candidate), plus a PMP writer validated against a real Picasa.
3. Close the `?` items listed at the end of each page, starting with the
   `scanlist.txt` polarity, the face-row pointer rule and the preview/big-thumbnail
   checksum variant.
4. Contributions: see [`docs/00-conventions-and-sources.md`](docs/00-conventions-and-sources.md)
   (§ Contributing) – prefer evidence, anonymise samples, add a test vector.

## Licence

The documentation, library and tools written for this project are released under
the [MIT licence](LICENSE). Material under [`archive/`](archive) keeps its own
licences (several are GPL-3.0) and is reference-only; the code here is written from
format descriptions, not ported from it. "Picasa" and "Google" are trademarks of
Google LLC; this project is not affiliated with or endorsed by Google.
