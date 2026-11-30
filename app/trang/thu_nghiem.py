"""Man Thu nghiem mo hinh: 3 buoc (1. Du lieu -> 2. Thuat toan -> 3. Tham so) roi bam Thuc thi; chi so va bieu do hien ngay ben duoi,
co bang so sanh cac lan chay. Lop tinh toan: src/thu_nghiem.py (co test, dung dung ham hoc cua do an). Chi doc, khong ghi CSDL."""
import math
import time

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

import chung as C
import thu_nghiem as T
from chung import ngay_vn, vn

s = st.session_state
sku = C.ds_sku().set_index("ma_sku")
DAU = str(C.DB.stat().st_mtime)
GOC = str(C.GOC_DU_LIEU)
pt = lambda v, nd=1: "—" if v is None or v != v else vn(v * 100, nd) + "%"
pt_dau = lambda v, nd=1: "—" if v is None or v != v else ("+" if v >= 0 else "") + vn(v * 100, nd) + "%"

st.markdown("""<style>
.buoc-thanh { display: flex; align-items: center; flex-wrap: wrap; gap: 0.4rem; margin: 0.1rem 0 0.7rem; }
.buoc-thanh .b { border: 1px solid var(--phieu); border-radius: 999px; padding: 0.12rem 0.75rem; font-weight: 600; font-size: 0.9rem;
                 color: var(--phieu); background: transparent; }
.buoc-thanh .b.xong { background: var(--phieu); color: #fff; }
.buoc-thanh .mui { color: var(--muc2); font-size: 0.9rem; }
.the-buoc { color: var(--phieu); font-weight: 800; font-size: 1.02rem; margin-bottom: 0.1rem; }
.the-buoc span { color: var(--muc2); font-weight: 500; font-size: 0.84rem; display: block; }
.khac-do-an { font-size: 0.82rem; color: var(--hophach); }
</style>""", unsafe_allow_html=True)


@st.cache_resource(show_spinner="Đang đọc dữ liệu đặc trưng…")
def du_lieu(goc, dau):
    return T.doc_du_lieu(goc)


@st.cache_resource(show_spinner="Đang dựng dữ liệu cho mạng nơ-ron (một lần)…")
def du_lieu_dl(goc, dau, muc_tieu):
    import mo_hinh_dl as M
    d = du_lieu(goc, dau)
    return M.DuLieu(T.doi_muc_tieu(d["df"], muc_tieu), ev=d["lich"])


@st.cache_data(show_spinner=False)
def ket_qua_do_an():
    return C.q("SELECT ma_mo_hinh, tap, wmape, bias_pct, so_diem FROM ket_qua_mo_hinh")


dl = du_lieu(GOC, DAU)
df = dl["df"]
nhom = C.q("SELECT ma_sku, abc_train FROM phan_loai_sku").set_index("ma_sku").abc_train
ds_ma = sorted(df.ma_sku.unique())
nhom_a = [m for m in ds_ma if nhom.get(m) == "A"]

# ------------------------------------------------------------------ thanh buoc
C.muc("Thử nghiệm mô hình", "chọn dữ liệu → chọn thuật toán → chỉnh tham số → thực thi; chỉ số và biểu đồ hiện ngay bên dưới", dau_tien=True)
thanh = st.empty()

c1, c2, c3 = st.columns([1.05, 1, 1.05], gap="medium")

# ------------------------------------------------------------------ buoc 1: du lieu
with c1.container(border=True):
    st.markdown('<div class="the-buoc">Bước 1 · Dữ liệu<span>dự báo cái gì, cho mã nào, từ ngày nào</span></div>', unsafe_allow_html=True)
    muc_tieu = st.selectbox("Dự báo cái gì", list(T.MUC_TIEU), key="tn_muc_tieu", format_func=lambda k: T.MUC_TIEU[k]["ten"])
    st.caption(T.MUC_TIEU[muc_tieu]["mo_ta"])
    if s.get("tn_ma") not in ds_ma:
        s.tn_ma = s.sku if s.get("sku") in ds_ma else ds_ma[0]
    ma = st.selectbox("Mặt hàng", ds_ma, key="tn_ma",
                      format_func=lambda v: f"{v} · {sku.ten_sku.get(v, v)} · nhóm {sku.abc_train.get(v, '?')}{sku.xyz_train.get(v, '')}")
    PV = {"ma": "Chỉ mã này", "A": f"Nhóm A ({len(nhom_a)} mã)", "tat_ca": f"Toàn kho ({len(ds_ma)} mã)"}
    pham_vi = st.radio("Chấm trên", list(PV), format_func=PV.get, key="tn_pham_vi", horizontal=True,
                       help="Mô hình chung (LightGBM, RNN, LSTM) luôn học trên mọi mã như đồ án; ô này chỉ chọn mã nào được chấm điểm. "
                            "Mô hình từng mã (ARIMA, ETS, Prophet) chỉ học các mã được chấm, nên càng ít mã càng nhanh.")
    ma_cham = [ma] if pham_vi == "ma" else (nhom_a if pham_vi == "A" else ds_ma)
    tap = st.radio("Giai đoạn", list(T.TAP), key="tn_tap", horizontal=True,
                   format_func=lambda k: "Kiểm định" if k == "validation2" else "Kiểm tra", help=" · ".join(T.TAP.values()))
    if tap == "test":
        st.caption("Giai đoạn kiểm tra: đồ án chỉ chấm một lần với cấu hình đã chốt. Ở đây chỉ để xem, "
                   "không dùng kết quả này để chọn tham số.")
    mocs = T.cac_moc(dl["moc"], tap)
    k1, k2 = st.columns([1.6, 1])
    moc_dau = k1.selectbox("Mốc bắt đầu dự báo", mocs, key=f"tn_moc_{tap}", format_func=ngay_vn,
                           help="Mô hình chỉ thấy dữ liệu đến hết ngày mốc, dự báo 28 ngày sau đó.")
    con = len(mocs) - mocs.index(moc_dau)
    if not 1 <= s.get("tn_so_moc", 1) <= min(4, con):
        s.tn_so_moc = 1
    so_moc = k2.number_input("Số mốc", 1, min(4, con), key="tn_so_moc",
                             help="Chạy liên tiếp nhiều mốc cách nhau 28 ngày: chỉ số ổn định hơn nhưng lâu hơn.")
    moc_chay = mocs[mocs.index(moc_dau): mocs.index(moc_dau) + so_moc]
    s.setdefault("tn_tam", T.TAM)
    tam = st.radio("Chấm bao nhiêu ngày sau mốc", list(T.TAM_CHON), key="tn_tam", horizontal=True, format_func=lambda v: f"{v} ngày")
    with st.expander("Đầu vào · đầu ra · nguồn"):
        st.markdown(
            f"| | |\n|---|---|\n"
            f"| **Đầu vào** | {T.MUC_TIEU[muc_tieu]['ten'].lower()} của các mã đến hết ngày mốc; thông tin biết trước cho 28 ngày tới: thứ, tháng, "
            f"Tết, ngày lễ, sale, khuyến mãi đã lên lịch; đặc điểm mã (nhóm hàng, giá, lead time) |\n"
            + (f"| **Cách tính** | thuật toán dự báo nhu cầu; tồn kho dự kiến = tồn ngày mốc + hàng nhập theo lịch − dự báo nhu cầu cộng dồn |\n"
               if T.MUC_TIEU[muc_tieu].get("tu_nhu_cau") else "") +
            f"| **Đầu ra** | dự báo từng ngày, 28 ngày sau mốc; chấm {tam} ngày đầu |\n"
            f"| **Đối chiếu** | số thật sau mốc (mô hình không được thấy) |\n"
            f"| **Nguồn** | {C.NGUON['ten']}; bảng đặc trưng {vn(len(df), 0)} dòng × {df.shape[1]} cột, "
            f"{ngay_vn(df.date.min())} – {ngay_vn(df.date.max())} |")

# ------------------------------------------------------------------ buoc 2: thuat toan
with c2.container(border=True):
    st.markdown('<div class="the-buoc">Bước 2 · Thuật toán<span>các thuật toán đồ án đã chạy</span></div>', unsafe_allow_html=True)
    ma_tt = st.selectbox("Thuật toán", list(T.THUAT_TOAN), key="tn_tt", format_func=lambda k: f"{T.THUAT_TOAN[k].nhom} · {T.THUAT_TOAN[k].ten}")
    tt = T.THUAT_TOAN[ma_tt]
    st.markdown(tt.mo_ta)
    p_pv = next((p for p in tt.tham_so if p.khoa == "pham_vi"), None)        # hoi quy: pham vi do tham so quyet dinh
    pv_hoc = s.get(f"tn_p_{ma_tt}_pham_vi", p_pv.mac_dinh) if p_pv else None
    st.caption("Cách học: " + (
        "mỗi mã một mô hình riêng." if tt.hoc == "tung_ma" or pv_hoc == "Mỗi mã một phương trình" else
        f"mỗi nhóm hàng một phương trình, học trên cả {len(ds_ma)} mã (chỉ chấm trên phạm vi đã chọn)." if pv_hoc == "Mỗi nhóm hàng một phương trình" else
        f"một mô hình chung, học trên cả {len(ds_ma)} mã (chỉ chấm trên phạm vi đã chọn)."))
    kq_da = ket_qua_do_an()
    kq_da = kq_da[kq_da.ma_mo_hinh == tt.ma_do_an].set_index("tap")
    if len(kq_da):
        st.caption(f"Trong đồ án (`{tt.ma_do_an}`, cấu hình chính, toàn kho, 28 ngày): "
                   + " · ".join(f"{'kiểm định' if t.startswith('validation') else 'kiểm tra'} WMAPE {pt(r.wmape)}"
                                for t, r in kq_da.iterrows() if t in ("validation2", "test"))
                   + (". Đồ án cập nhật mô hình mỗi 7 ngày nên số có thể khác lần chạy ở đây." if tt.nhom == "Học sâu" else "."))
    elif tt.ma_do_an is None:
        st.caption("Chưa có trong kết quả chính của đồ án: chỉ chạy được trên màn này.")

# ------------------------------------------------------------------ buoc 3: tham so
def _dat(gia_tri):
    for k, v in gia_tri.items():
        s[f"tn_p_{ma_tt}_{k}"] = v


with c3.container(border=True):
    st.markdown('<div class="the-buoc">Bước 3 · Tham số<span>chỉnh các con số của thuật toán</span></div>', unsafe_allow_html=True)
    la_do_an = tt.ma_do_an is not None
    bt = lambda v: "bật" if v is True else ("tắt" if v is False else v)
    ts = {}
    for p in tt.tham_so:
        if p.hien_khi is not None and ts.get(p.hien_khi[0]) != p.hien_khi[1]:
            continue
        k = f"tn_p_{ma_tt}_{p.khoa}"
        if k not in s:
            s[k] = p.mac_dinh
        goi_y = (p.giai_thich + " " if p.giai_thich else "") + (f"Đồ án dùng: {bt(p.gia_tri_do_an)}." if la_do_an else f"Mặc định: {bt(p.mac_dinh)}.")
        if p.kieu == "chon":
            ts[p.khoa] = st.selectbox(p.nhan, p.lua_chon, key=k, help=goi_y)
        elif p.kieu == "bat_tat":
            ts[p.khoa] = st.toggle(p.nhan, key=k, help=goi_y)
        elif p.kieu == "nguyen":
            ts[p.khoa] = st.number_input(p.nhan, int(p.nho), int(p.lon), step=int(p.buoc), key=k, help=goi_y)
        else:
            so_le = max(0, -math.floor(math.log10(p.buoc)))
            ts[p.khoa] = st.number_input(p.nhan, float(p.nho), float(p.lon), step=float(p.buoc), format=f"%.{so_le}f", key=k, help=goi_y)
    if not tt.tham_so:
        st.caption("Thuật toán này không có tham số: đúng như tên gọi.")
    else:
        khac = [p for p in T.dang_dung(tt, ts) if ts[p.khoa] != p.gia_tri_do_an] if la_do_an else []
        if khac:
            st.markdown('<div class="khac-do-an">Khác cấu hình đồ án: ' + "; ".join(
                f"{p.nhan.lower()} {ts[p.khoa] if p.kieu != 'bat_tat' else ('bật' if ts[p.khoa] else 'tắt')} "
                f"(đồ án {p.gia_tri_do_an if p.kieu != 'bat_tat' else ('bật' if p.gia_tri_do_an else 'tắt')})" for p in khac) + "</div>",
                unsafe_allow_html=True)
        b1, b2 = st.columns(2)
        b1.button("Theo đồ án", disabled=not la_do_an, key="tn_dat_do_an", on_click=_dat, args=(T.gia_tri_do_an(ma_tt),), use_container_width=True,
                  help="Đặt mọi tham số bằng giá trị của lần chạy chính trong đồ án.")
        b2.button("Mặc định nhanh", key="tn_dat_mac_dinh", on_click=_dat, args=({p.khoa: p.mac_dinh for p in tt.tham_so},),
                  use_container_width=True, help="Giá trị mặc định của màn này (học sâu: ít lượt, ít mạng hơn đồ án để chạy nhanh).")
    st.markdown('<div class="the-buoc">Hiệu chỉnh lệch (bias)<span>áp cho mọi thuật toán, sau khi mô hình dự báo xong</span></div>',
                unsafe_allow_html=True)
    hc_che_do = st.selectbox("Cách hiệu chỉnh", T.HIEU_CHINH, key="tn_hc",
                             help="Bias là dự báo lệch có hệ thống (luôn thiếu hoặc luôn thừa). Tự đặt: nhân mọi dự báo với (1 + %). "
                                  "Tự động: chạy thêm mốc 28 ngày trước, đo tổng thực tế ÷ tổng dự báo của mốc đó (chỉ dùng số liệu đã có "
                                  "đến ngày mốc) rồi nhân dự báo của mốc sau với hệ số này, chặn trong 0,5 – 2.")
    hc = {"che_do": hc_che_do}
    if hc_che_do == T.HIEU_CHINH[1]:
        s.setdefault("tn_hc_pt", 0)
        hc["phan_tram"] = st.number_input("Nhân dự báo thêm (%)", -50, 50, step=1, key="tn_hc_pt",
                                          help="Dương: tăng mọi dự báo (bớt thiếu hàng). Âm: giảm mọi dự báo.")
    try:
        ts_ok = T.day_du(ma_tt, ts)
        hc_ok = T.kiem_hieu_chinh(hc)
        giay = T.uoc_thoi_gian(ma_tt, ts_ok, len(ma_cham), len(moc_chay) + (1 if hc_che_do == T.HIEU_CHINH[2] else 0))
        st.caption(f"Ước tính: khoảng {vn(max(giay, 1), 0)} giây"
                   + (" (lần đầu cộng thêm khoảng 15 giây khởi động card đồ họa)" if tt.nhom == "Học sâu" else "")
                   + (". Đổi sang “Tự đặt bậc” hoặc chấm ít mã hơn để nhanh hơn." if ma_tt == "arima" and giay > 60 else "."))
    except ValueError as e:
        ts_ok = hc_ok = None
        st.error(str(e))

# ------------------------------------------------------------------ thuc thi
s.setdefault("tn_kq", {})
s.setdefault("tn_lich_su", [])
khoa = (GOC, DAU, muc_tieu, ma_tt, tuple(sorted((ts_ok or {}).items())), tuple(moc_chay), tam, tuple(ma_cham),
        tuple(sorted((hc_ok or {}).items())) if ts_ok is not None else ())
mo_ta_chay = (f"{tt.ten} · {T.MUC_TIEU[muc_tieu]['ten'].lower()} · {PV[pham_vi][0].lower() + PV[pham_vi][1:] if pham_vi != 'ma' else ma} · "
              f"{len(moc_chay)} mốc từ {ngay_vn(moc_chay[0])} · chấm {tam} ngày")
bam = st.button(f"Thực thi: {mo_ta_chay}", type="primary", icon=":material/play_arrow:", key="tn_chay", use_container_width=True,
                disabled=ts_ok is None)
if bam:
    if khoa in s.tn_kq:
        st.toast("Cùng cài đặt đã chạy trước đó: dùng lại kết quả, không chạy lại.")
    else:
        with st.status("Đang thực thi…", expanded=True) as trang_thai:
            dong = st.empty()
            thanh_tien = st.progress(0.0) if tt.nhom == "Học sâu" else None
            so_moc_hoc = len(moc_chay) + (1 if hc_ok["che_do"] == T.HIEU_CHINH[2] else 0)
            tong_luot = (ts_ok["so_hat_giong"] * (ts_ok["so_luot"] + 4 * (so_moc_hoc - 1))) if tt.nhom == "Học sâu" else 0
            dem = [0]
            t0 = time.time()

            def bao(buoc, chu):
                if buoc == 2 and thanh_tien is not None:
                    dem[0] += 1
                    thanh_tien.progress(min(dem[0] / max(tong_luot, 1), 1.0), text=chu)
                    return
                (dong if buoc == 2 else st).write(f"**{buoc}.** {chu}")
            # buoc: 1 doc du lieu, 2 hoc + du bao tung moc (hoc sau: tung luot, hien bang thanh tien do), 3 cham diem

            try:
                dl_san = du_lieu_dl(GOC, DAU, muc_tieu) if tt.nhom == "Học sâu" else None
                kq = T.chay(dl, muc_tieu, ma_tt, ts_ok, moc_chay, tam, ma_cham, bao=bao, dl_san=dl_san, hieu_chinh=hc_ok)
            except ValueError as e:
                trang_thai.update(label="Không chạy được", state="error")
                st.error(str(e))
                st.stop()
            trang_thai.update(label=f"Xong trong {vn(time.time() - t0, 0)} giây · WMAPE {pt(kq['chi_so']['WMAPE'])}", state="complete", expanded=False)
        s.tn_kq[khoa] = kq
        for k in list(s.tn_kq)[:-12]:                                                    # giu 12 lan chay gan nhat trong bo nho
            del s.tn_kq[k]
        c, m = kq["chi_so"], kq["chi_so_moc"]
        s.tn_lich_su.append(dict(lan=len(s.tn_lich_su) + 1, khoa=khoa, du_lieu=(muc_tieu, pham_vi if pham_vi != "ma" else ma, tuple(moc_chay), tam),
                                 thuat_toan=tt.ten.split(" (")[0],
                                 tham_so=T.mo_ta_tham_so(ma_tt, ts_ok) + ("" if hc_ok["che_do"] == T.HIEU_CHINH[0] else
                                                                          " · hiệu chỉnh lệch: " + (f"{hc_ok['phan_tram']:+.0f}%" if hc_ok["che_do"] == T.HIEU_CHINH[1] else "tự động")),
                                 muc_tieu=T.MUC_TIEU[muc_tieu]["ten"], pham_vi=PV[pham_vi] if pham_vi != "ma" else ma,
                                 moc=f"{ngay_vn(moc_chay[0])} × {len(moc_chay)}", tam=tam, WMAPE=c["WMAPE"], Bias=c["Bias_pct"], MAE=c["MAE"],
                                 RMSE=c["RMSE"], MASE=c.get("MASE"), WMAPE_moc=m["WMAPE"], MAE_moc=m.get("MAE"), RMSE_moc=m.get("RMSE"),
                                 MASE_moc=m.get("MASE"), Bias_moc=m.get("Bias_pct"), giay=kq["giay"]))
    s.tn_hien = khoa

kq = s.tn_kq.get(s.get("tn_hien"))
thanh.markdown('<div class="buoc-thanh">' + '<span class="mui">→</span>'.join(
    f'<span class="b{" xong" if xong else ""}">{t}</span>' for t, xong in
    [("1 · Dữ liệu", True), ("2 · Thuật toán", True), ("3 · Tham số", ts_ok is not None), ("▶ Thực thi", kq is not None and s.tn_hien == khoa)]) + "</div>",
    unsafe_allow_html=True)
if kq is None:
    st.info("Chọn ở 3 bước trên rồi bấm **Thực thi**. Mỗi lần chạy được giữ lại để so sánh ở cuối màn.")
    st.stop()
if s.tn_hien != khoa:
    st.caption("Đang hiện kết quả của lần thực thi trước; cài đặt ở trên đã đổi, bấm Thực thi để chạy với cài đặt mới.")

# ------------------------------------------------------------------ ket qua
mt_h, tt_h = s.tn_hien[2], T.THUAT_TOAN[s.tn_hien[3]]
moc_h, tam_h, ma_cham_h = list(s.tn_hien[5]), s.tn_hien[6], list(s.tn_hien[7])
p, pm = kq["du_bao"], kq["du_bao_moc"]
c, m = kq["chi_so"], kq["chi_so_moc"]
don_vi = sku.don_vi.get(ma_cham_h[0], "đơn vị") if len(ma_cham_h) == 1 else "đơn vị"
ten_ngan = tt_h.ten.split(" (")[0]
la_moc = tt_h.ma == "naive_tuan"                                                     # chinh la cach so sanh: khong ve 2 lan
TEN_MOC = "Lặp lại tuần gần nhất"
DS_LOAI = [ten_ngan] + ([] if la_moc else [TEN_MOC])
LA_TON = mt_h in ("ton_kho", "ton_kho_truc_tiep")
C.muc("Kết quả thực thi", f"{ten_ngan} · {T.MUC_TIEU[mt_h]['ten'].lower()} · {len(ma_cham_h)} mã · {len(moc_h)} mốc · chấm {tam_h} ngày")
giam = 1 - c["WMAPE"] / m["WMAPE"] if m["WMAPE"] and m["WMAPE"] == m["WMAPE"] and c["WMAPE"] == c["WMAPE"] else np.nan
C.o_hang([("WMAPE (sai số chính)", pt(c["WMAPE"]), f"lặp lại tuần gần nhất: {pt(m['WMAPE'])}", True),
          ("So với cách đơn giản nhất", "—" if la_moc else (("giảm " if giam >= 0 else "tăng ") + pt(abs(giam)) if giam == giam else "—"),
           "đây chính là cách đơn giản nhất" if la_moc else "đồ án đặt mục tiêu giảm ≥ 20%", False),
          ("Bias", pt_dau(c["Bias_pct"]), "dương = tồn thật cao hơn dự kiến" if LA_TON else "dương = dự báo thiếu (dễ hết hàng)", False),
          ("MAE", vn(c["MAE"], 1), f"{don_vi} / ngày, sai trung bình", False),
          ("RMSE", vn(c["RMSE"], 1), "phạt nặng ngày sai nhiều", False),
          ("MASE", "—" if c.get("MASE") != c.get("MASE") or c.get("MASE") is None else vn(c["MASE"], 2), "dưới 1 = hơn lặp lại tuần", False)])
st.caption(f"Chạy {vn(kq['giay'], 0)} giây · {vn(c['so_diem'], 0)} điểm (mã × ngày) được chấm · MASE: sai số chia cho sai số của lặp lại tuần "
           "trên 365 ngày trước mốc, trung bình các mã.")

if kq["them"].get("chi_so_nhu_cau"):
    nc_ = kq["them"]["chi_so_nhu_cau"]
    st.markdown(f'<div class="khac-do-an">Tồn kho dự kiến tính từ dự báo nhu cầu của {tt_h.ten.split(" (")[0]}: sai số dự báo NHU CẦU bên trong '
                f'WMAPE {pt(nc_["WMAPE"])}, Bias {pt_dau(nc_["Bias_pct"])}. Sai số nhu cầu cộng dồn theo ngày nên tồn kho càng xa mốc càng lệch.</div>',
                unsafe_allow_html=True)
if kq.get("chi_so_chua_hieu_chinh"):
    u = kq["chi_so_chua_hieu_chinh"]
    st.markdown('<div class="khac-do-an">Hiệu chỉnh lệch: ' + "; ".join(f"mốc {x['moc']:%d/%m/%Y} × {vn(x['he_so'], 3)}" for x in kq["them"]["hieu_chinh"])
                + f". Trước hiệu chỉnh: WMAPE {pt(u['WMAPE'])}, Bias {pt_dau(u['Bias_pct'])} → sau: WMAPE {pt(c['WMAPE'])}, Bias {pt_dau(c['Bias_pct'])}"
                + (" (hiệu chỉnh làm sai số tăng)." if c["WMAPE"] > u["WMAPE"] else ".") + "</div>", unsafe_allow_html=True)

# 0. du 5 chi so dang bieu do: thuat toan vua chay so voi lap lai tuan gan nhat (gop y GVHD: thay ro bieu do metrics)
CS5 = [("WMAPE", "WMAPE (%)", 100, 1, "thấp hơn = tốt hơn"), ("MAE", f"MAE ({don_vi} / ngày)", 1, 1, "thấp hơn = tốt hơn"),
       ("RMSE", f"RMSE ({don_vi} / ngày)", 1, 1, "thấp hơn = tốt hơn"), ("MASE", "MASE", 1, 2, "dưới 1 (vạch đứt) = hơn lặp lại tuần"),
       ("Bias_pct", "Bias (%)", 100, 1, "gần 0 (vạch đứt) = không lệch")]
o_mau = lambda mau, chu: f'<span style="display:inline-block;width:12px;height:12px;background:{mau};margin:0 5px 0 12px;vertical-align:-1px"></span>{chu}'
st.markdown(f'<div class="nhan-bd"><b>Đủ 5 chỉ số sai số</b><span>{o_mau(C.C_AI, ten_ngan)}'
            + ("" if la_moc else o_mau(C.C_MOC, TEN_MOC)) + "</span></div>", unsafe_allow_html=True)
hon = []
for cot_o, (k_cs, nhan_cs, he_cs, nd_cs, y_cs) in zip(st.columns(5, gap="small"), CS5):
    with cot_o:
        gt = [(ten_ngan, c.get(k_cs))] + ([] if la_moc else [(TEN_MOC, m.get(k_cs))])
        gt = [(t, v * he_cs) for t, v in gt if v is not None and v == v]
        st.markdown(f"**{nhan_cs}**  \n<span style='font-size:12px;color:{C.MUC2}'>{y_cs}</span>", unsafe_allow_html=True)
        if not gt:
            st.caption("Không tính được với dữ liệu này.")
            continue
        d5 = pd.DataFrame(gt, columns=["loai", "v"])
        d5["nhan"] = d5.v.map(lambda v: ("+" if k_cs == "Bias_pct" and v >= 0 else "") + vn(v, nd_cs))
        la_b = k_cs == "Bias_pct"
        lon = max(d5.v.abs().max(), 1.0 if k_cs == "MASE" else 0) or 1
        mien = [-lon * 1.6, lon * 1.6] if la_b else [0, lon * 1.45]
        d5["vi_tri"] = d5.v.clip(lower=0) if la_b else d5.v
        b5 = alt.Chart(d5).encode(y=alt.Y("loai:N", sort=DS_LOAI, title=None, axis=None),
                                  x=alt.X("v:Q", title=None, scale=alt.Scale(domain=mien, nice=False), axis=alt.Axis(tickCount=3)))
        lop = [b5.mark_bar(height=18).encode(color=alt.Color("loai:N", scale=alt.Scale(domain=DS_LOAI, range=[C.C_AI, C.C_MOC][:len(DS_LOAI)]), legend=None),
                                             tooltip=[alt.Tooltip("loai:N", title=" "), alt.Tooltip("nhan:N", title=nhan_cs)]),
               b5.mark_text(align="left", dx=4, color=C.MUC, fontSize=12, fontWeight=600).encode(x="vi_tri:Q", text="nhan:N")]
        if la_b or k_cs == "MASE":
            lop.append(alt.Chart(pd.DataFrame({"x": [0.0 if la_b else 1.0]})).mark_rule(color=C.MUC2, strokeDash=[4, 3]).encode(x="x:Q"))
        C.ve_bd(alt.layer(*lop).properties(height=alt.Step(30)))
        if len(gt) == 2:
            a5, b5_ = gt[0][1], gt[1][1]
            hon.append((abs(a5) < abs(b5_)) if la_b else (a5 < b5_))
if hon:
    C.ghi("mỗi khung là một chỉ số; thanh xanh là thuật toán vừa chạy, thanh cam là lặp lại tuần gần nhất trên cùng các ngày được chấm. "
          "WMAPE, MAE, RMSE, MASE càng thấp càng tốt; Bias càng gần 0 càng tốt (dương = " + ("tồn thật cao hơn dự kiến" if LA_TON else "dự báo thiếu") + ").",
          f"{ten_ngan} tốt hơn lặp lại tuần ở {sum(hon)}/{len(hon)} chỉ số.")

# 1. du bao va so that
that_ls = T.chuoi_that(df, mt_h)
tu = moc_h[0] - pd.Timedelta(days=56)
den = moc_h[-1] + pd.Timedelta(days=tam_h)


def bang_ve(ma_ve):
    h = that_ls[that_ls.ma_sku.isin(ma_ve) & (that_ls.date > tu) & (that_ls.date <= den)]
    t_that = h.groupby("date").y_cham.sum(min_count=1)
    ra = [pd.DataFrame({"date": t_that.index, "so": t_that.values, "loai": "Số thật", "moc": "_"})]
    for ten, x in [(ten_ngan, p)] + ([] if la_moc else [(TEN_MOC, pm)]):
        x = x[x.ma_sku.isin(ma_ve)]
        x = x[x.y_that.notna()] if len(ma_ve) > 1 else x                                 # tong nhieu ma: chi cong ngay co cham, de so cung co so
        g = x.groupby(["moc", "date"]).du_bao.sum(min_count=1).reset_index()
        ra.append(g.rename(columns={"du_bao": "so"}).assign(loai=ten, moc=g.moc.astype(str)))
    return pd.concat(ra, ignore_index=True)


def ve_du_bao(bv, tieu_de):
    mau = alt.Scale(domain=["Số thật"] + DS_LOAI, range=[C.C_THUC_TE, C.C_AI, C.C_MOC][:1 + len(DS_LOAI)])
    duong = alt.Chart(bv).mark_line(strokeWidth=2).encode(
        x=alt.X("date:T", title=None, axis=alt.Axis(format="%d/%m")), y=alt.Y("so:Q", title=tieu_de),
        color=alt.Color("loai:N", scale=mau, legend=alt.Legend(orient="top", title=None)), detail="moc:N",
        strokeDash=alt.condition("datum.loai == 'Lặp lại tuần gần nhất'", alt.value([5, 3]), alt.value([1, 0])),
        tooltip=[alt.Tooltip("date:T", title="Ngày", format="%d/%m/%Y"), alt.Tooltip("loai:N", title=" "), alt.Tooltip("so:Q", title="Số", format=",.1f")])
    moc_df = pd.DataFrame({"date": moc_h, "nhan": [f"mốc {i + 1}: {pd.Timestamp(o):%d/%m}" if len(moc_h) > 1 else f"mốc {pd.Timestamp(o):%d/%m}"
                                                    for i, o in enumerate(moc_h)]})
    vach = alt.Chart(moc_df).mark_rule(color=C.MUC2, strokeDash=[2, 2]).encode(
        x="date:T", tooltip=[alt.Tooltip("date:T", title="Mốc dự báo", format="%d/%m/%Y")])
    vach += alt.Chart(moc_df).mark_text(align="left", baseline="top", dx=4, dy=2, color=C.MUC2, fontSize=11).encode(
        x="date:T", y=alt.value(0), text="nhan:N")
    C.ve_bd((duong + vach).properties(height=260))


ten_mt = "Tồn kho cuối ngày" if LA_TON else ("Lượng nhập" if mt_h == "nhap_kho" else "Nhu cầu")
if len(ma_cham_h) > 1:
    a, b = st.columns(2, gap="large")
    with a:
        st.markdown(f'<div class="nhan-bd"><b>Dự báo và số thật, cộng {len(ma_cham_h)} mã</b><span>chỉ cộng các ngày được chấm</span></div>', unsafe_allow_html=True)
        ve_du_bao(bang_ve(ma_cham_h), f"{ten_mt} / ngày")
    ma_xem = ma if ma in ma_cham_h else ma_cham_h[0]
    with b:
        st.markdown(f'<div class="nhan-bd"><b>Một mã: {ma_xem} · {sku.ten_sku.get(ma_xem, "")}</b><span>{sku.don_vi.get(ma_xem, "")} / ngày</span></div>',
                    unsafe_allow_html=True)
        ve_du_bao(bang_ve([ma_xem]), f"{sku.don_vi.get(ma_xem, '')} / ngày")
else:
    st.markdown(f'<div class="nhan-bd"><b>Dự báo và số thật: {ma_cham_h[0]} · {sku.ten_sku.get(ma_cham_h[0], "")}</b>'
                f'<span>{don_vi} / ngày</span></div>', unsafe_allow_html=True)
    ve_du_bao(bang_ve(ma_cham_h), f"{don_vi} / ngày")
tong_that, tong_db = p.dropna(subset=["y_that"]).y_that.sum(), p.dropna(subset=["y_that"]).du_bao.sum()
C.ghi("đường đen là số thật (8 tuần trước mốc và các ngày được chấm), đường xanh là dự báo của thuật toán vừa chạy, đường cam đứt là "
      "lặp lại tuần gần nhất (để so); vạch dọc là ngày mốc (mô hình chỉ thấy dữ liệu đến vạch này). Chỗ đứt của đường đen là ngày không chấm "
      "(kho nghỉ, hết hàng).",
      f"trên các ngày được chấm, tổng dự báo {vn(tong_db, 0)} so với tổng thật {vn(tong_that, 0)} "
      f"({'thiếu' if tong_db < tong_that else 'thừa'} {pt(abs(1 - tong_db / tong_that) if tong_that else np.nan)}); "
      f"WMAPE {pt(c['WMAPE'])} so với {pt(m['WMAPE'])} của lặp lại tuần gần nhất.")

# 2. sai so theo tam + phan rieng cua thuat toan
a, b = st.columns(2, gap="large")
with a:
    st.markdown('<div class="nhan-bd"><b>Sai số theo số ngày dự báo trước</b><span>WMAPE của từng ngày sau mốc</span></div>', unsafe_allow_html=True)
    tt_tam = pd.concat([kq["theo_tam"].assign(loai=ten_ngan)] + ([] if la_moc else [kq["theo_tam_moc"].assign(loai=TEN_MOC)]))
    tt_tam["pt"] = tt_tam.WMAPE * 100
    C.ve_bd(alt.Chart(tt_tam).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=22)).encode(
        x=alt.X("ngay_thu:Q", title="Ngày thứ … sau mốc", scale=alt.Scale(domain=[1, tam_h], nice=False), axis=alt.Axis(tickMinStep=1)),
        y=alt.Y("pt:Q", title="WMAPE (%)"),
        color=alt.Color("loai:N", scale=alt.Scale(domain=DS_LOAI, range=[C.C_AI, C.C_MOC][:len(DS_LOAI)]), legend=alt.Legend(orient="top", title=None)),
        strokeDash=alt.condition("datum.loai == 'Lặp lại tuần gần nhất'", alt.value([5, 3]), alt.value([1, 0])),
        tooltip=[alt.Tooltip("ngay_thu:Q", title="Ngày thứ"), alt.Tooltip("loai:N", title=" "), alt.Tooltip("pt:Q", title="WMAPE %", format=".1f")]
    ).properties(height=240))
    t = kq["theo_tam"].dropna()
    tuan = t.assign(tuan=(t.ngay_thu - 1) // 7 + 1).groupby("tuan").WMAPE.mean()
    C.ghi("mỗi điểm là sai số của các dự báo đứng cách mốc đúng chừng ấy ngày; ít mã, ít mốc thì đường dao động mạnh.",
          "WMAPE trung bình " + ", ".join(f"tuần {int(k)}: {pt(v)}" for k, v in tuan.items()) + "." if len(tuan) else "chưa đủ điểm.")
with b:
    them = kq["them"]
    if them.get("quan_trong_cot"):
        st.markdown('<div class="nhan-bd"><b>LightGBM dựa vào cột nào</b><span>15 cột có tổng mức giảm sai số (gain) lớn nhất, tô theo nhóm</span></div>',
                    unsafe_allow_html=True)
        qc = pd.Series(them["quan_trong_cot"]).sort_values(ascending=False)
        qc = (qc / qc.sum() * 100).head(15).rename("pt").reset_index().rename(columns={"index": "cot"})
        qc["nhom"] = qc.cot.map(them.get("nhom_cot", {})).fillna("Khác")
        qc["nhan"] = qc.pt.map(lambda v: vn(v, 1))
        ds_nhom = list(dict.fromkeys(qc.nhom))
        bq = alt.Chart(qc).encode(y=alt.Y("cot:N", sort=list(qc.cot), title=None, axis=alt.Axis(labelLimit=200)),
                                  x=alt.X("pt:Q", title="% tổng gain", scale=alt.Scale(domain=[0, qc.pt.max() * 1.2])))
        C.ve_bd((bq.mark_bar(height=13).encode(
            color=alt.Color("nhom:N", scale=alt.Scale(domain=ds_nhom, range=([C.C_AI, C.HO_PHACH, C.LA, C.MUC2, C.C_AI2, C.C_MOC] * 3)[:len(ds_nhom)]),
                            legend=alt.Legend(orient="top", title=None, columns=3)),
            tooltip=[alt.Tooltip("cot:N", title="Cột"), alt.Tooltip("nhom:N", title="Nhóm"), alt.Tooltip("pt:Q", title="%", format=".1f")])
                 + bq.mark_text(align="left", dx=4, color=C.MUC, fontSize=11, fontWeight=600).encode(text="nhan:N")
                 ).properties(height=alt.Step(22)))
        qt = pd.Series(them["quan_trong"]).sort_values(ascending=False)
        qt = qt / qt.sum() * 100
        C.ghi("thanh càng dài, mô hình càng dựa vào cột đó khi chia nhánh cây (cộng qua mọi cây, mọi mốc).",
              f"cột mạnh nhất: {qc.cot.iloc[0]} ({vn(qc.pt.iloc[0], 0)}%); theo nhóm: {qt.index[0].lower()} {vn(qt.iloc[0], 0)}%, "
              f"{qt.index[1].lower()} {vn(qt.iloc[1], 0)}%.")
    elif len(ma_cham_h) == 1:
        TREN, DUOI = ("Tồn thật cao hơn dự kiến", "Tồn thật thấp hơn dự kiến") if LA_TON else ("Dự báo thiếu", "Dự báo thừa")
        st.markdown(f'<div class="nhan-bd"><b>Lệch từng ngày: số thật − dự báo</b><span>trên 0: {TREN.lower()} · dưới 0: {DUOI.lower()}</span></div>',
                    unsafe_allow_html=True)
        lc = p.dropna(subset=["y_that"]).assign(lech=lambda x: x.y_that - x.du_bao)
        lc["chieu"] = np.where(lc.lech >= 0, TREN, DUOI)
        C.ve_bd(alt.Chart(lc).mark_bar(width={"band": 0.7}).encode(
            x=alt.X("date:T", title=None, axis=alt.Axis(format="%d/%m")), y=alt.Y("lech:Q", title=f"{don_vi} / ngày"),
            color=alt.Color("chieu:N", scale=alt.Scale(domain=[TREN, DUOI], range=[C.HO_PHACH, C.C_AI]), legend=alt.Legend(orient="top", title=None)),
            tooltip=[alt.Tooltip("date:T", title="Ngày", format="%d/%m/%Y"), alt.Tooltip("y_that:Q", title="Thật", format=",.1f"),
                     alt.Tooltip("du_bao:Q", title="Dự báo", format=",.1f"), alt.Tooltip("lech:Q", title="Lệch", format="+,.1f")]).properties(height=240))
        C.ghi("mỗi cột là một ngày được chấm; cột càng cao, ngày đó sai càng nhiều.",
              f"{int((lc.lech > 0).sum())} ngày {TREN.lower()}, {int((lc.lech < 0).sum())} ngày {DUOI.lower()}; "
              f"lệch lớn nhất {vn(lc.lech.abs().max(), 1)} {don_vi} ngày {lc.loc[lc.lech.abs().idxmax(), 'date']:%d/%m}." if len(lc) else "không có ngày được chấm.")
    else:
        st.markdown('<div class="nhan-bd"><b>Sai số theo từng mã</b><span>WMAPE của các mã được chấm, mã bán nhiều trước</span></div>',
                    unsafe_allow_html=True)
        tm = kq["theo_ma"].sort_values("tong_that", ascending=False).head(15)
        tm["pt"] = tm.WMAPE * 100
        tm["nhan"] = tm.pt.map(lambda v: vn(v, 1))
        bm_ = alt.Chart(tm).encode(y=alt.Y("ma_sku:N", sort=list(tm.ma_sku), title=None),
                                   x=alt.X("pt:Q", title="WMAPE (%)", scale=alt.Scale(domain=[0, tm.pt.max() * 1.18])))
        C.ve_bd((bm_.mark_bar(height=12, color=C.C_AI).encode(
            tooltip=[alt.Tooltip("ma_sku:N", title="Mã"), alt.Tooltip("pt:Q", title="WMAPE %", format=".1f"),
                     alt.Tooltip("tong_that:Q", title="Tổng thật", format=",.0f")])
                 + bm_.mark_text(align="left", dx=4, color=C.MUC, fontSize=11, fontWeight=600).encode(text="nhan:N")
                 ).properties(height=alt.Step(22)))
        C.ghi("mỗi thanh là sai số của một mã trên các ngày được chấm.",
              f"mã sai nhiều nhất trong nhóm bán chạy: {tm.sort_values('WMAPE').ma_sku.iloc[-1]} ({pt(tm.WMAPE.max())}).")

# 3. qua trinh huan luyen: cau hinh + du lieu hoc, duong hoc (theo cay / theo luot) hoac phan rieng cua thuat toan, chan doan sai so
C.muc("Quá trình huấn luyện", "cấu hình, dữ liệu học, đường học và chẩn đoán sai số của lần thực thi này (số đo ngay trong lúc chạy)")
tth, dlh = them.get("thong_tin_hoc", {}), them.get("du_lieu_hoc", {})
gia_tri = lambda v: ("bật" if v else "tắt") if isinstance(v, (bool, np.bool_)) else (vn(v, 0) if isinstance(v, (int, np.integer))
                                                                                   else (f"{v:g}".replace(".", ",") if isinstance(v, float) else str(v)))
hang = [("Thuật toán", tt_h.ten), ("Nhóm", tt_h.nhom), ("Cách học", "một mô hình chung cho mọi mã" if tt_h.hoc == "toan_kho" else "mỗi mã một mô hình")]
for p_ in T.dang_dung(tt_h, kq["ts"]):
    v_, v_da = kq["ts"][p_.khoa], p_.gia_tri_do_an
    hang.append((p_.nhan.split(" (")[0], gia_tri(v_) + ("" if v_ == v_da else f"  (đồ án: {gia_tri(v_da)})")))
if not tt_h.tham_so:
    hang.append(("Tham số", "không có: không học tham số nào"))
if dlh:
    hang.append(("Lịch sử dùng để học (mốc cuối)", f"{dlh['so_ma']} mã · {ngay_vn(dlh['tu'])} – {ngay_vn(dlh['den'])}"))
    hang.append(("Ô mã × ngày có nhu cầu tin được", vn(dlh["so_dong_tin_duoc"], 0)))
if tth.get("so_dac_trung"):
    hang.append(("Số đặc trưng đầu vào", vn(tth["so_dac_trung"], 0)))
if tth.get("so_dong_hoc"):
    hang.append(("Số dòng học (mốc cuối)", vn(tth["so_dong_hoc"], 0) + (f" {tth['don_vi_dong']}" if tth.get("don_vi_dong") else "")))
if tth.get("so_mo_hinh"):
    hang.append(("Mô hình được học (mốc cuối)", f"{vn(tth['so_mo_hinh'], 0)} · {tth.get('mo_hinh_con', '')}"))
if them.get("mang"):
    hang.append(("Số tham số của mạng", vn(them["mang"]["so_tham_so"], 0) + " mỗi mạng"))
hang.append(("Thiết bị", them["mang"]["thiet_bi"].replace("NVIDIA GeForce ", "") if them.get("mang") else "CPU"))
if them.get("giay_moc"):
    g_, gd_ = them["giay_moc"], sum(them.get("giay_do", []))
    hang.append(("Thời gian học + dự báo", f"{vn((sum(g_) - gd_) / len(g_), 1)} giây / mốc · {len(g_)} mốc"))
    if gd_ >= 0.5:
        hang.append(("Thời gian đo đường học", f"{vn(gd_, 1)} giây (chỉ để vẽ, không thuộc lúc học)"))

a, b = st.columns([0.42, 0.58], gap="large")
with a:
    st.markdown('<div class="nhan-bd"><b>Cấu hình và dữ liệu học</b><span>giá trị khác lần chạy chính của đồ án ghi kèm trong ngoặc</span></div>',
                unsafe_allow_html=True)
    st.dataframe(pd.DataFrame(hang, columns=["Mục", "Giá trị"]), hide_index=True, use_container_width=True, height=36 * len(hang) + 38)
with b:
    if them.get("duong_hoc"):
        dh = pd.DataFrame.from_dict(them["duong_hoc"], orient="index", columns=["sh", "yh", "sd", "yd"]).sort_index()
        dh["hoc"], dh["doan"] = dh.sh / dh.yh * 100, (dh.sd / dh.yd.where(dh.yd > 0)) * 100
        HOC, DOAN = f"Dữ liệu học (mẫu {vn(T.MAU_DUONG_HOC, 0)} dòng)", "28 ngày cần đoán (chỉ quan sát)"
        ve = pd.concat([pd.DataFrame({"k": dh.index, "pt": dh.hoc, "loai": HOC}), pd.DataFrame({"k": dh.index, "pt": dh.doan, "loai": DOAN})]).dropna()
        st.markdown('<div class="nhan-bd"><b>Đường học: sai số theo số cây</b><span>WMAPE khi chỉ dùng k cây đầu của mô hình đã học, cộng mọi mốc</span></div>',
                    unsafe_allow_html=True)
        k_min = dh.doan.idxmin() if dh.doan.notna().any() else None
        lop = [alt.Chart(ve).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=14)).encode(
            x=alt.X("k:Q", title="Số cây đã học", axis=alt.Axis(format="d")), y=alt.Y("pt:Q", title="WMAPE (%)", scale=alt.Scale(zero=False)),
            color=alt.Color("loai:N", scale=alt.Scale(domain=[HOC, DOAN], range=[C.C_AI, C.HO_PHACH]), legend=alt.Legend(orient="top", title=None, labelLimit=400)),
            strokeDash=alt.condition(f"datum.loai == '{DOAN}'", alt.value([5, 3]), alt.value([1, 0])),
            tooltip=[alt.Tooltip("loai:N", title=" "), alt.Tooltip("k:Q", title="Số cây"), alt.Tooltip("pt:Q", title="WMAPE %", format=".1f")])]
        if k_min is not None:
            lop.append(alt.Chart(pd.DataFrame({"k": [k_min], "pt": [dh.doan[k_min]]})).mark_point(size=110, color=C.HO_PHACH, filled=True).encode(
                x="k:Q", y="pt:Q", tooltip=[alt.Tooltip("k:Q", title="Thấp nhất ở số cây"), alt.Tooltip("pt:Q", title="WMAPE %", format=".1f")]))
        C.ve_bd(alt.layer(*lop).properties(height=300))
        n_cay = int(dh.index.max())
        C.ghi("đường xanh: sai số trên dữ liệu học, giảm dần khi thêm cây. Đường cam đứt: sai số trên 28 ngày sau mốc của mọi mã, chỉ để quan sát, "
              "không dùng để dừng sớm hay chọn số cây (số cây chọn trên giai đoạn kiểm định). Hai đường càng tách xa, mô hình càng học thuộc dữ liệu học.",
              f"với {n_cay} cây: dữ liệu học {vn(dh.hoc.iloc[-1], 1)}%, 28 ngày cần đoán {vn(dh.doan.iloc[-1], 1)}%"
              + (f"; thấp nhất {vn(dh.doan[k_min], 1)}% ở {k_min} cây" + (", thêm cây sau đó gần như không giúp đoán tốt hơn." if k_min < 0.7 * n_cay
                                                                            and dh.doan.iloc[-1] - dh.doan[k_min] < 1 else
                                                                            (", thêm cây sau đó làm sai số tăng (bắt đầu quá khớp)." if k_min < 0.7 * n_cay else "."))
                 if k_min is not None else "."))
    elif them.get("loss"):
        ls = pd.DataFrame(them["loss"])
        if them.get("wmape"):
            ls = ls.merge(pd.DataFrame(them["wmape"]), on=["moc", "mang", "luot"], how="left")
        ls["buoc"] = ls.groupby(["mang"]).cumcount() + 1                   # luot hoc lien tiep cua moi mang qua cac moc
        ls["duong"] = "Mạng " + ls.mang.astype(str)
        mau_ = alt.Scale(range=[C.C_AI, C.C_MOC, C.LA])
        st.markdown('<div class="nhan-bd"><b>Đường học theo lượt</b><span>trên: mất mát trên dữ liệu học · dưới: WMAPE trên 28 ngày sau mốc (chỉ quan sát)</span></div>',
                    unsafe_allow_html=True)
        x_ = alt.X("buoc:Q", title="Lượt học (nối tiếp qua các mốc)", axis=alt.Axis(tickMinStep=1, format="d"))
        tip = [alt.Tooltip("duong:N", title=" "), alt.Tooltip("moc:Q", title="Mốc"), alt.Tooltip("luot:Q", title="Lượt trong mốc")]
        C.ve_bd(alt.Chart(ls).mark_line(strokeWidth=2, point=alt.OverlayMarkDef(size=16)).encode(
            x=x_, y=alt.Y("loss:Q", title="Mất mát", scale=alt.Scale(zero=False)),
            color=alt.Color("duong:N", scale=mau_, legend=alt.Legend(orient="top", title=None) if ls.duong.nunique() > 1 else None),
            tooltip=tip + [alt.Tooltip("loss:Q", title="Mất mát", format=".4f")]).properties(height=160))
        if "wmape" in ls and ls.wmape.notna().any():
            ls["pt"] = ls.wmape * 100
            C.ve_bd(alt.Chart(ls).mark_line(strokeWidth=2, strokeDash=[5, 3], point=alt.OverlayMarkDef(size=16)).encode(
                x=x_, y=alt.Y("pt:Q", title="WMAPE (%)", scale=alt.Scale(zero=False)), color=alt.Color("duong:N", scale=mau_, legend=None),
                tooltip=tip + [alt.Tooltip("pt:Q", title="WMAPE %", format=".1f")]).properties(height=160))
        m1 = ls[ls.mang == 1]
        C.ghi("mỗi điểm là một lượt học. Mất mát đo trên dữ liệu học (càng thấp càng khớp); WMAPE đo dự báo của chính mạng đó cho 28 ngày sau mốc, "
              "mọi mã, sau mỗi lượt, chỉ để quan sát. Các mốc sau học tiếp từ mạng của mốc trước, như đồ án.",
              f"mạng 1: mất mát {vn(m1.loss.iloc[0], 4)} → {vn(m1.loss.iloc[-1], 4)}"
              + (f"; WMAPE 28 ngày {pt(m1.wmape.iloc[0])} → {pt(m1.wmape.iloc[-1])}, thấp nhất {pt(m1.wmape.min())} ở lượt {int(m1.buoc[m1.wmape.idxmin()])}"
                 + ("; mất mát vẫn giảm nhưng sai số dự báo không giảm theo: học thêm chưa giúp đoán tốt hơn (có thể bắt đầu học thuộc)."
                    if len(m1) > 3 and m1.wmape.iloc[-1] > m1.wmape.min() * 1.03 else ".")
                 if "wmape" in m1 and m1.wmape.notna().any() else "."))
    elif them.get("he_so"):
        st.markdown('<div class="nhan-bd"><b>Hồi quy: hệ số học được của từng yếu tố</b><span>12 hệ số lớn nhất (theo trị tuyệt đối), mốc cuối</span></div>',
                    unsafe_allow_html=True)
        hs = pd.Series(them["he_so"])
        hs = hs[hs.abs().sort_values(ascending=False).index[:12]].rename("he_so").reset_index().rename(columns={"index": "yeu_to"})
        hs["chieu"] = np.where(hs.he_so >= 0, "Làm tăng", "Làm giảm")
        hs["nhan"] = hs.he_so.map(lambda v: ("+" if v >= 0 else "") + vn(v, 2))
        hs["vi_tri"] = hs.he_so.clip(lower=0)
        bh = alt.Chart(hs).encode(y=alt.Y("yeu_to:N", sort=list(hs.yeu_to), title=None, axis=alt.Axis(labelLimit=230)))
        mien = [min(0.0, hs.he_so.min()) * 1.2, max(hs.he_so.max(), 0.05) * 1.3]
        C.ve_bd((bh.mark_bar(height=14).encode(
            x=alt.X("he_so:Q", title="Hệ số" + (" (lần mức bán trung bình của mã)" if kq["ts"].get("chuan_hoa") else ""),
                    scale=alt.Scale(domain=mien, nice=False)),
            color=alt.Color("chieu:N", scale=alt.Scale(domain=["Làm tăng", "Làm giảm"], range=[C.C_AI, C.HO_PHACH]), legend=alt.Legend(orient="top", title=None)),
            tooltip=[alt.Tooltip("yeu_to:N", title="Yếu tố"), alt.Tooltip("he_so:Q", title="Hệ số", format="+.3f")])
                 + bh.mark_text(align="left", dx=4, color=C.MUC, fontSize=11, fontWeight=600).encode(x="vi_tri:Q", text="nhan:N")
                 ).properties(height=alt.Step(22)))
        C.ghi("Ridge giải một lần (không học lặp): mỗi thanh là hệ số của một yếu tố; yếu tố có mặt (= 1) thì dự báo cộng thêm chừng ấy lần mức bán "
              f"trung bình của mã. Hệ số chặn (mức gốc) {vn(them['he_so_chan'], 2)}.",
              f"mạnh nhất: {hs.yeu_to.iloc[0].lower()} ({hs.nhan.iloc[0]}), rồi {hs.yeu_to.iloc[1].lower()} ({hs.nhan.iloc[1]}).")
    elif them.get("thanh_phan"):
        tp = them["thanh_phan"]
        bang_tp = tp["bang"]
        st.markdown(f'<div class="nhan-bd"><b>Prophet tách mã {tp["ma"]} thành các thành phần</b><span>365 ngày trước mốc cuối + ngày dự báo; '
                    f'{"cộng" if kq["ts"]["che_do"].startswith("Cộng") else "nhân (tỉ lệ)"}</span></div>', unsafe_allow_html=True)
        for ten_tp in dict.fromkeys(bang_tp.thanh_phan):
            x_tp = bang_tp[bang_tp.thanh_phan == ten_tp]
            C.ve_bd(alt.layer(
                alt.Chart(x_tp).mark_line(strokeWidth=1.6, color=C.C_AI).encode(
                    x=alt.X("date:T", title=None, axis=alt.Axis(format="%m/%Y", labels=ten_tp == list(dict.fromkeys(bang_tp.thanh_phan))[-1])),
                    y=alt.Y("gia_tri:Q", title=None, axis=alt.Axis(tickCount=3, format="~s")),
                    tooltip=[alt.Tooltip("date:T", title="Ngày", format="%d/%m/%Y"), alt.Tooltip("gia_tri:Q", title=ten_tp, format=",.2f")]),
                alt.Chart(pd.DataFrame({"date": [moc_h[-1]]})).mark_rule(color=C.MUC2, strokeDash=[2, 2]).encode(x="date:T"),
                alt.Chart(pd.DataFrame({"date": [x_tp.date.min()], "t": [ten_tp]})).mark_text(
                    align="left", baseline="top", dx=2, color=C.MUC, fontSize=12, fontWeight=600).encode(x="date:T", y=alt.value(2), text="t:N")
            ).properties(height=105))
        C.ghi("Prophet học một đường xu hướng và các nhịp lặp lại; dự báo là tổng (hoặc tích) các thành phần. Vạch đứt là ngày mốc.",
              "các thành phần có trong mô hình: " + ", ".join(t.lower() for t in dict.fromkeys(bang_tp.thanh_phan)) + ".")
    elif them.get("mo_hinh_tung_ma"):
        st.markdown('<div class="nhan-bd"><b>Mô hình máy chọn cho từng mã</b><span>dạng / bậc cuối cùng sau khi học (mốc cuối)</span></div>',
                    unsafe_allow_html=True)
        mh = pd.Series(them["mo_hinh_tung_ma"]).rename("mo_hinh")
        dem = mh.value_counts().rename_axis("Mô hình").rename("Số mã").reset_index()
        st.dataframe(dem.head(12), hide_index=True, use_container_width=True)
        ma_mh = ma_cham_h[0] if len(ma_cham_h) == 1 else (ma if ma in mh.index else mh.index[0])
        C.ghi("ARIMA(p,d,q)(P,D,Q)[7]: bậc hồi quy, sai phân, trung bình trượt và phần mùa vụ tuần; ETS(sai số, xu hướng, mùa): A cộng, M nhân, N không có. "
              "Máy thử nhiều dạng và giữ dạng có AIC nhỏ nhất.",
              f"mã {ma_mh}: {mh.get(ma_mh, '—')}; dạng phổ biến nhất: {dem.iloc[0, 0]} ({dem.iloc[0, 1]} mã).")
    else:
        st.markdown('<div class="nhan-bd"><b>Không có bước học lặp</b><span>thuật toán mốc so sánh</span></div>', unsafe_allow_html=True)
        st.markdown(f"**{tt_h.ten}** không học tham số từ dữ liệu: {tt_h.mo_ta[0].lower() + tt_h.mo_ta[1:]} Vì vậy không có đường học; "
                    "phần chẩn đoán sai số bên dưới vẫn so được với các thuật toán khác.")

# chan doan sai so: du bao so voi thuc te, phan bo sai so
dg = p.dropna(subset=["y_that", "du_bao"])
if len(dg):
    a, b = st.columns(2, gap="large")
    with a:
        st.markdown('<div class="nhan-bd"><b>Dự báo so với thực tế</b><span>mỗi điểm là một mã × một ngày được chấm; đường chéo = dự báo đúng</span></div>',
                    unsafe_allow_html=True)
        dv = dg.sample(min(len(dg), 3000), random_state=0)
        lon_ = float(max(dv.y_that.max(), dv.du_bao.max(), 1))
        C.ve_bd(alt.layer(
            alt.Chart(dv).mark_circle(size=16, opacity=0.35, color=C.C_AI).encode(
                x=alt.X("du_bao:Q", title=f"Dự báo ({don_vi} / ngày)", scale=alt.Scale(domain=[0, lon_])),
                y=alt.Y("y_that:Q", title=f"Thực tế ({don_vi} / ngày)", scale=alt.Scale(domain=[0, lon_])),
                tooltip=[alt.Tooltip("ma_sku:N", title="Mã"), alt.Tooltip("date:T", title="Ngày", format="%d/%m/%Y"),
                         alt.Tooltip("du_bao:Q", title="Dự báo", format=",.1f"), alt.Tooltip("y_that:Q", title="Thực tế", format=",.1f")]),
            alt.Chart(pd.DataFrame({"x": [0.0, lon_], "y": [0.0, lon_]})).mark_line(color=C.MUC2, strokeDash=[4, 3]).encode(x="x:Q", y="y:Q")
        ).properties(height=280))
        r_ = float(np.corrcoef(dg.du_bao, dg.y_that)[0, 1]) if len(dg) > 2 and dg.du_bao.std() > 0 else np.nan
        C.ghi("điểm nằm trên đường chéo: thực tế cao hơn dự báo (dự báo thiếu); dưới đường chéo: dự báo thừa."
              + (f" Vẽ {vn(len(dv), 0)} / {vn(len(dg), 0)} điểm lấy ngẫu nhiên." if len(dv) < len(dg) else ""),
              f"{pt((dg.y_that > dg.du_bao).mean(), 0)} điểm dự báo thiếu; hệ số tương quan dự báo – thực tế {vn(r_, 2) if r_ == r_ else '—'}.")
    with b:
        st.markdown(f'<div class="nhan-bd"><b>Phân bố sai số</b><span>thực tế − dự báo ({don_vi} / ngày); bỏ 1% hai đầu cho dễ nhìn</span></div>',
                    unsafe_allow_html=True)
        e_ = (dg.y_that - dg.du_bao).rename("e").to_frame()
        lo_, hi_ = e_.e.quantile([0.01, 0.99])
        e_v = e_[e_.e.between(lo_, hi_)].assign(chieu=lambda x: np.where(x.e >= 0, "Dự báo thiếu", "Dự báo thừa"))
        C.ve_bd(alt.layer(
            alt.Chart(e_v).mark_bar().encode(
                x=alt.X("e:Q", bin=alt.Bin(maxbins=40), title="Sai số"), y=alt.Y("count():Q", title="Số điểm"),
                color=alt.Color("chieu:N", scale=alt.Scale(domain=["Dự báo thiếu", "Dự báo thừa"], range=[C.HO_PHACH, C.C_AI]),
                                legend=alt.Legend(orient="top", title=None)),
                tooltip=[alt.Tooltip("count():Q", title="Số điểm")]),
            alt.Chart(pd.DataFrame({"x": [0.0]})).mark_rule(color=C.MUC, strokeDash=[4, 3]).encode(x="x:Q")
        ).properties(height=280))
        C.ghi("cột càng dồn quanh 0 (vạch đứt), dự báo càng sát; lệch hẳn về một bên là dự báo lệch có hệ thống.",
              f"trung vị {vn(e_.e.median(), 1)}, trung bình {vn(e_.e.mean(), 1)} {don_vi} / ngày; "
              f"80% điểm sai trong khoảng {vn(e_.e.quantile(0.1), 1)} đến {vn(e_.e.quantile(0.9), 1)}.")

# 4. so sanh cac lan chay
C.muc("So sánh các lần chạy", "mỗi lần bấm Thực thi được giữ lại trong phiên này; đổi thuật toán / tham số rồi chạy lại để so")
ls = pd.DataFrame(s.tn_lich_su)
la = lambda cot, v: ls[cot].apply(lambda x: x == v)                     # so tuple tung o (== cua pandas se trai tuple ra)
cung = ls[la("du_lieu", ls[la("khoa", s.tn_hien)].du_lieu.iloc[-1])].copy() if len(ls) and la("khoa", s.tn_hien).any() else ls.iloc[:0]
so_lan_cung = len(cung)
if so_lan_cung > 1:                                                     # chon chi so truoc, roi chi ve cac lan co chi so do
    CS_SS = {"WMAPE (%)": ("WMAPE", 100, 1), "MAE": ("MAE", 1, 1), "RMSE": ("RMSE", 1, 1), "MASE": ("MASE", 1, 2), "Bias (%)": ("Bias", 100, 1)}
    chon_ss = st.radio("Chỉ số để so sánh", list(CS_SS), horizontal=True, key="tn_ss_cs")
    cot_ss, he_ss, nd_ss = CS_SS[chon_ss]
    la_b = cot_ss == "Bias"
    cung["pt"] = pd.to_numeric(cung[cot_ss], errors="coerce") * he_ss
    cung = cung[cung.pt.notna()].copy()
    if len(cung) < 2:
        st.caption(f"Chưa đủ 2 lần chạy có {chon_ss} để so sánh.")
if so_lan_cung > 1 and len(cung) > 1:
    cung["nhan"] = "#" + cung.lan.astype(str) + " " + cung.thuat_toan
    cung["dang_xem"] = np.where(cung.khoa.apply(lambda x: x == s.tn_hien), "Lần đang xem", "Lần khác")
    cot_moc = f"{cot_ss}_moc"
    moc_ss = float(cung[cot_moc].iloc[-1]) * he_ss if cot_moc in cung and pd.notna(cung[cot_moc].iloc[-1]) else np.nan
    cung["so"] = cung.pt.map(lambda v: ("+" if la_b and v >= 0 else "") + vn(v, nd_ss))
    cung["vi_tri"] = cung.pt.clip(lower=0) if la_b else cung.pt
    cung["k_xep"] = cung.pt.abs() if la_b else cung.pt
    cung_v = cung[["nhan", "pt", "so", "vi_tri", "dang_xem", "tham_so", "giay"]]      # bo cot tuple (khoa): Streamlit doi du lieu chung cua lop sang Arrow
    lon = max(cung.pt.abs().max(), abs(moc_ss) if moc_ss == moc_ss else 0) or 1
    bc = alt.Chart(cung_v).encode(y=alt.Y("nhan:N", sort=list(cung.sort_values("k_xep").nhan), title=None, axis=alt.Axis(labelLimit=260)),
                                  x=alt.X("pt:Q", title=chon_ss, scale=alt.Scale(domain=[-lon * 1.3, lon * 1.3] if la_b else [0, lon * 1.18], nice=False)))
    so_bc = bc.mark_text(align="left", dx=4, color=C.MUC, fontSize=11, fontWeight=600).encode(x="vi_tri:Q", text="so:N")
    TEN_VACH = (f"Lặp lại tuần gần nhất: {('+' if la_b and moc_ss >= 0 else '') + vn(moc_ss, nd_ss)} (vạch đứt)" if moc_ss == moc_ss
                else "Lặp lại tuần gần nhất: chưa lưu với lần chạy này")
    mau_ss = alt.Scale(domain=["Lần đang xem", "Lần khác", TEN_VACH], range=[C.C_AI, C.C_AI2, C.C_MOC])
    cot = bc.mark_bar(height=14).encode(
        color=alt.Color("dang_xem:N", scale=mau_ss, legend=alt.Legend(orient="top", title=None, labelLimit=320)),
        tooltip=[alt.Tooltip("nhan:N", title="Lần"), alt.Tooltip("tham_so:N", title="Tham số"), alt.Tooltip("so:N", title=chon_ss),
                 alt.Tooltip("giay:Q", title="Giây", format=".0f")])
    lop_ss = [cot, so_bc]
    if moc_ss == moc_ss:
        lop_ss.append(alt.Chart(pd.DataFrame({"x": [moc_ss], "dang_xem": [TEN_VACH]})).mark_rule(strokeDash=[5, 3], strokeWidth=2).encode(
            x="x:Q", color=alt.Color("dang_xem:N", scale=mau_ss, legend=alt.Legend(orient="top", title=None, labelLimit=320)),
            tooltip=[alt.Tooltip("dang_xem:N", title=" ")]))
    if la_b:
        lop_ss.append(alt.Chart(pd.DataFrame({"x": [0.0]})).mark_rule(color=C.MUC2).encode(x="x:Q"))
    C.ve_bd(alt.layer(*lop_ss).properties(height=alt.Step(28)))      # chieu cao co dinh + chu thich mau o tren: vung ve bi ep ve ~0 (da gap)
    tot = cung.sort_values("k_xep").iloc[0]
    C.ghi(f"chỉ so các lần chạy CÙNG dữ liệu (cùng mục tiêu, phạm vi, mốc và tầm) với lần đang xem; chọn chỉ số ở trên; vạch cam đứt là lặp lại tuần gần nhất. "
          + ("Bias: thanh càng gần vạch 0 càng tốt." if la_b else "Thanh càng ngắn càng tốt."),
          f"tốt nhất theo {chon_ss}: #{tot.lan} {tot.thuat_toan} ({tot.tham_so}), {tot.so}, chạy {vn(tot.giay, 0)} giây.")
elif so_lan_cung <= 1 and len(ls):
    st.caption("Mới có 1 lần chạy với dữ liệu này. Đổi thuật toán hoặc tham số ở bước 2, 3 rồi bấm Thực thi để có biểu đồ so sánh.")
if len(ls):
    if "MASE" not in ls:
        ls["MASE"] = np.nan
    bang = ls[["lan", "thuat_toan", "tham_so", "muc_tieu", "pham_vi", "moc", "tam", "WMAPE", "WMAPE_moc", "Bias", "MAE", "RMSE", "MASE", "giay"]].copy()
    for k in ("WMAPE", "WMAPE_moc", "Bias"):
        bang[k] = bang[k] * 100
    st.dataframe(bang.iloc[::-1], hide_index=True, use_container_width=True, column_config={
        "lan": "Lần", "thuat_toan": "Thuật toán", "tham_so": st.column_config.TextColumn("Tham số", width="large"), "muc_tieu": "Dự báo",
        "pham_vi": "Chấm trên", "moc": "Mốc × số mốc", "tam": "Tầm (ngày)",
        "WMAPE": st.column_config.NumberColumn("WMAPE %", format="%.1f"), "WMAPE_moc": st.column_config.NumberColumn("Lặp lại tuần %", format="%.1f"),
        "Bias": st.column_config.NumberColumn("Bias %", format="%+.1f"), "MAE": st.column_config.NumberColumn("MAE", format="%.1f"),
        "RMSE": st.column_config.NumberColumn("RMSE", format="%.1f"), "MASE": st.column_config.NumberColumn("MASE", format="%.2f"),
        "giay": st.column_config.NumberColumn("Giây", format="%.0f")})
    if st.button("Xóa lịch sử so sánh", key="tn_xoa"):
        s.tn_lich_su, s.tn_kq = [], {}
        s.pop("tn_hien", None)
        st.rerun()
