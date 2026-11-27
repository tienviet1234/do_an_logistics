"""Doi chieu bo M5 dang dung (data/m5, ban sao tren Zenodo, ban ghi 12636070) voi NGUON CHINH THUC: cuoc thi "M5 Forecasting - Accuracy"
tren Kaggle (Dai hoc Nicosia - MOFC to chuc, https://www.kaggle.com/competitions/m5-forecasting-accuracy). Chi doc, khong sua tep nao.
  1. Kich thuoc tung tep va ma bam SHA-256 (de ai cung kiem lai duoc).
  2. So voi mo ta chinh thuc cua cuoc thi (Makridakis va cong su, 2022): 3.049 mat hang, 10 cua hang, 3 bang, 1.941 ngay ban
     (29/01/2011 - 22/05/2016), lich 1.969 ngay (them 28 ngay du bao).
  3. Neu co ban tai tu Kaggle (giai nen vao data/m5_kaggle/): so tung tep, tung byte.
Chay tai thu muc goc:  python src/kiem_m5_chinh_thuc.py      -> reports/kiem_m5_chinh_thuc.md
"""
import hashlib
import os
import sys

import pandas as pd

BAN_DUNG, BAN_KAGGLE, RA = "data/m5", "data/m5_kaggle", "reports/kiem_m5_chinh_thuc.md"
NGUON = "https://www.kaggle.com/competitions/m5-forecasting-accuracy"
MO_TA = dict(mat_hang=3049, cua_hang=10, bang=3, ngay_ban=1941, ngay_lich=1969, ngay_dau="2011-01-29", ngay_cuoi_ban="2016-05-22")


def bam(f):
    h = hashlib.sha256()
    with open(f, "rb") as t:
        for k in iter(lambda: t.read(1 << 20), b""):
            h.update(k)
    return h.hexdigest()


def kiem_mo_ta(thu_muc):
    """So kich thuoc du lieu voi mo ta chinh thuc. Tra ve danh sach (hang muc, chinh thuc, ban dung, dat?)."""
    ban = pd.read_csv(f"{thu_muc}/sales_train_evaluation.csv", usecols=["item_id", "store_id", "state_id"])
    cot = pd.read_csv(f"{thu_muc}/sales_train_evaluation.csv", nrows=0).columns
    lich = pd.read_csv(f"{thu_muc}/calendar.csv", usecols=["date", "d"])
    so_ngay = sum(c.startswith("d_") for c in cot)
    ngay_cuoi = lich.set_index("d").date.get(f"d_{so_ngay}")
    ra = [("Số mặt hàng", MO_TA["mat_hang"], ban.item_id.nunique()), ("Số cửa hàng", MO_TA["cua_hang"], ban.store_id.nunique()),
          ("Số bang", MO_TA["bang"], ban.state_id.nunique()), ("Số dòng (mặt hàng × cửa hàng)", MO_TA["mat_hang"] * MO_TA["cua_hang"], len(ban)),
          ("Số ngày bán", MO_TA["ngay_ban"], so_ngay), ("Số ngày của lịch", MO_TA["ngay_lich"], len(lich)),
          ("Ngày đầu", MO_TA["ngay_dau"], lich.date.min()), ("Ngày bán cuối", MO_TA["ngay_cuoi_ban"], ngay_cuoi)]
    return [(a, b, c, str(b) == str(c)) for a, b, c in ra]


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    so = lambda v: f"{v:,}".replace(",", ".") if isinstance(v, int) else str(v)
    L = ["# Đối chiếu bộ M5 với nguồn chính thức", "",
         f"Nguồn chính thức: cuộc thi **M5 Forecasting – Accuracy** trên Kaggle, do Đại học Nicosia (MOFC) tổ chức: {NGUON}. "
         f"Bản dùng trong đề tài: `{BAN_DUNG}/`, tải từ bản sao trên Zenodo (bản ghi 12636070). Tạo bằng `python src/kiem_m5_chinh_thuc.py`.", "",
         "## 1. Các tệp đang dùng", "", "| Tệp | Kích thước (byte) | SHA-256 |", "|---|---:|---|"]
    tep = sorted(f for f in os.listdir(BAN_DUNG) if f.endswith(".csv"))
    ma = {f: bam(f"{BAN_DUNG}/{f}") for f in tep}
    L += [f"| `{f}` | {so(os.path.getsize(f'{BAN_DUNG}/{f}'))} | `{ma[f]}` |" for f in tep]
    L += ["", "## 2. So với mô tả chính thức của cuộc thi", "", "| Hạng mục | Chính thức | Bản đang dùng | Khớp |", "|---|---:|---:|---|"]
    kq = kiem_mo_ta(BAN_DUNG)
    L += [f"| {a} | {so(b)} | {so(c)} | {'✅' if d else '❌'} |" for a, b, c, d in kq]
    L += ["", "## 3. So từng byte với bản tải từ Kaggle", ""]
    if os.path.isdir(BAN_KAGGLE):
        L += ["| Tệp | Kết quả |", "|---|---|"]
        for f in tep:
            k = f"{BAN_KAGGLE}/{f}"
            L.append(f"| `{f}` | " + ("không có trong bản Kaggle" if not os.path.exists(k) else
                                       ("✅ giống hệt" if bam(k) == ma[f] else "❌ KHÁC") ) + " |")
    else:
        L += [f"Chưa có bản tải từ Kaggle. Cách làm: đăng nhập Kaggle, vào {NGUON}/data, chấp nhận điều lệ cuộc thi, tải "
              "`m5-forecasting-accuracy.zip`, giải nén vào `data/m5_kaggle/`, rồi chạy lại lệnh này."]
    open(RA, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nDa ghi {RA}; mo ta chinh thuc: {'KHOP' if all(d for *_, d in kq) else 'CO CHO LECH'}")
