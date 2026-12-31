"""High-level, read-only access to a Picasa ``db3`` directory.

A ``db3`` directory (``%LocalAppData%\\Google\\Picasa2\\db3`` on Windows) holds
``thumbindex.db`` (slot -> path), the PMP column files of the ``imagedata``,
``albumdata`` and ``catdata`` tables, and the thumbnail caches. Row *n* of
``imagedata`` describes slot *n* of ``thumbindex.db``.

This module joins them. Column semantics are documented in
``docs/storage/pmp-tables.md``; anything marked "single source" there is
equally tentative here.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, Iterator, List, Optional, Tuple

from .faces import parse_faces
from .pmp import PmpTable, discover_tables
from .rect64 import Rect64
from .thumbcache import ThumbStore
from .thumbindex import NO_PARENT, ThumbIndex, ThumbIndexEntry

FACE_ALBUM_PREFIX = "]facealbum:"


@dataclass
class ImageRecord:
    slot: int
    path: str
    entry: ThumbIndexEntry
    data: Dict[str, Any]  # that slot's imagedata row (only columns that have a value)


@dataclass
class FaceRegion:
    slot: int  # slot of the image the face is in
    path: str
    rect: Rect64
    person: str  # person name, contact id or "" when unknown (see ``source``)
    source: str  # "deferredregion" | "deferredface" | "facerect"


class PicasaDb:
    """Lazy view over one ``db3`` directory."""

    def __init__(self, directory: str, *, strict: bool = False):
        self.directory = os.fspath(directory)
        self.strict = strict
        self._tables: Dict[str, PmpTable] = {}
        ti_path = self._find("thumbindex.db")
        self.thumbindex: Optional[ThumbIndex] = ThumbIndex.read(ti_path, strict=strict) if ti_path else None

    @classmethod
    def open(cls, directory: str, *, strict: bool = False) -> "PicasaDb":
        if not os.path.isdir(directory):
            raise FileNotFoundError(directory)
        return cls(directory, strict=strict)

    # -- low level ---------------------------------------------------------
    def _find(self, filename: str) -> Optional[str]:
        for fn in os.listdir(self.directory):
            if fn.lower() == filename.lower():
                return os.path.join(self.directory, fn)
        return None

    def table_names(self) -> List[str]:
        return sorted(discover_tables(self.directory))

    def table(self, name: str) -> PmpTable:
        if name not in self._tables:
            self._tables[name] = PmpTable.open(self.directory, name, strict=self.strict)
        return self._tables[name]

    def has_table(self, name: str) -> bool:
        return name.lower() in {t.lower() for t in discover_tables(self.directory)}

    def cache(self, name: str) -> ThumbStore:
        """Open a thumbnail cache (``thumbs``, ``thumbs2``, ``bigthumbs``, ``previews`` …)."""
        return ThumbStore.open(self.directory, name)

    # -- images ------------------------------------------------------------
    def images(self) -> Iterator[ImageRecord]:
        if self.thumbindex is None:
            raise FileNotFoundError("thumbindex.db not found in " + self.directory)
        img = self.table("imagedata") if self.has_table("imagedata") else PmpTable("imagedata")
        for slot, path, entry in self.thumbindex.files():
            yield ImageRecord(slot, path, entry, img.row(slot))

    # -- people ------------------------------------------------------------
    def people(self) -> Dict[str, str]:
        """Face-album id -> person name, from ``albumdata`` rows whose token is ``]facealbum:<id>``."""
        if not self.has_table("albumdata"):
            return {}
        t = self.table("albumdata")
        out: Dict[str, str] = {}
        tokens = t.columns.get("token")
        names = t.columns.get("name")
        if not tokens:
            return out
        for row, tok in enumerate(tokens.values):
            if tok.startswith(FACE_ALBUM_PREFIX):
                out[tok[len(FACE_ALBUM_PREFIX):]] = names.get(row, "") if names else ""
        return out

    def face_regions(self, sources: Tuple[str, ...] = ("deferredregion", "facerect")) -> List[FaceRegion]:
        """Faces found in the database.

        * ``deferredregion`` – string column ``rect64(hex),Name;…`` (named faces).
        * ``deferredface`` – like above but the second field is a hashed contact id.
        * ``facerect`` – one rectangle per row; ``0``/``1`` mean "none". The person is
          ``personalbumid`` looked up in :meth:`people`. Face (reference) rows have an
          empty name or type 1001; their ``thumbindex`` pointer is the real image.
        """
        if self.thumbindex is None or not self.has_table("imagedata"):
            return []
        ti, img = self.thumbindex, self.table("imagedata")
        out: List[FaceRegion] = []

        for source in ("deferredregion", "deferredface"):
            col = img.columns.get(source)
            if source in sources and col:
                for slot, text in enumerate(col.values):
                    if not text or slot >= len(ti) or not ti[slot].is_file:
                        continue
                    try:
                        faces = parse_faces(text)
                    except Exception:
                        continue
                    for f in faces:
                        out.append(FaceRegion(slot, ti.full_path(slot), f.rect, f.contact, source))

        if "facerect" in sources and "facerect" in img.columns:
            people = self.people()
            rects = img.columns["facerect"]
            albums = img.columns.get("personalbumid")
            for slot, value in enumerate(rects.values):
                if value <= 1 or slot >= len(ti):
                    continue
                if ti[slot].is_file:
                    target = slot
                else:
                    target = ti.reference_target(slot)  # face row pointing at the real image
                    if target is None:
                        continue
                pid = albums.get(slot, 0) if albums else 0
                person = people.get(str(pid), "") if pid else ""
                out.append(FaceRegion(target, ti.full_path(target), Rect64.from_int(value), person, "facerect"))
        return out
