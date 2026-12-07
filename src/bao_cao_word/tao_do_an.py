"""Dung DO AN TOT NGHIEP (Word) theo mau Truong DH Kien truc Da Nang (do_an/mau_truong/PL02_A, PL03_B).
Nguon: cac tep Markdown trong do_an/ (sua noi dung o do), thong tin sinh vien: do_an/thong_tin.json.
Thu tu trang: bia -> nhan xet GVHD, phan bien -> tom tat -> loi noi dau, cam doan, muc luc, danh sach bang/hinh, ky hieu (so La Ma)
              -> MO DAU, chuong, KET LUAN, tai lieu tham khao (so trang tu 1, dau trang ten de tai, chan trang SV/GVHD)
              -> phu luc (dem trang rieng).
Moi thu TU CAP NHAT trong Word (sua tiep tren Word van dung): so chuong / muc / tieu muc gan vao kieu Heading 1-4,
chu thich "Bang x.y" / "Hinh x.y" (truong STYLEREF + SEQ), cong thuc "(x.y)", muc luc va danh sach bang / hinh (truong TOC),
tham chieu cheo (truong REF). Them muc moi: dung kieu Heading 2 / 3; them hinh: References > Insert Caption, nhan "Hình";
cap nhat: Ctrl+A roi F9 (hoac chuot phai muc luc > Update Field > Update entire table).

Quy uoc viet Markdown (do_an/*.md):
  # TEN CHUONG                    -> "Chuong n: ..." (khong can tu go so); them {-} de khong danh so (MO DAU, KET LUAN, PHU LUC)
  ## Muc / ### Tieu muc            -> "n.m." / "n.m.k." tu dong (so go tay o dau dong se bi bo)
  ## Muc {#muc:ten}  ... @muc:ten  -> tham chieu "n.m."
  ![Ten hinh](duong/dan.png){#hinh:ten width=15cm}   ... @hinh:ten -> "Hinh n.k"
  Table: Ten bang {#bang:ten}  (dat ngay tren / duoi bang)  ... @bang:ten -> "Bang n.k"
  $$ cong thuc LaTeX $$ {#ct:ten}                            ... @ct:ten -> "(n.k)"
  {{sinh_vien}} ... : chen thong tin tu thong_tin.json
Chay: python src/bao_cao_word/tao_do_an.py [--khong_pdf]  -> reports/word/do_an_tot_nghiep.docx (+ .pdf neu co Word)
"""
import copy
import glob
import json
import os
import re
import subprocess
import sys

import pypandoc
from lxml import etree
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DO_AN = os.path.join(GOC, "do_an")
RA = os.path.join(GOC, "reports", "word", "do_an_tot_nghiep.docx")
TAM = os.path.join(GOC, "reports", "word", "_tam_do_an")
TT = json.load(open(os.path.join(DO_AN, "thong_tin.json"), encoding="utf-8"))
FONT = "Times New Roman"
RONG_CHU = Cm(16)                      # A4 21 cm - le trai 3 - le phai 2

# ------------------------------------------------------------------ tien xu ly Markdown
NUT_KS = "⟪KS⟫"


def bo_ghi_chu(s):
    """Bo khoi '> **Ghi chú cho người viết ...' (ghi chu noi bo, khong in)."""
    ra, bo = [], False
    for l in s.splitlines():
        if l.startswith("> **Ghi chú cho người viết") or l.startswith("> **Ghi chú"):
            bo = True
            continue
        if bo and l.startswith(">"):
            continue
        bo = False
        ra.append(l)
    return "\n".join(ra)


def ma(id_):
    """id Markdown (hinh:luong-du-lieu) -> ten bookmark Word hop le (chu, so, _ ; toi da 40 ky tu)."""
    return re.sub(r"[^0-9A-Za-z_]", "_", id_.replace(":", "_"))[:40]


def tien_xu_ly(s, kieu):
    """kieu: 'dau' (phan dau: tieu de khong vao danh so), 'than', 'phu_luc'."""
    s = bo_ghi_chu(s)
    for k, v in TT.items():
        s = s.replace("{{" + k + "}}", v)
    ra, khong_so = [], False
    for l in s.splitlines():
        m = re.match(r"^(#{1,4})\s+(.*?)\s*$", l)
        if m:
            cap, chu = len(m.group(1)), m.group(2)
            ks = bool(re.search(r"\{[^}]*(-|\.unnumbered)[^}]*\}\s*$", chu))
            id_ = re.search(r"\{[^}]*#([\w:.-]+)[^}]*\}\s*$", chu)
            chu = re.sub(r"\s*\{[^}]*\}\s*$", "", chu)
            chu = re.sub(r"^(CHƯƠNG|Chương)\s+\d+\s*[.:]\s*", "", chu)
            chu = re.sub(r"^\d+(\.\d+)*\.?\s+", "", chu)
            dau_id = f" {{#{ma(id_.group(1))}}}" if id_ else ""
            if kieu == "dau":
                ra += ["", '::: {custom-style="TieuDeDau"}', chu, ":::", ""]
                continue
            if cap == 1:
                khong_so = ks
                ra.append(f"# {NUT_KS if ks else ''}{chu}{dau_id}")
            elif khong_so:                              # muc con trong phan khong danh so: in dam, khong vao muc luc
                ra += ["", f'::: {{custom-style="{"MucKhongSo" if cap == 2 else "TieuMucKhongSo"}"}}', chu, ":::", ""]
            else:
                ra.append(f"{'#' * cap} {chu}{dau_id}")
            continue
        # hinh: ![chu thich](duong){#hinh:x ...}
        l = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)\{([^}]*)\}",
                   lambda m: f"![{_nhan_id(m.group(3))}{m.group(1)}]({m.group(2)}){{{_bo_id(m.group(3))}}}", l)
        # chu thich bang
        m = re.match(r"^(Table:|:)\s+(.*)$", l)
        if m:
            chu = m.group(2)
            id_ = re.search(r"\{#([\w:.-]+)\}\s*$", chu)
            chu = re.sub(r"\s*\{[^}]*\}\s*$", "", chu)
            l = f"Table: {'⟪ID:' + ma(id_.group(1)) + '⟫' if id_ else '⟪ID:⟫'}{chu}"
        # cong thuc: $$...$$ {#ct:x}
        m = re.match(r"^\$\$(.+)\$\$\s*(\{#([\w:.-]+)\})?\s*$", l.strip())
        if m:
            l = f"$${m.group(1)}$$⟪CT:{ma(m.group(3)) if m.group(3) else ''}⟫"
        # tham chieu @loai:ten
        l = re.sub(r"@((?:hinh|bang|muc|ct):[\w.-]*[\w])", lambda m: f"⟪REF:{ma(m.group(1))}⟫", l)
        ra.append(l)
    # chu thich bang: pandoc can dung mot dong trong giua dong "Table:" va bang ngay sau
    i = 0
    while i < len(ra):
        if ra[i].startswith("Table: "):
            j = i + 1
            while j < len(ra) and not ra[j].strip():
                j += 1
            if j < len(ra) and ra[j].startswith("|"):
                ra[i + 1:j] = [""]
        i += 1
    return "\n".join(ra)


def _nhan_id(thuoc_tinh):
    m = re.search(r"#([\w:.-]+)", thuoc_tinh)
    return f"⟪ID:{ma(m.group(1)) if m else ''}⟫"


def _bo_id(thuoc_tinh):
    return re.sub(r"#[\w:.-]+\s*", "", thuoc_tinh).strip()


# ------------------------------------------------------------------ ghep cac phan
def doc(f):
    return open(f, encoding="utf-8").read()


def dong_ten_bia():
    """Ten de tai tren bia: 'ten_de_tai_bia' trong thong_tin.json, dau | la cho xuong dong (ngat dong cung cua pandoc: gach cheo nguoc cuoi dong)."""
    return "\\\n".join(x.strip() for x in TT.get("ten_de_tai_bia", TT["ten_de_tai"]).split("|"))


def bia():
    return f"""::: {{custom-style="BiaTruong"}}
{TT['truong']}\\
{TT['khoa']}
:::

::: {{custom-style="BiaGiua"}}
![](do_an/mau_truong/logo.png){{width=3cm}}
:::

::: {{custom-style="BiaDoAn"}}
ĐỒ ÁN TỐT NGHIỆP
:::

::: {{custom-style="BiaNganh"}}
NGÀNH: {TT['nganh']}
:::

::: {{custom-style="BiaDeTaiNhan"}}
ĐỀ TÀI:
:::

::: {{custom-style="BiaDeTai"}}
{dong_ten_bia()}
:::

::: {{custom-style="BiaThongTin"}}
Người hướng dẫn: **{TT['huong_dan'].upper()}**\\
Sinh viên thực hiện: **{TT['sinh_vien'].upper()}**\\
Mã số sinh viên: **{TT['mssv']}**\\
Lớp: **{TT['lop']}**
:::

::: {{custom-style="BiaNgay"}}
{TT['noi_thang_nam']}
:::
"""


def trang_nhan_xet(ai):
    return f"""::: {{custom-style="GhiChuMau"}}
{{Trang trắng này dùng để dán bản Nhận xét của {ai}, hoặc thay trang này bằng Nhận xét của {ai}}}
:::
"""


def ghep():
    T = []
    the = lambda ten: f"\n\n⟪{ten}⟫\n\n"
    T.append(bia())
    T.append(the("SECTION:bia"))
    T.append(trang_nhan_xet("người hướng dẫn"))
    T.append(the("NGAT_TRANG"))
    T.append(trang_nhan_xet("người phản biện"))
    T.append(the("SECTION:nhan_xet"))
    tt = doc(os.path.join(DO_AN, "01_tom_tat.md"))
    T.append(tien_xu_ly("# TÓM TẮT\n\n", "dau"))
    T.append(f"""::: {{custom-style="TomTatThongTin"}}
Tên đề tài: {TT['ten_de_tai_dau_trang']}\\
Tên tiếng Anh: *{TT.get('ten_de_tai_tieng_anh', '')}*\\
Sinh viên thực hiện: {TT['sinh_vien']}\\
Mã số SV: {TT['mssv']}       Lớp: {TT['lop']}
:::

""")
    T.append(tien_xu_ly(re.sub(r"^#.*\n", "", tt, count=1), "than_khong_tieu_de"))
    T.append(the("SECTION:tom_tat"))
    for f in ("02_loi_noi_dau.md", "03_cam_doan.md"):
        T.append(tien_xu_ly(doc(os.path.join(DO_AN, f)), "dau"))
    T.append(tien_xu_ly("# MỤC LỤC\n", "dau") + the("TOC"))
    T.append(tien_xu_ly("# DANH SÁCH CÁC BẢNG, HÌNH VẼ\n", "dau") + the("TOF:Bảng") + the("TOF:Hình"))
    T.append(tien_xu_ly(doc(os.path.join(DO_AN, "04_ky_hieu_viet_tat.md")), "dau"))
    T.append(the("SECTION:dau"))
    for f in sorted(glob.glob(os.path.join(DO_AN, "[12][0-9]_*.md"))):
        s = doc(f)
        if "{{BANG_THANH_PHAN_DU_LIEU}}" in s or "{{BANG_DAC_TRUNG}}" in s:
            s = s.replace("{{BANG_THANH_PHAN_DU_LIEU}}", bang_thanh_phan_du_lieu()).replace("{{BANG_DAC_TRUNG}}", bang_dac_trung())
        if "{{BANG_CHU_GIAI_CSDL}}" in s or "{{BANG_VI_DU_CSDL}}" in s:
            CG = _chu_giai()
            s = s.replace("{{BANG_CHU_GIAI_CSDL}}", CG.bang_chu_giai()).replace("{{BANG_VI_DU_CSDL}}", CG.bang_vi_du())
        T.append(tien_xu_ly(s, "than"))
    T.append(the("SECTION:than"))
    ds_pl = sorted(glob.glob(os.path.join(DO_AN, "3[0-9]_*.md")))
    for k, f in enumerate(ds_pl):
        s = doc(f).replace("{{BANG_CSDL}}", bang_csdl()).replace("{{BANG_MO_HINH}}", bang_mo_hinh())
        T.append(tien_xu_ly(s, "phu_luc").replace("⟪ID:", "⟪IDPL:"))
        if k < len(ds_pl) - 1:
            T.append(the("SECTION:phu_luc"))       # moi phu luc mot phan: dau trang "Phu luc k" (mau PL03_B)
    return "\n\n".join(T)


def _chu_giai():
    sys.path.insert(0, os.path.join(GOC, "src"))
    import chu_giai_csdl
    return chu_giai_csdl


def bang_csdl():
    """Bang cot cua moi bang, doc tu database/schema.sql (dung chung ham doc cua src/ve_so_do.py), kem y nghia tung cot (src/chu_giai_csdl.py)."""
    sys.path.insert(0, os.path.join(GOC, "src"))
    from ve_so_do import doc_schema, VI
    CG = _chu_giai()
    sch = doc_schema()
    L = [f"Table: Các cột của {len(sch)} bảng trong cơ sở dữ liệu và ý nghĩa (PK: khóa chính, FK: khóa ngoại) {{#bang:pl-csdl}}", "",
         "| Bảng | Các cột và ý nghĩa |", "|----------|-----------------------------------|"]
    for b, t in sch.items():                                   # moi bang mot dong (gon, du moi cot): `cot` [PK, FK→bang]: y nghia
        phan = []
        for c, _ in t["cot"]:
            khoa = ", ".join(x for x in ["PK" if c in t["pk"] else "", f"FK→{t['fk'][c]}" if c in t["fk"] else ""] if x)
            phan.append(f"`{c}`{' [' + khoa + ']' if khoa else ''}: {CG.y_nghia(b, c) or ''}")
        L.append(f"| `{b}` ({VI.get(b, '')}) | {'; '.join(phan)} |")
    return "\n".join(L)


# ------------------------------------------------------------------ du lieu gom nhung gi (doc tu CSDL + tep dac trung moi lan dung)
DB_MP, DB_M5 = os.path.join(GOC, "data", "kho_hang.db"), os.path.join(GOC, "du_lieu_nguon", "m5_kho", "data", "kho_hang.db")
NHOM_DU_LIEU = [   # (nhom, vai tro, cac bang, noi dung)
    ("Danh mục mã hàng", "Đầu vào", ["dm_sku"], "Thông tin cố định của từng mã: tên, nhóm hàng, đơn vị, nhà cung cấp, giá vốn, giá bán, "
                                              "thời gian chờ hàng, chi phí đặt, tỉ lệ chi phí lưu kho, lượng đặt tối thiểu, loại mùa vụ"),
    ("Nhà cung cấp", "Đầu vào", ["dm_nha_cung_cap"], "Danh sách mã nhà cung cấp; thời gian chờ hàng và lượng đặt tối thiểu lưu theo từng mã trong danh mục mã hàng"),
    ("Giao dịch hằng ngày", "Đầu vào", ["giao_dich_tho", "giao_dich_sach"],
     "Mỗi dòng là một mã trong một ngày: lượng nhập, lượng xuất, tồn cuối ngày, cờ kho nghỉ, cờ hết hàng; bản thô giữ nguyên lỗi, bản sạch đã sửa"),
    ("Lịch biết trước", "Đầu vào", ["lich_su_kien", "lich_ngay_nghi", "lich_khuyen_mai"],
     "Ngày lễ và cửa sổ ảnh hưởng, ngày kho nghỉ, các đợt khuyến mãi theo mã: những thông tin có trong tay lúc lập dự báo"),
    ("Sự kiện đột biến", "Đầu vào (chỉ để giải thích)", ["su_kien_dot_bien"],
     "Bão, dịch, đơn hàng lớn đột xuất, nhà cung cấp giao chậm: không biết trước nên không đưa vào dự báo"),
    ("Kết quả làm sạch, phân nhóm", "Trung gian", ["nhat_ky_sua_loi", "phan_loai_sku", "nhu_cau_that"],
     "Từng dòng đã sửa và lý do; nhóm ABC, XYZ, kiểu nhu cầu của mỗi mã (tính trên tập huấn luyện); nhu cầu thật dùng để chấm tồn kho"),
    ("Mô hình và dự báo", "Đầu ra", ["mo_hinh", "ket_qua_mo_hinh", "du_bao"],
     "Danh sách mô hình và mô hình được chọn; sai số theo từng tập; dự báo từng ngày của mọi mô hình, mọi mốc, kèm khoảng 80% và 95%"),
    ("Tồn kho", "Đầu ra", ["chinh_sach", "tham_so_ton_kho", "ket_qua_ton_kho", "mo_phong_ngay"],
     "Các chính sách đặt hàng; SS, ROP, EOQ của từng mã; kết quả 12 tháng; mô phỏng từng ngày (nhập, xuất, tồn, đặt hàng)"),
    ("Độ nhạy và nhật ký", "Đầu ra", ["kich_ban_do_nhay", "ket_qua_do_nhay", "nhat_ky_chay"],
     "Kịch bản hàng về trễ, chi phí tăng và kết quả từng kịch bản; nhật ký nạp từng bảng"),
]


def _dem_dong(db, bang):
    """{bang: so dong} doc CHI DOC; khong co CSDL / bang -> None."""
    import sqlite3
    if not os.path.exists(db):
        return {b: None for b in bang}
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    try:
        ra = {}
        for b in bang:
            try:
                ra[b] = c.execute(f"SELECT COUNT(*) FROM {b}").fetchone()[0]
            except sqlite3.Error:
                ra[b] = None
        return ra
    finally:
        c.close()


def _so(v):
    return "—" if v is None else f"{v:,}".replace(",", ".")


def bang_thanh_phan_du_lieu(db_mp=DB_MP, db_m5=DB_M5):
    """Bang: du lieu cua de tai gom nhung nhom nao, moi nhom nhung bang / cot nao, so dong o 2 bo (doc tu CSDL moi lan dung).
    Bang nao trong schema chua xep nhom -> loi (khong de sot)."""
    sys.path.insert(0, os.path.join(GOC, "src"))
    from ve_so_do import doc_schema
    sc = doc_schema()
    tat_ca = [b for _, _, bs, _ in NHOM_DU_LIEU for b in bs]
    thieu = set(sc) - set(tat_ca)
    if thieu:
        raise ValueError(f"Bang chua xep nhom trong NHOM_DU_LIEU: {sorted(thieu)}")
    mp, m5 = _dem_dong(db_mp, tat_ca), _dem_dong(db_m5, tat_ca)
    L = ["Table: Dữ liệu của đề tài gồm những gì (số dòng đọc trực tiếp từ hai cơ sở dữ liệu mỗi lần dựng đồ án; tên từng cột ở Phụ lục 1) "
         "{#bang:thanh-phan-du-lieu}", "",
         "| Nhóm dữ liệu | Vai trò | Gồm những gì | Bảng (số cột): số dòng mô phỏng / M5 |", "|---|---|---|---|"]
    for nhom, vai, bs, nd in NHOM_DU_LIEU:
        so = "; ".join(f"`{b}` ({len(sc[b]['cot'])} cột): {_so(mp[b])} / {_so(m5[b])}" for b in bs)
        L.append(f"| **{nhom}** | {vai} | {nd} | {so} |")
    return "\n".join(L)


NHOM_DAC_TRUNG = [   # (nhom, ham nhan cot, y nghia, biet truoc khi du bao?)
    ("Khóa", lambda c: c in ("date", "ma_sku"), "Ngày và mã hàng: mỗi dòng là một mã trong một ngày", "—"),
    ("Giao dịch", lambda c: c in ("qty_in", "qty_out", "ton_cuoi_ngay", "la_ngay_nghi", "het_hang", "co_sua", "truoc_len_ke"),
     "Lượng nhập, xuất, tồn cuối ngày; cờ kho nghỉ, hết hàng, đã sửa (từ bảng giao dịch sạch); M5 có thêm cờ ngày mã chưa lên kệ", None),
    ("Mục tiêu dự báo", lambda c: c in ("y", "y_cau", "don_b2b"),
     "Lượng xuất (`y`), nhu cầu đã bù ngày hết hàng (`y_cau`), cờ đơn lớn đột xuất (ngày đó không chấm điểm)", "Không: là đại lượng cần dự báo"),
    ("Lịch", lambda c: c in ("thu", "cuoi_tuan", "ngay_trong_thang", "thang", "tuan_trong_nam", "ngay_trong_nam", "mua", "dau_thang", "cuoi_thang"),
     "Thứ trong tuần, cuối tuần, ngày trong tháng, tháng, tuần, mùa, đầu / cuối tháng", None),
    ("Tết âm lịch", lambda c: c in ("so_ngay_den_tet", "so_ngay_sau_tet", "trong_tuan_tet"), "Số ngày đến Tết, sau Tết, có nằm trong tuần Tết", None),
    ("Lễ, sự kiện", lambda c: c.startswith("sk_"), "Mỗi dịp lễ, sự kiện một cột cờ", None),
    ("Bão lũ", lambda c: c.startswith("bao_"), "Mức độ bão và các pha trước, sau bão", None),
    ("Sale, khuyến mãi", lambda c: c in ("ngay_sale", "cua_so_sale", "khuyen_mai"), "Ngày sale sàn thương mại điện tử, cửa sổ quanh sale, mã đang khuyến mãi", None),
    ("Giá trị trễ, trung bình trượt", lambda c: c.startswith(("lag_", "tb_truot", "dlc_truot")),
     "Lượng xuất của các ngày trước; trung bình và độ lệch chuẩn của các ngày gần nhất", "Chỉ phần trước ngày mốc (mô hình tự tính lại tại mỗi mốc)"),
    ("Thuộc tính mã hàng", lambda c: c in ("nhom_hang", "loai_mua_vu", "gia_ban", "lead_time_tb", "nha_cung_cap", "abc_train", "xyz_train", "loai_nhu_cau"),
     "Nhóm hàng, loại mùa vụ, giá bán, thời gian chờ hàng, nhà cung cấp, nhóm ABC, XYZ, kiểu nhu cầu", None),
]


def _biet_truoc():
    """KNOWN_AHEAD / UNFORESEEABLE doc tu van ban src/danh_gia.py (khong import: danh_gia doc tep du lieu luc import)."""
    t = open(os.path.join(GOC, "src", "danh_gia.py"), encoding="utf-8").read()
    lay = lambda ten: set(re.findall(r'"(\w+)"', re.search(ten + r" = \[(.*?)\]", t, re.S).group(1)))
    return lay("KNOWN_AHEAD"), lay("UNFORESEEABLE")


def bang_dac_trung(tep=None):
    """Bang dac trung gom theo nhom; cot 'Biet truoc' theo danh_gia.KNOWN_AHEAD (+ sk_ khong nam trong UNFORESEEABLE, nhu danh_gia.load).
    Cot nao chua xep nhom -> loi."""
    import pandas as pd
    tep = tep or os.path.join(GOC, "data", "features", "dac_trung.csv")
    cot = list(pd.read_csv(tep, nrows=0, encoding="utf-8-sig").columns)
    with open(tep, encoding="utf-8-sig") as f:
        n_dong = sum(1 for _ in f) - 1
    biet, khong = _biet_truoc()
    la_biet = lambda c: (c in biet or c.startswith("sk_")) and c not in khong
    L = [f"Table: Các cột của bảng đặc trưng `data/features/dac_trung.csv` ({_so(n_dong)} dòng × {len(cot)} cột, bộ mô phỏng) {{#bang:dac-trung}}", "",
         "| Nhóm | Các cột | Số cột | Ý nghĩa | Biết trước khi dự báo? |", "|---|---|---:|---|---|"]
    da = set()
    for ten, ok, y, kb in NHOM_DAC_TRUNG:
        cc = [c for c in cot if ok(c) and c not in da]
        if not cc:
            continue
        da |= set(cc)
        if kb is None:
            bt = [c for c in cc if la_biet(c)]
            kb = "Có" if len(bt) == len(cc) else ("Không" if not bt else
                                                  f"Có: {', '.join(f'`{c}`' for c in bt)}; không: {', '.join(f'`{c}`' for c in cc if c not in bt)}")
        L.append(f"| **{ten}** | {', '.join(f'`{c}`' for c in cc)} | {len(cc)} | {y} | {kb} |")
    con = [c for c in cot if c not in da]
    if con:
        raise ValueError(f"Cot dac trung chua xep nhom trong NHOM_DAC_TRUNG: {con}")
    return "\n".join(L)


def bang_mo_hinh():
    import pandas as pd
    d = pd.read_csv(os.path.join(GOC, "reports", "bang_so_sanh_test.csv"), encoding="utf-8-sig")
    so = lambda v, phan_tram=False: "—" if pd.isna(v) else (f"{v * 100:+.1f}%" if phan_tram else f"{v:.3f}").replace(".", ",")
    L = ["Table: Sai số trên tập kiểm tra của mọi mô hình, bộ mô phỏng {#bang:pl-mo-hinh}", "",
         "| Mô hình | WMAPE ngày | WMAPE tuần | Bias | Nhóm A | Nhóm X | Nhóm Y | Nhóm Z |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in d.sort_values("WMAPE", na_position="last").itertuples():
        L.append(f"| `{r.mo_hinh}` | {so(r.WMAPE)} | {so(r.WMAPE_tuan)} | {so(r.Bias_pct, True)} | {so(r.WMAPE_A)} | {so(r.WMAPE_X)} | "
                 f"{so(r.WMAPE_Y)} | {so(r.WMAPE_Z)} |")
    return "\n".join(L)


# ------------------------------------------------------------------ mau tham chieu (kieu chu)
def tao_mau(ref):
    subprocess.run([pypandoc.get_pandoc_path(), "-o", ref, "--print-default-data-file", "reference.docx"], check=True)
    d = Document(ref)
    st = d.styles

    def kieu(ten, co=13, dam=None, nghieng=None, can=None, gian=1.3, truoc=0, sau=6, thut=None, ngat=False, giu=False, goc="Normal",
             hoa=False):
        try:
            s = st[ten]
        except KeyError:
            s = st.add_style(ten, 1)
            s.base_style = st[goc]
        f = s.font
        f.name, f.size, f.color.rgb = FONT, Pt(co), RGBColor(0, 0, 0)
        f.bold, f.italic = dam, nghieng
        f.all_caps = hoa or None
        rpr = s.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.insert(0, rf)
        for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(k), FONT)
        for k in ("w:asciiTheme", "w:hAnsiTheme", "w:cstheme", "w:eastAsiaTheme"):
            if rf.get(qn(k)) is not None:
                del rf.attrib[qn(k)]
        pf = s.paragraph_format
        if can is not None:
            pf.alignment = can
        pf.line_spacing = gian
        pf.space_before, pf.space_after = Pt(truoc), Pt(sau)
        pf.first_line_indent = thut
        pf.page_break_before = ngat or None
        pf.keep_with_next = giu or None
        return s

    J, C, L, R = WD_ALIGN_PARAGRAPH.JUSTIFY, WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT
    kieu("Normal", can=J)
    for t in ("Body Text", "First Paragraph"):
        kieu(t, can=J, thut=Cm(1), goc="Normal")
    kieu("Compact", can=J, sau=3)
    kieu("Block Text", nghieng=True, can=J, sau=6)
    kieu("Heading 1", co=14, dam=True, can=C, truoc=0, sau=26, ngat=True, giu=True)
    kieu("Heading 2", co=13, dam=True, can=J, truoc=12, sau=6, giu=True)
    kieu("Heading 3", co=13, dam=True, nghieng=True, can=J, truoc=10, sau=6, giu=True)
    kieu("Heading 4", co=13, nghieng=True, can=J, truoc=8, sau=4, giu=True)
    kieu("Caption", co=13, can=C, truoc=4, sau=10)
    kieu("Image Caption", co=13, can=C, truoc=4, sau=10)
    kieu("Table Caption", co=13, can=C, truoc=10, sau=4, giu=True)
    kieu("Captioned Figure", can=C, giu=True)
    kieu("Figure", can=C, giu=True)
    s_dau = kieu("TieuDeDau", co=14, dam=True, can=C, sau=26, ngat=True, giu=True)
    s_dau.element.get_or_add_pPr().append(phan_tu("w:outlineLvl", **{"w:val": 0}))   # muc luc lay ca trang dau (truong TOC \u)
    kieu("MucKhongSo", co=13, dam=True, can=J, truoc=12, sau=6, giu=True)
    kieu("TieuMucKhongSo", co=13, dam=True, nghieng=True, can=J, truoc=8, sau=4, giu=True)
    kieu("CongThuc", can=L, truoc=6, sau=6)
    kieu("BangChu", co=12, can=L, gian=1.0, sau=0)
    kieu("GhiChuMau", co=13, can=L)
    kieu("TomTatThongTin", co=13, can=L, sau=12)
    kieu("KyTen", co=13, can=C, sau=0)
    # bia theo mau PL02_A (trang bia lot): co chu va vi tri tung dong do tu tep mau, xem CLAUDE.md
    kieu("BiaTruong", co=14, dam=True, can=C, gian=1.0, sau=22)
    kieu("BiaGiua", can=C, gian=1.0, sau=24)
    kieu("BiaDoAn", co=25, dam=True, can=C, gian=1.0, truoc=0, sau=6)
    kieu("BiaNganh", co=16, dam=True, can=C, gian=1.0, sau=64)
    kieu("BiaDeTaiNhan", co=14, dam=True, can=C, gian=1.0, sau=14)
    kieu("BiaDeTai", co=20, dam=True, can=C, gian=1.15, sau=116)
    kieu("BiaThongTin", co=14, can=C, gian=1.0, sau=70)
    kieu("BiaNgay", co=13, dam=True, can=C, gian=1.0)
    for i, (dam, thut) in enumerate([(True, 0), (True, 0.4), (False, 0.8)], 1):
        s = kieu(f"toc {i}", co=13, dam=dam, can=L, sau=2, gian=1.3)
        s.paragraph_format.left_indent = Cm(thut)
    kieu("table of figures", co=13, can=L, sau=2)
    try:
        st["Hyperlink"].font.color.rgb = RGBColor(0, 0, 0)
        st["Hyperlink"].font.underline = False
    except KeyError:
        pass
    d.save(ref)


# ------------------------------------------------------------------ hau xu ly docx
def phan_tu(ten, **thuoc_tinh):
    e = OxmlElement(ten)
    for k, v in thuoc_tinh.items():
        e.set(qn(k), str(v))
    return e


def run_chu(chu, rpr=None):
    r = phan_tu("w:r")
    if rpr is not None:
        r.append(copy.deepcopy(rpr))
    t = phan_tu("w:t")
    t.text = chu
    t.set(qn("xml:space"), "preserve")
    r.append(t)
    return r


def truong(lenh, ket_qua="1", rpr=None):
    """Truong Word phuc hop (TOC, SEQ, REF, PAGE...): danh sach run."""
    out = []
    for loai, chu in (("begin", None), ("instr", lenh), ("separate", None), ("text", ket_qua), ("end", None)):
        r = phan_tu("w:r")
        if rpr is not None:
            r.append(copy.deepcopy(rpr))
        if loai in ("begin", "separate", "end"):
            r.append(phan_tu("w:fldChar", **{"w:fldCharType": loai, **({"w:dirty": "true"} if loai == "begin" else {})}))
        elif loai == "instr":
            t = phan_tu("w:instrText")
            t.text = f" {lenh} "
            t.set(qn("xml:space"), "preserve")
            r.append(t)
        else:
            t = phan_tu("w:t")
            t.text = chu
            t.set(qn("xml:space"), "preserve")
            r.append(t)
        out.append(r)
    return out


def gop_run(p):
    """Gop cac run lien ke cung dinh dang (de tim duoc dau hieu ⟪...⟫ bi tach)."""
    con = [c for c in p if c.tag == qn("w:r")]
    i = 0
    while i < len(con) - 1:
        a, b = con[i], con[i + 1]
        ta, tb = a.findall(qn("w:t")), b.findall(qn("w:t"))
        chi_chu = lambda r: all(c.tag in (qn("w:t"), qn("w:rPr")) for c in r)
        rp = lambda r: b"" if r.find(qn("w:rPr")) is None else etree.tostring(r.find(qn("w:rPr")))
        if a.getnext() is b and ta and tb and chi_chu(a) and chi_chu(b) and rp(a) == rp(b):
            ta[-1].text = (ta[-1].text or "") + "".join(t.text or "" for t in tb)
            ta[-1].set(qn("xml:space"), "preserve")
            p.remove(b)
            con.pop(i + 1)
        else:
            i += 1


def chu_doan(p):
    return "".join(t.text or "" for t in p.iter(qn("w:t")))


def dat_kieu(p, ten_id):
    ppr = p.find(qn("w:pPr"))
    if ppr is None:
        ppr = phan_tu("w:pPr")
        p.insert(0, ppr)
    ps = ppr.find(qn("w:pStyle"))
    if ps is None:
        ps = phan_tu("w:pStyle")
        ppr.insert(0, ps)
    ps.set(qn("w:val"), ten_id)
    return ppr


def xoa_noi_dung(p):
    for c in list(p):
        if c.tag != qn("w:pPr"):
            p.remove(c)


TRUOC_NUMPR = {qn("w:" + t) for t in ("pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr", "widowControl")}


def chen_numpr(ppr, npr):
    """Dat w:numPr dung thu tu cua luoc do (sau pStyle, keepNext, keepLines, pageBreakBefore, framePr, widowControl)."""
    for c in ppr.findall(qn("w:numPr")):
        ppr.remove(c)
    vt = 0
    for k, c in enumerate(ppr):
        if c.tag in TRUOC_NUMPR:
            vt = k + 1
    ppr.insert(vt, npr)


def danh_dau(ten, id_so):
    return phan_tu("w:bookmarkStart", **{"w:id": id_so, "w:name": ten}), phan_tu("w:bookmarkEnd", **{"w:id": id_so})


class HauXuLy:
    def __init__(self, d):
        self.d = d
        self.body = d.element.body
        self.so_bm = 900
        self.style_id = {s.name: s.style_id for s in d.styles}

    def sid(self, ten):
        return self.style_id.get(ten, ten.replace(" ", ""))

    # -- danh so chuong / muc / tieu muc gan vao Heading 1-4
    def danh_so_tieu_de(self):
        num = self.d.part.numbering_part.element
        an_id = 7301
        an = phan_tu("w:abstractNum", **{"w:abstractNumId": an_id})
        an.append(phan_tu("w:multiLevelType", **{"w:val": "multilevel"}))
        mau = ["Chương %1:", "%1.%2.", "%1.%2.%3.", "%1.%2.%3.%4."]
        for i, txt in enumerate(mau):
            lv = phan_tu("w:lvl", **{"w:ilvl": i})
            lv.append(phan_tu("w:start", **{"w:val": 1}))
            lv.append(phan_tu("w:numFmt", **{"w:val": "decimal"}))
            lv.append(phan_tu("w:pStyle", **{"w:val": self.sid(f"Heading {i + 1}")}))
            lv.append(phan_tu("w:suff", **{"w:val": "space"}))
            lv.append(phan_tu("w:lvlText", **{"w:val": txt}))
            lv.append(phan_tu("w:lvlJc", **{"w:val": "left"}))
            ppr = phan_tu("w:pPr")
            ppr.append(phan_tu("w:ind", **{"w:left": 0, "w:firstLine": 0}))
            lv.append(ppr)
            an.append(lv)
        dau_num = num.find(qn("w:num"))
        if dau_num is not None:
            dau_num.addprevious(an)
        else:
            num.append(an)
        n = phan_tu("w:num", **{"w:numId": an_id})
        n.append(phan_tu("w:abstractNumId", **{"w:val": an_id}))
        num.append(n)
        for i in range(4):
            s = self.d.styles[f"Heading {i + 1}"].element
            ppr = s.get_or_add_pPr()
            for c in ppr.findall(qn("w:numPr")):
                ppr.remove(c)
            npr = phan_tu("w:numPr")
            npr.append(phan_tu("w:ilvl", **{"w:val": i}))
            npr.append(phan_tu("w:numId", **{"w:val": an_id}))
            chen_numpr(ppr, npr)
        self.num_id = an_id

    def khong_so(self, p):
        ppr = p.find(qn("w:pPr"))
        npr = phan_tu("w:numPr")
        npr.append(phan_tu("w:ilvl", **{"w:val": 0}))
        npr.append(phan_tu("w:numId", **{"w:val": 0}))
        chen_numpr(ppr, npr)

    # -- chu thich bang / hinh
    def chu_thich(self, p, nhan, la_phu_luc):
        gop_run(p)
        chu = chu_doan(p)
        m = re.match(r"^⟪(?:ID|IDPL):([\w]*)⟫(.*)$", chu, re.S)
        if not m:
            return
        id_, ten = m.group(1), m.group(2).strip()
        xoa_noi_dung(p)
        dat_kieu(p, self.sid("Caption"))
        bm = danh_dau(id_, self.so_bm) if id_ else None
        self.so_bm += 1
        if bm:
            p.append(bm[0])
        if la_phu_luc:
            p.append(run_chu(f"{nhan} PL."))
            p.extend(truong(f"SEQ {nhan}PL \\* ARABIC"))
        else:
            p.append(run_chu(f"{nhan} "))
            p.extend(truong("STYLEREF 1 \\s"))
            p.append(run_chu("."))
            p.extend(truong(f"SEQ {nhan} \\* ARABIC \\s 1"))
        if bm:
            p.append(bm[1])
        p.append(run_chu(" " + ten))

    # -- cong thuc danh so ben phai
    def cong_thuc(self, p):
        gop_run(p)
        mp = p.find(".//" + qn("m:oMathPara"))
        if mp is None:
            return
        chu = chu_doan(p)
        m = re.search(r"⟪CT:([\w]*)⟫", chu)
        if not m:
            return
        for t in p.iter(qn("w:t")):
            if "⟪CT:" in (t.text or ""):
                t.text = re.sub(r"⟪CT:[\w]*⟫", "", t.text)
        om = mp.find(qn("m:oMath"))
        cha = mp.getparent()
        cha.replace(mp, om)
        ppr = dat_kieu(p, "CongThuc")
        tabs = phan_tu("w:tabs")
        tabs.append(phan_tu("w:tab", **{"w:val": "center", "w:pos": 4535}))
        tabs.append(phan_tu("w:tab", **{"w:val": "right", "w:pos": 9071}))
        ppr.append(tabs)
        r = phan_tu("w:r")
        r.append(phan_tu("w:tab"))
        om.addprevious(r)
        r2 = phan_tu("w:r")
        r2.append(phan_tu("w:tab"))
        p.append(r2)
        id_ = m.group(1) or f"ct_tu_dong_{self.so_bm}"
        bm = danh_dau(id_, self.so_bm)
        self.so_bm += 1
        p.append(bm[0])
        p.append(run_chu("("))
        p.extend(truong("STYLEREF 1 \\s"))
        p.append(run_chu("."))
        p.extend(truong("SEQ CongThuc \\* ARABIC \\s 1"))
        p.append(run_chu(")"))
        p.append(bm[1])

    # -- tham chieu cheo
    def tham_chieu(self, p):
        if "⟪REF:" not in chu_doan(p):
            return
        gop_run(p)
        for r in list(p.iter(qn("w:r"))):
            t = r.find(qn("w:t"))
            if t is None or "⟪REF:" not in (t.text or ""):
                continue
            rpr = r.find(qn("w:rPr"))
            phan = re.split(r"(⟪REF:[\w]+⟫)", t.text)
            moi = []
            for ph in phan:
                if not ph:
                    continue
                m = re.match(r"⟪REF:([\w]+)⟫", ph)
                if m:
                    ten = m.group(1)
                    sw = " \\w" if ten.startswith("muc_") else ""
                    moi += truong(f"REF {ten}{sw} \\h", "?", rpr)
                else:
                    moi.append(run_chu(ph, rpr))
            for x in moi:
                r.addprevious(x)
            r.getparent().remove(r)

    # -- dau hieu doan: muc luc, danh sach, ngat trang, ngat phan
    def thay_dau_hieu(self):
        cac_phan = []
        for p in list(self.body.iter(qn("w:p"))):
            chu = chu_doan(p).strip()
            if chu == "⟪TOC⟫":
                xoa_noi_dung(p)
                p.extend(truong('TOC \\o "1-3" \\h \\z \\u \\t "TieuDeDau,1"', "Chuột phải > Update Field để cập nhật mục lục"))
            elif chu.startswith("⟪TOF:"):
                nhan = chu[5:-1]
                xoa_noi_dung(p)
                p.extend(truong(f'TOC \\h \\z \\c "{nhan}"', f"Danh sách {nhan.lower()}: chuột phải > Update Field"))
            elif chu == "⟪NGAT_TRANG⟫":
                xoa_noi_dung(p)
                r = phan_tu("w:r")
                r.append(phan_tu("w:br", **{"w:type": "page"}))
                p.append(r)
            elif chu.startswith("⟪SECTION:"):
                xoa_noi_dung(p)
                cac_phan.append((p, chu[9:-1]))
        return cac_phan

    def bang(self):
        for tbl in self.body.iter(qn("w:tbl")):
            tpr = tbl.find(qn("w:tblPr"))
            for c in tpr.findall(qn("w:tblBorders")):
                tpr.remove(c)
            b = phan_tu("w:tblBorders")
            for k in ("top", "left", "bottom", "right", "insideH", "insideV"):
                b.append(phan_tu(f"w:{k}", **{"w:val": "single", "w:sz": 4, "w:space": 0, "w:color": "000000"}))
            tpr.append(b)
            for c in tpr.findall(qn("w:tblW")):
                tpr.remove(c)
            tpr.append(phan_tu("w:tblW", **{"w:w": 5000, "w:type": "pct"}))
            tr_ = tbl.getprevious()               # chu thich bang ngay tren: giu cung trang voi bang
            if tr_ is not None and tr_.tag == qn("w:p"):
                ppr = tr_.find(qn("w:pPr"))
                ps = ppr.find(qn("w:pStyle")) if ppr is not None else None
                if ps is not None and ps.get(qn("w:val")) in ("Caption", "TableCaption", self.sid("Table Caption"))                         and ppr.find(qn("w:keepNext")) is None:
                    ppr.insert(list(ppr).index(ps) + 1, phan_tu("w:keepNext"))
            dau = True
            hang = tbl.findall(qn("w:tr"))
            chu_bang = sum(len(t.text or "") for t in tbl.iter(qn("w:t")))
            ngan = len(hang) <= 10 and chu_bang <= 600   # bang that su ngan: giu ca bang tren mot trang
            for i, tr in enumerate(hang):
                trpr = tr.find(qn("w:trPr"))
                if trpr is None:
                    trpr = phan_tu("w:trPr")
                    tr.insert(0, trpr)
                chu_hang = sum(len(t.text or "") for t in tr.iter(qn("w:t")))
                # bang ngan / dong ngan: khong cat doi qua trang; dong dai cua bang dai duoc tach de khong de trong nua trang
                if (ngan or chu_hang < 200) and trpr.find(qn("w:cantSplit")) is None:
                    truoc = [c for c in trpr if c.tag in {qn(t) for t in ("w:cnfStyle", "w:divId", "w:gridBefore", "w:gridAfter", "w:wBefore", "w:wAfter")}]
                    trpr.insert(list(trpr).index(truoc[-1]) + 1 if truoc else 0, phan_tu("w:cantSplit"))
                for p in tr.iter(qn("w:p")):
                    dat_kieu(p, "BangChu")
                    if (dau or ngan) and i < len(hang) - 1 and p.find(qn("w:pPr")).find(qn("w:keepNext")) is None:   # dong tieu de khong bi bo lai mot minh cuoi trang
                        ppr = p.find(qn("w:pPr"))
                        sau = ppr.find(qn("w:pStyle"))
                        ppr.insert(list(ppr).index(sau) + 1 if sau is not None else 0, phan_tu("w:keepNext"))
                    if dau:
                        for r in p.iter(qn("w:r")):
                            rpr = r.find(qn("w:rPr"))
                            if rpr is None:
                                rpr = phan_tu("w:rPr")
                                r.insert(0, rpr)
                            if rpr.find(qn("w:b")) is None:
                                rpr.append(phan_tu("w:b"))
                if dau and trpr.find(qn("w:tblHeader")) is None:
                    trpr.append(phan_tu("w:tblHeader"))
                dau = False

    def anh(self):
        toi_da = int(RONG_CHU)
        for ext in self.body.iter("{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}extent"):
            cx, cy = int(ext.get("cx")), int(ext.get("cy"))
            if cx > toi_da:
                k = toi_da / cx
                ext.set("cx", str(toi_da))
                ext.set("cy", str(int(cy * k)))
                for e in ext.getparent().iter("{http://schemas.openxmlformats.org/drawingml/2006/main}ext"):
                    e.set("cx", str(toi_da))
                    e.set("cy", str(int(cy * k)))

    def chay(self):
        self.danh_so_tieu_de()
        cac_phan = self.thay_dau_hieu()
        phu_luc = False
        h1 = self.sid("Heading 1")
        tieu_de = {h1, self.sid("Heading 2"), self.sid("Heading 3"), self.sid("Heading 4"), "MucKhongSo", "TieuMucKhongSo"}
        for p in list(self.body.iter(qn("w:p"))):
            ppr = p.find(qn("w:pPr"))
            kieu_p = ppr.find(qn("w:pStyle")).get(qn("w:val")) if ppr is not None and ppr.find(qn("w:pStyle")) is not None else ""
            chu = chu_doan(p)
            if kieu_p == h1 and NUT_KS in chu:
                gop_run(p)
                for t in p.iter(qn("w:t")):
                    t.text = (t.text or "").replace(NUT_KS, "")
                self.khong_so(p)
                if chu.replace(NUT_KS, "").strip().upper().startswith("PHỤ LỤC"):
                    phu_luc = True
            if phu_luc and kieu_p not in tieu_de:                    # mau PL03_B: noi dung phu luc co chu 12
                for r in p.iter(qn("w:r")):
                    rpr = r.find(qn("w:rPr"))
                    if rpr is None:
                        rpr = phan_tu("w:rPr")
                        r.insert(0, rpr)
                    for c in rpr.findall(qn("w:sz")) + rpr.findall(qn("w:szCs")):
                        rpr.remove(c)
                    rpr.append(phan_tu("w:sz", **{"w:val": 24}))
                    rpr.append(phan_tu("w:szCs", **{"w:val": 24}))
            if "⟪ID" in chu:
                la_bang = kieu_p in (self.sid("Table Caption"), "TableCaption") or (p.getnext() is not None and p.getnext().tag == qn("w:tbl"))
                self.chu_thich(p, "Bảng" if la_bang else "Hình", "⟪IDPL" in chu)
            if "⟪CT:" in chu:
                truoc = p.getprevious()
                if p.find(".//" + qn("m:oMathPara")) is None and truoc is not None and truoc.find(".//" + qn("m:oMathPara")) is not None:
                    for r in [c for c in p if c.tag == qn("w:r")]:
                        truoc.append(r)                  # pandoc tach cong thuc va dau ma thanh 2 doan: gop lai
                    p.getparent().remove(p)
                    p = truoc
                self.cong_thuc(p)
            self.tham_chieu(p)
        self.bang()
        self.anh()
        return cac_phan


def dau_dong(d):
    """Danh sach gach dau dong theo mau truong: y lon '-', y nho '+' (pandoc mac dinh dung cham tron). Chi doi ky tu va phong chu."""
    num = d.part.numbering_part.element
    for lv in num.iter(qn("w:lvl")):
        fmt = lv.find(qn("w:numFmt"))
        if fmt is None or fmt.get(qn("w:val")) != "bullet":
            continue
        lt = lv.find(qn("w:lvlText"))
        lt.set(qn("w:val"), "-" if lv.get(qn("w:ilvl")) == "0" else "+")
        rpr = lv.find(qn("w:rPr"))
        if rpr is None:
            rpr = phan_tu("w:rPr")
            lv.append(rpr)
        for c in rpr.findall(qn("w:rFonts")):
            rpr.remove(c)
        rpr.insert(0, phan_tu("w:rFonts", **{"w:ascii": FONT, "w:hAnsi": FONT, "w:cs": FONT, "w:hint": "default"}))


# ------------------------------------------------------------------ trang: le, dau trang, chan trang, so trang
def doan_vien(p, tren=False, duoi=False):
    ppr = p._p.get_or_add_pPr()
    bd = phan_tu("w:pBdr")
    if tren:
        bd.append(phan_tu("w:top", **{"w:val": "single", "w:sz": 6, "w:space": 1, "w:color": "000000"}))
    if duoi:
        bd.append(phan_tu("w:bottom", **{"w:val": "single", "w:sz": 6, "w:space": 1, "w:color": "000000"}))
    ppr.append(bd)


def chu_nho(p, chu, co=10, nghieng=False):
    r = p.add_run(chu)
    r.font.name, r.font.size, r.font.italic = FONT, Pt(co), nghieng
    return r


def so_trang(p, co=10):
    for x in truong("PAGE"):
        rpr = phan_tu("w:rPr")
        rpr.append(phan_tu("w:rFonts", **{"w:ascii": FONT, "w:hAnsi": FONT}))
        rpr.append(phan_tu("w:sz", **{"w:val": co * 2}))
        x.insert(0, rpr)
        p._p.append(x)


def thiet_lap_trang(d, cac_phan):
    """cac_phan: [(doan dau hieu, loai)] theo thu tu; doan cuoi cung cua tai lieu la phan 'phu_luc'."""
    for p, loai in cac_phan:
        sp = phan_tu("w:sectPr")
        sp.append(phan_tu("w:type", **{"w:val": "nextPage"}))
        ppr = p.find(qn("w:pPr"))
        if ppr is None:
            ppr = phan_tu("w:pPr")
            p.insert(0, ppr)
        ppr.append(sp)
    loai_phan = [l for _, l in cac_phan] + ["phu_luc"]
    so_pl = 0
    for s, loai in zip(d.sections, loai_phan):
        s.page_width, s.page_height = Cm(21), Cm(29.7)
        s.left_margin, s.right_margin, s.top_margin, s.bottom_margin = Cm(3), Cm(2), Cm(2.5), Cm(2.5)
        s.header_distance = s.footer_distance = Cm(1.6)
        s.start_type = WD_SECTION.NEW_PAGE
        for hf in (s.header, s.footer):
            hf.is_linked_to_previous = False
            for p in hf.paragraphs:
                p.text = ""
        sp = s._sectPr
        for c in sp.findall(qn("w:pgNumType")):
            sp.remove(c)
        if loai == "bia":                                       # mau PL02_A: khung bao sat vung chu (trai 3,1 cm, tren 3,4 cm)
            s.top_margin, s.bottom_margin, s.left_margin, s.right_margin = Cm(3.6), Cm(2.9), Cm(3.4), Cm(2.4)
            bd = phan_tu("w:pgBorders", **{"w:offsetFrom": "text"})
            for k in ("top", "left", "bottom", "right"):
                bd.append(phan_tu(f"w:{k}", **{"w:val": "thinThickSmallGap", "w:sz": 24, "w:space": 4, "w:color": "000000"}))
            sp.append(bd)
        elif loai == "dau":
            sp.append(phan_tu("w:pgNumType", **{"w:fmt": "lowerRoman", "w:start": 1}))
            p = s.footer.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            so_trang(p, 13)
        elif loai in ("than", "phu_luc"):
            so_pl += loai == "phu_luc"
            if loai == "than" or so_pl == 1:                     # phu luc: dem trang tu 1 o phu luc 1, cac phu luc sau dem tiep
                sp.append(phan_tu("w:pgNumType", **{"w:fmt": "decimal", "w:start": 1}))
            else:
                sp.append(phan_tu("w:pgNumType", **{"w:fmt": "decimal"}))
            h = s.header.paragraphs[0]
            h.alignment = WD_ALIGN_PARAGRAPH.CENTER
            chu_nho(h, TT["ten_de_tai_dau_trang"] if loai == "than" else f"Phụ lục {so_pl}", 10, nghieng=True)
            doan_vien(h, duoi=True)
            f = s.footer.paragraphs[0]
            f.paragraph_format.tab_stops.add_tab_stop(Cm(16), 2)       # 2 = phai
            chu_nho(f, (f"Sinh viên thực hiện: {TT['sinh_vien']}    Hướng dẫn: {TT['huong_dan']}" if loai == "than" else "Phụ lục") + "\t")
            so_trang(f, 10)
            doan_vien(f, tren=True)


# ------------------------------------------------------------------ chay
def main():
    os.makedirs(TAM, exist_ok=True)
    md = ghep()
    f_md = os.path.join(TAM, "do_an.md")
    open(f_md, "w", encoding="utf-8").write(md)
    ref = os.path.join(TAM, "mau.docx")
    tao_mau(ref)
    f_tho = os.path.join(TAM, "tho.docx")
    os.chdir(GOC)
    pypandoc.convert_file(f_md, "docx", outputfile=f_tho,
                          format="markdown+pipe_tables+grid_tables+tex_math_dollars+fenced_divs+bracketed_spans+implicit_figures+link_attributes",
                          extra_args=[f"--reference-doc={ref}", f"--resource-path={GOC}"])
    d = Document(f_tho)
    cac_phan = HauXuLy(d).chay()
    dau_dong(d)
    thiet_lap_trang(d, cac_phan)
    st = d.settings.element
    sau_vien = {qn(f"w:{t}") for t in ("gutterAtTop", "hideSpellingErrors", "hideGrammaticalErrors", "activeWritingStyle", "proofState",
                                         "formsDesign", "attachedTemplate", "linkStyles", "stylePaneFormatFilter", "stylePaneSortMethod",
                                         "documentType", "mailMerge", "revisionView", "trackRevisions", "doNotTrackMoves", "doNotTrackFormatting",
                                         "documentProtection", "autoFormatOverride", "styleLockTheme", "styleLockQFSet", "defaultTabStop")}
    moc = next((c for c in st if c.tag in sau_vien), None)      # khung bia bao vung chu, khong bao dau / chan trang (dung thu tu schema)
    for t in ("bordersDoNotSurroundHeader", "bordersDoNotSurroundFooter"):
        e = phan_tu(f"w:{t}")
        moc.addprevious(e) if moc is not None else st.append(e)
    st.append(phan_tu("w:updateFields", **{"w:val": "true"}))
    d.core_properties.title = TT["ten_de_tai"]
    d.core_properties.author = TT["sinh_vien"]
    os.makedirs(os.path.dirname(RA), exist_ok=True)
    d.save(RA)
    print(f"Da ghi {RA}")
    if "--khong_pdf" not in sys.argv:
        ps = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cap_nhat_xuat_pdf.ps1")
        r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps, "-RA", RA], capture_output=True, text=True)
        print(r.stdout.strip() or r.stderr.strip())


if __name__ == "__main__":
    main()
