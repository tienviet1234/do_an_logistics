"""Test lop tinh toan man Thu nghiem mo hinh (src/thu_nghiem.py): tham so, chi so, moc, KHONG nhin truoc, tra lai cau hinh hoc sau.
Du lieu tu tao (khong can CSDL); chi cac thuat toan nhanh (lap lai tuan, ARIMA tu dat bac, trung binh truot)."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "src"))
import thu_nghiem as T  # noqa: E402


# ------------------------------------------------------------------ tham so
def test_day_du_dien_mac_dinh_va_ep_kieu():
    ts = T.day_du("lightgbm", {"n_estimators": 200.0})
    assert ts["n_estimators"] == 200 and isinstance(ts["n_estimators"], int)
    assert ts["num_leaves"] == 63 and ts["tach_tam"] is True


@pytest.mark.parametrize("ma, ts", [
    ("lightgbm", {"num_leaves": 1}),                 # ngoai khoang
    ("lightgbm", {"num_leaves": 63.5}),              # khong nguyen
    ("lightgbm", {"tach_tam": 1}),                   # bat / tat phai la bool
    ("lightgbm", {"khong_co": 1}),                   # tham so la
    ("arima", {"che_do": "doan bua"}),               # lua chon khong co
    ("prophet", {"changepoint_prior_scale": float("nan")}),
    ("khong_co", {}),
])
def test_day_du_tu_choi_gia_tri_sai(ma, ts):
    with pytest.raises(ValueError):
        T.day_du(ma, ts)


def test_moi_tham_so_mac_dinh_va_do_an_deu_hop_le():
    for ma in T.THUAT_TOAN:
        T.day_du(ma, {})
        T.day_du(ma, T.gia_tri_do_an(ma))


def test_hoc_sau_mac_dinh_nhanh_hon_do_an_va_ghi_ro_gia_tri_do_an():
    do_an = T.gia_tri_do_an("lstm")
    assert do_an["so_luot"] == 30 and do_an["so_hat_giong"] == 3
    assert T.uoc_thoi_gian("lstm", {}, 121, 1) < T.uoc_thoi_gian("lstm", do_an, 121, 1)


def test_tham_so_phu_thuoc_chi_dung_khi_dieu_kien_thoa():
    tt = T.THUAT_TOAN["arima"]
    assert "p" not in [p.khoa for p in T.dang_dung(tt, T.day_du("arima", {}))]
    assert "p" in [p.khoa for p in T.dang_dung(tt, T.day_du("arima", {"che_do": "Tự đặt bậc"}))]


def test_uoc_thoi_gian_tang_theo_so_ma_va_arima_tu_dat_nhanh_hon():
    assert T.uoc_thoi_gian("arima", {}, 28, 1) > T.uoc_thoi_gian("arima", {}, 1, 1)
    assert T.uoc_thoi_gian("arima", {"che_do": "Tự đặt bậc"}, 28, 1) < T.uoc_thoi_gian("arima", {}, 28, 1) / 5
    assert T.uoc_thoi_gian("lightgbm", {"tach_tam": False}, 121, 1) < T.uoc_thoi_gian("lightgbm", {}, 121, 1)


def test_mo_ta_tham_so():
    assert T.mo_ta_tham_so("naive_tuan", {}) == "không có tham số"
    m = T.mo_ta_tham_so("lightgbm", {"learning_rate": 0.08, "tach_tam": False})
    assert "learning_rate 0,08" in m and "tắt" in m


# ------------------------------------------------------------------ chi so, moc, muc tieu
def test_chi_so_dung_cong_thuc_va_quy_uoc_dau_bias():
    p = pd.DataFrame({"y_that": [10.0, 20.0, np.nan], "du_bao": [8.0, 26.0, 99.0]})
    c = T.chi_so(p)
    assert c["so_diem"] == 2
    assert c["WMAPE"] == pytest.approx((2 + 6) / 30)
    assert c["Bias_pct"] == pytest.approx((2 - 6) / 30)      # am = du bao thua
    assert c["MAE"] == pytest.approx(4) and c["RMSE"] == pytest.approx(np.sqrt((4 + 36) / 2))


def test_chi_so_khong_co_diem_cham():
    c = T.chi_so(pd.DataFrame({"y_that": [np.nan], "du_bao": [1.0]}))
    assert c["so_diem"] == 0 and np.isnan(c["WMAPE"])


def test_cac_moc_cach_28_ngay_va_khong_vuot_cuoi_giai_doan():
    moc = T.moc_thoi_gian("2026-09-30")
    for tap in T.TAP:
        m = T.cac_moc(moc, tap)
        assert m and all((b - a).days == 28 for a, b in zip(m, m[1:]))
        cuoi = moc["TRAIN_END"] if tap == "validation2" else moc["DATA_END"]
        assert m[-1] + pd.Timedelta(days=28) <= cuoi
    assert T.cac_moc(moc, "validation2")[-1] < T.cac_moc(moc, "test")[0]


def test_doi_muc_tieu_ton_kho_khong_cham_ngay_nghi_va_khong_sua_ban_goc():
    df = pd.DataFrame({"y": [1.0, 2], "y_cau": [1.0, np.nan], "y_cham": [1.0, np.nan], "qty_out": [1, 2],
                       "ton_cuoi_ngay": [50, 40], "la_ngay_nghi": [0, 1]})
    x = T.doi_muc_tieu(df, "ton_kho_truc_tiep")
    assert list(x.y_cau) == [50, 40] and x.y_cham.iloc[0] == 50 and np.isnan(x.y_cham.iloc[1])
    assert df.y_cau.iloc[0] == 1.0 and T.doi_muc_tieu(df, "nhu_cau") is df
    with pytest.raises(ValueError):
        T.doi_muc_tieu(df, "khong_co")


# ------------------------------------------------------------------ chay that tren du lieu tu tao
def _du_lieu(so_ngay=400, ma=("A", "B")):
    d = pd.date_range("2024-01-01", periods=so_ngay)
    rng = np.random.default_rng(7)
    ra = []
    for i, m in enumerate(ma):
        y = 20 + 10 * i + 8 * (d.weekday >= 5) + rng.poisson(3, so_ngay)
        ra.append(pd.DataFrame({"date": d, "ma_sku": m, "y": y.astype(float), "y_cau": y.astype(float), "y_cham": y.astype(float),
                                "qty_out": y, "qty_in": 0, "ton_cuoi_ngay": 100 - y, "la_ngay_nghi": 0, "khuyen_mai": 0, "so_ngay_den_tet": 60,
                                "so_ngay_sau_tet": 14, "cuoi_tuan": (d.weekday >= 5).astype(int), "dau_thang": 0, "cuoi_thang": 0,
                                "trong_tuan_tet": 0, "ngay_sale": 0, "cua_so_sale": 0}))
    df = pd.concat(ra, ignore_index=True)
    df.attrs["known_ahead"] = ["date", "ma_sku", "la_ngay_nghi", "khuyen_mai", "so_ngay_den_tet", "so_ngay_sau_tet", "cuoi_tuan", "dau_thang",
                               "cuoi_thang", "trong_tuan_tet", "ngay_sale", "cua_so_sale"]
    return dict(df=df, lich=None)


@pytest.mark.parametrize("ma_tt, ts", [("naive_tuan", {}), ("tb_truot", {"cua_so": 14}),
                                       ("arima", {"che_do": "Tự đặt bậc", "p": 1, "d": 0, "q": 0, "P": 1, "D": 0, "Q": 0})])
def test_chay_khong_nhin_truoc(ma_tt, ts):
    """Doi het so lieu SAU moc thanh so rac: du bao phai y nguyen (mo hinh chi thay du lieu den ngay moc)."""
    dl = _du_lieu()
    moc = [pd.Timestamp("2024-09-01")]
    a = T.chay(dl, "nhu_cau", ma_tt, ts, moc, 28, ["A"])
    rac = _du_lieu()
    sau = rac["df"].date > moc[0]
    for c in ("y", "y_cau", "y_cham", "qty_out"):
        rac["df"].loc[sau, c] = 9999.0
    b = T.chay(rac, "nhu_cau", ma_tt, ts, moc, 28, ["A"])
    assert np.allclose(a["du_bao"].du_bao.values, b["du_bao"].du_bao.values)
    assert b["chi_so"]["WMAPE"] > 0.9                                   # so that da doi thanh rac -> sai so lon: dung la duoc cham


def test_chay_cham_dung_pham_vi_tam_va_moc():
    dl = _du_lieu()
    moc = [pd.Timestamp("2024-08-01"), pd.Timestamp("2024-08-29")]
    r = T.chay(dl, "nhu_cau", "naive_tuan", {}, moc, 7, ["B"])
    p = r["du_bao"]
    assert set(p.ma_sku) == {"B"} and p.ngay_thu.between(1, 7).all() and len(p) == 14
    assert set(p.moc) == set(moc) and r["chi_so"]["so_diem"] == 14
    assert r["chi_so"]["WMAPE"] == pytest.approx(r["chi_so_moc"]["WMAPE"])    # chinh la cach so sanh


def test_chay_tu_choi_dau_vao_sai():
    dl = _du_lieu()
    with pytest.raises(ValueError):
        T.chay(dl, "nhu_cau", "naive_tuan", {}, [pd.Timestamp("2024-09-01")], 10, ["A"])        # tam khong cho phep
    with pytest.raises(ValueError):
        T.chay(dl, "nhu_cau", "naive_tuan", {}, [pd.Timestamp("2024-09-01")], 28, ["Z"])        # ma khong co
    with pytest.raises(ValueError):
        T.chay(dl, "nhu_cau", "naive_tuan", {}, [pd.Timestamp("2025-12-01")], 28, ["A"])        # moc ngoai du lieu


def test_hoc_sau_tra_lai_cau_hinh_do_an_ca_khi_loi():
    """Man thu nghiem doi tam hang so cua mo_hinh_dl; loi giua chung cung phai tra lai (khong lam hong lan chay chinh cua do an)."""
    import mo_hinh_dl as M
    truoc = {k: getattr(M, k) for k in ("CUA_SO", "AN", "LOP", "DROPOUT", "LUOT_DAU", "LR_DAU", "HAT_GIONG", "MAU_MOI_LUOT")}
    dl = _du_lieu(so_ngay=120)
    dl["df"] = dl["df"].iloc[:-1]                                         # thieu 1 dong -> DuLieu bao loi ngay
    with pytest.raises(AssertionError):
        T._chay_hoc_sau("lstm", {"an": 16, "lop": 1, "so_luot": 1}, dl["df"], None, [pd.Timestamp("2024-03-01")], lambda *a: None)
    assert {k: getattr(M, k) for k in truoc} == truoc


# ------------------------------------------------------------------ mo rong 20/11: hoi quy tuyen tinh, hieu chinh lech, luong nhap kho
def test_kiem_hieu_chinh():
    assert T.kiem_hieu_chinh(None) == dict(che_do=T.HIEU_CHINH[0], phan_tram=0.0)
    for sai in ({"che_do": "x"}, {"che_do": T.HIEU_CHINH[1], "phan_tram": 60}, {"che_do": T.HIEU_CHINH[1], "phan_tram": True}):
        with pytest.raises(ValueError):
            T.kiem_hieu_chinh(sai)


def test_he_so_lech_chan_va_khong_co_diem():
    p = lambda that, db: pd.DataFrame({"y_that": that, "du_bao": db})
    assert T.he_so_lech(p([10.0, 10.0], [5.0, 5.0])) == pytest.approx(2.0)
    assert T.he_so_lech(p([100.0], [10.0])) == 2.0 and T.he_so_lech(p([1.0], [10.0])) == 0.5      # chan 0,5 - 2
    assert T.he_so_lech(p([np.nan], [3.0])) == 1.0 and T.he_so_lech(p([5.0], [0.0])) == 1.0


def test_hieu_chinh_tu_dat_nhan_dung_he_so():
    dl = _du_lieu()
    moc = [pd.Timestamp("2024-09-01")]
    goc = T.chay(dl, "nhu_cau", "naive_tuan", {}, moc, 28, ["A"])
    hc = T.chay(dl, "nhu_cau", "naive_tuan", {}, moc, 28, ["A"], hieu_chinh={"che_do": T.HIEU_CHINH[1], "phan_tram": 10})
    assert np.allclose(hc["du_bao"].du_bao.values, goc["du_bao"].du_bao.values * 1.1)
    assert hc["chi_so_chua_hieu_chinh"]["WMAPE"] == pytest.approx(goc["chi_so"]["WMAPE"])


@pytest.mark.parametrize("ma_tt", ["naive_tuan", "hoi_quy"])
def test_hieu_chinh_tu_dong_va_hoi_quy_khong_nhin_truoc(ma_tt):
    """He so tu dong lay tu moc truoc (28 ngay ket thuc dung ngay moc); hoi quy chi dung lich su: doi so lieu SAU moc -> du bao y nguyen."""
    moc = [pd.Timestamp("2024-09-01")]
    hc = {"che_do": T.HIEU_CHINH[2]}
    a = T.chay(_du_lieu(), "nhu_cau", ma_tt, {}, moc, 28, ["A", "B"], hieu_chinh=hc)
    rac = _du_lieu()
    sau = rac["df"].date > moc[0]
    for c in ("y", "y_cau", "y_cham", "qty_out"):
        rac["df"].loc[sau, c] = 9999.0
    b = T.chay(rac, "nhu_cau", ma_tt, {}, moc, 28, ["A", "B"], hieu_chinh=hc)
    assert np.allclose(a["du_bao"].du_bao.values, b["du_bao"].du_bao.values)
    assert a["them"]["hieu_chinh"][0]["moc"] == moc[0] and set(a["du_bao"].moc) == set(moc)


def test_muc_tieu_nhap_kho_lay_qty_in():
    df = pd.DataFrame({"y": [1.0], "y_cau": [1.0], "y_cham": [1.0], "qty_in": [40], "la_ngay_nghi": [0]})
    assert T.doi_muc_tieu(df, "nhap_kho").y_cham.iloc[0] == 40


@pytest.mark.parametrize("pv", ["Mỗi nhóm hàng một phương trình", "Mỗi mã một phương trình"])
def test_hoi_quy_moi_ma_moi_nhom_khong_nhin_truoc(pv):
    """Hoi quy theo nhom / theo ma: moi nhom hoc rieng; doi so lieu sau moc -> du bao y nguyen."""
    moc = [pd.Timestamp("2024-09-01")]
    def dl_nhom():
        d = _du_lieu()
        d["df"]["nhom_hang"] = d["df"].ma_sku.map({"A": "n1", "B": "n2"})
        return d
    a = T.chay(dl_nhom(), "nhu_cau", "hoi_quy", {"pham_vi": pv}, moc, 28, ["A", "B"])
    rac = dl_nhom()
    sau = rac["df"].date > moc[0]
    for c in ("y", "y_cau", "y_cham", "qty_out"):
        rac["df"].loc[sau, c] = 9999.0
    b = T.chay(rac, "nhu_cau", "hoi_quy", {"pham_vi": pv}, moc, 28, ["A", "B"])
    assert np.allclose(a["du_bao"].du_bao.values, b["du_bao"].du_bao.values)
    assert a["chi_so"]["WMAPE"] < 0.5                                     # chuoi tu tao co chu ky tuan ro: hoi quy phai bat duoc


# ------------------------------------------------------------------ ton kho tinh tu du bao nhu cau (26/11)
def _ton_kho():
    d = pd.date_range("2024-01-01", periods=6)
    xuat, nhap = [5, 7, 4, 0, 9, 6], [0, 0, 20, 0, 0, 0]
    ton, t = [], 30
    for i, (x, n) in enumerate(zip(xuat, nhap)):
        t = t + n - x if i else 30
        ton.append(t)
    return pd.DataFrame({"date": d, "ma_sku": "A", "qty_out": xuat, "qty_in": nhap, "ton_cuoi_ngay": ton, "la_ngay_nghi": 0})


def test_ton_du_kien_dung_khi_du_bao_dung_bang_luong_xuat():
    """Dang thuc ton kho: du bao nhu cau = luong xuat that -> ton du kien = ton that tung ngay."""
    df = _ton_kho()
    moc = df.date[0]
    p = df[df.date > moc][["date", "ma_sku"]].assign(moc=moc, du_bao=df.qty_out[df.date > moc].astype(float).values)
    r = T.ton_du_kien(p, df)
    assert list(r.du_bao) == list(df.ton_cuoi_ngay[1:].astype(float))


def test_ton_du_kien_khong_am_va_doc_ton_ngay_moc():
    df = _ton_kho()
    moc = df.date[2]
    p = df[df.date > moc][["date", "ma_sku"]].assign(moc=moc, du_bao=100.0)
    r = T.ton_du_kien(p, df)
    assert (r.du_bao == 0).all()                                         # du bao nhu cau qua lon: ton chan o 0, khong am
    p2 = p.assign(du_bao=0.0)
    assert list(T.ton_du_kien(p2, df).du_bao) == [df.ton_cuoi_ngay[2]] * 3   # khong ban, khong nhap them: giu ton ngay moc


def test_chay_ton_kho_tu_nhu_cau_khong_nhin_truoc():
    """Ton kho du kien chi dung ton ngay moc + lich nhap + du bao nhu cau: doi so ban sau moc -> du bao ton y nguyen."""
    moc = [pd.Timestamp("2024-09-01")]
    a = T.chay(_du_lieu(), "ton_kho", "naive_tuan", {}, moc, 28, ["A"])
    rac = _du_lieu()
    sau = rac["df"].date > moc[0]
    for c in ("y", "y_cau", "y_cham", "qty_out"):
        rac["df"].loc[sau, c] = 9999.0
    b = T.chay(rac, "ton_kho", "naive_tuan", {}, moc, 28, ["A"])
    assert np.allclose(a["du_bao"].du_bao.values, b["du_bao"].du_bao.values)
    assert "chi_so_nhu_cau" in a["them"] and (a["du_bao"].du_bao >= 0).all()


# ------------------------------------------------------------------ 28/11: so do qua trinh huan luyen (chi doc, khong doi mo hinh)
def test_moc_so_cay_tang_deu_co_dau_cuoi():
    k = T.moc_so_cay(600)
    assert k[0] == 1 and k[-1] == 600 and k == sorted(set(k)) and len(k) <= 41
    assert T.moc_so_cay(5) == [1, 2, 3, 4, 5]


def test_sai_so_theo_so_cay_dung_mo_hinh_da_hoc():
    """Diem cuoi duong hoc (k = so cay) phai bang dung du bao that cua mo hinh; it cay hon thi sai hon tren du lieu hoc."""
    import lightgbm as lgb
    rng = np.random.default_rng(0)
    X = pd.DataFrame({"a": rng.normal(size=600), "b": rng.normal(size=600)})
    y = np.exp(1 + X.a * 0.8) + rng.poisson(1, 600)
    m = lgb.LGBMRegressor(n_estimators=60, objective="tweedie", verbose=-1).fit(X, y)
    ks = T.moc_so_cay(60)
    r = T.sai_so_theo_so_cay(m.booster_, X, y, ks)
    assert [k for k, _, _ in r] == ks
    assert r[-1][1] == pytest.approx(np.abs(y - m.predict(X)).sum())
    assert r[0][1] > r[-1][1] and all(t == pytest.approx(y.sum()) for _, _, t in r)
    assert T.sai_so_theo_so_cay(m.booster_, X.iloc[:0], [], ks) == []


def test_wmape_mang_bo_o_khong_cham():
    y = np.array([[10.0, np.nan], [20.0, 5.0]])
    nghi = np.array([[False, False], [False, True]])
    assert T.wmape_mang(np.array([[12.0, 99.0], [20.0, 0.0]]), y, nghi) == pytest.approx(2 / 30)
    assert np.isnan(T.wmape_mang(np.zeros((1, 1)), np.array([[np.nan]]), np.array([[False]])))


def test_sau_luot_khong_doi_ket_qua_hoc(monkeypatch):
    """Do du bao cua mang sau moi luot (man Thu nghiem) khong duoc lam doi trong so mang hoc ra (cung hat giong, chay CPU)."""
    import types
    import mo_hinh_dl as M
    torch = M.torch
    monkeypatch.setattr(M, "TB", "cpu")
    monkeypatch.setattr(M, "MAU_MOI_LUOT", 1024)
    monkeypatch.setattr(M, "CUA_SO", 14)
    monkeypatch.setattr(M, "AN", 8)
    monkeypatch.setattr(M, "LOP", 2)
    S, Tn, F = 3, 120, 4
    g = torch.Generator().manual_seed(1)
    so_nhom = [(S, 2), (1, 2), (1, 2), (1, 2), (1, 2), (1, 2)]
    d = types.SimpleNamespace(skus=list("abc"), co_dinh=torch.rand(S, Tn, F, generator=g), cat=torch.tensor([[i, 0, 0, 0, 0, 0] for i in range(S)]),
                              so_nhom=so_nhom, nghi=torch.zeros(S, Tn, dtype=torch.bool))
    Y = torch.rand(S, Tn, generator=g) * 10
    m = dict(o=80, Y=Y, co=torch.ones(S, Tn, dtype=torch.bool), tl=torch.ones(S), Z=torch.log1p(Y), tre=torch.zeros(S, Tn, 6))

    def mot_lan(sau_luot):
        torch.manual_seed(5)
        mh = M.MaHoaGiaiMa("lstm", F + 6, so_nhom)
        opt = torch.optim.Adam(mh.parameters(), lr=1e-3)
        torch.manual_seed(9)
        M.hoc(mh, opt, d, m, "l1", 3, 1e-3, sau_luot=sau_luot)
        return [p.detach().clone() for p in mh.parameters()]

    da_do = []
    a = mot_lan(None)
    b = mot_lan(lambda luot, mh: da_do.append(M.du_doan(mh, d, m).shape))
    assert len(da_do) == 3 and all(torch.equal(x, y) for x, y in zip(a, b))


def test_prophet_ghi_thanh_phan_va_thong_tin_hoc():
    dl = _du_lieu(so_ngay=400)
    r = T.chay(dl, "nhu_cau", "prophet", {"ngay_le": False}, [pd.Timestamp("2024-11-01")], 28, ["A"])
    tp = r["them"]["thanh_phan"]
    assert tp["ma"] == "A" and {"Xu hướng", "Mùa trong tuần"} <= set(tp["bang"].thanh_phan)
    assert tp["bang"].date.max() == pd.Timestamp("2024-11-29") and r["them"]["thong_tin_hoc"]["so_mo_hinh"] == 1
    assert len(r["them"]["giay_moc"]) == 1 and r["them"]["du_lieu_hoc"]["so_ma"] == 1
