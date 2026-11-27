"""ERD doc database/schema.sql dung: bang, khoa chinh, khoa ngoai khop voi chinh SQLite."""
import os
import sqlite3
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import ve_so_do as V  # noqa: E402


def test_doc_schema_khop_sqlite():
    sch = V.doc_schema()
    con = sqlite3.connect(":memory:")
    with open(os.path.join(V.GOC, "database", "schema.sql"), encoding="utf-8") as f:
        con.executescript(f.read())
    bang = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
    assert set(sch) == bang
    for b in bang:
        info = con.execute(f"PRAGMA table_info({b})").fetchall()
        assert [c for c, _ in sch[b]["cot"]] == [r[1] for r in info], b
        assert sch[b]["pk"] == {r[1] for r in info if r[5] > 0}, b
        fk = {r[3]: r[2] for r in con.execute(f"PRAGMA foreign_key_list({b})")}
        assert sch[b]["fk"] == fk, b


def test_moi_bang_co_vi_tri_va_ten_viet():
    sch = V.doc_schema()
    assert set(V.VI_TRI) == set(sch) == set(V.VI)


def test_so_do_buoc_lon_du_to_va_co_dat_duoc():
    """Gop y GVHD 26/11: so do it o, chen 16 cm chu ~10 pt (rong <= 960 px), ket thuc bang o "Dat duoc", moi so lieu doc duoc."""
    import so_do_chuc_nang as F
    for ma, _, ham, _ in [("1_luong_du_lieu", "", F.luong_du_lieu, "")] + F.DANH_SACH:
        s = ham()
        assert s.w <= 960, (ma, s.w)
        o = [n for n in s.nut.values() if n["kieu"] == "dau_cuoi"]
        assert o and o[-1]["dong"][0].startswith("**Đạt được"), ma
        chu = " ".join(d for n in s.nut.values() for d in n["dong"])
        assert "—" not in chu, (ma, "thieu so lieu")
