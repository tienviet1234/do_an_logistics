# PHỤ LỤC 2. KẾT QUẢ ĐẦY ĐỦ CÁC MÔ HÌNH TRÊN TẬP KIỂM TRA {-}

Bảng dưới gồm mọi mô hình đã chạy trên tập kiểm tra của bộ mô phỏng, xếp theo WMAPE tăng dần, đọc từ tệp `reports/bang_so_sanh_test.csv` mỗi lần dựng đồ án. Mô hình được dùng trong hệ thống là `ket_hop_v4`; các mô hình có WMAPE thấp hơn không được chọn vì không đạt luật trên tập kiểm định (mục @muc:o4-5-6). Bias dương là dự báo thấp hơn thực tế; ARIMA chỉ chạy cho 28 mã nhóm A nên chỉ có cột nhóm A.

{{BANG_MO_HINH}}

Cách đọc các cột:

- **WMAPE ngày, WMAPE tuần:** tổng sai số tuyệt đối chia tổng thực tế, tính trên từng ngày và trên tổng từng tuần; WMAPE tuần nhỏ hơn vì sai lệch giữa các ngày trong tuần bù trừ nhau.
- **Nhóm A, X, Y, Z:** WMAPE chỉ tính trên các mã thuộc nhóm đó. Cột Z là nơi các mô hình chênh nhau nhiều nhất, vì hàng mùa vụ khó dự báo nhất.
- **Dấu "—":** mô hình không chạy cho nhóm đó.

Thứ tự trong bảng là thứ tự trên tập kiểm tra, chỉ để báo cáo; mô hình được chọn theo thứ tự trên tập kiểm định (Chương 4).
