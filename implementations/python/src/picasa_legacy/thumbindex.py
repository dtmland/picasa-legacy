"""Reader and writer for ``thumbindex.db`` – Picasa's path index.

``thumbindex.db`` assigns a *slot number* to every file and folder Picasa knows
about. The slot number is also the row number in every ``imagedata_*.pmp``
column and the slot in the thumbnail caches. Layout (little-endian)::

    uint32  magic = 0x40466666       (bytes 66 66 46 40; float32 3.1)
    uint32  count
    count × entry:
        char[]  name           NUL-terminated, UTF-8. Files: file name only.
                               Folders: full path ending in a backslash.
        uint64  created        FILETIME
        uint64  modified       FILETIME (file's last-write time at scan time)
        uint32  size           file size in bytes
        uint32  type           detected format code (see TYPE_NAMES)
        uint8   dirty
        uint8   valid
        uint32  parent         slot of the parent folder, 0xFFFFFFFF = none

The 30 bytes after the name are therefore a fixed-size tail.

See ``docs/storage/thumbindex-db.md``.
"""

from __future__ import annotations

import ntpath
import os
import struct
from dataclasses import dataclass
from datetime import datetime
from typing import Iterator, List, Optional, Tuple, Union

from ._io import atomic_write_bytes
from .errors import FormatError, MagicError, TruncatedError
from .timeutil import filetime_to_datetime

MAGIC = 0x40466666
NO_PARENT = 0xFFFFFFFF
_HEADER = struct.Struct("<II")
_TAIL = struct.Struct("<QQIIBBI")  # 30 bytes

# Detected-format codes seen in real catalogues (content based, not by extension).
TYPE_EMPTY = 0
TYPE_FOLDER = 1
TYPE_JPEG = 2
TYPE_GIF = 3
TYPE_BMP = 6
TYPE_PSD = 7
TYPE_AVI = 8
TYPE_MPEG4 = 10  # .mp4 / .mov / .mpg / .mts
TYPE_WMV = 11
TYPE_ASF = 12
TYPE_TIFF = 13
TYPE_PNG = 14
TYPE_RAW = 18
TYPE_TGA = 22
TYPE_BROKEN_FOLDER = 5
TYPE_WEBP = 31
TYPE_FACE_TEMPLATE = 1001

TYPE_NAMES = {
    0: "empty", 1: "folder", 2: "jpeg", 3: "gif", 5: "broken-folder", 6: "bmp", 7: "psd",
    8: "avi", 10: "mpeg4/mpg/mts", 11: "wmv", 12: "asf", 13: "tiff", 14: "png",
    18: "raw", 22: "tga", 25: "structural", 31: "webp", 1001: "face-template",
}

# Entries whose stored name is already a complete path (or is not a file at all).
SELF_CONTAINED_TYPES = frozenset({1, 5, 25, 1001})


@dataclass
class ThumbIndexEntry:
    name: str = ""
    created: int = 0  # FILETIME
    modified: int = 0  # FILETIME
    size: int = 0
    type: int = 0
    dirty: int = 0
    valid: int = 0
    parent: int = NO_PARENT

    @property
    def is_empty(self) -> bool:
        """Free slot (a deleted file/folder leaves an empty entry behind)."""
        return self.name == ""

    @property
    def is_folder(self) -> bool:
        return self.type in (TYPE_FOLDER, TYPE_BROKEN_FOLDER)

    @property
    def is_file(self) -> bool:
        return not self.is_empty and self.type not in SELF_CONTAINED_TYPES

    @property
    def created_dt(self) -> datetime:
        return filetime_to_datetime(self.created)

    @property
    def modified_dt(self) -> datetime:
        return filetime_to_datetime(self.modified)

    @property
    def type_name(self) -> str:
        return TYPE_NAMES.get(self.type, f"type-{self.type}")


class ThumbIndex:
    """All entries of one ``thumbindex.db``; list index == slot number."""

    def __init__(self, entries: Optional[List[ThumbIndexEntry]] = None):
        self.entries: List[ThumbIndexEntry] = list(entries or [])

    def __len__(self) -> int:
        return len(self.entries)

    def __getitem__(self, i: int) -> ThumbIndexEntry:
        return self.entries[i]

    def __iter__(self) -> Iterator[ThumbIndexEntry]:
        return iter(self.entries)

    # -- parsing -----------------------------------------------------------
    @classmethod
    def parse(cls, data: bytes, *, strict: bool = True) -> "ThumbIndex":
        if len(data) < _HEADER.size:
            raise TruncatedError("thumbindex.db shorter than its 8-byte header")
        magic, count = _HEADER.unpack_from(data, 0)
        if magic != MAGIC:
            raise MagicError(f"thumbindex.db: bad magic {magic:#010x}, expected {MAGIC:#010x}")
        pos = _HEADER.size
        entries: List[ThumbIndexEntry] = []
        for n in range(count):
            end = data.find(b"\x00", pos)
            if end < 0 or end + 1 + _TAIL.size > len(data):
                if strict:
                    raise TruncatedError(f"thumbindex.db: entry {n} of {count} is cut off")
                break
            name = data[pos:end].decode("utf-8", "surrogateescape")
            created, modified, size, typ, dirty, valid, parent = _TAIL.unpack_from(data, end + 1)
            entries.append(ThumbIndexEntry(name, created, modified, size, typ, dirty, valid, parent))
            pos = end + 1 + _TAIL.size
        if strict and pos != len(data):
            raise FormatError(f"thumbindex.db: {len(data) - pos} unexpected trailing bytes")
        return cls(entries)

    @classmethod
    def read(cls, path: Union[str, "os.PathLike[str]"], *, strict: bool = True) -> "ThumbIndex":
        with open(path, "rb") as fh:
            return cls.parse(fh.read(), strict=strict)

    # -- writing -----------------------------------------------------------
    def dumps(self) -> bytes:
        out = bytearray(_HEADER.pack(MAGIC, len(self.entries)))
        for n, e in enumerate(self.entries):
            out += e.name.encode("utf-8", "surrogateescape") + b"\x00"
            try:
                out += _TAIL.pack(e.created, e.modified, e.size, e.type, e.dirty, e.valid, e.parent)
            except struct.error as exc:
                raise FormatError(f"thumbindex entry {n}: field out of range: {exc}") from None
        return bytes(out)

    def write(self, path: Union[str, "os.PathLike[str]"]) -> None:
        atomic_write_bytes(path, self.dumps())

    # -- path resolution ---------------------------------------------------
    def parent_of(self, i: int) -> Optional[int]:
        """Slot of the parent folder of entry ``i`` or ``None``.

        Face-template entries (type 1001) never have a parent; a parent index
        outside the table is treated as "no parent" instead of raising.
        """
        e = self.entries[i]
        if e.type == TYPE_FACE_TEMPLATE or e.parent == NO_PARENT:
            return None
        if e.parent >= len(self.entries):
            return None
        return e.parent

    def reference_target(self, i: int) -> Optional[int]:
        """Slot of the real image that face/reference row ``i`` points at, or ``None``.

        PicasaDBReader and picasa3meta call these *reference rows*: no usable name
        (empty, or type 1001) and a pointer field that is the row of a real image.
        The pointer is validated: it must be in range and refer to a real file.
        """
        e = self.entries[i]
        if not (e.name == "" or e.type == TYPE_FACE_TEMPLATE) or e.parent == NO_PARENT:
            return None
        if e.parent >= len(self.entries) or not self.entries[e.parent].is_file:
            return None
        return e.parent

    def full_path(self, i: int) -> str:
        """Windows-style full path of entry ``i`` (``folder + name`` for files)."""
        e = self.entries[i]
        if e.valid == 0 or e.type in SELF_CONTAINED_TYPES:
            return e.name
        p = self.parent_of(i)
        if p is None or self.entries[p].type == TYPE_EMPTY:
            return e.name
        return self.entries[p].name + e.name

    def files(self) -> Iterator[Tuple[int, str, ThumbIndexEntry]]:
        """Yield ``(slot, full_path, entry)`` for every real file entry."""
        for i, e in enumerate(self.entries):
            if e.is_file and e.parent != NO_PARENT:
                yield i, self.full_path(i), e

    def folders(self) -> Iterator[Tuple[int, ThumbIndexEntry]]:
        for i, e in enumerate(self.entries):
            if e.is_folder and not e.is_empty:
                yield i, e

    def find(self, path: str, *, ignore_case: bool = True) -> Optional[int]:
        """Slot of the file with this full (Windows-style) path, or ``None``."""
        norm = (lambda s: s.replace("/", "\\").lower()) if ignore_case else (lambda s: s.replace("/", "\\"))
        want = norm(path)
        for i, _full, _e in self.files():
            if norm(_full) == want:
                return i
        return None

    def build_lookup(self, *, ignore_case: bool = True) -> dict:
        """Dict ``normalised full path -> slot`` for repeated lookups."""
        norm = (lambda s: s.lower()) if ignore_case else (lambda s: s)
        return {norm(full): i for i, full, _ in self.files()}

    def remap(self, old_prefix: str, new_prefix: str, *, ignore_case: bool = True) -> int:
        """Rewrite folder entries starting with ``old_prefix`` (for moved libraries).

        Returns the number of folders changed. Only folder entries store full
        paths, so only they are touched.
        """
        n = 0
        for e in self.entries:
            if e.is_folder and not e.is_empty:
                head = e.name[: len(old_prefix)]
                if (head.lower() == old_prefix.lower()) if ignore_case else (head == old_prefix):
                    e.name = new_prefix + e.name[len(old_prefix):]
                    n += 1
        return n


def split_windows_path(path: str) -> Tuple[str, str]:
    """Split ``C:\\Pics\\a.jpg`` into ``("C:\\Pics\\", "a.jpg")`` like the index stores it."""
    head, tail = ntpath.split(path)
    if head and not head.endswith("\\"):
        head += "\\"
    return head, tail
