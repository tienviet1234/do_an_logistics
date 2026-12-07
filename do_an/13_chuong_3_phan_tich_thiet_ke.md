# PHÂN TÍCH VÀ THIẾT KẾ HỆ THỐNG

Chương này mô tả hệ thống ở mức thiết kế: các khâu xử lý và dữ liệu đi qua chúng, ai dùng hệ thống để làm gì, cơ sở dữ liệu lưu những gì, và luồng xử lý của từng chức năng. Các sơ đồ được vẽ theo ký hiệu lưu đồ chuẩn: hình bầu dục là bắt đầu hoặc kết thúc, hình chữ nhật là bước xử lý, hình chữ nhật có hai vạch đứng là gọi một luồng con, hình thoi là điều kiện rẽ nhánh, hình bình hành là nhập liệu, hình tài liệu là tệp kết quả, hình trụ là cơ sở dữ liệu. Mỗi sơ đồ đi đúng thứ tự các bước trong mã nguồn; các con số ghi trên sơ đồ (ngưỡng, tỉ lệ) được chương trình vẽ sơ đồ kiểm tra lại trong mã nguồn mỗi lần vẽ, nên sơ đồ không lệch với hệ thống.

## Kiến trúc và luồng dữ liệu tổng thể {#muc:kien-truc}

Hệ thống gồm sáu khâu nối tiếp. Mỗi khâu là một chương trình Python chạy độc lập, đọc đầu vào và ghi kết quả vào một cơ sở dữ liệu SQLite chung (@hinh:luong-du-lieu):

- **Làm sạch:** bỏ dòng trùng, sửa dòng lỗi theo đẳng thức tồn kho, đánh dấu ngày hết hàng và ngày kho nghỉ.
- **Đặc trưng:** biến lịch, sự kiện, khuyến mãi, giá trị trễ thành các cột số; phân nhóm ABC × XYZ.
- **Mô hình dự báo:** chạy các mô hình trên cùng khung kiểm định cuốn chiếu, chọn và kết hợp mô hình theo luật ghi trước.
- **Nạp cơ sở dữ liệu:** nạp danh mục, lịch, giao dịch, kết quả và dự báo của mọi mô hình; tự kiểm tra toàn vẹn.
- **Dự báo tương lai:** dự báo 28 ngày chưa xảy ra bằng mô hình đang dùng.
- **Tồn kho và nghiệp vụ kho:** tính SS, ROP, lượng đặt; mô phỏng vận hành kho 12 tháng để so sánh chính sách; thử độ nhạy, gom đơn, chấm điểm nhà cung cấp.

Đầu ra phục vụ ba nhóm người dùng: dashboard kế hoạch đặt hàng (chỉ đọc cơ sở dữ liệu), dữ liệu cho Power BI, và sổ số liệu sinh tự động để viết báo cáo. Cùng một luồng chạy được cho bộ số bán thật M5, chỉ khác thư mục dữ liệu nguồn. Trên @hinh:luong-du-lieu, năm ô được đánh số theo thứ tự chạy: hàng trên là dữ liệu vào, làm sạch – đặc trưng và mô hình dự báo; hàng dưới đi từ phải sang trái qua cơ sở dữ liệu, các đầu ra sử dụng rồi tới ô kết quả. Cơ sở dữ liệu là điểm gom mọi kết quả trước khi tới người dùng, nên dashboard, Power BI và báo cáo luôn hiện cùng một con số.

![Luồng dữ liệu tổng thể của hệ thống](reports/so_do/do_an/1_luong_du_lieu.png){#hinh:luong-du-lieu width=15cm}

Dòng in nghiêng có mũi tên cuối mỗi ô là đầu ra khâu đó giao cho khâu sau. Ô "Đạt được": 21 bảng, 3.744.542 dòng, đạt kiểm tra toàn vẹn; mọi con số trên dashboard và trong báo cáo đọc từ cơ sở dữ liệu này.

Thiết kế theo khâu độc lập có ba lợi ích. Thứ nhất, sửa một khâu chỉ cần chạy lại khâu đó và các khâu phía sau. Thứ hai, mỗi khâu có đầu vào và đầu ra là tệp hoặc bảng cụ thể nên kiểm tra được riêng. Thứ ba, toàn bộ hệ thống chạy lại được từ đầu bằng một lệnh (`python src/chay_lai_toan_bo.py`), trên một bản sạch chỉ có mã nguồn và dữ liệu đầu vào (mục @muc:chay-lai).

## Tác nhân và chức năng của hệ thống {#muc:use-case}

Hệ thống có ba tác nhân:

- **Người lập kế hoạch đặt hàng:** người dùng chính. Mỗi ngày xem tình trạng tồn kho, duyệt các đơn hệ thống đề xuất, tải phiếu đặt hàng; xem dự báo, chạy mô hình cho một mã và xem giải thích; thử các kịch bản "nếu… thì…".
- **Quản lý kho / ban giám đốc:** xem kết quả so sánh chính sách, chỉ số kho, chấm điểm nhà cung cấp, báo cáo Power BI; xem dữ liệu và phương pháp; tự thử nghiệm mô hình (chọn chỉ số cần dự báo, thuật toán, tham số rồi thực thi).
- **Chuyên viên phân tích dữ liệu:** chạy luồng dữ liệu, huấn luyện và chọn mô hình, chạy lại toàn bộ và đối chiếu kết quả, cập nhật dữ liệu cho dashboard.

@hinh:use-case trình bày 19 ca sử dụng. Hai ca "Thử nếu" mở rộng (quan hệ «extend») từ ca xem chi tiết: chỉ thực hiện khi người dùng đã chạy mô hình cho một mã hoặc đang xem một mặt hàng.

![Sơ đồ use case của hệ thống](reports/so_do/do_an/3_use_case.png){#hinh:use-case width=15cm}

Người lập kế hoạch (trái) có tám ca dùng hằng ngày, quản lý kho (phải) năm ca, chuyên viên dữ liệu (dưới) bốn ca; không ca nào dùng chung, nên sơ đồ cho biết mỗi màn thiết kế cho ai. Hai đường «extend» là hai chức năng thử nếu.

@bang:ca-su-dung mô tả ngắn các ca sử dụng chính và luồng xử lý của từng ca.

Table: Các ca sử dụng chính {#bang:ca-su-dung}

| Ca sử dụng | Tác nhân | Mô tả ngắn | Luồng xử lý |
|----------|-----|------|----|
| Lọc theo ngày, chính sách, nhóm ABC / XYZ | Người lập kế hoạch | Bộ lọc chung ở đầu phiếu, áp cho mọi màn | @hinh:nguoi-dung |
| Xem tình trạng tồn kho cuối ngày; duyệt / sửa / bỏ qua đơn; tải phiếu | Người lập kế hoạch | Màn Hôm nay | @hinh:duyet-don |
| Xem dự báo 28 ngày tới; chạy mô hình và xem giải thích | Người lập kế hoạch | Màn Dự báo | @hinh:chay-mo-hinh |
| Thử nếu: bật khuyến mãi | Người lập kế hoạch | Mở rộng của ca chạy mô hình | @hinh:db-thu-neu |
| Xem chi tiết mặt hàng; thử nếu mức phục vụ, hàng về chậm | Người lập kế hoạch | Màn Mặt hàng | @hinh:man-mat-hang |
| Lập kế hoạch trữ hàng livestream | Người lập kế hoạch | Màn Mặt hàng | @hinh:tru-hang-live |
| So sánh chính sách; chỉ số kho, chấm điểm nhà cung cấp | Quản lý | Màn Kịch bản & kết quả | @hinh:man-ket-qua |
| Xem báo cáo Power BI | Quản lý | Tệp Power BI dựng từ dữ liệu xuất | Mục @muc:power-bi |
| Xem dữ liệu và phương pháp; xếp hạng mô hình theo chỉ số tự chọn | Quản lý | Màn Dữ liệu & phương pháp | @hinh:man-du-lieu |
| Thử nghiệm mô hình: chọn chỉ số cần dự báo (mặc định số lượng hàng tồn kho), thuật toán, tham số rồi thực thi | Quản lý | Màn Thử nghiệm mô hình (mục @muc:thu-nghiem) | @hinh:man-thu-nghiem |
| Chạy luồng dữ liệu, nạp cơ sở dữ liệu | Chuyên viên dữ liệu | Các chương trình trong `src/` | @hinh:lam-sach, @hinh:nap-csdl |
| Huấn luyện, chọn mô hình theo luật | Chuyên viên dữ liệu | Kiểm định cuốn chiếu, luật ghi trước | @hinh:kiem-dinh, @hinh:chon-mo-hinh |
| Chạy lại toàn bộ, đối chiếu kết quả | Chuyên viên dữ liệu | Chạy trên bản sạch, so từng tệp | @hinh:chay-lai |

Cột cuối nối mỗi ca với sơ đồ luồng hoặc ảnh màn hình tương ứng. Ca của người lập kế hoạch và quản lý nằm trên dashboard; ca của chuyên viên dữ liệu là chương trình trong `src/`.

## Thiết kế cơ sở dữ liệu {#muc:csdl}

Cơ sở dữ liệu dùng SQLite (một tệp `data/kho_hang.db`, không cần máy chủ), được tạo lại hoàn toàn mỗi lần nạp theo tệp định nghĩa `database/schema.sql`. Thiết kế gồm 21 bảng và 18 khóa ngoại (@hinh:erd), chia thành sáu nhóm (@bang:thanh-phan-du-lieu, Chương 2). Bảng trung tâm là danh mục mã hàng `dm_sku`: hầu hết các bảng khác tham chiếu tới nó qua khóa ngoại `ma_sku`.

**Cách đọc sơ đồ.** Có thể hình dung cơ sở dữ liệu như một bộ sổ sách của kho. Bảng `dm_sku` là cuốn danh bạ mã hàng: mỗi mã ghi một lần các thông tin cố định như tên, giá vốn, thời gian chờ hàng. Các bảng khác là những cuốn sổ ghi theo ngày hoặc theo lần tính; mỗi dòng chỉ ghi mã hàng, muốn biết tên hay giá thì tra danh bạ. Trên sơ đồ (@hinh:erd), mỗi khung là một bảng: dòng đầu là tên bảng, chữ nghiêng bên phải là tên tiếng Việt, bên dưới là các cột. Cột đánh dấu PK (khóa chính, gạch chân) là cột hoặc nhóm cột xác định duy nhất một dòng; ví dụ khóa của `giao_dich_sach` là cặp (ngày, mã hàng) nên mỗi mã mỗi ngày chỉ có một dòng. Cột đánh dấu FK (khóa ngoại) là cột trỏ sang bảng khác; cơ sở dữ liệu từ chối mọi dòng trỏ tới mã không có trong danh bạ. Đường nối có hai vạch ở một đầu và hình chân gà ở đầu kia đọc là "một – nhiều": một mã hàng có nhiều dòng giao dịch, mỗi ngày một dòng; đầu có vòng tròn đọc là "không hoặc một". Do sơ đồ chỉ hiện các cột chính, @bang:chu-giai-csdl giải thích từng bảng lưu gì và các cột trên sơ đồ nghĩa là gì; Phụ lục 1 liệt kê đủ mọi cột.

![Sơ đồ thực thể – liên kết của cơ sở dữ liệu](reports/so_do/do_an/4_erd.png){#hinh:erd width=16cm}

Ba bảng làm trục: `dm_sku` nối với mọi bảng ghi theo mã hàng, `mo_hinh` với dự báo và kết quả mô hình, `chinh_sach` với các bảng tồn kho và mô phỏng; năm bảng dưới đường nét đứt ghi theo ngày hoặc theo lần chạy nên không có khóa ngoại.

{{BANG_CHU_GIAI_CSDL}}

Cột "Một dòng là" cho biết đơn vị ghi chép: hai bảng cùng đơn vị nối nhau qua cặp ngày – mã hàng; bảng theo chính sách hay mô hình phải lọc thêm mã tương ứng. Các cột không có trên sơ đồ ở Phụ lục 1.

**Ví dụ: theo dấu một mã hàng qua cơ sở dữ liệu.** Để thấy các bảng nối với nhau thế nào, @bang:vi-du-csdl lấy một mã hàng cụ thể và đọc dòng của mã đó ở từng bảng, theo đúng thứ tự dữ liệu đi qua hệ thống: thông tin cố định, nhóm hàng, một dòng lỗi đã sửa, giao dịch của một ngày, dự báo cho ngày đó, tham số tồn kho, một ngày vận hành mô phỏng và kết quả cả năm. Mã ví dụ là mã đầu danh mục, cũng là mã dùng trong tệp truy vấn trình bày `database/truy_van_trinh_bay.sql`, không chọn theo kết quả.

{{BANG_VI_DU_CSDL}}

Đọc từ trên xuống là đi đúng đường dữ liệu của một mã: danh mục, phân nhóm, dòng lỗi đã sửa, giao dịch, dự báo, tham số tồn kho và kết quả cả năm; cột "Đọc là" chuyển mỗi dòng thành câu nghiệp vụ.

Năm khung nhìn (view) phục vụ truy vấn thường dùng: `v_giao_dich` (giao dịch kèm tên hàng và cờ khuyến mãi), `v_du_bao_chon` (dự báo mới nhất của mô hình được chọn cho mỗi ngày), `v_xep_hang_mo_hinh`, `v_so_sanh_chinh_sach` và `v_do_nhay`.

Các ràng buộc toàn vẹn được đặt ngay trong lược đồ: khóa chính nhiều cột cho dữ liệu theo ngày (ví dụ `(ngay, ma_sku)`), khóa ngoại tới danh mục, ràng buộc `CHECK` cho giá trị hợp lệ (giá vốn dương, nhóm ABC chỉ nhận A/B/C, ngày dự báo phải sau mốc dự báo để không có dự báo quá khứ). Bảng `phan_loai_sku` có khóa chính đồng thời là khóa ngoại nên quan hệ với `dm_sku` là một – một. Mô hình được dùng cho tồn kho được đánh dấu bằng cột `duoc_chon` trong bảng `mo_hinh`: đổi mô hình chỉ cần đổi ở một chỗ.

## Luồng xử lý dữ liệu và mô hình

### Làm sạch dữ liệu

Dữ liệu thô có bốn loại lỗi cài sẵn: mã hàng lạ, dòng trùng, lượng xuất bị thiếu và lượng xuất nhập sai. Thay vì nội suy hoặc loại ngoại lệ theo thống kê, chương trình dùng đẳng thức tồn kho để suy ra lượng xuất đúng (@hinh:lam-sach). Cách làm này phân biệt được lỗi nhập liệu với đột biến thật: một ngày bão bán tăng vọt vẫn khớp đẳng thức nên không bị sửa. Sơ đồ có ba bước: đọc và chuẩn hóa (loại mã lạ, dòng trùng), sửa theo tồn kho (tồn đầu bằng tồn cuối hôm trước, suy lại lượng xuất; lệch quá 0,5 thì thay và ghi lại) và đánh dấu ngày (kho nghỉ theo lịch, hết hàng khi tồn cuối về 0). Đầu ra là tệp `giao_dich_sach.csv` dùng cho mọi khâu sau.

![Luồng làm sạch dữ liệu](reports/so_do/do_an/5_lam_sach.png){#hinh:lam-sach width=15cm}

Ô "Đạt được" khớp với Chương 2: 132.616 dòng không lỗi, 687 dòng được sửa có nhật ký, 4.225 dòng hết hàng; đột biến thật như mua tích trữ trước bão được giữ nguyên.

### Tạo đặc trưng và phân nhóm mã hàng

Chương trình biến lịch, sự kiện và lịch sử bán thành các cột số cho mô hình (@hinh:dac-trung). Hai nguyên tắc chống rò rỉ thông tin: giá trị trễ và trung bình trượt chỉ dùng số liệu quá khứ; phân nhóm ABC, XYZ và kiểu nhu cầu chỉ tính trên tập huấn luyện. Đơn B2B đột biến không biết trước được nên không đưa vào mô hình, chỉ dùng để loại khỏi huấn luyện và chấm điểm.

![Luồng tạo đặc trưng và phân nhóm ABC – XYZ](reports/so_do/do_an/6_dac_trung.png){#hinh:dac-trung width=15cm}

Bước hai để trống ngày hết hàng thay vì coi là nhu cầu thấp, rồi mới tính giá trị trễ. Bước ba ghi rõ ngưỡng phân nhóm (A tới 75% giá trị xuất kho, B tới 92%; X có hệ số biến thiên tới 0,5, Y tới 1,0). Kết quả là bảng 64 cột dùng chung cho mọi mô hình.

### Kiểm định cuốn chiếu một mô hình

Mọi mô hình đi qua cùng một khung đánh giá (@hinh:kiem-dinh). Tại mỗi mốc, mô hình chỉ thấy lịch sử đến hết ngày mốc và các cột biết trước của 28 ngày sau; dự báo âm được cắt về 0. Chỉ số chỉ chấm trên nhu cầu tin được, bỏ ngày kho nghỉ, ngày hết hàng và đơn B2B đột biến.

![Luồng kiểm định cuốn chiếu một mô hình](reports/so_do/do_an/7_kiem_dinh_cuon_chieu.png){#hinh:kiem-dinh width=15cm}

Vòng lặp dưới ô giữa dời khung sang mốc sau và học lại, nên mỗi mô hình được chấm trên nhiều mốc. Cả 27 mô hình đi qua đúng khung này, nên sai số ở Chương 4 so sánh trực tiếp được với nhau.

### Chọn mô hình theo luật ghi trước

Luật chọn được ghi trước khi chạy và dùng chung cho mọi vòng (@hinh:chon-mo-hinh): mỗi lần chỉ thử một thay đổi, chỉ thay mô hình đang dùng khi WMAPE trên tập kiểm định giảm ít nhất 0,005 và |Bias| không tăng quá 1 điểm phần trăm; tập kiểm tra chỉ chạy một lần sau khi đã chọn, không dùng để chọn lại. Quá trình năm vòng áp dụng luật này được trình bày ở mục @muc:o4-5-3. Điều kiện về Bias ngăn chọn một mô hình chỉ giảm sai số tổng rất ít mà lệch hệ thống lớn hơn, vì lệch hệ thống làm kho đặt thừa hoặc thiếu đều đặn.

![Luồng chọn mô hình theo luật ghi trước](reports/so_do/do_an/8_chon_mo_hinh.png){#hinh:chon-mo-hinh width=15cm}

Vòng nét đứt là nơi các ứng viên lần lượt được thử; hết ứng viên mới chấm tập kiểm tra, đúng một lần. Ô "Đạt được": `ket_hop_v4` có WMAPE kiểm định 0,358 và kiểm tra 0,356, gần bằng nhau, tức mô hình không bị chọn theo "đề thi".

### Nạp cơ sở dữ liệu và kiểm tra toàn vẹn

Chương trình nạp xóa tệp cơ sở dữ liệu cũ, tạo lại bảng từ lược đồ, nạp theo thứ tự khóa ngoại và ghi nhật ký từng bảng; lỗi ở bảng nào thì hoàn tác bảng đó và dừng (@hinh:nap-csdl). Sau khi nạp, chương trình tự kiểm tra: không vi phạm khóa ngoại, tệp không hỏng, số dòng và tổng lượng xuất khớp tệp nguồn, không có mã lạ, mọi dòng thỏa đẳng thức tồn kho; có lỗi thì trả mã thoát 1 để lệnh chạy lại toàn bộ dừng ngay.

![Luồng nạp cơ sở dữ liệu và kiểm tra toàn vẹn](reports/so_do/do_an/10_nap_csdl.png){#hinh:nap-csdl width=15cm}

Bảng danh mục nạp trước, bảng ghi theo ngày nạp sau; bước kiểm tra trả mã thoát 0 hoặc 1 để các bước sau biết có chạy tiếp hay không. Kết quả: 21 bảng, 3.744.542 dòng, đạt mọi phép kiểm tra.

### Dự báo 28 ngày tới

Đây là chức năng dự đoán thật sự: dự báo cho các ngày chưa xảy ra (@hinh:du-bao-tuong-lai). Trước khi tin kết quả tương lai, chương trình chạy lại mốc tuần cuối của tập kiểm tra và đòi hỏi trùng với dự báo đã lưu (lệch dưới 0,000001); không trùng thì dừng. Khoảng dự báo 80% và 95% lấy từ phân vị sai số của các dòng đã có thực tế.

![Luồng dự báo 28 ngày tới](reports/so_do/do_an/11_du_bao_tuong_lai.png){#hinh:du-bao-tuong-lai width=15cm}

Lịch 28 ngày tới chỉ dựng từ những gì đã lên lịch, không đoán sự kiện lạ. Kết quả là 3.388 dự báo (121 mã × 28 ngày); trên tập kiểm tra, khoảng 80% chứa 80,9% số ngày thực tế, khoảng 95% chứa 96,0%.

## Luồng nghiệp vụ tồn kho

### Đặt hàng mỗi ngày

@hinh:dat-hang là quy tắc đặt hàng mà mô phỏng và màn Hôm nay cùng dùng. Mỗi ngày kho mở cửa, với từng mã: nhận hàng đến hạn, bán theo nhu cầu (thiếu thì mất bán), lấy dự báo của mốc gần nhất đã qua, tính SS và ROP, so vị thế tồn kho với ROP. Lượng đặt theo quy tắc lai: nhóm X, Y đặt theo EOQ; nhóm Z (hàng mùa vụ, hàng chỉ bán dịp lễ) đặt đến mức, vì EOQ giả định nhu cầu đều (mục @muc:o4-7-2). Vị thế tồn kho là hàng trong kho cộng hàng đang về; khi vị thế xuống dưới ROP thì phát sinh một đơn, hàng về sau lead time của nhà cung cấp.

![Luồng nghiệp vụ đặt hàng mỗi ngày](reports/so_do/do_an/12_dat_hang_moi_ngay.png){#hinh:dat-hang width=15cm}

Vòng nét đứt là vòng lặp theo ngày; dòng chú thích dưới sơ đồ ghi đủ công thức SS, EOQ và mức đặt nhóm Z. Ô "Đạt được" so với dự báo mốc: Fill Rate 95,8% so với 91,7%, ngày-mã thiếu 735 so với 916, tồn kho bình quân thấp hơn 39%.

### Mô phỏng tồn kho và so sánh chính sách

Mô phỏng gồm hai bước (@hinh:mo-phong-ton-kho). Bước 1 trên validation2 chọn cặp quy tắc lượng đặt và chính sách AI có chi phí liên quan thấp nhất. Bước 2 chạy mọi chính sách trên 12 tháng kiểm tra với quy tắc đã chọn, ở ba mức phục vụ, rồi ghi kết quả vào cơ sở dữ liệu.

Bốn chính sách được so sánh là hiện trạng, công thức với dự báo mốc (trung bình trượt 28 ngày cập nhật mỗi tuần), công thức với dự báo AI, và AI kèm hệ số hiệu chỉnh lệch theo nhóm XYZ (@bang:bon-chinh-sach-dat-hang, Chương 4). Ba quy tắc lượng đặt ở bước 1 là EOQ, đặt đến mức, và quy tắc lai: EOQ cho nhóm X, Y, đặt đến mức cho nhóm Z. Với mỗi chính sách, mô phỏng đi qua từng ngày của 12 tháng, ghi cho từng mã lượng nhập, nhu cầu, lượng xuất, tồn cuối ngày, lượng đặt và ROP vào bảng `mo_phong_ngay`, rồi tổng hợp thành Fill Rate, số ngày-mã thiếu, tồn kho bình quân, số lần nhập và chi phí liên quan (chi phí đặt hàng + lưu kho + lợi nhuận mất). Vì mọi chính sách gặp cùng một chuỗi nhu cầu, phần chênh lệch giữa chúng chỉ đến từ cách đặt hàng. Chi phí liên quan là thước đo để chọn, Fill Rate là điều kiện phải giữ; bước 1 chọn trên validation2 để tập kiểm tra chỉ dùng một lần, giống cách chọn mô hình dự báo.

![Luồng mô phỏng tồn kho và so sánh chính sách](reports/so_do/do_an/13_mo_phong_ton_kho.png){#hinh:mo-phong-ton-kho width=15cm}

Vòng bên trái thử 3 quy tắc lượng đặt × 2 chính sách AI trên validation2; vòng giữa chạy bốn chính sách trên cùng một chuỗi nhu cầu thật ở ba mức phục vụ, nên chênh lệch chỉ đến từ cách đặt hàng. Ở mức 95%, chính sách AI giảm chi phí liên quan 35% so với dự báo mốc và 10% so với hiện trạng.

### Thử độ nhạy

Mỗi kịch bản chỉ đổi một yếu tố (hàng về trễ do tắc cảng, lead time dài thêm, chi phí tăng) và giữ nguyên mọi thứ khác (@hinh:do-nhay). Kịch bản gốc phải trùng kết quả mô phỏng chính: đây là phép kiểm tra rằng thử độ nhạy dùng đúng hàm mô phỏng.

![Luồng thử độ nhạy](reports/so_do/do_an/14_do_nhay.png){#hinh:do-nhay width=15cm}

Các kịch bản gồm tắc cảng 3, 5, 7 ngày, lead time dài thêm 2 ngày, chi phí đặt tăng 20%, chi phí lưu kho tăng 15%. Ô "Đạt được": chính sách AI có chi phí thấp nhất ở cả 39/39 lần thử (chi tiết ở @bang:thu-do-nhay-hang-ve).

### Gom đơn theo nhà cung cấp

Gom đơn có hai mức (@hinh:gom-don): gom các dòng cùng nhà cung cấp cùng ngày thành một phiếu, và đặt kèm các mã sắp chạm điểm đặt hàng. Phương án đặt kèm chỉ được giữ khi đạt luật ghi trước về chi phí và Fill Rate.

![Luồng gom đơn theo nhà cung cấp](reports/so_do/do_an/15_gom_don.png){#hinh:gom-don width=15cm}

Số ngày đặt kèm k chọn trên validation2 ra k = 1. Trên tập kiểm tra, 3.345 dòng đặt hàng gom còn 1.783 phiếu (chỉ gom cùng ngày: 2.404 phiếu), chi phí giảm 4,7%, Fill Rate 96,16%, với tỉ lệ phí chung giả định 0,5.

### Chấm điểm nhà cung cấp và cảnh báo giao chậm

Điểm nhà cung cấp kết hợp tỉ lệ đúng hạn và độ ổn định của thời gian giao; cảnh báo giao chậm chỉ dùng các đơn đã về tại thời điểm xét, không nhìn trước (@hinh:cham-diem-ncc). Với người lập kế hoạch, nhà cung cấp giao trễ thất thường buộc kho giữ thêm tồn kho an toàn, vì SS phải hấp thụ cả dao động của thời gian giao hàng; điểm nhà cung cấp cho biết nên giữ thêm hàng dự phòng hoặc làm việc lại với nhà cung cấp nào. Sơ đồ đi qua ba bước: đo độ trễ của từng đơn (ngày về thực tế trừ ngày hẹn), chấm và xếp loại từng nhà cung cấp, rồi theo dõi các đơn gần nhất để cảnh báo. Vì mô phỏng luôn giao đủ số lượng, điểm chỉ đo đúng hạn, chưa đo chỉ số giao đủ và đúng hạn (OTIF).

![Luồng chấm điểm nhà cung cấp và cảnh báo giao chậm](reports/so_do/do_an/16_cham_diem_ncc.png){#hinh:cham-diem-ncc width=15cm}

Đơn trễ không quá 1 ngày coi là đúng hạn; điểm = 60% đúng hạn + 40% độ ổn định, tốt từ 85, trung bình từ 70; cảnh báo khi 8 đơn gần nhất trễ trung bình từ 2 ngày. Tập kiểm tra: 3.285 đơn, đúng hạn 77,6%; cảnh báo bắt được 1/1 đợt giao chậm, không báo nhầm.

### Trữ hàng cho phiên livestream

Phiên bán hàng trực tuyến có nhu cầu bùng nổ trong vài giờ. Luồng gồm hai bước (@hinh:tru-hang-live): trước phiên chọn lượng trữ bằng mô hình newsvendor; trong phiên, từ giờ thứ ba ước lượng tốc độ bán từ số đã bán và đặt bổ sung từ nguồn nhanh nếu sẽ thiếu. Dữ liệu chưa có phiên livestream thật nên các tham số của phiên là giả định.

![Luồng trữ hàng cho phiên livestream](reports/so_do/do_an/17_tru_hang_live.png){#hinh:tru-hang-live width=15cm}

Lượng trữ Q theo phân vị Cu / (Cu + Co): lãi càng cao so với thiệt hại khi thừa thì trữ càng nhiều, mã bán lỗ thì không trữ. Hệ số khuyến mãi ×1,47 ước lượng từ dữ liệu; quy mô, mức giảm giá và tài trợ của phiên là giả định.

## Thiết kế giao diện và luồng người dùng

### Tổng quan các màn hình

Dashboard tổ chức như một bộ phiếu kế hoạch đặt hàng (@hinh:nguoi-dung): đầu phiếu chứa bộ lọc chung áp cho mọi màn, sáu thẻ chuyển màn nằm ngay dưới. Khi mở, dashboard kiểm tra cơ sở dữ liệu đã có chưa; chưa có thì hướng dẫn lệnh cần chạy. Mọi màn chỉ đọc cơ sở dữ liệu; quyết định duyệt đơn chỉ giữ trong phiên làm việc, đầu ra là tệp phiếu đặt hàng. Mọi biểu đồ có chú giải, đơn vị trên trục và ghi rõ số liệu là mô phỏng hay số bán thật.

![Luồng người dùng trên dashboard](reports/so_do/do_an/2_nguoi_dung.png){#hinh:nguoi-dung width=16cm}

Sơ đồ đọc từ trên xuống: bộ lọc chung ở đầu, rồi sáu cột ứng với sáu màn; trong mỗi cột, các ô xếp theo thứ tự người dùng gặp khi cuộn, từ tổng quát đến chi tiết. Dòng có mũi tên là thao tác chuyển màn, ví dụ bấm một dòng theo dõi mở màn Mặt hàng của mã đó.

### Duyệt đơn và tải phiếu đặt hàng

Màn Hôm nay là nơi người lập kế hoạch làm việc hằng ngày (@hinh:duyet-don). Đơn cần duyệt xếp theo số ngày đủ bán tăng dần để mã sắp hết lên đầu; mỗi dòng ghi rõ trong kho, đang về, ROP và lượng đề xuất để người dùng hiểu vì sao hệ thống đề xuất. Phiếu tải về gom theo nhà cung cấp, kèm ngày dự kiến về.

![Luồng duyệt đơn và tải phiếu đặt hàng](reports/so_do/do_an/21_duyet_don.png){#hinh:duyet-don width=15cm}

Ba bước là ba việc mỗi sáng: xem tình trạng, duyệt từng dòng (sửa theo bước MOQ), lập phiếu CSV gom theo nhà cung cấp. Vòng "còn dòng chờ duyệt" bảo đảm không đơn nào vào phiếu khi chưa được quyết định.

### Chạy mô hình và giải thích một mã

Màn Dự báo trả lời câu hỏi "hệ thống có thật sự dự đoán hay chỉ đọc lại số đã có" (@hinh:chay-mo-hinh). Bấm nút, hệ thống học lại mô hình từ dữ liệu, tính dự báo 28 ngày cho mã đang xem, đối chiếu với bản đã lưu, rồi giải thích một ngày bất kỳ theo từng yếu tố.

![Luồng chạy mô hình và giải thích một mã](reports/so_do/do_an/22_chay_mo_hinh.png){#hinh:chay-mo-hinh width=15cm}

Bản học lại phải trùng bản đã lưu tới sai số 0,000001; ngày kho nghỉ dự báo bằng 0. Với bộ M5, phần RNN dùng bản đã học sẵn mỗi tuần vì học lại mất nhiều thời gian.

## Luồng vận hành

Dữ liệu cho Power BI được xuất theo mô hình hình sao (mục @muc:power-bi).

### Chạy lại toàn bộ và đối chiếu kết quả {#muc:chay-lai}

Để chứng minh kết quả tái lập được, chương trình chạy lại dựng một bản sạch chỉ có mã nguồn và dữ liệu đầu vào, chạy tuần tự toàn bộ các bước, rồi so từng tệp kết quả với bản hiện có (@hinh:chay-lai). Kết quả lần chạy lại được trình bày ở Chương 5.

![Luồng chạy lại toàn bộ và đối chiếu kết quả](reports/so_do/do_an/19_chay_lai.png){#hinh:chay-lai width=15cm}

Bước lỗi thì dừng để sửa rồi chạy tiếp; tệp CSV được so từng số với sai lệch cho phép 0,000001.

## Tiểu kết chương

Hệ thống được thiết kế thành các khâu độc lập quanh một cơ sở dữ liệu chung 21 bảng, phục vụ ba tác nhân với 19 ca sử dụng. Mỗi chức năng có luồng xử lý riêng, đi đúng các bước của mã nguồn. Thiết kế có ba điểm chính: sáu khâu nối tiếp ghi vào một tệp SQLite 21 bảng, 3.744.542 dòng, đạt mọi phép kiểm tra toàn vẹn; mọi mô hình đi qua cùng khung kiểm định cuốn chiếu và luật chọn ghi trước; mô phỏng, thử độ nhạy và màn Hôm nay dùng chung một quy tắc đặt hàng, nên đề xuất trên màn hình khớp với kết quả mô phỏng. Chương 4 trình bày các mô hình và kết quả tính toán bên trong các luồng này; Chương 5 trình bày phần triển khai và kiểm chứng.
