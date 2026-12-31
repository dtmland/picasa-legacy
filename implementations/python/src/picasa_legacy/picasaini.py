"""Typed access to a ``.picasa.ini`` file.

:class:`PicasaIni` wraps a lossless :class:`~picasa_legacy.ini.IniDocument`;
reading never changes the file, and setting a property edits only that key.

Key names and meanings are documented in ``docs/storage/picasa-ini.md``.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Iterator, List, Optional, Tuple, Union

from .faces import Face, format_faces, parse_faces
from .filters import FilterChain
from .ini import IniDocument, IniSection, PathLike
from .rect64 import Rect64
from .timeutil import format_variant, variant_to_datetime

RESERVED_SECTIONS = frozenset({"Picasa", "Contacts", "Contacts2", "encoding", "photoid", "(null)"})
ALBUM_PREFIX = ".album:"
_ROTATE = re.compile(r"^\s*rotate\(\s*(-?\d+)\s*\)\s*$")
_FLIPPED = re.compile(r"^\s*flipped\(\s*(\d+)\s*\)\s*$")


def _is_photo_section(name: Optional[str]) -> bool:
    return name is not None and name not in RESERVED_SECTIONS and not name.startswith(ALBUM_PREFIX)


class _Bound:
    """Base for views over one :class:`IniSection` (created on demand)."""

    def __init__(self, doc: IniDocument, name: str, section: Optional[IniSection]):
        self._doc = doc
        self._name = name
        self._section = section

    def _get(self, key: str) -> Optional[str]:
        return self._section.get(key) if self._section else None

    def _put(self, key: str, value: Optional[str]) -> None:
        if value is None:
            if self._section:
                self._section.delete(key)
            return
        if self._section is None:
            self._section = self._doc.ensure_section(self._name)
        self._section.set(key, value)

    @property
    def exists(self) -> bool:
        return self._section is not None

    def raw(self) -> Dict[str, str]:
        """All keys/values of the section (last wins)."""
        return self._section.to_dict() if self._section else {}


class FolderInfo(_Bound):
    """The ``[Picasa]`` section: folder-wide properties."""

    name = property(lambda s: s._get("name"), lambda s, v: s._put("name", v))
    category = property(lambda s: s._get("category"), lambda s, v: s._put("category", v))
    p2category = property(lambda s: s._get("P2category"), lambda s, v: s._put("P2category", v))
    description = property(lambda s: s._get("description"), lambda s, v: s._put("description", v))
    location = property(lambda s: s._get("location"), lambda s, v: s._put("location", v))
    link = property(lambda s: s._get("link"), lambda s, v: s._put("link", v))

    @property
    def date(self) -> Optional[datetime]:
        """Folder date. Stored as variant time (``date=40788.407998``)."""
        raw = self._get("date")
        if raw is None:
            return None
        try:
            return variant_to_datetime(float(raw))
        except ValueError:
            return None

    @date.setter
    def date(self, value: Optional[datetime]) -> None:
        from .timeutil import datetime_to_variant

        self._put("date", None if value is None else format_variant(datetime_to_variant(value)))


class PhotoEntry(_Bound):
    """The ``[<file name>]`` section of one photo or video."""

    @property
    def filename(self) -> str:
        return self._name

    # -- simple text keys --------------------------------------------------
    caption = property(lambda s: s._get("caption"), lambda s, v: s._put("caption", v))
    backuphash = property(lambda s: s._get("backuphash"), lambda s, v: s._put("backuphash", None if v is None else str(v)))
    originhash = property(lambda s: s._get("originhash"), lambda s, v: s._put("originhash", v))
    moddate = property(lambda s: s._get("moddate"), lambda s, v: s._put("moddate", v))

    @property
    def star(self) -> bool:
        return (self._get("star") or "").lower() == "yes"

    @star.setter
    def star(self, value: bool) -> None:
        self._put("star", "yes" if value else None)

    # -- lists -------------------------------------------------------------
    @property
    def keywords(self) -> List[str]:
        v = self._get("keywords")
        return [k for k in v.split(",") if k] if v else []

    @keywords.setter
    def keywords(self, values: Optional[List[str]]) -> None:
        self._put("keywords", ",".join(values) if values else None)

    @property
    def albums(self) -> List[str]:
        """Album tokens this photo belongs to (see ``[.album:<token>]``)."""
        v = self._get("albums")
        return [a for a in v.split(",") if a] if v else []

    @albums.setter
    def albums(self, tokens: Optional[List[str]]) -> None:
        self._put("albums", ",".join(tokens) if tokens else None)

    # -- structured keys ---------------------------------------------------
    @property
    def faces(self) -> List[Face]:
        v = self._get("faces")
        return parse_faces(v) if v else []

    @faces.setter
    def faces(self, faces: Optional[List[Face]]) -> None:
        self._put("faces", format_faces(faces) if faces else None)

    @property
    def crop(self) -> Optional[Rect64]:
        v = self._get("crop")
        return Rect64.parse(v) if v else None

    @crop.setter
    def crop(self, rect: Optional[Rect64]) -> None:
        self._put("crop", None if rect is None else rect.format())

    @property
    def filters(self) -> FilterChain:
        return FilterChain.parse(self._get("filters") or "")

    @filters.setter
    def filters(self, chain: Optional[FilterChain]) -> None:
        text = chain.format() if chain else ""
        self._put("filters", text or None)

    @property
    def redo(self) -> FilterChain:
        return FilterChain.parse(self._get("redo") or "")

    @property
    def rotate(self) -> Optional[int]:
        """Quarter turns from ``rotate=rotate(n)`` (``None`` if absent/unparseable)."""
        v = self._get("rotate")
        m = _ROTATE.match(v) if v else None
        return int(m.group(1)) if m else None

    @rotate.setter
    def rotate(self, quarter_turns: Optional[int]) -> None:
        self._put("rotate", None if quarter_turns is None else f"rotate({quarter_turns})")

    @property
    def flipped(self) -> Optional[int]:
        """Bit mask from ``flipped=flipped(n)``: 1 = horizontal, 2 = vertical (``None`` if absent)."""
        v = self._get("flipped")
        m = _FLIPPED.match(v) if v else None
        return int(m.group(1)) if m else None

    @flipped.setter
    def flipped(self, mask: Optional[int]) -> None:
        self._put("flipped", None if not mask else f"flipped({mask})")

    @property
    def geotag(self) -> Optional[Tuple[float, float]]:
        """``(latitude, longitude)`` from ``geotag=lat,lon``."""
        v = self._get("geotag")
        if not v:
            return None
        try:
            lat, lon = v.split(",")
            return float(lat), float(lon)
        except ValueError:
            return None

    @geotag.setter
    def geotag(self, value: Optional[Tuple[float, float]]) -> None:
        self._put("geotag", None if value is None else f"{value[0]:.6f},{value[1]:.6f}")

    @property
    def width(self) -> Optional[int]:
        v = self._get("width")
        return int(v) if v and v.isdigit() else None

    @property
    def height(self) -> Optional[int]:
        v = self._get("height")
        return int(v) if v and v.isdigit() else None


@dataclass
class Album:
    token: str
    name: str = ""
    description: str = ""
    date: str = ""  # ISO-8601 string as stored
    location: str = ""


class PicasaIni:
    """A ``.picasa.ini`` file with typed accessors."""

    def __init__(self, doc: Optional[IniDocument] = None):
        self.doc = doc if doc is not None else IniDocument()

    @classmethod
    def load(cls, path: PathLike, encoding: Optional[str] = None) -> "PicasaIni":
        return cls(IniDocument.load(path, encoding))

    @classmethod
    def parse(cls, text: str) -> "PicasaIni":
        return cls(IniDocument.parse(text))

    def save(self, path: PathLike) -> None:
        self.doc.save(path)

    def dumps(self) -> str:
        return self.doc.dumps()

    # -- folder ------------------------------------------------------------
    @property
    def folder(self) -> FolderInfo:
        return FolderInfo(self.doc, "Picasa", self.doc.section("Picasa"))

    # -- photos ------------------------------------------------------------
    def photo_names(self) -> List[str]:
        return [n for n in self.doc.section_names() if _is_photo_section(n)]

    def photo(self, filename: str, create: bool = False, ignore_case: bool = True) -> Optional[PhotoEntry]:
        """Entry for ``filename``; exact match first, then case-insensitive (Windows names)."""
        if not _is_photo_section(filename):
            raise ValueError(f"{filename!r} collides with a reserved section name")
        sec = self.doc.section(filename)
        if sec is None and ignore_case:
            sec = self.doc.section(filename, ignore_case=True)
        if sec is None:
            if not create:
                return None
            sec = self.doc.ensure_section(filename)
        return PhotoEntry(self.doc, sec.name or filename, sec)

    def photos(self) -> Iterator[PhotoEntry]:
        for n in self.photo_names():
            yield PhotoEntry(self.doc, n, self.doc.section(n))

    def remove_photo(self, filename: str) -> bool:
        return self.doc.remove_section(filename) > 0

    def rename_photo(self, old: str, new: str) -> bool:
        sec = self.doc.section(old)
        if sec is None:
            return False
        sec.rename(new)
        return True

    # -- albums & contacts -------------------------------------------------
    def albums(self) -> Dict[str, Album]:
        out: Dict[str, Album] = {}
        for sec in self.doc:
            if sec.name and sec.name.startswith(ALBUM_PREFIX):
                token = sec.get("token") or sec.name[len(ALBUM_PREFIX):]
                out[token] = Album(
                    token,
                    sec.get("name") or "",
                    sec.get("description") or "",
                    sec.get("date") or "",
                    sec.get("location") or "",
                )
        return out

    def contacts2(self) -> Dict[str, str]:
        """``[Contacts2]``: contact id -> display name (the part before the first ``;``)."""
        sec = self.doc.section("Contacts2")
        out: Dict[str, str] = {}
        if sec:
            for k, v in sec.items():
                out[k] = v.split(";", 1)[0]
        return out

    def contacts_legacy(self) -> Dict[str, str]:
        """``[Contacts]``: contact id -> raw value (``<user>_lh,<id>``)."""
        sec = self.doc.section("Contacts")
        return dict(sec.items()) if sec else {}
