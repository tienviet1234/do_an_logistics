-- =====================================================================================
-- SO SÁNH HAI BỘ DỮ LIỆU: MÔ PHỎNG (data/kho_hang.db) và M5 THẬT (du_lieu_nguon/m5_kho/data/kho_hang.db)
-- Hai CSDL có CÙNG cấu trúc 21 bảng (cùng database/schema.sql), nên đặt cạnh nhau được trong một câu truy vấn.
-- Mở bằng MO_CSDL_SO_SANH.cmd: CSDL mô phỏng mở CHỈ ĐỌC, câu ATTACH dưới đây gắn thêm CSDL M5 với tên "m5".
-- Cách chạy: BÔI ĐEN một câu rồi bấm Ctrl + Return. Chạy câu ATTACH trước tiên (lúc mở, chương trình đã tự chạy cả tệp một lần).
-- Bảng của M5 xem ở thẻ Browse Data: chọn bảng có tiền tố "m5." (ví dụ m5.giao_dich_sach).
-- =====================================================================================

ATTACH DATABASE 'du_lieu_nguon/m5_kho/data/kho_hang.db' AS m5;


-- SS1. QUY MÔ: cùng 121 mã, khác thời gian và nguồn
SELECT 'Mô phỏng' AS bo,
       (SELECT COUNT(*) FROM main.dm_sku) AS so_ma,
       (SELECT MIN(ngay) || ' → ' || MAX(ngay) FROM main.giao_dich_sach) AS thoi_gian,
       (SELECT COUNT(DISTINCT ngay) FROM main.giao_dich_sach) AS so_ngay,
       (SELECT COUNT(*) FROM main.giao_dich_sach) AS so_dong,
       (SELECT COUNT(*) FROM main.dm_nha_cung_cap) AS nha_cung_cap,
       (SELECT COUNT(*) FROM main.lich_khuyen_mai) AS dot_khuyen_mai,
       (SELECT ma_sku || ' – ' || ten_sku FROM main.dm_sku ORDER BY ma_sku LIMIT 1) AS vi_du_ma
UNION ALL
SELECT 'M5 (số bán thật Walmart)',
       (SELECT COUNT(*) FROM m5.dm_sku),
       (SELECT MIN(ngay) || ' → ' || MAX(ngay) FROM m5.giao_dich_sach),
       (SELECT COUNT(DISTINCT ngay) FROM m5.giao_dich_sach),
       (SELECT COUNT(*) FROM m5.giao_dich_sach),
       (SELECT COUNT(*) FROM m5.dm_nha_cung_cap),
       (SELECT COUNT(*) FROM m5.lich_khuyen_mai),
       (SELECT ma_sku || ' – ' || ten_sku FROM m5.dm_sku ORDER BY ma_sku LIMIT 1);
-- Nói: M5 có tên hàng bị ẩn (tên = mã); nhà cung cấp = phòng ban (giả định); khuyến mãi suy từ giá giảm.


-- SS2. LÀM SẠCH: bộ mô phỏng có lỗi cài sẵn và được sửa; M5 GIỮ NGUYÊN số bán (0 dòng sửa)
SELECT 'Mô phỏng' AS bo, (SELECT COUNT(*) FROM main.giao_dich_tho) AS dong_tho, (SELECT COUNT(*) FROM main.giao_dich_sach) AS dong_sach,
       (SELECT COUNT(*) FROM main.nhat_ky_sua_loi) AS dong_da_sua, (SELECT SUM(la_ngay_nghi) FROM main.giao_dich_sach) AS dong_ngay_nghi,
       (SELECT SUM(het_hang) FROM main.giao_dich_sach) AS dong_khong_cham, 'ngày hết hàng (nhu cầu bị che)' AS dong_khong_cham_la
UNION ALL
SELECT 'M5', (SELECT COUNT(*) FROM m5.giao_dich_tho), (SELECT COUNT(*) FROM m5.giao_dich_sach),
       (SELECT COUNT(*) FROM m5.nhat_ky_sua_loi), (SELECT SUM(la_ngay_nghi) FROM m5.giao_dich_sach),
       (SELECT SUM(het_hang) FROM m5.giao_dich_sach), 'ngày trước khi mã lên kệ (M5 không có cờ hết hàng)';


-- SS3. QUY MÔ BÁN MỖI MÃ: M5 bán nhỏ và rời rạc hơn nhiều
SELECT bo, COUNT(*) AS so_ma, ROUND(AVG(tb), 1) AS ban_tb_ngay_moi_ma, ROUND(MIN(tb), 1) AS ma_ban_it_nhat,
       ROUND(MAX(tb), 1) AS ma_ban_nhieu_nhat, ROUND(100.0 * SUM(so_ngay_0) / SUM(so_ngay), 1) AS phan_tram_ngay_ban_0
FROM (
  SELECT 'Mô phỏng' AS bo, ma_sku, AVG(qty_out) AS tb, SUM(qty_out = 0) AS so_ngay_0, COUNT(*) AS so_ngay
  FROM main.giao_dich_sach WHERE la_ngay_nghi = 0 AND het_hang = 0 GROUP BY ma_sku
  UNION ALL
  SELECT 'M5', ma_sku, AVG(qty_out), SUM(qty_out = 0), COUNT(*)
  FROM m5.giao_dich_sach WHERE la_ngay_nghi = 0 AND het_hang = 0 GROUP BY ma_sku)
GROUP BY bo;


-- SS4. CHU KỲ TUẦN NGƯỢC NHAU: hệ số = số bán trung bình của thứ đó / trung bình mọi ngày mở cửa
-- Mô phỏng (kho tổng) thấp nhất Chủ nhật; M5 (số bán ở cửa hàng) cao nhất cuối tuần.
WITH ngay AS (
  SELECT 'Mô phỏng' AS bo, ngay, SUM(qty_out) AS tong FROM main.giao_dich_sach WHERE la_ngay_nghi = 0 GROUP BY ngay
  UNION ALL
  SELECT 'M5', ngay, SUM(qty_out) FROM m5.giao_dich_sach WHERE la_ngay_nghi = 0 GROUP BY ngay),
he_so AS (
  SELECT bo, CAST(strftime('%w', ngay) AS INTEGER) AS thu, AVG(tong) / (SELECT AVG(tong) FROM ngay n2 WHERE n2.bo = ngay.bo) AS hs
  FROM ngay GROUP BY bo, thu)
SELECT bo,
       ROUND(MAX(CASE thu WHEN 1 THEN hs END), 2) AS thu_2, ROUND(MAX(CASE thu WHEN 2 THEN hs END), 2) AS thu_3,
       ROUND(MAX(CASE thu WHEN 3 THEN hs END), 2) AS thu_4, ROUND(MAX(CASE thu WHEN 4 THEN hs END), 2) AS thu_5,
       ROUND(MAX(CASE thu WHEN 5 THEN hs END), 2) AS thu_6, ROUND(MAX(CASE thu WHEN 6 THEN hs END), 2) AS thu_7,
       ROUND(MAX(CASE thu WHEN 0 THEN hs END), 2) AS chu_nhat
FROM he_so GROUP BY bo;


-- SS5. PHÂN NHÓM ABC × XYZ: khác biệt lớn nhất là nhóm Z (mùa vụ mạnh)
SELECT 'Mô phỏng' AS bo, SUM(xyz_train = 'X') AS X_on_dinh, SUM(xyz_train = 'Y') AS Y_dao_dong_vua, SUM(xyz_train = 'Z') AS Z_mua_vu
FROM main.phan_loai_sku
UNION ALL
SELECT 'M5', SUM(xyz_train = 'X'), SUM(xyz_train = 'Y'), SUM(xyz_train = 'Z') FROM m5.phan_loai_sku;


-- SS6. MÔ HÌNH DỰ BÁO: xếp hạng WMAPE trên tập kiểm tra của từng bộ, mô hình được chọn ghi "DUOC CHON"
-- Mỗi bộ chọn mô hình bằng cùng một luật trên validation2 của chính nó; tập kiểm tra chỉ dùng một lần.
SELECT 'Mô phỏng' AS bo, ma_mo_hinh, wmape, bias_phan_tram, ghi_chu FROM main.v_xep_hang_mo_hinh
UNION ALL
SELECT 'M5', ma_mo_hinh, wmape, bias_phan_tram, ghi_chu FROM m5.v_xep_hang_mo_hinh;


-- SS7. TỒN KHO 12 THÁNG KIỂM TRA, MỨC PHỤC VỤ 95%: bốn chính sách trên mỗi bộ
-- Tiền của hai bộ không so trực tiếp (M5 quy đổi 25.000 đ/USD, chi phí giả định); so TƯƠNG ĐỐI trong từng bộ.
SELECT 'Mô phỏng' AS bo, ma_chinh_sach, fill_rate_pt, so_ngay_sku_thieu, ton_tb_trieu_vnd, chi_phi_lien_quan_trieu
FROM main.v_so_sanh_chinh_sach WHERE muc_phuc_vu = 0.95
UNION ALL
SELECT 'M5', ma_chinh_sach, fill_rate_pt, so_ngay_sku_thieu, ton_tb_trieu_vnd, chi_phi_lien_quan_trieu
FROM m5.v_so_sanh_chinh_sach WHERE muc_phuc_vu = 0.95
ORDER BY bo DESC, chi_phi_lien_quan_trieu;


-- SS8. KẾT LUẬN CHÍNH: AI giảm chi phí liên quan bao nhiêu so với dự báo mốc (cùng công thức tồn kho)
-- Trên bộ mô phỏng giảm mạnh; trên số bán thật M5 gần như không giảm. Đây là lý do kết quả dự báo chính báo trên M5.
SELECT bo,
       ROUND(MAX(CASE ma_chinh_sach WHEN 'cong_thuc_du_bao_moc' THEN chi_phi_lien_quan_trieu END), 1) AS chi_phi_du_bao_moc,
       ROUND(MAX(CASE ma_chinh_sach WHEN 'cong_thuc_du_bao_ai_hc' THEN chi_phi_lien_quan_trieu END), 1) AS chi_phi_ai_hieu_chinh,
       ROUND(100.0 * (1 - MAX(CASE ma_chinh_sach WHEN 'cong_thuc_du_bao_ai_hc' THEN chi_phi_lien_quan_trieu END)
                        / MAX(CASE ma_chinh_sach WHEN 'cong_thuc_du_bao_moc' THEN chi_phi_lien_quan_trieu END)), 1) AS ai_giam_phan_tram
FROM (SELECT 'Mô phỏng' AS bo, ma_chinh_sach, chi_phi_lien_quan_trieu FROM main.v_so_sanh_chinh_sach WHERE muc_phuc_vu = 0.95
      UNION ALL
      SELECT 'M5', ma_chinh_sach, chi_phi_lien_quan_trieu FROM m5.v_so_sanh_chinh_sach WHERE muc_phuc_vu = 0.95)
GROUP BY bo ORDER BY bo DESC;


-- SS9. NHÌN TẬN MẮT MỘT MÃ M5: số bán thật 10 cửa hàng cộng lại, dự báo của mô hình được chọn
SELECT ngay, ma_sku, du_bao, thuc_te, sai_so, thap_80, cao_80
FROM m5.v_du_bao_chon
WHERE ma_sku = (SELECT ma_sku FROM m5.phan_loai_sku WHERE abc_train = 'A' ORDER BY ma_sku LIMIT 1)
ORDER BY ngay LIMIT 28;
