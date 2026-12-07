# KẾT LUẬN {-}

## 5.1. Kết quả đạt được {#muc:o5-1}
Đề tài đã xây dựng một quy trình hoàn chỉnh, từ dữ liệu xuất nhập tồn đến quyết định đặt hàng hằng ngày, và đánh giá quy trình trên hai bộ dữ liệu: số bán thật M5 (Walmart) và bộ mô phỏng nghiệp vụ kho hàng tiêu dùng Việt Nam. Đối chiếu với các mục tiêu ở phần Mở đầu:

- **Dữ liệu và tiền xử lý:** sửa 687 dòng lỗi theo đẳng thức tồn kho, không xóa nhầm đỉnh nhu cầu thật; nhận diện đủ 4.050/4.050 ngày hết hàng; lịch Tết, Trung thu theo âm lịch
- **Phân tích nhu cầu, phân loại:** ABC, XYZ, Syntetos–Boylan trên tập huấn luyện; hai bộ khác nhau rõ ở nhóm Z (40 mã so với 1 mã)
- **Mô hình dự báo:** so sánh trên cùng khung kiểm định 6 phương pháp mốc, hồi quy tuyến tính, Prophet, LightGBM, kết hợp, LSTM, RNN, TiDE, N-HiTS, TFT. Trên **số bán thật M5**, mô hình được chọn giảm WMAPE **13,8%** so với trung bình trượt (0,307 so với 0,356), Bias +3,1%. Trên bộ mô phỏng, mô hình giảm 54% so với Seasonal Naive và 39% so với trung bình trượt, Bias +3,0%, khoảng dự báo 80% và 95% đúng mức danh nghĩa
- **Tham số tồn kho:** SS tính từ sai số dự báo thực tế trong thời gian chờ hàng và độ dao động lead time; ROP theo dự báo; quy tắc lượng đặt chọn trên tập kiểm định (EOQ cho hàng ổn định, đặt đến mức cho hàng mùa vụ)
- **Mô phỏng và so sánh:** So với dự báo mốc dùng cùng công thức: chi phí liên quan giảm **35,3%** trên bộ mô phỏng nhưng chỉ **1,7%** trên M5. Trên bộ mô phỏng: Fill Rate 95,82%, tồn kho không cao hơn hiện trạng (−0,7%), số ngày-mã thiếu hàng giảm 53%
- **Đề xuất áp dụng:** Phần đề xuất áp dụng bên dưới, kèm hệ thống hỗ trợ quyết định (dashboard 6 màn, dữ liệu cho Power BI)

**Trả lời các câu hỏi nghiên cứu:**

- *Cải thiện dự báo bao nhiêu, ở nhóm hàng nào?* Trên số bán thật khoảng 14% so với trung bình trượt; lớn nhất ở hàng mùa vụ, theo sự kiện.
- *Yếu tố nào ảnh hưởng nhiều nhất?* Đặc điểm từng mã và mức bán gần đây; trong yếu tố lịch là Tết âm lịch, chu kỳ tuần, các dịp lễ có cửa sổ dài; khuyến mãi tăng bán mạnh mỗi lần (trung vị khoảng 50–60%) nhưng chiếm ít ngày.
- *Cải thiện tồn kho bao nhiêu?* Từ 1,7% (hàng chủ yếu bán đều) đến 35,3% (nhiều hàng mùa vụ) chi phí liên quan; khoảng 92% lợi ích trên bộ mô phỏng đến từ nhóm hàng mùa vụ.

**Kết luận chính:** trí tuệ nhân tạo có giá trị thực sự với kho tổng chủ yếu ở **hàng mùa vụ, hàng theo dịp lễ và sự kiện**; với hàng bán đều, trung bình trượt cập nhật mỗi tuần cộng tồn kho an toàn tính đúng đã gần tương đương. Cải thiện lớn nhất đến từ **quy trình**: số liệu mới nhất mỗi tuần, so theo âm lịch, quy tắc đặt riêng cho hàng mùa vụ, cập nhật tham số khi lead time đổi.

## 5.2. Đề xuất áp dụng cho kho tổng của chuỗi siêu thị {#muc:o5-2}
**Bước 1: Chuẩn hóa dữ liệu và quy trình cập nhật (tháng 1–2).**
- Ghi đủ năm cột mỗi mã mỗi ngày (ngày, mã, nhập, xuất, tồn cuối) và đánh dấu ngày hết hàng.
- Lập lịch sự kiện biết trước cho 28 ngày tới (lễ, Tết, khuyến mãi, sale sàn).
- Cập nhật lead time thực tế từng nhà cung cấp hằng tháng (mục @muc:o4-7-6: không cập nhật khi lead time dài thêm 2 ngày làm chi phí tăng 59%).

**Bước 2: Áp dụng cho hàng mùa vụ và hàng theo dịp trước (tháng 2–4)**, nơi lợi ích lớn nhất: mô hình có lịch lễ (LightGBM kết hợp Prophet), đặt đến mức thay vì EOQ, hàng chỉ bán một dịp thì cân nhắc newsvendor; dừng đặt khi hàng sẽ về sau mùa.

**Bước 3: Mở rộng cho nhóm A ổn định, rồi B và C (sau 3 tháng):** SS/ROP với dự báo cập nhật mỗi tuần, có thể bắt đầu bằng trung bình trượt; tự động hóa đề xuất cho nhóm A-X trước, người lập kế hoạch duyệt.

**Bước 4: Vận hành và theo dõi:** mỗi tuần cập nhật dữ liệu, dự báo lại, duyệt đơn trên màn "Hôm nay"; mỗi quý so sánh lại mô hình theo đúng luật; gom đơn theo nhà cung cấp sau khi đo chi phí chung thực tế của một phiếu.

**Điều kiện:** dữ liệu tồn kho đáng tin, lịch khuyến mãi gửi trước ít nhất 28 ngày, một người phụ trách cập nhật tham số; lợi ích thực tế phải đo lại trên dữ liệu của chính kho, các con số trong đồ án chỉ cho biết **hướng** và **nhóm hàng nên ưu tiên**.

## 5.3. Hạn chế {#muc:o5-3}
- **Không có số liệu của một kho Việt Nam cụ thể:** M5 là số bán thật của Mỹ (2011–2016), bộ mô phỏng không phải số thật; tồn kho, lead time, chi phí, nhà cung cấp của kho dựng từ M5 là giả định. Các con số trong đồ án vì vậy là kết quả của quy trình trên hai bộ dữ liệu, không phải hiệu quả dự kiến của một kho cụ thể.
- **Bộ mô phỏng có lợi thế cho mô hình** (nhu cầu sinh từ chính lịch mà mô hình biết), trong khi "hiện trạng" lại mạnh hơn thực tế; hai sai lệch ngược chiều, không đo được chính xác.
- **M5 không có cờ hết hàng**, nên không tách được nhu cầu bị che.
- **Mô phỏng tồn kho** giả định mất bán khi hết hàng, chưa xét gom đủ xe, chiết khấu theo số lượng, sức chứa từng khu vực.
- **Một số quyết định trông "kém" trên tập kiểm tra** (giữ mô hình kết hợp thay vì RNN, giữ chính sách có hiệu chỉnh) vì đã chọn theo tập kiểm định.
- **Chưa có cảnh báo sớm khi dự báo bắt đầu lệch** (thử nghiệm không đạt luật).
- **Giải thích theo yếu tố** chỉ có cho LightGBM và Prophet; mô hình chưa phân biệt tốt mã nào tăng mạnh khi khuyến mãi (tương quan thứ hạng 0,39).
- **Dashboard chưa nối với hệ thống quản lý kho thật**; quyết định duyệt đơn chỉ giữ trong phiên.

## 5.4. Hướng phát triển {#muc:o5-4}
- **Áp dụng trên dữ liệu thật của một kho Việt Nam:** thay dữ liệu đầu vào (giữ cấu trúc cột), chạy lại bằng một lệnh, đo lại lợi ích theo nhóm hàng.
- **Chính sách riêng cho hàng mùa vụ:** newsvendor có cập nhật giữa mùa, tính hạn sử dụng và trả hàng nhà cung cấp.
- **Thông tin bên ngoài** (bão, thời tiết) và **cảnh báo lệch dự báo** khi có đủ lịch sử để học.
- **Tồn kho an toàn theo phân vị thực nghiệm** của sai số, nhất là cho hàng mùa vụ.
- **Kết nối WMS/ERP:** đọc dữ liệu tự động, đẩy phiếu đã duyệt sang mua hàng, học từ điều chỉnh của người lập kế hoạch.
- **Phiên livestream:** cần dữ liệu phiên thật để kiểm chứng.

## Tổng kết

Đề tài đã xây dựng quy trình từ dữ liệu xuất nhập tồn đến đề xuất đặt hàng hằng ngày, kiểm chứng trên cả số bán thật lẫn dữ liệu mô phỏng. Mô hình trí tuệ nhân tạo dự báo chính xác hơn phương pháp đơn giản trên số bán thật (khoảng 14%), nhưng giá trị với tồn kho lớn ở hàng mùa vụ, nhỏ ở hàng bán đều; khi áp dụng, kho nên bắt đầu từ nhóm hàng mùa vụ và đo lại lợi ích trên dữ liệu của chính mình.
