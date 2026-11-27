"""Cho xem bo M5 GOC va chung minh ban chuyen doi chi CONG 10 cua hang, khong sua so (chi doc, khong ghi gi).
Chay tai thu muc goc:  python src/xem_m5_goc.py [ma_hang] [ngay_dau]
  Mac dinh: ma dau tien co ban o ngay dau du lieu. In: cac tep goc va kich thuoc; 10 dong goc (10 cua hang) cua 1 ma trong 7 ngay;
  tong 10 cua hang; dong tuong ung trong ban da chuyen doi (du_lieu_nguon/m5/data/clean/giao_dich_sach.csv); doi chieu toan bo 121 ma.
"""
import os
import sys

import pandas as pd

GOC, CHUYEN = "data/m5", "du_lieu_nguon/m5/data/clean/giao_dich_sach.csv"
SO_NGAY = 7

print("1. Các tệp gốc của M5 (tải từ Zenodo, bản sao bộ dữ liệu cuộc thi M5 trên Kaggle):")
for f in sorted(os.listdir(GOC)):
    print(f"   {f:<28} {os.path.getsize(f'{GOC}/{f}') / 2**20:7.1f} MB")

cal = pd.read_csv(f"{GOC}/calendar.csv", usecols=["d", "date"])
ngay_cua = dict(zip(cal.d, cal.date))
sach = pd.read_csv(CHUYEN, encoding="utf-8-sig")
ma = sys.argv[1] if len(sys.argv) > 1 else sorted(sach[(sach.date == sach.date.min()) & (sach.qty_out > 0)].ma_sku)[0]
tu = sys.argv[2] if len(sys.argv) > 2 else sach.date.min()
cot = [d for d, n in ngay_cua.items() if n >= tu][:SO_NGAY]

hdr = pd.read_csv(f"{GOC}/sales_train_evaluation.csv", nrows=0).columns
goc = pd.read_csv(f"{GOC}/sales_train_evaluation.csv", usecols=["item_id", "store_id", "state_id"] + cot)
mot = goc[goc.item_id == ma].set_index("store_id")[cot].rename(columns=ngay_cua)
print(f"\n2. Tệp gốc sales_train_evaluation.csv: {len(goc):,} dòng (mã × cửa hàng) × {len(hdr) - 6:,} cột ngày".replace(",", "."))
print(f"   Mã {ma}, {SO_NGAY} ngày từ {tu}: mỗi dòng là MỘT cửa hàng (gốc)")
print(mot.to_string())
print("   " + "-" * 60)
tong = mot.sum()
print(f"   {'TỔNG 10 cửa hàng':<16}" + "".join(f"{int(v):>12}" for v in tong))

ban = sach[(sach.ma_sku == ma) & sach.date.isin(tong.index)].set_index("date").qty_out
print(f"\n3. Bản đã chuyển đổi ({CHUYEN}), cùng mã, cùng ngày:")
print(f"   {'qty_out':<16}" + "".join(f"{int(ban[d]):>12}" for d in tong.index))
print("   → " + ("TRÙNG: chỉ cộng 10 cửa hàng, không sửa số." if (ban[tong.index].values == tong.values).all() else "KHÁC: cần kiểm tra."))

print("\n4. Đối chiếu toàn bộ 121 mã × mọi ngày:")
mau = sorted(sach.ma_sku.unique())
day = pd.read_csv(f"{GOC}/sales_train_evaluation.csv", usecols=lambda c: c == "item_id" or c.startswith("d_"))
day = day[day.item_id.isin(mau)].groupby("item_id").sum().T
day.index = pd.Index([ngay_cua[d] for d in day.index])
dai = day.stack().rename("goc").reset_index().set_axis(["date", "ma_sku", "goc"], axis=1)
x = sach.merge(dai, on=["date", "ma_sku"], how="outer", indicator=True)
lech = (x.qty_out - x.goc).abs()
print(f"   {len(x):,} dòng; thiếu ở một bên: {(x._merge != 'both').sum()}; dòng lệch số: {(lech > 0).sum()}".replace(",", "."))
bo = f"{goc.item_id.nunique() - len(mau):,}".replace(",", ".")
print(f"   Giữ {len(mau)} / {goc.item_id.nunique():,} mã".replace(",", ".") + f"; bỏ {bo} mã không nằm trong mẫu; "
      f"chi tiết {goc.store_id.nunique()} cửa hàng ở {goc.state_id.nunique()} bang đã được cộng lại.")
