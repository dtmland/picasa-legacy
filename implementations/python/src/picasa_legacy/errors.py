"""Exceptions raised by picasa_legacy."""

from __future__ import annotations


class PicasaError(Exception):
    """Base class for all errors raised by this package."""


class FormatError(PicasaError):
    """A file does not follow the format it claims to be."""


class MagicError(FormatError):
    """A magic number / constant in a binary header has an unexpected value."""


class TruncatedError(FormatError):
    """A binary file ends before the data its header promises."""
