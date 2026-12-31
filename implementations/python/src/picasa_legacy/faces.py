"""Face regions as stored in ``faces=`` (``.picasa.ini``) and ``deferredregion``/``deferredface`` (PMP).

Syntax: ``rect64(<hex>),<id>;rect64(<hex>),<id>;...``

* ``<id>`` in ``.picasa.ini`` is a 16-hex-digit contact id (the key of an entry
  in ``[Contacts2]``/``contacts.xml``).
* ``ffffffffffffffff`` marks a face the user **ignored** (:data:`IGNORED`); it is
  not a contact. (Older community notes read it as "suggested, unconfirmed";
  a live measurement on Picasa 3.9.141 contradicts that.) ``0`` is a legacy
  "no person" value. Faces that are detected but neither named nor ignored are
  not written at all.
* In the PMP column ``deferredregion`` the id is the person's plain-text name
  instead; in ``deferredface`` it is a hashed id like in the ini.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import List

from .errors import FormatError
from .rect64 import Rect64

IGNORED = "ffffffffffffffff"
_ENTRY = re.compile(r"^\s*rect64\(\s*([0-9a-fA-F]{1,16})\s*\)\s*,(.*)$", re.DOTALL)


@dataclass(frozen=True)
class Face:
    rect: Rect64
    contact: str  # contact id (ini) or person name (deferredregion)

    @property
    def ignored(self) -> bool:
        return self.contact.lower() == IGNORED

    @property
    def has_person(self) -> bool:
        """True when ``contact`` is a real contact id / person name."""
        return not self.ignored and self.contact not in ("", "0")

    def format(self) -> str:
        return f"{self.rect.format()},{self.contact}"


def parse_faces(text: str) -> List[Face]:
    """Parse a ``faces=`` value. Empty input gives ``[]``; malformed entries raise."""
    faces: List[Face] = []
    for part in text.split(";"):
        if not part.strip():
            continue
        m = _ENTRY.match(part)
        if not m:
            raise FormatError(f"bad face entry: {part!r}")
        faces.append(Face(Rect64.from_int(int(m.group(1), 16)), m.group(2)))
    return faces


def format_faces(faces: List[Face]) -> str:
    return ";".join(f.format() for f in faces)
