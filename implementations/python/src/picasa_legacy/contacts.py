"""``contacts.xml`` – Picasa's list of named people.

Observed shape (Picasa 3.x, local contacts)::

    <contacts>
      <contact id="16hexdigits" name="First Last" display="Nickname"
               modified_time="2011-12-12T15:09:12+01:00" local_contact="1">
        <subject user="" sync_enabled="0"/>
      </contact>
    </contacts>

The file is optional; many installations never create it. The same id → name
mapping also lives in the ``[Contacts2]`` section of every ``.picasa.ini``
(``id=Name;;``) and in the ``albumdata`` PMP table.
"""

from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Union

from ._io import atomic_write_bytes

PathLike = Union[str, "os.PathLike[str]"]


@dataclass
class Contact:
    id: str
    name: str = ""
    display: str = ""
    modified_time: str = ""
    local_contact: Optional[bool] = None
    attributes: Dict[str, str] = field(default_factory=dict)  # every attribute, as read
    children: List[ET.Element] = field(default_factory=list)  # e.g. <subject .../>


class Contacts:
    def __init__(self, contacts: Optional[List[Contact]] = None):
        self.contacts: List[Contact] = list(contacts or [])

    def __iter__(self):
        return iter(self.contacts)

    def __len__(self) -> int:
        return len(self.contacts)

    def by_id(self) -> Dict[str, Contact]:
        return {c.id: c for c in self.contacts}

    def name_of(self, contact_id: str, default: str = "unknown") -> str:
        c = self.by_id().get(contact_id)
        return c.name if c and c.name else default

    @classmethod
    def parse(cls, data: Union[bytes, str]) -> "Contacts":
        root = ET.fromstring(data)
        out = []
        for el in root.iter("contact"):
            attrs = dict(el.attrib)
            lc = attrs.get("local_contact")
            out.append(
                Contact(
                    id=attrs.get("id", ""),
                    name=attrs.get("name", ""),
                    display=attrs.get("display", ""),
                    modified_time=attrs.get("modified_time", ""),
                    local_contact=None if lc is None else lc == "1",
                    attributes=attrs,
                    children=list(el),
                )
            )
        return cls(out)

    @classmethod
    def load(cls, path: PathLike) -> "Contacts":
        with open(path, "rb") as fh:
            return cls.parse(fh.read())

    def to_element(self) -> ET.Element:
        root = ET.Element("contacts")
        for c in self.contacts:
            attrs = dict(c.attributes)
            attrs["id"] = c.id
            for k, v in (("name", c.name), ("display", c.display), ("modified_time", c.modified_time)):
                if v or k in attrs:
                    attrs[k] = v
            if c.local_contact is not None:
                attrs["local_contact"] = "1" if c.local_contact else "0"
            el = ET.SubElement(root, "contact", attrs)
            el.extend(c.children)
        return root

    def dumps(self) -> bytes:
        root = self.to_element()
        ET.indent(root, space="  ") if hasattr(ET, "indent") else None
        return b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="utf-8") + b"\n"

    def save(self, path: PathLike) -> None:
        atomic_write_bytes(path, self.dumps())
