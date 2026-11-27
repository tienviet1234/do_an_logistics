"""So lieu cho o "Dat duoc" tren cac so do (src/so_do_chuc_nang.py). Doc tu tep ket qua / CSDL moi lan ve, KHONG go tay:
du lieu doi thi so do doi theo. Thieu nguon -> "—" (so do van ve, thay ngay cho trong).
Nguon tung so ghi canh ham; cach tinh giong noi so do do duoc trich trong do an."""
import json
import os
import re
import sqlite3

import pandas as pd

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHUA = "—"


def vn(v, nd=1):
    return f"{v:,.{nd}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def _p(*x):
    return os.path.join(GOC, *x)


def _doc_md(tep):
    return open(_p(tep), encoding="utf-8").read()


def _sql(q, db="data/kho_hang.db"):
    con = sqlite3.connect(f"file:{_p(db)}?mode=ro", uri=True)       # chi doc
    try:
        return pd.read_sql(q, con)
    finally:
        con.close()


def _an_toan(ham):
    def boc(*a, **k):
        try:
            return ham(*a, **k)
        except Exception as e:                                      # nguon thieu / doi dinh dang: bao, khong dung ve
            print(f"  CANH BAO so lieu so do ({ham.__name__}): {e}")
            return None
    return boc


@_an_toan
def lam_sach():
    g = pd.read_csv(_p("data/clean/giao_dich_sach.csv"), usecols=["het_hang", "co_sua"], encoding="utf-8-sig")
    return dict(dong=vn(len(g), 0), sua=vn(int(g.co_sua.sum()), 0), het_hang=vn(int(g.het_hang.sum()), 0))


@_an_toan
def dac_trung():
    cot = pd.read_csv(_p("data/features/dac_trung.csv"), nrows=0, encoding="utf-8-sig").columns
    return dict(cot=str(len(cot)), ma=str(int(_sql("SELECT COUNT(*) n FROM dm_sku").n.iloc[0])))


def _kq(tep="reports/ket_qua_mo_hinh.csv"):
    k = pd.read_csv(_p(tep), encoding="utf-8-sig")
    return {t: k[k.tap == t].drop_duplicates("mo_hinh", keep="last").set_index("mo_hinh") for t in k.tap.unique()}


@_an_toan
def mo_hinh():
    """WMAPE test mo hinh duoc chon / TB truot cap nhat tuan (bo mo phong) va M5; so mo hinh da chay tren test."""
    k, k5 = _kq(), _kq("du_lieu_nguon/m5/reports/ket_qua_mo_hinh.csv")
    chon = _sql("SELECT ma_mo_hinh FROM mo_hinh WHERE duoc_chon = 1").ma_mo_hinh.iloc[0]
    t, v = k["test"].WMAPE, k["validation2"].WMAPE
    return dict(chon=chon, so_mo_hinh=str(len(t)), ai=vn(t[chon], 3), moc=vn(t["tb_truot_28_tuan"], 3),
                giam=vn((1 - t[chon] / t["tb_truot_28_tuan"]) * 100, 0), giam_m5=vn((1 - k5["test"].WMAPE["ket_hop_dl"] / k5["test"].WMAPE["tb_truot"]) * 100, 1),
                v_goc=vn(v.get("lgb_v3_goc", float("nan")), 3), v_v3=vn(v.get("ket_hop_v3", float("nan")), 3), v_v4=vn(v.get(chon, float("nan")), 3),
                bias=vn(k["test"].Bias_pct[chon] * 100, 1))


@_an_toan
def csdl():
    bang = _sql("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'").name
    con = sqlite3.connect(f"file:{_p('data/kho_hang.db')}?mode=ro", uri=True)
    try:
        dong = sum(con.execute(f'SELECT COUNT(*) FROM "{b}"').fetchone()[0] for b in bang)
        ok = con.execute("PRAGMA integrity_check").fetchone()[0] == "ok" and not con.execute("PRAGMA foreign_key_check").fetchall()
    finally:
        con.close()
    return dict(bang=str(len(bang)), dong=vn(dong, 0), ok="đạt" if ok else "CÓ LỖI")


@_an_toan
def bieu_do():
    """Cac dong tom tat cua reports/bao_cao_bieu_do_ket_qua.md (k07, k10, k11)."""
    s = _doc_md("reports/bao_cao_bieu_do_ket_qua.md")
    ton_ai, ton_moc = re.search(r"Bộ mô phỏng: WMAPE tồn kho AI ([\d,]+)%.*?mốc ([\d,]+)%", s).groups()
    k80, k95 = re.search(r"khoảng 80% chứa ([\d,]+)% ngày thực tế, khoảng 95% chứa ([\d,]+)%", s).groups()
    re_nhat = re.search(r"rẻ nhất ở (\d+)/(\d+) lần thử", s).groups()
    f = lambda x: float(x.replace(",", "."))
    return dict(ton_ai=ton_ai, ton_moc=ton_moc, ton_giam=vn((1 - f(ton_ai) / f(ton_moc)) * 100, 0), k80=k80, k95=k95,
                re_nhat=f"{re_nhat[0]}/{re_nhat[1]}")


@_an_toan
def chinh_sach():
    """v_so_sanh_chinh_sach, muc phuc vu 95%: AI + hieu chinh so voi du bao moc va hien trang."""
    c = _sql("SELECT ma_chinh_sach, fill_rate_pt, so_ngay_sku_thieu, ton_tb_trieu_vnd, chi_phi_lien_quan_trieu FROM v_so_sanh_chinh_sach "
             "WHERE muc_phuc_vu = 0.95").set_index("ma_chinh_sach")
    a, m, h = c.loc["cong_thuc_du_bao_ai_hc"], c.loc["cong_thuc_du_bao_moc"], c.loc["hien_trang"]
    return dict(fill=vn(a.fill_rate_pt, 1), fill_moc=vn(m.fill_rate_pt, 1), thieu=vn(a.so_ngay_sku_thieu, 0), thieu_moc=vn(m.so_ngay_sku_thieu, 0),
                cp_giam=vn((1 - a.chi_phi_lien_quan_trieu / m.chi_phi_lien_quan_trieu) * 100, 0),
                cp_giam_ht=vn((1 - a.chi_phi_lien_quan_trieu / h.chi_phi_lien_quan_trieu) * 100, 0),
                ton_giam=vn((1 - a.ton_tb_trieu_vnd / m.ton_tb_trieu_vnd) * 100, 0))


def _bang_md(s, mo_dau):
    """Bang markdown dau tien sau dong mo_dau -> DataFrame (o dang chu)."""
    i = s.index(mo_dau)
    dong = [l for l in s[i:].splitlines()[1:] if l.startswith("|")]
    tach = lambda l: [x.strip() for x in l.strip("|").split("|")]
    return pd.DataFrame([tach(l) for l in dong[2:]], columns=tach(dong[0]))


@_an_toan
def gom_don():
    s = _doc_md("reports/gom_don.md")
    k = re.search(r"Theo luật: \*\*đặt kèm k = (\d+)\*\*", s).group(1)
    b = _bang_md(s, "## Test").set_index("Phương án")
    so = lambda x: float(x.replace(".", "").replace(",", ".").rstrip("%"))
    kem, cung = b.loc[f"Đặt kèm k = {k}, tỉ lệ 0,5"], b.loc["Chỉ gom cùng ngày, tỉ lệ 0,5"]
    return dict(k=k, dong=kem["Dòng đặt"], phieu=kem["Số phiếu"], phieu_cung=cung["Số phiếu"],
                cp_giam=vn((1 - so(kem["CP liên quan gom"]) / so(cung["CP liên quan riêng"])) * 100, 1), fill=kem["Fill Rate"])   # so voi khong gom


@_an_toan
def cham_diem():
    s = _doc_md("reports/cham_diem_ncc.md")
    don, dung = re.search(r"## Test: (\d+) đơn, đúng hạn ([\d,]+%)", s).groups()
    b = _bang_md(s, "## Test")
    cb = _bang_md(s, "## Cảnh báo giao chậm").set_index("Tập").loc["test"]
    return dict(don=vn(int(don), 0), dung=dung, ncc=str(len(b)), theo_doi=str(int((b["Xếp loại"] == "Cần theo dõi").sum())),
                dot=cb["Đợt giao chậm thật"], phat_hien=cb["Phát hiện"], cho=cb["Ngày chờ từ đầu đợt"].strip("[]"), nham=cb["Báo nhầm"])


@_an_toan
def live():
    s = _doc_md("reports/tru_hang_live.md")
    he_so = re.search(r"trung vị ×(\d+,\d+)", s).group(1)
    dat = "đạt" if re.search(r"Theo luật \(lệch ≤ 5 điểm\): \*\*đạt\*\*", s) else "không đạt"
    return dict(he_so=he_so, dat=dat)


@_an_toan
def du_bao_tl():
    p = pd.read_csv(_p("reports/du_bao/ket_hop_v4_tuong_lai.csv"), usecols=["date", "ma_sku"], encoding="utf-8-sig")
    return dict(dong=vn(len(p), 0), ma=str(p.ma_sku.nunique()), ngay=str(p.date.nunique()))


@_an_toan
def chay_lai():
    d = json.load(open(_p("reports/chay_lai/doi_chieu.json"), encoding="utf-8"))
    return dict(buoc=d["--nhan"], giong=str(len(d["giong"])), khac=str(len(d["khac"])))


@_an_toan
def power_bi():
    return dict(tep=str(len([f for f in os.listdir(_p("reports/power_bi")) if f.endswith(".csv")])))


def lay(ten, khoa):
    """Gia tri so lieu cho so do; thieu -> CHUA."""
    d = {"lam_sach": lam_sach, "dac_trung": dac_trung, "mo_hinh": mo_hinh, "csdl": csdl, "bieu_do": bieu_do, "chinh_sach": chinh_sach,
         "gom_don": gom_don, "cham_diem": cham_diem, "live": live, "du_bao_tl": du_bao_tl, "chay_lai": chay_lai, "power_bi": power_bi}
    if ten not in _BO_NHO:
        _BO_NHO[ten] = d[ten]() or {}
    return _BO_NHO[ten].get(khoa, CHUA)


_BO_NHO = {}
