"""Picasa's thumbnail / preview caches (``<name>_index.db`` + ``<name>_0.db``).

Each cache is a pair of files in ``db3/``:

* ``<name>_0.db`` – the data file: the 4-byte magic ``CD CC CC 3F`` followed by
  the blobs (JPEGs; ``albums_0.db`` holds raw BGRA bitmaps instead). The first
  blob therefore sits at offset 4 and an empty store is exactly 4 bytes.
* ``<name>_index.db`` – the index. Little-endian::

      float32  version   = 1.6   (bytes CD CC CC 3F)
      uint32   n0        = 0     (an always-empty first array)
      uint32   n         , uint32 checksum[n]
      uint32   n         , uint32 offset[n]     byte offset into <name>_0.db
      uint32   n         , uint32 size[n]       blob length, 0 = unused slot

  i.e. four ``count + uint32[count]`` arrays; total size ``20 + 12 n`` bytes.

The slot number equals the slot (row) number in ``thumbindex.db``.

See ``docs/storage/thumbnail-cache.md``.
"""

from __future__ import annotations

import os
import struct
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional, Union

from ._io import atomic_write_bytes
from .errors import FormatError, MagicError, TruncatedError

VERSION_BITS = 0x3FCCCCCD  # float32 1.6
DATA_MAGIC = struct.pack("<I", VERSION_BITS)  # the data file starts with the same 4 bytes
SIZE_MASK = 0xFFFFFF  # the size field is 24 bits wide

#: cache name -> (longest-side pixels of the stored JPEGs, role). Values are
#: measured on real catalogues (see docs).
TIERS: Dict[str, Optional[int]] = {
    "thumbs2": 72,
    "thumbs": 144,
    "bigthumbs": 288,
    "previews": 640,
    "albums": None,  # raw BGRA folder covers
    "facetemplatesV2": None,  # 1044-byte face templates
}

PathLike = Union[str, "os.PathLike[str]"]


@dataclass
class SlotIndex:
    """Decoded ``*_index.db``."""

    checksums: List[int] = field(default_factory=list)
    offsets: List[int] = field(default_factory=list)
    sizes: List[int] = field(default_factory=list)
    first_array: List[int] = field(default_factory=list)  # always empty in observed files

    def __len__(self) -> int:
        return len(self.sizes)

    def used(self) -> Iterator[int]:
        """Slots that hold a blob (size > 0). Do not use the checksum for this."""
        return (i for i, s in enumerate(self.sizes) if s > 0)

    @classmethod
    def parse(cls, data: bytes) -> "SlotIndex":
        if len(data) < 8:
            raise TruncatedError("cache index shorter than its 8-byte header")
        (ver,) = struct.unpack_from("<I", data, 0)
        if ver != VERSION_BITS:
            raise MagicError(f"cache index: bad version/magic {ver:#010x}, expected {VERSION_BITS:#010x}")
        pos = 4
        arrays: List[List[int]] = []
        for k in range(4):
            if pos + 4 > len(data):
                raise TruncatedError(f"cache index: array {k} header missing")
            (n,) = struct.unpack_from("<I", data, pos)
            pos += 4
            if pos + 4 * n > len(data):
                raise TruncatedError(f"cache index: array {k} promises {n} items, file too short")
            arrays.append(list(struct.unpack_from(f"<{n}I", data, pos)))
            pos += 4 * n
        if pos != len(data):
            raise FormatError(f"cache index: {len(data) - pos} unexpected trailing bytes")
        first, checks, offs, sizes = arrays
        if not (len(checks) == len(offs) == len(sizes)):
            raise FormatError("cache index: checksum/offset/size arrays differ in length")
        return cls(checks, offs, sizes, first)

    def dumps(self) -> bytes:
        n = len(self.sizes)
        if not (len(self.checksums) == len(self.offsets) == n):
            raise ValueError("checksum/offset/size arrays must have equal length")
        out = bytearray(struct.pack("<I", VERSION_BITS))
        for arr in (self.first_array, self.checksums, self.offsets, self.sizes):
            out += struct.pack(f"<I{len(arr)}I", len(arr), *arr)
        return bytes(out)


class ThumbStore:
    """Random access to the blobs of one cache (read-only)."""

    def __init__(self, index: SlotIndex, data_path: PathLike):
        self.index = index
        self.data_path = os.fspath(data_path)

    @classmethod
    def open(cls, db3_dir: PathLike, name: str) -> "ThumbStore":
        """Open ``<db3_dir>/<name>_index.db`` + ``<name>_0.db``."""
        with open(os.path.join(db3_dir, f"{name}_index.db"), "rb") as fh:
            idx = SlotIndex.parse(fh.read())
        return cls(idx, os.path.join(db3_dir, f"{name}_0.db"))

    def __len__(self) -> int:
        return len(self.index)

    def used(self) -> Iterator[int]:
        return self.index.used()

    def jpeg(self, slot: int) -> Optional[bytes]:
        """Like :meth:`blob` but ``None`` unless the bytes start with ``FF D8`` and end with ``FF D9``."""
        try:
            data = self.blob(slot)
        except TruncatedError:
            return None
        if data is None or not (data[:2] == b"\xff\xd8" and data[-2:] == b"\xff\xd9"):
            return None
        return data

    def blob(self, slot: int) -> Optional[bytes]:
        """Bytes of ``slot`` or ``None`` for an unused / out-of-range slot.

        The size field is 24 bits wide; the upper byte is masked off. Slots can be
        *stale* (their byte range reused by another blob); use :meth:`jpeg` for the
        JPEG tiers to filter those out.
        """
        if not 0 <= slot < len(self.index):
            return None
        off, size = self.index.offsets[slot], self.index.sizes[slot] & SIZE_MASK
        if size == 0:
            return None
        with open(self.data_path, "rb") as fh:
            fh.seek(off)
            data = fh.read(size)
        if len(data) != size:
            raise TruncatedError(f"{self.data_path}: slot {slot} extends past end of file")
        return data


def write_store(db3_dir: PathLike, name: str, blobs: Dict[int, bytes], slot_count: int,
                checksums: Optional[Dict[int, int]] = None) -> None:
    """Write a fresh ``<name>_0.db`` / ``<name>_index.db`` pair.

    ``blobs`` maps slot -> bytes (JPEG data). The data file starts with the 4-byte
    magic and the first blob is stored at offset 4. Unused slots get offset 0,
    size 0. ``checksums`` maps slot -> 32-bit staleness stamp (see
    :func:`thumb_checksum`); missing entries are written as 0. Both files are
    replaced atomically, data file first.
    """
    checksums = checksums or {}
    idx = SlotIndex([0] * slot_count, [0] * slot_count, [0] * slot_count)
    data = bytearray(DATA_MAGIC)
    for slot in sorted(blobs):
        if not 0 <= slot < slot_count:
            raise ValueError(f"slot {slot} outside 0..{slot_count - 1}")
        b = blobs[slot]
        if len(b) >= 1 << 24:
            raise ValueError("blob >= 16 MiB cannot be stored (size field is 24 bits wide)")
        idx.offsets[slot] = len(data)
        idx.sizes[slot] = len(b)
        idx.checksums[slot] = checksums.get(slot, 0)
        data += b
    index_bytes = idx.dumps()
    os.makedirs(db3_dir, exist_ok=True)
    atomic_write_bytes(os.path.join(db3_dir, f"{name}_0.db"), bytes(data))
    atomic_write_bytes(os.path.join(db3_dir, f"{name}_index.db"), index_bytes)


# ---------------------------------------------------------------------------
# Staleness checksum ("mode 1")
# ---------------------------------------------------------------------------

def _js_hash(data: bytes, h: int = 0x12345678) -> int:
    """Picasa's string hash: case-folds ASCII, uses *signed* bytes, 32-bit."""
    for c in data:
        if 0x41 <= c <= 0x5A:
            c += 0x20
        if c >= 0x80:
            c -= 256
        h = (h ^ (((h << 5) & 0xFFFFFFFF) + c + (h >> 2))) & 0xFFFFFFFF
    return h


def _rol32(v: int, n: int) -> int:
    v &= 0xFFFFFFFF
    return ((v << n) | (v >> (32 - n))) & 0xFFFFFFFF


def thumb_checksum(parent_name: str, name: str, modified_filetime: int, size: int) -> int:
    """Checksum Picasa stores for a cached thumbnail (documented formula, mode 1).

    ``parent_name`` is the folder entry's name (full folder path ending in a
    backslash) and ``name`` the file name; both are hashed in sequence into one
    accumulator. ``modified_filetime`` is the *second* FILETIME of the
    ``thumbindex.db`` entry.

    The formula comes from a single source (binary analysis in the PicasaPy
    docs, confidence ``S``): it reproduced 48 605 of 133 089 live checksums on
    that author's catalogue. Use it to *produce* plausible stamps; do not treat
    a mismatch as proof that a cache entry is invalid.
    """
    h = _js_hash(parent_name.encode("utf-8", "surrogateescape"))
    h = _js_hash(name.encode("utf-8", "surrogateescape"), h)
    base = h % 1_000_231
    lo = modified_filetime & 0xFFFFFFFF
    hi = (modified_filetime >> 32) & 0xFFFFFFFF
    return base ^ _rol32(lo, 13) ^ _rol32(hi, 17) ^ _rol32(size, 18)


def thumb_checksum_time_only(modified_filetime: int) -> int:
    """Checksum "mode 2": second-resolution timestamp stamp without path or size."""
    q = (modified_filetime + 5_000_000) // 10_000_000
    return _rol32(q & 0xFFFFFFFF, 13) ^ _rol32((q >> 32) & 0xFFFFFFFF, 17)
