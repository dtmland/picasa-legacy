"""``rect64`` – Picasa's packed relative rectangle.

A ``rect64`` is a 64-bit integer written as lower-case hex *without leading
zeros*, usually wrapped as ``rect64(<hex>)``. The 64 bits hold four 16-bit
unsigned integers, most significant first::

    bits 63..48  left      bits 47..32  top
    bits 31..16  right     bits 15..0   bottom

Each component is a fraction of the image width (left/right) or height
(top/bottom): ``fraction = value / 65535``. Dividing by 65535 (not 65536)
maps ``ffff`` to exactly 1.0, so a full-width crop is stored as ``…ffff``.

See ``docs/storage/data-encodings.md``.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass
from typing import Tuple

from .errors import FormatError

MAX_COMPONENT = 0xFFFF
_RE = re.compile(
    r"^\s*(?:rect64\(\s*(?P<wrapped>[0-9a-fA-F]{1,16})\s*\)|(?P<bare>[0-9a-fA-F]{1,16}))\s*$"
)


@dataclass(frozen=True)
class Rect64:
    """Four 16-bit components in Picasa's raw units (0..65535)."""

    left: int
    top: int
    right: int
    bottom: int

    def __post_init__(self) -> None:
        for name in ("left", "top", "right", "bottom"):
            v = getattr(self, name)
            if not 0 <= v <= MAX_COMPONENT:
                raise ValueError(f"{name}={v} outside 0..65535")

    # -- (de)serialisation -------------------------------------------------
    @classmethod
    def from_int(cls, value: int) -> "Rect64":
        if not 0 <= value < 1 << 64:
            raise ValueError("rect64 value must fit in 64 bits")
        return cls(
            (value >> 48) & 0xFFFF,
            (value >> 32) & 0xFFFF,
            (value >> 16) & 0xFFFF,
            value & 0xFFFF,
        )

    @classmethod
    def parse(cls, text: str) -> "Rect64":
        """Parse ``rect64(5bf05d4f9bcfad1)`` or a bare hex string.

        Short strings are left-padded with zeros to 16 digits, because Picasa
        strips leading zeros when it writes the value.
        """
        m = _RE.match(text)
        if not m:
            raise FormatError(f"not a rect64 value: {text!r}")
        digits = m.group("wrapped") or m.group("bare")
        return cls.from_int(int(digits, 16))

    def to_int(self) -> int:
        return (self.left << 48) | (self.top << 32) | (self.right << 16) | self.bottom

    def to_hex(self, pad: bool = False) -> str:
        """Hex digits as Picasa writes them (no leading zeros) or 16 digits if ``pad``."""
        return f"{self.to_int():016x}" if pad else f"{self.to_int():x}"

    def format(self, pad: bool = False) -> str:
        return f"rect64({self.to_hex(pad)})"

    __str__ = format

    # -- geometry ----------------------------------------------------------
    @classmethod
    def from_normalized(cls, left: float, top: float, right: float, bottom: float) -> "Rect64":
        def q(v: float) -> int:
            return min(MAX_COMPONENT, max(0, int(round(v * MAX_COMPONENT))))

        return cls(q(left), q(top), q(right), q(bottom))

    def normalized(self) -> Tuple[float, float, float, float]:
        """(left, top, right, bottom) as fractions in 0..1."""
        m = float(MAX_COMPONENT)
        return (self.left / m, self.top / m, self.right / m, self.bottom / m)

    def to_pixels(self, width: int, height: int, rounding: str = "round") -> Tuple[int, int, int, int]:
        """(x1, y1, x2, y2) in pixels for an image of ``width`` × ``height``.

        ``rounding`` is ``"round"`` (nearest), ``"floor"`` (what PicasaDBReader
        does) or ``"ceil"``.
        """
        fn = {"round": lambda v: int(math.floor(v + 0.5)), "floor": math.floor, "ceil": math.ceil}[rounding]
        l, t, r, b = self.normalized()
        return (fn(l * width), fn(t * height), fn(r * width), fn(b * height))

    @classmethod
    def from_pixels(cls, x1: int, y1: int, x2: int, y2: int, width: int, height: int) -> "Rect64":
        return cls.from_normalized(x1 / width, y1 / height, x2 / width, y2 / height)

    @property
    def is_full(self) -> bool:
        return (self.left, self.top, self.right, self.bottom) == (0, 0, MAX_COMPONENT, MAX_COMPONENT)


def parse_rect64(text: str) -> Rect64:
    return Rect64.parse(text)
