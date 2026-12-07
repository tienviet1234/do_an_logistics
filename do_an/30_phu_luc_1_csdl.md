# PHỤ LỤC 1. CẤU TRÚC CHI TIẾT CƠ SỞ DỮ LIỆU {-}

Bảng dưới liệt kê đầy đủ các cột của 21 bảng, đọc trực tiếp từ tệp định nghĩa `database/schema.sql` mỗi lần dựng đồ án (PK: khóa chính, FK: khóa ngoại, kèm bảng được tham chiếu), kèm ý nghĩa từng cột bằng lời thường và đơn vị. Ý nghĩa lấy từ tệp `src/chu_giai_csdl.py`; chương trình kiểm thử báo lỗi nếu lược đồ có cột mới mà chưa được giải thích.

{{BANG_CSDL}}

Ngoài 21 bảng, cơ sở dữ liệu có năm khung nhìn (view). Khung nhìn không chứa dữ liệu riêng mà đọc lại các bảng trên mỗi lần truy vấn, nên luôn khớp với dữ liệu đã nạp:

- `v_giao_dich`: giao dịch sạch kèm tên hàng, nhóm hàng và cờ khuyến mãi (bằng 1 khi ngày đó nằm trong một đợt khuyến mãi của mã).
- `v_du_bao_chon`: dự báo trên tập kiểm tra của mô hình được chọn, đặt cạnh thực tế, kèm sai số và khoảng 80%, 95%. Mô hình cập nhật mỗi tuần nên một ngày có dự báo từ nhiều mốc; khung nhìn chỉ lấy bản lập gần ngày đó nhất để cộng không bị đếm trùng.
- `v_xep_hang_mo_hinh`: xếp hạng mô hình trên tập kiểm tra theo WMAPE, kèm WMAPE tuần, Bias (%), WMAPE nhóm mùa vụ Z và dấu mô hình được chọn.
- `v_so_sanh_chinh_sach`: cộng kết quả 12 tháng của mọi mã theo chính sách và mức phục vụ thành Fill Rate, số ngày-mã thiếu, tồn kho bình quân, số lần nhập, chi phí đặt, chi phí lưu kho, lợi nhuận mất và chi phí liên quan (triệu đồng); dùng cho bảng trước – sau trên dashboard.
- `v_do_nhay`: cùng các chỉ số đó, tính theo từng kịch bản thử độ nhạy và từng chính sách.

Các câu truy vấn mẫu theo hành trình của dữ liệu nằm trong tệp `database/truy_van_trinh_bay.sql`, chạy ở chế độ chỉ đọc.
