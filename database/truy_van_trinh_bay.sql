-- =====================================================================================
-- TRÌNH BÀY CƠ SỞ DỮ LIỆU: ĐỀ TÀI ĐÃ LÀM GÌ VỚI DỮ LIỆU (data/kho_hang.db, chỉ đọc)
-- Cách chạy trong DB Browser for SQLite (thẻ "Execute SQL"): BÔI ĐEN một câu SELECT rồi bấm Ctrl + Return
-- để chạy riêng câu đó; kết quả hiện ở khung dưới. Không bôi đen thì chương trình chạy cả tệp và chỉ hiện kết quả câu cuối.
-- Mở ở chế độ CHỈ ĐỌC: không câu nào sửa dữ liệu. Dữ liệu là bộ mô phỏng, không phải số kho của một doanh nghiệp thật.
-- Đi theo hành trình của dữ liệu: thô → sạch → đặc trưng → mô hình → dự báo → tồn kho → mô phỏng.
-- =====================================================================================


-- BƯỚC 0. CƠ SỞ DỮ LIỆU CÓ GÌ: 21 bảng, số dòng mỗi bảng
-- Đề tài làm gì: mọi khâu xử lý ghi kết quả vào một CSDL chung, tạo lại từ database/schema.sql mỗi lần nạp.
SELECT 'dm_nha_cung_cap' AS bang, 'Danh mục nhà cung cấp' AS noi_dung, COUNT(*) AS so_dong FROM dm_nha_cung_cap
UNION ALL SELECT 'dm_sku', 'Danh mục mã hàng', COUNT(*) FROM dm_sku
UNION ALL SELECT 'phan_loai_sku', 'Nhóm ABC / XYZ (tính trên tập huấn luyện)', COUNT(*) FROM phan_loai_sku
UNION ALL SELECT 'lich_su_kien', 'Lịch lễ, Tết, bão', COUNT(*) FROM lich_su_kien
UNION ALL SELECT 'lich_ngay_nghi', 'Ngày kho nghỉ', COUNT(*) FROM lich_ngay_nghi
UNION ALL SELECT 'lich_khuyen_mai', 'Đợt khuyến mãi theo mã', COUNT(*) FROM lich_khuyen_mai
UNION ALL SELECT 'su_kien_dot_bien', 'Sự kiện đột biến', COUNT(*) FROM su_kien_dot_bien
UNION ALL SELECT 'giao_dich_tho', 'Giao dịch THÔ (có lỗi)', COUNT(*) FROM giao_dich_tho
UNION ALL SELECT 'giao_dich_sach', 'Giao dịch SẠCH', COUNT(*) FROM giao_dich_sach
UNION ALL SELECT 'nhat_ky_sua_loi', 'Các dòng đã sửa', COUNT(*) FROM nhat_ky_sua_loi
UNION ALL SELECT 'nhu_cau_that', 'Nhu cầu thật (chỉ để chấm tồn kho)', COUNT(*) FROM nhu_cau_that
UNION ALL SELECT 'mo_hinh', 'Danh sách mô hình dự báo', COUNT(*) FROM mo_hinh
UNION ALL SELECT 'ket_qua_mo_hinh', 'Chỉ số sai số của mô hình', COUNT(*) FROM ket_qua_mo_hinh
UNION ALL SELECT 'du_bao', 'Dự báo của mọi mô hình, mọi mốc', COUNT(*) FROM du_bao
UNION ALL SELECT 'chinh_sach', 'Chính sách đặt hàng', COUNT(*) FROM chinh_sach
UNION ALL SELECT 'tham_so_ton_kho', 'SS, ROP, EOQ theo mã', COUNT(*) FROM tham_so_ton_kho
UNION ALL SELECT 'ket_qua_ton_kho', 'Kết quả 12 tháng theo mã', COUNT(*) FROM ket_qua_ton_kho
UNION ALL SELECT 'mo_phong_ngay', 'Mô phỏng vận hành kho từng ngày', COUNT(*) FROM mo_phong_ngay
UNION ALL SELECT 'kich_ban_do_nhay', 'Kịch bản thử độ nhạy', COUNT(*) FROM kich_ban_do_nhay
UNION ALL SELECT 'ket_qua_do_nhay', 'Kết quả thử độ nhạy', COUNT(*) FROM ket_qua_do_nhay
UNION ALL SELECT 'nhat_ky_chay', 'Nhật ký nạp từng bảng', COUNT(*) FROM nhat_ky_chay;


-- BƯỚC 1. DỮ LIỆU THÔ CÓ LỖI VÀ CÁCH ĐÃ SỬA (mì Hảo Hảo SKU001)
-- Đề tài làm gì: suy lượng xuất đúng từ đẳng thức tồn kho (tồn cuối = tồn đầu + nhập − xuất),
-- không đoán bằng trung bình. Xem: cột qty_out_tho bị thiếu (NULL) hoặc nhập sai (19.301), cột da_sua là giá trị đúng.
SELECT n.ngay, n.ma_sku, n.loai_loi, n.qty_out_tho, n.qty_out_da_sua AS da_sua, s.ton_cuoi_ngay, s.co_sua
FROM nhat_ky_sua_loi n JOIN giao_dich_sach s USING (ngay, ma_sku)
WHERE n.ma_sku = 'SKU001' ORDER BY n.ngay;

-- Thống kê lỗi đã sửa theo loại
SELECT loai_loi, COUNT(*) AS so_dong FROM nhat_ky_sua_loi GROUP BY loai_loi;


-- BƯỚC 2. DÒNG TRÙNG TRONG BẢN THÔ ĐÃ BỊ LOẠI
-- Xem: cùng một (ngày, mã) xuất hiện 2 lần trong bản thô; bản sạch chỉ còn 1.
SELECT (SELECT COUNT(*) FROM giao_dich_tho) AS dong_tho,
       (SELECT COUNT(*) FROM giao_dich_sach) AS dong_sach,
       (SELECT COUNT(*) FROM (SELECT 1 FROM giao_dich_tho GROUP BY ngay, ma_sku HAVING COUNT(*) > 1)) AS so_cap_trung;


-- BƯỚC 3. BẢNG SẠCH THỎA ĐẲNG THỨC TỒN KHO (kết quả mong đợi: 0 dòng lệch)
SELECT COUNT(*) AS so_dong_lech FROM (
  SELECT ton_cuoi_ngay - (LAG(ton_cuoi_ngay) OVER (PARTITION BY ma_sku ORDER BY ngay) + qty_in - qty_out) AS lech
  FROM giao_dich_sach) WHERE ABS(lech) > 0.5;


-- BƯỚC 4. NGÀY HẾT HÀNG: LƯỢNG XUẤT KHÔNG PHẢI NHU CẦU
-- Đề tài làm gì: ngày hết hàng, lượng xuất thấp hơn nhu cầu thật ("nhu cầu bị che"), nên bị loại khỏi huấn luyện.
-- Xem: qty_out (đã bán được) nhỏ hơn nhiều so với nhu_cau_that.
SELECT g.ngay, g.ma_sku, d.ten_sku, g.ton_cuoi_ngay, g.qty_out AS da_ban, n.nhu_cau AS nhu_cau_that
FROM giao_dich_sach g JOIN nhu_cau_that n USING (ngay, ma_sku) JOIN dm_sku d USING (ma_sku)
WHERE g.het_hang = 1 AND n.nhu_cau > g.qty_out ORDER BY g.ngay LIMIT 15;

SELECT COUNT(*) AS so_dong_het_hang, ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM giao_dich_sach), 2) AS phan_tram
FROM giao_dich_sach WHERE het_hang = 1;


-- BƯỚC 5. LỊCH SỰ KIỆN DÙNG LÀM ĐẶC TRƯNG
-- Đề tài làm gì: Tết, Trung thu theo âm lịch; cửa sổ ảnh hưởng trước – sau; bão không biết trước 28 ngày.
SELECT ten_su_kien, ngay, cua_so_truoc, cua_so_sau, biet_truoc_28_ngay
FROM lich_su_kien WHERE ten_su_kien IN ('tet', 'trung_thu') OR ten_su_kien LIKE 'bao_%' ORDER BY ngay;


-- BƯỚC 6. PHÂN NHÓM MÃ HÀNG ABC × XYZ (tính trên tập huấn luyện)
SELECT abc_train AS nhom_abc,
       SUM(xyz_train = 'X') AS X_on_dinh, SUM(xyz_train = 'Y') AS Y_dao_dong_vua, SUM(xyz_train = 'Z') AS Z_mua_vu
FROM phan_loai_sku GROUP BY abc_train ORDER BY abc_train;


-- BƯỚC 7. CÁC MÔ HÌNH ĐÃ THỬ VÀ MÔ HÌNH ĐƯỢC CHỌN
-- Xem: xếp hạng theo WMAPE trên tập kiểm tra (test); cột ghi_chu = 'DUOC CHON' là mô hình hệ thống đang dùng (ket_hop_v4).
-- Vì sao không lấy mô hình đứng đầu: mô hình được chọn bằng luật cố định trên tập validation2, TRƯỚC khi mở test
-- (phải giảm WMAPE >= 0,005 và |Bias| không tăng quá 1 điểm). Chọn theo test là nhìn trước đáp án.
-- Ghi nhận trung thực: trên test RNN, ket_hop_v5, ket_hop_nf, LSTM có WMAPE thấp hơn nhưng dự báo thiếu nhiều hơn (Bias cao hơn).
SELECT * FROM v_xep_hang_mo_hinh;
SELECT ma_mo_hinh, mo_ta FROM mo_hinh WHERE duoc_chon = 1;


-- BƯỚC 8. DỰ BÁO SO VỚI THỰC TẾ: MỨT TẾT TRƯỚC TẾT 2026
-- Đề tài làm gì: mỗi ngày dùng bản dự báo mới nhất lập trước ngày đó; kèm khoảng 80% và 95%.
SELECT ngay, ten_sku, du_bao, thuc_te, sai_so, thap_80, cao_80
FROM v_du_bao_chon WHERE ma_sku = 'SKU058' AND ngay BETWEEN '2026-01-15' AND '2026-02-20' ORDER BY ngay;


-- BƯỚC 9. DỰ BÁO 28 NGÀY CHƯA XẢY RA (tập "tuong_lai", không có thực tế để so)
SELECT ngay, ROUND(SUM(du_bao)) AS tong_du_bao_toan_kho
FROM du_bao WHERE tap = 'tuong_lai' GROUP BY ngay ORDER BY ngay;


-- BƯỚC 10. TỪ DỰ BÁO SANG THAM SỐ TỒN KHO (mức phục vụ 95%)
-- Xem: cùng một mã, mỗi chính sách cho tồn kho an toàn (SS), điểm đặt hàng (ROP), EOQ khác nhau.
SELECT t.ma_chinh_sach, t.ma_sku, d.ten_sku, ROUND(t.he_so_hieu_chinh, 3) AS he_so_hieu_chinh,
       ROUND(t.ss_tb) AS ss_tb, ROUND(t.rop_tb) AS rop_tb, ROUND(t.eoq_tb) AS eoq_tb
FROM tham_so_ton_kho t JOIN dm_sku d USING (ma_sku)
WHERE t.ma_sku = 'SKU001' AND t.muc_phuc_vu = 0.95;


-- BƯỚC 11. MÔ PHỎNG VẬN HÀNH KHO TỪNG NGÀY (mì Hảo Hảo, chính sách AI + hiệu chỉnh)
-- Xem: khi tồn kho chạm điểm đặt hàng (rop) thì có lần đặt (dat_hang); hàng về sau thời gian chờ (nhap).
SELECT ngay, ROUND(nhu_cau) AS nhu_cau, ROUND(xuat) AS xuat, ROUND(nhap) AS nhap, ROUND(ton_cuoi) AS ton_cuoi,
       ROUND(rop) AS rop, ROUND(dat_hang) AS dat_hang
FROM mo_phong_ngay WHERE ma_chinh_sach = 'cong_thuc_du_bao_ai_hc' AND ma_sku = 'SKU001'
  AND ngay BETWEEN '2025-12-01' AND '2026-01-15' ORDER BY ngay;


-- BƯỚC 12. SO SÁNH BỐN CHÍNH SÁCH (12 tháng kiểm tra, mức phục vụ 95%)
SELECT ma_chinh_sach, fill_rate_pt, so_ngay_sku_thieu, ton_tb_trieu_vnd, so_lan_nhap, chi_phi_lien_quan_trieu
FROM v_so_sanh_chinh_sach WHERE muc_phuc_vu = 0.95 ORDER BY chi_phi_lien_quan_trieu;


-- BƯỚC 13. THỬ ĐỘ NHẠY: HÀNG VỀ TRỄ, CHI PHÍ TĂNG
SELECT ma_kich_ban, nhom, ma_chinh_sach, fill_rate_pt, chi_phi_lien_quan_trieu
FROM v_do_nhay WHERE ma_chinh_sach = 'cong_thuc_du_bao_ai_hc' ORDER BY nhom, ma_kich_ban;


-- BƯỚC 14. NHẬT KÝ NẠP VÀ KIỂM TRA TOÀN VẸN
-- Xem: mỗi bảng một dòng nhật ký, trạng thái "thanh_cong"; kiểm tra khóa ngoại không trả dòng nào.
SELECT buoc, bang, bat_dau, ket_thuc, so_dong, trang_thai FROM nhat_ky_chay ORDER BY id;
SELECT * FROM pragma_foreign_key_check;
SELECT * FROM pragma_integrity_check;
