"""Command line interface: ``picasa-legacy`` / ``python -m picasa_legacy``.

All commands print JSON (or CSV where noted) to stdout; errors go to stderr
with exit status 2. Nothing here modifies Picasa data unless the command name
says so (``ini set``).
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from typing import Any, List, Optional

from . import __version__
from .contacts import Contacts
from .db import PicasaDb
from .errors import PicasaError
from .filters import FilterChain
from .picasaini import PicasaIni
from .pmp import PmpTable, PmpType, discover_tables, read_pmp
from .rect64 import Rect64
from .thumbcache import ThumbStore
from .thumbindex import ThumbIndex
from .timeutil import filetime_to_datetime, variant_to_datetime


def _out(obj: Any) -> None:
    json.dump(obj, sys.stdout, indent=2, ensure_ascii=False, default=str)
    sys.stdout.write("\n")


def _size(text: Optional[str]):
    if not text:
        return None
    w, _, h = text.lower().partition("x")
    if int(w) <= 0 or int(h) <= 0:
        raise ValueError(f"image size must be positive: {text!r}")
    return int(w), int(h)


# -- rect64 ------------------------------------------------------------------

def cmd_rect64_decode(a) -> None:
    r = Rect64.parse(a.value)
    res = {"input": a.value, "hex16": r.to_hex(pad=True), "raw": [r.left, r.top, r.right, r.bottom],
           "normalized": list(r.normalized())}
    if a.size:
        w, h = _size(a.size)
        res["pixels"] = list(r.to_pixels(w, h))
    _out(res)


def cmd_rect64_encode(a) -> None:
    if a.size:
        w, h = _size(a.size)
        r = Rect64.from_pixels(a.left, a.top, a.right, a.bottom, w, h)
    else:
        r = Rect64.from_normalized(a.left, a.top, a.right, a.bottom)
    _out({"rect64": r.format(), "hex16": r.to_hex(pad=True)})


# -- ini ---------------------------------------------------------------------

def cmd_ini_show(a) -> None:
    _out(PicasaIni.load(a.path).doc.to_dict())


def cmd_ini_photos(a) -> None:
    ini = PicasaIni.load(a.path)
    names = ini.contacts2()
    if a.contacts:
        for c in Contacts.load(a.contacts):
            names.setdefault(c.id, c.name)
    photos = []
    for p in ini.photos():
        item = {"file": p.filename, "star": p.star, "caption": p.caption, "keywords": p.keywords,
                "albums": p.albums, "rotate": p.rotate, "geotag": p.geotag,
                "crop": p.crop.format() if p.crop else None, "filters": p.filters.format() or None,
                "faces": [{"rect": f.rect.format(), "contact": f.contact, "name": names.get(f.contact),
                           "has_person": f.has_person, "ignored": f.ignored} for f in p.faces]}
        photos.append(item)
    _out({"folder": ini.folder.raw(), "albums": {k: vars(v) for k, v in ini.albums().items()}, "photos": photos})


def cmd_ini_get(a) -> None:
    v = PicasaIni.load(a.path).doc.get(a.section, a.key)
    if v is None:
        sys.exit(1)
    print(v)


def cmd_ini_set(a) -> None:
    ini = PicasaIni.load(a.path)
    ini.doc.set(a.section, a.key, a.value)  # section: exact match first, then case-insensitive
    ini.save(a.path)


def cmd_filters(a) -> None:
    chain = FilterChain.parse(a.value)
    _out([{"name": s.name, "args": s.args} for s in chain])


# -- pmp ---------------------------------------------------------------------

def cmd_pmp_dump(a) -> None:
    col = read_pmp(a.path, strict=not a.lenient)
    vals = col.values[: a.limit] if a.limit else col.values
    res = {"file": os.path.basename(a.path), "type": f"0x{col.type:02x} {PmpType(col.type).name}",
           "count": len(col), "values": vals}
    if col.type is PmpType.DOUBLE and a.dates:
        res["dates"] = [variant_to_datetime(v).isoformat() for v in vals]
    _out(res)


def cmd_pmp_tables(a) -> None:
    _out(discover_tables(a.directory))


def cmd_pmp_table(a) -> None:
    cols = a.columns.split(",") if a.columns else None
    t = PmpTable.open(a.directory, a.table, strict=not a.lenient, columns=cols)
    names = list(t.columns)
    if a.format == "csv":
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(["row"] + names)
        for i in range(len(t)):
            w.writerow([i] + [t.get(i, n, "") for n in names])
    else:
        for i in range(len(t)):
            print(json.dumps({"row": i, **t.row(i)}, ensure_ascii=False, default=str))


# -- thumbindex / caches -----------------------------------------------------

def cmd_thumbindex(a) -> None:
    ti = ThumbIndex.read(a.path, strict=not a.lenient)
    rows = []
    for i, e in enumerate(ti):
        rows.append({"slot": i, "name": e.name, "path": ti.full_path(i), "type": e.type, "type_name": e.type_name,
                     "size": e.size, "created": filetime_to_datetime(e.created).isoformat() if e.created else None,
                     "modified": filetime_to_datetime(e.modified).isoformat() if e.modified else None,
                     "dirty": e.dirty, "valid": e.valid, "parent": None if e.parent == 0xFFFFFFFF else e.parent})
    _out(rows if not a.summary else {"entries": len(rows), "files": sum(1 for r in rows if r["type_name"] not in ("folder", "empty", "face-template", "broken-folder"))})


def cmd_thumbs_extract(a) -> None:
    store = ThumbStore.open(a.directory, a.cache)
    slot = a.slot
    if a.path:
        ti = ThumbIndex.read(os.path.join(a.directory, "thumbindex.db"))
        slot = ti.find(a.path)
        if slot is None:
            sys.exit(f"path not found in thumbindex.db: {a.path}")
    blob = store.blob(slot)
    if blob is None:
        sys.exit(f"slot {slot} is empty in cache {a.cache}")
    with open(a.output, "wb") as fh:
        fh.write(blob)
    print(f"wrote {len(blob)} bytes for slot {slot} to {a.output}")


def cmd_thumbs_export(a) -> None:
    store = ThumbStore.open(a.directory, a.cache)
    os.makedirs(a.output, exist_ok=True)
    n = 0
    skipped = 0
    for slot in store.used():
        data = store.jpeg(slot)
        if data is None:  # stale slot, or a non-JPEG store such as albums
            skipped += 1
            continue
        with open(os.path.join(a.output, f"{slot:010d}.jpg"), "wb") as fh:
            fh.write(data)
        n += 1
    print(f"exported {n} blobs to {a.output}" + (f" (skipped {skipped} slots that are not valid JPEGs)" if skipped else ""))


# -- db ----------------------------------------------------------------------

def cmd_db_images(a) -> None:
    db = PicasaDb.open(a.directory)
    for rec in db.images():
        print(json.dumps({"slot": rec.slot, "path": rec.path, "type": rec.entry.type_name, "size": rec.entry.size,
                          **{k: v for k, v in rec.data.items() if k in a.columns.split(",")}}, ensure_ascii=False, default=str))


def cmd_faces(a) -> None:
    db = PicasaDb.open(a.directory)
    regions = db.face_regions(tuple(a.source.split(",")))
    if a.csv:
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(["slot", "path", "person", "source", "left", "top", "right", "bottom"])
        for r in regions:
            w.writerow([r.slot, r.path, r.person, r.source, *r.rect.normalized()])
    else:
        _out([{"slot": r.slot, "path": r.path, "person": r.person, "source": r.source, "rect64": r.rect.format(),
               "normalized": list(r.rect.normalized())} for r in regions])


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="picasa-legacy", description=__doc__.split("\n\n")[0])
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(path: str, fn, help: str):
        sp = sub.add_parser(path, help=help)
        sp.set_defaults(fn=fn)
        return sp

    s = add("rect64-decode", cmd_rect64_decode, "decode rect64(...) or hex into fractions/pixels")
    s.add_argument("value")
    s.add_argument("--size", help="image size WxH to also print pixels")
    s = add("rect64-encode", cmd_rect64_encode, "encode left top right bottom (fractions 0..1, or pixels with --size)")
    for n in ("left", "top", "right", "bottom"):
        s.add_argument(n, type=float)
    s.add_argument("--size")

    s = add("ini-show", cmd_ini_show, "dump a .picasa.ini as JSON")
    s.add_argument("path")
    s = add("ini-photos", cmd_ini_photos, "typed per-photo summary of a .picasa.ini")
    s.add_argument("path")
    s.add_argument("--contacts", help="contacts.xml to resolve face names")
    s = add("ini-get", cmd_ini_get, "print one value")
    s.add_argument("path"); s.add_argument("section"); s.add_argument("key")
    s = add("ini-set", cmd_ini_set, "set one value in place (lossless)")
    s.add_argument("path"); s.add_argument("section"); s.add_argument("key"); s.add_argument("value")
    s = add("filters-parse", cmd_filters, "tokenise a filters= value")
    s.add_argument("value")

    s = add("pmp-dump", cmd_pmp_dump, "decode one .pmp column file")
    s.add_argument("path"); s.add_argument("--limit", type=int); s.add_argument("--lenient", action="store_true")
    s.add_argument("--dates", action="store_true", help="also decode DOUBLE columns as variant-time dates")
    s = add("pmp-tables", cmd_pmp_tables, "list tables and columns in a db3 directory")
    s.add_argument("directory")
    s = add("pmp-table", cmd_pmp_table, "dump a whole table (JSON lines or CSV)")
    s.add_argument("directory"); s.add_argument("table"); s.add_argument("--columns")
    s.add_argument("--format", choices=["jsonl", "csv"], default="jsonl"); s.add_argument("--lenient", action="store_true")

    s = add("thumbindex", cmd_thumbindex, "dump thumbindex.db")
    s.add_argument("path"); s.add_argument("--lenient", action="store_true"); s.add_argument("--summary", action="store_true")
    s = add("thumbs-extract", cmd_thumbs_extract, "extract one cached JPEG by slot or by full path")
    s.add_argument("directory"); s.add_argument("cache", help="thumbs2 | thumbs | bigthumbs | previews")
    s.add_argument("-o", "--output", required=True)
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--slot", type=int); g.add_argument("--path", help="full Windows path as stored in thumbindex.db")
    s = add("thumbs-export", cmd_thumbs_export, "export every blob of a cache as <slot>.jpg")
    s.add_argument("directory"); s.add_argument("cache"); s.add_argument("output")

    s = add("db-images", cmd_db_images, "list images known to a db3 directory (JSON lines)")
    s.add_argument("directory"); s.add_argument("--columns", default="width,height,caption")
    s = add("faces", cmd_faces, "list face regions found in a db3 directory")
    s.add_argument("directory"); s.add_argument("--csv", action="store_true")
    s.add_argument("--source", default="deferredregion,facerect", help="comma list of deferredregion,deferredface,facerect")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        args.fn(args)
    except (PicasaError, OSError, ValueError, OverflowError, ZeroDivisionError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
