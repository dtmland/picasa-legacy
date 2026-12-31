"""The ``filters=`` / ``redo=`` edit chain.

A chain is a ``;``-separated list of steps; each step is ``name=arg1,arg2,...``.
The first argument is nearly always the literal ``1`` (the step is enabled)::

    filters=crop64=1,45930000ba03defe;enhance=1;finetune2=1,0.333333,0.176842,0.193684,00000000,0.000000;

Picasa writes a trailing ``;``. The chain is applied in order. This module only
tokenises and re-serialises; it deliberately does not interpret the arguments
(see ``docs/storage/filters-reference.md`` for what each filter's arguments mean).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator, List, Optional

from .rect64 import Rect64


@dataclass
class FilterStep:
    name: str
    args: List[str] = field(default_factory=list)

    @classmethod
    def parse(cls, text: str) -> "FilterStep":
        name, _, rest = text.partition("=")
        return cls(name, rest.split(",") if rest != "" else [])

    def format(self) -> str:
        return f"{self.name}={','.join(self.args)}" if self.args else self.name

    __str__ = format

    @property
    def enabled(self) -> bool:
        return not self.args or self.args[0] != "0"

    def floats(self) -> List[float]:
        """Arguments after the enable flag that parse as numbers (others skipped)."""
        out = []
        for a in self.args[1:]:
            try:
                out.append(float(a))
            except ValueError:
                pass
        return out

    def crop_rect(self) -> Optional[Rect64]:
        """For ``crop64`` steps: the crop rectangle."""
        if self.name == "crop64" and len(self.args) >= 2:
            return Rect64.parse(self.args[1])
        return None


@dataclass
class FilterChain:
    steps: List[FilterStep] = field(default_factory=list)
    trailing_semicolon: bool = True

    @classmethod
    def parse(cls, text: str) -> "FilterChain":
        text = text.strip()
        trailing = text.endswith(";") or not text
        steps = [FilterStep.parse(p) for p in text.split(";") if p != ""]
        return cls(steps, trailing)

    def format(self) -> str:
        if not self.steps:
            return ""
        body = ";".join(s.format() for s in self.steps)
        return body + (";" if self.trailing_semicolon else "")

    __str__ = format

    def __iter__(self) -> Iterator[FilterStep]:
        return iter(self.steps)

    def __len__(self) -> int:
        return len(self.steps)

    def find(self, name: str) -> Optional[FilterStep]:
        """Last step with this name (a later duplicate overrides)."""
        for s in reversed(self.steps):
            if s.name == name:
                return s
        return None

    def names(self) -> List[str]:
        return [s.name for s in self.steps]

    def append(self, step: "FilterStep | str") -> None:
        self.steps.append(step if isinstance(step, FilterStep) else FilterStep.parse(step))

    def remove(self, name: str) -> int:
        before = len(self.steps)
        self.steps = [s for s in self.steps if s.name != name]
        return before - len(self.steps)

    @property
    def crop(self) -> Optional[Rect64]:
        s = self.find("crop64")
        return s.crop_rect() if s else None
