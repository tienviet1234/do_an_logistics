"""Quy tac chuyen Markdown cua do an sang Word (src/bao_cao_word/tao_do_an.py): danh so tu dong, tham chieu, chu thich."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "bao_cao_word"))
import tao_do_an as T  # noqa: E402


def test_bo_so_go_tay_o_tieu_de_va_giu_id():
    s = T.tien_xu_ly("# CHƯƠNG 2. CƠ SỞ LÝ THUYẾT\n\n## 2.1. Quản lý tồn kho {#muc:o2-1}\n\n### 2.1.1. Chi phí\n", "than")
    assert "# CƠ SỞ LÝ THUYẾT" in s
    assert "## Quản lý tồn kho {#muc_o2_1}" in s
    assert "### Chi phí" in s


def test_phan_khong_danh_so_va_muc_con_thanh_doan_dam():
    s = T.tien_xu_ly("# MỞ ĐẦU {-}\n\n## 1. Lý do\n\nNội dung.\n", "than")
    assert f"# {T.NUT_KS}MỞ ĐẦU" in s
    assert 'custom-style="MucKhongSo"' in s and "## " not in s


def test_tham_chieu_va_chu_thich():
    s = T.tien_xu_ly("Xem @hinh:luong-du-lieu và @bang:nhom-bang, mục @muc:o4-7-2.\n", "than")
    assert "⟪REF:hinh_luong_du_lieu⟫" in s and "⟪REF:bang_nhom_bang⟫" in s and "⟪REF:muc_o4_7_2⟫" in s
    s = T.tien_xu_ly("![Tên hình](a.png){#hinh:x width=10cm}\n", "than")
    assert "![⟪ID:hinh_x⟫Tên hình](a.png){width=10cm}" in s
    s = T.tien_xu_ly("$$EOQ = \\sqrt{2DS/H}$$ {#ct:eoq}\n", "than")
    assert s.strip().endswith("⟪CT:ct_eoq⟫")


def test_chu_thich_bang_cach_bang_dung_mot_dong_trong():
    s = T.tien_xu_ly("Table: Tên bảng {#bang:b}\n\n\n\n| a | b |\n|---|---|\n| 1 | 2 |\n", "than").split("\n")
    i = s.index("Table: ⟪ID:bang_b⟫Tên bảng")
    assert s[i + 1] == "" and s[i + 2].startswith("| a")


def test_ma_bookmark_hop_le():
    assert T.ma("hinh:luong-du-lieu.v2") == "hinh_luong_du_lieu_v2"
    assert len(T.ma("muc:" + "x" * 60)) == 40


def test_bang_thanh_phan_du_lieu_du_moi_bang_va_doc_so_tu_csdl(tmp_path):
    """Moi bang trong schema phai nam trong 1 nhom; khong co CSDL thi ghi '—' (khong bia so)."""
    import tao_do_an as T
    sys.path.insert(0, os.path.join(T.GOC, "src"))
    from ve_so_do import doc_schema
    nhom = [b for _, _, bs, _ in T.NHOM_DU_LIEU for b in bs]
    assert sorted(nhom) == sorted(doc_schema()) and len(nhom) == len(set(nhom))
    rong = T.bang_thanh_phan_du_lieu(str(tmp_path / "khong_co.db"), str(tmp_path / "khong_co_2.db"))
    assert "— / —" in rong and "{#bang:thanh-phan-du-lieu}" in rong


def test_bang_dac_trung_xep_du_moi_cot_ca_hai_bo(tmp_path):
    import tao_do_an as T
    for tep in ("data/features/dac_trung.csv", "du_lieu_nguon/m5_kho/data/features/dac_trung.csv"):
        f = os.path.join(T.GOC, tep)
        if os.path.exists(f):
            assert "{#bang:dac-trung}" in T.bang_dac_trung(f)
    f = tmp_path / "dt.csv"
    f.write_text("date,ma_sku,cot_la\n2026-01-01,A,1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        T.bang_dac_trung(str(f))
    f.write_text("date,ma_sku,thu,sk_tet,sk_nang_nong,lag_7\n2026-01-01,A,1,0,0,3\n", encoding="utf-8")
    b = T.bang_dac_trung(str(f))
    assert "| **Lịch** | `thu` | 1 |" in b and "Có: `sk_tet`; không: `sk_nang_nong`" in b and "Chỉ phần trước ngày mốc" in b


def test_bia_ngoai_chu_gay_va_ten_bia():
    """Gay sach: ten sinh vien, ten de tai in hoa, nam cua noi_thang_nam; ten de tai tren bia xuong dong dung dau |."""
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "bao_cao_word"))
    import tao_bia_ngoai as B
    g = B.chu_gay()
    assert g.startswith(T.TT["sinh_vien"]) and T.TT["ten_de_tai"].upper() in g
    assert g.endswith(T.TT["noi_thang_nam"].strip().split("/")[-1])
    dong = T.dong_ten_bia().split("\\\n")
    assert " ".join(dong).replace("  ", " ") == " ".join(x.strip() for x in T.TT.get("ten_de_tai_bia", T.TT["ten_de_tai"]).split("|"))
