"""picasa_legacy – read and write the file formats of the legacy Google Picasa.

Modules
-------
``rect64``      packed relative rectangles (crop boxes, faces)
``timeutil``    variant-time and FILETIME conversion
``ini``         lossless ``.picasa.ini`` document model
``picasaini``   typed accessors over ``.picasa.ini``
``filters``     the ``filters=`` / ``redo=`` edit chain
``faces``       ``faces=`` regions
``contacts``    ``contacts.xml``
``pmp``         ``.pmp`` column files and tables
``thumbindex``  ``thumbindex.db`` path index
``thumbcache``  ``*_index.db`` / ``*_0.db`` thumbnail caches
``db``          joins all of the above for a ``db3`` directory
"""

from .contacts import Contact, Contacts
from .db import FaceRegion, ImageRecord, PicasaDb
from .errors import FormatError, MagicError, PicasaError, TruncatedError
from .faces import IGNORED, Face, format_faces, parse_faces
from .filters import FilterChain, FilterStep
from .ini import IniDocument, IniSection
from .picasaini import Album, PhotoEntry, PicasaIni
from .pmp import PmpColumn, PmpTable, PmpType, dumps_pmp, parse_pmp, read_pmp, write_pmp
from .rect64 import Rect64, parse_rect64
from .thumbcache import SlotIndex, ThumbStore, thumb_checksum, write_store
from .thumbindex import ThumbIndex, ThumbIndexEntry
from .timeutil import (
    datetime_to_filetime,
    datetime_to_variant,
    filetime_to_datetime,
    variant_to_datetime,
)

__version__ = "0.1.0"

__all__ = [
    "Album", "Contact", "Contacts", "Face", "FaceRegion", "FilterChain", "FilterStep", "FormatError",
    "ImageRecord", "IniDocument", "IniSection", "MagicError", "PhotoEntry", "PicasaDb", "PicasaError",
    "PicasaIni", "PmpColumn", "PmpTable", "PmpType", "Rect64", "SlotIndex", "ThumbIndex",
    "ThumbIndexEntry", "ThumbStore", "TruncatedError", "IGNORED", "datetime_to_filetime",
    "datetime_to_variant", "dumps_pmp", "filetime_to_datetime", "format_faces", "parse_faces",
    "parse_pmp", "parse_rect64", "read_pmp", "thumb_checksum", "variant_to_datetime", "write_pmp",
    "write_store",
]
