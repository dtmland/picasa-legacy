"""Date/time encodings used by Picasa.

* **Variant time** (OLE automation date): a ``double`` counting days since
  1899-12-30 00:00; the fraction is the time of day. Used by PMP ``double``
  columns (type ``0x02``) and by the ``date=`` key of ``.picasa.ini``.
  Values carry no time zone (local time of the machine that wrote them).
* **FILETIME**: unsigned 64-bit count of 100 ns ticks since 1601-01-01 UTC.
  Used inside ``thumbindex.db`` entries.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

VARIANT_EPOCH = datetime(1899, 12, 30)
FILETIME_EPOCH = datetime(1601, 1, 1, tzinfo=timezone.utc)
_TICKS_PER_SECOND = 10_000_000


def variant_to_datetime(days: float) -> datetime:
    """Convert a variant-time double to a naive :class:`datetime`.

    Negative values are interpreted linearly (``epoch + days``). Real Picasa
    data never contains dates before 1903.
    """
    try:
        return VARIANT_EPOCH + timedelta(microseconds=round(days * 86_400_000_000))
    except (OverflowError, ValueError):
        raise ValueError(f"variant time {days!r} is outside the supported date range") from None


def datetime_to_variant(dt: datetime) -> float:
    """Inverse of :func:`variant_to_datetime` (time zone information is dropped)."""
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    delta = dt - VARIANT_EPOCH
    return (delta.days * 86_400_000_000 + delta.seconds * 1_000_000 + delta.microseconds) / 86_400_000_000


def format_variant(days: float, decimals: int = 6) -> str:
    """Format as written in ``.picasa.ini`` (``date=28653.387326``)."""
    return f"{days:.{decimals}f}"


def filetime_to_datetime(ft: int) -> datetime:
    """Convert a FILETIME to an aware UTC :class:`datetime` (microsecond precision)."""
    try:
        return FILETIME_EPOCH + timedelta(microseconds=ft // 10)
    except OverflowError:
        raise ValueError(f"FILETIME {ft} is outside the supported date range") from None


def datetime_to_filetime(dt: datetime) -> int:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    delta = dt - FILETIME_EPOCH
    return (delta.days * 86_400 + delta.seconds) * _TICKS_PER_SECOND + delta.microseconds * 10
