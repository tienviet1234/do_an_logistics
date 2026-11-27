"""So do tung chuc nang cua he thong (ve bang src/ve_so_do.py), kieu "buoc lon" (gop y GVHD 26/11): moi so do 3-5 buoc lon,
duong di ro, ket thuc bang o "Dat duoc"; chen Word rong 16 cm, chu ~10 pt. Chi tiet nho (ten tep, nhanh re) nam o phan chu duoi hinh.
So trong o "Dat duoc" doc tu tep ket qua / CSDL (src/so_lieu_so_do.py), khong go tay.
Con so / quy tac ghi tren so do duoc kiem tra con co trong ma (kiem_ma): doi ma ma quen sua so do thi lenh ve bao loi.
Cu phap: ve_so_do.so_do_lon(ten, [(tieu de, [y], dau ra)], (tieu de "Dat duoc", [y]), vong=[(i, j, nhan)], ghi_chu=[...])."""
from so_lieu_so_do import lay as L
from ve_so_do import kiem, kiem_ma, nguong_luat, so_do_lon, ten_man


# ------------------------------------------------------------------ tong quan
def quy_trinh_du_bao():
    kiem("src/lam_sach.py", "src/dac_trung.py", "src/danh_gia.py", "src/nang_cap_du_bao_v4.py", "src/du_bao_tuong_lai.py", "src/ton_kho.py")
    return so_do_lon("quy_trinh_du_bao", [
        ("1. Chuẩn bị dữ liệu", ["Làm sạch, sửa dòng lỗi", "Bỏ ngày hết hàng", "Đặc trưng lịch, lễ Tết", "Chia tập theo thời gian"], "nhu cầu tin được"),
        ("2. Học và kiểm định", ["Mỗi mốc: đoán 28 ngày", "Mốc cách nhau 7 ngày", "Thử từ cách đơn giản", "~đến học sâu"], "sai số của từng cách"),
        ("3. Chọn mô hình", ["Chọn trên validation2", "Luật ghi trước khi chạy", "Tập kiểm tra chạy 1 lần"], "LightGBM + Prophet"),
        ("4. Dự báo 28 ngày tới", ["Cập nhật mỗi tuần", "Khoảng 80% và 95%", "Kiểm tra trước khi dùng"], "nhu cầu từng ngày"),
        ("5. Tồn kho, đặt hàng", ["Tồn kho dự kiến", "Tồn an toàn, điểm đặt", "Đề xuất đơn để duyệt"], "phiếu đặt hàng"),
    ], ("Đạt được (tập kiểm tra)", [f"Sai số dự báo −{L('mo_hinh', 'giam')}%", f"Số bán thật M5: −{L('mo_hinh', 'giam_m5')}%",
                                    f"Sai số tồn kho −{L('bieu_do', 'ton_giam')}%", f"Chi phí kho −{L('chinh_sach', 'cp_giam')}%",
                                    f"Fill Rate {L('chinh_sach', 'fill')}%", f"Khoảng 80% chứa {L('bieu_do', 'k80')}%",
                                    f"Khoảng 95% chứa {L('bieu_do', 'k95')}%"]),
        vong=[(4, 3, "mỗi tuần: dự báo lại, không chọn lại mô hình")], nhan_xuong={2: "mô hình đã chọn"},
        ghi_chu=["Dấu − là mức giảm so với trung bình trượt 28 ngày cập nhật mỗi tuần (dự báo mốc), cùng tập kiểm tra."])


def luong_du_lieu():
    kiem("data/raw/giao_dich_nhap_xuat_ton_THO.csv", "data/reference/sku_master.csv", "data/reference/lich_ngay_nghi_kho.csv",
         "data/reference/lich_su_kien_prophet.csv", "data/reference/lich_khuyen_mai.csv", "src/lam_sach.py", "src/dac_trung.py",
         "src/mo_hinh_baseline.py", "src/mo_hinh_prophet.py", "src/mo_hinh_lightgbm.py", "src/nang_cap_du_bao_v4.py", "src/mo_hinh_dl.py",
         "src/mo_hinh_nf.py", "src/nap_database.py", "src/du_bao_tuong_lai.py", "src/ton_kho.py", "src/do_nhay.py", "src/gom_don.py",
         "src/cham_diem_ncc.py", "src/chi_so_kho.py", "app/dashboard.py", "src/xuat_power_bi.py",
         "src/so_lieu_do_an.py", "src/chay_lai_toan_bo.py", "database/schema.sql")
    return so_do_lon("luong_du_lieu", [
        ("1. Dữ liệu vào", ["Nhập – xuất – tồn", "Danh mục mã, giá, NCC", "Lịch lễ, khuyến mãi"], "tệp CSV gốc"),
        ("2. Làm sạch, đặc trưng", ["Sửa theo đẳng thức tồn", "Đánh dấu hết hàng", "Đặc trưng, ABC × XYZ"], "bảng đặc trưng"),
        ("3. Mô hình dự báo", ["Mốc, Prophet, LightGBM", "Hồi quy, học sâu", "Chọn theo luật"], "dự báo, kết quả"),
        ("4. Cơ sở dữ liệu", ["Nạp, kiểm tra toàn vẹn", "Dự báo 28 ngày tới", "Tồn kho, nghiệp vụ kho"], "SQLite kho_hang.db"),
        ("5. Sử dụng", [f"Dashboard {len(ten_man())} màn", "Power BI", "Báo cáo, sổ số liệu"], "chỉ đọc CSDL"),
    ], ("Đạt được", [f"{L('csdl', 'bang')} bảng, {L('csdl', 'dong')} dòng", f"Toàn vẹn: {L('csdl', 'ok')}", "Mọi số đọc từ CSDL",
                     "Chạy lại ra cùng kết quả"]),
        ghi_chu=["Cùng luồng cho số bán thật M5 (du_lieu_nguon/m5, du_lieu_nguon/m5_kho). Chạy lại toàn bộ: python src/chay_lai_toan_bo.py."])


# ------------------------------------------------------------------ xu ly du lieu va mo hinh
def lam_sach():
    kiem_ma("src/lam_sach.py", "str.strip().str.upper()", "duplicated(keep=\"first\")", "abs() > 0.5", "ton_cuoi_ngay <= 0",
            "ton_kho_ban_dau", "dong_da_sua.csv", "giao_dich_sach.csv")
    return so_do_lon("lam_sach", [
        ("1. Đọc và chuẩn hóa", ["Đọc giao dịch, danh mục", "Chuẩn hóa mã hàng", "Loại mã lạ, dòng trùng"], "giao dịch hợp lệ"),
        ("2. Sửa theo tồn kho", ["Tồn đầu = tồn cuối trước", "Xuất suy ra từ đẳng thức", "Lệch > 0,5: thay, ghi lại"], "lượng xuất đúng"),
        ("3. Đánh dấu ngày", ["Kho nghỉ theo lịch", "Hết hàng: tồn cuối ≤ 0", "Ghi dữ liệu sạch, báo cáo"], "giao_dich_sach.csv"),
    ], ("Đạt được", [f"{L('lam_sach', 'dong')} dòng, không lỗi", f"{L('lam_sach', 'sua')} dòng sửa, có nhật ký",
                     f"{L('lam_sach', 'het_hang')} dòng hết hàng", "Đột biến thật giữ nguyên"]),
        ghi_chu=["Đẳng thức: tồn cuối = tồn đầu + nhập − xuất. Đột biến thật (bão, sale) vẫn khớp đẳng thức nên không bị sửa. "
                 "Chương trình: src/lam_sach.py."])


def dac_trung():
    kiem_ma("src/dac_trung.py", "cum <= 0.75", "cum <= 0.92", "cv_m <= 0.5", "cv_m <= 1.0", "sb.adi < 1.32", "sb.cv2 < 0.49",
            "\"abc_train\": \"C\", \"xyz_train\": \"Z\"", "(df.het_hang == 0) & (df.la_ngay_nghi == 0)")
    return so_do_lon("dac_trung", [
        ("1. Đặc trưng biết trước", ["Thứ, tháng, lễ, Tết", "Ngày sale, khuyến mãi", "Đơn B2B: chỉ để loại ra"], "cột lịch, sự kiện"),
        ("2. Nhu cầu tin được", ["Hết hàng: để trống", "Còn lại: bằng lượng xuất", "Trễ, trung bình trượt"], "cột nhu cầu, trễ"),
        ("3. Phân nhóm mã", ["Chỉ trên tập huấn luyện", "ABC: A ≤ 75%, B ≤ 92%", "XYZ: X ≤ 0,5; Y ≤ 1,0", "Mã mới: xếp C – Z"], "dac_trung.csv"),
    ], ("Đạt được", [f"{L('dac_trung', 'cot')} cột cho mọi mô hình", f"{L('dac_trung', 'ma')} mã xếp ABC × XYZ", "Không nhìn thấy tương lai"]),
        ghi_chu=["Kiểu nhu cầu Syntetos – Boylan theo ADI (ngưỡng 1,32) và CV² (ngưỡng 0,49). Chương trình: src/dac_trung.py."])


def kiem_dinh():
    kiem_ma("src/danh_gia.py", "df.date <= o", "clip(lower=0)", "def score_week", "MASE")
    return so_do_lon("kiem_dinh_cuon_chieu", [
        ("Vào", ["1 mô hình", "1 tập dữ liệu", "Bảng đặc trưng"], None),
        ("Tại mỗi mốc", ["Học đến hết ngày mốc", "Dự báo 28 ngày sau", "Chỉ dùng cột biết trước", "Dự báo âm cắt về 0"], None),
        ("Chấm và ghi kết quả", ["Chỉ ngày nhu cầu tin được", "WMAPE, MAE, RMSE,", "~MASE, Bias", "Theo nhóm ABC, XYZ"], "ket_qua_mo_hinh.csv"),
    ], ("Đạt được", ["Một thước đo chung", f"{L('mo_hinh', 'so_mo_hinh')} mô hình đã chấm", "Không nhìn trước"]),
        vong=[(1, 1, "còn mốc: sang mốc sau 7 ngày")],
        ghi_chu=["Vòng 1–3 mốc cách nhau 28 ngày, từ vòng 4 cách 7 ngày. Mọi mô hình đi qua cùng khung này. Chương trình: src/danh_gia.py."])


def chon_mo_hinh():
    w, b = nguong_luat()
    kiem("src/chon_mo_hinh.py", "src/nang_cap_du_bao.py", "src/nang_cap_du_bao_v4.py", "src/mo_hinh_nf.py")
    return so_do_lon("chon_mo_hinh", [
        ("1. Chia tập cố định", ["Huấn luyện", "Kiểm định: validation2", "Kiểm tra: để riêng"], None),
        ("2. Thử ứng viên", ["Mỗi lần một thay đổi", "Kiểm định cuốn chiếu", "~trên validation2"], "WMAPE, Bias"),
        ("3. Áp luật ghi trước", [f"WMAPE giảm ≥ {w:g}".replace(".", ","), f"|Bias| tăng ≤ {b * 100:g} điểm %".replace(".", ","),
                                  "Đạt: thay; không: giữ"], "mô hình đang dùng"),
        ("4. Chấm tập kiểm tra", ["Chạy đúng một lần", "Chỉ để báo cáo", "Không chọn lại"], None),
    ], ("Đạt được", [f"Chọn {L('mo_hinh', 'chon')}", f"Kiểm định: {L('mo_hinh', 'v_v4')}", f"Kiểm tra: {L('mo_hinh', 'ai')}",
                     "Không chọn theo đề thi"]),
        vong=[(2, 1, "còn ứng viên")], ghi_chu=["Luật dùng chung cho mọi vòng; ngưỡng đọc từ src/nang_cap_du_bao_v4.py."])


def cac_vong():
    kiem("reports/nang_cap_du_bao.md", "reports/nang_cap_du_bao_v4.md", "reports/mo_hinh_nf.md")
    return so_do_lon("cac_vong", [
        ("Vòng 1", ["Mốc, Prophet, LightGBM", "Kiểm định 6 mốc êm", "Chọn LightGBM"], "thiếu mùa cao điểm"),
        ("Vòng 2", ["Đổi sang validation2", "~có Tết, bão", "Ghép LightGBM, Prophet"], "ghép theo XYZ"),
        ("Vòng 3", ["Dự báo theo tầm: giữ", "Lịch âm, sự kiện: giữ", "Dò tham số: bỏ"], f"ket_hop_v3: {L('mo_hinh', 'v_v3')}"),
        ("Vòng 4", ["Hiệu chỉnh lệch: bỏ", "Cảnh báo bão: bỏ", "Cập nhật mỗi tuần: giữ"], f"ket_hop_v4: {L('mo_hinh', 'v_v4')}"),
        ("Vòng 5", ["LSTM, RNN, TiDE,", "~N-HiTS, TFT", "Không đạt luật"], "giữ ket_hop_v4"),
    ], ("Đạt được", [f"Kiểm định {L('mo_hinh', 'v_goc')} → {L('mo_hinh', 'v_v4')}", f"Kiểm tra {L('mo_hinh', 'ai')}",
                     f"Bias +{L('mo_hinh', 'bias')}%", f"Sai số −{L('mo_hinh', 'giam')}% so với mốc"]),
        ghi_chu=["Số sau dấu hai chấm: WMAPE trên validation2. Chi tiết: reports/nang_cap_du_bao.md, nang_cap_du_bao_v4.md, mo_hinh_nf.md."])


def nap_csdl():
    kiem_ma("src/nap_database.py", "os.remove(DB_PATH)", "executescript", "'dang_chay'", "'thanh_cong'", "'loi'", "con.rollback()",
            "PRAGMA foreign_key_check", "PRAGMA integrity_check", "sys.exit(0 if ok_all else 1)")
    return so_do_lon("nap_csdl", [
        ("1. Tạo lại từ đầu", ["Xóa tệp cũ", "Tạo bảng theo schema.sql", "Bật khóa ngoại"], None),
        ("2. Nạp từng bảng", ["Theo thứ tự khóa ngoại", "Ghi nhật ký từng bảng", "Lỗi: hoàn tác, dừng"], None),
        ("3. Kiểm tra toàn vẹn", ["Khóa ngoại, tệp CSDL", "Số dòng, tổng xuất khớp", "Đẳng thức tồn kho"], "mã thoát 0 hoặc 1"),
    ], ("Đạt được", [f"{L('csdl', 'bang')} bảng, {L('csdl', 'dong')} dòng", f"Toàn vẹn: {L('csdl', 'ok')}", "Chạy lại ra cùng kết quả"]),
        vong=[(1, 1, "còn bảng: nạp bảng sau")], ghi_chu=["Chương trình: src/nap_database.py."])


def du_bao_tuong_lai():
    kiem_ma("src/du_bao_tuong_lai.py", "--kiem_lai", "lech.max() < 1e-6", "khoang_online", "tap 'tuong_lai'", "(364, 728)")
    return so_do_lon("du_bao_tuong_lai", [
        ("1. Kiểm tra trước", ["Chạy lại mốc tuần cuối", "Phải trùng bản đã lưu", "Lệch: dừng"], None),
        ("2. Dựng 28 ngày tới", ["Lịch, lễ, khuyến mãi", "~đã lên lịch", "Không đoán sự kiện lạ"], None),
        ("3. Dự báo và ghép", ["LightGBM 3 tầm", "Prophet từng mã", "Ghép theo nhóm XYZ"], None),
        ("4. Khoảng và lưu", ["Khoảng 80% và 95%", "So cùng kỳ năm trước", "Ghi CSDL"], "tập “tương lai”"),
    ], ("Đạt được", [f"{L('du_bao_tl', 'dong')} dự báo", f"{L('du_bao_tl', 'ma')} mã × {L('du_bao_tl', 'ngay')} ngày",
                     f"Khoảng 80% chứa {L('bieu_do', 'k80')}%", f"Khoảng 95% chứa {L('bieu_do', 'k95')}%"]),
        ghi_chu=["Tỉ lệ chứa đo trên tập kiểm tra. Lệch cho phép khi kiểm tra trước: 0,000001. Chương trình: src/du_bao_tuong_lai.py."])


# ------------------------------------------------------------------ ton kho va nghiep vu kho
def dat_hang():
    kiem_ma("src/ton_kho.py", "min(D[t], onhand)", "ss = z * np.sqrt(sigma ** 2 + (ltd / L) ** 2 * lt_std ** 2)", "rop = ltd + ss",
            "np.sqrt(2 * dbar * 365 * S / H)", "if ip <= rop:", "max(moq, fw(L + R_COVER) + ss - ip)", "R_COVER = 7",
            "np.ceil(order)", "pipe.append((t + LTr[t], order))")
    return so_do_lon("dat_hang_moi_ngay", [
        ("1. Đầu ngày, từng mã", ["Kho nghỉ: bỏ qua ngày", "Nhận hàng đến hạn", "Bán; thiếu là mất bán"], None),
        ("2. Tính điểm đặt", ["Dự báo mốc gần nhất", "SS theo sai số dự báo", "ROP = dự báo L + SS"], "SS, ROP"),
        ("3. Quyết định đặt", ["IP = tồn + hàng đang về", "IP ≤ ROP thì đặt", "X, Y: EOQ; Z: đến mức"], "đơn về sau lead time"),
    ], ("Đạt được (tập kiểm tra)", [f"Fill Rate {L('chinh_sach', 'fill')}%", f"~(mốc: {L('chinh_sach', 'fill_moc')}%)",
                                    f"Ngày-mã thiếu: {L('chinh_sach', 'thieu')}", f"~(mốc: {L('chinh_sach', 'thieu_moc')})",
                                    f"Tồn kho bình quân −{L('chinh_sach', 'ton_giam')}%"]),
        vong=[(2, 0, "sang ngày t + 1")],
        ghi_chu=["SS = z · √(σ²_LTD + d² · σ²_LT); EOQ = √(2DS / H); nhóm Z đặt đến mức: dự báo L + 7 ngày + SS − IP. "
                 "Quy tắc lai chọn trên validation2. Chương trình: src/ton_kho.py."])


def mo_phong_ton_kho():
    kiem_ma("src/ton_kho.py", "RULES = [\"eoq\", \"dat_den_muc\", \"lai\"]", "LEVELS = [0.90, 0.95, 0.99]", "sort_values(\"chi_phi_lien_quan_trieu\")",
            "ton_kho_chon_quy_tac.md", "ton_kho_so_sanh.md", "PRAGMA foreign_key_check")
    return so_do_lon("mo_phong_ton_kho", [
        ("1. Chọn quy tắc", ["Trên validation2", "3 quy tắc × 2 chính sách", "Chi phí thấp nhất"], "quy tắc lai"),
        ("2. Chạy tập kiểm tra", ["4 chính sách, 12 tháng", "Phục vụ 90, 95, 99%", "Chung nhu cầu thật"], None),
        ("3. Ghi và báo cáo", ["Ghi CSDL, kiểm tra", "Toàn kho, theo XYZ,", "~theo mức phục vụ"], None),
    ], ("Đạt được (95%)", [f"Chi phí −{L('chinh_sach', 'cp_giam')}% so với mốc", f"−{L('chinh_sach', 'cp_giam_ht')}% so với hiện trạng",
                           f"Fill Rate {L('chinh_sach', 'fill')}%"]),
        vong=[(0, 0, "còn cặp"), (1, 1, "còn chính sách")],
        ghi_chu=["Chi phí liên quan = đặt hàng + lưu kho + lợi nhuận mất. Chương trình: src/ton_kho.py."])


def do_nhay():
    kiem_ma("src/do_nhay.py", "tac_cang", "lead_time +2", "S +20%", "H +15%", "kich_ban_do_nhay", "ket_qua_do_nhay")
    return so_do_lon("do_nhay", [
        ("1. Lập kịch bản", ["Gốc; tắc cảng 3, 5, 7 ngày", "Lead time +2 ngày", "Đặt +20%, lưu +15%"], None),
        ("2. Chạy từng kịch bản", ["Chỉ đổi một yếu tố", "Giữ nhu cầu, dự báo", "Mức phục vụ 95%"], None),
        ("3. Kiểm tra và ghi", ["Gốc phải trùng mô phỏng", "Ghi CSDL, báo cáo"], "reports/do_nhay.md"),
    ], ("Đạt được", [f"AI rẻ nhất {L('bieu_do', 're_nhat')} lần thử", "Biết khi nào phải", "~cập nhật công thức"]),
        vong=[(1, 1, "còn kịch bản")], ghi_chu=["Chương trình: src/do_nhay.py."])


def gom_don():
    kiem_ma("src/gom_don.py", "TI_LE_THU = [0.3, 0.5, 0.7]", "K_THU = [1, 2, 3, 5]", "NGUONG_CHI_PHI, NGUONG_FILL = 0.005, 0.2")
    return so_do_lon("gom_don", [
        ("1. Gom cùng ngày", ["Cùng NCC, cùng ngày", "~gộp một phiếu", "Phí phiếu theo tỉ lệ"], None),
        ("2. Đặt kèm", ["Mã phải đặt: IP ≤ ROP", "Mã cùng NCC đặt kèm", "~nếu sắp chạm ROP"], None),
        ("3. Chọn theo luật", ["Chọn k trên validation2", "Chi phí giảm ≥ 0,5%", "Fill Rate giữ được"], f"đặt kèm k = {L('gom_don', 'k')}"),
    ], ("Đạt được (tập kiểm tra)", [f"{L('gom_don', 'dong')} dòng → {L('gom_don', 'phieu')} phiếu", f"~(gom cùng ngày: {L('gom_don', 'phieu_cung')})",
                                    f"Chi phí −{L('gom_don', 'cp_giam')}%", f"Fill Rate {L('gom_don', 'fill')}"]),
        vong=[(1, 1, "từng ngày")],
        ghi_chu=["Thử k = 1, 2, 3, 5 ngày; tỉ lệ phí chung 0,3; 0,5; 0,7 (giả định, số trên hình ở 0,5). Mức giảm so với không gom. "
                 "Chương trình: src/gom_don.py."])


def cham_diem_ncc():
    kiem_ma("src/cham_diem_ncc.py", "TRE_CHO_PHEP = 1", "TRON_SO_DUNG_HAN = 0.6", "LECH_TOI_DA = 5.0",
            "SO_DON_CANH_BAO, NGUONG_CANH_BAO = 8, 2.0", "(85, \"Tốt\"), (70, \"Trung bình\"), (0, \"Cần theo dõi\")")
    return so_do_lon("cham_diem_ncc", [
        ("1. Đo từng đơn", ["Trễ = thực tế − hẹn", "Đúng hạn: trễ ≤ 1 ngày"], None),
        ("2. Chấm từng NCC", ["60% đúng hạn", "40% độ ổn định", "Tốt ≥ 85; TB ≥ 70"], "xếp loại"),
        ("3. Cảnh báo giao chậm", ["8 đơn về gần nhất", "~trễ trung bình ≥ 2 ngày", "Chỉ dùng đơn đã về"], None),
    ], ("Đạt được (tập kiểm tra)", [f"{L('cham_diem', 'don')} đơn, đúng hạn {L('cham_diem', 'dung')}",
                                    f"{L('cham_diem', 'theo_doi')}/{L('cham_diem', 'ncc')} NCC cần theo dõi",
                                    f"Bắt {L('cham_diem', 'phat_hien')}/{L('cham_diem', 'dot')} đợt chậm thật", f"Báo nhầm: {L('cham_diem', 'nham')}"]),
        ghi_chu=["Mô phỏng luôn giao đủ hàng nên chỉ đo đúng hạn, chưa đo OTIF. Chương trình: src/cham_diem_ncc.py."])


def tru_hang_live():
    kiem_ma("src/tru_hang_live.py", "Cu / (Cu + Co)", "tu gio thu 3", "Ban lo (Cu <= 0): 0, khong tru")
    return so_do_lon("tru_hang_live", [
        ("1. Trước phiên", ["Mức bán nền", "Hệ số khuyến mãi", "Lãi Cu, thiệt hại Co", "Bán lỗ: không trữ"], None),
        ("2. Chọn lượng trữ", ["Newsvendor:", "~phân vị Cu / (Cu + Co)"], "lượng trữ Q"),
        ("3. Trong phiên", ["Bán theo đơn thực tế", "Từ giờ 3: sắp thiếu", "~thì bổ sung nhanh"], None),
    ], ("Đạt được", [f"Hệ số khuyến mãi ×{L('live', 'he_so')}", f"Kiểm tra tập test: {L('live', 'dat')}", "Phiên live: giả định"]),
        vong=[(2, 2, "từng giờ")],
        ghi_chu=["Chưa có phiên live thật: quy mô, giảm giá, tài trợ là giả định. Chương trình: src/tru_hang_live.py."])


def power_bi():
    kiem_ma("src/xuat_power_bi.py", "dim_sku", "dim_ngay", "dim_chinh_sach", "fact_du_bao", "fact_ket_qua_sku", "fact_ton_kho_ngay",
            "so_doi_chieu.md")
    kiem("docs/12_power_bi.md")
    return so_do_lon("power_bi", [
        ("1. Dựng bảng", ["3 bảng danh mục", "3 bảng sự kiện", "Cùng hàm dashboard"], None),
        ("2. Xuất CSV", ["UTF-8, dấu chấm", "Ngày YYYY-MM-DD", "Kèm số đối chiếu"], "reports/power_bi"),
        ("3. Dựng báo cáo", ["Nạp CSV vào Power BI", "Nối quan hệ hình sao", "So với số đối chiếu"], None),
    ], ("Đạt được", [f"{L('power_bi', 'tep')} tệp CSV hình sao", "Số khớp dashboard", "Không ghi vào CSDL"]),
        ghi_chu=["Chương trình: src/xuat_power_bi.py; hướng dẫn dựng báo cáo: docs/12_power_bi.md."])


def chay_lai():
    kiem_ma("src/chay_lai_toan_bo.py", "git\", \"checkout-index", "ES_DISPLAY_REQUIRED", "chay_lai_trang_thai.json")
    kiem_ma("src/so_sanh_chay_lai.py", "1e-6")
    return so_do_lon("chay_lai", [
        ("1. Tạo bản sạch", ["Mã đã commit", "Dữ liệu đầu vào", "Không có kết quả cũ"], None),
        ("2. Chạy từng bước", [f"{L('chay_lai', 'buoc')} bước, 7 giai đoạn", "Bỏ qua bước đã xong", "Lỗi: dừng, chạy tiếp"], None),
        ("3. So từng tệp", ["Văn bản theo dòng", "CSV theo số (1e-6)"], None),
    ], ("Đạt được", [f"{L('chay_lai', 'giong')} tệp giống hệt", f"{L('chay_lai', 'khac')} tệp khác, không lệch số", "Kết quả lặp lại được"]),
        vong=[(1, 1, "còn bước")], ghi_chu=["Chương trình: src/chay_lai_toan_bo.py, src/so_sanh_chay_lai.py."])


# ------------------------------------------------------------------ chuc nang tren dashboard
def loc_chung():
    kiem_ma("app/chung.py", "def kiem_tra_csdl", "Ngày lập phiếu", "Chính sách đặt hàng", "Nhóm ABC", "Nhóm XYZ", "Tải lại dữ liệu",
            "st.cache_data.clear()")
    return so_do_lon("loc_chung", [
        ("1. Mở dashboard", ["Chưa có CSDL: báo lệnh", "~cần chạy, dừng", "Bộ lọc mặc định"], None),
        ("2. Lọc chung", ["Ngày lập phiếu", "Chính sách đặt hàng", "Nhóm ABC, XYZ"], None),
        ("3. Chuyển màn", [f"{len(ten_man())} thẻ màn", "Đọc CSDL theo bộ lọc", "Tải lại khi có số mới"], None),
    ], ("Đạt được", ["Một bộ lọc cho mọi màn", "Không màn nào ghi CSDL"]),
        vong=[(2, 1, "tiếp tục làm việc")], ghi_chu=["Chương trình: app/dashboard.py, app/chung.py."])


def duyet_don():
    kiem_ma("app/trang/hom_nay.py", "Hết hàng, mất bán", "Đặt hàng hôm nay", "Dưới ROP, hàng đang về", "Đủ hàng",
            "\"Duyệt\": \"duyet\", \"Sửa\": \"sua\", \"Bỏ qua\": \"bo\"", "sort_values(\"du_ban\")", "Tải phiếu đặt hàng", "lead_time_tb")
    return so_do_lon("duyet_don", [
        ("1. Tình trạng ngày", ["Theo chính sách, bộ lọc", "Xếp 4 tình trạng", "Mã sắp hết xếp trước"], None),
        ("2. Duyệt từng dòng", ["Duyệt, sửa hoặc bỏ qua", "Sửa theo bước MOQ", "Duyệt nhanh còn lại"], None),
        ("3. Lập phiếu", ["Gom theo NCC", "Ngày về dự kiến", "Tải CSV mở bằng Excel"], "phiếu đặt hàng"),
    ], ("Đạt được", ["Phiếu theo NCC", "~trong một màn", "Không ghi CSDL"]),
        vong=[(1, 1, "còn dòng chờ duyệt")], ghi_chu=["Quyết định chỉ giữ trong phiên làm việc. Chương trình: app/trang/hom_nay.py."])


def chay_mo_hinh():
    kiem_ma("app/trang/du_bao.py", "Chạy mô hình cho", "Học LightGBM", "Học Prophet riêng cho", "Ghép theo trọng số đã chọn",
            "So với bản đã lưu trong CSDL", "Vì sao ra con số này", "Ngày này kho nghỉ")
    return so_do_lon("chay_mo_hinh", [
        ("1. Chọn mã", ["Dự báo 28 ngày đã lưu", "Khoảng 80% và 95%"], None),
        ("2. Chạy mô hình", ["Dựng 28 ngày tới", "LightGBM: học một lần", "Prophet cho mã đang xem", "Ghép theo nhóm XYZ"], None),
        ("3. Giải thích một ngày", ["LightGBM: từng yếu tố", "Prophet: từng thành phần", "Kho nghỉ: dự báo 0"], None),
    ], ("Đạt được", ["Trùng bản đã lưu", "~(lệch < 0,000001)", "Biết vì sao ra con số"]),
        ghi_chu=["Bộ M5 có thêm RNN: dùng bản học sẵn mỗi tuần, không học lại khi bấm. Chương trình: app/trang/du_bao.py, src/chay_du_bao.py."])


def thu_khuyen_mai():
    kiem_ma("app/trang/du_bao.py", "Thử nếu: bật khuyến mãi", "Khuyến mãi từ ngày … đến ngày", "So sánh toàn kho", "Bật khuyến mãi 7 ngày đầu")
    return so_do_lon("thu_khuyen_mai", [
        ("1. Chọn khoảng ngày", ["Mã đã chạy mô hình", "Có khuyến mãi cũ", "Kéo khoảng ngày"], None),
        ("2. Tính lại", ["Mô hình vừa học", "~không học lại", "So với dự báo gốc"], None),
        ("3. Đối chiếu", ["Lịch sử cùng mùa", "Toàn kho: 7 ngày đầu"], None),
    ], ("Đạt được", ["Biết khuyến mãi", "~tăng bao nhiêu hàng", "Có số lịch sử để so"]),
        ghi_chu=["Chương trình: app/trang/du_bao.py, src/chay_du_bao.py."])


def xem_mat_hang():
    kiem_ma("app/trang/mat_hang.py", "Mức phục vụ mục tiêu (%)\", 90.0, 99.5", "Hàng về chậm thêm (ngày)\", 0, 7", "Kết quả cả năm của mã này",
            "căn bậc hai số ngày chờ")
    return so_do_lon("xem_mat_hang", [
        ("1. Thông tin mã", ["Nhóm hàng, ABC, XYZ", "Tồn kho 12 tháng", "Bấm ngày: đổi ngày phiếu"], None),
        ("2. Thử nếu", ["Phục vụ 90–99,5%", "Hàng về chậm 0–7 ngày", "Tính lại SS, ROP, EOQ"], None),
        ("3. So sánh", ["So với 95%, không chậm", "Vốn dự phòng tăng, giảm", "Kết quả 4 chính sách"], None),
    ], ("Đạt được", ["Biết cần thêm bao nhiêu", "~tồn an toàn khi chậm", "Trùng mô phỏng ở 95%"]),
        ghi_chu=["Thử nếu chỉ tính lại cho ngày đang xem; sai số tăng theo căn bậc hai số ngày chờ. Chương trình: app/trang/mat_hang.py."])


def ket_qua():
    kiem_ma("app/trang/ket_qua.py", "Trước – sau", "Bốn chỉ số chính", "Theo nhóm XYZ", "Chỉ số kho", "Gom đơn theo nhà cung cấp",
            "Chấm điểm nhà cung cấp", "Thử độ nhạy")
    return so_do_lon("ket_qua", [
        ("1. Trước – sau", ["AI so với dự báo mốc", "4 chính sách, 4 chỉ số", "Bấm để chọn chính sách"], None),
        ("2. Nghiệp vụ kho", ["Theo nhóm XYZ", "Gom đơn, chấm NCC", "Hạn dùng, sức chứa"], None),
        ("3. Thử độ nhạy", ["Tắc cảng, lead time", "Chi phí tăng", "So với bình thường"], None),
    ], ("Đạt được", [f"Chi phí −{L('chinh_sach', 'cp_giam')}% so với mốc", f"Fill Rate {L('chinh_sach', 'fill')}%", "Một màn cho quản lý"]),
        ghi_chu=["Chương trình: app/trang/ket_qua.py."])


DANH_SACH = [   # (ma tep, ten hinh, ham, muc dung trong do an)
    ("5_lam_sach", "Luồng làm sạch dữ liệu", lam_sach, "3.5.1"),
    ("6_dac_trung", "Luồng tạo đặc trưng và phân nhóm ABC – XYZ", dac_trung, "4.3"),
    ("7_kiem_dinh_cuon_chieu", "Luồng kiểm định cuốn chiếu một mô hình", kiem_dinh, "4.4"),
    ("8_chon_mo_hinh", "Luồng chọn mô hình theo luật ghi trước", chon_mo_hinh, "4.4"),
    ("9_cac_vong", "Quá trình 5 vòng cải tiến mô hình", cac_vong, "4.5.3–4.5.6"),
    ("10_nap_csdl", "Luồng nạp cơ sở dữ liệu và kiểm tra toàn vẹn", nap_csdl, "4.1"),
    ("11_du_bao_tuong_lai", "Luồng dự báo 28 ngày tới", du_bao_tuong_lai, "4.9.2"),
    ("12_dat_hang_moi_ngay", "Luồng nghiệp vụ đặt hàng mỗi ngày", dat_hang, "4.7.1"),
    ("13_mo_phong_ton_kho", "Luồng mô phỏng tồn kho và so sánh chính sách", mo_phong_ton_kho, "4.7.1–4.7.2"),
    ("14_do_nhay", "Luồng thử độ nhạy", do_nhay, "4.7.6"),
    ("15_gom_don", "Luồng gom đơn theo nhà cung cấp", gom_don, "4.8"),
    ("16_cham_diem_ncc", "Luồng chấm điểm nhà cung cấp và cảnh báo giao chậm", cham_diem_ncc, "4.8"),
    ("17_tru_hang_live", "Luồng trữ hàng cho phiên livestream", tru_hang_live, "4.8"),
    ("18_power_bi", "Luồng xuất dữ liệu và dựng báo cáo Power BI", power_bi, "4.9"),
    ("19_chay_lai", "Luồng chạy lại toàn bộ và đối chiếu kết quả", chay_lai, "4.1"),
    ("20_loc_chung", "Luồng mở dashboard, lọc chung và chuyển màn", loc_chung, "4.9.1"),
    ("21_duyet_don", "Luồng duyệt đơn và tải phiếu đặt hàng (màn Hôm nay)", duyet_don, "4.9.1"),
    ("22_chay_mo_hinh", "Luồng chạy mô hình và giải thích một mã (màn Dự báo)", chay_mo_hinh, "4.9.2"),
    ("23_thu_khuyen_mai", "Luồng thử nếu bật khuyến mãi (màn Dự báo)", thu_khuyen_mai, "4.9.2"),
    ("24_xem_mat_hang", "Luồng xem mặt hàng và thử nếu (màn Mặt hàng)", xem_mat_hang, "4.9.1"),
    ("25_ket_qua", "Luồng xem kịch bản và kết quả", ket_qua, "4.9.1"),
    ("26_quy_trinh_du_bao", "Quy trình dự báo từ dữ liệu đến đặt hàng", quy_trinh_du_bao, "4 (đầu chương)"),
]
