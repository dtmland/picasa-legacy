#!/usr/bin/env python3
"""Generate the language-neutral JSON test vectors in this directory.

The vectors are the executable companion of the pages under ``docs/storage``.
They are produced with plain ``struct`` and arithmetic – *not* with the
reference library – so an implementation in any language can be checked
against them. Where a vector comes from a published example, ``source`` says
where. Run ``python generate.py`` to regenerate; CI-style check: run
``python generate.py --check`` (fails if the files on disk differ).

Conventions: byte strings are lower-case hex without separators; integers that
exceed 2**53 are written as decimal *strings* so JSON consumers do not lose
precision; times are ISO-8601.
"""

from __future__ import annotations

import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VECTORS = {}


def hexs(b: bytes) -> str:
    return b.hex()


# --------------------------------------------------------------------------
# rect64
# --------------------------------------------------------------------------
VECTORS["rect64.json"] = {
    "description": "Decoding/encoding of rect64 values. Components are left, top, right, bottom (16-bit, big-endian order inside the hex string); fraction = raw / 65535.",
    "divisor": 65535,
    "decode": [
        {"id": "fbuchinger-face", "input": "rect64(3f845bcb59418507)", "hex16": "3f845bcb59418507",
         "raw": [0x3F84, 0x5BCB, 0x5941, 0x8507], "source": "FBU gist (components); divisor per P3M/PDR"},
        {"id": "leading-zero-stripped-15-digits", "input": "rect64(5bf05d4f9bcfad1)", "hex16": "05bf05d4f9bcfad1",
         "raw": [1471, 1492, 63932, 64209], "normalized_6dp": [0.022446, 0.022766, 0.975540, 0.979767],
         "source": "P3M iniinfo.py docstring (cropxy output)"},
        {"id": "leading-zero-stripped-metasave", "input": "rect64(8c20842f6d7fed1)", "hex16": "08c20842f6d7fed1",
         "raw": [2242, 2114, 63191, 65233], "normalized_6dp": [0.034211, 0.032258, 0.964233, 0.995392],
         "source": "MSV README (ini.cropxy output)"},
        {"id": "bare-hex-no-wrapper", "input": "67873bec9e1e933d", "hex16": "67873bec9e1e933d",
         "raw": [26503, 15340, 40478, 37693], "pixels_floor_3264x2448": [1319, 573, 2016, 1407],
         "source": "PDR blog (pixel values); blog's hex column is garbled, the decimal values match"},
        {"id": "full-width-crop", "input": "rect64(7fed0000ffffffff)", "hex16": "7fed0000ffffffff",
         "raw": [0x7FED, 0, 0xFFFF, 0xFFFF], "normalized_right_bottom": [1.0, 1.0], "source": "OVW/FBU sample ini"},
        {"id": "face-from-comment-thread", "input": "rect64(92b80000ffd4b7b3)", "hex16": "92b80000ffd4b7b3",
         "raw": [0x92B8, 0, 0xFFD4, 0xB7B3], "source": "FBU comment thread"},
        {"id": "zero", "input": "rect64(0)", "hex16": "0000000000000000", "raw": [0, 0, 0, 0], "source": "synthetic"},
    ],
    "encode": [
        {"normalized": [0, 0, 1, 1], "hex": "ffffffff", "hex16": "00000000ffffffff"},
        {"raw": [1471, 1492, 63932, 64209], "hex": "5bf05d4f9bcfad1", "hex16": "05bf05d4f9bcfad1"},
        {"normalized": [0.5, 0.5, 0.5, 0.5], "raw": [32768, 32768, 32768, 32768], "hex": "8000800080008000",
         "note": "0.5*65535 = 32767.5; round-half-up and round-half-to-even both give 32768"},
    ],
    "invalid": ["rect64()", "rect64(xyz)", "rect64(10000000000000000)", "", "rect(1234)"],
}

# --------------------------------------------------------------------------
# times
# --------------------------------------------------------------------------
VECTORS["variant_time.json"] = {
    "description": "OLE variant time (days since 1899-12-30) to naive local ISO time.",
    "cases": [
        {"days": 0.0, "iso": "1899-12-30T00:00:00"},
        {"days": 1.0, "iso": "1899-12-31T00:00:00"},
        {"days": 3.25, "iso": "1900-01-02T06:00:00", "source": "SBK blog"},
        {"days": 25569.0, "iso": "1970-01-01T00:00:00", "source": "Unix epoch offset used by SBK/PDR (25569)"},
        {"days": 40909.0, "iso": "2012-01-01T00:00:00", "source": "spreadsheet serial for 2012-01-01"},
        {"days": 40788.407998, "iso": "2011-09-02T09:47:31.027200", "source": "value from P3M iniinfo.py docstring"},
        {"days": 28653.387326, "iso": "1978-06-12T09:17:44.966400", "source": "value from FBU thread"},
    ],
}
VECTORS["filetime.json"] = {
    "description": "FILETIME (100 ns ticks since 1601-01-01 UTC) to ISO UTC.",
    "cases": [
        {"filetime": "0", "iso": "1601-01-01T00:00:00+00:00"},
        {"filetime": "116444736000000000", "iso": "1970-01-01T00:00:00+00:00"},
        {"filetime": "132539328000000000", "iso": "2021-01-01T00:00:00+00:00"},
        {"filetime": "116444736010000000", "iso": "1970-01-01T00:00:01+00:00"},
    ],
}

# --------------------------------------------------------------------------
# PMP
# --------------------------------------------------------------------------
def pmp_bytes(ptype: int, count: int, body: bytes) -> bytes:
    return struct.pack("<IHHIHHI", 0x3FCCCCCD, ptype, 0x1332, 2, ptype, 0x1332, count) + body


def strings(vals) -> bytes:
    return b"".join(v.encode("utf-8") + b"\0" for v in vals)


pmp_cases = []
names = ["Labels", "Projects (internal)", "Folders on Disk", "Ünïcode ✓"]
pmp_cases.append({"id": "string", "type": 0, "hex": hexs(pmp_bytes(0, 4, strings(names))), "values": names,
                  "source": "names from the SBK catdata_name.pmp example"})
pmp_cases.append({"id": "cstring-list", "type": 6, "hex": hexs(pmp_bytes(6, 2, strings(["a,b,c", ""]))), "values": ["a,b,c", ""]})
pmp_cases.append({"id": "uint32", "type": 1, "hex": hexs(pmp_bytes(1, 3, struct.pack("<3I", 0, 1, 4294967295))),
                  "values": [0, 1, 4294967295]})
pmp_cases.append({"id": "double", "type": 2, "hex": hexs(pmp_bytes(2, 2, struct.pack("<2d", 25569.0, 3.25))),
                  "values": [25569.0, 3.25]})
pmp_cases.append({"id": "int8", "type": 3, "hex": hexs(pmp_bytes(3, 3, struct.pack("<3b", -1, 0, 127))),
                  "values": [-1, 0, 127], "values_unsigned_compat": [255, 0, 127],
                  "note": "type 0x03 is signed per binary analysis; older readers treated it as unsigned"})
pmp_cases.append({"id": "uint64", "type": 4, "hex": hexs(pmp_bytes(4, 2, struct.pack("<2Q", 1, 2**64 - 1))),
                  "values": ["1", "18446744073709551615"], "values_are_decimal_strings": True})
pmp_cases.append({"id": "uint16", "type": 5, "hex": hexs(pmp_bytes(5, 2, struct.pack("<2H", 0, 65535))), "values": [0, 65535]})
pmp_cases.append({"id": "int32", "type": 7, "hex": hexs(pmp_bytes(7, 2, struct.pack("<2i", -86, 2147483647))),
                  "values": [-86, 2147483647], "values_unsigned_compat": [4294967210, 2147483647],
                  "note": "0xFFFFFFAA = -86 (an edit_width value seen in the PPY analysis)"})
pmp_cases.append({"id": "empty-uint32", "type": 1, "hex": hexs(pmp_bytes(1, 0, b"")), "values": []})
VECTORS["pmp.json"] = {
    "description": "Complete .pmp files (20-byte header + packed values) and their decoded values.",
    "header": {"magic": "3fcccccd", "const_a": "1332", "const_b": 2, "layout": "<IHHIHHI"},
    "valid": pmp_cases,
    "marker_file_hex": "cdcccc3f",
    "invalid": [
        {"id": "bad-magic", "hex": hexs(b"\0\0\0\0" + pmp_bytes(1, 0, b"")[4:])},
        {"id": "type-mismatch", "hex": hexs(struct.pack("<IHHIHHI", 0x3FCCCCCD, 1, 0x1332, 2, 5, 0x1332, 0))},
        {"id": "unknown-type", "hex": hexs(pmp_bytes(9, 0, b""))},
        {"id": "truncated-values", "hex": hexs(pmp_bytes(1, 3, struct.pack("<2I", 1, 2)))},
        {"id": "trailing-bytes", "hex": hexs(pmp_bytes(1, 1, struct.pack("<2I", 1, 2)))},
        {"id": "unterminated-string", "hex": hexs(pmp_bytes(0, 1, b"abc"))},
        {"id": "short-header", "hex": "cdcccc3f0000"},
    ],
}

# --------------------------------------------------------------------------
# thumbindex.db
# --------------------------------------------------------------------------
FT_2012 = 129_700_000_000_000_000  # arbitrary FILETIME values
TAIL = struct.Struct("<QQIIBBI")


def ti_entry(name, created, modified, size, typ, dirty, valid, parent) -> bytes:
    return name.encode("utf-8") + b"\0" + TAIL.pack(created, modified, size, typ, dirty, valid, parent)


NOPAR = 0xFFFFFFFF
ti_entries = [
    ("C:\\Pictures\\", FT_2012, FT_2012, 0, 1, 0, 1, NOPAR),   # slot 0 folder
    ("a.jpg", FT_2012, FT_2012 + 10_000_000, 12345, 2, 0, 1, 0),  # slot 1
    ("ä.png", FT_2012, FT_2012, 99, 14, 1, 1, 0),                  # slot 2
    ("", 0, 0, 0, 0, 0, 0, NOPAR),                                  # slot 3 free (deleted)
    ("D:\\Archive\\", FT_2012, FT_2012, 0, 1, 0, 1, NOPAR),       # slot 4 folder
    ("clip.mp4", FT_2012, FT_2012, 7, 10, 0, 1, 4),                # slot 5
    ("tpl", 0, 0, 0, 1001, 0, 1, 1),                                # slot 6 face template (parent is NOT a folder)
    ("orphan.jpg", FT_2012, FT_2012, 1, 2, 0, 1, 77),               # slot 7 parent out of range
]
ti_bytes = struct.pack("<II", 0x40466666, len(ti_entries)) + b"".join(ti_entry(*e) for e in ti_entries)
VECTORS["thumbindex.json"] = {
    "description": "thumbindex.db: header (magic 0x40466666 + count) then NUL-terminated name + 30-byte tail per entry.",
    "hex": hexs(ti_bytes),
    "count": len(ti_entries),
    "tail_layout": "<QQIIBBI  created,modified,size,type,dirty,valid,parent",
    "entries": [
        {"slot": i, "name": e[0], "created": str(e[1]), "modified": str(e[2]), "size": e[3], "type": e[4],
         "dirty": e[5], "valid": e[6], "parent": e[7]} for i, e in enumerate(ti_entries)
    ],
    "full_paths": {"0": "C:\\Pictures\\", "1": "C:\\Pictures\\a.jpg", "2": "C:\\Pictures\\ä.png", "3": "",
                   "4": "D:\\Archive\\", "5": "D:\\Archive\\clip.mp4", "6": "tpl", "7": "orphan.jpg"},
    "files": [1, 2, 5, 7],
    "magic_bytes": "66664640",
}

# --------------------------------------------------------------------------
# thumbnail cache
# --------------------------------------------------------------------------
blob1, blob2 = bytes.fromhex("ffd8ffe000104a464946ffd9"), bytes.fromhex("ffd8ffd9")
DATA_MAGIC = bytes.fromhex("cdcccc3f")  # the data file starts with the same 4 bytes as the index
sizes = [0, len(blob1), len(blob2), 4]
offsets = [0, 4, 4 + len(blob1), 5]  # slot 3 is stale: its range overlaps blob1 and is not a JPEG
checks = [0, 0x11223344, 0x55667788, 0x01020304]


def arr(vals) -> bytes:
    return struct.pack(f"<I{len(vals)}I", len(vals), *vals)


index_bytes = struct.pack("<I", 0x3FCCCCCD) + arr([]) + arr(checks) + arr(offsets) + arr(sizes)
VECTORS["thumbcache.json"] = {
    "description": "A *_index.db / *_0.db pair. Index: float32 1.6 version, then four count-prefixed uint32 arrays (empty, checksum, offset, size), size = 20 + 12n. Data file: the same 4 magic bytes, then the blobs (first blob at offset 4). Slot 3 is a stale slot: it has a size but its bytes are not a JPEG.",
    "index_hex": hexs(index_bytes),
    "data_hex": hexs(DATA_MAGIC + blob1 + blob2),
    "slots": [
        {"slot": 0, "used": False}, {"slot": 1, "used": True, "offset": 4, "size": len(blob1), "checksum": 0x11223344,
                                      "blob_hex": hexs(blob1), "valid_jpeg": True},
        {"slot": 2, "used": True, "offset": 4 + len(blob1), "size": len(blob2), "checksum": 0x55667788,
         "blob_hex": hexs(blob2), "valid_jpeg": True},
        {"slot": 3, "used": True, "offset": 5, "size": 4, "checksum": 0x01020304,
         "blob_hex": hexs((DATA_MAGIC + blob1 + blob2)[5:9]), "valid_jpeg": False},
    ],
    "index_size_formula": "20 + 12 * n",
    "invalid": [
        {"id": "bad-version", "index_hex": "00000000" + hexs(index_bytes[4:])},
        {"id": "truncated", "index_hex": hexs(index_bytes[:-4])},
        {"id": "trailing", "index_hex": hexs(index_bytes + b"\0\0\0\0")},
    ],
}


def js_hash(data: bytes, h=0x12345678) -> int:
    for c in data:
        if 65 <= c <= 90:
            c += 32
        if c >= 128:
            c -= 256
        h = (h ^ ((((h << 5) & 0xFFFFFFFF) + c + (h >> 2)) & 0xFFFFFFFF)) & 0xFFFFFFFF
    return h


def rol(v, n):
    v &= 0xFFFFFFFF
    return ((v << n) | (v >> (32 - n))) & 0xFFFFFFFF


def checksum1(parent: str, name: str, mtime: int, size: int) -> int:
    h = js_hash(name.encode(), js_hash(parent.encode()))
    return (h % 1000231) ^ rol(mtime & 0xFFFFFFFF, 13) ^ rol(mtime >> 32, 17) ^ rol(size, 18)


def checksum2(mtime: int) -> int:
    q = (mtime + 5_000_000) // 10_000_000
    return rol(q & 0xFFFFFFFF, 13) ^ rol(q >> 32, 17)


VECTORS["thumb_checksum.json"] = {
    "description": "Thumbnail-cache staleness checksum. Formula from a single source (PPY binary analysis, confidence S); no live-data oracle is available here, so these vectors only pin down the formula as documented (docs/storage/thumbnail-cache.md). Bytes are UTF-8, hashed as SIGNED bytes, ASCII A-Z case-folded.",
    "mode1": [
        {"parent": "", "name": "", "modified_filetime": "0", "size": 0, "checksum": checksum1("", "", 0, 0)},
        {"parent": "C:\\Pictures\\", "name": "a.jpg", "modified_filetime": str(FT_2012), "size": 12345,
         "checksum": checksum1("C:\\Pictures\\", "a.jpg", FT_2012, 12345)},
        {"parent": "C:\\PICTURES\\", "name": "A.JPG", "modified_filetime": str(FT_2012), "size": 12345,
         "checksum": checksum1("C:\\Pictures\\", "a.jpg", FT_2012, 12345), "note": "case-insensitive for ASCII"},
        {"parent": "C:\\Pictures\\", "name": "ä.png", "modified_filetime": str(FT_2012), "size": 99,
         "checksum": checksum1("C:\\Pictures\\", "ä.png", FT_2012, 99), "note": "non-ASCII bytes are signed"},
    ],
    "mode2": [
        {"modified_filetime": "0", "checksum": checksum2(0)},
        {"modified_filetime": str(FT_2012), "checksum": checksum2(FT_2012)},
    ],
    "hash_of_empty_string_mod": 0x12345678 % 1000231,
}

# --------------------------------------------------------------------------
# filters / faces
# --------------------------------------------------------------------------
filter_cases = [
    ("crop64=1,45930000ba03defe;enhance=1;", [["crop64", ["1", "45930000ba03defe"]], ["enhance", ["1"]]], "FBU"),
    ("autocolor=1;autolight=1;enhance=1;autolight=1;autocolor=1;", [["autocolor", ["1"]], ["autolight", ["1"]], ["enhance", ["1"]], ["autolight", ["1"]], ["autocolor", ["1"]]], "FBU thread"),
    ("finetune2=1,0.333333,0.176842,0.193684,00000000,0.000000;", [["finetune2", ["1", "0.333333", "0.176842", "0.193684", "00000000", "0.000000"]]], "ini/format.md"),
    ("crop64=1,7fed0000ffffffff;tilt=1,-1.000000,0.000000;PencilSketch=1,2.000000,100.000000,0.000000;Vignette=1,35.000000,1.400000,0.000000,00000000;",
     [["crop64", ["1", "7fed0000ffffffff"]], ["tilt", ["1", "-1.000000", "0.000000"]], ["PencilSketch", ["1", "2.000000", "100.000000", "0.000000"]], ["Vignette", ["1", "35.000000", "1.400000", "0.000000", "00000000"]]], "ini/format.md"),
    ("PicnikTint=1,0.000000,0080cfff;", [["PicnikTint", ["1", "0.000000", "0080cfff"]]], "ini/format.md"),
    ("filters=1;", [["filters", ["1"]]], "synthetic: a step named like its key"),
    ("redeye=1", [["redeye", ["1"]]], "synthetic: no trailing semicolon is preserved on output"),
    ("", [], "synthetic: empty"),
]
VECTORS["filters.json"] = {
    "description": "Tokenising a filters=/redo= value: ';'-separated steps, each 'name=arg,arg,...'. Output must re-serialise to the input.",
    "cases": [{"input": s, "steps": [{"name": n, "args": a} for n, a in st], "source": src} for s, st, src in filter_cases],
}
VECTORS["faces.json"] = {
    "description": "faces= values: 'rect64(hex),id' entries separated by ';'. id ffffffffffffffff = ignored face (not a contact); 0 = legacy 'no person'. has_person is false for both.",
    "cases": [
        {"input": "rect64(3f845bcb59418507),8e62398ebda8c1a5;rect64(9eb15e89b6b584c1),d10a8325c557b085",
         "faces": [{"hex16": "3f845bcb59418507", "contact": "8e62398ebda8c1a5", "has_person": True},
                   {"hex16": "9eb15e89b6b584c1", "contact": "d10a8325c557b085", "has_person": True}], "source": "FBU"},
        {"input": "rect64(92b80000ffd4b7b3),ffffffffffffffff",
         "faces": [{"hex16": "92b80000ffd4b7b3", "contact": "ffffffffffffffff", "has_person": False, "ignored": True}], "source": "FBU thread"},
        {"input": "rect64(18fe0cc96f9357f5),632e71e2ffd6c6d;rect64(97070ba0ef375859),632e71e2ffd6c6d",
         "faces": [{"hex16": "18fe0cc96f9357f5", "contact": "632e71e2ffd6c6d", "has_person": True},
                   {"hex16": "97070ba0ef375859", "contact": "632e71e2ffd6c6d", "has_person": True}],
         "source": "FBU thread (15-digit contact id kept verbatim)"},
        {"input": "", "faces": []},
    ],
}


def dump_all(check: bool = False) -> int:
    bad = 0
    for name, data in VECTORS.items():
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        path = os.path.join(HERE, name)
        if check:
            if not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
                print(f"out of date: {name}")
                bad += 1
        else:
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            print(f"wrote {name}")
    return bad


if __name__ == "__main__":
    sys.exit(1 if dump_all("--check" in sys.argv) else 0)
