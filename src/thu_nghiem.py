"""Phong thu nghiem mo hinh (man "Thu nghiem mo hinh" cua dashboard): nguoi dung di 3 buoc roi bam Thuc thi.
  Buoc 1 - Du lieu: du bao cai gi (nhu cau xuat kho / ton kho cuoi ngay), ma hang, pham vi cham, moc bat dau, tam du bao.
  Buoc 2 - Thuat toan: chon trong danh sach cac thuat toan DO AN DA LAM (THUAT_TOAN).
  Buoc 3 - Tham so: chinh tung con so (THUAT_TOAN[..].tham_so), co ghi gia tri do an dung.
  Thuc thi: chay(...) -> du bao + chi so (WMAPE, Bias, MAE, RMSE) + so voi cach don gian nhat (lap lai tuan gan nhat).
Dung DUNG ham hoc cua do an: statsforecast (ARIMA, ETS, trung binh truot - nhu src/mo_hinh_baseline.py), mo_hinh_prophet.hoc_prophet,
nang_cap_du_bao.make_model (LightGBM lgb_v3), mo_hinh_dl (RNN, LSTM). Chi doi tham so; KHONG ghi CSDL, KHONG ghi tep ket qua.
Khong nhin truoc: moi moc chi dua lich su den ngay moc + cac cot biet truoc (danh_gia.KNOWN_AHEAD), nhu backtest cua do an.
Cham tren ngay "cau tin duoc" (cot y_cham, nhu danh_gia.py). Mac dinh thu tren giai doan kiem dinh (validation2): tap kiem tra
cua do an chi dung 1 lan, o day chi de xem.
"""
import os
import sys
import threading
import time
from dataclasses import dataclass

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kiem_tra_du_lieu import moc_thoi_gian  # noqa: E402

TAM = 28                       # mo hinh luon du bao 28 ngay (nhu do an); nguoi dung chon cham 7 / 14 / 28 ngay dau
TAM_CHON = (7, 14, 28)
HAT_GIONG_DL = (20261102, 20261103, 20261104)      # = mo_hinh_dl.HAT_GIONG
_KHOA_DL = threading.Lock()                        # chay hoc sau doi tam bien cua mo_hinh_dl: moi luc 1 lan chay

MUC_TIEU = {
    "ton_kho": dict(ten="Số lượng hàng tồn kho (tính từ dự báo nhu cầu)", cot="ton_cuoi_ngay", tu_nhu_cau=True,
                    mo_ta="Thuật toán dự báo nhu cầu, rồi tồn kho dự kiến từng ngày = tồn kho ngày mốc + hàng nhập theo lịch − dự báo nhu cầu "
                          "cộng dồn (không âm), so với tồn kho thật. Giả định lịch nhập hàng 28 ngày tới đã biết (đơn đã đặt, đang về), "
                          "nên sai số tồn kho đến từ sai số dự báo nhu cầu. Đây là cách đồ án dùng dự báo để tính tồn kho."),
    "nhu_cau": dict(ten="Nhu cầu xuất kho mỗi ngày", cot="qty_out",
                    mo_ta="Lượng hàng xuất đi cửa hàng mỗi ngày; ngày hết hàng được bù (nhu cầu bị che), ngày kho nghỉ không chấm. "
                          "Đây là đại lượng đồ án dự báo."),
    "ton_kho_truc_tiep": dict(ten="Tồn kho cuối ngày (dự báo thẳng chuỗi tồn kho)", cot="ton_cuoi_ngay",
                              mo_ta="Thuật toán học thẳng chuỗi tồn kho cuối ngày, không qua nhu cầu. Tồn kho phụ thuộc vào chính quyết định "
                                    "đặt hàng của kho nên cách này kém tin cậy; để so sánh với cách tính từ dự báo nhu cầu."),
    "nhap_kho": dict(ten="Lượng nhập kho mỗi ngày", cot="qty_in",
                     mo_ta="Lượng hàng nhà cung cấp giao về kho mỗi ngày. Do lịch đặt hàng của kho quyết định nên rất rời rạc "
                           "(phần lớn các ngày bằng 0, vài ngày nhận cả lô); đồ án không dự báo đại lượng này. Mục này để so sánh."),
}

TAP = {"validation2": "Giai đoạn kiểm định (dùng để thử tham số)", "test": "Giai đoạn kiểm tra (đồ án chỉ dùng 1 lần, ở đây chỉ để xem)"}


@dataclass(frozen=True)
class ThamSo:
    khoa: str
    nhan: str
    kieu: str                       # "nguyen" | "thuc" | "chon" | "bat_tat"
    mac_dinh: object
    nho: float = None
    lon: float = None
    buoc: float = None
    lua_chon: tuple = ()
    giai_thich: str = ""
    do_an: object = None            # gia tri lan chay chinh cua do an (None = bang mac dinh)
    hien_khi: tuple = None          # (khoa, gia tri): chi dung / chi hien khi tham so kia co gia tri do

    @property
    def gia_tri_do_an(self):
        return self.mac_dinh if self.do_an is None else self.do_an


@dataclass(frozen=True)
class ThuatToan:
    ma: str
    ten: str
    nhom: str
    mo_ta: str
    hoc: str                        # "tung_ma": moi ma 1 mo hinh rieng | "toan_kho": 1 mo hinh chung cho moi ma
    tham_so: tuple
    ma_do_an: str = None            # ten mo hinh trong bang ket_qua_mo_hinh (ket qua lan chay chinh)


_NGAY_HOC = lambda md=365: ThamSo("so_ngay_hoc", "Số ngày lịch sử để học", "nguyen", md, 60, 1095, 30,
                                  giai_thich="Chỉ học từ chừng này ngày gần nhất trước mốc. Ít ngày thì nhanh hơn nhưng có thể bỏ sót mùa vụ năm.")
_CHU_KY = ThamSo("chu_ky", "Chu kỳ mùa (ngày)", "nguyen", 7, 1, 28, 1, giai_thich="7 = chu kỳ tuần (bán theo thứ trong tuần). 1 = không có mùa vụ.")

THUAT_TOAN = {t.ma: t for t in [
    ThuatToan("naive_tuan", "Lặp lại tuần gần nhất (Seasonal Naive)", "Mốc so sánh",
              "Mỗi thứ trong tuần lấy đúng số của thứ đó ở tuần gần nhất. Không học gì: là mốc để biết mô hình khác có hơn cách đơn giản nhất không.",
              "tung_ma", (), "seasonal_naive_7"),
    ThuatToan("tb_truot", "Trung bình trượt", "Mốc so sánh",
              "Trung bình của N ngày gần nhất, dự báo phẳng cho mọi ngày tới.",
              "tung_ma", (ThamSo("cua_so", "Số ngày lấy trung bình (N)", "nguyen", 28, 3, 180, 1, giai_thich="N nhỏ: bám nhanh thay đổi gần đây; N lớn: mượt hơn."),),
              "tb_truot_28"),
    ThuatToan("ets", "ETS (làm trơn hàm mũ, Holt-Winters)", "Thống kê",
              "Làm trơn hàm mũ cho mức, xu hướng và mùa vụ; mỗi mã một mô hình. Dạng tự chọn: thử các dạng và giữ dạng có AIC nhỏ nhất.",
              "tung_ma", (ThamSo("dang", "Dạng mô hình", "chon", "Tự chọn (ZZZ)", lua_chon=("Tự chọn (ZZZ)", "Mức + mùa cộng (ANA)", "Mức + xu hướng + mùa cộng (AAA)", "Chỉ mức (ANN)"),
                                  giai_thich="Ba chữ: sai số, xu hướng, mùa vụ. A = cộng, M = nhân, N = không có, Z = để máy tự chọn."),
                          _CHU_KY, _NGAY_HOC()), "ets"),
    ThuatToan("arima", "ARIMA / SARIMA", "Thống kê",
              "Tự hồi quy (p) + sai phân (d) + trung bình trượt của sai số (q), thêm phần mùa vụ (P, D, Q) theo chu kỳ tuần; mỗi mã một mô hình. "
              "Tự chọn bậc: thử nhiều bậc, giữ bậc có AIC nhỏ nhất (chậm, khoảng 6–10 giây mỗi mã); tự đặt bậc: dùng đúng các số bên dưới (nhanh, dưới 1 giây mỗi mã).",
              "tung_ma", (ThamSo("che_do", "Cách chọn bậc", "chon", "Tự chọn bậc (AutoARIMA)", lua_chon=("Tự chọn bậc (AutoARIMA)", "Tự đặt bậc"),
                                 giai_thich="Đồ án dùng tự chọn bậc."),
                          ThamSo("p", "p: số ngày trước dùng để hồi quy", "nguyen", 2, 0, 5, 1, hien_khi=("che_do", "Tự đặt bậc")),
                          ThamSo("d", "d: số lần lấy sai phân", "nguyen", 1, 0, 2, 1, hien_khi=("che_do", "Tự đặt bậc")),
                          ThamSo("q", "q: số sai số trước", "nguyen", 1, 0, 5, 1, hien_khi=("che_do", "Tự đặt bậc")),
                          ThamSo("P", "P: hồi quy theo mùa", "nguyen", 1, 0, 2, 1, hien_khi=("che_do", "Tự đặt bậc")),
                          ThamSo("D", "D: sai phân theo mùa", "nguyen", 0, 0, 1, 1, hien_khi=("che_do", "Tự đặt bậc")),
                          ThamSo("Q", "Q: sai số theo mùa", "nguyen", 1, 0, 2, 1, hien_khi=("che_do", "Tự đặt bậc")),
                          _CHU_KY, _NGAY_HOC()), "arima"),
    ThuatToan("prophet", "Prophet (xu hướng + mùa vụ + ngày lễ)", "Thống kê",
              "Cộng (hoặc nhân) các thành phần: xu hướng dài hạn, mùa trong tuần, mùa trong năm, ngày lễ và khuyến mãi; mỗi mã một mô hình.",
              "tung_ma", (ThamSo("che_do", "Cách ghép thành phần", "chon", "Cộng (additive)", lua_chon=("Cộng (additive)", "Nhân (multiplicative)"),
                                 giai_thich="Đồ án chọn cộng trên tập kiểm định."),
                          ThamSo("changepoint_prior_scale", "Độ mềm của xu hướng", "thuc", 0.05, 0.001, 0.5, 0.001,
                                 giai_thich="Lớn: xu hướng bẻ gãy theo dữ liệu gần đây nhiều hơn (dễ quá khớp). Nhỏ: xu hướng gần như thẳng."),
                          ThamSo("seasonality_prior_scale", "Độ mạnh của mùa vụ", "thuc", 10.0, 0.1, 20.0, 0.1,
                                 giai_thich="Lớn: cho phép dao động theo tuần, theo năm mạnh hơn."),
                          ThamSo("ngay_le", "Dùng lịch ngày lễ, sale", "bat_tat", True),
                          ThamSo("khuyen_mai", "Dùng lịch khuyến mãi", "bat_tat", True)), "prophet"),
    ThuatToan("lightgbm", "LightGBM (hồi quy cây tăng cường)", "Học máy (hồi quy)",
              "Một mô hình hồi quy chung cho mọi mã: học từ lịch (thứ, tháng, Tết, lễ), khuyến mãi, đặc điểm mã và số bán từ 7–28 ngày trở về trước. "
              "Đây là phần chính của mô hình đồ án chọn (ket_hop_v4 = LightGBM ghép Prophet).",
              "toan_kho", (ThamSo("num_leaves", "Số lá mỗi cây", "nguyen", 63, 7, 255, 8, giai_thich="Nhiều lá: cây phức tạp hơn, học kỹ hơn, dễ quá khớp."),
                           ThamSo("learning_rate", "Tốc độ học", "thuc", 0.05, 0.005, 0.3, 0.005, giai_thich="Nhỏ: học chậm, cần nhiều cây hơn."),
                           ThamSo("n_estimators", "Số cây", "nguyen", 600, 50, 1500, 50, giai_thich="Ít cây thì chạy nhanh hơn gần như tỉ lệ thuận."),
                           ThamSo("min_child_samples", "Số dòng tối thiểu mỗi lá", "nguyen", 50, 5, 300, 5, giai_thich="Lớn: chống quá khớp."),
                           ThamSo("colsample_bytree", "Tỉ lệ đặc trưng mỗi cây", "thuc", 0.8, 0.3, 1.0, 0.05),
                           ThamSo("tweedie_variance_power", "Hệ số Tweedie", "thuc", 1.2, 1.05, 1.95, 0.05,
                                  giai_thich="Hàm mất mát cho số bán không âm, nhiều ngày bằng 0. Gần 1: giống Poisson; gần 2: giống Gamma."),
                           ThamSo("tach_tam", "Tách 3 mô hình theo tầm (1–7, 8–14, 15–28 ngày)", "bat_tat", True,
                                  giai_thich="Bật: tầm gần dùng số bán 7 ngày trước nên chính xác hơn, nhưng chạy lâu gấp khoảng 2,5 lần."),
                           ThamSo("am_lich", "Dùng cùng ngày âm lịch năm trước", "bat_tat", True)), "lgb_v3_AB"),
    ThuatToan("hoi_quy", "Hồi quy tuyến tính (Ridge)", "Học máy (hồi quy)",
              "Phương trình tuyến tính: dự báo = tổng (hệ số × yếu tố) gồm thứ trong tuần, tháng, Tết, lễ, sale, khuyến mãi "
              "và số bán từ 28 ngày trở về trước; mỗi mã được quy về mức bán trung bình của chính nó. Một phương trình chung, mỗi nhóm hàng "
              "hoặc mỗi mã một phương trình. Ridge thêm phạt (alpha) để các hệ số "
              "không phình to khi các yếu tố trùng nhau. Thêm theo góp ý của giảng viên: cấu hình chọn trên giai đoạn kiểm định, có trong bảng "
              "kết quả chính nhưng không tham gia chọn mô hình của đồ án.",
              "toan_kho", (ThamSo("pham_vi", "Phạm vi phương trình", "chon", "Mỗi mã một phương trình", lua_chon=("Một phương trình chung cho mọi mã", "Mỗi nhóm hàng một phương trình", "Mỗi mã một phương trình"),
                                  giai_thich="Chung: mọi mã dùng chung hệ số (học được từ nhiều dữ liệu, nhưng tác động của lễ, mùa vụ của vài "
                                             "mã bị rải sang mọi mã). Theo nhóm / theo mã: hệ số riêng, bắt được mùa vụ riêng của từng nhóm, từng mã."),
                           ThamSo("alpha", "Mức phạt hệ số (alpha)", "thuc", 10.0, 0.0, 100.0, 0.5,
                                  giai_thich="0 = hồi quy tuyến tính thường (bình phương nhỏ nhất). Lớn: hệ số bị kéo về 0, mô hình đơn giản hơn."),
                           ThamSo("chuan_hoa", "Quy mỗi mã về mức bán trung bình của nó", "bat_tat", True,
                                  giai_thich="Tắt: một phương trình cho số bán tuyệt đối, mã bán nhiều lấn át mã bán ít."),
                           ThamSo("dung_tre", "Dùng số bán từ 28 ngày trở về trước", "bat_tat", True,
                                  giai_thich="Số bán 28, 35, 42, 49, 364 ngày trước và trung bình 7, 28 ngày (lùi 28 ngày): chỉ dùng dữ liệu đã có lúc lập dự báo."),
                           ThamSo("su_kien", "Dùng lịch lễ, sự kiện biết trước", "bat_tat", False,
                                  giai_thich="Chọn trên giai đoạn kiểm định: bộ mô phỏng bỏ lịch lễ (tắt), số bán thật M5 giữ lịch lễ (bật).")),
              "hoi_quy_tuan"),
    ThuatToan("rnn", "RNN (mạng nơ-ron hồi quy)", "Học sâu",
              "Mạng nơ-ron hồi quy dạng mã hóa – giải mã: đọc N ngày gần nhất của mỗi mã rồi dự báo thẳng 28 ngày tới. Một mạng chung cho mọi mã, "
              "học trên card đồ họa nếu có.", "toan_kho", (), "rnn_tuan"),
    ThuatToan("lstm", "LSTM (mạng nơ-ron bộ nhớ dài – ngắn)", "Học sâu",
              "Như RNN nhưng mỗi ô có cổng nhớ / quên, giữ được thông tin lâu hơn. Một mạng chung cho mọi mã.", "toan_kho", (), "lstm_tuan"),
]}
_DL = (ThamSo("an", "Số nơ-ron ẩn mỗi lớp", "nguyen", 64, 16, 256, 16, giai_thich="Nhiều: mạng học được quan hệ phức tạp hơn, chậm hơn."),
       ThamSo("lop", "Số lớp", "nguyen", 2, 1, 3, 1),
       ThamSo("cua_so", "Số ngày đọc vào (cửa sổ)", "nguyen", 56, 14, 112, 7, giai_thich="Mạng đọc chừng này ngày gần nhất trước mốc."),
       ThamSo("so_luot", "Số lượt học (epoch)", "nguyen", 10, 1, 30, 1, do_an=30, giai_thich="Đồ án học 30 lượt; mặc định ở đây 10 lượt cho nhanh."),
       ThamSo("toc_do_hoc", "Tốc độ học", "thuc", 0.001, 0.0001, 0.01, 0.0001),
       ThamSo("so_hat_giong", "Số mạng học song song rồi lấy trung bình", "nguyen", 1, 1, 3, 1, do_an=3,
              giai_thich="Đồ án học 3 mạng (3 hạt giống ngẫu nhiên) và lấy trung bình; 1 mạng nhanh gấp 3."),
       ThamSo("mau_moi_luot", "Số mẫu mỗi lượt", "nguyen", 40000, 5000, 80000, 5000, giai_thich="Ít mẫu: mỗi lượt nhanh hơn."),
       ThamSo("ham", "Hàm mất mát", "chon", "L1 (sai số tuyệt đối)", lua_chon=("L1 (sai số tuyệt đối)", "Tweedie"),
              giai_thich="Đồ án chọn L1 trên tập kiểm định."))
for _m in ("rnn", "lstm"):
    THUAT_TOAN[_m] = ThuatToan(**{**THUAT_TOAN[_m].__dict__, "tham_so": _DL})


HIEU_CHINH = ("Không hiệu chỉnh", "Tự đặt (%)", "Tự động theo lệch của mốc trước")


def kiem_hieu_chinh(hc):
    """hc: dict(che_do, phan_tram). Hieu chinh lech (bias) nhan du bao voi 1 he so sau khi mo hinh chay xong:
    tu dat: (1 + phan_tram / 100); tu dong: tong thuc te / tong du bao cua MOC TRUOC (28 ngay ket thuc dung ngay moc: khong nhin truoc)."""
    hc = dict(hc or {})
    che_do = hc.get("che_do", HIEU_CHINH[0])
    if che_do not in HIEU_CHINH:
        raise ValueError(f"Hiệu chỉnh lệch: chọn một trong {list(HIEU_CHINH)}")
    pt_ = hc.get("phan_tram", 0.0)
    if isinstance(pt_, bool) or not isinstance(pt_, (int, float, np.integer, np.floating)) or not -50 <= pt_ <= 50:
        raise ValueError("Hiệu chỉnh lệch: phần trăm phải trong khoảng −50 – 50")
    return dict(che_do=che_do, phan_tram=float(pt_))


def he_so_lech(p_truoc, gioi_han=(0.5, 2.0)):
    """He so tu dong = tong thuc te / tong du bao tren cac ngay duoc cham cua moc truoc; chan trong gioi_han. Khong co diem cham -> 1."""
    g = p_truoc.dropna(subset=["y_that"])
    tong_db = g.du_bao.sum()
    if g.empty or tong_db <= 0:
        return 1.0
    return float(np.clip(g.y_that.sum() / tong_db, *gioi_han))


# ------------------------------------------------------------------ tham so
def dang_dung(tt, ts):
    """Tham so dang co hieu luc (bo cac tham so co hien_khi khong thoa)."""
    return [p for p in tt.tham_so if p.hien_khi is None or ts.get(p.hien_khi[0]) == p.hien_khi[1]]


def day_du(ma_tt, ts=None):
    """Dien gia tri mac dinh + kiem tra tung tham so. Sai -> ValueError (loi bang tieng Viet, nguoi dung doc duoc)."""
    if ma_tt not in THUAT_TOAN:
        raise ValueError(f"Không có thuật toán {ma_tt}")
    tt, ts = THUAT_TOAN[ma_tt], dict(ts or {})
    la = set(ts) - {p.khoa for p in tt.tham_so}
    if la:
        raise ValueError(f"{tt.ten} không có tham số {sorted(la)}")
    ra = {}
    for p in tt.tham_so:
        v = ts.get(p.khoa, p.mac_dinh)
        if p.kieu == "chon":
            if v not in p.lua_chon:
                raise ValueError(f"{p.nhan}: chọn một trong {list(p.lua_chon)}")
        elif p.kieu == "bat_tat":
            if not isinstance(v, (bool, np.bool_)):
                raise ValueError(f"{p.nhan}: phải là bật / tắt")
            v = bool(v)
        else:
            if isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, float, np.integer, np.floating)) or not np.isfinite(v):
                raise ValueError(f"{p.nhan}: phải là số")
            if p.kieu == "nguyen":
                if float(v) != int(v):
                    raise ValueError(f"{p.nhan}: phải là số nguyên")
                v = int(v)
            else:
                v = float(v)
            if not p.nho <= v <= p.lon:
                raise ValueError(f"{p.nhan}: phải trong khoảng {p.nho} – {p.lon}")
        ra[p.khoa] = v
    return ra


def gia_tri_do_an(ma_tt):
    return {p.khoa: p.gia_tri_do_an for p in THUAT_TOAN[ma_tt].tham_so}


def mo_ta_tham_so(ma_tt, ts):
    """Mo ta ngan, de ghi vao bang so sanh cac lan chay."""
    tt = THUAT_TOAN[ma_tt]
    ts = day_du(ma_tt, ts)
    so = lambda v: (f"{v:g}".replace(".", ",") if isinstance(v, float) else str(v))
    phan = []
    for p in dang_dung(tt, ts):
        v = ts[p.khoa]
        if p.kieu == "bat_tat":
            phan.append(f"{p.nhan.split(' (')[0].lower()}: {'bật' if v else 'tắt'}")
        elif p.kieu == "chon":
            phan.append(v.split(" (")[0])
        else:
            phan.append(f"{p.khoa} {so(v)}")
    return " · ".join(phan) or "không có tham số"


def uoc_thoi_gian(ma_tt, ts, so_ma, so_moc):
    """Uoc luong so giay (do tren may cua do an, RTX 3050, 19/11/2026, sau lan chay khoi dong). Chi de bao truoc cho nguoi dung."""
    ts = day_du(ma_tt, ts)
    so_ma, so_moc = max(int(so_ma), 1), max(int(so_moc), 1)
    if ma_tt == "naive_tuan":
        return 0.5 + 0.01 * so_ma * so_moc
    if ma_tt == "tb_truot":
        return 1 + 0.02 * so_ma * so_moc
    if ma_tt == "ets":
        return 1 + 0.4 * so_ma * so_moc
    if ma_tt == "arima":
        moi_ma = 8.0 if ts["che_do"].startswith("Tự chọn") else 0.3
        return 1 + moi_ma * ts["so_ngay_hoc"] / 365 * so_ma * so_moc
    if ma_tt == "prophet":
        return 3 + 1.2 * so_ma * so_moc
    if ma_tt == "hoi_quy":
        return 3 + 2.5 * so_moc
    if ma_tt == "lightgbm":
        mot = 0.6 + 4.7 * ts["n_estimators"] / 600 * (ts["num_leaves"] / 63) ** 0.5      # 1 mo hinh tam 1-7 / 8-14 / 15-28
        return 2 + (3 if ts["tach_tam"] else 1.6) * mot * so_moc                          # 1 mo hinh 1-28: nhieu dong hoc hon
    # hoc sau: do 1 mang x 10 luot x 40.000 mau, 64 no-ron: RNN 12 giay, LSTM 15 giay; luot cac moc sau = 4 (hoc tiep, nhu do an)
    moi_luot = (1.2 if ma_tt == "rnn" else 1.5) * ts["mau_moi_luot"] / 40000 * max(ts["an"] / 64, 0.5) * ts["lop"] / 2 * ts["cua_so"] / 56
    luot = ts["so_luot"] + 4 * (so_moc - 1)
    return 5 + ts["so_hat_giong"] * luot * moi_luot


# ------------------------------------------------------------------ du lieu
def doc_du_lieu(goc):
    """Doc bang dac trung + lich su kien cua nguon du lieu (thu muc chay du bao cua nguon, nhu chay_du_bao.cau_hinh)."""
    from chay_du_bao import cau_hinh
    from danh_gia import load
    from tuong_lai import doc_tham_chieu
    c = cau_hinh(goc)
    db = c["thu_muc"]
    df = load(str(db / "data" / "features" / "dac_trung.csv"))
    lich = doc_tham_chieu(str(db / "data" / "reference"))[0]
    return dict(df=df, lich=lich, moc=moc_thoi_gian(df.date.max()), thu_muc=db)


def doi_muc_tieu(df, muc_tieu):
    """Bang du lieu ma MO HINH hoc: muc tieu nam o y (gia tri tre), y_cau (chuoi hoc), y_cham (cham diem).
    Nhu cau va ton kho tinh tu nhu cau: giu nguyen (mo hinh hoc nhu cau). Cot khac (ton kho du bao thang, luong nhap): lay cot do,
    khong cham ngay kho nghi."""
    if muc_tieu not in MUC_TIEU:
        raise ValueError(f"Không có mục tiêu {muc_tieu}")
    if muc_tieu == "nhu_cau" or MUC_TIEU[muc_tieu].get("tu_nhu_cau"):
        return df
    x = df.copy()
    v = pd.to_numeric(x[MUC_TIEU[muc_tieu]["cot"]], errors="coerce").astype(float)
    x["y"], x["y_cau"] = v, v
    x["y_cham"] = v.where(x.la_ngay_nghi == 0)
    x.attrs = dict(df.attrs)
    return x


def chuoi_that(df, muc_tieu):
    """Bang co cot y_cham = so THAT cua dai luong dang du bao (de ve va cham). Ton kho tinh tu nhu cau: ton cuoi ngay, moi ngay."""
    if MUC_TIEU.get(muc_tieu, {}).get("tu_nhu_cau"):
        x = df.copy()
        x["y_cham"] = pd.to_numeric(x[MUC_TIEU[muc_tieu]["cot"]], errors="coerce").astype(float)
        x.attrs = dict(df.attrs)
        return x
    return doi_muc_tieu(df, muc_tieu)


def ton_du_kien(p, df):
    """p: du bao NHU CAU (date, ma_sku, moc, du_bao). Ton du kien tung ngay sau moc = max(0, ton hom truoc + nhap - du bao nhu cau),
    xuat phat tu ton cuoi ngay moc (so da biet). Nhap = luong nhap theo lich (gia dinh da biet: hang da dat, dang ve).
    Du bao nhu cau dung bang luong xuat that -> ra dung ton kho that (dang thuc ton kho). Tra ve p voi du_bao = ton du kien."""
    g = df[["date", "ma_sku", "qty_in", "ton_cuoi_ngay"]]
    goc = g.rename(columns={"date": "moc", "ton_cuoi_ngay": "ton_moc"})[["moc", "ma_sku", "ton_moc"]]
    x = (p.merge(g[["date", "ma_sku", "qty_in"]], on=["date", "ma_sku"], how="left")
         .merge(goc, on=["moc", "ma_sku"], how="left").sort_values(["moc", "ma_sku", "date"]).reset_index(drop=True))
    if x.ton_moc.isna().any():
        raise ValueError("Thiếu tồn kho ngày mốc")
    nhap, nc, ton0 = x.qty_in.fillna(0).to_numpy(float), x.du_bao.fillna(0).to_numpy(float), x.ton_moc.to_numpy(float)
    moi = (x.moc.values != np.roll(x.moc.values, 1)) | (x.ma_sku.values != np.roll(x.ma_sku.values, 1))
    moi[0] = True
    ra = np.empty(len(x))
    t = 0.0
    for i in range(len(x)):
        t = max(0.0, (ton0[i] if moi[i] else t) + nhap[i] - nc[i])
        ra[i] = t
    return x.assign(du_bao=ra).drop(columns=["qty_in", "ton_moc"])


def cac_moc(moc, tap):
    """Cac moc du bao cach nhau 28 ngay trong giai doan (nhu danh_gia.folds, nhung theo ngay cuoi cua CHINH nguon du lieu)."""
    if tap not in TAP:
        raise ValueError(f"Không có giai đoạn {tap}")
    dau, cuoi = (moc["VAL2_START"], moc["TRAIN_END"]) if tap == "validation2" else (moc["TRAIN_END"], moc["DATA_END"])
    ra, o = [], pd.Timestamp(dau)
    while o + pd.Timedelta(days=TAM) <= cuoi:
        ra.append(o)
        o += pd.Timedelta(days=TAM)
    return ra


# ------------------------------------------------------------------ chi so
def chi_so(p, thang_mase=None):
    """p: cot y_that (NaN = khong cham), du_bao. Bias_pct > 0: du bao THIEU (de het hang), cung quy uoc danh_gia.py.
    thang_mase: Series ma_sku -> MAE cua lap lai tuan tren lich su truoc moc (mau so MASE, nhu danh_gia.mase_scale); None = khong tinh."""
    g = p.dropna(subset=["y_that"])
    if g.empty:
        return dict(so_diem=0, WMAPE=np.nan, MAE=np.nan, RMSE=np.nan, MASE=np.nan, Bias_pct=np.nan)
    e = g.y_that - g.du_bao
    tong = g.y_that.sum()
    mase = np.nan
    if thang_mase is not None:
        r = (e.abs().groupby(g.ma_sku).mean() / thang_mase.reindex(e.abs().groupby(g.ma_sku).mean().index)).replace([np.inf, -np.inf], np.nan)
        mase = float(r.mean()) if r.notna().any() else np.nan
    return dict(so_diem=int(len(g)), WMAPE=float(e.abs().sum() / tong) if tong > 0 else np.nan, MAE=float(e.abs().mean()),
                RMSE=float(np.sqrt((e ** 2).mean())), MASE=mase, Bias_pct=float(e.sum() / tong) if tong > 0 else np.nan)


def thang_mase(that, moc0, so_ngay=365):
    """Mau so MASE tung ma: MAE trong mau cua lap lai tuan (y_t - y_t-7) tren so_ngay ngay truoc moc dau. that: date, ma_sku, y_that."""
    h = that[(that.date <= moc0) & (that.date > moc0 - pd.Timedelta(days=so_ngay))].sort_values(["ma_sku", "date"])
    sai = (h.y_that - h.groupby("ma_sku").y_that.shift(7)).abs()
    return sai.groupby(h.ma_sku).mean()


def theo_tam(p):
    """WMAPE theo so ngay du bao truoc (1 = ngay ngay sau moc)."""
    g = p.dropna(subset=["y_that"])
    t = g.assign(sai=(g.y_that - g.du_bao).abs()).groupby("ngay_thu")[["sai", "y_that"]].sum()
    return (t.sai / t.y_that.where(t.y_that > 0)).rename("WMAPE").reset_index()


def theo_ma(p):
    g = p.dropna(subset=["y_that"])
    t = g.assign(sai=(g.y_that - g.du_bao).abs(), lech=g.y_that - g.du_bao).groupby("ma_sku")[["sai", "lech", "y_that"]].sum()
    return pd.DataFrame({"WMAPE": t.sai / t.y_that.where(t.y_that > 0), "Bias_pct": t.lech / t.y_that.where(t.y_that > 0),
                         "tong_that": t.y_that}).reset_index()


# ------------------------------------------------------------------ cac ham du bao (hist, fut) -> date, ma_sku, du_bao
def _chuoi(hist, so_ngay):
    """Chuoi hoc cho statsforecast, nhu mo_hinh_baseline._series: so_ngay cuoi, ngay trong (het hang / nghi) noi suy tu ngay ben canh."""
    o = hist.date.max()
    h = hist[hist.date > o - pd.Timedelta(days=so_ngay)][["ma_sku", "date", "y_cau"]].sort_values(["ma_sku", "date"])
    h = h.assign(y=h.groupby("ma_sku").y_cau.transform(lambda s: s.interpolate(limit_direction="both")).fillna(0))
    return h.rename(columns={"ma_sku": "unique_id", "date": "ds"})[["unique_id", "ds", "y"]]


def _mo_ta_sf(mh):
    try:
        if "arma" in mh.model_:
            from statsforecast.arima import arima_string
            return arima_string(mh.model_).replace(" with non-zero mean", ", có hằng số").replace(" with zero mean", "").strip()
        return mh.model_.get("method")
    except Exception:
        return None


def _ham_statsforecast(tao, so_ngay, them):
    from statsforecast import StatsForecast
    from statsforecast.models import SeasonalNaive

    def fn(hist, fut):
        sf = StatsForecast(models=[tao()], freq="D", n_jobs=1, fallback_model=SeasonalNaive(season_length=7))
        chuoi = _chuoi(hist, so_ngay)
        sf.fit(df=chuoi)
        them["thong_tin_hoc"] = dict(so_mo_hinh=int(chuoi.unique_id.nunique()), so_dong_hoc=int(len(chuoi)), mo_hinh_con="mỗi mã một mô hình")
        fc = sf.predict(h=TAM)
        cot = [c for c in fc.columns if c not in ("unique_id", "ds")][0]
        for i, u in enumerate(sf.uids):
            m = _mo_ta_sf(sf.fitted_[i, 0])
            if m:
                them.setdefault("mo_hinh_tung_ma", {})[u] = m
        fc = fc.rename(columns={"unique_id": "ma_sku", "ds": "date", cot: "du_bao"})
        return fut[["date", "ma_sku"]].merge(fc[["ma_sku", "date", "du_bao"]], on=["ma_sku", "date"], how="left").fillna({"du_bao": 0})
    return fn


def tao_ham(ma_tt, ts, df, lich, them, bao=None):
    """Ham (hist, fut) -> du bao cho backtest; them: dict ghi them thong tin (mo hinh tung ma, do quan trong, loss)."""
    ts = day_du(ma_tt, ts)
    if ma_tt == "naive_tuan":
        from danh_gia import seasonal_naive
        return seasonal_naive
    if ma_tt in ("tb_truot", "ets", "arima"):
        from statsforecast.models import ARIMA, AutoARIMA, AutoETS, WindowAverage
        if ma_tt == "tb_truot":
            return _ham_statsforecast(lambda: WindowAverage(window_size=ts["cua_so"]), max(ts["cua_so"] + 7, 60), them)
        if ma_tt == "ets":
            dang = ts["dang"].split("(")[1][:3]
            if ts["chu_ky"] <= 1:
                dang = dang[:2] + "N"                                    # chu ky 1 = khong co mua vu
            mua = ts["chu_ky"] if dang[2] != "N" else 1
            return _ham_statsforecast(lambda: AutoETS(season_length=mua, model=dang), ts["so_ngay_hoc"], them)
        if ts["che_do"].startswith("Tự chọn"):
            return _ham_statsforecast(lambda: AutoARIMA(season_length=ts["chu_ky"]), ts["so_ngay_hoc"], them)
        mua = ts["chu_ky"] if ts["chu_ky"] > 1 else 1
        return _ham_statsforecast(lambda: ARIMA(order=(ts["p"], ts["d"], ts["q"]), season_length=mua,
                                                seasonal_order=(ts["P"], ts["D"], ts["Q"]) if mua > 1 else (0, 0, 0)), ts["so_ngay_hoc"], them)
    if ma_tt == "prophet":
        return _ham_prophet(ts, lich, them)
    if ma_tt == "lightgbm":
        return _ham_lightgbm(ts, df, lich, them)
    if ma_tt == "hoi_quy":
        return _ham_hoi_quy(ts, df, them)
    raise ValueError("Học sâu chạy qua chay(), không qua tao_ham()")


def _ham_prophet(ts, lich, them):
    import mo_hinh_prophet as P
    from chay_du_bao import du_bao_prophet
    hol = P.holidays_table(lich=lich) if ts["ngay_le"] else None
    mode = "multiplicative" if ts["che_do"].startswith("Nhân") else "additive"

    def fn(hist, fut):
        ra, so_mh, so_dong = [], 0, 0
        for i, (ma, h) in enumerate(hist.groupby("ma_sku")):
            tr = h.assign(y=h.y_cham)[["date", "y", "khuyen_mai"]].rename(columns={"date": "ds"}).reset_index(drop=True)
            if not ts["khuyen_mai"]:
                tr["khuyen_mai"] = 0
            m = P.hoc_prophet(tr, hol, mode, changepoint_prior_scale=ts["changepoint_prior_scale"],
                              seasonality_prior_scale=ts["seasonality_prior_scale"], uncertainty_samples=0)
            fm = fut[fut.ma_sku == ma]
            if not ts["khuyen_mai"]:
                fm = fm.assign(khuyen_mai=0)
            d, _ = du_bao_prophet(m, fm)
            ra.append(d.assign(ma_sku=ma))
            if m is not None:
                so_mh, so_dong = so_mh + 1, so_dong + int(tr.y.notna().sum())
                if i == 0:                                                       # ma dau: tach thanh phan 365 ngay truoc moc + 28 ngay sau
                    them["thanh_phan"] = dict(ma=ma, bang=thanh_phan_prophet_ve(m, tr, fm))
        them["thong_tin_hoc"] = dict(so_mo_hinh=so_mh, so_dong_hoc=so_dong, mo_hinh_con="mỗi mã một mô hình")
        return pd.concat(ra, ignore_index=True)
    return fn


THANH_PHAN_PROPHET = {"trend": "Xu hướng", "weekly": "Mùa trong tuần", "yearly": "Mùa trong năm", "holidays": "Ngày lễ, sale",
                      "extra_regressors_additive": "Khuyến mãi", "extra_regressors_multiplicative": "Khuyến mãi"}


def thanh_phan_prophet_ve(m, tr, fm):
    """Bang dai (date, thanh_phan, gia_tri) cac thanh phan Prophet DA HOC cua 1 ma: 365 ngay cuoi truoc moc + cac ngay du bao.
    Chi goi m.predict (khong hoc lai). Cot thanh phan khong co (VD khong dung ngay le) thi bo."""
    ds = pd.concat([tr[["ds", "khuyen_mai"]].tail(365), fm[["date", "khuyen_mai"]].rename(columns={"date": "ds"})], ignore_index=True)
    fc = m.predict(ds)
    cot = [c for c in THANH_PHAN_PROPHET if c in fc.columns and fc[c].abs().sum() > 0]
    ra = fc[["ds"] + cot].melt(id_vars="ds", var_name="thanh_phan", value_name="gia_tri").rename(columns={"ds": "date"})
    ra["thanh_phan"] = ra.thanh_phan.map(THANH_PHAN_PROPHET)
    return ra.drop_duplicates(["date", "thanh_phan"]).reset_index(drop=True)


MAU_DUONG_HOC = 5000                       # so dong du lieu hoc lay mau de ve duong hoc LightGBM (du on dinh, ve nhanh)


def moc_so_cay(n, so_diem=25):
    """Cac so cay (1..n) dung de ve duong hoc: tang deu, luon co 1 va n."""
    return sorted({int(round(v)) for v in np.linspace(1, n, min(n, so_diem))} | {1, n})


def sai_so_theo_so_cay(booster, X, y, ks):
    """Du bao cua mo hinh LightGBM DA HOC khi chi dung k cay dau (k trong ks): [(k, tong |y - du bao|, tong y)].
    Chi doc mo hinh, khong hoc lai. k = so cay da hoc -> dung bang du bao that cua mo hinh."""
    y = np.asarray(y, float)
    if len(y) == 0:
        return []
    return [(k, float(np.abs(y - booster.predict(X, num_iteration=k)).sum()), float(y.sum())) for k in ks]


def _ham_lightgbm(ts, df, lich, them):
    import nang_cap_du_bao as N
    from giai_thich import nhom_cua
    cats = {c: sorted(df[c].dropna().unique()) for c in N.CAT}
    sk = [c for c in df.attrs["known_ahead"] if c.startswith("sk_")]
    cal = N.lich_su_kien(df.date.unique(), ev=lich)
    params = {k: ts[k] for k in ("num_leaves", "learning_rate", "n_estimators", "min_child_samples", "colsample_bytree", "tweedie_variance_power")}
    goc = N.make_model(dict(A=ts["tach_tam"], B=ts["am_lich"], params=params, ghi_mau=MAU_DUONG_HOC), cats, sk, cal)
    y_that = df.set_index(["date", "ma_sku"]).y_cham

    def nhom(f):
        try:
            return nhom_cua(f)
        except ValueError:
            return "Khác"

    def fn(hist, fut):
        p = goc(hist, fut)
        qt, dh = them.setdefault("quan_trong", {}), them.setdefault("duong_hoc", {})
        qc = them.setdefault("quan_trong_cot", {})
        t_do = time.time()
        for x in goc.da_hoc["mo_hinh"]:
            b = x["m"].booster_
            for f, v in zip(x["feats"], b.feature_importance("gain")):
                qt[nhom(f)] = qt.get(nhom(f), 0.0) + float(v)
                qc[f] = qc.get(f, 0.0) + float(v)
            ks = moc_so_cay(b.current_iteration())
            k_te = x["khoa_te"]
            yt = y_that.reindex(pd.MultiIndex.from_frame(k_te[["date", "ma_sku"]])).to_numpy(float)
            co = ~np.isnan(yt) & (k_te.la_ngay_nghi.to_numpy() == 0)       # 28 ngay can doan: chi ngay co nhu cau tin duoc
            for (k, s_h, y_h), (_, s_d, y_d) in zip(sai_so_theo_so_cay(b, x["X_mau"], x["y_mau"], ks),
                                                    sai_so_theo_so_cay(b, x["X_te"][co], yt[co], ks) or [(k, 0.0, 0.0) for k in ks]):
                a = dh.setdefault(k, [0.0, 0.0, 0.0, 0.0])
                a[0] += s_h; a[1] += y_h; a[2] += s_d; a[3] += y_d
        them.setdefault("giay_do", []).append(time.time() - t_do)         # thoi gian ve duong hoc: tru ra khi bao thoi gian hoc
        them["thong_tin_hoc"] = dict(so_dac_trung=len(goc.da_hoc["mo_hinh"][0]["feats"]),
                                     so_dong_hoc=int(sum(x["so_dong_hoc"] for x in goc.da_hoc["mo_hinh"])),
                                     so_mo_hinh=len(goc.da_hoc["mo_hinh"]),
                                     mo_hinh_con=", ".join(f"tầm {x['lo']}–{x['hi']}" for x in goc.da_hoc["mo_hinh"]))
        them["nhom_cot"] = {f: nhom(f) for f in qc}
        return p
    return fn


TEN_YEU_TO = {"cuoi_tuan": "Cuối tuần", "dau_thang": "Đầu tháng", "cuoi_thang": "Cuối tháng", "trong_tuan_tet": "Trong tuần Tết",
              "ngay_sale": "Ngày sale sàn TMĐT", "cua_so_sale": "Quanh ngày sale", "khuyen_mai": "Khuyến mãi", "den_tet": "Số ngày đến Tết",
              "sau_tet": "Số ngày sau Tết", "lag_28": "Bán 28 ngày trước", "lag_35": "Bán 35 ngày trước", "lag_42": "Bán 42 ngày trước",
              "lag_49": "Bán 49 ngày trước", "lag_364": "Bán cùng ngày năm trước", "tb7_tre28": "TB 7 ngày (lùi 28)",
              "tb28_tre28": "TB 28 ngày (lùi 28)", "dlc28_tre28": "Độ lệch chuẩn 28 ngày (lùi 28)"}
_THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]


def _ham_hoi_quy(ts, df, them):
    """Hoi quy tuyen tinh Ridge, 1 phuong trinh cho moi ma. Dac trung: thu (7 cot), thang (12 cot), co lich biet truoc, so ngay den / sau Tet,
    gia tri tre >= 28 ngay (tinh lai tai moi moc tu lich su, nhu mo_hinh_lightgbm.add_lags: khong nhin truoc). Muc tieu chia cho TB cua ma."""
    from sklearn.linear_model import Ridge
    from mo_hinh_lightgbm import LAG_FEATS, add_lags
    co = ["cuoi_tuan", "dau_thang", "cuoi_thang", "trong_tuan_tet", "ngay_sale", "cua_so_sale", "khuyen_mai"]
    sk = [c for c in df.attrs["known_ahead"] if c.startswith("sk_")] if ts["su_kien"] else []
    tre = LAG_FEATS if ts["dung_tre"] else []

    def ma_tran(f, tl):
        X = {f"thu_{i}": (f.date.dt.weekday == i).astype(float).values for i in range(7)}
        X.update({f"thang_{i}": (f.date.dt.month == i).astype(float).values for i in range(1, 13)})
        for c in co + sk:
            X[c] = pd.to_numeric(f[c], errors="coerce").fillna(0).astype(float).values
        X["den_tet"] = np.clip(pd.to_numeric(f.so_ngay_den_tet, errors="coerce").fillna(60), 0, 60).values / 60
        X["sau_tet"] = np.clip(pd.to_numeric(f.so_ngay_sau_tet, errors="coerce").fillna(14), 0, 14).values / 14
        chia = f.ma_sku.map(tl).values
        for c in tre:
            v = f[c].astype(float)
            if c == "lag_364":
                v = v.fillna(f["tb28_tre28"])                                    # nam dau chua co cung ky: lay TB 28 ngay
            X[c] = (v / chia).fillna(0).values
        return pd.DataFrame(X)

    def fn(hist, fut):
        h = hist.drop(columns=[c for c in hist.columns if c.startswith(("lag_", "tb7_tre", "tb28_tre", "dlc28_tre"))])
        tl = h[h.y_cham.notna()].groupby("ma_sku").y_cham.mean().clip(lower=0.1)
        if not ts["chuan_hoa"]:
            tl = tl * 0 + 1.0
        lags = add_lags(hist, fut)
        tr = h.merge(lags, on=["ma_sku", "date"])
        tr = tr[tr.y_cham.notna() & tr.ma_sku.isin(tl.index) & (tr.lag_28.notna() if tre else True)]
        te = fut.merge(lags, on=["ma_sku", "date"], how="left")
        Xtr, Xte = ma_tran(tr, tl), ma_tran(te, tl)
        ytr = tr.y_cham.values / tr.ma_sku.map(tl).values
        khoa = {"Mỗi nhóm hàng một phương trình": "nhom_hang", "Mỗi mã một phương trình": "ma_sku"}.get(ts["pham_vi"])
        g_tr = tr[khoa].values if khoa else np.zeros(len(tr), dtype=int)
        g_te = te.ma_sku.map(tr.groupby("ma_sku")[khoa].first()).values if khoa else np.zeros(len(te), dtype=int)   # nhom lay tu lich su
        y = np.zeros(len(te))
        mh = {}
        for g in pd.unique(g_te):
            o_te, o_tr = g_te == g, g_tr == g
            if o_tr.sum() < 30:                                                  # qua it du lieu hoc: du bao 0 (nhu Prophet)
                continue
            mh[g] = Ridge(alpha=max(ts["alpha"], 1e-8)).fit(Xtr[o_tr], ytr[o_tr])
            y[o_te] = mh[g].predict(Xte[o_te])
        y = y * te.ma_sku.map(tl).fillna(0).values
        ra = te[["date", "ma_sku", "la_ngay_nghi"]].copy()
        ra["du_bao"] = np.where(ra.la_ngay_nghi == 1, 0, np.clip(y, 0, None))
        ten = lambda c: (_THU[int(c[4:])] if c.startswith("thu_") else f"Tháng {c[6:]}" if c.startswith("thang_")
                         else ("Lễ: " + c[3:].replace("_", " ")) if c.startswith("sk_") else TEN_YEU_TO.get(c, c))
        them["thong_tin_hoc"] = dict(so_dac_trung=int(Xtr.shape[1]), so_dong_hoc=int(len(tr)), so_mo_hinh=len(mh),
                                     mo_hinh_con=ts["pham_vi"].lower())
        if mh:                                                                   # he so de giai thich: phuong trinh cua ma / nhom dau tien
            g0 = g_te[0] if g_te[0] in mh else next(iter(mh))
            them["he_so"] = {ten(c): float(v) for c, v in zip(Xtr.columns, mh[g0].coef_)}
            them["he_so_chan"] = float(mh[g0].intercept_)
            them["he_so_cua"] = None if not khoa else str(g0)
        return ra[["date", "ma_sku", "du_bao"]]
    return fn


def wmape_mang(du_bao, y_that, nghi):
    """WMAPE cua du bao mang (ma x 28 ngay) tren cac o co nhu cau tin duoc (y_that khong NaN, kho khong nghi). Khong co o nao -> NaN."""
    y = np.asarray(y_that, float)
    co = ~np.isnan(y) & ~np.asarray(nghi, bool)
    tong = y[co].sum()
    return float(np.abs(y[co] - np.asarray(du_bao, float)[co]).sum() / tong) if co.any() and tong > 0 else np.nan


def _chay_hoc_sau(ma_tt, ts, df, lich, moc_list, bao_luot, d_san=None, theo_doi=None):
    """RNN / LSTM bang dung ma do an (mo_hinh_dl), doi tam cac hang so cau hinh trong luc chay (co khoa, tra lai sau).
    theo_doi: dict nhan them (tuy chon): 'wmape' [(moc, mang, luot, WMAPE 28 ngay can doan)] do sau moi luot (chi quan sat),
    'mang' (so tham so, thiet bi), 'giay_moc'."""
    import mo_hinh_dl as M
    from danh_gia import du_bao_mot_moc
    ts = day_du(ma_tt, ts)
    ten = ("CUA_SO", "AN", "LOP", "DROPOUT", "LUOT_DAU", "LR_DAU", "HAT_GIONG", "MAU_MOI_LUOT")
    with _KHOA_DL:
        cu = {k: getattr(M, k) for k in ten}
        try:
            M.CUA_SO, M.AN, M.LOP = ts["cua_so"], ts["an"], ts["lop"]
            M.DROPOUT = cu["DROPOUT"] if ts["lop"] > 1 else 0.0               # 1 lop: dropout giua cac lop khong co nghia
            M.LUOT_DAU, M.LR_DAU = ts["so_luot"], ts["toc_do_hoc"]
            M.HAT_GIONG = list(HAT_GIONG_DL[:ts["so_hat_giong"]])
            M.MAU_MOI_LUOT = ts["mau_moi_luot"]
            d = d_san if d_san is not None else M.DuLieu(df, ev=lich)
            known = df.attrs["known_ahead"]
            ham = "tweedie" if ts["ham"].startswith("Tweedie") else "l1"
            k_moc = [0]
            sau_luot = None
            if theo_doi is not None:
                def sau_luot(k, luot, mh, m):
                    if "mang" not in theo_doi:
                        theo_doi["mang"] = dict(so_tham_so=int(sum(x.numel() for x in mh.parameters())),
                                                thiet_bi=(f"GPU {M.torch.cuda.get_device_name(0)}" if M.TB == "cuda" else "CPU"))
                    o, t_do = m["o"], time.time()
                    f = M.du_doan(mh, d, m)                                      # chi doan, khong hoc: do sai so 28 ngay sau moc
                    n = min(TAM, d.y.shape[1] - o - 1)
                    theo_doi.setdefault("wmape", []).append(dict(moc=k_moc[0] + 1, mang=k + 1, luot=luot,
                                                                wmape=wmape_mang(f[:, :n], d.y[:, o + 1:o + 1 + n],
                                                                                 d.nghi[:, o + 1:o + 1 + n].cpu().numpy())))
                    theo_doi.setdefault("giay_do", []).append(time.time() - t_do)
            fn = M.make_model(d, ma_tt, ham, ten=ma_tt, bao=lambda k, luot, loss: bao_luot(k_moc[0], k, luot, loss), sau_luot=sau_luot)
            ra = []
            for i, o in enumerate(moc_list):
                k_moc[0] = i
                hist = df[df.date <= o]
                fut = df[(df.date > o) & (df.date <= o + pd.Timedelta(days=TAM))][known].copy()
                t0 = time.time()
                ra.append(du_bao_mot_moc(fn, hist, fut, o))
                if theo_doi is not None:
                    theo_doi.setdefault("giay_moc", []).append(time.time() - t0)
            if theo_doi is not None:
                theo_doi["thong_tin_hoc"] = dict(so_dac_trung=int(d.co_dinh.shape[2] + 6), so_mo_hinh=len(M.HAT_GIONG),
                                                 so_dong_hoc=int(M.MAU_MOI_LUOT // M.BATCH * M.BATCH), mo_hinh_con="một mạng chung cho mọi mã",
                                                 don_vi_dong="mẫu mỗi lượt")
            return pd.concat(ra, ignore_index=True)
        finally:
            for k, v in cu.items():
                setattr(M, k, v)


# ------------------------------------------------------------------ thuc thi
def chay(du_lieu, muc_tieu, ma_tt, ts, moc_list, tam, ma_cham, bao=None, dl_san=None, hieu_chinh=None):
    """Chay 1 thuat toan voi tham so ts tai cac moc, cham tren ma_cham, tam ngay dau.
    bao(buoc, chu): bao tien do (tuy chon). dl_san: DuLieu cua mo_hinh_dl da dung san cho muc tieu nay (tranh dung lai).
    Tra ve dict: du_bao (date, ma_sku, moc, ngay_thu, du_bao, y_that), chi_so, chi_so_moc (lap lai tuan gan nhat, cung pham vi),
    theo_tam, theo_ma, them (mo hinh tung ma / do quan trong / loss / he so hieu chinh), giay.
    hieu_chinh: dict(che_do, phan_tram), xem kiem_hieu_chinh(). Tu dong: chay them 1 moc truoc moc dau (28 ngay truoc) de do lech."""
    from danh_gia import du_bao_mot_moc, seasonal_naive
    bao = bao or (lambda *a: None)
    if tam not in TAM_CHON:
        raise ValueError(f"Tầm dự báo phải là {TAM_CHON}")
    moc_list = [pd.Timestamp(o) for o in moc_list]
    if not moc_list:
        raise ValueError("Chưa chọn mốc dự báo")
    ts = day_du(ma_tt, ts)
    hc = kiem_hieu_chinh(hieu_chinh)
    tt = THUAT_TOAN[ma_tt]
    tu_nc = bool(MUC_TIEU.get(muc_tieu, {}).get("tu_nhu_cau"))
    df = doi_muc_tieu(du_lieu["df"], muc_tieu)                          # ton kho tinh tu nhu cau: mo hinh hoc nhu cau
    ma_cham = sorted(set(ma_cham))
    thieu = set(ma_cham) - set(df.ma_sku)
    if not ma_cham or thieu:
        raise ValueError(f"Mã không có trong dữ liệu: {sorted(thieu)[:5]}" if thieu else "Chưa chọn mã để chấm")
    if moc_list[-1] + pd.Timedelta(days=tam) > df.date.max() or moc_list[0] < df.date.min() + pd.Timedelta(days=60):
        raise ValueError("Mốc nằm ngoài dữ liệu")
    known = df.attrs["known_ahead"]
    t0 = time.time()
    them = {}
    moc_cham = moc_list
    if hc["che_do"] == HIEU_CHINH[2]:                                    # them moc truoc moc dau: lech cua no hieu chinh moc dau
        moc_list = sorted({moc_list[0] - pd.Timedelta(days=TAM), *moc_list})
        if moc_list[0] < df.date.min() + pd.Timedelta(days=60):
            raise ValueError("Mốc đầu quá gần đầu dữ liệu: không đủ một mốc trước để đo lệch")
    if tt.hoc == "tung_ma":
        df_chay = df[df.ma_sku.isin(ma_cham)]
        df_chay.attrs = dict(df.attrs)
    else:
        df_chay = df                                                     # mo hinh chung: hoc tren moi ma nhu do an
    bao(1, f"Dữ liệu: {df_chay.ma_sku.nunique()} mã được đưa vào học, chấm trên {len(ma_cham)} mã, {len(moc_list)} mốc.")
    if tt.nhom == "Học sâu":
        them["loss"] = []
        p = _chay_hoc_sau(ma_tt, ts, df_chay, du_lieu["lich"], moc_list,
                          lambda i, k, luot, l: (them["loss"].append(dict(moc=i + 1, mang=k + 1, luot=luot, loss=float(l))),
                                                 bao(2, f"Mốc {i + 1}/{len(moc_list)} · mạng {k + 1} · lượt {luot}: mất mát {l:.4f}")),
                          d_san=dl_san, theo_doi=them)
    else:
        fn = tao_ham(ma_tt, ts, df_chay, du_lieu["lich"], them)
        ra = []
        for i, o in enumerate(moc_list):
            bao(2, f"Mốc {i + 1}/{len(moc_list)} ({o:%d/%m/%Y}): học trên dữ liệu đến ngày mốc, dự báo {TAM} ngày sau.")
            hist = df_chay[df_chay.date <= o]
            fut = df_chay[(df_chay.date > o) & (df_chay.date <= o + pd.Timedelta(days=TAM))][known].copy()
            t_moc = time.time()
            ra.append(du_bao_mot_moc(fn, hist, fut, o))
            them.setdefault("giay_moc", []).append(time.time() - t_moc)
        p = pd.concat(ra, ignore_index=True)
    giay = time.time() - t0
    lich_su = df_chay[df_chay.date <= moc_list[-1]]
    them["du_lieu_hoc"] = dict(so_ma=int(lich_su.ma_sku.nunique()), tu=lich_su.date.min(), den=moc_list[-1],
                               so_dong_tin_duoc=int(lich_su.y_cham.notna().sum()))
    p_goc = p.copy()
    if hc["che_do"] != HIEU_CHINH[0]:
        y_cham = df[["date", "ma_sku", "y_cham"]].rename(columns={"y_cham": "y_that"})
        hs = {}
        for o in moc_cham:
            if hc["che_do"] == HIEU_CHINH[1]:
                hs[o] = 1 + hc["phan_tram"] / 100
            else:                                                        # moc truoc: 28 ngay ket thuc dung ngay o -> chi so lieu da co
                truoc = p_goc[(p_goc.moc == o - pd.Timedelta(days=TAM)) & p_goc.ma_sku.isin(ma_cham)].merge(y_cham, on=["date", "ma_sku"], how="left")
                hs[o] = he_so_lech(truoc)
        p = p[p.moc.isin(moc_cham)].copy()
        p["du_bao"] = p.du_bao * p.moc.map(hs).values
        them["hieu_chinh"] = [dict(moc=o, he_so=v) for o, v in hs.items()]
        bao(3, "Hiệu chỉnh lệch: " + "; ".join(f"mốc {o:%d/%m/%Y} × {v:.3f}".replace(".", ",") for o, v in hs.items()) + ".")
        moc_list = moc_cham
    bao(3, f"Chấm trên {tam} ngày đầu sau mỗi mốc, so với số thật.")
    moc_p = []                                                           # moc so sanh: lap lai tuan gan nhat, cung pham vi
    d_cham = df[df.ma_sku.isin(ma_cham)]
    d_cham.attrs = dict(df.attrs)
    for o in moc_list:
        moc_p.append(du_bao_mot_moc(seasonal_naive, d_cham[d_cham.date <= o],
                                    d_cham[(d_cham.date > o) & (d_cham.date <= o + pd.Timedelta(days=TAM))][known].copy(), o))
    pm = pd.concat(moc_p, ignore_index=True)
    if tu_nc:                                                            # sai so nhu cau (de doi chieu), roi doi sang ton kho du kien
        nc = p[p.ma_sku.isin(ma_cham) & (p.ngay_thu <= tam)].merge(df[["date", "ma_sku", "y_cham"]], on=["date", "ma_sku"], how="left")
        them["chi_so_nhu_cau"] = chi_so(nc.rename(columns={"y_cham": "y_that"}))
        p, pm, p_goc = ton_du_kien(p, du_lieu["df"]), ton_du_kien(pm, du_lieu["df"]), ton_du_kien(p_goc, du_lieu["df"])
    that = chuoi_that(du_lieu["df"] if tu_nc else df, muc_tieu)[["date", "ma_sku", "y_cham", "la_ngay_nghi"]].rename(columns={"y_cham": "y_that"})

    def gon(x):
        x = x[(x.ma_sku.isin(ma_cham)) & (x.ngay_thu <= tam)].merge(that, on=["date", "ma_sku"], how="left")
        if muc_tieu == "nhu_cau":
            x.loc[x.la_ngay_nghi == 1, "du_bao"] = 0.0                   # kho nghi khong xuat (khong anh huong diem: ngay nghi khong cham)
        elif not tu_nc:
            x.loc[x.la_ngay_nghi == 1, "du_bao"] = np.nan                # du bao thang ton kho / luong nhap: ngay nghi khong cham
        return x.drop(columns="la_ngay_nghi").sort_values(["moc", "ma_sku", "date"]).reset_index(drop=True)

    p, pm = gon(p), gon(pm)
    tm = thang_mase(that, moc_list[0])
    chua_hc = chi_so(gon(p_goc[p_goc.moc.isin(moc_cham)]), tm) if hc["che_do"] != HIEU_CHINH[0] else None
    return dict(du_bao=p, du_bao_moc=pm, chi_so=chi_so(p, tm), chi_so_moc=chi_so(pm, tm), chi_so_chua_hieu_chinh=chua_hc, hieu_chinh=hc, theo_tam=theo_tam(p), theo_tam_moc=theo_tam(pm),
                theo_ma=theo_ma(p), them=them, giay=giay, ts=ts)
