# MỞ ĐẦU {-}

## 1. Lý do và mục đích thực hiện đề tài

Tồn kho là một trong những khoản mục chi phí lớn của hoạt động logistics. Giữ quá nhiều hàng làm tăng chi phí lưu kho, chi phí vốn và rủi ro hàng tồn đọng, hư hỏng, lỗi thời. Giữ quá ít hàng dẫn đến hết hàng, mất doanh thu và giảm mức độ hài lòng của khách hàng. Theo Báo cáo Logistics Việt Nam 2024 của Bộ Công Thương, dẫn số liệu của Hiệp hội Doanh nghiệp dịch vụ Logistics Việt Nam (VLA), chi phí logistics tại Việt Nam năm 2023 vẫn chiếm khoảng 16,8% GDP, cao hơn mức trung bình 10–11% của các nước phát triển (Bộ Công Thương, 2024, tr. 93).

Mọi quyết định tồn kho, từ đặt bao nhiêu, đặt khi nào đến giữ bao nhiêu hàng dự phòng, đều bắt đầu từ một con số dự báo nhu cầu. Cũng theo báo cáo này, khảo sát của Hiệp hội Thương mại điện tử Việt Nam (VECOM) công bố tháng 2/2024 cho thấy 58% doanh nghiệp thương mại đã dùng công cụ phân tích dữ liệu lớn và trí tuệ nhân tạo để dự báo nhu cầu, tăng từ 41% năm 2021 (Bộ Công Thương, 2024, tr. 94). Như vậy vẫn còn khoảng bốn trên mười doanh nghiệp thương mại chưa dùng các công cụ này; ở đó, dự báo dựa vào kinh nghiệm của người lập kế hoạch hoặc các phép tính đơn giản trên bảng tính. Cách làm này khó xử lý các đặc điểm phổ biến của nhu cầu hàng tiêu dùng tại Việt Nam:

- **Mùa vụ mạnh và lệch lịch:** Tết Nguyên đán và Tết Trung thu theo âm lịch nên thay đổi ngày dương lịch mỗi năm; nhiều mặt hàng chỉ bán trong một mùa ngắn.
- **Nhiều sự kiện tác động:** ngày lễ, khuyến mãi, các đợt sale lớn của sàn thương mại điện tử (11.11, 12.12, Black Friday).
- **Cú sốc khó lường:** bão lũ làm nhu cầu nhu yếu phẩm tăng vọt trước và sau bão, đồng thời làm gián đoạn giao hàng (ví dụ bão số 3 Yagi tháng 9/2024).
- **Dữ liệu bán hàng bị "che":** những ngày hết hàng, lượng xuất kho thấp hơn nhu cầu thật; dùng trực tiếp số liệu này để dự báo sẽ dẫn đến dự báo thấp và tiếp tục hết hàng.

Các phương pháp trí tuệ nhân tạo và học máy, như Prophet hay các mô hình cây quyết định tăng cường (LightGBM), có khả năng đưa lịch lễ, khuyến mãi và nhiều yếu tố khác vào dự báo. Tuy nhiên, mô hình phức tạp không mặc nhiên tốt hơn phương pháp đơn giản; lợi ích thực tế chỉ được chứng minh khi so sánh công bằng với các phương pháp mốc và khi dự báo được chuyển thành quyết định tồn kho cụ thể (Makridakis, Spiliotis và Assimakopoulos, 2020; 2022; Syntetos, Boylan và Disney, 2009).

Vì vậy, **mục đích** của đề tài là xây dựng một hệ thống phần mềm hoàn chỉnh, đi từ dữ liệu xuất nhập tồn đến dự báo, tham số tồn kho, đề xuất đơn đặt hàng hằng ngày và đánh giá hiệu quả bằng mô phỏng; đồng thời trả lời trung thực câu hỏi: trí tuệ nhân tạo giúp được bao nhiêu, ở nhóm hàng nào, và khi nào không giúp được.

## 2. Mục tiêu của đề tài

### Mục tiêu tổng quát

Xây dựng và đánh giá một hệ thống ứng dụng trí tuệ nhân tạo để dự báo nhu cầu theo ngày cho từng mã hàng (SKU) tại kho phân phối hàng tiêu dùng, từ đó xác định các tham số tồn kho, đề xuất quyết định đặt hàng và chứng minh mức cải thiện so với cách lập kế hoạch hiện có.

### Mục tiêu cụ thể

1. Xây dựng bộ dữ liệu đầu vào và quy trình tiền xử lý: làm sạch dữ liệu xuất nhập tồn, nhận diện ngày hết hàng, xây dựng lịch các yếu tố tác động đến nhu cầu (ngày lễ, khuyến mãi, sale, bão lũ).
2. Phân tích đặc điểm nhu cầu và phân loại mã hàng theo ABC, XYZ và mức độ bán rời rạc.
3. Xây dựng và so sánh các mô hình dự báo: nhóm mô hình mốc (Naive, trung bình trượt, ETS, ARIMA, Croston/TSB), nhóm mô hình trí tuệ nhân tạo (Prophet, LightGBM, học sâu LSTM, RNN, TiDE, N-HiTS, TFT) và các phương án kết hợp, trên cùng một khung đánh giá theo thời gian, với luật chọn mô hình ghi trước.
4. Từ kết quả dự báo, xác định lượng đặt hàng (EOQ hoặc đặt đến mức), tồn kho an toàn (Safety Stock) và điểm đặt hàng lại (Reorder Point) cho từng mã hàng.
5. Mô phỏng và so sánh chính sách tồn kho dựa trên dự báo với chính sách hiện có qua các chỉ tiêu: tỷ lệ đáp ứng (Fill Rate), số ngày hết hàng, tồn kho bình quân, số ngày tồn kho, chi phí đặt hàng, lưu kho và lợi nhuận mất.
6. Thiết kế cơ sở dữ liệu và xây dựng công cụ hỗ trợ quyết định (dashboard) cho người lập kế hoạch kho; xuất dữ liệu cho Power BI.
7. Bảo đảm hệ thống chạy lại được từ đầu và ra đúng kết quả; đề xuất cách áp dụng cho doanh nghiệp.

**Chỉ tiêu đánh giá** (cần giảng viên duyệt): mô hình được chọn giảm sai số dự báo (WMAPE) ít nhất 20% so với Seasonal Naive và thắng mô hình mốc tốt nhất; chính sách tồn kho đề xuất đạt Fill Rate từ 95% trở lên mà không làm tăng tồn kho bình quân so với hiện trạng.

### Câu hỏi nghiên cứu

1. Mô hình trí tuệ nhân tạo cải thiện độ chính xác dự báo bao nhiêu so với các phương pháp đơn giản, và cải thiện ở nhóm mã hàng nào?
2. Các yếu tố nào (ngày lễ, khuyến mãi, mùa vụ, thứ trong tuần...) ảnh hưởng nhiều nhất đến nhu cầu?
3. Khi chuyển dự báo thành chính sách tồn kho, mức cải thiện về tỷ lệ đáp ứng, lượng tồn kho và chi phí là bao nhiêu, và kết quả có giữ được trên số bán thật không?

## 3. Đối tượng và phạm vi nghiên cứu

### Đối tượng nghiên cứu

Hoạt động dự báo nhu cầu và quản lý tồn kho theo từng mã hàng tại kho phân phối hàng tiêu dùng nhanh; các mô hình dự báo chuỗi thời gian và học máy; hệ thống phần mềm hỗ trợ lập kế hoạch đặt hàng.

### Phạm vi nghiên cứu

- **Không gian:** bài toán kho tổng của chuỗi siêu thị nói chung, không gắn với một đơn vị cụ thể. Bộ dữ liệu mô phỏng lấy bối cảnh miền Bắc Việt Nam; bộ M5 là số bán tại Mỹ.
- **Thời gian dữ liệu:** theo ngày. Bộ M5 từ 29/01/2011 đến 22/05/2016; bộ mô phỏng 36 tháng, từ 01/10/2023 đến 30/09/2026.
- **Mặt hàng:** mỗi bộ 121 mã hàng. Bộ mô phỏng gồm 17 nhóm (thực phẩm khô, đồ uống, bánh kẹo, hóa phẩm, gia dụng, văn phòng phẩm, hàng thời vụ...), từ 14 nhà cung cấp, thời gian giao hàng từ 1 đến 15 ngày. Bộ M5 gồm thực phẩm, gia dụng và hàng sở thích, tên hàng được nguồn dữ liệu ẩn; nhà cung cấp và thời gian giao hàng là giả định.
- **Dữ liệu:** đề tài không sử dụng số liệu của một đơn vị cụ thể mà dùng hai bộ dữ liệu với vai trò khác nhau. **Bộ M5** (số bán thật của Walmart, Mỹ, cộng 10 cửa hàng thành một kho tổng) là cơ sở chính để đánh giá dự báo; giá bán là số thật, còn tồn kho, chi phí và thời gian giao hàng là giả định. **Bộ mô phỏng** được xây dựng có chủ đích để minh họa các nghiệp vụ mà M5 không có: mùa vụ Việt Nam, ngày lễ, khuyến mãi, bão lũ (theo ngày bão thực tế), hết hàng và lỗi nhập liệu; ngày diễn ra các cơn bão và lịch thi đấu thể thao là số liệu thực tế, mức độ tác động là giả định. Kết quả không phải số liệu của một kho Việt Nam; hệ thống được thiết kế để thay bằng dữ liệu thật, chỉ cần giữ nguyên cấu trúc cột.
- **Nội dung:** dự báo nhu cầu với tầm 28 ngày; tham số tồn kho theo mô hình điểm đặt hàng (EOQ, SS, ROP); hệ thống chạy trên một máy tính, một kho; không nghiên cứu bài toán định tuyến vận tải, bố trí mặt bằng kho và tích hợp với hệ thống ERP của doanh nghiệp.

## 4. Phương pháp nghiên cứu

1. **Nghiên cứu tài liệu:** tổng hợp lý thuyết về quản lý tồn kho, dự báo chuỗi thời gian và học máy (Chương 1).
2. **Xây dựng và xử lý dữ liệu:** dựng bộ dữ liệu kho từ số bán M5 và mô phỏng dữ liệu bằng Python; với bộ mô phỏng, làm sạch dựa trên đẳng thức tồn kho (tồn cuối = tồn đầu + nhập − xuất); nhận diện ngày hết hàng để không coi lượng xuất ngày đó là nhu cầu (Chương 2).
3. **Phân tích và thiết kế hệ thống:** xác định tác nhân, chức năng (sơ đồ use case), luồng dữ liệu, cơ sở dữ liệu (sơ đồ thực thể – liên kết) và luồng xử lý của từng chức năng (Chương 3).
4. **Mô hình hóa dự báo và đánh giá theo thời gian:** các mô hình thống kê, trí tuệ nhân tạo, học sâu và kết hợp dự báo; kiểm định cuốn chiếu, dự báo lặp lại tại nhiều mốc, chỉ dùng thông tin biết trước tại thời điểm dự báo; chọn mô hình theo luật ghi trước trên tập kiểm định, tập kiểm tra chỉ dùng một lần (Chương 4).
5. **Mô hình tồn kho và mô phỏng:** tính EOQ, Safety Stock, Reorder Point từ dự báo; mô phỏng vận hành kho trong 12 tháng để so sánh các chính sách; thử độ nhạy theo lead time và chi phí (Chương 4).
6. **Kiểm thử và kiểm chứng:** kiểm thử tự động các hàm tính toán, thử giao diện bằng thao tác thật trên trình duyệt, chạy lại toàn bộ hệ thống từ đầu trên một bản sạch và đối chiếu từng tệp kết quả (Chương 5).

Công cụ: Python (pandas, statsforecast, Prophet, LightGBM, PyTorch, NeuralForecast), SQLite, Streamlit, Power BI, Git.

## 5. Ý nghĩa của đề tài

- **Ý nghĩa khoa học:** một quy trình đánh giá công bằng giữa mô hình trí tuệ nhân tạo và phương pháp truyền thống, có xử lý các vấn đề thường bị bỏ qua: nhu cầu bị che do hết hàng, rò rỉ thông tin tương lai, chọn mô hình theo luật ghi trước, và báo cả các kết quả âm tính.
- **Ý nghĩa thực tiễn:** hệ thống và công cụ có thể áp dụng cho kho phân phối khi có dữ liệu thật; chỉ ra nhóm mã hàng nào nên ưu tiên áp dụng mô hình nâng cao và nhóm nào chỉ cần phương pháp đơn giản.

## 6. Cấu trúc của đồ án

Ngoài phần Mở đầu, Kết luận, Tài liệu tham khảo và Phụ lục, đồ án gồm 5 chương:

- **Chương 1. Tổng quan và cơ sở lý thuyết:** quản lý tồn kho (EOQ, Safety Stock, Reorder Point, ABC/XYZ, newsvendor), dự báo nhu cầu, các mô hình thống kê, học máy, học sâu, chỉ số đánh giá dự báo, tổng quan nghiên cứu liên quan.
- **Chương 2. Mô tả bài toán và dữ liệu:** bối cảnh kho tổng chuỗi siêu thị, phát biểu bài toán, hai bộ dữ liệu, dữ liệu gồm những bảng và những cột nào, đặc điểm của dữ liệu, tiền xử lý, giới hạn của dữ liệu.
- **Chương 3. Phân tích và thiết kế hệ thống:** kiến trúc và luồng dữ liệu tổng thể, tác nhân và chức năng, cơ sở dữ liệu, luồng xử lý của từng chức năng.
- **Chương 4. Xây dựng mô hình dự báo và chính sách tồn kho:** phân tích khám phá, đặc trưng, khung đánh giá, năm vòng cải tiến mô hình, kết quả trên hai bộ dữ liệu, chính sách tồn kho, các nghiệp vụ kho bổ sung, những khó khăn và cách làm chưa thành công.
- **Chương 5. Triển khai và đánh giá hệ thống:** công nghệ, dashboard (gồm màn Dự báo chạy mô hình khi bấm và màn Thử nghiệm mô hình cho chọn thuật toán, chỉnh tham số), Power BI, kiểm thử, chạy lại toàn bộ, đánh giá theo tiêu chí, thảo luận.
