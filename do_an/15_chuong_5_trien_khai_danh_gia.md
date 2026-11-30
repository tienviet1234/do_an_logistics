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

Mã nguồn tổ chức theo thư mục: `src/` chứa các chương trình xử lý (mỗi khâu một tệp, ví dụ `lam_sach.py`, `dac_trung.py`, `ton_kho.py`), `app/` chứa dashboard (mỗi màn một tệp trong `app/trang/`), `database/` chứa lược đồ cơ sở dữ liệu, `tests/` chứa các bài kiểm thử, `reports/` chứa kết quả sinh tự động, `docs/` chứa nhật ký thực hiện và các luật chọn ghi trước. Mỗi chương trình có phần mô tả ở đầu tệp ghi rõ đầu vào, đầu ra và lệnh chạy.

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

Dashboard có bộ lọc chung (ngày, chính sách, nhóm ABC, nhóm XYZ), lọc chéo (bấm một ô trạng thái hoặc một ngày trên lịch thì mọi biểu đồ đổi theo) và đi sâu (bấm một dòng để mở màn Mặt hàng). Mỗi biểu đồ kèm "Cách đọc" và "Phát hiện"; phần phát hiện được tính từ dữ liệu, không ghi tay. Cùng một dashboard chạy được trên cả hai bộ dữ liệu bằng cách đổi thư mục nguồn.

**Kiểm chứng:** hàm "Thử nếu" dùng đúng công thức của mô phỏng, tái lập đủ 127.776/127.776 dòng ROP và lượng đặt của mô phỏng; mọi màn được thử bằng thao tác chuột thật trong trình duyệt, trên cả màn hình máy tính và điện thoại.

@hinh:man-hom-nay, @hinh:man-mat-hang, @hinh:man-ket-qua và @hinh:man-du-lieu là bốn trong sáu màn; màn Dự báo và màn Thử nghiệm mô hình trình bày ở hai mục tiếp theo.

![Màn Hôm nay: tình trạng cuối ngày và đơn cần duyệt](reports/word/anh/hom_nay_mp.png){#hinh:man-hom-nay width=16cm}

![Màn Mặt hàng: tồn kho 12 tháng và thử nếu](reports/word/anh/man_mat_hang.png){#hinh:man-mat-hang width=15cm}

![Màn Kịch bản & kết quả: so sánh trước – sau](reports/word/anh/man_ket_qua.png){#hinh:man-ket-qua width=15cm}

![Màn Dữ liệu & phương pháp](reports/word/anh/man_du_lieu.png){#hinh:man-du-lieu width=15cm}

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

*Nguồn: `reports/so_lieu_do_an.md`, mục 8.12.*

@hinh:db-tong là màn dự báo toàn kho; @hinh:db-ma là dự báo từng ngày của một mã kèm khoảng 80% và 95%.

![Màn Dự báo: dự báo 28 ngày tới, toàn kho](reports/word/anh/db_tong_mp.png){#hinh:db-tong width=15cm}

![Dự báo từng ngày của một mã với khoảng 80% và 95%](reports/word/anh/db_ma_mp.png){#hinh:db-ma width=15cm}

Dự báo bộ mô phỏng thấp hơn 28 ngày gần nhất vì giai đoạn đó là mùa Trung thu; 28 ngày tới chưa có lịch khuyến mãi gửi trước nên mô hình coi như không khuyến mãi, và mức dự báo gần với cùng kỳ hai năm trước không khuyến mãi.

**Mô hình chạy khi bấm.** Người dùng chọn một mã và bấm "Chạy mô hình": hệ thống đọc dữ liệu, dựng 28 ngày tương lai, học lại LightGBM trên toàn bộ lịch sử và Prophet cho mã đó, rồi ghép theo trọng số đã chọn; từng bước hiện trên màn hình kèm thời gian (khoảng 30–50 giây trên máy của đề tài). Kết quả được đối chiếu với bản đã lưu trong cơ sở dữ liệu và trùng tới sai số làm tròn của máy (@hinh:db-chay).

![Mô hình chạy khi bấm, từng bước kèm thời gian](reports/word/anh/db_chay_mp.png){#hinh:db-chay width=15cm}

**Giải thích theo yếu tố.** Với một ngày bất kỳ trong 28 ngày tới, màn hình hiện công thức ghép (ví dụ: 90% × LightGBM + 10% × Prophet), rồi tách từng phần:

- LightGBM: mức nền nhân với hệ số của 9 nhóm yếu tố (đặc điểm mã hàng, mức bán gần đây, cùng kỳ năm trước, lễ và sự kiện, thứ trong tuần, khuyến mãi, thời điểm trong tháng và năm, Tết, sale sàn thương mại điện tử). Các hệ số lấy từ đóng góp SHAP của mô hình cây; vì mô hình dùng liên kết logarit, tích các hệ số bằng đúng dự báo.
- Prophet: xu hướng cộng mùa tuần, mùa năm, ngày lễ, khuyến mãi.
- Trên M5, phần RNN chỉ có con số tổng: mạng nơ-ron không tách được đóng góp theo yếu tố. Màn hình nói rõ điều này (@hinh:db-giai-thich-m5); @hinh:db-giai-thich là ví dụ trên bộ mô phỏng.

![Giải thích dự báo một ngày theo từng yếu tố, bộ mô phỏng](reports/word/anh/db_giai_thich_mp.png){#hinh:db-giai-thich width=15cm}

![Giải thích dự báo trên bộ M5: phần RNN chỉ có con số tổng](reports/word/anh/db_giai_thich_m5.png){#hinh:db-giai-thich-m5 width=15cm}

**Thử nếu bật khuyến mãi.** Người dùng chọn một khoảng ngày, hệ thống bật khuyến mãi trong khoảng đó và dự báo lại **không học lại mô hình**, so với dự báo gốc và với mức tăng **lịch sử cùng mùa** của chính mã đó (tỉ số giữa ngày khuyến mãi và trung bình 28 ngày không khuyến mãi trước đó). Trên toàn kho (121 mã, khuyến mãi 7 ngày), mô hình tăng trung vị × 1,61, lịch sử cùng mùa × 1,65; tương quan thứ hạng giữa hai cách đo là 0,39. Nghĩa là mô hình học được mức tác động chung khá đúng, nhưng chưa phân biệt tốt mã nào tăng mạnh, mã nào tăng ít khi khuyến mãi. Bộ M5 không có lịch khuyến mãi gốc nên phần này được ẩn. @hinh:db-thu-neu là ví dụ cho một mã, @hinh:db-toan-kho là so sánh trên toàn kho.

![Thử nếu bật khuyến mãi cho một mã](reports/word/anh/db_thu_neu_mp.png){#hinh:db-thu-neu width=15cm}

![So sánh toàn kho: mức tăng khi khuyến mãi theo mô hình và theo lịch sử cùng mùa](reports/word/anh/db_toan_kho_mp.png){#hinh:db-toan-kho width=15cm}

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

- **Sáu ô chỉ số:** WMAPE, mức giảm so với cách đơn giản nhất (lặp lại tuần gần nhất, tiêu chí của đồ án là giảm ít nhất 20%), Bias, MAE, RMSE và MASE (sai số chia cho sai số của lặp lại tuần trên 365 ngày trước mốc); thời gian chạy ghi ngay dưới.
- **Biểu đồ đủ năm chỉ số:** năm khung WMAPE, MAE, RMSE, MASE và Bias, mỗi khung đặt thuật toán vừa chạy cạnh lặp lại tuần gần nhất trên cùng các ngày được chấm; MASE có vạch 1, Bias có vạch 0. Dòng phát hiện bên dưới đếm thuật toán tốt hơn ở mấy trong năm chỉ số.
- **Biểu đồ dự báo và số thật:** 8 tuần trước mốc và các ngày được chấm, có cả đường của cách đơn giản nhất để so.
- **Biểu đồ sai số theo số ngày dự báo trước:** cho thấy dự báo càng xa thì sai càng nhiều đến đâu.
- **Cột dữ liệu mô hình dựa vào (LightGBM):** 15 cột có tổng mức giảm sai số (gain) lớn nhất, tô màu theo nhóm yếu tố; với thuật toán khác là sai số theo từng mã hoặc lệch từng ngày.
- **Quá trình huấn luyện** (mục riêng, @hinh:man-huan-luyen-lgb, @hinh:man-huan-luyen-rnn):
  - Bảng cấu hình và dữ liệu học: từng tham số (giá trị khác lần chạy chính của đồ án ghi kèm), khoảng lịch sử học, số đặc trưng đầu vào, số dòng học, số mô hình con, số tham số của mạng, thiết bị (CPU hay card đồ họa) và thời gian học mỗi mốc.
  - Đường học: LightGBM là sai số theo số cây; RNN, LSTM là mất mát và sai số dự báo theo từng lượt học.
  - Phần riêng của thuật toán không học lặp: Prophet tách một mã thành xu hướng, mùa trong tuần, mùa trong năm, ngày lễ và khuyến mãi; hồi quy tuyến tính là hệ số của từng yếu tố, tô màu theo chiều làm tăng hoặc làm giảm; ARIMA, ETS là bậc hoặc dạng mô hình máy chọn cho từng mã.
  - Chẩn đoán sai số cho mọi thuật toán: biểu đồ dự báo so với thực tế (đường chéo là dự báo đúng) và phân bố sai số, tách dự báo thiếu và dự báo thừa.
- **So sánh các lần chạy:** mỗi lần bấm Thực thi được giữ lại; người dùng chọn chỉ số để so (WMAPE, MAE, RMSE, MASE hoặc Bias), vạch đứt là lặp lại tuần gần nhất. Biểu đồ chỉ đặt cạnh nhau các lần chạy cùng dữ liệu (cùng mục tiêu, phạm vi, mốc và tầm), nên đổi thuật toán hay tham số rồi chạy lại là thấy ngay cách nào tốt hơn.

**Giữ đúng phương pháp của đồ án:**

- **Cùng chương trình với đồ án.** Màn này gọi đúng các hàm học của đồ án (statsforecast, Prophet, LightGBM, mạng RNN/LSTM của đồ án); chỉ cho đổi tham số và không ghi gì vào cơ sở dữ liệu.
- **Không nhìn trước.** Mô hình chỉ thấy dữ liệu đến hết ngày mốc. Kiểm thử tự động đổi toàn bộ số liệu sau mốc thành số rác thì dự báo phải giữ nguyên.
- **Tách giai đoạn thử và giai đoạn kiểm tra.** Mặc định thử trên giai đoạn kiểm định. Giai đoạn kiểm tra được đồ án dùng đúng một lần với cấu hình đã chốt, nên ở đây chỉ để xem; màn hình ghi rõ không dùng kết quả này để chọn tham số.
- **Số lượng hàng tồn kho được tính từ dự báo nhu cầu, không dự báo thẳng.** Thuật toán đã chọn dự báo nhu cầu từng ngày. Tồn kho dự kiến của từng ngày bằng tồn kho ngày mốc cộng hàng nhập theo lịch, trừ dự báo nhu cầu cộng dồn, và không cho âm. Kết quả được so với tồn kho thật, nên sai số dự báo nhu cầu truyền thẳng vào con số tồn kho: càng xa mốc càng lệch. Màn hình ghi kèm sai số của phần dự báo nhu cầu bên trong.
  - Giả định: lịch nhập hàng 28 ngày tới đã biết (đơn đã đặt, hàng đang về). Kiểm thử tự động xác nhận rằng nếu dự báo nhu cầu đúng bằng lượng xuất thật thì tồn kho dự kiến trùng tồn kho thật từng ngày, theo đẳng thức tồn kho.
  - Dự báo thẳng chuỗi tồn kho và lượng nhập kho vẫn chọn được, nhưng chỉ để so sánh: hai đại lượng này phụ thuộc vào chính quyết định đặt hàng của kho.
- **Hiệu chỉnh lệch tự động không nhìn trước.** Màn chạy thêm mốc 28 ngày trước mốc được chọn. Hệ số hiệu chỉnh bằng tổng thực tế chia tổng dự báo của mốc đó, chặn trong khoảng 0,5–2. Khoảng 28 ngày này kết thúc đúng ngày mốc, nên hệ số chỉ dùng số liệu đã có. Màn hiện sai số trước và sau hiệu chỉnh. Trên các mốc quanh Tết, hiệu chỉnh có thể làm sai số tăng, vì lệch của tháng trước không giống tháng Tết.

![Màn Thử nghiệm mô hình: ba bước và nút Thực thi (LightGBM, cấu hình chính của đồ án, nhóm A, mốc 30/09/2024)](reports/word/anh/man_thu_nghiem.png){#hinh:man-thu-nghiem width=15cm}

![Kết quả thực thi: sáu ô chỉ số và biểu đồ đủ năm chỉ số, so với lặp lại tuần gần nhất](reports/word/anh/man_thu_nghiem_ket_qua.png){#hinh:man-thu-nghiem-kq width=16cm}

@hinh:man-thu-nghiem-kq là kết quả của lần chạy ở @hinh:man-thu-nghiem: với mục tiêu số lượng hàng tồn kho, LightGBM tốt hơn lặp lại tuần gần nhất ở 4/5 chỉ số (WMAPE 10,4% so với 12,3%); riêng Bias lệch nhiều hơn (+1,5% so với −0,1%). Đây là một mốc của giai đoạn kiểm định, chỉ để minh họa màn hình; kết quả trên toàn tập kiểm tra ở mục @muc:ton-tu-du-bao.

**Quá trình huấn luyện.** Mục này cho thấy mô hình học như thế nào, bằng số đo ngay trong lần chạy, không phải hình minh họa. Với LightGBM, màn hình lấy mô hình đã học xong rồi tính lại sai số khi chỉ dùng k cây đầu (k từ 1 đến số cây), trên một mẫu 5.000 dòng của dữ liệu học và trên 28 ngày sau mốc của mọi mã; cách tính này chỉ đọc mô hình, không học lại. Với RNN, LSTM, sau mỗi lượt học màn hình cho mạng dự báo 28 ngày sau mốc rồi đưa mạng về chế độ học; kiểm thử tự động xác nhận trọng số học ra giống hệt khi không đo. Đường "28 ngày cần đoán" chỉ để quan sát: không dùng để dừng học sớm hay chọn tham số, vì tham số được chọn trên giai đoạn kiểm định (mục @muc:o4-5-3).

![Đường học của LightGBM: sai số theo số cây trên dữ liệu học và trên 28 ngày cần đoán (cùng lần chạy với @hinh:man-thu-nghiem)](reports/word/anh/man_huan_luyen_lgb.png){#hinh:man-huan-luyen-lgb width=14cm}

Lần chạy LightGBM ở @hinh:man-thu-nghiem dùng đúng cấu hình của đồ án: 3 mô hình theo tầm, 600 cây, 67 đặc trưng đầu vào, 118.215 dòng học từ 121 mã trong một năm trước mốc. Trên @hinh:man-huan-luyen-lgb, sai số trên dữ liệu học giảm đều tới 22,4% ở cây thứ 600, còn sai số trên 28 ngày cần đoán dừng ở khoảng 41,7% từ cây thứ 350 trở đi: thêm cây chỉ làm mô hình khớp dữ liệu học hơn, không đoán tốt hơn, nhưng cũng không làm sai số tăng. Con số 41,7% là sai số nhu cầu từng ngày của cả 121 mã, khác với 10,4% ở @hinh:man-thu-nghiem-kq là sai số tồn kho dự kiến của 28 mã nhóm A; tồn kho cộng dồn nhu cầu nhiều ngày nên sai số từng ngày bù trừ nhau.

![Đường học của RNN: mất mát trên dữ liệu học và sai số dự báo 28 ngày theo từng lượt (1 mạng, 10 lượt, cùng mốc)](reports/word/anh/man_huan_luyen_rnn.png){#hinh:man-huan-luyen-rnn width=14cm}

Với RNN ở cấu hình nhanh của màn này (1 mạng, 10 lượt, 37.051 tham số, học trên card đồ họa RTX 3050), mất mát trên dữ liệu học giảm từ 0,5695 xuống 0,3582, nhưng sai số dự báo 28 ngày dao động 42–46%, thấp nhất 42,2% ở lượt 3 (@hinh:man-huan-luyen-rnn). Đây là dấu hiệu học thêm không giúp đoán tốt hơn ở mốc này; đồ án vẫn giữ cấu hình của lần chạy chính (3 mạng, 30 lượt), không chỉnh theo kết quả của một mốc.

**Rút ngắn thời gian chạy.** Thời gian đo trên máy của đề tài (19/11/2026, một mốc dự báo, đo sau một lần chạy khởi động) cho thấy phần chậm nằm ở ba chỗ, và màn này xử lý từng chỗ như @bang:toc-do-thu-nghiem.

Table: Thời gian chạy và cách rút ngắn {#bang:toc-do-thu-nghiem}

| Thuật toán | Cấu hình của đồ án | Cách nhanh hơn trên màn này |
|---|---|---|
| LightGBM (121 mã) | 3 mô hình theo tầm, 600 cây: khoảng 16 giây | 1 mô hình hoặc 200 cây: khoảng 8 giây; cả hai: khoảng 3 giây |
| ARIMA | Tự chọn bậc: khoảng 6–10 giây mỗi mã (28 mã nhóm A: khoảng 4 phút) | Tự đặt bậc: khoảng 0,2 giây mỗi mã; chấm ít mã hơn |
| RNN, LSTM | 3 mạng × 30 lượt học: khoảng 2 phút trên card đồ họa | Mặc định 1 mạng × 10 lượt: khoảng 12–15 giây; ít mẫu mỗi lượt hơn |
| Prophet | Khoảng 1–2 giây mỗi mã | Bỏ phần tính khoảng bất định khi dự báo (không đổi con số dự báo); chấm ít mã hơn |
| Mọi thuật toán | | Chạy lại đúng cài đặt cũ thì dùng lại kết quả, không chạy lại; dữ liệu đọc một lần cho cả phiên |

Các kết quả chính của đồ án vẫn chạy một lần bằng cấu hình đầy đủ và được lưu vào cơ sở dữ liệu; dashboard chỉ đọc lại, nên mở màn nào cũng có số ngay.

## Dữ liệu cho Power BI {#muc:power-bi}

Ngoài dashboard dành cho người lập kế hoạch, dữ liệu được xuất cho Power BI để quản lý dựng báo cáo theo nhu cầu riêng. Chương trình `src/xuat_power_bi.py` đọc cơ sở dữ liệu (chỉ đọc) và ghi sáu tệp CSV theo mô hình hình sao: ba bảng danh mục (`dim_sku`, `dim_ngay`, `dim_chinh_sach`) và ba bảng sự kiện (`fact_du_bao`, `fact_ket_qua_sku`, `fact_ton_kho_ngay`). Hàng đang về và trạng thái cảnh báo được tính bằng cùng hàm với dashboard để hai nơi không lệch số; tệp `so_doi_chieu.md` ghi sẵn các con số (Fill Rate, chi phí, WMAPE) để tự kiểm tra sau khi dựng báo cáo. Luồng xử lý ở @hinh:power-bi.

## Kiểm thử và kiểm chứng {#muc:kiem-thu}

Hệ thống được kiểm chứng ở bốn mức:

1. **Kiểm thử tự động các hàm tính toán:** 259 bài kiểm thử (pytest), bao phủ làm sạch, đặc trưng, khung đánh giá, công thức tồn kho, gom đơn, chấm điểm nhà cung cấp, trữ hàng livestream, sổ số liệu, chương trình so sánh kết quả và cách đọc lược đồ cơ sở dữ liệu để vẽ ERD. Toàn bộ đạt.
2. **Tái lập giữa các thành phần:** hàm "Thử nếu" của dashboard dùng đúng công thức của mô phỏng và tái lập đủ 127.776/127.776 dòng điểm đặt hàng và lượng đặt; gom đơn với k = 0 trùng từng dòng với mô phỏng; nạp lại cơ sở dữ liệu cho bảng tồn kho và dự báo trùng khớp từng dòng; mô hình chạy khi bấm trên màn Dự báo trùng dự báo đã lưu tới sai số làm tròn của máy.
3. **Thử giao diện bằng thao tác thật:** mọi màn được mở và bấm trong trình duyệt Edge điều khiển tự động (không chỉ kiểm thử mã), kiểm tra không có lỗi hiển thị, không tràn ngang, trên cả kích thước màn hình máy tính và điện thoại. Cách thử này bắt được những lỗi mà kiểm thử mã không thấy (mục @muc:kho-khan).
4. **Chạy lại toàn bộ từ đầu** (mục @muc:ket-qua-chay-lai).

Ngoài ra, các sơ đồ trong đồ án được vẽ bằng chương trình (`src/ve_so_do.py`): chương trình kiểm tra mọi đường dẫn tệp ghi trên sơ đồ có tồn tại, các con số ghi trên sơ đồ còn đúng trong mã nguồn, và ERD được đọc trực tiếp từ lược đồ cơ sở dữ liệu; đổi mã nguồn mà quên sửa sơ đồ thì lệnh vẽ báo lỗi.

## Kết quả chạy lại toàn bộ hệ thống {#muc:ket-qua-chay-lai}

Tiêu chí "tin cậy" của đề tài là: chạy lại toàn bộ từ đầu bằng các lệnh ghi sẵn phải ra đúng kết quả. Lần chạy lại thực hiện ngày 10–12/11/2026 trên một bản sạch chỉ gồm các tệp mã nguồn đã lưu trong Git và dữ liệu đầu vào, không có bất kỳ kết quả cũ nào (luồng ở @hinh:chay-lai). Toàn bộ 114 bước, chia 7 giai đoạn, chạy tuần tự trong khoảng 11 giờ máy, kể cả các bước học sâu trên card đồ họa.

So từng tệp kết quả với bản đang có: **226 tệp giống hệt**; 8 tệp khác nhưng **không lệch con số nào** (@bang:tep-khac).

Table: Tám tệp khác giữa lần chạy lại và bản hiện có {#bang:tep-khac}

| Tệp | Vì sao khác | Số liệu |
|---|---|---|
| Bảng so sánh mô hình trên tập kiểm tra (2 tệp) | Bản cũ tạo trước khi có TiDE, N-HiTS, TFT nên thiếu 4 dòng; đã tạo lại | 22 dòng chung giống hệt |
| Báo cáo dự báo 28 ngày tới | Bản cũ tạo bằng phiên bản chương trình trước (có cột "khoảng 80% của tổng" bị cộng sai, phiên bản sau đã bỏ) | Dự báo giống hệt |
| Báo cáo và tệp trạng thái của TiDE, N-HiTS, TFT (2 tệp) | Phiên bản sau ghi thêm cỡ lô huấn luyện | Giống hệt |
| Báo cáo và tệp trạng thái vòng 4 (2 tệp) | Lần chạy gốc chạy một bước hai lần nên nhật ký có thêm một dòng | Giống hệt |
| Sổ số liệu đồ án | Chép lại nội dung của các tệp trên | Giống hệt |

Lần chạy lại còn phát hiện ba lỗi về thứ tự các bước trong chính chương trình chạy lại (không phải lỗi trong kết quả): một bước của vòng 4 cần cơ sở dữ liệu nhưng được xếp trước bước nạp; kho dựng từ M5 được dựng trước khi có kết quả TiDE, N-HiTS, TFT; sơ đồ báo cáo kiểm tra tệp Word chưa được tạo. Cả ba đã sửa và chạy lại các bước liên quan; kết quả sau sửa khớp như trên.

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

Các tiêu chí về tồn kho đạt trên bộ mô phỏng nhưng **lợi ích gần như biến mất trên kho dựng từ số bán thật M5** (chi phí liên quan chỉ giảm 1,7% so với dự báo mốc, mục @muc:o4-7-4). Đây là kết quả quan trọng nhất cần đọc cùng với bảng trên.

## Thảo luận {#muc:o4-10}

1. **Dự báo:** trên số bán thật, mô hình kết hợp (cây tăng cường + Prophet + RNN) giảm sai số 13,8% so với trung bình trượt. Trên dữ liệu mô phỏng mức giảm là 39%, nhưng con số này lạc quan vì dữ liệu sinh từ chính các yếu tố mô hình biết trước.
2. **Tồn kho:** giá trị của dự báo tốt hơn phụ thuộc mạnh vào cơ cấu mặt hàng. Khi có nhiều hàng mùa vụ, hàng theo dịp (bộ mô phỏng), chi phí liên quan giảm 35%; khi hàng chủ yếu bán đều (M5), chỉ giảm 1,7%. Khoảng 92% lợi ích trên bộ mô phỏng nằm ở nhóm Z.
3. **Quy trình quan trọng hơn mô hình:** những cải thiện lớn nhất đến từ cách dùng dữ liệu (dự báo theo tầm, so theo âm lịch, cập nhật mỗi tuần, chọn quy tắc đặt hàng riêng cho hàng mùa vụ), không từ mô hình phức tạp hơn hay dò tham số.
4. **Kỷ luật đánh giá:** tập kiểm định "êm" đã từng chọn nhầm mô hình; luật ghi trước và tập kiểm tra dùng một lần khiến một số quyết định trông "kém" trên test (giữ `ket_hop_v4` thay vì RNN, giữ AI + hiệu chỉnh thay vì AI) nhưng đảm bảo con số báo cáo không bị chọn theo đề thi.
5. **Kết quả âm tính có giá trị:** học sâu không đạt luật trên bộ mô phỏng, cảnh báo lệch không đạt luật ở cả hai bộ, giả thuyết về chi phí đặt bị bác bỏ. Các kết quả này cho biết hệ thống không nên làm gì.

Phần Kết luận tổng kết các kết quả này thành đề xuất áp dụng cho kho tổng của chuỗi siêu thị.