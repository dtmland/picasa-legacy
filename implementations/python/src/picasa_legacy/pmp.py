"""Reader and writer for Picasa ``.pmp`` column files.

Each logical table of Picasa's central database (``imagedata``, ``albumdata``,
``catdata`` …) is stored as one file per column, ``<table>_<column>.pmp``. A
file is a 20-byte header followed by ``count`` densely packed values.

Header (all little-endian)::

    offset size  field
    0      4     magic        0x3FCCCCCD  (bytes CD CC CC 3F; float32 1.6)
    4      2     type         value type 0..7
    6      2     constant     0x1332
    8      4     constant     0x00000002
    12     2     type         repeated, must equal the first
    14     2     constant     0x1332
    16     4     count        number of values

Value types: see :class:`PmpType`. Row *n* of a table is value *n* of every
column file; columns of one table may have different lengths (missing = unset).

See ``docs/storage/pmp-format.md``.
"""

from __future__ import annotations

import os
import re
import struct
from dataclasses import dataclass, field
from enum import IntEnum
from typing import Any, Dict, Iterator, List, Optional, Sequence, Union

from ._io import atomic_write_bytes
from .errors import FormatError, MagicError, TruncatedError

MAGIC = 0x3FCCCCCD
CONST_1332 = 0x1332
CONST_2 = 0x00000002
HEADER_SIZE = 20
_HEADER = struct.Struct("<IHHIHHI")
MARKER_BYTES = struct.pack("<I", MAGIC)  # the 4-byte `<table>_0` table-marker file


class PmpType(IntEnum):
    """Column value types.

    ``0x03`` and ``0x07`` are *signed* according to the binary analysis cited in
    the docs; older readers treated them as unsigned. Use ``signed=False`` in
    :func:`parse_pmp` to get the old behaviour.
    """

    STRING = 0x00  # NUL-terminated string
    UINT32 = 0x01
    DOUBLE = 0x02  # float64, usually an OLE variant-time date
    INT8 = 0x03
    UINT64 = 0x04
    UINT16 = 0x05
    CSTRING = 0x06  # NUL-terminated string; content is a comma separated list
    INT32 = 0x07


_FIXED = {
    PmpType.UINT32: ("I", 4),
    PmpType.DOUBLE: ("d", 8),
    PmpType.INT8: ("b", 1),
    PmpType.UINT64: ("Q", 8),
    PmpType.UINT16: ("H", 2),
    PmpType.INT32: ("i", 4),
}
_UNSIGNED_COMPAT = {PmpType.INT8: ("B", 1), PmpType.INT32: ("I", 4)}
_STRING_TYPES = (PmpType.STRING, PmpType.CSTRING)


@dataclass
class PmpColumn:
    """One decoded ``.pmp`` file."""

    type: PmpType
    values: List[Any] = field(default_factory=list)
    name: str = ""
    truncated: bool = False  # set by lenient reads of damaged files

    def __len__(self) -> int:
        return len(self.values)

    def __getitem__(self, i: int) -> Any:
        return self.values[i]

    def get(self, i: int, default: Any = None) -> Any:
        """Value of row ``i`` or ``default`` when the column is shorter."""
        return self.values[i] if 0 <= i < len(self.values) else default

    def datetimes(self):
        """Decode a DOUBLE column as naive datetimes (variant time)."""
        from .timeutil import variant_to_datetime

        if self.type is not PmpType.DOUBLE:
            raise TypeError("only DOUBLE columns hold variant-time dates")
        return [variant_to_datetime(v) for v in self.values]


def is_marker(data: bytes) -> bool:
    """True for the 4-byte marker file (``catdata_0``) that identifies a table."""
    return data == MARKER_BYTES


def parse_pmp(data: bytes, *, strict: bool = True, signed: bool = True, name: str = "") -> PmpColumn:
    """Decode the bytes of a ``.pmp`` file.

    ``strict`` raises on truncation or trailing bytes; otherwise a truncated
    file yields the values that are present and ``column.truncated`` is set.
    """
    if len(data) < HEADER_SIZE:
        raise TruncatedError(f"{name or 'pmp'}: {len(data)} bytes is shorter than the 20-byte header")
    magic, t1, c1, c2, t2, c4, count = _HEADER.unpack_from(data, 0)
    if magic != MAGIC:
        raise MagicError(f"{name or 'pmp'}: bad magic {magic:#010x}, expected {MAGIC:#010x}")
    if c1 != CONST_1332 or c4 != CONST_1332:
        raise MagicError(f"{name or 'pmp'}: bad 0x1332 constant ({c1:#06x}, {c4:#06x})")
    if c2 != CONST_2:
        raise MagicError(f"{name or 'pmp'}: bad constant {c2:#010x}, expected 0x00000002")
    if t1 != t2:
        raise FormatError(f"{name or 'pmp'}: type fields differ ({t1:#x} vs {t2:#x})")
    try:
        ptype = PmpType(t1)
    except ValueError:
        raise FormatError(f"{name or 'pmp'}: unknown column type {t1:#x}") from None

    col = PmpColumn(ptype, name=name)
    body = memoryview(data)[HEADER_SIZE:]

    if ptype in _STRING_TYPES:
        pos = 0
        values: List[str] = []
        raw = bytes(body)
        while len(values) < count:
            end = raw.find(b"\x00", pos)
            if end < 0:
                col.truncated = True
                break
            values.append(raw[pos:end].decode("utf-8", "surrogateescape"))
            pos = end + 1
        col.values = values
        trailing = len(raw) - pos if not col.truncated else 0
    else:
        fmt, size = _UNSIGNED_COMPAT[ptype] if (not signed and ptype in _UNSIGNED_COMPAT) else _FIXED[ptype]
        available = len(body) // size
        n = min(count, available)
        col.values = list(struct.unpack_from(f"<{n}{fmt}", body, 0)) if n else []
        col.truncated = n < count
        trailing = len(body) - n * size if not col.truncated else len(body) - count * size

    if strict:
        if col.truncated:
            raise TruncatedError(f"{name or 'pmp'}: header promises {count} values but only {len(col.values)} are present")
        if trailing:
            raise FormatError(f"{name or 'pmp'}: {trailing} unexpected trailing bytes")
    return col


def read_pmp(path: Union[str, "os.PathLike[str]"], *, strict: bool = True, signed: bool = True) -> PmpColumn:
    with open(path, "rb") as fh:
        data = fh.read()
    return parse_pmp(data, strict=strict, signed=signed, name=os.path.basename(os.fspath(path)))


def dumps_pmp(column: PmpColumn) -> bytes:
    """Serialise a column. ``loads(dumps(x)) == x`` and files read from disk round-trip bit-exactly."""
    ptype = PmpType(column.type)
    out = bytearray(_HEADER.pack(MAGIC, ptype, CONST_1332, CONST_2, ptype, CONST_1332, len(column.values)))
    if ptype in _STRING_TYPES:
        for s in column.values:
            out += str(s).encode("utf-8", "surrogateescape") + b"\x00"
    else:
        fmt, _ = _FIXED[ptype]
        values = column.values
        if ptype in _UNSIGNED_COMPAT:
            # columns read with signed=False hold values in [2^(n-1), 2^n): fold them back
            half = 1 << (8 * struct.calcsize(fmt) - 1)
            values = [v - 2 * half if half <= v < 2 * half else v for v in values]
        try:
            out += struct.pack(f"<{len(values)}{fmt}", *values)
        except struct.error as exc:
            raise ValueError(f"value out of range for {ptype.name}: {exc}") from None
    return bytes(out)


def write_pmp(path: Union[str, "os.PathLike[str]"], column: PmpColumn) -> None:
    atomic_write_bytes(path, dumps_pmp(column))


# ---------------------------------------------------------------------------
# Tables
# ---------------------------------------------------------------------------

_PMP_NAME = re.compile(r"^(?P<table>[^_]+)_(?P<column>.+)\.pmp$", re.IGNORECASE)


def discover_tables(directory: Union[str, "os.PathLike[str]"]) -> Dict[str, List[str]]:
    """Map table name -> sorted column names found in ``directory``.

    The table name is everything before the first underscore; column names
    may contain underscores (``imagedata_edit_width.pmp``).
    """
    tables: Dict[str, List[str]] = {}
    for fn in sorted(os.listdir(directory)):
        m = _PMP_NAME.match(fn)
        if m:
            tables.setdefault(m.group("table"), []).append(m.group("column"))
    return tables


class PmpTable:
    """A logical table: a set of equally indexed columns."""

    def __init__(self, name: str, columns: Optional[Dict[str, PmpColumn]] = None):
        self.name = name
        self.columns: Dict[str, PmpColumn] = dict(columns or {})

    # -- construction ------------------------------------------------------
    @classmethod
    def open(cls, directory: Union[str, "os.PathLike[str]"], name: str, *, strict: bool = True,
             signed: bool = True, columns: Optional[Sequence[str]] = None) -> "PmpTable":
        """Read ``<name>_*.pmp`` from ``directory`` (optionally only some ``columns``)."""
        found = discover_tables(directory).get(name)
        if found is None:
            # Windows file systems are case-insensitive: retry ignoring case
            lower = {k.lower(): k for k in discover_tables(directory)}
            real = lower.get(name.lower())
            if real is None:
                raise FileNotFoundError(f"no {name}_*.pmp files in {directory}")
            name, found = real, discover_tables(directory)[real]
        table = cls(name)
        for col in found:
            if columns is not None and col not in columns:
                continue
            fn = next(f for f in os.listdir(directory) if f.lower() == f"{name}_{col}.pmp".lower())
            table.columns[col] = read_pmp(os.path.join(directory, fn), strict=strict, signed=signed)
            table.columns[col].name = col
        return table

    # -- access ------------------------------------------------------------
    def __len__(self) -> int:
        """Row count = length of the longest column."""
        return max((len(c) for c in self.columns.values()), default=0)

    def get(self, row: int, column: str, default: Any = None) -> Any:
        col = self.columns.get(column)
        return default if col is None else col.get(row, default)

    def row(self, i: int) -> Dict[str, Any]:
        """All set values of row ``i``; columns shorter than ``i`` are omitted."""
        return {n: c.values[i] for n, c in self.columns.items() if i < len(c.values)}

    def rows(self) -> Iterator[Dict[str, Any]]:
        for i in range(len(self)):
            yield self.row(i)

    # -- output ------------------------------------------------------------
    def save(self, directory: Union[str, "os.PathLike[str]"], marker: bool = True) -> None:
        """Write every column (and the 4-byte ``<table>_0`` marker) into ``directory``."""
        os.makedirs(directory, exist_ok=True)
        for cname, col in self.columns.items():
            write_pmp(os.path.join(directory, f"{self.name}_{cname}.pmp"), col)
        if marker:
            atomic_write_bytes(os.path.join(directory, f"{self.name}_0"), MARKER_BYTES)
