"""Chu giai CSDL cho do an (src/chu_giai_csdl.py): du moi cot / moi bang cua schema, va vi du doc tu CSDL that."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import chu_giai_csdl as CG  # noqa: E402


def test_moi_cot_moi_bang_deu_co_chu_giai_va_khong_thua():
    thieu, thua, bang_lech = CG.kiem_tra()
    assert not thieu, f"Cot chua co y nghia trong chu_giai_csdl.Y_NGHIA: {thieu}"
    assert not thua, f"Chu giai cho cot khong con trong schema: {thua}"
    assert not bang_lech, f"MOT_DONG lech danh sach bang: {bang_lech}"


def test_bang_chu_giai_du_bang_va_cot_tren_erd():
    from ve_so_do import cot_erd, doc_schema
    s = CG.bang_chu_giai()
    for b, t in doc_schema().items():
        assert f"| `{b}` |" in s
        for c in cot_erd(b, t):
            assert f"`{c}`" in s


@pytest.mark.skipif(not os.path.exists(CG.DB), reason="chua co CSDL (python src/nap_database.py)")
def test_vi_du_doc_tu_csdl_khong_thieu_so():
    s = CG.bang_vi_du()
    for b in ("dm_sku", "phan_loai_sku", "giao_dich_sach", "du_bao", "tham_so_ton_kho", "mo_phong_ngay", "ket_qua_ton_kho"):
        assert f"| `{b}`" in s
    assert "None" not in s and "nan" not in s.lower()
