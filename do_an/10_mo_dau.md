# MỞ ĐẦU {-}

## 1. Lý do và mục đích thực hiện đề tài

Tồn kho là một trong những khoản mục chi phí lớn của hoạt động logistics: giữ quá nhiều thì tăng chi phí lưu kho, vốn và rủi ro tồn đọng; giữ quá ít thì hết hàng, mất doanh thu. Theo Báo cáo Logistics Việt Nam 2024 của Bộ Công Thương, dẫn số liệu của Hiệp hội Doanh nghiệp dịch vụ Logistics Việt Nam (VLA), chi phí logistics tại Việt Nam năm 2023 vẫn chiếm khoảng 16,8% GDP, cao hơn mức trung bình 10–11% của các nước phát triển (Bộ Công Thương, 2024, tr. 93).

Mọi quyết định tồn kho, từ đặt bao nhiêu, đặt khi nào đến giữ bao nhiêu hàng dự phòng, đều bắt đầu từ một con số dự báo nhu cầu. Cũng theo báo cáo này, khảo sát của Hiệp hội Thương mại điện tử Việt Nam (VECOM) công bố tháng 2/2024 cho thấy 58% doanh nghiệp thương mại đã dùng công cụ phân tích dữ liệu lớn và trí tuệ nhân tạo để dự báo nhu cầu, tăng từ 41% năm 2021 (Bộ Công Thương, 2024, tr. 94). Khoảng bốn trên mười doanh nghiệp còn lại vẫn dự báo theo kinh nghiệm hoặc phép tính đơn giản trên bảng tính, khó xử lý các đặc điểm của nhu cầu hàng tiêu dùng tại Việt Nam:

- **Mùa vụ mạnh và lệch lịch:** Tết Nguyên đán và Tết Trung thu theo âm lịch nên thay đổi ngày dương lịch mỗi năm; nhiều mặt hàng chỉ bán trong một mùa ngắn.
- **Nhiều sự kiện tác động:** ngày lễ, khuyến mãi, các đợt sale lớn của sàn thương mại điện tử (11.11, 12.12, Black Friday).
- **Cú sốc khó lường:** bão lũ làm nhu cầu nhu yếu phẩm tăng vọt và gián đoạn giao hàng (ví dụ bão Yagi tháng 9/2024).
- **Dữ liệu bán hàng bị "che":** ngày hết hàng, lượng xuất thấp hơn nhu cầu thật, dùng thẳng sẽ dự báo thấp.

Các phương pháp trí tuệ nhân tạo và học máy, như Prophet hay các mô hình cây quyết định tăng cường (LightGBM), có khả năng đưa lịch lễ, khuyến mãi và nhiều yếu tố khác vào dự báo. Tuy nhiên, mô hình phức tạp không mặc nhiên tốt hơn phương pháp đơn giản; lợi ích thực tế chỉ được chứng minh khi so sánh công bằng với các phương pháp mốc và khi dự báo được chuyển thành quyết định tồn kho cụ thể (Makridakis, Spiliotis và Assimakopoulos, 2020; 2022; Syntetos, Boylan và Disney, 2009).

Vì vậy, **mục đích** của đề tài là xây dựng một hệ thống phần mềm hoàn chỉnh, đi từ dữ liệu xuất nhập tồn đến dự báo, tham số tồn kho, đề xuất đơn đặt hàng hằng ngày và đánh giá hiệu quả bằng mô phỏng; đồng thời trả lời trung thực câu hỏi: trí tuệ nhân tạo giúp được bao nhiêu, ở nhóm hàng nào, và khi nào không giúp được.

## 2. Mục tiêu của đề tài

### Mục tiêu tổng quát

Xây dựng và đánh giá một hệ thống ứng dụng trí tuệ nhân tạo để dự báo nhu cầu theo ngày cho từng mã hàng (SKU) tại kho phân phối hàng tiêu dùng, từ đó xác định các tham số tồn kho, đề xuất quyết định đặt hàng và chứng minh mức cải thiện so với cách lập kế hoạch hiện có.

### Mục tiêu cụ thể

- Xây dựng dữ liệu đầu vào và tiền xử lý: làm sạch, nhận diện ngày hết hàng, lịch các yếu tố tác động (lễ, khuyến mãi, sale, bão lũ).
- Phân tích đặc điểm nhu cầu, phân loại mã hàng theo ABC, XYZ và mức độ bán rời rạc.
- Xây dựng và so sánh mô hình mốc (Naive, trung bình trượt, ETS, ARIMA, Croston/TSB), mô hình trí tuệ nhân tạo (Prophet, LightGBM, LSTM, RNN, TiDE, N-HiTS, TFT) và kết hợp, trên cùng khung đánh giá theo thời gian với luật chọn ghi trước.
- Xác định lượng đặt hàng (EOQ hoặc đặt đến mức), tồn kho an toàn và điểm đặt hàng lại cho từng mã.
- Mô phỏng, so sánh chính sách tồn kho dựa trên dự báo với chính sách hiện có qua Fill Rate, số ngày hết hàng, tồn kho bình quân, số ngày tồn, chi phí đặt, lưu kho và lợi nhuận mất.
- Thiết kế cơ sở dữ liệu và xây dựng công cụ hỗ trợ quyết định (dashboard) cho người lập kế hoạch kho; xuất dữ liệu cho Power BI.
- Bảo đảm hệ thống chạy lại được từ đầu và ra đúng kết quả; đề xuất cách áp dụng cho doanh nghiệp.

**Chỉ tiêu đánh giá** (cần giảng viên duyệt): mô hình được chọn giảm sai số dự báo (WMAPE) ít nhất 20% so với Seasonal Naive và thắng mô hình mốc tốt nhất; chính sách tồn kho đề xuất đạt Fill Rate từ 95% trở lên mà không làm tăng tồn kho bình quân so với hiện trạng. Hai điều kiện đi cùng nhau để loại trường hợp đạt Fill Rate cao chỉ nhờ giữ thêm hàng, hoặc giảm tồn kho bằng cách chấp nhận hết hàng nhiều hơn. Các chỉ tiêu được đối chiếu lại ở phần đánh giá của Chương 5.

### Câu hỏi nghiên cứu

- Mô hình trí tuệ nhân tạo cải thiện độ chính xác dự báo bao nhiêu so với các phương pháp đơn giản, và cải thiện ở nhóm mã hàng nào?
- Các yếu tố nào (ngày lễ, khuyến mãi, mùa vụ, thứ trong tuần...) ảnh hưởng nhiều nhất đến nhu cầu?
- Khi chuyển dự báo thành chính sách tồn kho, mức cải thiện về tỷ lệ đáp ứng, lượng tồn kho và chi phí là bao nhiêu, và kết quả có giữ được trên số bán thật không?

## 3. Đối tượng và phạm vi nghiên cứu

### Đối tượng nghiên cứu

Dự báo nhu cầu và quản lý tồn kho theo mã hàng tại kho phân phối hàng tiêu dùng nhanh; mô hình chuỗi thời gian, học máy; phần mềm hỗ trợ lập kế hoạch đặt hàng.

### Phạm vi nghiên cứu

- **Không gian:** bài toán kho tổng của chuỗi siêu thị nói chung, không gắn với một đơn vị cụ thể. Bộ dữ liệu mô phỏng lấy bối cảnh miền Bắc Việt Nam; bộ M5 là số bán tại Mỹ.
- **Thời gian dữ liệu:** theo ngày. Bộ M5 từ 29/01/2011 đến 22/05/2016; bộ mô phỏng 36 tháng, từ 01/10/2023 đến 30/09/2026.
- **Mặt hàng:** mỗi bộ 121 mã. Bộ mô phỏng 17 nhóm, 14 nhà cung cấp, giao hàng 1–15 ngày; bộ M5 gồm thực phẩm, gia dụng, hàng sở thích (tên hàng bị ẩn).
- **Dữ liệu:** không dùng số liệu của một đơn vị cụ thể. **Bộ M5** (số bán thật của Walmart, cộng 10 cửa hàng thành một kho tổng) là cơ sở chính để đánh giá dự báo; tồn kho, chi phí, thời gian giao hàng là giả định. **Bộ mô phỏng** minh họa các nghiệp vụ M5 không có (mùa vụ Việt Nam, lễ, khuyến mãi, bão lũ theo ngày thật, hết hàng, lỗi nhập liệu); mức tác động là giả định. Hệ thống thay được bằng dữ liệu thật nếu giữ nguyên cấu trúc cột.
- **Nội dung:** dự báo nhu cầu với tầm 28 ngày; tham số tồn kho theo mô hình điểm đặt hàng (EOQ, SS, ROP); hệ thống chạy trên một máy tính, một kho; không nghiên cứu bài toán định tuyến vận tải, bố trí mặt bằng kho và tích hợp với hệ thống ERP của doanh nghiệp. Hệ thống là công cụ hỗ trợ: người lập kế hoạch vẫn là người quyết định cuối cùng.

## 4. Phương pháp nghiên cứu

- **Nghiên cứu tài liệu** về quản lý tồn kho, dự báo chuỗi thời gian và học máy (Chương 1).
- **Xây dựng và xử lý dữ liệu:** dựng kho từ số bán M5 và mô phỏng bằng Python; làm sạch theo đẳng thức tồn kho, nhận diện ngày hết hàng (Chương 2).
- **Phân tích và thiết kế hệ thống:** use case, luồng dữ liệu, sơ đồ thực thể – liên kết, luồng xử lý từng chức năng (Chương 3).
- **Mô hình hóa dự báo và đánh giá theo thời gian:** kiểm định cuốn chiếu, chỉ dùng thông tin biết trước, chọn mô hình theo luật ghi trước, tập kiểm tra dùng một lần (Chương 4).
- **Mô hình tồn kho và mô phỏng** 12 tháng để so sánh chính sách, thử độ nhạy (Chương 4).
- **Kiểm thử và kiểm chứng:** kiểm thử tự động, thử giao diện bằng thao tác thật, chạy lại toàn bộ trên bản sạch (Chương 5).

## 5. Ý nghĩa của đề tài

- **Ý nghĩa khoa học:** quy trình đánh giá công bằng giữa trí tuệ nhân tạo và phương pháp truyền thống, có xử lý nhu cầu bị che, rò rỉ thông tin tương lai, luật chọn ghi trước, báo cả kết quả âm tính.
- **Ý nghĩa thực tiễn:** hệ thống áp dụng được cho kho phân phối khi có dữ liệu thật; chỉ ra nhóm hàng nên ưu tiên mô hình nâng cao.

## 6. Cấu trúc của đồ án

Ngoài phần Mở đầu, Kết luận, Tài liệu tham khảo và Phụ lục, đồ án gồm 5 chương:

- **Chương 1. Tổng quan và cơ sở lý thuyết:** tồn kho, dự báo, đánh giá dự báo.
- **Chương 2. Mô tả bài toán và dữ liệu:** bài toán, hai bộ dữ liệu, tiền xử lý.
- **Chương 3. Phân tích và thiết kế hệ thống:** kiến trúc, use case, cơ sở dữ liệu, luồng xử lý.
- **Chương 4. Xây dựng mô hình dự báo và chính sách tồn kho:** mô hình, tồn kho, bài học.
- **Chương 5. Triển khai và đánh giá hệ thống:** dashboard hỗ trợ quyết định, dữ liệu cho Power BI, kiểm thử, chạy lại toàn bộ và đánh giá theo chỉ tiêu đã đặt.
