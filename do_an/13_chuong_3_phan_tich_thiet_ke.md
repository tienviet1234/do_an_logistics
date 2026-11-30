# PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG

Chương này mô tả hệ thống ở mức thiết kế: các khâu xử lý và dữ liệu đi qua chúng, ai dùng hệ thống để làm gì, cơ sở dữ liệu lưu những gì, và luồng xử lý của từng chức năng. Các sơ đồ được vẽ theo ký hiệu lưu đồ chuẩn: hình bầu dục là bắt đầu hoặc kết thúc, hình chữ nhật là bước xử lý, hình chữ nhật có hai vạch đứng là gọi một luồng con, hình thoi là điều kiện rẽ nhánh, hình bình hành là nhập liệu, hình tài liệu là tệp kết quả, hình trụ là cơ sở dữ liệu. Mỗi sơ đồ đi đúng thứ tự các bước trong mã nguồn; các con số ghi trên sơ đồ (ngưỡng, tỉ lệ) được chương trình vẽ sơ đồ kiểm tra lại trong mã nguồn mỗi lần vẽ, nên sơ đồ không lệch với hệ thống.

## Kiến trúc và luồng dữ liệu tổng thể {#muc:kien-truc}

Hệ thống gồm sáu khâu nối tiếp. Mỗi khâu là một chương trình Python chạy độc lập, đọc đầu vào và ghi kết quả vào một cơ sở dữ liệu SQLite chung (@hinh:luong-du-lieu):

1. **Làm sạch:** bỏ dòng trùng, sửa dòng lỗi theo đẳng thức tồn kho, đánh dấu ngày hết hàng và ngày kho nghỉ.
2. **Đặc trưng:** biến lịch, sự kiện, khuyến mãi, giá trị trễ thành các cột số; phân nhóm ABC × XYZ.
3. **Mô hình dự báo:** chạy các mô hình trên cùng khung kiểm định cuốn chiếu, chọn và kết hợp mô hình theo luật ghi trước.
4. **Nạp cơ sở dữ liệu:** nạp danh mục, lịch, giao dịch, kết quả và dự báo của mọi mô hình; tự kiểm tra toàn vẹn.
5. **Dự báo tương lai:** dự báo 28 ngày chưa xảy ra bằng mô hình đang dùng.
6. **Tồn kho và nghiệp vụ kho:** tính SS, ROP, lượng đặt; mô phỏng vận hành kho 12 tháng để so sánh chính sách; thử độ nhạy, gom đơn, chấm điểm nhà cung cấp.

Đầu ra phục vụ ba nhóm người dùng: dashboard kế hoạch đặt hàng (chỉ đọc cơ sở dữ liệu), dữ liệu cho Power BI, và sổ số liệu sinh tự động để viết báo cáo. Cùng một luồng chạy được cho bộ số bán thật M5, chỉ khác thư mục dữ liệu nguồn.

![Luồng dữ liệu tổng thể của hệ thống](reports/so_do/do_an/1_luong_du_lieu.png){#hinh:luong-du-lieu width=16cm}

Thiết kế theo khâu độc lập có ba lợi ích. Thứ nhất, sửa một khâu chỉ cần chạy lại khâu đó và các khâu phía sau. Thứ hai, mỗi khâu có đầu vào và đầu ra là tệp hoặc bảng cụ thể nên kiểm tra được riêng. Thứ ba, toàn bộ hệ thống chạy lại được từ đầu bằng một lệnh (`python src/chay_lai_toan_bo.py`), trên một bản sạch chỉ có mã nguồn và dữ liệu đầu vào (mục @muc:chay-lai).

## Tác nhân và chức năng của hệ thống {#muc:use-case}

Hệ thống có ba tác nhân:

- **Người lập kế hoạch đặt hàng:** người dùng chính. Mỗi ngày xem tình trạng tồn kho, duyệt các đơn hệ thống đề xuất, tải phiếu đặt hàng; xem dự báo, chạy mô hình cho một mã và xem giải thích; thử các kịch bản "nếu… thì…".
- **Quản lý kho / ban giám đốc:** xem kết quả so sánh chính sách, chỉ số kho, chấm điểm nhà cung cấp, báo cáo Power BI; xem dữ liệu và phương pháp; tự thử nghiệm mô hình (chọn chỉ số cần dự báo, thuật toán, tham số rồi thực thi).
- **Chuyên viên phân tích dữ liệu:** chạy luồng dữ liệu, huấn luyện và chọn mô hình, chạy lại toàn bộ và đối chiếu kết quả, cập nhật dữ liệu cho dashboard.

@hinh:use-case trình bày 19 ca sử dụng. Hai ca "Thử nếu" mở rộng (quan hệ «extend») từ ca xem chi tiết: chỉ thực hiện khi người dùng đã chạy mô hình cho một mã hoặc đang xem một mặt hàng.

![Sơ đồ use case của hệ thống](reports/so_do/do_an/3_use_case.png){#hinh:use-case width=15cm}

@bang:ca-su-dung mô tả ngắn các ca sử dụng chính và luồng xử lý của từng ca.

Table: Các ca sử dụng chính {#bang:ca-su-dung}

| Ca sử dụng | Tác nhân | Mô tả ngắn | Luồng xử lý |
|----------|-----|------|----|
| Lọc theo ngày, chính sách, nhóm ABC / XYZ | Người lập kế hoạch | Bộ lọc chung ở đầu phiếu, áp cho mọi màn | @hinh:loc-chung |
| Xem tình trạng tồn kho cuối ngày; duyệt / sửa / bỏ qua đơn; tải phiếu | Người lập kế hoạch | Màn Hôm nay | @hinh:duyet-don |
| Xem dự báo 28 ngày tới; chạy mô hình và xem giải thích | Người lập kế hoạch | Màn Dự báo | @hinh:chay-mo-hinh |
| Thử nếu: bật khuyến mãi | Người lập kế hoạch | Mở rộng của ca chạy mô hình | @hinh:thu-khuyen-mai |
| Xem chi tiết mặt hàng; thử nếu mức phục vụ, hàng về chậm | Người lập kế hoạch | Màn Mặt hàng | @hinh:xem-mat-hang |
| Lập kế hoạch trữ hàng livestream | Người lập kế hoạch | Màn Mặt hàng | @hinh:tru-hang-live |
| So sánh chính sách; chỉ số kho, chấm điểm nhà cung cấp | Quản lý | Màn Kịch bản & kết quả | @hinh:ket-qua |
| Xem báo cáo Power BI | Quản lý | Tệp Power BI dựng từ dữ liệu xuất | @hinh:power-bi |
| Xem dữ liệu và phương pháp; xếp hạng mô hình theo chỉ số tự chọn | Quản lý | Màn Dữ liệu & phương pháp | @hinh:man-du-lieu |
| Thử nghiệm mô hình: chọn chỉ số cần dự báo (mặc định số lượng hàng tồn kho), thuật toán, tham số rồi thực thi | Quản lý | Màn Thử nghiệm mô hình (mục @muc:thu-nghiem) | @hinh:man-thu-nghiem |
| Chạy luồng dữ liệu, nạp cơ sở dữ liệu | Chuyên viên dữ liệu | Các chương trình trong `src/` | @hinh:lam-sach, @hinh:nap-csdl |
| Huấn luyện, chọn mô hình theo luật | Chuyên viên dữ liệu | Kiểm định cuốn chiếu, luật ghi trước | @hinh:kiem-dinh, @hinh:chon-mo-hinh |
| Chạy lại toàn bộ, đối chiếu kết quả | Chuyên viên dữ liệu | Chạy trên bản sạch, so từng tệp | @hinh:chay-lai |

## Thiết kế cơ sở dữ liệu {#muc:csdl}

Cơ sở dữ liệu dùng SQLite (một tệp `data/kho_hang.db`, không cần máy chủ), được tạo lại hoàn toàn mỗi lần nạp theo tệp định nghĩa `database/schema.sql`. Thiết kế gồm 21 bảng và 18 khóa ngoại (@hinh:erd), chia thành sáu nhóm (@bang:nhom-bang). Bảng trung tâm là danh mục mã hàng `dm_sku`: hầu hết các bảng khác tham chiếu tới nó qua khóa ngoại `ma_sku`.

![Sơ đồ thực thể – liên kết của cơ sở dữ liệu](reports/so_do/do_an/4_erd.png){#hinh:erd width=16cm}

**Cách đọc sơ đồ.** Có thể hình dung cơ sở dữ liệu như một bộ sổ sách của kho. Bảng `dm_sku` là cuốn danh bạ mã hàng: mỗi mã ghi một lần các thông tin cố định như tên, giá vốn, thời gian chờ hàng. Các bảng khác là những cuốn sổ ghi theo ngày hoặc theo lần tính; mỗi dòng chỉ ghi mã hàng, muốn biết tên hay giá thì tra danh bạ. Trên sơ đồ (@hinh:erd), mỗi khung là một bảng: dòng đầu là tên bảng, chữ nghiêng bên phải là tên tiếng Việt, bên dưới là các cột. Cột đánh dấu PK (khóa chính, gạch chân) là cột hoặc nhóm cột xác định duy nhất một dòng; ví dụ khóa của `giao_dich_sach` là cặp (ngày, mã hàng) nên mỗi mã mỗi ngày chỉ có một dòng. Cột đánh dấu FK (khóa ngoại) là cột trỏ sang bảng khác; cơ sở dữ liệu từ chối mọi dòng trỏ tới mã không có trong danh bạ. Đường nối có hai vạch ở một đầu và hình chân gà ở đầu kia đọc là "một – nhiều": một mã hàng có nhiều dòng giao dịch, mỗi ngày một dòng; đầu có vòng tròn đọc là "không hoặc một". Do sơ đồ chỉ hiện các cột chính, @bang:chu-giai-csdl giải thích từng bảng lưu gì và các cột trên sơ đồ nghĩa là gì; Phụ lục 1 liệt kê đủ mọi cột.

{{BANG_CHU_GIAI_CSDL}}

**Ví dụ: theo dấu một mã hàng qua cơ sở dữ liệu.** Để thấy các bảng nối với nhau thế nào, @bang:vi-du-csdl lấy một mã hàng cụ thể và đọc dòng của mã đó ở từng bảng, theo đúng thứ tự dữ liệu đi qua hệ thống: thông tin cố định, nhóm hàng, một dòng lỗi đã sửa, giao dịch của một ngày, dự báo cho ngày đó, tham số tồn kho, một ngày vận hành mô phỏng và kết quả cả năm. Mã ví dụ là mã đầu danh mục, cũng là mã dùng trong tệp truy vấn trình bày `database/truy_van_trinh_bay.sql`, không chọn theo kết quả.

{{BANG_VI_DU_CSDL}}

Table: Các nhóm bảng trong cơ sở dữ liệu (số dòng của bộ mô phỏng) {#bang:nhom-bang}

| Nhóm | Bảng | Nội dung | Số dòng |
|---|---|---|---:|
| Danh mục | `dm_nha_cung_cap`, `dm_sku`, `phan_loai_sku` | Nhà cung cấp; mã hàng với giá, lead time, chi phí đặt, MOQ; nhóm ABC/XYZ tính trên tập huấn luyện | 14; 121; 121 |
| Lịch | `lich_su_kien`, `lich_ngay_nghi`, `lich_khuyen_mai`, `su_kien_dot_bien` | Ngày lễ và cửa sổ tác động; ngày kho nghỉ; đợt khuyến mãi theo mã; sự kiện đột biến (bão, đơn B2B) | 65; 38; 1.338; 92 |
| Giao dịch | `giao_dich_tho`, `giao_dich_sach`, `nhat_ky_sua_loi`, `nhu_cau_that` | Bản thô có lỗi; bản sạch; các dòng đã sửa; nhu cầu thật (chỉ để chấm tồn kho) | 132.814; 132.616; 687; 132.616 |
| Mô hình và dự báo | `mo_hinh`, `ket_qua_mo_hinh`, `du_bao` | Danh sách mô hình và mô hình được chọn; chỉ số theo tập; dự báo của mọi mô hình, mọi mốc, kèm khoảng 80% / 95% | 40; 67; 3.060.708 |
| Tồn kho | `chinh_sach`, `tham_so_ton_kho`, `ket_qua_ton_kho`, `mo_phong_ngay` | Bốn chính sách; SS, ROP, EOQ theo mã; kết quả 12 tháng theo mã; mô phỏng từng ngày | 4; 1.089; 1.452; 176.176 |
| Độ nhạy và nhật ký | `kich_ban_do_nhay`, `ket_qua_do_nhay`, `nhat_ky_chay` | Kịch bản hàng về trễ, chi phí tăng; kết quả từng kịch bản; nhật ký nạp từng bảng | 44; 16.335; 14 |

Năm khung nhìn (view) phục vụ truy vấn thường dùng: `v_giao_dich` (giao dịch kèm tên hàng và cờ khuyến mãi), `v_du_bao_chon` (dự báo mới nhất của mô hình được chọn cho mỗi ngày), `v_xep_hang_mo_hinh`, `v_so_sanh_chinh_sach` và `v_do_nhay`.

Các ràng buộc toàn vẹn được đặt ngay trong lược đồ: khóa chính nhiều cột cho dữ liệu theo ngày (ví dụ `(ngay, ma_sku)`), khóa ngoại tới danh mục, ràng buộc `CHECK` cho giá trị hợp lệ (giá vốn dương, nhóm ABC chỉ nhận A/B/C, ngày dự báo phải sau mốc dự báo để không có dự báo quá khứ). Bảng `phan_loai_sku` có khóa chính đồng thời là khóa ngoại nên quan hệ với `dm_sku` là một – một. Mô hình được dùng cho tồn kho được đánh dấu bằng cột `duoc_chon` trong bảng `mo_hinh`: đổi mô hình chỉ cần đổi ở một chỗ.

## Luồng xử lý dữ liệu và mô hình

### Làm sạch dữ liệu

Dữ liệu thô có bốn loại lỗi cài sẵn: mã hàng lạ, dòng trùng, lượng xuất bị thiếu và lượng xuất nhập sai. Thay vì nội suy hoặc loại ngoại lệ theo thống kê, chương trình dùng đẳng thức tồn kho để suy ra lượng xuất đúng (@hinh:lam-sach). Cách làm này phân biệt được lỗi nhập liệu với đột biến thật: một ngày bão bán tăng vọt vẫn khớp đẳng thức nên không bị sửa.

![Luồng làm sạch dữ liệu](reports/so_do/do_an/5_lam_sach.png){#hinh:lam-sach width=16cm}

### Tạo đặc trưng và phân nhóm mã hàng

Chương trình biến lịch, sự kiện và lịch sử bán thành các cột số cho mô hình (@hinh:dac-trung). Hai nguyên tắc chống rò rỉ thông tin: giá trị trễ và trung bình trượt chỉ dùng số liệu quá khứ; phân nhóm ABC, XYZ và kiểu nhu cầu chỉ tính trên tập huấn luyện. Đơn B2B đột biến không biết trước được nên không đưa vào mô hình, chỉ dùng để loại khỏi huấn luyện và chấm điểm.

![Luồng tạo đặc trưng và phân nhóm ABC – XYZ](reports/so_do/do_an/6_dac_trung.png){#hinh:dac-trung width=16cm}

### Kiểm định cuốn chiếu một mô hình

Mọi mô hình đi qua cùng một khung đánh giá (@hinh:kiem-dinh). Tại mỗi mốc, mô hình chỉ thấy lịch sử đến hết ngày mốc và các cột biết trước của 28 ngày sau; dự báo âm được cắt về 0. Chỉ số chỉ chấm trên nhu cầu tin được, bỏ ngày kho nghỉ, ngày hết hàng và đơn B2B đột biến.

![Luồng kiểm định cuốn chiếu một mô hình](reports/so_do/do_an/7_kiem_dinh_cuon_chieu.png){#hinh:kiem-dinh width=16cm}

### Chọn mô hình theo luật ghi trước

Luật chọn được ghi trước khi chạy và dùng chung cho mọi vòng (@hinh:chon-mo-hinh): mỗi lần chỉ thử một thay đổi, chỉ thay mô hình đang dùng khi WMAPE trên tập kiểm định giảm ít nhất 0,005 và |Bias| không tăng quá 1 điểm phần trăm; tập kiểm tra chỉ chạy một lần sau khi đã chọn, không dùng để chọn lại. Quá trình năm vòng áp dụng luật này được trình bày ở mục @muc:o4-5-3.

![Luồng chọn mô hình theo luật ghi trước](reports/so_do/do_an/8_chon_mo_hinh.png){#hinh:chon-mo-hinh width=16cm}

### Nạp cơ sở dữ liệu và kiểm tra toàn vẹn

Chương trình nạp xóa tệp cơ sở dữ liệu cũ, tạo lại bảng từ lược đồ, nạp theo thứ tự khóa ngoại và ghi nhật ký từng bảng; lỗi ở bảng nào thì hoàn tác bảng đó và dừng (@hinh:nap-csdl). Sau khi nạp, chương trình tự kiểm tra: không vi phạm khóa ngoại, tệp không hỏng, số dòng và tổng lượng xuất khớp tệp nguồn, không có mã lạ, mọi dòng thỏa đẳng thức tồn kho; có lỗi thì trả mã thoát 1 để lệnh chạy lại toàn bộ dừng ngay.

![Luồng nạp cơ sở dữ liệu và kiểm tra toàn vẹn](reports/so_do/do_an/10_nap_csdl.png){#hinh:nap-csdl width=16cm}

### Dự báo 28 ngày tới

Đây là chức năng dự đoán thật sự: dự báo cho các ngày chưa xảy ra (@hinh:du-bao-tuong-lai). Trước khi tin kết quả tương lai, chương trình chạy lại mốc tuần cuối của tập kiểm tra và đòi hỏi trùng với dự báo đã lưu (lệch dưới 0,000001); không trùng thì dừng. Khoảng dự báo 80% và 95% lấy từ phân vị sai số của các dòng đã có thực tế.

![Luồng dự báo 28 ngày tới](reports/so_do/do_an/11_du_bao_tuong_lai.png){#hinh:du-bao-tuong-lai width=16cm}

## Luồng nghiệp vụ tồn kho

### Đặt hàng mỗi ngày

@hinh:dat-hang là quy tắc đặt hàng mà mô phỏng và màn Hôm nay cùng dùng. Mỗi ngày kho mở cửa, với từng mã: nhận hàng đến hạn, bán theo nhu cầu (thiếu thì mất bán), lấy dự báo của mốc gần nhất đã qua, tính SS và ROP, so vị thế tồn kho với ROP. Lượng đặt theo quy tắc lai: nhóm X, Y đặt theo EOQ; nhóm Z (hàng mùa vụ, hàng chỉ bán dịp lễ) đặt đến mức, vì EOQ giả định nhu cầu đều (mục @muc:o4-7-2).

![Luồng nghiệp vụ đặt hàng mỗi ngày](reports/so_do/do_an/12_dat_hang_moi_ngay.png){#hinh:dat-hang width=16cm}

### Mô phỏng tồn kho và so sánh chính sách

Mô phỏng gồm hai bước (@hinh:mo-phong-ton-kho). Bước 1 trên validation2 chọn cặp quy tắc lượng đặt và chính sách AI có chi phí liên quan thấp nhất. Bước 2 chạy mọi chính sách trên 12 tháng kiểm tra với quy tắc đã chọn, ở ba mức phục vụ, rồi ghi kết quả vào cơ sở dữ liệu.

![Luồng mô phỏng tồn kho và so sánh chính sách](reports/so_do/do_an/13_mo_phong_ton_kho.png){#hinh:mo-phong-ton-kho width=16cm}

### Thử độ nhạy

Mỗi kịch bản chỉ đổi một yếu tố (hàng về trễ do tắc cảng, lead time dài thêm, chi phí tăng) và giữ nguyên mọi thứ khác (@hinh:do-nhay). Kịch bản gốc phải trùng kết quả mô phỏng chính: đây là phép kiểm tra rằng thử độ nhạy dùng đúng hàm mô phỏng.

![Luồng thử độ nhạy](reports/so_do/do_an/14_do_nhay.png){#hinh:do-nhay width=16cm}

### Gom đơn theo nhà cung cấp

Gom đơn có hai mức (@hinh:gom-don): gom các dòng cùng nhà cung cấp cùng ngày thành một phiếu, và đặt kèm các mã sắp chạm điểm đặt hàng. Phương án đặt kèm chỉ được giữ khi đạt luật ghi trước về chi phí và Fill Rate.

![Luồng gom đơn theo nhà cung cấp](reports/so_do/do_an/15_gom_don.png){#hinh:gom-don width=16cm}

### Chấm điểm nhà cung cấp và cảnh báo giao chậm

Điểm nhà cung cấp kết hợp tỉ lệ đúng hạn và độ ổn định của thời gian giao; cảnh báo giao chậm chỉ dùng các đơn đã về tại thời điểm xét, không nhìn trước (@hinh:cham-diem-ncc).

![Luồng chấm điểm nhà cung cấp và cảnh báo giao chậm](reports/so_do/do_an/16_cham_diem_ncc.png){#hinh:cham-diem-ncc width=16cm}

### Trữ hàng cho phiên livestream

Phiên bán hàng trực tuyến có nhu cầu bùng nổ trong vài giờ. Luồng gồm hai bước (@hinh:tru-hang-live): trước phiên chọn lượng trữ bằng mô hình newsvendor; trong phiên, từ giờ thứ ba ước lượng tốc độ bán từ số đã bán và đặt bổ sung từ nguồn nhanh nếu sẽ thiếu. Dữ liệu chưa có phiên livestream thật nên các tham số của phiên là giả định.

![Luồng trữ hàng cho phiên livestream](reports/so_do/do_an/17_tru_hang_live.png){#hinh:tru-hang-live width=16cm}

## Thiết kế giao diện và luồng người dùng

### Tổng quan các màn hình

Dashboard tổ chức như một bộ phiếu kế hoạch đặt hàng (@hinh:nguoi-dung): đầu phiếu chứa bộ lọc chung áp cho mọi màn, sáu thẻ chuyển màn nằm ngay dưới. Mọi biểu đồ có chú giải cho từng màu, đường và vùng tô, ghi đơn vị trên trục và ghi rõ số liệu là mô phỏng hay số bán thật. Mọi màn chỉ đọc cơ sở dữ liệu; quyết định duyệt đơn chỉ giữ trong phiên làm việc, đầu ra là tệp phiếu đặt hàng.

![Luồng người dùng trên dashboard](reports/so_do/do_an/2_nguoi_dung.png){#hinh:nguoi-dung width=16cm}

### Mở dashboard, lọc chung và chuyển màn

Khi mở, dashboard kiểm tra cơ sở dữ liệu đã có chưa; chưa có thì hướng dẫn lệnh cần chạy và dừng (@hinh:loc-chung). Nút "Tải lại dữ liệu" xóa bộ nhớ đệm để đọc kết quả mới sau khi chạy lại các chương trình tính toán.

![Luồng mở dashboard, lọc chung và chuyển màn](reports/so_do/do_an/20_loc_chung.png){#hinh:loc-chung width=16cm}

### Duyệt đơn và tải phiếu đặt hàng

Màn Hôm nay là nơi người lập kế hoạch làm việc hằng ngày (@hinh:duyet-don). Đơn cần duyệt xếp theo số ngày đủ bán tăng dần để mã sắp hết lên đầu; mỗi dòng ghi rõ trong kho, đang về, ROP và lượng đề xuất để người dùng hiểu vì sao hệ thống đề xuất. Phiếu tải về gom theo nhà cung cấp, kèm ngày dự kiến về.

![Luồng duyệt đơn và tải phiếu đặt hàng](reports/so_do/do_an/21_duyet_don.png){#hinh:duyet-don width=16cm}

### Chạy mô hình và giải thích một mã

Màn Dự báo trả lời câu hỏi "hệ thống có thật sự dự đoán hay chỉ đọc lại số đã có" (@hinh:chay-mo-hinh). Bấm nút, hệ thống học lại mô hình từ dữ liệu, tính dự báo 28 ngày cho mã đang xem, đối chiếu với bản đã lưu, rồi giải thích một ngày bất kỳ theo từng yếu tố.

![Luồng chạy mô hình và giải thích một mã](reports/so_do/do_an/22_chay_mo_hinh.png){#hinh:chay-mo-hinh width=16cm}

### Thử nếu bật khuyến mãi

Người dùng chọn khoảng ngày khuyến mãi; mô hình vừa học tính lại ngay, không học lại, và so với mức tăng lịch sử cùng mùa của chính mã đó để người dùng biết mô hình có hợp lý không (@hinh:thu-khuyen-mai).

![Luồng thử nếu bật khuyến mãi](reports/so_do/do_an/23_thu_khuyen_mai.png){#hinh:thu-khuyen-mai width=16cm}

### Xem mặt hàng và thử nếu

Màn Mặt hàng cho xem tồn kho 12 tháng, dự báo so với thực tế, và tính lại SS, ROP, lượng đặt khi đổi mức phục vụ hoặc số ngày hàng về chậm (@hinh:xem-mat-hang). Ở mức 95% và không chậm, kết quả trùng đúng mô phỏng.

![Luồng xem mặt hàng và thử nếu](reports/so_do/do_an/24_xem_mat_hang.png){#hinh:xem-mat-hang width=16cm}

### Xem kịch bản và kết quả

Màn dành cho quản lý: so sánh trước – sau, theo nhóm XYZ, chỉ số kho, gom đơn, chấm điểm nhà cung cấp, thử độ nhạy (@hinh:ket-qua).

![Luồng xem kịch bản và kết quả](reports/so_do/do_an/25_ket_qua.png){#hinh:ket-qua width=16cm}

## Luồng vận hành

### Xuất dữ liệu cho Power BI

Dữ liệu xuất theo mô hình hình sao: ba bảng danh mục và ba bảng sự kiện (@hinh:power-bi). Hàng đang về và trạng thái cảnh báo được tính bằng cùng hàm với dashboard; tệp số đối chiếu đi kèm để kiểm tra con số trên Power BI.

![Luồng xuất dữ liệu và dựng báo cáo Power BI](reports/so_do/do_an/18_power_bi.png){#hinh:power-bi width=16cm}

### Chạy lại toàn bộ và đối chiếu kết quả {#muc:chay-lai}

Để chứng minh kết quả tái lập được, chương trình chạy lại dựng một bản sạch chỉ có mã nguồn và dữ liệu đầu vào, chạy tuần tự toàn bộ các bước, rồi so từng tệp kết quả với bản hiện có (@hinh:chay-lai). Kết quả lần chạy lại được trình bày ở Chương 5.

![Luồng chạy lại toàn bộ và đối chiếu kết quả](reports/so_do/do_an/19_chay_lai.png){#hinh:chay-lai width=16cm}

## Tiểu kết chương

Hệ thống được thiết kế thành các khâu độc lập quanh một cơ sở dữ liệu chung 21 bảng, phục vụ ba tác nhân với 18 ca sử dụng. Mỗi chức năng có luồng xử lý riêng, đi đúng các bước của mã nguồn. Chương 4 trình bày các mô hình và kết quả tính toán bên trong các luồng này; Chương 5 trình bày phần triển khai và kiểm chứng.
