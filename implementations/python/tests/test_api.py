"""Behavioural tests: editing, tables on disk, a synthetic db3 directory, and the CLI."""

from __future__ import annotations

import json
import os

import pytest

from picasa_legacy import (
    Contacts, FilterChain, IniDocument, PicasaDb, PicasaIni, PmpColumn, PmpTable, PmpType, Rect64,
    ThumbIndex, ThumbIndexEntry, write_store,
)
from picasa_legacy.cli import main
from picasa_legacy.faces import Face
from picasa_legacy.thumbindex import NO_PARENT, split_windows_path


# ------------------------------------------------------------------ ini
def test_ini_edit_only_touches_changed_line():
    src = "[a.jpg]\nstar=yes\n[b.jpg]\ncaption=x\nbackuphash=7\n"
    ini = PicasaIni.parse(src)
    ini.photo("b.jpg").caption = "y"
    assert ini.dumps() == "[a.jpg]\nstar=yes\n[b.jpg]\ncaption=y\nbackuphash=7\n"


def test_photo_lookup_is_case_insensitive_on_fallback():
    ini = PicasaIni.parse("[IMG_0001.JPG]\nstar=yes\n")
    assert ini.photo("img_0001.jpg").star is True
    assert ini.photo("nope.jpg") is None


def test_typed_setters_and_deletion():
    ini = PicasaIni.parse("[a.jpg]\nbackuphash=1\n")
    p = ini.photo("a.jpg")
    p.star = True
    p.keywords = ["x", "y z"]
    p.crop = Rect64.from_normalized(0, 0, 1, 1)
    p.rotate = 3
    p.geotag = (1.5, -2.25)
    p.faces = [Face(Rect64(1, 2, 3, 4), "abc")]
    assert ini.dumps() == (
        "[a.jpg]\nbackuphash=1\nstar=yes\nkeywords=x,y z\ncrop=rect64(ffffffff)\nrotate=rotate(3)\n"
        "geotag=1.500000,-2.250000\nfaces=rect64(1000200030004),abc\n")
    p.star = False
    p.keywords = None
    assert "star" not in ini.dumps() and "keywords" not in ini.dumps()


def test_keys_match_case_insensitively_and_flipped():
    ini = PicasaIni.parse("[a.jpg]\nCaption=old\nflipped=flipped(1)\n")
    p = ini.photo("a.jpg")
    assert p.caption == "old" and p.flipped == 1
    p.caption = "new"
    p.flipped = 0
    assert ini.dumps() == "[a.jpg]\nCaption=new\n"


def test_filter_chain_editing():
    c = FilterChain.parse("crop64=1,45930000ba03defe;enhance=1;")
    assert c.crop.to_hex(pad=True) == "45930000ba03defe"
    c.append("sepia=1")
    c.remove("enhance")
    assert c.format() == "crop64=1,45930000ba03defe;sepia=1;"
    assert c.find("nothing") is None


def test_rename_and_remove_photo():
    ini = PicasaIni.parse("[a.jpg]\nstar=yes\n[b.jpg]\nstar=yes\n")
    assert ini.rename_photo("a.jpg", "c.jpg")
    assert ini.remove_photo("b.jpg")
    assert ini.dumps() == "[c.jpg]\nstar=yes\n"


def test_reserved_section_names_rejected():
    with pytest.raises(ValueError):
        PicasaIni().photo("Picasa", create=True)


def test_ini_save_is_atomic_and_lossless(tmp_path):
    p = tmp_path / ".picasa.ini"
    p.write_bytes(b"\xef\xbb\xbf[Picasa]\r\nname=\xc3\xa4\r\n")
    ini = PicasaIni.load(p)
    ini.folder.description = "d"
    ini.save(p)
    assert p.read_bytes() == b"\xef\xbb\xbf[Picasa]\r\nname=\xc3\xa4\r\ndescription=d\r\n"
    assert [f.name for f in tmp_path.iterdir()] == [".picasa.ini"]


def test_ini_rejects_line_breaks_in_values():
    doc = IniDocument.parse("[a]\n")
    with pytest.raises(ValueError):
        doc.set("a", "k", "x\ny")


# ------------------------------------------------------------- contacts
CONTACTS_XML = (
    '<contacts><contact id="16hexdigits0000" name="Ada Example" display="Ada" '
    'modified_time="2011-12-12T15:09:12+01:00" local_contact="1"><subject user="" sync_enabled="0"/></contact></contacts>')


def test_contacts_roundtrip(tmp_path):
    c = Contacts.parse(CONTACTS_XML)
    assert c.name_of("16hexdigits0000") == "Ada Example"
    assert c.name_of("missing") == "unknown"
    assert c.contacts[0].local_contact is True
    out = tmp_path / "contacts.xml"
    c.save(out)
    c2 = Contacts.load(out)
    assert c2.contacts[0].attributes == c.contacts[0].attributes
    assert [e.tag for e in c2.contacts[0].children] == ["subject"]


# ------------------------------------------------------------ pmp tables
def test_pmp_table_roundtrip(tmp_path):
    t = PmpTable("imagedata", {
        "width": PmpColumn(PmpType.UINT32, [100, 200, 300]),
        "edit_width": PmpColumn(PmpType.INT32, [-1, 5]),
        "caption": PmpColumn(PmpType.STRING, ["a", "b", "c"]),
    })
    t.save(tmp_path)
    assert (tmp_path / "imagedata_0").read_bytes() == bytes.fromhex("cdcccc3f")
    t2 = PmpTable.open(tmp_path, "imagedata")
    assert set(t2.columns) == {"width", "edit_width", "caption"}  # underscore in column name survives
    assert len(t2) == 3
    assert t2.row(2) == {"width": 300, "caption": "c"}
    assert t2.get(1, "edit_width") == 5 and t2.get(2, "edit_width") is None
    assert t2.columns["edit_width"].values == [-1, 5]


def test_pmp_table_open_is_case_insensitive(tmp_path):
    PmpTable("ImageData", {"w": PmpColumn(PmpType.UINT16, [1])}).save(tmp_path)
    assert PmpTable.open(tmp_path, "imagedata").columns["w"].values == [1]


def test_pmp_datetimes():
    col = PmpColumn(PmpType.DOUBLE, [25569.0])
    assert col.datetimes()[0].isoformat() == "1970-01-01T00:00:00"
    with pytest.raises(TypeError):
        PmpColumn(PmpType.UINT32, [1]).datetimes()


# ------------------------------------------------------- synthetic db3
def build_db3(path):
    ft = 129_700_000_000_000_000
    entries = [
        ThumbIndexEntry("C:\\Pics\\", ft, ft, 0, 1, 0, 1, NO_PARENT),          # 0 folder
        ThumbIndexEntry("a.jpg", ft, ft, 10, 2, 0, 1, 0),                      # 1 image
        ThumbIndexEntry("b.jpg", ft, ft, 10, 2, 0, 1, 0),                      # 2 image
        ThumbIndexEntry("", 0, 0, 0, 0, 0, 0, 1),                              # 3 virtual row for image 1 (older Picasa 3.x)
        ThumbIndexEntry("", 0, 0, 0, 0, 0, 0, NO_PARENT),                      # 4 deleted
        ThumbIndexEntry("", 0, 0, 0, 1001, 0, 1, 2),                           # 5 face row (type 1001) -> image 2
        ThumbIndexEntry("", 0, 0, 0, 1001, 0, 1, 0),                           # 6 face row pointing at a folder: ignored
    ]
    ThumbIndex(entries).write(path / "thumbindex.db")
    PmpTable("imagedata", {
        "width": PmpColumn(PmpType.UINT32, [0, 640, 800, 0, 0, 0, 0]),
        "height": PmpColumn(PmpType.UINT32, [0, 480, 600, 0, 0, 0, 0]),
        "facerect": PmpColumn(PmpType.UINT64, [0, 1, 1, Rect64(100, 200, 300, 400).to_int(), 0,
                                               Rect64(5, 6, 7, 8).to_int(), Rect64(9, 9, 9, 9).to_int()]),
        "personalbumid": PmpColumn(PmpType.UINT32, [0, 0, 0, 7, 0, 7, 7]),
        "deferredregion": PmpColumn(PmpType.STRING, ["", "", "rect64(ffff0000ffffffff),Zed", "", "", "", ""]),
    }).save(path)
    PmpTable("albumdata", {
        "token": PmpColumn(PmpType.STRING, ["]folder:1", "]facealbum:7"]),
        "name": PmpColumn(PmpType.STRING, ["Pics", "Ada"]),
    }).save(path)
    write_store(path, "thumbs", {1: b"\xff\xd8\xff\xd9", 2: b"\xff\xd8JPEG\xff\xd9"}, slot_count=7)


def test_db_join_images_and_faces(tmp_path):
    build_db3(tmp_path)
    db = PicasaDb.open(str(tmp_path))
    imgs = list(db.images())
    assert [(r.slot, r.path, r.data.get("width")) for r in imgs] == [
        (1, "C:\\Pics\\a.jpg", 640), (2, "C:\\Pics\\b.jpg", 800)]
    assert db.people() == {"7": "Ada"}
    faces = db.face_regions()
    got = sorted((f.path, f.person, f.source) for f in faces)
    assert got == [("C:\\Pics\\a.jpg", "Ada", "facerect"), ("C:\\Pics\\b.jpg", "Ada", "facerect"),
                   ("C:\\Pics\\b.jpg", "Zed", "deferredregion")]
    virtual = next(f for f in faces if f.path.endswith("a.jpg"))
    assert virtual.rect == Rect64(100, 200, 300, 400)
    assert db.cache("thumbs").blob(2) == b"\xff\xd8JPEG\xff\xd9"
    assert db.cache("thumbs").blob(0) is None


def test_thumbindex_remap_and_path_helpers():
    ti = ThumbIndex([ThumbIndexEntry("C:\\Old\\Pics\\", 0, 0, 0, 1, 0, 1, NO_PARENT), ThumbIndexEntry("x.jpg", 0, 0, 1, 2, 0, 1, 0)])
    assert ti.remap("c:\\old\\", "D:\\New\\") == 1
    assert ti.full_path(1) == "D:\\New\\Pics\\x.jpg"
    assert split_windows_path("C:\\a\\b.jpg") == ("C:\\a\\", "b.jpg")


# ------------------------------------------------------------------ CLI
def test_cli_rect64_and_ini(tmp_path, capsys):
    assert main(["rect64-decode", "rect64(5bf05d4f9bcfad1)", "--size", "1000x2000"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["hex16"] == "05bf05d4f9bcfad1" and out["pixels"] == [22, 46, 976, 1960]

    ini = tmp_path / ".picasa.ini"
    ini.write_text("[a.jpg]\nstar=yes\nfaces=rect64(1000200030004),abc\n", newline="")
    assert main(["ini-set", str(ini), "a.jpg", "caption", "hi"]) == 0
    assert main(["ini-get", str(ini), "a.jpg", "caption"]) == 0
    assert capsys.readouterr().out.strip().endswith("hi")
    assert main(["ini-photos", str(ini)]) == 0
    photos = json.loads(capsys.readouterr().out)["photos"]
    assert photos[0]["star"] is True and photos[0]["faces"][0]["contact"] == "abc" and photos[0]["faces"][0]["has_person"]


def test_cli_reports_errors_with_status_2(tmp_path, capsys):
    bad = tmp_path / "x.pmp"
    bad.write_bytes(b"not a pmp file at all, definitely")
    assert main(["pmp-dump", str(bad)]) == 2
    assert "error:" in capsys.readouterr().err
    assert main(["rect64-decode", "zzz"]) == 2


def test_cli_db_commands(tmp_path, capsys):
    build_db3(tmp_path)
    assert main(["pmp-tables", str(tmp_path)]) == 0
    assert "imagedata" in json.loads(capsys.readouterr().out)
    assert main(["faces", str(tmp_path), "--csv"]) == 0
    assert "Ada" in capsys.readouterr().out
    out = tmp_path / "t.jpg"
    assert main(["thumbs-extract", str(tmp_path), "thumbs", "--path", "C:\\Pics\\a.jpg", "-o", str(out)]) == 0
    assert out.read_bytes() == b"\xff\xd8\xff\xd9"


def test_pmp_non_utf8_strings_survive_roundtrip():
    from picasa_legacy import dumps_pmp, parse_pmp

    raw = bytes.fromhex("cdcccc3f00003213020000000000321301000000") + b"caf\xe9\x00"
    assert dumps_pmp(parse_pmp(raw)) == raw


# ------------------------------------------------- regressions from review
def test_write_store_layout_matches_spec(tmp_path):
    write_store(tmp_path, "t", {}, slot_count=2)
    assert (tmp_path / "t_0.db").read_bytes() == bytes.fromhex("cdcccc3f")  # empty store: magic only
    write_store(tmp_path, "t", {1: b"\xff\xd8\xff\xd9"}, slot_count=2)
    assert (tmp_path / "t_0.db").read_bytes() == bytes.fromhex("cdcccc3f") + b"\xff\xd8\xff\xd9"
    from picasa_legacy import ThumbStore

    s = ThumbStore.open(tmp_path, "t")
    assert (s.index.offsets[1], s.index.sizes[1]) == (4, 4)
    assert s.jpeg(1) == b"\xff\xd8\xff\xd9"


def test_failed_binary_write_keeps_existing_file(tmp_path):
    from picasa_legacy import ThumbIndex, ThumbIndexEntry, write_pmp
    from picasa_legacy.errors import FormatError

    pmp = tmp_path / "t_c.pmp"
    write_pmp(pmp, PmpColumn(PmpType.UINT32, [1, 2]))
    before = pmp.read_bytes()
    with pytest.raises(ValueError):
        write_pmp(pmp, PmpColumn(PmpType.UINT32, [1, -1]))
    assert pmp.read_bytes() == before

    db = tmp_path / "thumbindex.db"
    ThumbIndex([ThumbIndexEntry("a", 0, 0, 1, 2, 0, 1, 0)]).write(db)
    before = db.read_bytes()
    with pytest.raises(FormatError):
        ThumbIndex([ThumbIndexEntry("a", 0, 0, 2 ** 32, 2, 0, 1, 0)]).write(db)
    assert db.read_bytes() == before
    assert sorted(p.name for p in tmp_path.iterdir()) == ["t_c.pmp", "thumbindex.db"]  # no temp files left


def test_unsigned_compat_columns_roundtrip():
    from picasa_legacy import dumps_pmp, parse_pmp

    raw = dumps_pmp(PmpColumn(PmpType.INT32, [-86, 5]))
    col = parse_pmp(raw, signed=False)
    assert col.values == [0xFFFFFFAA, 5]
    assert dumps_pmp(col) == raw


def test_ini_set_matches_section_case_insensitively(tmp_path, capsys):
    ini = tmp_path / ".picasa.ini"
    ini.write_text("[IMG_1.JPG]\nstar=yes\n", newline="")
    assert main(["ini-set", str(ini), "img_1.jpg", "caption", "x"]) == 0
    assert ini.read_text() == "[IMG_1.JPG]\nstar=yes\ncaption=x\n"


def test_out_of_range_values_report_errors(capsys):
    assert PicasaIni.parse("[Picasa]\ndate=1e30\n").folder.date is None
    assert PicasaIni.parse("[Picasa]\ndate=inf\n").folder.date is None
    assert main(["rect64-encode", "0", "0", "1", "1", "--size", "0x0"]) == 2


def test_keywords_drop_empty_items_and_bom_survives_codec_spelling():
    assert PicasaIni.parse("[a.jpg]\nkeywords=a,,b,\n").photo("a.jpg").keywords == ["a", "b"]
    doc = IniDocument.from_bytes(b"\xef\xbb\xbf[a]\r\nx=1\r\n", encoding="UTF-8")
    assert doc.to_bytes() == b"\xef\xbb\xbf[a]\r\nx=1\r\n"


def test_thumbs_export_skips_stale_slots(tmp_path, capsys):
    write_store(tmp_path, "thumbs", {1: b"\xff\xd8\xff\xd9", 2: b"not a jpeg"}, slot_count=3)
    out = tmp_path / "out"
    assert main(["thumbs-export", str(tmp_path), "thumbs", str(out)]) == 0
    assert [p.name for p in out.iterdir()] == ["0000000001.jpg"]
    assert "skipped 1" in capsys.readouterr().out
