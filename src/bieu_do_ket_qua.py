"""Bieu do ket qua cho Chuong 4 (GD E va GD F). DOC TU CO SO DU LIEU.
Chay: python src/nap_database.py && python src/ton_kho.py && python src/bieu_do_ket_qua.py
Dau ra: reports/ket_qua/k01..k07.png (k07 can chay src/do_nhay.py truoc), reports/bao_cao_bieu_do_ket_qua.md
Mau co dinh theo doi tuong (giong nhau o moi hinh): thuc te = den, AI duoc chon = xanh duong,
du bao moc (TB truot 28) = cam, Prophet = xanh ngoc, LightGBM = vang, hien trang = xam.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
from kiem_tra_du_lieu import cac_moc_o_giua, nguon_du_lieu  # noqa: E402
from csdl import doc, ma_vi_du, ngay_su_kien  # noqa: E402

OUT = "reports/ket_qua"
REPORT = "reports/bao_cao_bieu_do_ket_qua.md"
os.makedirs(OUT, exist_ok=True)

SURFACE, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e6e5e0"
BLUE, ORANGE, AQUA, YELLOW = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
BAND = "#f0efec"
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK2, "xtick.color": MUTED, "ytick.color": MUTED,
    "text.color": INK, "axes.titlecolor": INK, "axes.titleweight": "bold", "axes.titlesize": 12,
    "axes.titlelocation": "left", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
    "lines.linewidth": 1.8, "savefig.dpi": 200, "savefig.bbox": "tight", "legend.frameon": False,
})
NOTE = nguon_du_lieu()["ghi_chu"]
SO_MA = doc("SELECT COUNT(*) AS n FROM dm_sku").n.iloc[0]
TET_KY = [x for x in ngay_su_kien("tet") if doc("SELECT MIN(ngay) a, MAX(ngay) b FROM mo_phong_ngay").a.iloc[0] <= x <= doc("SELECT MAX(ngay) b FROM mo_phong_ngay").b.iloc[0]]
vn = lambda v, nd=1: f"{v:,.{nd}f}".replace(",", "_").replace(".", ",").replace("_", ".")
CHON = doc("SELECT ma_mo_hinh FROM mo_hinh WHERE duoc_chon = 1").ma_mo_hinh.iloc[0]
MOC = "tb_truot_28_tuan"     # du bao moc, cap nhat moi tuan nhu mo hinh duoc chon (docs/10 muc 9.6)
TEN = {CHON: "AI (kết hợp, cập nhật mỗi tuần, được chọn)", "ket_hop_v3": "AI v3 (cập nhật mỗi 28 ngày)", "lightgbm": "LightGBM",
       "lstm_tuan": "LSTM (không được chọn)", "rnn_tuan": "RNN (không được chọn)", "prophet": "Prophet", MOC: "TB trượt 28 ngày, cập nhật mỗi tuần (mốc)", "tb_truot_28": "TB trượt 28 ngày, mỗi 28 ngày",
       "seasonal_naive_7": "Seasonal Naive", "croston_sba": "Croston SBA", "tsb": "TSB", "ets": "ETS", "naive": "Naive",
       "hoi_quy_tuan": "Hồi quy tuyến tính (Ridge)"}
MAU = {CHON: BLUE, "ket_hop_v3": "#86b6ef", MOC: ORANGE, "tb_truot_28": "#f2b48f", "prophet": AQUA, "lightgbm": YELLOW, "hoi_quy_tuan": "#7b4fb3"}
CS_TEN = {"hien_trang": "Hiện trạng*", "cong_thuc_du_bao_moc": "Công thức + dự báo mốc",
          "cong_thuc_du_bao_ai": "Công thức + dự báo AI", "cong_thuc_du_bao_ai_hc": "AI + hiệu chỉnh lệch"}
CS_MAU = {"hien_trang": MUTED, "cong_thuc_du_bao_moc": ORANGE, "cong_thuc_du_bao_ai": "#86b6ef", "cong_thuc_du_bao_ai_hc": BLUE}

lines = []
def save(fig, name, caption, note=NOTE, y_note=-0.06):
    fig.text(0.0, y_note, note, fontsize=8, color=MUTED, ha="left", va="top", transform=fig.transFigure)
    fig.savefig(f"{OUT}/{name}"); plt.close(fig)
    lines.append(f"- `{name}`: {caption}")
    print(name)


# ---------- k01: xep hang mo hinh (WMAPE tap test) ----------
r = doc("""SELECT k.ma_mo_hinh, k.wmape, k.bias_pct FROM ket_qua_mo_hinh k JOIN mo_hinh m USING (ma_mo_hinh)
           WHERE k.tap = 'test' AND m.pham_vi LIKE 'Toan bo%' AND k.ma_mo_hinh IN ({})""".format(
        ",".join(f"'{m}'" for m in TEN)))
r = r.sort_values("wmape", ascending=True)
fig, ax = plt.subplots(figsize=(8, 4.2))
cols = [MAU.get(m, "#b7d3f6") for m in r.ma_mo_hinh]
bars = ax.barh([TEN[m] for m in r.ma_mo_hinh], r.wmape * 100, color=cols, height=0.62)
for b, v in zip(bars, r.wmape * 100):
    ax.text(v + 0.8, b.get_y() + b.get_height() / 2, f"{vn(v)}%", va="center", fontsize=9, color=INK2)
ax.invert_yaxis(); ax.grid(axis="y", visible=False)
from matplotlib.patches import Patch  # noqa: E402
chu_giai = [(MAU[CHON], "Mô hình AI được chọn"), (MAU["ket_hop_v3"], "Cùng mô hình, cập nhật mỗi 28 ngày"),
            (MAU["lightgbm"], "LightGBM (thành phần của AI)"), (MAU["prophet"], "Prophet (thành phần của AI)"),
            (MAU[MOC], "Dự báo mốc để so sánh"), (MAU["tb_truot_28"], "Mốc, cập nhật mỗi 28 ngày"),
            (MAU["hoi_quy_tuan"], "Hồi quy tuyến tính (thêm theo góp ý)"), ("#b7d3f6", "Mô hình khác đã thử")]
ax.legend([Patch(color=c) for c, _ in chu_giai], [t for _, t in chu_giai], fontsize=8.5, loc="upper center", bbox_to_anchor=(0.45, -0.17),
          ncol=3, title="Màu cột", title_fontsize=9)                                   # duoi bieu do: anh khong rong them, Word khong thu nho
ax.set_xlabel("WMAPE trên tập test (%, thấp hơn là tốt hơn)")
ax.set_title("Sai số dự báo theo ngày của các mô hình (tập test)")
w_ = lambda m: vn(r[r.ma_mo_hinh == m].wmape.iloc[0] * 100)
save(fig, "k01_xep_hang_mo_hinh.png",
     f"AI được chọn (cập nhật mỗi tuần) sai {w_(CHON)}% (cùng mô hình cập nhật mỗi 28 ngày: {w_('ket_hop_v3')}%); "
     f"mốc TB trượt 28 ngày cập nhật mỗi tuần {w_(MOC)}% (mỗi 28 ngày: {w_('tb_truot_28')}%); Seasonal Naive {w_('seasonal_naive_7')}%. "
     "Hai mô hình cập nhật mỗi tuần chấm trên bản mới nhất cho mỗi ngày (cách dùng thật); các mô hình khác chấm trên mốc 28 ngày "
     "× 28 ngày.", y_note=-0.33)                                      # duoi chu thich mau cot

# ---------- k02: du bao vs thuc te quanh Tet 2026 va Trung thu 2026 (tong toan kho) ----------
def tong_moc(moc, models):
    d = doc(f"""SELECT ma_mo_hinh, ngay, SUM(du_bao) AS du_bao, SUM(thuc_te) AS thuc_te, COUNT(thuc_te) AS n
                FROM du_bao WHERE tap = 'test' AND moc = ? AND ma_mo_hinh IN ({",".join("?" * len(models))})
                GROUP BY ma_mo_hinh, ngay""", (moc, *models))
    d["ngay"] = pd.to_datetime(d.ngay)
    return d
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), sharey=False)
cac_moc = doc("SELECT DISTINCT moc FROM du_bao WHERE tap = 'test' AND ma_mo_hinh = ? ORDER BY moc", (CHON,)).moc.tolist()
dinh_k02 = []
for ax, (moc_ts, loai) in zip(axes, cac_moc_o_giua(cac_moc, {"Tết": ngay_su_kien("tet"), "Trung thu": ngay_su_kien("trung_thu")})):
    moc = moc_ts.strftime("%Y-%m-%d")
    ten = f"Mốc {moc_ts:%d/%m/%Y}" + (f" (trước {loai})" if loai else "")
    models = [CHON, MOC]
    d = tong_moc(moc, models)
    a = d[d.ma_mo_hinh == CHON].sort_values("ngay")
    act = a.thuc_te.where(a.n >= np.ceil(SO_MA * 100 / 121))   # chi ve ngay du ma co nhu cau tin duoc
    ax.plot(a.ngay, act, color=INK, linewidth=2.2, label="Thực tế (nhu cầu tin được)")
    for m in models:
        x = d[d.ma_mo_hinh == m].sort_values("ngay")
        ax.plot(x.ngay, x.du_bao, color=MAU[m], label=TEN[m], linestyle="-" if m == CHON else "--")
    ax.set_title(ten, fontsize=11)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m")); ax.set_ylim(bottom=0)
    ax.set_ylabel(f"Tổng {SO_MA} SKU (đơn vị/ngày)")
    dinh_k02.append(f"{ten}: đỉnh thực tế {vn(act.max(), 0)}, đỉnh dự báo AI {vn(a.du_bao.max(), 0)}, đỉnh mốc {vn(d[d.ma_mo_hinh == MOC].du_bao.max(), 0)}")
h_, l_ = axes[0].get_legend_handles_labels()
fig.legend(h_, l_, loc="lower center", ncol=3, fontsize=9, bbox_to_anchor=(0.5, -0.02))    # chu thich chung, khong de len duong
fig.suptitle("Dự báo 28 ngày tới so với thực tế, tổng toàn kho", x=0.0, ha="left", fontweight="bold")
fig.tight_layout(rect=(0, 0.07, 1, 1))
save(fig, "k02_du_bao_vs_thuc_te_tet.png", "; ".join(dinh_k02) + ". Ngày thiếu dữ liệu tin được (kho đóng cửa) để trống.")

# ---------- k03: WMAPE theo nhom XYZ ----------
g = doc(f"""SELECT ma_mo_hinh, wmape_x, wmape_y, wmape_z FROM ket_qua_mo_hinh
            WHERE tap = 'test' AND ma_mo_hinh IN ('{CHON}', 'prophet', 'lightgbm', '{MOC}')""").set_index("ma_mo_hinh")
order = [MOC, "prophet", "lightgbm", CHON]
fig, ax = plt.subplots(figsize=(8, 4))
x = np.arange(3); w = 0.2
for k, m in enumerate(order):
    vals = g.loc[m, ["wmape_x", "wmape_y", "wmape_z"]].values * 100
    bs = ax.bar(x + (k - 1.5) * w, vals, width=w - 0.02, color=MAU[m], label=TEN[m])
    if m in (CHON, MOC):
        for b, v in zip(bs, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + 2, f"{vn(v, 0)}", ha="center", fontsize=8, color=INK2)
ax.set_xticks(x, ["X (ổn định)", "Y", "Z (mùa vụ)"]); ax.grid(axis="x", visible=False)
ax.set_ylabel("WMAPE (%)"); ax.legend(fontsize=9, loc="upper left")
ax.set_title("Sai số dự báo theo nhóm hàng (tập test)")
save(fig, "k03_sai_so_theo_nhom.png", f"Lợi ích lớn nhất của AI ở nhóm mùa vụ Z (TB trượt {vn(g.loc[MOC, 'wmape_z'] * 100, 0)}% → "
     f"AI {vn(g.loc[CHON, 'wmape_z'] * 100, 0)}%); nhóm ổn định X chênh ít hơn ({vn(g.loc[MOC, 'wmape_x'] * 100, 0)}% → "
     f"{vn(g.loc[CHON, 'wmape_x'] * 100, 0)}%).")

# ---------- k04: tong gia tri ton kho theo ngay, 4 chinh sach ----------
t = doc("""SELECT m.ma_chinh_sach, m.ngay, SUM(m.ton_cuoi * s.gia_von) / 1e9 AS ty
           FROM mo_phong_ngay m JOIN dm_sku s USING (ma_sku) GROUP BY 1, 2""")
t["ngay"] = pd.to_datetime(t.ngay)
fig, ax = plt.subplots(figsize=(11, 4.2))
for cs in ["hien_trang", "cong_thuc_du_bao_moc", "cong_thuc_du_bao_ai", "cong_thuc_du_bao_ai_hc"]:
    x = t[t.ma_chinh_sach == cs].sort_values("ngay")
    ax.plot(x.ngay, x.ty, color=CS_MAU[cs], label=CS_TEN[cs], linewidth=2.2 if cs == "cong_thuc_du_bao_ai_hc" else 1.5)
ax.xaxis.set_major_formatter(mdates.DateFormatter("%m/%Y"))
ax.set_ylabel("Giá trị tồn kho (tỷ đ)"); ax.set_ylim(bottom=0); ax.legend(fontsize=9, ncol=2, loc="upper left")
ax.set_title("Giá trị tồn kho cuối ngày theo chính sách (mô phỏng 12 tháng test, mức phục vụ 95%)")
save(fig, "k04_ton_kho_theo_thoi_gian.png", "Tồn kho theo thời gian của 4 chính sách" + ("; các đỉnh trước Tết là hàng chuẩn bị cho mùa cao điểm." if TET_KY else "."),
     NOTE + " *Hiện trạng: người lập kế hoạch trong dữ liệu biết trước nhu cầu kỳ vọng (lệch ±10%).")

# ---------- k05: bang truoc - sau (2 o: fill rate, chi phi lien quan) ----------
v = doc("SELECT * FROM v_so_sanh_chinh_sach WHERE muc_phuc_vu = 0.95").set_index("ma_chinh_sach")
order = ["hien_trang", "cong_thuc_du_bao_moc", "cong_thuc_du_bao_ai", "cong_thuc_du_bao_ai_hc"]
fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for ax, col, ten, fmt in [(axes[0], "fill_rate_pt", "Tỷ lệ đáp ứng (Fill Rate, %)", lambda x: f"{vn(x, 1)}%"),
                          (axes[1], "chi_phi_lien_quan_trieu", "Chi phí liên quan (tỷ đ)", lambda x: vn(x / 1000, 2))]:
    vals = v.loc[order, col].values
    bs = ax.bar([CS_TEN[c] for c in order], vals, color=[CS_MAU[c] for c in order], width=0.6)
    for b, val in zip(bs, vals):
        ax.text(b.get_x() + b.get_width() / 2, val * 1.01, fmt(val), ha="center", va="bottom", fontsize=9, color=INK2)
    ax.set_title(ten, fontsize=11); ax.grid(axis="x", visible=False)
    ax.tick_params(axis="x", labelsize=8.5, rotation=12)
axes[0].set_ylim(80, 100); axes[0].axhline(95, color=MUTED, linestyle="--", linewidth=1)
axes[0].text(1, 95.3, "mục tiêu 95%", fontsize=8, color=MUTED, ha="center", va="bottom")
axes[1].set_yticks(axes[1].get_yticks(), [vn(y / 1000, 0) for y in axes[1].get_yticks()])
fig.suptitle("Trước – sau: so sánh chính sách đặt hàng (12 tháng test, mức phục vụ 95%)", x=0.0, ha="left", fontweight="bold")
fig.tight_layout()
save(fig, "k05_truoc_sau.png", f"Chi phí liên quan = đặt hàng + lưu kho + lợi nhuận mất do thiếu hàng. Cùng công thức, AI giảm "
     f"{vn((1 - v.loc['cong_thuc_du_bao_ai_hc', 'chi_phi_lien_quan_trieu'] / v.loc['cong_thuc_du_bao_moc', 'chi_phi_lien_quan_trieu']) * 100, 0)}% so với dự báo mốc.",
     NOTE + " *Hiện trạng: người lập kế hoạch trong dữ liệu biết trước nhu cầu kỳ vọng (lệch ±10%), mạnh hơn thực tế.")

# ---------- k06: "rang cua" ton kho 1 SKU (mi goi) duoi chinh sach AI ----------
MA_VD = ma_vi_du()
ky = doc("SELECT MIN(ngay) a, MAX(ngay) b FROM mo_phong_ngay").iloc[0]
tam = pd.Timestamp(TET_KY[0]) if TET_KY else pd.Timestamp(ky.a) + (pd.Timestamp(ky.b) - pd.Timestamp(ky.a)) / 2
s = doc("""SELECT ngay, ton_cuoi, rop, dat_hang, nhap, nhu_cau FROM mo_phong_ngay
           WHERE ma_chinh_sach = 'cong_thuc_du_bao_ai_hc' AND ma_sku = ? AND ngay BETWEEN ? AND ?""",
        (MA_VD, (tam - pd.Timedelta(days=78)).strftime("%Y-%m-%d"), (tam + pd.Timedelta(days=42)).strftime("%Y-%m-%d")))
s["ngay"] = pd.to_datetime(s.ngay)
ten_sku, don_vi = doc("SELECT ten_sku, don_vi FROM dm_sku WHERE ma_sku = ?", (MA_VD,)).iloc[0]
fig, ax = plt.subplots(figsize=(11, 4.2))
ax.plot(s.ngay, s.ton_cuoi, color=BLUE, linewidth=1.8, label="Tồn cuối ngày", drawstyle="steps-post")
ax.plot(s.ngay, s.rop, color=ORANGE, linewidth=1.4, linestyle="--", label="Điểm đặt hàng (ROP)")
od = s[s.dat_hang > 0]
ax.scatter(od.ngay, od.ton_cuoi, s=36, color=INK, zorder=3, label="Ngày đặt hàng")
rc = s[s.nhap > 0]
ax.scatter(rc.ngay, rc.ton_cuoi, s=36, marker="^", color=AQUA, edgecolor=SURFACE, zorder=3, label="Hàng về")
ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m")); ax.set_ylim(bottom=0)
ax.set_ylabel(f"Đơn vị ({don_vi})"); ax.legend(fontsize=9, ncol=4, loc="upper left")
ax.set_title(f"Mô hình răng cưa: tồn kho, điểm đặt hàng và các lần đặt – {MA_VD} {ten_sku} (AI + hiệu chỉnh)")
save(fig, "k06_rang_cua_sku001.png", "Mỗi khi tồn + hàng đang về chạm ROP thì đặt hàng" + ("; ROP tăng trước Tết theo dự báo." if TET_KY else ".") + " Minh họa thực tế cho lý thuyết EOQ/ROP ở Chương 2.")

# ---------- k07: thu do nhay - tac cang va lead time dai them (can chay src/do_nhay.py truoc) ----------
try:
    dn = doc("SELECT * FROM v_do_nhay")
except Exception:
    dn = pd.DataFrame()
if len(dn):
    order = ["cong_thuc_du_bao_moc", "cong_thuc_du_bao_ai", "cong_thuc_du_bao_ai_hc"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1.2, 1]})
    ax = axes[0]
    for cs in order:
        goc = dn[(dn.ma_kich_ban == "goc") & (dn.ma_chinh_sach == cs)].fill_rate_pt.iloc[0]
        tc = dn[(dn.nhom == "tac_cang") & (dn.ma_chinh_sach == cs)].groupby("tham_so").fill_rate_pt.agg(["mean", "min", "max"])
        k = np.r_[0, tc.index.values]
        ax.fill_between(k, np.r_[goc, tc["min"]], np.r_[goc, tc["max"]], color=CS_MAU[cs], alpha=0.15, linewidth=0)
        ax.plot(k, np.r_[goc, tc["mean"]], color=CS_MAU[cs], marker="o", label=CS_TEN[cs])
        ax.text(k[-1] + 0.15, tc["mean"].iloc[-1], f"{vn(tc['mean'].iloc[-1])}%", va="center", fontsize=8.5, color=INK2)
    ax.set_xticks([0, 3, 5, 7], ["Không tắc", "+3 ngày", "+5 ngày", "+7 ngày"]); ax.set_xlim(-0.3, 7.9)
    ax.set_ylabel("Fill Rate (%)"); ax.legend(fontsize=9, loc="lower left")
    ax.set_title("Tắc cảng 3 tuần, hàng về trễ thêm\n(trung bình 13 đợt; dải màu: đợt tốt nhất – xấu nhất)", fontsize=10.5)
    ax = axes[1]
    kb = [("goc", "Bình thường"), ("lead_time_2", "LT +2 ngày,\nkhông cập nhật"), ("lead_time_2_cap_nhat", "LT +2 ngày,\ncó cập nhật")]
    x = np.arange(len(kb)); w = 0.26
    for j, cs in enumerate(order):
        vals = [dn[(dn.ma_kich_ban == m) & (dn.ma_chinh_sach == cs)].fill_rate_pt.iloc[0] for m, _ in kb]
        bs = ax.bar(x + (j - 1) * w, vals, width=w - 0.03, color=CS_MAU[cs], label=CS_TEN[cs])
        if cs == "cong_thuc_du_bao_ai_hc":
            for b, val in zip(bs, vals):
                ax.text(b.get_x() + b.get_width() / 2, val + 0.3, f"{vn(val)}%", ha="center", fontsize=8.5, color=INK2)
    ax.set_xticks(x, [t for _, t in kb], fontsize=9); ax.set_ylim(80, 103); ax.legend(fontsize=8, loc="upper center", ncol=3, columnspacing=0.8); ax.grid(axis="x", visible=False)
    ax.set_title("Lead time dài thêm 2 ngày cả năm\n(công thức có / không cập nhật lead time mới)", fontsize=10.5)
    ax.set_ylabel("Fill Rate (%)")
    fig.suptitle("Thử độ nhạy: chính sách tồn kho khi hàng về trễ (mức phục vụ 95%)", x=0.0, ha="left", fontweight="bold")
    fig.tight_layout()
    ai_ = dn[dn.ma_chinh_sach == "cong_thuc_du_bao_ai_hc"]
    goc_ = ai_[ai_.ma_kich_ban == "goc"].fill_rate_pt.iloc[0]
    giam_ = goc_ - ai_[ai_.nhom == "tac_cang"].groupby("tham_so").fill_rate_pt.mean()
    tc_ = dn[dn.nhom == "tac_cang"]
    re_ = tc_.loc[tc_.groupby("ma_kich_ban").chi_phi_lien_quan_trieu.idxmin()]
    so_re, so_dot = re_.ma_chinh_sach.isin(["cong_thuc_du_bao_ai", "cong_thuc_du_bao_ai_hc"]).sum(), len(re_)
    lt_ = lambda m: vn(goc_ - ai_[ai_.ma_kich_ban == m].fill_rate_pt.iloc[0])
    save(fig, "k07_do_nhay_lead_time.png", f"Tắc cảng tạm thời làm Fill Rate giảm {vn(giam_.min())}–{vn(giam_.max())} điểm; chính sách dùng dự báo AI rẻ nhất ở {so_re}/{so_dot} lần thử; "
         f"lead time dài ra lâu dài không cập nhật công thức thì giảm {lt_('lead_time_2')} điểm, có cập nhật thì giảm {lt_('lead_time_2_cap_nhat')} điểm.",
         NOTE + " Kịch bản theo docs/07; người lập kế hoạch không biết trước đợt tắc cảng.")
else:
    print("Bo qua k07: chua co ket qua do nhay (chay python src/do_nhay.py)")

# ---------- k08: du 5 chi so sai so cua moi mo hinh, tap test, ca hai bo (doc tu bang ket qua cua tung nguon) ----------
M5_DIR = "du_lieu_nguon/m5"
TEN_M5 = {"ket_hop_dl": "AI kết hợp + RNN (được chọn)", "ket_hop": "LightGBM + Prophet", "ket_hop_nf": "Kết hợp + TFT", "rnn": "RNN",
          "lstm": "LSTM", "lightgbm": "LightGBM", "prophet": "Prophet", "tide_tuan": "TiDE", "nhits_tuan": "N-HiTS", "tft_tuan": "TFT",
          "hoi_quy_tuan": "Hồi quy tuyến tính (Ridge)", "tb_truot": "TB trượt 28 ngày (mốc)", "lap_tuan": "Lặp lại tuần trước"}
TEN_MP = {CHON: "AI kết hợp, cập nhật tuần (được chọn)", "rnn_tuan": "RNN", "lstm_tuan": "LSTM", "ket_hop_v5": "Kết hợp + LSTM",
          "ket_hop_nf": "Kết hợp + TFT", "ket_hop_v3": "AI v3 (cập nhật 28 ngày)", "lgb_v3_AB": "LightGBM theo tầm", "lightgbm": "LightGBM",
          "prophet": "Prophet", "nhits_tuan": "N-HiTS", "tft_tuan": "TFT", "tide_tuan": "TiDE", "hoi_quy_tuan": "Hồi quy tuyến tính (Ridge)",
          MOC: "TB trượt 28 ngày, cập nhật tuần (mốc)", "tb_truot_28": "TB trượt 28 ngày", "croston_sba": "Croston SBA", "tsb": "TSB",
          "ets": "ETS", "naive": "Naive", "seasonal_naive_7": "Seasonal Naive"}
CHI_SO = [("WMAPE", "WMAPE (%)", 100), ("MAE", "MAE (đơn vị/ngày)", 1), ("RMSE", "RMSE (đơn vị/ngày)", 1), ("MASE", "MASE (< 1: hơn lặp tuần)", 1),
          ("Bias_pct", "Bias (%, dương = thiếu)", 100)]


def mau_mh(m, chon, moc):
    return BLUE if m == chon else ORANGE if m == moc else "#7b4fb3" if m == "hoi_quy_tuan" else "#b7d3f6"


def ve_du_chi_so(kq, ten, chon, moc, tieu_de, file, ghi, note=NOTE):
    t = kq[(kq.tap == "test") & kq.mo_hinh.isin(ten)].drop_duplicates("mo_hinh", keep="last").sort_values("WMAPE")
    fig, axes = plt.subplots(1, len(CHI_SO), figsize=(17, 0.36 * len(t) + 1.8), sharey=True)
    y = np.arange(len(t))
    for ax, (cot, nhan, he) in zip(axes, CHI_SO):
        v = t[cot].values * he
        ax.barh(y, v, color=[mau_mh(m, chon, moc) for m in t.mo_hinh], height=0.66)
        lech = (np.nanmax(np.abs(v)) or 1) * 0.02
        for yi, vi in zip(y, v):
            ax.text(vi + (lech if vi >= 0 else -lech), yi, vn(vi, 1 if he == 100 else (2 if cot == "MASE" else 1)), va="center",
                    ha="left" if vi >= 0 else "right", fontsize=7.5, color=INK2)
        if cot == "Bias_pct":
            ax.axvline(0, color=MUTED, linewidth=1)
            m_ = np.nanmax(np.abs(v)) * 1.35
            ax.set_xlim(-m_, m_)
        else:
            ax.set_xlim(0, np.nanmax(v) * 1.22)
        if cot == "MASE":
            ax.axvline(1, color=MUTED, linestyle="--", linewidth=1)
        ax.set_title(nhan, fontsize=9.5)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="x", labelsize=8)
    axes[0].set_yticks(y, [ten[m] for m in t.mo_hinh], fontsize=8.5)
    axes[0].invert_yaxis()
    from matplotlib.patches import Patch
    fig.legend([Patch(color=c) for c in (BLUE, ORANGE, "#7b4fb3", "#b7d3f6")],
               ["Mô hình được chọn", "Dự báo mốc để so sánh", "Hồi quy tuyến tính (thêm theo góp ý)", "Mô hình khác"],
               loc="lower center", ncol=4, fontsize=8.5, bbox_to_anchor=(0.5, -0.02), frameon=False)
    fig.suptitle(tieu_de, x=0.0, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    save(fig, file, ghi, note=note, y_note=-0.05)


kq_mp = pd.read_csv("reports/ket_qua_mo_hinh.csv", encoding="utf-8-sig")
ve_du_chi_so(kq_mp, TEN_MP, CHON, MOC, "Đủ 5 chỉ số sai số của các mô hình, tập kiểm tra, bộ mô phỏng (xếp theo WMAPE)",
             "k08_chi_so_day_du_mp.png", "WMAPE, MAE, RMSE, MASE, Bias của mọi mô hình trên tập kiểm tra, bộ mô phỏng; vạch MASE = 1 là ngang lặp tuần.")
if os.path.exists(f"{M5_DIR}/reports/ket_qua_mo_hinh.csv"):
    kq_m5 = pd.read_csv(f"{M5_DIR}/reports/ket_qua_mo_hinh.csv", encoding="utf-8-sig")
    ve_du_chi_so(kq_m5, TEN_M5, "ket_hop_dl", "tb_truot", "Đủ 5 chỉ số sai số của các mô hình, tập kiểm tra, số bán thật M5 (xếp theo WMAPE)",
                 "k08_chi_so_day_du_m5.png", "WMAPE, MAE, RMSE, MASE, Bias của mọi mô hình trên tập kiểm tra, số bán thật M5.",
                 note="Số bán thật M5 (Walmart, cuộc thi M5 trên Kaggle, 2020); tồn kho đi kèm là mô phỏng.")

# ---------- k09: sai so theo so ngay du bao truoc (1..28), mo hinh duoc chon so voi moc, ca hai bo ----------
def theo_tam(f):
    d = pd.read_csv(f, usecols=["ngay_thu", "y_cham", "du_bao"], encoding="utf-8-sig").dropna(subset=["y_cham"])
    g = d.assign(sai=(d.y_cham - d.du_bao).abs()).groupby("ngay_thu")[["sai", "y_cham"]].sum()
    return (g.sai / g.y_cham * 100)


cap = [("Bộ mô phỏng", f"reports/du_bao/{CHON}_test.csv", f"reports/du_bao/{MOC}_test.csv", "AI kết hợp (được chọn)"),
       ("Số bán thật M5", f"{M5_DIR}/reports/du_bao/day_du/ket_hop_dl_test.csv", f"{M5_DIR}/reports/du_bao/day_du/tb_truot_test.csv",
        "AI kết hợp + RNN (được chọn)")]
cap = [c for c in cap if os.path.exists(c[1]) and os.path.exists(c[2])]
if cap:
    fig, axes = plt.subplots(1, len(cap), figsize=(6.2 * len(cap), 3.8))
    axes = np.atleast_1d(axes)
    dong_k09 = []
    for ax, (ten_bo, f_ai, f_moc, ten_ai) in zip(axes, cap):
        a_, m_ = theo_tam(f_ai), theo_tam(f_moc)
        ax.plot(a_.index, a_.values, color=BLUE, marker="o", markersize=3, label=ten_ai)
        ax.plot(m_.index, m_.values, color=ORANGE, linestyle="--", marker="o", markersize=3, label="TB trượt 28 ngày (mốc)")
        for x0 in (7.5, 14.5, 21.5):
            ax.axvline(x0, color=MUTED, linewidth=0.8, linestyle=":")
        ax.set_title(ten_bo, fontsize=11)
        ax.set_xlabel("Số ngày dự báo trước (1 = ngày ngay sau mốc)")
        ax.set_ylabel("WMAPE (%)")
        ax.set_ylim(0, max(a_.max(), m_.max()) * 1.15)
        ax.legend(fontsize=8.5, loc="lower right")
        dong_k09.append(f"{ten_bo}: AI tuần 1 {vn(a_.loc[1:7].mean())}%, tuần 4 {vn(a_.loc[22:28].mean())}%; mốc tuần 1 {vn(m_.loc[1:7].mean())}%, tuần 4 {vn(m_.loc[22:28].mean())}%")
    fig.suptitle("Sai số theo số ngày dự báo trước, tập kiểm tra (vạch chấm: ranh giới giữa các tuần)", x=0.0, ha="left", fontweight="bold")
    fig.tight_layout()
    save(fig, "k09_sai_so_theo_tam.png", "; ".join(dong_k09) + ".",
         note="Trái: dữ liệu mô phỏng, không phải số liệu kho thật. Phải: số bán thật M5 (Walmart, cuộc thi M5 trên Kaggle, 2020).")

# ---------- k10: so luong ton kho tinh tu du bao nhu cau, so voi ton kho that (tap kiem tra) ----------
# Cung ham voi man Thu nghiem (thu_nghiem.ton_du_kien): ton du kien = ton ngay moc + nhap theo lich - du bao nhu cau cong don, khong am.
import thu_nghiem as TN  # noqa: E402


def ton_tu_du_bao(f_du_bao, gd):
    p = pd.read_csv(f_du_bao, usecols=["date", "ma_sku", "moc", "ngay_thu", "du_bao"], parse_dates=["date", "moc"], encoding="utf-8-sig")
    p = p[p.ma_sku.isin(gd.ma_sku.unique())]
    x = TN.ton_du_kien(p, gd).merge(gd[["date", "ma_sku", "ton_cuoi_ngay"]], on=["date", "ma_sku"])
    return x.assign(y_that=x.ton_cuoi_ngay)


bo_ton = [("Bộ mô phỏng", "data/clean/giao_dich_sach.csv", f"reports/du_bao/{CHON}_test.csv", f"reports/du_bao/{MOC}_test.csv",
           "AI kết hợp (được chọn)"),
          ("Số bán thật M5 (tồn kho mô phỏng)", "du_lieu_nguon/m5_kho/data/clean/giao_dich_sach.csv",
           f"{M5_DIR}/reports/du_bao/day_du/ket_hop_dl_test.csv", f"{M5_DIR}/reports/du_bao/day_du/tb_truot_test.csv", "AI kết hợp + RNN (được chọn)")]
bo_ton = [b for b in bo_ton if all(os.path.exists(f) for f in b[1:4])]
if bo_ton:
    fig = plt.figure(figsize=(12.4, 7.6))
    lo = fig.add_gridspec(2, 2, height_ratios=[1, 1], hspace=0.42, wspace=0.18)
    dong_k10 = []
    for j, (ten_bo, f_gd, f_ai, f_moc, ten_ai) in enumerate(bo_ton):
        gd = pd.read_csv(f_gd, parse_dates=["date"], encoding="utf-8-sig")
        a_, m_ = ton_tu_du_bao(f_ai, gd), ton_tu_du_bao(f_moc, gd)
        ca, cm = TN.chi_so(a_), TN.chi_so(m_)
        ta, tm = TN.theo_tam(a_), TN.theo_tam(m_)
        ax = fig.add_subplot(lo[1, j])
        ax.plot(ta.ngay_thu, ta.WMAPE * 100, color=BLUE, marker="o", markersize=3, label=ten_ai)
        ax.plot(tm.ngay_thu, tm.WMAPE * 100, color=ORANGE, linestyle="--", marker="o", markersize=3, label="TB trượt 28 ngày (mốc)")
        for x0 in (7.5, 14.5, 21.5):
            ax.axvline(x0, color=MUTED, linewidth=0.8, linestyle=":")
        ax.set_ylim(0, max(ta.WMAPE.max(), tm.WMAPE.max()) * 100 * 1.18)
        ax.set_title(f"{ten_bo}: sai số tồn kho theo số ngày sau mốc", fontsize=10.5)
        ax.set_xlabel("Số ngày sau mốc (1 = ngày ngay sau mốc)")
        ax.set_ylabel("WMAPE của tồn kho (%)")
        ax.legend(fontsize=8.5, loc="upper left")
        ax.text(0.99, 0.04, f"Cả 28 ngày: AI {vn(ca['WMAPE'] * 100)}%, mốc {vn(cm['WMAPE'] * 100)}%", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=8.5, color=INK2)
        dong_k10.append(f"{ten_bo}: WMAPE tồn kho AI {vn(ca['WMAPE'] * 100)}% (tuần 1 {vn(ta[ta.ngay_thu <= 7].WMAPE.mean() * 100)}%, "
                        f"tuần 4 {vn(ta[ta.ngay_thu > 21].WMAPE.mean() * 100)}%), mốc {vn(cm['WMAPE'] * 100)}% "
                        f"(tuần 1 {vn(tm[tm.ngay_thu <= 7].WMAPE.mean() * 100)}%, tuần 4 {vn(tm[tm.ngay_thu > 21].WMAPE.mean() * 100)}%)")
        f_sn = "reports/du_bao/seasonal_naive_7_test.csv"           # doi chieu them lap lai tuan truoc (moc 28 ngay) tren cac moc chung
        if j == 0 and os.path.exists(f_sn):
            s_ = ton_tu_du_bao(f_sn, gd)
            chung_moc = set(s_.moc) & set(a_.moc)
            w = lambda x: vn(TN.chi_so(x[x.moc.isin(chung_moc)])["WMAPE"] * 100)
            dong_k10.append(f"{ten_bo}, {len(chung_moc)} mốc chung với lặp lại tuần trước: AI {w(a_)}%, TB trượt {w(m_)}%, lặp lại tuần trước {w(s_)}%")
        if j == 0:                                                     # vi du: moc truoc Tet, gia tri ton kho toan kho (gia von)
            moc_vd = cac_moc_o_giua(sorted(a_.moc.unique()), {"Tết": ngay_su_kien("tet")})[0][0]
            gv = doc("SELECT ma_sku, gia_von FROM dm_sku").set_index("ma_sku").gia_von
            ax0 = fig.add_subplot(lo[0, :])
            for x, mau, ls_, nhan in ((a_, BLUE, "-", f"Tồn kho dự kiến từ dự báo {ten_ai}"), (m_, ORANGE, "--", "Tồn kho dự kiến từ dự báo mốc (TB trượt 28 ngày)")):
                v = x[x.moc == moc_vd].assign(gt=lambda d: d.du_bao * d.ma_sku.map(gv) / 1e6).groupby("date").gt.sum()
                ax0.plot(v.index, v.values, color=mau, linestyle=ls_, label=nhan)
            v = a_[a_.moc == moc_vd].assign(gt=lambda d: d.y_that * d.ma_sku.map(gv) / 1e6).groupby("date").gt.sum()
            ax0.plot(v.index, v.values, color=INK, linewidth=2.2, label="Tồn kho thật")
            ax0.set_title(f"Ví dụ mốc {pd.Timestamp(moc_vd):%d/%m/%Y} (trước Tết), bộ mô phỏng: giá trị tồn kho toàn kho 28 ngày sau mốc", fontsize=10.5)
            ax0.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
            ax0.set_ylabel("Triệu đồng (theo giá vốn)")
            ax0.set_ylim(bottom=0)
            ax0.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: vn(v, 0)))
            ax0.legend(fontsize=8.5, loc="lower left")
    fig.suptitle("Số lượng hàng tồn kho tính từ dự báo nhu cầu so với tồn kho thật, tập kiểm tra", x=0.0, ha="left", fontweight="bold")
    save(fig, "k10_ton_kho_tu_du_bao.png", "Tồn kho dự kiến = tồn ngày mốc + hàng nhập theo lịch − dự báo nhu cầu cộng dồn (không âm). " + "; ".join(dong_k10) + ".",
         note="Trên: dữ liệu mô phỏng. Dưới trái: dữ liệu mô phỏng. Dưới phải: số bán thật M5 (Walmart, cuộc thi M5 trên Kaggle, 2020), tồn kho đi kèm là mô phỏng.",
         y_note=0.0)

# ---------- k11: do tin cay cua khoang du bao 80% / 95% (bo mo phong, tap kiem tra) ----------
f_kc = f"reports/du_bao/{CHON}_test.csv"
if os.path.exists(f_kc):
    kc = pd.read_csv(f_kc, parse_dates=["date", "moc"], encoding="utf-8-sig").dropna(subset=["y_cham"])
    trong = lambda d, m: ((d.y_cham >= d[f"thap_{m}"]) & (d.y_cham <= d[f"cao_{m}"])).mean() * 100
    moi = kc.sort_values("moc").groupby(["date", "ma_sku"]).tail(1)            # ban du bao moi nhat cua moi ngay (cach dung that)
    nhom = [("Chung", moi)] + [(f"Nhóm {g}", moi[moi.xyz_train == g]) for g in ("X", "Y", "Z")]
    tuan = [(f"Tuần {t}", kc[(kc.ngay_thu - 1) // 7 + 1 == t]) for t in (1, 2, 3, 4)]
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.9), sharey=True)
    for ax, (tieu, ds) in zip(axes, [("Theo nhóm hàng (bản dự báo mới nhất mỗi ngày)", nhom), ("Theo số tuần dự báo trước (mọi bản dự báo)", tuan)]):
        x = np.arange(len(ds))
        for k, (m, mau, dx) in enumerate(((80, "#86b6ef", -0.19), (95, BLUE, 0.19))):
            v = [trong(d, m) for _, d in ds]
            ax.bar(x + dx, v, width=0.36, color=mau, label=f"Khoảng {m}%: tỉ lệ thực tế rơi vào")
            for xi, vi in zip(x + dx, v):
                ax.text(xi, vi + 0.8, vn(vi), ha="center", va="bottom", fontsize=8, color=INK2)
            ax.axhline(m, color=MUTED if m == 80 else INK2, linestyle="--" if m == 80 else (0, (6, 2)), linewidth=1.2,
                       label=f"Mức danh nghĩa {m}%")
        ax.set_xticks(x, [t for t, _ in ds])
        ax.set_ylim(60, 104)
        ax.set_title(tieu, fontsize=10.5)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Tỉ lệ ngày thực tế nằm trong khoảng (%)")
    h_, l_ = axes[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", ncol=4, fontsize=9, bbox_to_anchor=(0.5, -0.03))
    fig.suptitle("Độ tin cậy của khoảng dự báo 80% và 95%, tập kiểm tra (cột càng sát vạch đứt càng tốt)", x=0.0, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    save(fig, "k11_do_tin_cay_khoang.png", f"Bản mới nhất mỗi ngày: khoảng 80% chứa {vn(trong(moi, 80))}% ngày thực tế, khoảng 95% chứa {vn(trong(moi, 95))}%; "
         + "; ".join(f"{t}: {vn(trong(d, 80))}% / {vn(trong(d, 95))}%" for t, d in nhom[1:] + tuan) + ".", y_note=-0.04)

with open(REPORT, "w", encoding="utf-8") as f:
    f.write("# Bieu do ket qua (Chuong 4)\n\n" + NOTE + " Hinh luu o `reports/ket_qua/`.\n\n" + "\n".join(lines) + "\n")
