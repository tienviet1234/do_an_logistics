"""Chu giai co so du lieu cho nguoi doc do an (thay co hoi dong): moi bang "mot dong la gi", y nghia tung cot bang loi thuong,
va vi du theo dau MOT ma hang qua cac bang (so doc tu CSDL moi lan dung, khong go tay).
Dung o: src/bao_cao_word/tao_do_an.py ({{BANG_CHU_GIAI_CSDL}}, {{BANG_VI_DU_CSDL}}, cot "Y nghia" cua Phu luc 1).
Them / doi cot trong database/schema.sql thi phai them chu giai o day: test tests/test_chu_giai_csdl.py bao cot thieu."""
import os
import sqlite3
import sys

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(GOC, "src"))
from ve_so_do import cot_erd, doc_schema  # noqa: E402

DB = os.path.join(GOC, "data", "kho_hang.db")

MOT_DONG = {   # bang -> mot dong cua bang la gi (khoa chinh noi bang loi thuong)
    "dm_nha_cung_cap": "một nhà cung cấp",
    "dm_sku": "một mã hàng (thông tin cố định: tên, giá, thời gian chờ hàng…)",
    "phan_loai_sku": "một mã hàng: nhóm ABC, XYZ tính trên tập huấn luyện",
    "lich_su_kien": "một dịp lễ, sự kiện (Tết, 20/10, bão…) và khoảng ngày bị ảnh hưởng",
    "lich_ngay_nghi": "một ngày kho nghỉ",
    "lich_khuyen_mai": "một đợt khuyến mãi của một mã hàng",
    "su_kien_dot_bien": "một sự kiện đột biến không biết trước (bão, đơn B2B lớn…)",
    "giao_dich_tho": "một dòng của tệp xuất từ phần mềm kho, giữ nguyên lỗi (có thể trùng, thiếu, sai)",
    "giao_dich_sach": "một mã hàng trong một ngày, sau khi làm sạch",
    "nhat_ky_sua_loi": "một dòng đã sửa khi làm sạch (một mã, một ngày)",
    "nhu_cau_that": "nhu cầu thật của một mã trong một ngày (đáp án, chỉ để chấm tồn kho)",
    "mo_hinh": "một mô hình dự báo",
    "ket_qua_mo_hinh": "sai số của một mô hình trên một tập (validation, validation2, test)",
    "du_bao": "một con số dự báo: mô hình × tập × ngày lập (mốc) × ngày được dự báo × mã hàng",
    "nhat_ky_chay": "một bước nạp dữ liệu (một bảng) trong một lần chạy",
    "chinh_sach": "một chính sách đặt hàng (hiện trạng, công thức + dự báo mốc, + dự báo AI…)",
    "tham_so_ton_kho": "tham số tồn kho của một mã, ở một chính sách, một mức phục vụ",
    "ket_qua_ton_kho": "kết quả 12 tháng kiểm tra của một mã, ở một chính sách, một mức phục vụ",
    "mo_phong_ngay": "một ngày vận hành kho của một mã, ở một chính sách (mức phục vụ 95%)",
    "kich_ban_do_nhay": "một kịch bản thử (hàng về trễ, chi phí tăng…)",
    "ket_qua_do_nhay": "kết quả của một mã, ở một kịch bản và một chính sách",
}

Y_NGHIA = {    # cot -> y nghia (dung chung moi bang); "bang.cot" -> y nghia rieng cua bang do
    # khoa, ma
    "ma_sku": "mã hàng", "ma_ncc": "mã nhà cung cấp", "ma_mo_hinh": "mã mô hình dự báo", "ma_chinh_sach": "mã chính sách đặt hàng",
    "ma_kich_ban": "mã kịch bản thử", "id": "số thứ tự tự tăng", "ngay": "ngày (năm-tháng-ngày)",
    "tu_ngay": "ngày bắt đầu", "den_ngay": "ngày kết thúc", "mo_ta": "mô tả bằng lời", "ghi_chu": "ghi chú",
    # danh muc ma hang
    "ten_sku": "tên hàng", "nhom_hang": "nhóm hàng (thực phẩm khô, đồ uống…)", "don_vi": "đơn vị tính (thùng, chai…)",
    "gia_von": "giá vốn (đồng / đơn vị)", "gia_ban": "giá bán (đồng / đơn vị)",
    "lead_time_tb": "thời gian chờ hàng trung bình: từ lúc đặt đến lúc hàng về (ngày)",
    "lead_time_std": "độ dao động của thời gian chờ hàng (độ lệch chuẩn, ngày)",
    "chi_phi_dat_hang": "chi phí cho một lần đặt hàng (đồng)",
    "ty_le_chi_phi_luu_kho": "chi phí giữ hàng trong kho một năm, tính theo phần của giá vốn (0,2 = 20%)",
    "moq": "lượng đặt tối thiểu mỗi lần (đơn vị)", "ton_kho_ban_dau": "tồn kho ngày đầu tiên của dữ liệu (đơn vị)",
    "loai_mua_vu": "kiểu mùa vụ của mã (quanh năm, theo Tết…)",
    "phan_loai_abc": "nhóm ABC theo giá trị xuất 36 tháng (chỉ tham khảo, mô hình dùng bản tính trên tập huấn luyện)",
    "phan_loai_xyz": "nhóm XYZ theo độ đều của lượng bán 36 tháng (chỉ tham khảo)",
    "cv_theo_thang": "hệ số biến thiên lượng xuất theo tháng (càng lớn càng thất thường)",
    "gia_tri_xuat_36t": "giá trị xuất 36 tháng (đồng)",
    "nhu_cau_tb_ngay_mp": "nhu cầu trung bình mỗi ngày đặt cho bộ sinh dữ liệu mô phỏng (không có ở kho thật)",
    "xu_huong_nam_mp": "mức tăng nhu cầu mỗi năm đặt cho bộ sinh dữ liệu mô phỏng (0,04 = 4%)",
    "cv_nhu_cau_mp": "độ dao động nhu cầu ngày đặt cho bộ sinh dữ liệu mô phỏng",
    # phan loai
    "abc_train": "nhóm ABC: A là nhóm ít mã nhưng chiếm phần lớn giá trị xuất (tính trên tập huấn luyện)",
    "xyz_train": "nhóm XYZ: X bán đều, Y dao động, Z thất thường hoặc theo mùa (tính trên tập huấn luyện)",
    "cv_thang_train": "hệ số biến thiên lượng xuất theo tháng trên tập huấn luyện (căn cứ chia XYZ)",
    "adi": "khoảng cách trung bình giữa hai ngày có bán (ngày); lớn là hàng bán lác đác",
    "cv2": "bình phương hệ số biến thiên của lượng bán trong những ngày có bán",
    "loai_nhu_cau": "kiểu nhu cầu suy từ ADI và CV² (đều, thất thường, gián đoạn, cục)",
    # lich
    "ten_su_kien": "tên sự kiện", "lich_su_kien.ngay": "ngày diễn ra sự kiện",
    "cua_so_truoc": "nhu cầu bắt đầu thay đổi từ bao nhiêu ngày trước sự kiện (số âm)",
    "cua_so_sau": "ảnh hưởng còn kéo dài bao nhiêu ngày sau sự kiện",
    "biet_truoc_28_ngay": "1 = biết trước khi lập dự báo 28 ngày (lễ, Tết); 0 = không (bão, dịch)",
    "lich_ngay_nghi.ngay": "ngày kho nghỉ", "ly_do": "lý do nghỉ",
    "so_ngay": "số ngày của đợt khuyến mãi",
    "nhom_ly_do": "nhóm nguyên nhân (bão, đơn B2B đột biến, nhà cung cấp giao chậm…)", "su_kien": "tên sự kiện",
    "muc_do": "mức độ từ 0 đến 1 (với bão)", "nguon_du_lieu": "sự kiện có thật hay mô phỏng",
    "tac_dong_chinh": "tác động chính tới nhu cầu", "ghi_chu_hoac_sku": "mã hàng bị ảnh hưởng hoặc ghi chú",
    # giao dich
    "qty_in": "lượng nhập trong ngày (đơn vị)", "qty_out": "lượng xuất trong ngày (đơn vị)",
    "giao_dich_tho.qty_out": "lượng xuất như trong tệp gốc (có thể trống hoặc nhập sai)",
    "ton_cuoi_ngay": "tồn kho cuối ngày (đơn vị)", "nguon_file": "tên tệp gốc của dòng này",
    "la_ngay_nghi": "1 = ngày kho nghỉ", "het_hang": "1 = hết hàng trong ngày (lượng xuất thấp hơn nhu cầu thật)",
    "co_sua": "1 = dòng đã được sửa khi làm sạch (chi tiết ở nhat_ky_sua_loi)",
    "qty_out_tho": "lượng xuất trong bản thô (trống nếu bị thiếu)",
    "qty_out_da_sua": "lượng xuất đúng, suy từ đẳng thức tồn kho (tồn cuối = tồn đầu + nhập − xuất)",
    "loai_loi": "loại lỗi: thiếu lượng xuất, hoặc nhập sai",
    "nhu_cau_that.nhu_cau": "nhu cầu thật của ngày đó, kể cả phần không bán được vì hết hàng (đơn vị)",
    # mo hinh, du bao
    "pham_vi": "phạm vi mã hàng mô hình chạy (toàn bộ 121 mã, hay chỉ nhóm A)",
    "duoc_chon": "1 = mô hình đang được dùng cho tồn kho (chỉ một mô hình)",
    "tap": "giai đoạn dữ liệu: validation, validation2 (để chọn), test (kiểm tra một lần), tuong_lai (ngày chưa xảy ra)",
    "so_diem": "số cặp (mã, ngày) được chấm", "mae": "sai số tuyệt đối trung bình (đơn vị hàng / ngày)",
    "rmse": "căn bậc hai sai số bình phương trung bình (phạt nặng các ngày sai nhiều)",
    "wmape": "tổng sai số tuyệt đối chia tổng thực tế (ví dụ 0,30 = sai 30% so với lượng bán)",
    "wmape_tuan": "WMAPE khi cộng dự báo và thực tế theo tuần",
    "mase": "sai số so với cách lặp lại tuần trước; nhỏ hơn 1 là tốt hơn cách đó",
    "bias": "lệch trung bình: thực tế − dự báo (đơn vị); dương = dự báo thiếu",
    "bias_pct": "lệch tính theo phần tổng thực tế (ví dụ 0,04 = dự báo thiếu 4%)",
    "wmape_a": "WMAPE riêng nhóm A", "wmape_b": "WMAPE riêng nhóm B", "wmape_c": "WMAPE riêng nhóm C",
    "wmape_x": "WMAPE riêng nhóm X", "wmape_y": "WMAPE riêng nhóm Y", "wmape_z": "WMAPE riêng nhóm Z (theo mùa, thất thường)",
    "moc": "ngày lập dự báo: mô hình chỉ thấy dữ liệu đến hết ngày này",
    "du_bao.ngay": "ngày được dự báo (luôn sau mốc)",
    "ngay_thu": "ngày được dự báo là ngày thứ mấy sau mốc (1 đến 28)",
    "du_bao": "lượng dự báo (đơn vị)",
    "thuc_te": "nhu cầu tin được của ngày đó; trống nếu không chấm (kho nghỉ, hết hàng, đơn B2B) hoặc chưa xảy ra",
    "thap_80": "cận dưới khoảng dự báo 80%", "cao_80": "cận trên khoảng dự báo 80% (8/10 ngày thực tế nằm trong khoảng)",
    "thap_95": "cận dưới khoảng dự báo 95%", "cao_95": "cận trên khoảng dự báo 95%",
    # nhat ky chay
    "buoc": "tên bước nạp", "bang": "bảng được nạp", "bat_dau": "giờ bắt đầu", "ket_thuc": "giờ kết thúc",
    "so_dong": "số dòng đã nạp", "trang_thai": "đang chạy, thành công hoặc lỗi",
    # ton kho
    "mo_hinh_du_bao": "mô hình dự báo chính sách dùng (trống = hiện trạng, không dùng dự báo)",
    "quy_tac_luong_dat": "cách tính lượng đặt: EOQ, đặt đến mức, hoặc lai (EOQ cho X, Y; đặt đến mức cho Z)",
    "hieu_chinh_lech": "1 = nhân dự báo với hệ số bù lệch của nhóm XYZ",
    "muc_phuc_vu": "mức phục vụ mục tiêu: xác suất không hết hàng trong thời gian chờ hàng (0,95 = 95%)",
    "he_so_hieu_chinh": "hệ số nhân vào dự báo để bù lệch (1 = không chỉnh), ước lượng trên validation2",
    "sigma_ltd": "độ dao động của sai số dự báo cộng dồn trong thời gian chờ hàng (đơn vị)",
    "ss_tb": "tồn an toàn trung bình trong 12 tháng: lượng để dành phòng bán nhiều hơn dự báo (đơn vị)",
    "rop_tb": "điểm đặt hàng trung bình: tồn kho (kể cả hàng đang về) xuống tới mức này thì đặt (đơn vị)",
    "eoq_tb": "lượng đặt kinh tế trung bình: lượng mỗi lần đặt cân bằng chi phí đặt và chi phí giữ hàng (đơn vị)",
    "nhu_cau": "tổng nhu cầu 12 tháng kiểm tra, trừ ngày kho nghỉ (đơn vị)",
    "da_dap_ung": "lượng đã giao được cho khách (đơn vị); chia cho nhu cầu ra Fill Rate",
    "so_ngay_thieu": "số ngày thiếu hàng", "ton_tb": "tồn kho trung bình mỗi ngày (đơn vị)",
    "gia_tri_ton_tb": "giá trị tồn kho trung bình theo giá vốn (đồng)", "so_lan_nhap": "số lần nhập hàng",
    "chi_phi_dat": "chi phí đặt hàng = số lần nhập × chi phí một lần đặt (đồng)",
    "chi_phi_luu": "chi phí giữ hàng trong kho (đồng)",
    "doanh_thu_mat": "doanh thu mất vì thiếu hàng (đồng)",
    "loi_nhuan_mat": "lợi nhuận mất vì thiếu hàng = lượng thiếu × (giá bán − giá vốn) (đồng)",
    "ton_cuoi_ky": "tồn kho ngày cuối kỳ (đơn vị)",
    "nhap": "lượng hàng về trong ngày (đơn vị)", "mo_phong_ngay.nhu_cau": "nhu cầu của ngày đó (đơn vị)",
    "xuat": "lượng giao được trong ngày (đơn vị)", "ton_cuoi": "tồn kho cuối ngày (đơn vị)",
    "dat_hang": "lượng đặt hàng hôm đó (trống / 0 = không đặt)", "rop": "điểm đặt hàng của ngày đó (trống ở hiện trạng)",
    # do nhay
    "nhom": "nhóm kịch bản: gốc, tắc cảng, thời gian chờ hàng dài thêm, chi phí tăng",
    "tham_so": "số ngày hàng về trễ thêm, hoặc hệ số nhân chi phí",
    "kich_ban_do_nhay.tu_ngay": "đầu đợt hàng về trễ", "kich_ban_do_nhay.den_ngay": "cuối đợt hàng về trễ",
    "biet_truoc": "1 = người lập kế hoạch biết thay đổi và cập nhật tham số",
}

MA_VI_DU = "SKU001"                     # ma dung lam vi du (cung ma voi database/truy_van_trinh_bay.sql)
CHINH_SACH_VI_DU = "cong_thuc_du_bao_ai_hc"
MUC_VI_DU = 0.95
LOAI_LOI = {"thieu_qty_out": "thiếu lượng xuất", "outlier_nhap_sai": "nhập sai"}


def y_nghia(bang, cot):
    return Y_NGHIA.get(f"{bang}.{cot}") or Y_NGHIA.get(cot)


def kiem_tra(sch=None):
    """(cot chua co chu giai, khoa chu giai khong con trong schema, bang chua co 'mot dong la')."""
    sch = sch or doc_schema()
    thieu = [f"{b}.{c}" for b, t in sch.items() for c, _ in t["cot"] if not y_nghia(b, c)]
    co = {c for t in sch.values() for c, _ in t["cot"]} | {f"{b}.{c}" for b, t in sch.items() for c, _ in t["cot"]}
    thua = sorted(set(Y_NGHIA) - co)
    return thieu, thua, sorted(set(sch) ^ set(MOT_DONG))


def bang_chu_giai():
    """Bang cho Chuong 3, dat ngay sau ERD: moi bang mot dong la gi + y nghia cac cot HIEN TREN SO DO (cot da giai thich o dong tren thi bo)."""
    sch = doc_schema()
    L = ["Table: Đọc sơ đồ thực thể – liên kết: mỗi bảng lưu gì và các cột trên sơ đồ nghĩa là gì "
         "(cột đã giải thích ở dòng trên không nhắc lại; đủ mọi cột ở Phụ lục 1) {#bang:chu-giai-csdl}", "",
         "| Bảng | Một dòng là | Các cột trên sơ đồ |", "|------------|-----------|-----------------------|"]
    da = set()
    for b, t in sch.items():
        moi = []
        for c in cot_erd(b, t):
            yn = y_nghia(b, c)
            if (c, yn) in da:
                continue
            da.add((c, yn))
            moi.append(f"`{c}`: {yn}")
        L.append(f"| `{b}` | {MOT_DONG[b]} | {'; '.join(moi) if moi else '(các cột đã giải thích ở trên)'} |")
    return "\n".join(L)


def _vn(v, nd=0):
    return f"{v:,.{nd}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def _ngay(s):
    y, m, d = s[:10].split("-")
    return f"{d}/{m}/{y}"


def bang_vi_du(db=DB):
    """Bang 'theo dau mot ma hang': cac dong that cua MA_VI_DU trong tung bang, ngay dau tap kiem tra co thuc te. Doc CHI DOC."""
    con = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        q1 = lambda s, *a: con.execute(s, a).fetchone()
        sku = q1("SELECT * FROM dm_sku WHERE ma_sku = ?", MA_VI_DU) or q1("SELECT * FROM dm_sku ORDER BY ma_sku")
        ma = sku["ma_sku"]
        pl = q1("SELECT * FROM phan_loai_sku WHERE ma_sku = ?", ma)
        sua = q1("SELECT * FROM nhat_ky_sua_loi WHERE ma_sku = ? ORDER BY ngay", ma)
        n_sua = q1("SELECT COUNT(*) n FROM nhat_ky_sua_loi WHERE ma_sku = ?", ma)["n"]
        db_ = q1("SELECT * FROM v_du_bao_chon WHERE ma_sku = ? AND thuc_te IS NOT NULL ORDER BY ngay", ma)
        ngay = db_["ngay"]
        mh = q1("SELECT ma_mo_hinh FROM mo_hinh WHERE duoc_chon = 1")["ma_mo_hinh"]
        gd = q1("SELECT * FROM giao_dich_sach WHERE ma_sku = ? AND ngay = ?", ma, ngay)
        ts = q1("SELECT * FROM tham_so_ton_kho WHERE ma_chinh_sach = ? AND muc_phuc_vu = ? AND ma_sku = ?", CHINH_SACH_VI_DU, MUC_VI_DU, ma)
        mp = q1("SELECT * FROM mo_phong_ngay WHERE ma_chinh_sach = ? AND ma_sku = ? AND ngay = ?", CHINH_SACH_VI_DU, ma, ngay)
        kq = q1("SELECT * FROM ket_qua_ton_kho WHERE ma_chinh_sach = ? AND muc_phuc_vu = ? AND ma_sku = ?", CHINH_SACH_VI_DU, MUC_VI_DU, ma)
        ht = q1("SELECT * FROM ket_qua_ton_kho WHERE ma_chinh_sach = 'hien_trang' AND muc_phuc_vu = ? AND ma_sku = ?", MUC_VI_DU, ma)
    finally:
        con.close()
    dv = sku["don_vi"]
    dat = mp["dat_hang"]
    L = [f"Table: Theo dấu một mã hàng qua cơ sở dữ liệu: {ma} ({sku['ten_sku']}), ngày {_ngay(ngay)} (ngày đầu tiên của tập kiểm tra "
         f"có thực tế để chấm). Mọi số đọc trực tiếp từ cơ sở dữ liệu mỗi lần dựng đồ án, bộ mô phỏng {{#bang:vi-du-csdl}}", "",
         "| Bảng | Dòng của mã này (cột: giá trị) | Đọc là |", "|------------|----------------|--------------------|",
         f"| `dm_sku` | `gia_von` {_vn(sku['gia_von'])}; `lead_time_tb` {_vn(sku['lead_time_tb'], 1)}; `moq` {_vn(sku['moq'])}; "
         f"`chi_phi_dat_hang` {_vn(sku['chi_phi_dat_hang'])} | Một {dv} giá vốn {_vn(sku['gia_von'])} đồng; đặt hôm nay thì trung bình "
         f"{_vn(sku['lead_time_tb'], 1)} ngày sau hàng về; mỗi lần đặt ít nhất {_vn(sku['moq'])} {dv}, tốn {_vn(sku['chi_phi_dat_hang'])} đồng |",
         f"| `phan_loai_sku` | `abc_train` {pl['abc_train']}; `xyz_train` {pl['xyz_train']} | Mã thuộc nhóm {pl['abc_train']} "
         f"(theo giá trị xuất) và {pl['xyz_train']} (theo độ đều của lượng bán), tính trên tập huấn luyện |"]
    if sua:
        L.append(f"| `nhat_ky_sua_loi` | `ngay` {_ngay(sua['ngay'])}; `qty_out_tho` {'trống' if sua['qty_out_tho'] is None else _vn(sua['qty_out_tho'])}; "
                 f"`qty_out_da_sua` {_vn(sua['qty_out_da_sua'])} | Ngày {_ngay(sua['ngay'])} bản thô bị lỗi "
                 f"{LOAI_LOI.get(sua['loai_loi'], sua['loai_loi'])}, đã sửa thành {_vn(sua['qty_out_da_sua'])} {dv}; mã này có "
                 f"{_vn(n_sua)} dòng được sửa |")
    L += [f"| `giao_dich_sach` | `qty_in` {_vn(gd['qty_in'])}; `qty_out` {_vn(gd['qty_out'])}; `ton_cuoi_ngay` {_vn(gd['ton_cuoi_ngay'])}; "
          f"`het_hang` {gd['het_hang']} | Ngày {_ngay(ngay)} kho nhập {_vn(gd['qty_in'])}, xuất {_vn(gd['qty_out'])}, cuối ngày còn "
          f"{_vn(gd['ton_cuoi_ngay'])} {dv}{'; ngày này hết hàng' if gd['het_hang'] else ''} |",
          f"| `du_bao` | `ma_mo_hinh` {mh}; `moc` {_ngay(db_['moc'])}; `ngay_thu` {db_['ngay_thu']}; `du_bao` {_vn(db_['du_bao'], 1)}; "
          f"`thuc_te` {_vn(db_['thuc_te'])}; `thap_80`–`cao_80` {_vn(db_['thap_80'], 1)}–{_vn(db_['cao_80'], 1)} | Cuối ngày "
          f"{_ngay(db_['moc'])} mô hình đoán ngày {_ngay(ngay)} cần {_vn(db_['du_bao'], 1)} {dv}, thực tế {_vn(db_['thuc_te'])}; "
          f"khoảng 80% là {_vn(db_['thap_80'], 1)} đến {_vn(db_['cao_80'], 1)} |",
          f"| `tham_so_ton_kho` | `ma_chinh_sach` {CHINH_SACH_VI_DU}; `muc_phuc_vu` {_vn(MUC_VI_DU, 2)}; `ss_tb` {_vn(ts['ss_tb'])}; `rop_tb` {_vn(ts['rop_tb'])}; "
          f"`eoq_tb` {_vn(ts['eoq_tb'])} | Chính sách công thức + dự báo AI + hiệu chỉnh lệch, mức phục vụ {_vn(MUC_VI_DU * 100)}%. Trung bình trong năm: để dành {_vn(ts['ss_tb'])} {dv} an toàn; còn khoảng {_vn(ts['rop_tb'])} "
          f"{dv} (kể cả hàng đang về) thì đặt; mỗi lần đặt khoảng {_vn(ts['eoq_tb'])} {dv} |",
          f"| `mo_phong_ngay` | cùng chính sách; `nhap` {_vn(mp['nhap'])}; `nhu_cau` {_vn(mp['nhu_cau'])}; `xuat` {_vn(mp['xuat'])}; `ton_cuoi` {_vn(mp['ton_cuoi'])}; "
          f"`dat_hang` {'trống' if dat is None else _vn(dat)} | Nếu kho chạy theo chính sách này: ngày {_ngay(ngay)} nhận {_vn(mp['nhap'])}, "
          f"giao {_vn(mp['xuat'])} / {_vn(mp['nhu_cau'])} {dv} khách cần, còn {_vn(mp['ton_cuoi'])} {dv}; "
          f"{'không đặt thêm' if not dat else f'đặt thêm {_vn(dat)} {dv}'} |",
          f"| `ket_qua_ton_kho` | cùng chính sách, mức phục vụ; `nhu_cau` {_vn(kq['nhu_cau'])}; `da_dap_ung` {_vn(kq['da_dap_ung'])}; `so_ngay_thieu` {kq['so_ngay_thieu']}; "
          f"`ton_tb` {_vn(kq['ton_tb'])} | Cả 12 tháng kiểm tra: giao được {_vn(kq['da_dap_ung'] / kq['nhu_cau'] * 100, 1)}% nhu cầu "
          f"(Fill Rate), {kq['so_ngay_thieu']} ngày thiếu hàng, tồn trung bình {_vn(kq['ton_tb'])} {dv}. Cùng mã ở hiện trạng: "
          f"{_vn(ht['da_dap_ung'] / ht['nhu_cau'] * 100, 1)}%, {ht['so_ngay_thieu']} ngày thiếu, tồn trung bình {_vn(ht['ton_tb'])} {dv} |"]
    return "\n".join(L)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(kiem_tra())
    print(bang_chu_giai())
    print()
    print(bang_vi_du())
