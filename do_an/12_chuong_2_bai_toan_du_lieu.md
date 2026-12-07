# MÔ TẢ BÀI TOÁN VÀ DỮ LIỆU

Chương này trình bày bài toán mà đề tài giải quyết và dữ liệu dùng để giải quyết nó. Vì đề tài không sử dụng số liệu của một đơn vị cụ thể, bài toán được phát biểu cho một **kho tổng của chuỗi siêu thị nói chung**. Bài toán được kiểm tra trên hai bộ dữ liệu bổ sung cho nhau: bộ **M5** chứa số bán thật của chuỗi bán lẻ Walmart (Mỹ), và bộ **mô phỏng** được xây dựng để thể hiện các nghiệp vụ đặc thù của kho hàng tiêu dùng tại Việt Nam.

## 3.1. Bối cảnh: kho tổng của chuỗi siêu thị {#muc:o3-1}
Kho tổng (trung tâm phân phối) là điểm tập trung hàng hóa giữa các nhà cung cấp và hệ thống cửa hàng của một chuỗi bán lẻ. Hàng từ nhà cung cấp về kho theo đơn đặt hàng của kho, được lưu trữ, rồi xuất đi các cửa hàng theo nhu cầu bán ra của từng cửa hàng, và với một số chuỗi còn phục vụ thêm đơn hàng trực tuyến (Chopra, 2019, chương 4). Với các chuỗi bán lẻ Việt Nam, nhu cầu hàng hóa của các siêu thị, cửa hàng được tập hợp về các trung tâm phân phối, nơi kết nối nhu cầu của doanh nghiệp bán lẻ với nhà cung cấp và vận chuyển hàng tới cửa hàng; chuỗi Vinmart là một ví dụ có liên kết hệ thống cửa hàng, nhà cung cấp và các trung tâm phân phối (Đặng Thị Hương và Vũ Thị Minh Hiền, 2019).

Luồng hàng và luồng thông tin của kho tổng:

- **Nhà cung cấp → kho tổng:** kho đặt theo từng mã hàng (SKU); hàng về sau một thời gian chờ (lead time) khác nhau giữa các nhà cung cấp và dao động giữa các lần giao.
- **Kho tổng → cửa hàng:** lượng xuất mỗi ngày phản ánh nhu cầu bán ra, chịu tác động của chu kỳ tuần, mùa vụ, lễ, khuyến mãi và sự kiện bất thường.
- **Thông tin biết trước** tại thời điểm đặt hàng: lịch lễ, lịch khuyến mãi, sale sàn thương mại điện tử.
- **Thông tin không biết trước:** bão lũ, dịch bệnh, đơn lớn đột xuất, nhà cung cấp giao chậm; giải thích được sau khi xảy ra nhưng không dùng được để dự báo.

Giữ nhiều hàng thì tốn chi phí lưu kho và có nguy cơ tồn đọng; giữ ít thì cửa hàng thiếu hàng, mất doanh thu. Vì vậy chất lượng dự báo và cách chuyển dự báo thành lượng đặt quyết định trực tiếp chi phí và mức phục vụ của kho. Do đó kết quả của đề tài được đo bằng kết quả vận hành kho (Fill Rate, tồn kho bình quân, chi phí liên quan), không chỉ bằng sai số dự báo.

## 3.2. Phát biểu bài toán {#muc:o3-2}
### 3.2.1. Quyết định cần đưa ra {#muc:o3-2-1}
Với mỗi mã hàng, tại mỗi ngày làm việc, kho cần trả lời ba câu hỏi:

- **Có cần đặt hàng hôm nay không?** Đặt khi lượng tồn kho cộng hàng đang về không đủ phục vụ nhu cầu trong thời gian chờ hàng.
- **Đặt bao nhiêu?** Cân bằng giữa chi phí mỗi lần đặt hàng và chi phí giữ hàng trong kho.
- **Giữ bao nhiêu hàng dự phòng?** Đủ để hấp thụ sai số dự báo và dao động của thời gian giao hàng.

Để trả lời, bài toán được chia thành hai bước nối tiếp nhau:

- **Dự báo nhu cầu** theo ngày cho từng mã hàng, tầm dự báo 28 ngày. Tầm 28 ngày được chọn để lớn hơn thời gian chờ hàng dài nhất trong dữ liệu (15 ngày), nên tại thời điểm đặt hàng luôn có dự báo phủ hết khoảng chờ.
- **Chuyển dự báo thành tham số tồn kho:** tồn kho an toàn (Safety Stock, SS), điểm đặt hàng lại (Reorder Point, ROP) và lượng đặt hàng (Q, theo EOQ hoặc quy tắc được chọn), rồi vận hành chính sách đó qua từng ngày để đo kết quả.

### 3.2.2. Đầu vào, đầu ra, mục tiêu và ràng buộc {#muc:o3-2-2}
Table: Phát biểu bài toán {#bang:phat-bieu-bai-toan}
| Thành phần | Nội dung |
|---|---|
| **Đầu vào** | Lịch sử xuất kho theo ngày của từng mã; lịch thông tin biết trước (thứ trong tuần, ngày lễ, Tết âm lịch, khuyến mãi đã lên lịch, sale sàn thương mại điện tử); thông tin mã hàng (giá vốn, giá bán, nhóm hàng, nhà cung cấp); thông tin nhà cung cấp (lead time trung bình và độ lệch chuẩn, lượng đặt tối thiểu); chi phí đặt hàng mỗi lần, tỉ lệ chi phí lưu kho |
| **Đầu ra** | Dự báo nhu cầu 28 ngày tới cho từng mã, kèm khoảng dự báo; SS, ROP, Q của từng mã; danh sách mã cần đặt hôm nay và lượng đặt đề xuất |
| **Mục tiêu** | Giảm **chi phí liên quan** = chi phí đặt hàng + chi phí lưu kho + lợi nhuận mất do thiếu hàng, trong khi giữ mức phục vụ mục tiêu |
| **Ràng buộc** | Mức phục vụ mục tiêu 95% (xác suất không hết hàng trong một chu kỳ đặt hàng); lead time của từng nhà cung cấp; lượng đặt tối thiểu (MOQ); kho nghỉ một số ngày (Tết, lễ) nên không nhận, không xuất hàng; dự báo chỉ được dùng thông tin đã biết tại thời điểm lập |
| **Ràng buộc phụ** (phân tích riêng, Chương 4) | Hạn sử dụng của hàng dễ hỏng; sức chứa kho; gom đơn theo nhà cung cấp |

Đầu vào là những gì kho đã có, đầu ra là con số dùng được ngay (dự báo, SS, ROP, Q); lời giải rẻ hơn mà không giữ mức phục vụ 95% không được chấp nhận. Lợi nhuận mất được đưa vào hàm mục tiêu thay cho một "chi phí thiếu hàng" ước đoán: khi cửa hàng hết hàng, khoản mất đi là phần lợi nhuận của số hàng không bán được (giá bán trừ giá vốn). Cách tính này dùng được ngay từ dữ liệu giá, không cần giả định thêm một hệ số phạt.

### 3.2.3. Chỉ số đánh giá {#muc:o3-2-3}
Bài toán được đánh giá ở cả hai bước, theo các chỉ số đã định nghĩa ở Chương 1 (@bang:cac-chi-so-sai-so, @bang:chi-so-danh-gia-hieu). Với dự báo, chỉ số chính là **WMAPE** (không vô hạn khi nhu cầu bằng 0 như MAPE, mã bán nhiều có trọng số lớn hơn), luôn kèm **Bias** để biết dự báo thiếu hay thừa có hệ thống; MAE, RMSE, MASE là bổ sung. Với tồn kho, chỉ số chính là **Fill Rate** và **chi phí liên quan** (hàm mục tiêu ở @bang:phat-bieu-bai-toan, dùng để chọn chính sách), kèm số ngày-mã thiếu hàng, tồn kho bình quân, số ngày tồn và vòng quay.

Tiêu chí đạt được đặt ra từ đầu đề tài: mô hình dự báo được chọn giảm WMAPE ít nhất 20% so với Seasonal Naive; chính sách tồn kho dựa trên dự báo đạt Fill Rate từ 95% trở lên mà tồn kho bình quân không cao hơn cách đặt hàng hiện có.

## 3.3. Hai bộ dữ liệu {#muc:o3-3}
### 3.3.1. Vì sao dùng hai bộ dữ liệu {#muc:o3-3-1}
Đề tài không có số liệu xuất nhập tồn của một kho Việt Nam cụ thể. Các bộ dữ liệu công khai có số bán thật, như M5, lại thiếu những thông tin mà bài toán kho cần: không có tồn kho, không đánh dấu ngày hết hàng, không có nhà cung cấp, không có lịch khuyến mãi, tên hàng được ẩn danh, và không có các yếu tố riêng của Việt Nam như Tết âm lịch hay bão. Ngược lại, một bộ dữ liệu mô phỏng có thể chứa đủ các nghiệp vụ đó, nhưng quy luật của nó do chính người mô phỏng đặt ra, nên dễ làm mô hình trông tốt hơn thực tế.

Vì vậy hai bộ được dùng với vai trò khác nhau:

- **Bộ M5 (số bán thật)** là cơ sở chính để đánh giá **dự báo**: mô hình tốt đến đâu trên nhu cầu thật.
- **Bộ mô phỏng** dùng để xây dựng và minh họa **quy trình nghiệp vụ kho**: làm sạch dữ liệu có lỗi, nhận diện hết hàng, xử lý Tết và bão, hàng chỉ bán theo mùa, hạn sử dụng, gom đơn theo nhà cung cấp.
- Phần **tồn kho** được báo trên cả hai bộ, kể cả khi kết quả trên hai bộ khác nhau.

### 3.3.2. Bộ M5: số bán thật của Walmart {#muc:o3-3-2}
M5 là bộ dữ liệu của cuộc thi dự báo M5 (2020), gồm số bán theo ngày của khoảng 3.000 mã hàng tại 10 cửa hàng Walmart ở ba bang của Mỹ, kèm giá bán theo tuần và lịch sự kiện (Makridakis, Spiliotis và Assimakopoulos, 2022).

Bộ dữ liệu được công bố chính thức trên Kaggle, tại trang cuộc thi *M5 Forecasting – Accuracy* do Đại học Nicosia tổ chức (University of Nicosia, 2020); đề tài dùng bản sao công khai trên Zenodo (bản ghi 12636070), đã đối chiếu khớp mô tả chính thức ở mọi hạng mục (3.049 mặt hàng, 10 cửa hàng, 3 bang, 30.490 dòng mặt hàng × cửa hàng, 1.941 ngày bán từ 29/01/2011 đến 22/05/2016, lịch sự kiện 1.969 ngày) và ghi mã băm SHA-256 từng tệp để so lại khi cần.

Để dùng cho bài toán kho tổng, bộ M5 được chuyển đổi như sau (`src/nguon/m5.py` và `src/nguon/m5_kho.py`, có kiểm thử tự động):

- **Cộng số bán của 10 cửa hàng** thành nhu cầu của một kho tổng phục vụ 10 cửa hàng. Số bán được **giữ nguyên**, không chỉnh sửa.
- **Chọn mẫu 121 mã hàng** ngẫu nhiên, phân tầng theo phòng ban (thực phẩm, gia dụng, hàng sở thích), hạt giống cố định, không nhìn vào số bán khi chọn. Số mã bằng bộ mô phỏng để hai bộ so được với nhau về quy mô.
- Giữ nguyên năm của dữ liệu (2011–2016), **không đặt tên hàng giả** cho các mã đã bị ẩn danh.

Quy mô bộ dữ liệu sau chuyển đổi được tóm tắt ở @bang:quy-mo-bo-m5-sau.

Table: Quy mô bộ M5 sau chuyển đổi {#bang:quy-mo-bo-m5-sau}
| Hạng mục | Giá trị |
|---|---|
| Số mã / nhóm hàng / nhà cung cấp | 121 / 7 / 7 |
| Thời gian | 29/01/2011 – 22/05/2016 (1.941 ngày) |
| Số dòng (mã × ngày) | 234.861 |

*Mỗi phòng ban của M5 được coi là một nhà cung cấp (giả định).*

Số dòng 234.861 = 121 mã × 1.941 ngày, mỗi mã đủ một dòng mỗi ngày; M5 chỉ có 7 nhóm hàng và 7 nhà cung cấp giả định.

### 3.3.3. Bộ mô phỏng: nghiệp vụ kho hàng tiêu dùng tại Việt Nam {#muc:o3-3-3}
Bộ mô phỏng được sinh bằng chương trình Python với hạt giống cố định (`src/sinh_du_lieu.py`), chạy lại ra đúng bộ dữ liệu. Bộ dữ liệu đại diện cho kho tổng của một chuỗi siêu thị, bách hóa ở miền Bắc: 17 nhóm hàng lẫn lộn, đơn vị tính theo thùng, giao hàng cho các cửa hàng của chuỗi. Quy mô của bộ dữ liệu ở @bang:quy-mo-bo-mo-phong.

Table: Quy mô bộ mô phỏng {#bang:quy-mo-bo-mo-phong}
| Hạng mục | Giá trị |
|---|---|
| Số mã / nhóm hàng / nhà cung cấp | 121 / 17 / 14 |
| Thời gian | 01/10/2023 – 30/09/2026 (1.096 ngày), gồm 3 mùa Tết và 3 mùa Trung thu |
| Số dòng thô / sạch / đã sửa | 132.814 / 132.616 / 687 |
| Lead time của nhà cung cấp | 1 – 15 ngày |

Bộ mô phỏng ngắn hơn nhưng chi tiết hơn (17 nhóm hàng, 14 nhà cung cấp); 132.616 dòng = 121 mã × 1.096 ngày, 198 dòng trùng bị loại, 687 dòng được sửa, không mất ngày nào.

Các hiện tượng được đưa vào dữ liệu gồm:

- **Mùa vụ và chu kỳ:** bốn mùa miền Bắc, chu kỳ tuần, xu hướng năm riêng từng mã; hàng chỉ bán dịp lễ (mứt Tết, bánh trung thu) gần như không bán ngoài mùa.
- **Ngày lễ:** 11 dịp lễ, mỗi dịp có cửa sổ ảnh hưởng trước và sau (Tết bắt đầu từ 28 ngày trước, Trung thu 25 ngày, Noel 20 ngày). Tết và Trung thu theo âm lịch nên đổi ngày dương lịch mỗi năm.
- **Khuyến mãi và sale:** 1.338 đợt khuyến mãi theo mã; các đợt sale 11.11, 12.12, Black Friday.
- **Cú sốc:** bão lũ theo ba pha (mua tích trữ trước bão, cứu trợ sau bão, giao hàng chậm), nắng nóng, rét đậm, dịch bệnh, tin đồn tăng giá, sự kiện thể thao, đơn hàng lớn đột xuất, nhà cung cấp giao chậm.
- **Vận hành:** kho nghỉ Tết và lễ, hết hàng, và các lỗi nhập liệu được cài sẵn (dòng trùng, thiếu số xuất, số xuất bị nhập sai gấp 10 hoặc 100 lần) để kiểm thử quy trình làm sạch.

Giá bán của 37 mã được cập nhật theo giá bán lẻ tra công khai tại thời điểm làm đề tài (24/10/2026; nguồn từng mã ghi trong `data/reference/gia_thi_truong.csv`), vì một số giá mô phỏng ban đầu lệch xa giá thật. Giá vốn suy từ giá bán và biên lãi giả định của từng mã.

### 3.3.4. Phần nào là số thật, phần nào là giả định {#muc:o3-3-4}
Đây là điểm cần đọc kỹ trước khi đọc kết quả ở Chương 4. @bang:nguon-goc-cac-thanh-phan tách rõ nguồn gốc của từng thành phần dữ liệu.

Table: Nguồn gốc các thành phần dữ liệu {#bang:nguon-goc-cac-thanh-phan}
| Thành phần | Bộ M5 | Bộ mô phỏng |
|---|---|---|
| Nhu cầu (số xuất kho) | **Thật**: tổng số bán 10 cửa hàng Walmart | Mô phỏng |
| Giá bán | **Thật**: giá Walmart theo tuần, trung bình theo mã, quy đổi 25.000 đ/USD (tỉ giá là giả định); không phải giá Việt Nam | 37 mã theo giá bán lẻ thật tại Việt Nam, còn lại mô phỏng |
| Giá vốn | Biên lãi gộp **đo từ dữ liệu thật Dominick's** (một chuỗi siêu thị khác ở Mỹ, 1989–1997) theo nhóm: thực phẩm 22,0%, gia dụng 16,6%, hàng khác 21,4% | Giả định theo mã |
| Lịch sự kiện | **Thật**: lịch sự kiện của M5 (lễ, thể thao, ngày phát tem phiếu thực phẩm) | Ngày lễ, ngày bão, lịch thi đấu thể thao là ngày **thật**; mức tác động là giả định |
| Khuyến mãi | **Suy từ giá thật**: tuần có giá trung bình toàn chuỗi ≤ 95% trung vị 8 tuần trước | Mô phỏng |
| Tồn kho, hàng nhập, hết hàng | Không có trong M5. Tồn kho được tạo bằng một quy tắc đặt hàng kinh nghiệm (giả định) để làm phương án "hiện trạng" | Mô phỏng theo chính sách đặt hàng (s, Q) dựa trên dự báo có sai lệch của người lập kế hoạch |
| Lead time, chi phí đặt, chi phí lưu kho | **Giả định**: lead time 7 ± 1,5 ngày, chi phí đặt 165.000 đ/lần, lưu kho 20%/năm, MOQ 1 | Giả định theo nhà cung cấp và theo mã |

*Dữ liệu Dominick's do James M. Kilts Center for Marketing, Trường Kinh doanh Booth, Đại học Chicago cung cấp, chỉ dùng cho nghiên cứu học thuật; theo yêu cầu của đơn vị cung cấp, đề tài ghi công Kilts Center khi sử dụng (Kilts Center for Marketing, không ghi năm).*

Theo cột, ở M5 nhu cầu, giá và lịch sự kiện là thật, mọi thứ về tồn kho là giả định; ở bộ mô phỏng thì ngược lại. Vì vậy kết luận về **độ chính xác dự báo** dựa vào M5, về **quy trình kho** dựa vào bộ mô phỏng.

### 3.3.5. Dữ liệu gồm những gì {#muc:o3-3-5}
Dữ liệu của đề tài chia thành ba lớp:

- **Đầu vào:** những gì một kho ghi nhận được, gồm danh mục mã hàng, nhà cung cấp, giao dịch nhập – xuất – tồn hằng ngày và lịch biết trước (lễ, ngày kho nghỉ, khuyến mãi).
- **Trung gian:** kết quả làm sạch, phân nhóm mã hàng và bảng đặc trưng mà mô hình đọc.
- **Đầu ra:** dự báo, tham số tồn kho, kết quả mô phỏng và thử độ nhạy.

Hai bộ dữ liệu có **cùng cấu trúc 21 bảng**, nên cùng một chương trình, cùng một dashboard chạy được trên cả hai. @bang:thanh-phan-du-lieu liệt kê từng nhóm, các bảng và cột của nhóm đó, kèm số dòng ở mỗi bộ. Kiểu dữ liệu và khóa của từng cột nằm ở Phụ lục 1.

{{BANG_THANH_PHAN_DU_LIEU}}

*Dấu "—" là bảng không có trong bộ đó hoặc chưa nạp. Bộ M5 không có lỗi nhập liệu nên bảng sửa lỗi trống; lịch khuyến mãi của M5 được suy từ giá (mục @muc:o3-3-4).*

Hai bộ dùng chung tên bảng và số cột, chỉ khác số dòng, nên mọi khâu phía sau chạy trên cả hai bộ mà không sửa chương trình.

Mô hình dự báo không đọc thẳng các bảng trên mà đọc **bảng đặc trưng**. Đây là bảng gộp mỗi dòng một mã trong một ngày, gồm số liệu giao dịch và các cột tạo thêm từ lịch, sự kiện, thuộc tính mã hàng và các giá trị trễ (@bang:dac-trung).

Cột cuối của bảng cho biết thông tin đó **có biết trước** tại thời điểm lập dự báo hay không. Chỉ các cột biết trước được đưa vào 28 ngày tương lai. Các cột không biết trước (bão, nắng nóng, dịch bệnh, tin đồn tăng giá) chỉ dùng để giải thích sau khi sự việc đã xảy ra. Giá trị trễ và trung bình trượt được tính lại tại mỗi mốc dự báo, chỉ từ dữ liệu đến ngày mốc.

{{BANG_DAC_TRUNG}}

Theo cột cuối, chỉ các nhóm biết trước (lịch, Tết, sale – khuyến mãi, thuộc tính mã) dùng cho 28 ngày tới; giá trị trễ chỉ lấy phần trước ngày mốc. Bảng đặc trưng của bộ M5 có cùng các nhóm cột, chỉ khác ở hai điểm:

- Nhóm lễ, sự kiện dùng lịch sự kiện của M5 (lễ của Mỹ, ngày phát tem phiếu thực phẩm ở ba bang) thay cho lễ và sự kiện của Việt Nam.
- Có thêm cột đánh dấu những ngày mã hàng chưa lên kệ; những ngày này không được chấm điểm.

## 3.4. Đặc điểm của dữ liệu {#muc:o3-4}
### 3.4.1. Phân loại mã hàng theo ABC và XYZ {#muc:o3-4-1}
Phân loại ABC (theo giá trị xuất kho) và XYZ (theo độ biến động nhu cầu theo tháng, hệ số biến thiên) được tính **trên tập huấn luyện**, tức chỉ dùng dữ liệu trước giai đoạn kiểm tra, để việc phân nhóm không dùng thông tin tương lai. @bang:ma-tran-abc-xyz-so đếm số mã ở từng ô của hai cách phân loại, mỗi bộ dữ liệu ba cột.

Table: Ma trận ABC × XYZ (số mã) {#bang:ma-tran-abc-xyz-so}
| | Mô phỏng: X | Mô phỏng: Y | Mô phỏng: Z | M5: X | M5: Y | M5: Z |
|---|---:|---:|---:|---:|---:|---:|
| A | 20 | 3 | 5 | 27 | 14 | 0 |
| B | 19 | 6 | 15 | 26 | 8 | 0 |
| C | 32 | 1 | 20 | 31 | 14 | 1 |
| **Cộng** | **71** | **10** | **40** | **84** | **36** | **1** |

Khác biệt lớn nhất nằm ở **nhóm Z**: bộ mô phỏng có 40 mã mùa vụ, M5 chỉ 1 mã; chỉ bộ mô phỏng có hàng giá trị cao mà biến động mạnh (5 mã AZ, 15 mã BZ), nơi sai số dự báo tốn tiền nhất.

### 3.4.2. Kiểu nhu cầu, chu kỳ tuần và khuyến mãi {#muc:o3-4-2}
@bang:dac-diem-nhu-cau-cua đặt cạnh nhau các đặc điểm nhu cầu của hai bộ dữ liệu: quy mô xuất kho mỗi ngày, mỗi mã và kiểu nhu cầu. Hai dòng đầu đo quy mô (toàn kho và từng mã), dòng ba đo mức rời rạc, dòng bốn là số ngày kho đóng cửa, dòng năm là khuyến mãi; dòng cuối phân loại kiểu nhu cầu theo Syntetos – Boylan, dựa trên khoảng cách trung bình giữa hai lần phát sinh nhu cầu (ADI, ngưỡng 1,32) và bình phương hệ số biến thiên của lượng nhu cầu (CV², ngưỡng 0,49). Đơn vị hai bộ khác nhau: bộ mô phỏng tính theo thùng xuất kho, bộ M5 theo đơn vị bán lẻ.

Table: Đặc điểm nhu cầu của hai bộ {#bang:dac-diem-nhu-cau-cua}
| Đặc điểm | Bộ mô phỏng | Bộ M5 |
|---|---|---|
| Xuất kho mỗi ngày mở cửa (toàn kho): trung bình / trung vị | 7.435 / 6.864 thùng | 1.146 / 1.124 đơn vị |
| Xuất mỗi mã mỗi ngày: trung vị | 28,0 | 3,0 |
| Tỉ lệ ngày-mã có xuất bằng 0 | 6,8% | 30,1% |
| Ngày kho nghỉ | 38 ngày | 5 ngày |
| Khuyến mãi: số đợt / số mã có | 1.338 / 121 | 157 / 67 (suy từ giá) |
| Kiểu nhu cầu (Syntetos–Boylan) | đều 58, thất thường 54, rời rạc và thất thường 9 | đều 92, rời rạc 17, thất thường 7, rời rạc và thất thường 5 |

*Với M5, các ngày trước khi một mã lên kệ được tính là ngày bán 0 nhưng không dùng để chấm điểm dự báo.*

Trung vị một mã mô phỏng xuất 28 thùng/ngày, gấp hơn 9 lần M5 (3 đơn vị), còn M5 có 30,1% ngày không bán so với 6,8%, nên WMAPE hai bộ không so thẳng được.

Chu kỳ tuần của hai bộ ngược nhau (@bang:chu-ky-tuan-xuat-trung): kho mô phỏng xuất thấp nhất vào Chủ nhật, còn số bán ở cửa hàng của M5 cao nhất vào cuối tuần.

Table: Chu kỳ tuần (xuất trung bình theo thứ chia cho trung bình mọi ngày mở cửa) {#bang:chu-ky-tuan-xuat-trung}
| Bộ | Thứ Hai | Thứ Ba | Thứ Tư | Thứ Năm | Thứ Sáu | Thứ Bảy | Chủ nhật |
|---|---:|---:|---:|---:|---:|---:|---:|
| Mô phỏng | 1,02 | 1,05 | 1,04 | 1,07 | 1,15 | 1,16 | 0,53 |
| M5 | 0,96 | 0,89 | 0,87 | 0,87 | 0,98 | 1,23 | 1,20 |

Hai nhận xét khác từ hai bảng trên:

- Chu kỳ tuần ngược nhau vì kho tổng mô phỏng ít giao hàng Chủ nhật, còn M5 là số bán lẻ cao nhất cuối tuần; đây là một giới hạn của cách dựng kho tổng từ M5 (lượng xuất kho thay bằng tổng số bán cửa hàng).
- Khuyến mãi của M5 là ước lượng: 157 đợt suy từ những tuần giá giảm rõ, cùng quy tắc kiểm được trên Dominick's (82,8% số mã-tuần khuyến mãi có cờ), nhưng chưa đối chiếu được với lịch khuyến mãi thật của Walmart.

@hinh:chu-ky-tuan và @hinh:ma-tran-abc-xyz minh họa chu kỳ tuần và ma trận ABC × XYZ của bộ mô phỏng. Phân tích khám phá đầy đủ được trình bày ở Chương 4. Hai hình chỉ vẽ bộ mô phỏng vì đây là bộ mang bối cảnh kho Việt Nam; số tương ứng của M5 đã có trong hai bảng trên.

![Chu kỳ tuần của bộ mô phỏng](reports/eda/h03_chu_ky_tuan.png){#hinh:chu-ky-tuan width=12cm}

Cao nhất Thứ Sáu, Thứ Bảy (1,15 và 1,16), thấp nhất Chủ nhật (0,53) vì kho ít giao hàng; chênh hơn hai lần nên chu kỳ 7 ngày phải có trong mô hình.

![Ma trận ABC × XYZ của bộ mô phỏng](reports/eda/h06_ma_tran_abc_xyz.png){#hinh:ma-tran-abc-xyz width=10cm}

@hinh:ma-tran-abc-xyz là phần bộ mô phỏng của @bang:ma-tran-abc-xyz-so: đậm nhất là CX (32 mã), rồi AX và CZ (20 mã); cột Z đậm ở cả hàng B và C, tức hàng mùa vụ trải khắp các mức giá trị.

## 3.5. Tiền xử lý dữ liệu {#muc:o3-5}
### 3.5.1. Bộ mô phỏng: làm sạch theo đẳng thức tồn kho {#muc:o3-5-1}
Bản dữ liệu thô của bộ mô phỏng chứa các lỗi được cài sẵn, giống những lỗi thường gặp khi nhập liệu thủ công tại kho. @bang:loi-trong-ban-tho-va liệt kê từng loại lỗi và cách xử lý.

Table: Lỗi trong bản thô và cách xử lý {#bang:loi-trong-ban-tho-va}
| Lỗi | Số lượng | Cách xử lý |
|---|---:|---|
| Dòng trùng hoàn toàn | 198 | Loại bỏ |
| Số xuất bị thiếu | 530 | Suy ra từ đẳng thức tồn kho |
| Số xuất bị nhập sai gấp 10 hoặc 100 lần | 157 | Suy ra từ đẳng thức tồn kho |

**Nguyên lý sửa lỗi:** với mỗi mã, mỗi ngày phải thỏa đẳng thức

$$\text{tồn cuối ngày} = \text{tồn đầu ngày} + \text{nhập trong ngày} - \text{xuất trong ngày}$$ {#ct:dang-thuc-ton-kho}

Chỉ những dòng vi phạm đẳng thức mới bị sửa, bằng cách tính lại số xuất từ ba cột còn lại. Cách này khác với cách phổ biến là loại bỏ giá trị ngoại lai theo khoảng tứ phân vị (IQR): đột biến thật như mua tích trữ trước bão hay đợt sale vẫn khớp với tồn kho, nên không bị coi là lỗi, trong khi IQR dễ xóa nhầm chính các đỉnh nhu cầu này.

**Kết quả:** 687 dòng được sửa; đối chiếu với bản đáp án của bộ mô phỏng, không còn dòng nào sai; đủ 132.616 dòng; tồn kho không âm; không có xuất kho vào ngày kho nghỉ.

**Nhận diện hết hàng.** Ngày tồn cuối bằng 0 được đánh dấu là ngày hết hàng: 4.225 dòng (3,19%). Đối chiếu đáp án, cách đánh dấu bắt được đủ 4.050/4.050 ngày hết hàng thật, kèm 175 ngày tồn về 0 nhưng vẫn đủ hàng cho khách. Ở những ngày hết hàng, lượng xuất thấp hơn nhu cầu thật (nhu cầu bị che, *demand censoring*), nên các ngày này **không được dùng làm nhu cầu** khi huấn luyện và chấm điểm mô hình. Đánh dấu thừa 175 ngày là an toàn, vì chỉ làm bớt dữ liệu chứ không đưa số sai vào mô hình.

**Điều kiện áp dụng cho dữ liệu thật:** cách sửa dựa vào cột tồn cuối ngày đáng tin. Với dữ liệu thật, cần kiểm chéo thêm với chứng từ nhập xuất trước khi sửa.

### 3.5.2. Bộ M5: giữ nguyên số bán, ghi rõ giới hạn {#muc:o3-5-2}
Với M5, nguyên tắc là **không chỉnh số bán**. Các bước xử lý được cố định trước khi xem kết quả mô hình (`docs/10`, mục 9.8):

- **Ngày trước khi mã lên kệ** không được chấm điểm dự báo (số bán bằng 0 ở những ngày này không phải nhu cầu bằng 0).
- **Ngày kho nghỉ:** ngày có tổng số bán toàn chuỗi dưới 20% trung vị được coi là ngày đóng cửa; có 5 ngày như vậy.
- **Sự kiện:** lấy từ lịch của M5, cửa sổ ảnh hưởng từ 3 ngày trước đến 1 ngày sau sự kiện; ngày phát tem phiếu thực phẩm (SNAP) là thông tin biết trước.
- **Khuyến mãi:** suy từ giá như @bang:nguon-goc-cac-thanh-phan.

**Giới hạn không xử lý được:** M5 không có cờ hết hàng, nên những ngày cửa hàng thật sự hết hàng được ghi nhận như ngày nhu cầu thấp. Sai số dự báo và nhu cầu ở các ngày đó bị hiểu thấp hơn thực tế.

### 3.5.3. Chia dữ liệu theo thời gian {#muc:o3-5-3}
Ở cả hai bộ, dữ liệu được chia **theo thứ tự thời gian**, không chia ngẫu nhiên, vì trong thực tế mô hình chỉ có quá khứ để học:

- **Tập kiểm tra (test):** 12 tháng cuối của dữ liệu. Chỉ dùng để báo cáo kết quả cuối cùng, không dùng để chọn mô hình hay tham số.
- **Tập kiểm định (validation2):** 12 tháng ngay trước tập kiểm tra, cùng mùa vụ với tập kiểm tra. Mọi lựa chọn (mô hình, trọng số kết hợp, quy tắc lượng đặt) đều đưa ra trên tập này, theo luật được ghi lại trước khi chạy.
- **Tập huấn luyện:** toàn bộ phần trước đó.

Cách chia tính tự động từ ngày cuối của dữ liệu; dự báo lặp lại tại nhiều mốc (backtest cuốn chiếu) trình bày ở Chương 4.

## 3.6. Giới hạn của dữ liệu {#muc:o3-6}
Không có số liệu của một kho Việt Nam cụ thể: M5 là số bán thật của Mỹ (2011–2016, 10 cửa hàng), kho tổng dựng từ M5 là xấp xỉ (tồn kho, lead time, chi phí, nhà cung cấp là giả định) và không tách được nhu cầu bị che vì không có cờ hết hàng; bộ mô phỏng có bối cảnh Việt Nam nhưng có lợi thế cho mô hình. Kết quả của đề tài vì vậy là kết quả của **quy trình** trên hai bộ dữ liệu, không phải hiệu quả dự kiến của một kho cụ thể; các giả định chi phí được thử độ nhạy ở Chương 4.

Khi có dữ liệu thật của một kho, chỉ cần giữ cấu trúc cột (ngày, mã hàng, nhập, xuất, tồn cuối ngày) và bổ sung danh mục mã hàng, nhà cung cấp; mọi bước chạy lại không phải sửa chương trình.

## 3.7. Tiểu kết chương {#muc:o3-7}
Chương này phát biểu bài toán của kho tổng thành hai bước: dự báo nhu cầu 28 ngày cho từng mã, rồi chuyển dự báo thành SS, ROP và lượng đặt với mức phục vụ mục tiêu 95%. Bộ M5 cung cấp số bán thật để đánh giá dự báo; bộ mô phỏng cung cấp các nghiệp vụ M5 không có. Sau tiền xử lý, bộ mô phỏng có 132.616 dòng sạch, 687 dòng được sửa, 4.225 ngày hết hàng bị loại khỏi huấn luyện và chấm điểm. Khác biệt lớn nhất là nhóm Z (40 mã so với 1 mã), điều giải thích phần lớn kết quả ở Chương 4.
