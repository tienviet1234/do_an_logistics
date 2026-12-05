# TRIỂN KHAI VÀ ĐÁNH GIÁ HỆ THỐNG

Chương này trình bày phần triển khai của hệ thống đã thiết kế ở Chương 3: công nghệ và tổ chức mã nguồn, giao diện hỗ trợ quyết định, dữ liệu cho Power BI, cách kiểm thử và kết quả chạy lại toàn bộ từ đầu; cuối chương đánh giá hệ thống theo các tiêu chí đặt ra ở phần Mở đầu và thảo luận các kết quả chính.

## Môi trường và công nghệ triển khai {#muc:cong-nghe}

Hệ thống chạy trên một máy tính cá nhân Windows 11 (bộ nhớ 7,6 GB, có card đồ họa NVIDIA dùng cho các mô hình học sâu), không cần máy chủ hay kết nối mạng. Các công nghệ sử dụng được liệt kê ở @bang:cong-nghe.

Table: Công nghệ sử dụng {#bang:cong-nghe}

| Thành phần | Công nghệ | Dùng để |
|---|---|---|
| Ngôn ngữ, xử lý dữ liệu | Python 3.12, pandas, NumPy, SciPy | Mọi bước xử lý, tính toán, mô phỏng |
| Mô hình thống kê | statsforecast (ETS, ARIMA, Croston, TSB) | Các phương pháp mốc |
| Mô hình trí tuệ nhân tạo | Prophet, LightGBM, PyTorch (LSTM, RNN), NeuralForecast (TiDE, N-HiTS, TFT) | Dự báo nhu cầu |
| Giải thích mô hình | Đóng góp SHAP của LightGBM, các thành phần của Prophet | Màn Dự báo |
| Cơ sở dữ liệu | SQLite | Lưu dữ liệu, dự báo, kết quả tồn kho |
| Giao diện | Streamlit, Altair (Vega-Lite) | Dashboard 6 màn |
| Báo cáo quản trị | Power BI | Báo cáo dạng hình sao từ dữ liệu xuất |
| Kiểm thử | pytest; trình duyệt Edge điều khiển tự động | Kiểm thử hàm tính toán và thao tác giao diện |
| Quản lý mã nguồn | Git, GitHub | Lưu lịch sử thay đổi |

Mã nguồn tổ chức theo thư mục: `src/` (mỗi khâu một chương trình), `app/` (dashboard, mỗi màn một tệp), `database/` (lược đồ), `tests/` (kiểm thử), `reports/` (kết quả sinh tự động), `docs/` (nhật ký và luật ghi trước).

## Dashboard hỗ trợ quyết định {#muc:dashboard}

Dashboard viết bằng Streamlit, **chỉ đọc** cơ sở dữ liệu, chạy trên máy không cần mạng. Người dùng chính là người lập kế hoạch kho. Giao diện dựng như một bộ phiếu kế hoạch đặt hàng, gồm 6 màn (@bang:nam-man-cua-dashboard):

Table: Sáu màn của dashboard {#bang:nam-man-cua-dashboard}

| Màn | Người dùng làm gì |
|---|---|
| Hôm nay | Chọn một ngày làm "hôm nay"; xem số mã hết hàng, cần đặt, tồn dưới ROP nhưng hàng đang về, đủ hàng; duyệt, sửa hoặc bỏ qua từng đơn đề xuất (mỗi dòng ghi lý do bằng số); tải phiếu đặt hàng theo nhà cung cấp; lịch 12 tháng để nhảy tới ngày nhiều việc |
| Dự báo | Xem 28 ngày chưa xảy ra; bấm cho mô hình chạy; xem vì sao ra con số; thử nếu bật khuyến mãi (mục @muc:o4-9-2) |
| Mặt hàng | Tồn kho 12 tháng của một mã cùng ROP và các lần đặt; dự báo so với thực tế; "Thử nếu": kéo mức phục vụ và số ngày hàng về chậm, SS, ROP, lượng đặt tính lại ngay |
| Kịch bản & kết quả | Bảng trước – sau theo mức phục vụ; theo nhóm XYZ; thử độ nhạy; chỉ số kho; gom đơn |
| Thử nghiệm mô hình | Chọn dự báo cái gì, thuật toán, chỉnh tham số rồi bấm Thực thi; xem chỉ số, biểu đồ và so sánh các lần chạy (mục @muc:thu-nghiem) |
| Dữ liệu & phương pháp | Dữ liệu là gì, phần nào thật, phần nào giả định; các bước của hệ thống; xếp hạng mô hình theo chỉ số tự chọn (WMAPE, MAE, RMSE, MASE, Bias); công thức |

Dashboard có bộ lọc chung (ngày, chính sách, ABC, XYZ), lọc chéo và đi sâu (bấm một dòng để mở màn Mặt hàng); mỗi biểu đồ kèm "Cách đọc" và "Phát hiện" tính từ dữ liệu. Cùng dashboard chạy trên cả hai bộ dữ liệu.

**Kiểm chứng:** hàm "Thử nếu" dùng đúng công thức của mô phỏng, tái lập đủ 127.776/127.776 dòng ROP và lượng đặt của mô phỏng; mọi màn được thử bằng thao tác chuột thật trong trình duyệt, trên cả màn hình máy tính và điện thoại.

@hinh:man-hom-nay, @hinh:man-mat-hang, @hinh:man-ket-qua và @hinh:man-du-lieu là bốn trong sáu màn; màn Dự báo và màn Thử nghiệm mô hình trình bày ở hai mục tiếp theo.

![Màn Hôm nay: tình trạng cuối ngày và đơn cần duyệt](reports/word/anh/hom_nay_mp.png){#hinh:man-hom-nay width=16cm}

![Màn Mặt hàng: tồn kho 12 tháng và thử nếu](reports/word/anh/man_mat_hang.png){#hinh:man-mat-hang width=12cm}

![Màn Kịch bản & kết quả: so sánh trước – sau](reports/word/anh/man_ket_qua.png){#hinh:man-ket-qua width=12cm}

![Màn Dữ liệu & phương pháp](reports/word/anh/man_du_lieu.png){#hinh:man-du-lieu width=12cm}

## Màn Dự báo: mô hình dự đoán và giải thích {#muc:o4-9-2}
Màn này trả lời trực tiếp câu hỏi "hệ thống có thực sự dự đoán hay chỉ đọc lại dữ liệu đã có", theo góp ý của giảng viên hướng dẫn.

**Dự báo cho ngày chưa xảy ra.** Mô hình đang dùng dự báo 28 ngày **sau ngày cuối của dữ liệu**, dùng lịch biết trước được mở rộng tự động (ngày lễ lặp lại theo dương lịch, Tết và Trung thu theo bảng âm lịch, không suy ra các sự kiện không biết trước). Trước khi tin kết quả tương lai, chương trình chạy lại mốc kiểm tra cuối cùng và phải ra **trùng** dự báo đã lưu. Kiểm tra độ hợp lý (@bang:du-bao-28-ngay-toi):

Table: Dự báo 28 ngày tới so với các mốc lịch sử {#bang:du-bao-28-ngay-toi}

| Trung bình mỗi ngày | Bộ mô phỏng | Bộ M5 |
|---|---:|---:|
| Dự báo 28 ngày tới | 5.719 | 1.350 |
| Cùng kỳ năm trước | 7.543 (không tính ngày khuyến mãi: 6.490) | 1.255 |
| Cùng kỳ 2 năm trước | 5.567 (không tính ngày khuyến mãi) | 1.395 |
| 28 ngày gần nhất | 9.472 | 1.456 |

@hinh:db-tong là màn dự báo toàn kho; khi chọn một mã, màn hình hiện dự báo từng ngày kèm khoảng 80% và 95%.

![Màn Dự báo: dự báo 28 ngày tới, toàn kho](reports/word/anh/db_tong_mp.png){#hinh:db-tong width=15cm}

Dự báo bộ mô phỏng thấp hơn 28 ngày gần nhất vì giai đoạn đó là mùa Trung thu; 28 ngày tới chưa có lịch khuyến mãi gửi trước nên mô hình coi như không khuyến mãi, và mức dự báo gần với cùng kỳ hai năm trước không khuyến mãi.

**Mô hình chạy khi bấm.** Người dùng chọn một mã và bấm "Chạy mô hình": hệ thống đọc dữ liệu, dựng 28 ngày tương lai, học lại LightGBM trên toàn bộ lịch sử và Prophet cho mã đó, rồi ghép theo trọng số đã chọn; từng bước hiện trên màn hình kèm thời gian (khoảng 30–50 giây trên máy của đề tài). Kết quả được đối chiếu với bản đã lưu trong cơ sở dữ liệu và trùng tới sai số làm tròn của máy.

**Giải thích theo yếu tố.** Với một ngày bất kỳ trong 28 ngày tới, màn hình hiện công thức ghép (ví dụ: 90% × LightGBM + 10% × Prophet), rồi tách từng phần:

- LightGBM: mức nền nhân với hệ số của 9 nhóm yếu tố (đặc điểm mã hàng, mức bán gần đây, cùng kỳ năm trước, lễ và sự kiện, thứ trong tuần, khuyến mãi, thời điểm trong tháng và năm, Tết, sale sàn thương mại điện tử). Các hệ số lấy từ đóng góp SHAP của mô hình cây; vì mô hình dùng liên kết logarit, tích các hệ số bằng đúng dự báo.
- Prophet: xu hướng cộng mùa tuần, mùa năm, ngày lễ, khuyến mãi.
- Trên M5, phần RNN chỉ có con số tổng: mạng nơ-ron không tách được đóng góp theo yếu tố. Màn hình nói rõ điều này. @hinh:db-giai-thich là ví dụ trên bộ mô phỏng.

![Giải thích dự báo một ngày theo từng yếu tố, bộ mô phỏng](reports/word/anh/db_giai_thich_mp.png){#hinh:db-giai-thich width=15cm}

**Thử nếu bật khuyến mãi.** Người dùng chọn một khoảng ngày, hệ thống bật khuyến mãi trong khoảng đó và dự báo lại **không học lại mô hình**, so với dự báo gốc và với mức tăng **lịch sử cùng mùa** của chính mã đó (tỉ số giữa ngày khuyến mãi và trung bình 28 ngày không khuyến mãi trước đó). Trên toàn kho (121 mã, khuyến mãi 7 ngày), mô hình tăng trung vị × 1,61, lịch sử cùng mùa × 1,65; tương quan thứ hạng giữa hai cách đo là 0,39. Nghĩa là mô hình học được mức tác động chung khá đúng, nhưng chưa phân biệt tốt mã nào tăng mạnh, mã nào tăng ít khi khuyến mãi. Bộ M5 không có lịch khuyến mãi gốc nên phần này được ẩn. @hinh:db-thu-neu là ví dụ cho một mã.

![Thử nếu bật khuyến mãi cho một mã](reports/word/anh/db_thu_neu_mp.png){#hinh:db-thu-neu width=15cm}

## Màn Thử nghiệm mô hình: chọn dữ liệu, thuật toán, tham số rồi thực thi {#muc:thu-nghiem}
Màn này làm theo góp ý của giảng viên hướng dẫn: người dùng tự chọn dự báo cái gì, bằng thuật toán nào, tự chỉnh các con số của thuật toán, rồi bấm **Thực thi** và thấy ngay chỉ số sai số cùng biểu đồ. Màn chia thành ba bước đặt cạnh nhau, theo đúng thứ tự thao tác (@hinh:man-thu-nghiem, @bang:buoc-thu-nghiem).

Table: Các bước trên màn Thử nghiệm mô hình {#bang:buoc-thu-nghiem}

| Bước | Người dùng chọn | Ghi chú |
|---|---|---|
| 1. Dữ liệu | Dự báo cái gì: mặc định là **số lượng hàng tồn kho** tính từ dự báo nhu cầu; ngoài ra có nhu cầu xuất kho mỗi ngày, tồn kho dự báo thẳng từ chuỗi tồn kho và lượng nhập kho; mặt hàng; chấm trên một mã, nhóm A hay toàn kho; giai đoạn (kiểm định hoặc kiểm tra); mốc bắt đầu dự báo và số mốc liên tiếp; chấm 7, 14 hay 28 ngày sau mốc | Khung "Đầu vào · đầu ra · nguồn" ghi rõ mô hình được thấy gì và bị so với gì |
| 2. Thuật toán | Một trong chín thuật toán: lặp lại tuần gần nhất, trung bình trượt, ETS, ARIMA/SARIMA, Prophet, LightGBM, hồi quy tuyến tính (Ridge), RNN, LSTM | Ghi cách học (mỗi mã một mô hình, hay một mô hình chung) và sai số của chính thuật toán đó trong lần chạy chính của đồ án. Hồi quy tuyến tính được thêm vào màn này theo góp ý của giảng viên, không có trong kết quả chính |
| 3. Tham số | Các con số của thuật toán đã chọn, ví dụ bậc p, d, q của ARIMA; số lá, tốc độ học, số cây của LightGBM; mức phạt alpha của hồi quy; số nơ-ron, số lớp, số ngày đọc vào, số lượt học của RNN, LSTM. Cùng với đó là **hiệu chỉnh lệch (bias)** cho mọi thuật toán: không hiệu chỉnh, tự đặt (nhân mọi dự báo với 1 + %), hoặc tự động | Mỗi tham số ghi giá trị đồ án dùng; nút "Theo đồ án" đặt lại đúng cấu hình chính; màn báo trước thời gian chạy ước tính |
| Thực thi | Bấm nút | Hiện từng bước khi chạy; với học sâu có thanh tiến độ theo từng lượt học |

Kết quả hiện ngay bên dưới:

- **Chỉ số:** sáu ô WMAPE, mức giảm so với lặp lại tuần gần nhất (tiêu chí của đồ án là giảm ít nhất 20%), Bias, MAE, RMSE, MASE, kèm biểu đồ năm chỉ số đặt thuật toán cạnh lặp lại tuần gần nhất trên cùng các ngày được chấm.
- **Biểu đồ:** dự báo so với số thật; sai số theo số ngày dự báo trước; 15 cột dữ liệu LightGBM dựa vào nhiều nhất (với thuật toán khác là sai số theo từng mã).
- **Quá trình huấn luyện** (@hinh:man-huan-luyen-lgb, @hinh:man-huan-luyen-rnn): bảng cấu hình và dữ liệu học (tham số, số đặc trưng, số dòng học, số tham số của mạng, thiết bị, thời gian); đường học (LightGBM theo số cây, RNN/LSTM theo lượt học); thành phần của Prophet, hệ số của hồi quy, bậc ARIMA/ETS; biểu đồ dự báo so với thực tế và phân bố sai số.
- **So sánh các lần chạy:** mỗi lần Thực thi được giữ lại và đặt cạnh nhau nếu cùng dữ liệu (cùng mục tiêu, phạm vi, mốc, tầm), nên đổi thuật toán hay tham số là thấy ngay cách nào tốt hơn.

**Giữ đúng phương pháp của đồ án:**

- **Cùng chương trình với đồ án.** Màn này gọi đúng các hàm học của đồ án (statsforecast, Prophet, LightGBM, mạng RNN/LSTM của đồ án); chỉ cho đổi tham số và không ghi gì vào cơ sở dữ liệu.
- **Không nhìn trước.** Mô hình chỉ thấy dữ liệu đến hết ngày mốc. Kiểm thử tự động đổi toàn bộ số liệu sau mốc thành số rác thì dự báo phải giữ nguyên.
- **Tách giai đoạn thử và giai đoạn kiểm tra.** Mặc định thử trên giai đoạn kiểm định. Giai đoạn kiểm tra được đồ án dùng đúng một lần với cấu hình đã chốt, nên ở đây chỉ để xem; màn hình ghi rõ không dùng kết quả này để chọn tham số.
- **Số lượng hàng tồn kho được tính từ dự báo nhu cầu, không dự báo thẳng:** tồn kho dự kiến = tồn kho ngày mốc + hàng nhập theo lịch (giả định đã biết) − dự báo nhu cầu cộng dồn, không cho âm; so với tồn kho thật nên sai số nhu cầu truyền thẳng vào tồn kho. Kiểm thử xác nhận nếu dự báo đúng bằng lượng xuất thật thì tồn kho dự kiến trùng tồn kho thật từng ngày. Dự báo thẳng chuỗi tồn kho, lượng nhập chỉ để so sánh, vì chúng phụ thuộc chính quyết định đặt hàng.
- **Hiệu chỉnh lệch tự động không nhìn trước:** hệ số bằng tổng thực tế chia tổng dự báo của mốc 28 ngày trước, kết thúc đúng ngày mốc, chặn trong 0,5–2. Quanh Tết hiệu chỉnh có thể làm sai số tăng vì lệch của tháng trước không giống tháng Tết.

![Màn Thử nghiệm mô hình: ba bước và nút Thực thi (LightGBM, cấu hình chính của đồ án, nhóm A, mốc 30/09/2024)](reports/word/anh/man_thu_nghiem.png){#hinh:man-thu-nghiem width=15cm}

![Kết quả thực thi: sáu ô chỉ số và biểu đồ đủ năm chỉ số, so với lặp lại tuần gần nhất](reports/word/anh/man_thu_nghiem_ket_qua.png){#hinh:man-thu-nghiem-kq width=16cm}

@hinh:man-thu-nghiem-kq là kết quả của lần chạy ở @hinh:man-thu-nghiem: với mục tiêu số lượng hàng tồn kho, LightGBM tốt hơn lặp lại tuần gần nhất ở 4/5 chỉ số (WMAPE 10,4% so với 12,3%); riêng Bias lệch nhiều hơn (+1,5% so với −0,1%). Đây là một mốc của giai đoạn kiểm định, chỉ để minh họa màn hình; kết quả trên toàn tập kiểm tra ở mục @muc:ton-tu-du-bao.

**Quá trình huấn luyện.** Mục này cho thấy mô hình học như thế nào, bằng số đo ngay trong lần chạy, không phải hình minh họa. Với LightGBM, màn hình lấy mô hình đã học xong rồi tính lại sai số khi chỉ dùng k cây đầu (k từ 1 đến số cây), trên một mẫu 5.000 dòng của dữ liệu học và trên 28 ngày sau mốc của mọi mã; cách tính này chỉ đọc mô hình, không học lại. Với RNN, LSTM, sau mỗi lượt học màn hình cho mạng dự báo 28 ngày sau mốc rồi đưa mạng về chế độ học; kiểm thử tự động xác nhận trọng số học ra giống hệt khi không đo. Đường "28 ngày cần đoán" chỉ để quan sát: không dùng để dừng học sớm hay chọn tham số, vì tham số được chọn trên giai đoạn kiểm định (mục @muc:o4-5-3).

![Đường học của LightGBM: sai số theo số cây trên dữ liệu học và trên 28 ngày cần đoán (cùng lần chạy với @hinh:man-thu-nghiem)](reports/word/anh/man_huan_luyen_lgb.png){#hinh:man-huan-luyen-lgb width=14cm}

Lần chạy LightGBM ở @hinh:man-thu-nghiem dùng đúng cấu hình của đồ án: 3 mô hình theo tầm, 600 cây, 67 đặc trưng đầu vào, 118.215 dòng học từ 121 mã trong một năm trước mốc. Trên @hinh:man-huan-luyen-lgb, sai số trên dữ liệu học giảm đều tới 22,4% ở cây thứ 600, còn sai số trên 28 ngày cần đoán dừng ở khoảng 41,7% từ cây thứ 350 trở đi: thêm cây chỉ làm mô hình khớp dữ liệu học hơn, không đoán tốt hơn, nhưng cũng không làm sai số tăng. Con số 41,7% là sai số nhu cầu từng ngày của cả 121 mã, khác với 10,4% ở @hinh:man-thu-nghiem-kq là sai số tồn kho dự kiến của 28 mã nhóm A; tồn kho cộng dồn nhu cầu nhiều ngày nên sai số từng ngày bù trừ nhau.

![Đường học của RNN: mất mát trên dữ liệu học và sai số dự báo 28 ngày theo từng lượt (1 mạng, 10 lượt, cùng mốc)](reports/word/anh/man_huan_luyen_rnn.png){#hinh:man-huan-luyen-rnn width=14cm}

Với RNN ở cấu hình nhanh của màn này (1 mạng, 10 lượt, 37.051 tham số, học trên card đồ họa RTX 3050), mất mát trên dữ liệu học giảm từ 0,5695 xuống 0,3582, nhưng sai số dự báo 28 ngày dao động 42–46%, thấp nhất 42,2% ở lượt 3 (@hinh:man-huan-luyen-rnn). Đây là dấu hiệu học thêm không giúp đoán tốt hơn ở mốc này; đồ án vẫn giữ cấu hình của lần chạy chính (3 mạng, 30 lượt), không chỉnh theo kết quả của một mốc.

**Rút ngắn thời gian chạy** (đo trên máy của đề tài, 19/11/2026, một mốc): LightGBM cấu hình đồ án khoảng 16 giây, 1 mô hình và 200 cây khoảng 3 giây; ARIMA tự chọn bậc 6–10 giây mỗi mã, tự đặt bậc khoảng 0,2 giây; RNN/LSTM 3 mạng × 30 lượt khoảng 2 phút, mặc định của màn (1 mạng × 10 lượt) 12–15 giây; Prophet bỏ phần tính khoảng bất định (không đổi con số dự báo). Chạy lại đúng cài đặt cũ thì dùng lại kết quả.

Các kết quả chính của đồ án vẫn chạy một lần bằng cấu hình đầy đủ và được lưu vào cơ sở dữ liệu; dashboard chỉ đọc lại, nên mở màn nào cũng có số ngay.

## Dữ liệu cho Power BI {#muc:power-bi}

Chương trình `src/xuat_power_bi.py` đọc cơ sở dữ liệu (chỉ đọc) và ghi sáu tệp CSV theo mô hình hình sao (ba bảng danh mục `dim_*`, ba bảng sự kiện `fact_*`) để quản lý dựng báo cáo riêng; trạng thái cảnh báo tính bằng cùng hàm với dashboard, tệp `so_doi_chieu.md` ghi sẵn Fill Rate, chi phí, WMAPE để tự kiểm tra.

## Kiểm thử và kiểm chứng {#muc:kiem-thu}

Hệ thống được kiểm chứng ở bốn mức:

1. **Kiểm thử tự động các hàm tính toán:** 259 bài kiểm thử (pytest) cho làm sạch, đặc trưng, khung đánh giá, công thức tồn kho, gom đơn, chấm điểm nhà cung cấp, trữ hàng livestream, sổ số liệu và cách đọc lược đồ để vẽ ERD. Toàn bộ đạt.
2. **Tái lập giữa các thành phần:** "Thử nếu" tái lập 127.776/127.776 dòng của mô phỏng; gom đơn với k = 0 trùng từng dòng; nạp lại cơ sở dữ liệu trùng khớp từng dòng; mô hình chạy khi bấm trùng dự báo đã lưu.
3. **Thử giao diện bằng thao tác thật** trong trình duyệt Edge điều khiển tự động, trên màn hình máy tính và điện thoại; cách này bắt được lỗi mà kiểm thử mã không thấy (mục @muc:kho-khan).
4. **Chạy lại toàn bộ từ đầu** (mục @muc:ket-qua-chay-lai).

Ngoài ra, các sơ đồ trong đồ án được vẽ bằng chương trình (`src/ve_so_do.py`): chương trình kiểm tra mọi đường dẫn tệp ghi trên sơ đồ có tồn tại, các con số ghi trên sơ đồ còn đúng trong mã nguồn, và ERD được đọc trực tiếp từ lược đồ cơ sở dữ liệu; đổi mã nguồn mà quên sửa sơ đồ thì lệnh vẽ báo lỗi.

## Kết quả chạy lại toàn bộ hệ thống {#muc:ket-qua-chay-lai}

Tiêu chí "tin cậy" của đề tài là: chạy lại toàn bộ từ đầu bằng các lệnh ghi sẵn phải ra đúng kết quả. Lần chạy lại thực hiện ngày 10–12/11/2026 trên một bản sạch chỉ gồm các tệp mã nguồn đã lưu trong Git và dữ liệu đầu vào, không có bất kỳ kết quả cũ nào (luồng ở @hinh:chay-lai). Toàn bộ 114 bước, chia 7 giai đoạn, chạy tuần tự trong khoảng 11 giờ máy, kể cả các bước học sâu trên card đồ họa.

So từng tệp kết quả với bản đang có: **226 tệp giống hệt**; 8 tệp khác nhưng **không lệch con số nào**: bảng so sánh mô hình bản cũ thiếu 4 dòng TiDE, N-HiTS, TFT (22 dòng chung giống hệt); báo cáo dự báo 28 ngày bản cũ có thêm một cột đã bỏ; báo cáo của TiDE, N-HiTS, TFT ghi thêm cỡ lô; nhật ký vòng 4 có thêm một dòng do lần gốc chạy một bước hai lần; sổ số liệu chép lại các tệp trên.

Lần chạy lại còn phát hiện ba lỗi về thứ tự bước trong chính chương trình chạy lại (không phải lỗi kết quả); cả ba đã sửa và chạy lại các bước liên quan, kết quả khớp như trên.

## Đánh giá hệ thống theo tiêu chí đặt ra {#muc:danh-gia-tieu-chi}

@bang:danh-gia-tieu-chi đối chiếu kết quả với từng tiêu chí thành công đặt ra từ đầu đề tài.

Table: Đánh giá theo các tiêu chí thành công {#bang:danh-gia-tieu-chi}

| Tiêu chí | Đo bằng | Kết quả | Đạt |
|---|---|---|---|
| Mô hình được chọn giảm WMAPE ít nhất 20% so với Seasonal Naive (tập kiểm tra) | Bảng so sánh mô hình | Bộ mô phỏng: 0,356 so với 0,773 (giảm 54%). Trên số thật M5: giảm 13,8% so với trung bình trượt | Đạt trên bộ mô phỏng |
| Nhóm mùa vụ (Z) giảm rõ rệt | WMAPE nhóm Z | Từ 1,636 (Seasonal Naive) xuống 0,477 | Đạt |
| Bias trong khoảng ±5% | Bias | +3,0% | Đạt |
| Chính sách dùng dự báo AI đạt Fill Rate ≥ 95% với tồn kho không cao hơn hiện trạng | Mô phỏng 12 tháng kiểm tra | Fill Rate 95,82%; tồn kho bình quân −0,7% | Đạt (bộ mô phỏng) |
| Giảm ngày hết hàng và chi phí so với hiện trạng | Mô phỏng | Ngày-mã thiếu −53%; chi phí liên quan −9,8% (−35% so với dự báo mốc) | Đạt (bộ mô phỏng) |
| Chạy lại toàn bộ ra đúng kết quả | Chạy lại trên bản sạch | 226 tệp giống hệt, 8 tệp khác không lệch số | Đạt |
| Không rò rỉ thông tin tương lai | Kiểm tra trong khung đánh giá | Chia theo thời gian; chỉ dùng thông tin biết trước; kiểm tra riêng cho học sâu | Đạt |

Các tiêu chí tồn kho đạt trên bộ mô phỏng nhưng **lợi ích gần như biến mất trên kho dựng từ M5** (chi phí liên quan chỉ giảm 1,7%, mục @muc:o4-7-4); cần đọc kết quả này cùng bảng trên.

## Thảo luận {#muc:o4-10}

1. **Dự báo:** trên số bán thật, mô hình kết hợp giảm sai số 13,8% so với trung bình trượt; mức 39% trên bộ mô phỏng là lạc quan.
2. **Tồn kho:** giá trị của dự báo phụ thuộc cơ cấu mặt hàng: chi phí liên quan giảm 35% khi nhiều hàng mùa vụ, chỉ 1,7% khi hàng chủ yếu bán đều; khoảng 92% lợi ích trên bộ mô phỏng nằm ở nhóm Z.
3. **Quy trình quan trọng hơn mô hình:** cải thiện lớn nhất đến từ cách dùng dữ liệu (dự báo theo tầm, so theo âm lịch, cập nhật mỗi tuần, quy tắc riêng cho hàng mùa vụ), không từ mô hình phức tạp hơn.
4. **Kỷ luật đánh giá và kết quả âm tính:** luật ghi trước, tập kiểm tra dùng một lần bảo đảm con số không bị chọn theo đề thi; học sâu, cảnh báo lệch không đạt luật, giả thuyết chi phí đặt bị bác bỏ.