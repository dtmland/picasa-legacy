"""Lossless model of a ``.picasa.ini`` file.

The parser keeps every line exactly as it was read (including unknown keys,
odd spacing, blank lines, comments and the line-ending style), so a file that
is loaded and saved without edits is byte-identical, and edits touch only the
lines they change. This is the safe way to modify files that another program
(Picasa) also writes.

Grammar (see ``docs/storage/picasa-ini.md``)::

    file     = { line }
    section  = "[" name "]"            ; name may contain "]" – the *last* "]" closes it
    entry    = key "=" value           ; split at the FIRST "="; no trimming
    other    = blank / comment / unparseable line (kept verbatim)

Library conventions where the format is silent: duplicate section names are
all kept; :meth:`IniDocument.section` returns the first, while within a
section the *last* occurrence of a key wins on lookup and is the one
modified by :meth:`IniSection.set`.
"""

from __future__ import annotations

import codecs
import os
from dataclasses import dataclass
from typing import Iterator, List, Optional, Tuple, Union

from ._io import atomic_write_bytes
from .errors import FormatError

PathLike = Union[str, "os.PathLike[str]"]
DEFAULT_NEWLINE = "\r\n"


@dataclass
class IniLine:
    kind: str  # "section" | "kv" | "blank" | "other"
    text: str  # the line without its end-of-line characters
    eol: str  # "\r\n", "\n", "\r" or "" (last line without terminator)
    key: str = ""
    value: str = ""

    @classmethod
    def parse(cls, text: str, eol: str) -> "IniLine":
        stripped = text.strip()
        if not stripped:
            return cls("blank", text, eol)
        if stripped.startswith("[") and stripped.endswith("]") and len(stripped) >= 2:
            return cls("section", text, eol, key=stripped[1:-1])
        if stripped[0] in ";#":
            return cls("other", text, eol)
        i = text.find("=")
        if i > 0:
            return cls("kv", text, eol, key=text[:i], value=text[i + 1:])
        return cls("other", text, eol)

    def render(self) -> str:
        return self.text + self.eol

    def set_value(self, value: str) -> None:
        self.value = value
        self.text = f"{self.key}={value}"


class IniSection:
    """A section: an optional header line plus the lines below it."""

    def __init__(self, name: Optional[str], lines: Optional[List[IniLine]] = None, eol: str = DEFAULT_NEWLINE):
        self.name = name  # None for text before the first header
        self.lines: List[IniLine] = lines if lines is not None else []
        self.eol = eol
        if name is not None and not self.lines:
            self.lines.append(IniLine("section", f"[{name}]", eol, key=name))

    # -- reading -----------------------------------------------------------
    def items(self) -> List[Tuple[str, str]]:
        return [(l.key, l.value) for l in self.lines if l.kind == "kv"]

    def keys(self) -> List[str]:
        return [l.key for l in self.lines if l.kind == "kv"]

    def get_all(self, key: str, ignore_case: bool = True) -> List[str]:
        k = key.lower() if ignore_case else key
        return [l.value for l in self.lines if l.kind == "kv" and (l.key.lower() if ignore_case else l.key) == k]

    def get(self, key: str, default: Optional[str] = None, ignore_case: bool = True) -> Optional[str]:
        vals = self.get_all(key, ignore_case)
        return vals[-1] if vals else default

    def __contains__(self, key: str) -> bool:
        return bool(self.get_all(key))

    def __len__(self) -> int:
        return len(self.keys())

    def to_dict(self) -> dict:
        d: dict = {}
        for k, v in self.items():
            d[k] = v  # last wins
        return d

    # -- editing -----------------------------------------------------------
    def set(self, key: str, value: str) -> None:
        """Set ``key`` to ``value``.

        Keys match case-insensitively (as Picasa's own serialiser does); the
        last occurrence is modified, keeping its original spelling, because
        readers report the last duplicate. A missing key is appended.
        """
        if "\n" in value or "\r" in value or "\n" in key or "\r" in key:
            raise ValueError("keys and values must not contain line breaks")
        if "=" in key or not key:
            raise ValueError("invalid key")
        for l in reversed(self.lines):
            if l.kind == "kv" and l.key.lower() == key.lower():
                l.set_value(value)
                return
        new = IniLine("kv", f"{key}={value}", self.eol, key=key, value=value)
        # insert after the last non-blank line of the section
        idx = len(self.lines)
        while idx > 1 and self.lines[idx - 1].kind == "blank":
            idx -= 1
        if idx > 0 and not self.lines[idx - 1].eol:
            self.lines[idx - 1].eol = self.eol  # previous last line lacked a terminator
        self.lines.insert(idx, new)

    def delete(self, key: str) -> int:
        """Remove every line for ``key``; returns how many were removed."""
        before = len(self.lines)
        self.lines = [l for l in self.lines if not (l.kind == "kv" and l.key.lower() == key.lower())]
        return before - len(self.lines)

    def rename(self, new_name: str) -> None:
        if self.name is None:
            raise ValueError("cannot rename the pre-section block")
        self.name = new_name
        hdr = self.lines[0]
        hdr.key = new_name
        lead = hdr.text[: len(hdr.text) - len(hdr.text.lstrip())]
        hdr.text = f"{lead}[{new_name}]"

    def is_empty(self) -> bool:
        return not any(l.kind in ("kv", "other") for l in self.lines[1 if self.name is not None else 0:])

    def render(self) -> str:
        return "".join(l.render() for l in self.lines)


class IniDocument:
    """A whole ``.picasa.ini`` file."""

    def __init__(self, sections: Optional[List[IniSection]] = None, *, encoding: str = "utf-8",
                 bom: bool = False, newline: str = DEFAULT_NEWLINE):
        self.sections: List[IniSection] = sections or []
        self.encoding = encoding
        self.bom = bom
        self.newline = newline

    # -- parsing -----------------------------------------------------------
    @classmethod
    def parse(cls, text: str, **kwargs) -> "IniDocument":
        lines: List[IniLine] = []
        counts = {"\r\n": 0, "\n": 0, "\r": 0}
        i, n = 0, len(text)
        while i < n:
            j = i
            while j < n and text[j] not in "\r\n":
                j += 1
            if j < n and text[j] == "\r" and j + 1 < n and text[j + 1] == "\n":
                eol = "\r\n"
            elif j < n:
                eol = text[j]
            else:
                eol = ""
            if eol:
                counts[eol] += 1
            lines.append(IniLine.parse(text[i:j], eol))
            i = j + len(eol)
        newline = kwargs.pop("newline", None) or (max(counts, key=counts.get) if any(counts.values()) else DEFAULT_NEWLINE)
        doc = cls(newline=newline, **kwargs)
        current: Optional[IniSection] = None
        for l in lines:
            if l.kind == "section":
                current = IniSection(l.key, [l], newline)
                doc.sections.append(current)
            else:
                if current is None:
                    current = IniSection(None, [], newline)
                    doc.sections.append(current)
                current.lines.append(l)
        return doc

    @classmethod
    def from_bytes(cls, data: bytes, encoding: Optional[str] = None) -> "IniDocument":
        """Decode with BOM detection; undecodable bytes survive a round trip."""
        bom = False
        enc = encoding
        if data.startswith(codecs.BOM_UTF8):
            data, bom, enc = data[len(codecs.BOM_UTF8):], True, enc or "utf-8"
        elif data.startswith(codecs.BOM_UTF16_LE):
            data, bom, enc = data[2:], True, enc or "utf-16-le"
        elif data.startswith(codecs.BOM_UTF16_BE):
            data, bom, enc = data[2:], True, enc or "utf-16-be"
        enc = enc or "utf-8"
        try:
            text = data.decode(enc, "surrogateescape")
        except UnicodeDecodeError as exc:  # e.g. an odd number of bytes in UTF-16
            raise FormatError(f"cannot decode ini file as {enc}: {exc}") from None
        return cls.parse(text, encoding=enc, bom=bom)

    @classmethod
    def load(cls, path: PathLike, encoding: Optional[str] = None) -> "IniDocument":
        with open(path, "rb") as fh:
            return cls.from_bytes(fh.read(), encoding)

    # -- output ------------------------------------------------------------
    def dumps(self) -> str:
        return "".join(s.render() for s in self.sections)

    def to_bytes(self) -> bytes:
        body = self.dumps().encode(self.encoding, "surrogateescape")
        if self.bom:
            try:
                codec = codecs.lookup(self.encoding).name
            except LookupError:
                codec = ""
            body = {"utf-8": codecs.BOM_UTF8, "utf-16-le": codecs.BOM_UTF16_LE,
                    "utf-16-be": codecs.BOM_UTF16_BE}.get(codec, b"") + body
        return body

    def save(self, path: PathLike) -> None:
        """Write atomically (temp file + rename) so Picasa never sees a half-written file."""
        atomic_write_bytes(path, self.to_bytes())

    # -- navigation --------------------------------------------------------
    def section_names(self) -> List[str]:
        return [s.name for s in self.sections if s.name is not None]

    def sections_named(self, name: str, ignore_case: bool = False) -> List[IniSection]:
        k = name.lower() if ignore_case else name
        return [s for s in self.sections if s.name is not None and (s.name.lower() if ignore_case else s.name) == k]

    def section(self, name: str, ignore_case: bool = False) -> Optional[IniSection]:
        found = self.sections_named(name, ignore_case)
        return found[0] if found else None

    def __contains__(self, name: str) -> bool:
        return self.section(name) is not None

    def __iter__(self) -> Iterator[IniSection]:
        return iter(s for s in self.sections if s.name is not None)

    def lookup(self, name: str) -> Optional[IniSection]:
        """Find a section by name: exact match first, then case-insensitively.

        Photo sections are named after files on a case-insensitive file system.
        """
        return self.section(name) or self.section(name, ignore_case=True)

    def get(self, section: str, key: str, default: Optional[str] = None) -> Optional[str]:
        s = self.lookup(section)
        return default if s is None else s.get(key, default)

    def set(self, section: str, key: str, value: str) -> None:
        self.ensure_section(section).set(key, value)

    def ensure_section(self, name: str) -> IniSection:
        s = self.lookup(name)
        if s is None:
            if self.sections and self.sections[-1].lines and not self.sections[-1].lines[-1].eol:
                self.sections[-1].lines[-1].eol = self.newline
            s = IniSection(name, eol=self.newline)
            self.sections.append(s)
        return s

    def remove_section(self, name: str) -> int:
        before = len(self.sections)
        self.sections = [s for s in self.sections if s.name != name]
        return before - len(self.sections)

    def prune_empty(self) -> int:
        """Drop sections with a header but no entries."""
        before = len(self.sections)
        self.sections = [s for s in self.sections if s.name is None or not s.is_empty()]
        return before - len(self.sections)

    def to_dict(self) -> dict:
        return {s.name: s.to_dict() for s in self.sections if s.name is not None}
