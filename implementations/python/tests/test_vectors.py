"""Run the language-neutral vectors in spec/testvectors against the Python implementation."""

from __future__ import annotations

import json
import struct
from datetime import datetime, timezone
from pathlib import Path

import pytest

from picasa_legacy import (
    FilterChain, FormatError, IniDocument, MagicError, PicasaIni, PmpType, Rect64, SlotIndex,
    ThumbIndex, ThumbStore, TruncatedError, datetime_to_filetime, datetime_to_variant,
    filetime_to_datetime, parse_faces, parse_pmp, dumps_pmp, variant_to_datetime,
)
from picasa_legacy.thumbcache import thumb_checksum, thumb_checksum_time_only

VEC = Path(__file__).resolve().parents[3] / "spec" / "testvectors"


def load(name):
    with open(VEC / name, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------- rect64
@pytest.mark.parametrize("case", load("rect64.json")["decode"], ids=lambda c: c["id"])
def test_rect64_decode(case):
    r = Rect64.parse(case["input"])
    assert [r.left, r.top, r.right, r.bottom] == case["raw"]
    assert r.to_hex(pad=True) == case["hex16"]
    if "normalized_6dp" in case:
        assert [round(v, 6) for v in r.normalized()] == case["normalized_6dp"]
    if "pixels_floor_3264x2448" in case:
        assert list(r.to_pixels(3264, 2448, "floor")) == case["pixels_floor_3264x2448"]
    if "normalized_right_bottom" in case:
        assert [r.normalized()[2], r.normalized()[3]] == case["normalized_right_bottom"]


@pytest.mark.parametrize("case", load("rect64.json")["encode"])
def test_rect64_encode(case):
    r = Rect64.from_normalized(*case["normalized"]) if "normalized" in case else Rect64(*case["raw"])
    if "raw" in case:
        assert [r.left, r.top, r.right, r.bottom] == case["raw"]
    assert r.to_hex() == case["hex"]
    if "hex16" in case:
        assert r.to_hex(pad=True) == case["hex16"]


@pytest.mark.parametrize("text", load("rect64.json")["invalid"])
def test_rect64_invalid(text):
    with pytest.raises(FormatError):
        Rect64.parse(text)


# ----------------------------------------------------------------- times
@pytest.mark.parametrize("case", load("variant_time.json")["cases"], ids=lambda c: str(c["days"]))
def test_variant_time(case):
    dt = variant_to_datetime(case["days"])
    assert dt.isoformat() == case["iso"]
    assert abs(datetime_to_variant(dt) - case["days"]) < 1e-9


@pytest.mark.parametrize("case", load("filetime.json")["cases"], ids=lambda c: c["filetime"])
def test_filetime(case):
    ft = int(case["filetime"])
    dt = filetime_to_datetime(ft)
    assert dt.isoformat() == case["iso"]
    assert datetime_to_filetime(dt) == ft


# ------------------------------------------------------------------- PMP
@pytest.mark.parametrize("case", load("pmp.json")["valid"], ids=lambda c: c["id"])
def test_pmp_valid(case):
    data = bytes.fromhex(case["hex"])
    col = parse_pmp(data)
    assert col.type == PmpType(case["type"])
    expected = [int(v) for v in case["values"]] if case.get("values_are_decimal_strings") else case["values"]
    assert col.values == expected
    assert dumps_pmp(col) == data  # bit-exact round trip
    if "values_unsigned_compat" in case:
        assert parse_pmp(data, signed=False).values == case["values_unsigned_compat"]


@pytest.mark.parametrize("case", load("pmp.json")["invalid"], ids=lambda c: c["id"])
def test_pmp_invalid(case):
    with pytest.raises(FormatError):
        parse_pmp(bytes.fromhex(case["hex"]))


def test_pmp_lenient_truncated():
    case = next(c for c in load("pmp.json")["invalid"] if c["id"] == "truncated-values")
    col = parse_pmp(bytes.fromhex(case["hex"]), strict=False)
    assert col.truncated and col.values == [1, 2]


# ------------------------------------------------------------ thumbindex
def test_thumbindex_vector():
    v = load("thumbindex.json")
    data = bytes.fromhex(v["hex"])
    assert data[:4] == bytes.fromhex(v["magic_bytes"])
    ti = ThumbIndex.parse(data)
    assert len(ti) == v["count"]
    for exp in v["entries"]:
        e = ti[exp["slot"]]
        assert (e.name, e.created, e.modified, e.size, e.type, e.dirty, e.valid, e.parent) == (
            exp["name"], int(exp["created"]), int(exp["modified"]), exp["size"], exp["type"], exp["dirty"], exp["valid"], exp["parent"])
    for slot, path in v["full_paths"].items():
        assert ti.full_path(int(slot)) == path
    assert [i for i, _p, _e in ti.files()] == v["files"]
    assert ti.dumps() == data
    assert ti.find("c:\\pictures\\A.JPG") == 1


def test_thumbindex_rejects_damage():
    data = bytes.fromhex(load("thumbindex.json")["hex"])
    with pytest.raises(MagicError):
        ThumbIndex.parse(b"\0\0\0\0" + data[4:])
    with pytest.raises(TruncatedError):
        ThumbIndex.parse(data[:-5])
    with pytest.raises(FormatError):
        ThumbIndex.parse(data + b"\0")
    assert len(ThumbIndex.parse(data[:-5], strict=False)) == 7


# ----------------------------------------------------------- thumb cache
def test_thumbcache_vector(tmp_path):
    v = load("thumbcache.json")
    idx = SlotIndex.parse(bytes.fromhex(v["index_hex"]))
    assert len(bytes.fromhex(v["index_hex"])) == 20 + 12 * len(idx)
    assert idx.dumps() == bytes.fromhex(v["index_hex"])
    (tmp_path / "t_0.db").write_bytes(bytes.fromhex(v["data_hex"]))
    store = ThumbStore(idx, tmp_path / "t_0.db")
    for s in v["slots"]:
        blob = store.blob(s["slot"])
        if not s["used"]:
            assert blob is None
        else:
            assert blob == bytes.fromhex(s["blob_hex"])
            assert (store.jpeg(s["slot"]) is not None) == s["valid_jpeg"]
            assert (idx.offsets[s["slot"]], idx.sizes[s["slot"]], idx.checksums[s["slot"]]) == (s["offset"], s["size"], s["checksum"])
    assert list(store.used()) == [1, 2, 3]
    assert store.blob(99) is None


@pytest.mark.parametrize("case", load("thumbcache.json")["invalid"], ids=lambda c: c["id"])
def test_thumbcache_invalid(case):
    with pytest.raises(FormatError):
        SlotIndex.parse(bytes.fromhex(case["index_hex"]))


def test_thumb_checksum_vectors():
    v = load("thumb_checksum.json")
    for c in v["mode1"]:
        assert thumb_checksum(c["parent"], c["name"], int(c["modified_filetime"]), c["size"]) == c["checksum"]
    for c in v["mode2"]:
        assert thumb_checksum_time_only(int(c["modified_filetime"])) == c["checksum"]


# ------------------------------------------------------- filters / faces
@pytest.mark.parametrize("case", load("filters.json")["cases"], ids=lambda c: c["input"][:30] or "empty")
def test_filters(case):
    chain = FilterChain.parse(case["input"])
    assert [{"name": s.name, "args": s.args} for s in chain] == case["steps"]
    assert chain.format() == case["input"]


@pytest.mark.parametrize("case", load("faces.json")["cases"], ids=lambda c: c["input"][:20] or "empty")
def test_faces(case):
    faces = parse_faces(case["input"])
    assert [(f.rect.to_hex(pad=True), f.contact, f.has_person) for f in faces] == [
        (e["hex16"], e["contact"], e.get("has_person", True)) for e in case["faces"]]


# ------------------------------------------------------------------- ini
_INI = load("ini.json")


@pytest.mark.parametrize("case", _INI["files"], ids=lambda c: c["file"])
def test_ini_files(case):
    raw = (VEC / case["file"]).read_bytes()
    doc = IniDocument.from_bytes(raw)
    assert doc.to_bytes() == raw  # lossless
    assert doc.section_names() == case["section_names"]
    for name, items in case.get("sections", {}).items():
        assert doc.section(name).to_dict() == items
    ini = PicasaIni(doc)
    assert ini.photo_names() == case["photo_names"]
    if "folder" in case:
        f = ini.folder
        assert f.name == case["folder"]["name"]
        assert f.description == case["folder"]["description"]
        assert f.location == case["folder"]["location"]
        assert f.date.isoformat() == case["folder"]["date_iso"]
    if "contacts2" in case:
        assert ini.contacts2() == case["contacts2"]
    for token, exp in case.get("albums", {}).items():
        a = ini.albums()[token]
        assert (a.name, a.date, a.description, a.location) == (exp["name"], exp["date"], exp["description"], exp["location"])
    for name, exp in case.get("photos", {}).items():
        p = ini.photo(name)
        for key, val in exp.items():
            if key == "star":
                assert p.star is val
            elif key == "caption":
                assert p.caption == val
            elif key == "keywords":
                assert p.keywords == val
            elif key == "backuphash":
                assert p.backuphash == val
            elif key == "filters":
                assert p.filters.format() == val
            elif key == "filter_names":
                assert p.filters.names() == val
            elif key == "crop_from_filters_hex16":
                assert p.filters.crop.to_hex(pad=True) == val
            elif key == "crop_hex16":
                assert p.crop.to_hex(pad=True) == val
            elif key == "faces":
                assert [(f.rect.to_hex(pad=True), f.contact) for f in p.faces] == [(e["hex16"], e["contact"]) for e in val]
                for f, e in zip(p.faces, val):
                    assert f.has_person == e.get("has_person", True)
            elif key == "raw_keys":
                assert p._section.keys() == val
            elif key == "text":
                assert p._get("text") == val
            elif key == "albums":
                assert p.albums == val
            elif key == "rotate":
                assert p.rotate == val
            elif key == "geotag":
                assert (p.geotag == tuple(val)) if val else (p.geotag is None)
            elif key in ("width", "height"):
                assert getattr(p, key) == val
            elif key == "redo":
                assert p.redo.format() == val
            elif key == "moddate":
                assert p.moddate == val
            elif key == "note":
                pass
            else:
                raise AssertionError(f"unhandled expectation key {key}")


def test_ini_pre_section_block_kept():
    doc = IniDocument.from_bytes((VEC / "ini/edge-cases.ini").read_bytes())
    assert doc.sections[0].name is None
    assert doc.sections[0].to_dict() == {"orphan": "value before the first header"}


@pytest.mark.parametrize("case", _INI["bytes_cases"], ids=lambda c: c["id"])
def test_ini_bytes(case):
    raw = bytes.fromhex(case["hex"])
    doc = IniDocument.from_bytes(raw)
    assert doc.to_bytes() == raw
    if "newline" in case:
        assert doc.newline == case["newline"]
    if "section_names" in case:
        assert doc.section_names() == case["section_names"]
    if "bom" in case:
        assert doc.bom is case["bom"]
    if "name" in case:
        assert doc.get("Picasa", "name") == case["name"]
    if case.get("ends_with_newline") is False:
        assert not doc.dumps().endswith("\n")


@pytest.mark.parametrize("case", _INI["edit_cases"], ids=lambda c: c["id"])
def test_ini_edits(case):
    doc = IniDocument.parse(case["input"])
    doc.set(case["section"], case["key"], case["value"])
    assert doc.dumps() == case["output"]
