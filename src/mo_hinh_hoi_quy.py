"""Hoi quy tuyen tinh (Ridge) trong KET QUA CHINH (them 26/11/2026 theo yeu cau cua giang vien, SAU khi da chon mo hinh du bao).
Luat ghi TRUOC khi chay (giong cac mo hinh khac cua do an):
  1. Cau hinh chon CHI tren validation2: luoi 12 cau hinh = pham vi phuong trinh (chung / moi nhom hang / moi ma)
     x lich le (co / khong) x alpha (1 / 10); giu cau hinh WMAPE validation2 thap nhat.
  2. Tap kiem tra chay DUNG MOT LAN voi cau hinh da chon (chay lai bi tu choi).
  3. Cach chay nhu cac mo hinh cap nhat moi tuan: moc cach 7 ngay, cham tren ban du bao moi nhat cua moi ngay.
  4. Khong doi mo hinh duoc chon cua do an (luat chon da chay xong tren validation2); hoi quy chi them vao bang so sanh.
Chay TAI thu muc nguon (goc du an = bo mo phong; du_lieu_nguon/m5 = so ban that M5):
  python src/mo_hinh_hoi_quy.py --buoc chon        -> reports/hoi_quy_trang_thai.json + dong hoi_quy_tuan / validation2
  python src/mo_hinh_hoi_quy.py --buoc test        -> dong hoi_quy_tuan / test (1 lan)
"""
import itertools
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from danh_gia import backtest, folds, keep_awake, load, save_results  # noqa: E402

TEN = "hoi_quy_tuan"
STATE = "reports/hoi_quy_trang_thai.json"
LUOI = [dict(pham_vi=pv, su_kien=sk, alpha=al) for pv, sk, al in itertools.product(
    ("Một phương trình chung cho mọi mã", "Mỗi nhóm hàng một phương trình", "Mỗi mã một phương trình"), (True, False), (1.0, 10.0))]


def ban_moi_nhat(p):
    return p.sort_values("ngay_thu").drop_duplicates(["date", "ma_sku"]).sort_values(["moc", "ma_sku", "date"])


def wmape(p):
    g = p.dropna(subset=["y_cham"])
    return float((g.y_cham - g.du_bao).abs().sum() / g.y_cham.sum())


def chay(df, ts, tap):
    import thu_nghiem as T
    fn = T._ham_hoi_quy(T.day_du("hoi_quy", ts), df, {})
    return ban_moi_nhat(backtest(fn, df, folds(tap, step=7), name=TEN, verbose=False))


def ghi_chu(ts):
    return (f"Hoi quy tuyen tinh Ridge ({ts['pham_vi']}, lich le {'co' if ts['su_kien'] else 'khong'}, alpha {ts['alpha']:g}; chon tren validation2), "
            "cap nhat moi 7 ngay; them 26/11 theo yeu cau giang vien, khong tham gia chon mo hinh")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv
    buoc = a[a.index("--buoc") + 1] if "--buoc" in a else ""
    st = json.load(open(STATE, encoding="utf-8")) if os.path.exists(STATE) else {}
    keep_awake(True)
    df = load()
    if buoc == "chon":
        if "test" in st:
            raise SystemExit("Da chay test: khong chon lai cau hinh")
        kq = []
        for ts in LUOI:
            t0 = time.time()
            p = chay(df, ts, "validation2")
            kq.append(dict(ts, WMAPE=wmape(p), giay=round(time.time() - t0)))
            print(kq[-1], flush=True)
        tot = min(kq, key=lambda r: r["WMAPE"])
        chon = {k: tot[k] for k in ("pham_vi", "su_kien", "alpha")}
        save_results(TEN, chay(df, chon, "validation2"), df, "validation2", ghi_chu(chon))
        st = dict(luoi=kq, chon=chon)
        json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("CHON:", chon, "WMAPE validation2", round(tot["WMAPE"], 4))
    elif buoc == "test":
        if "chon" not in st:
            raise SystemExit("Chua chon cau hinh: chay --buoc chon truoc")
        if "test" in st:
            raise SystemExit("Luat: tap kiem tra chi chay mot lan")
        t0 = time.time()
        r = save_results(TEN, chay(df, st["chon"], "test"), df, "test", ghi_chu(st["chon"]))
        st["test"] = r[["WMAPE", "WMAPE_tuan", "MAE", "RMSE", "MASE", "Bias_pct"]].round(4).to_dict("records")[0]
        json.dump(st, open(STATE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("TEST", st["test"], round(time.time() - t0), "giay")
    else:
        raise SystemExit(__doc__)
    keep_awake(False)
