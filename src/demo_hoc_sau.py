"""Chay HUAN LUYEN that mo hinh hoc sau truoc mat nguoi xem (bao cao tien do / bao ve), khong doc ket qua co san.
Dung dung ma huan luyen cua do an (src/mo_hinh_dl.py: DuLieu, make_model, hoc), cung cau hinh, cung hat giong:
  1. In card do hoa, kich thuoc du lieu, so tham so mo hinh.
  2. Kiem tra khong nhin truoc: doi het nhu cau sau moc thanh so rac, dau vao mo hinh phai y nguyen.
  3. Hoc tai moc dau tien cua tap kiem dinh validation2: 3 mo hinh (3 hat giong) x 30 luot, in loss tung luot.
  4. Du bao 28 ngay cho 121 ma, cham WMAPE tren nhu cau that cua 28 ngay do.
  5. So voi du bao DA LUU tu lan chay chinh (reports/du_bao/dl/<cell>_tuan_validation2.csv): trung thi ket qua bao cao
     dung la do chinh ma nay tao ra.
Chay: python src/demo_hoc_sau.py [--cell lstm|rnn]     (khoang 2 phut tren RTX 3050)
"""
import os
import sys
import time

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, os.path.dirname(__file__))
import mo_hinh_dl as M  # noqa: E402
from danh_gia import load, folds, backtest  # noqa: E402

loai = sys.argv[sys.argv.index("--cell") + 1] if "--cell" in sys.argv else "lstm"
VACH = "-" * 78


def muc(t):
    print(f"\n{VACH}\n{t}\n{VACH}", flush=True)


muc("1. Thiết bị và dữ liệu")
print(f"Thư viện PyTorch {torch.__version__}; thiết bị: {M.TB}", flush=True)
if torch.cuda.is_available():
    tc = torch.cuda.get_device_properties(0)
    print(f"Card đồ họa: {tc.name}, bộ nhớ {tc.total_memory / 2**30:.1f} GB", flush=True)
t0 = time.time()
df = load()
d = M.DuLieu(df)
print(f"Dữ liệu: {len(d.skus)} mã × {len(d.ngay)} ngày × {d.co_dinh.shape[2] + 6} đặc trưng (đọc {time.time() - t0:.0f} giây)", flush=True)
ham = M.doc_state()["chon_ham"]["chon"]
moc = folds(M.VAL, step=7)[0]
so = lambda v: f"{v:,}".replace(",", ".")
print(f"Mô hình: {loai.upper()} mã hóa – giải mã, hàm mất mát {ham} (chọn theo luật trên validation2), "
      f"{M.LUOT_DAU} lượt học, mỗi lượt {so(M.MAU_MOI_LUOT)} mẫu, lô {M.BATCH}", flush=True)
mau = M.MaHoaGiaiMa(loai, d.co_dinh.shape[2] + 6, d.so_nhom)
print(f"Số tham số của một mô hình: {sum(p.numel() for p in mau.parameters()):,}".replace(",", "."), flush=True)

muc(f"2. Kiểm tra không nhìn trước tại mốc {moc.date()}")
M.kiem_khong_nhin_truoc(d, moc)
print("Đổi toàn bộ nhu cầu sau mốc thành số rác (1.000.000): mọi đầu vào của mô hình giữ nguyên → ĐẠT", flush=True)

muc(f"3. Huấn luyện tại mốc {moc.date()} (3 mô hình × {M.LUOT_DAU} lượt)")
dau = {}


def bao(k, luot, loss):
    if luot == 1:
        dau[k] = time.time()
        print(f"Mô hình {k + 1}/3 (hạt giống {M.HAT_GIONG[k]})", flush=True)
    if luot in (1, 2, 3, 5, 10, 15, 20, 25, 30) or luot % 5 == 0:
        bo_nho = f", bộ nhớ GPU {torch.cuda.max_memory_allocated() / 2**20:.0f} MB" if torch.cuda.is_available() else ""
        print(f"   lượt {luot:>2}/{M.LUOT_DAU}: loss {loss:.4f}   ({time.time() - dau[k]:.0f} giây{bo_nho})", flush=True)


t0 = time.time()
p = backtest(M.make_model(d, loai, ham, f"{loai}/demo", bao=bao), df, [moc], name=loai, verbose=False)
print(f"Học xong và dự báo 28 ngày cho {p.ma_sku.nunique()} mã trong {time.time() - t0:.0f} giây", flush=True)

muc("4. Chấm trên nhu cầu thật của 28 ngày sau mốc")
g = p.dropna(subset=["y_cham"])
wmape = (g.y_cham - g.du_bao).abs().sum() / g.y_cham.sum()
print(f"WMAPE mốc này: {wmape:.4f} (tính trên {so(len(g))} điểm mã × ngày có nhu cầu tin được)", flush=True)

muc("5. So với dự báo đã lưu từ lần chạy chính của đồ án")
f = f"{M.THU_MUC}/{loai}_tuan_validation2.csv"
cu = pd.read_csv(f, parse_dates=["date", "moc"])
cu = cu[cu.moc == moc][["date", "ma_sku", "du_bao"]]
x = cu.merge(p[["date", "ma_sku", "du_bao"]], on=["date", "ma_sku"], suffixes=("_luu", "_vua_hoc"))
lech = (x.du_bao_luu - x.du_bao_vua_hoc).abs()
print(f"Tệp đã lưu: {f}", flush=True)
print(f"Số dòng so được: {so(len(x))} / {so(len(cu))}; lệch tuyệt đối lớn nhất {lech.max():.6f}, trung bình {lech.mean():.6f} "
      f"(dự báo trung bình {x.du_bao_luu.mean():.2f} đơn vị/ngày)", flush=True)
if len(x) == len(cu) and lech.max() < 1e-3:
    print("KẾT LUẬN: TRÙNG. Dự báo trong đồ án đúng là do mã huấn luyện này tạo ra.", flush=True)
else:
    print("KẾT LUẬN: CÓ LỆCH. Ghi lại để kiểm tra (card đồ họa có thể cho sai số làm tròn khác nhau giữa các lần).", flush=True)
