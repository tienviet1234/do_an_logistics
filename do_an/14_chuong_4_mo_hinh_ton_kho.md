# XÂY DỰNG MÔ HÌNH DỰ BÁO VÀ CHÍNH SÁCH TỒN KHO

Chương này trình bày cách xây dựng hệ thống, từ dữ liệu đến quyết định đặt hàng, và kết quả đánh giá trên hai bộ dữ liệu đã mô tả ở Chương 2. Nguyên tắc xuyên suốt: **mọi lựa chọn đều đưa ra trên tập kiểm định theo luật ghi trước khi chạy; tập kiểm tra chỉ chạy một lần để báo cáo**, kể cả khi kết quả trên tập kiểm tra gợi ý một lựa chọn khác.

## Quy trình dự báo tổng thể {#muc:quy-trinh}
@hinh:quy-trinh tóm tắt quy trình từ lúc bắt đầu dự báo đến khi ra phiếu đặt hàng, gồm năm bước lớn. Mỗi bước chuyển sang bước sau một đầu ra cụ thể (dòng có mũi tên trong từng ô); ô cuối ghi những gì đạt được trên tập kiểm tra.

![Quy trình dự báo từ dữ liệu đến đặt hàng](reports/so_do/do_an/26_quy_trinh_du_bao.png){#hinh:quy-trinh width=16cm}

Các bước nhỏ trong từng bước lớn:

- **Chuẩn bị dữ liệu.** Thu nhận dữ liệu nhập – xuất – tồn, danh mục mã và lịch sự kiện; làm sạch theo đẳng thức tồn kho; đánh dấu ngày hết hàng, ngày kho nghỉ và đơn B2B đột xuất để loại khỏi nhu cầu dùng để học và chấm; phân nhóm ABC, XYZ trên tập huấn luyện; tạo đặc trưng; chia tập theo thời gian (mục @muc:o3-5, @muc:o4-3).
- **Học và kiểm định.** Dựng khung kiểm định cuốn chiếu: tại mỗi mốc, mô hình chỉ học dữ liệu đến ngày mốc rồi dự báo 28 ngày; chạy các phương pháp mốc làm thước so, rồi hồi quy tuyến tính, Prophet, LightGBM, học sâu và các phương án kết hợp (mục @muc:o4-4, @muc:o4-5).
- **Chọn mô hình.** Áp luật ghi trước trên validation2 qua năm vòng; tập kiểm tra chỉ chạy một lần để báo cáo (mục @muc:o4-5-3 đến @muc:o4-5-7).
- **Dự báo 28 ngày tới.** Trước khi dùng, chạy lại mốc cuối và đòi hỏi trùng bản đã lưu; dự báo kèm khoảng 80% và 95%, cập nhật mỗi tuần khi có số liệu mới (mục @muc:o4-5-5).
- **Tồn kho và đặt hàng.** Tính số lượng hàng tồn kho dự kiến từ dự báo nhu cầu (mục @muc:ton-tu-du-bao); tính tồn kho an toàn, điểm đặt hàng và lượng đặt; đề xuất đơn cho người lập kế hoạch duyệt trên dashboard (mục @muc:o4-7, @muc:dashboard).

Mỗi tuần có số liệu mới, quy trình quay lại bước "Dự báo 28 ngày tới" (đường nét đứt): dự báo lại nhưng không chọn lại mô hình. Các sơ đồ khác trong đồ án vẽ theo cùng cách: mỗi sơ đồ gồm vài bước lớn, đường đi một chiều và một ô "Đạt được"; các con số trong ô này được đọc từ tệp kết quả mỗi lần vẽ (`src/so_lieu_so_do.py`), không gõ tay.

## 4.2. Phân tích khám phá {#muc:o4-2}
Phân tích khám phá được thực hiện trên bộ mô phỏng (8 hình, `reports/eda/h01–h08`), vì đây là bộ có đủ nghiệp vụ Việt Nam; đặc điểm của bộ M5 đã tóm tắt ở mục @muc:o3-4.

Đỉnh lớn nhất trước Tết; đỉnh phụ tháng 9–10 (Trung thu, khai giảng, bão Yagi) (@hinh:eda-tong-xuat-theo-ngay).

![Tổng xuất kho toàn kho theo ngày](reports/eda/h01_tong_xuat_theo_ngay.png){#hinh:eda-tong-xuat-theo-ngay width=11cm}

Ngoài cao điểm, tổng xuất kho quanh 5.000–7.000 đơn vị/ngày, gần như đi ngang qua ba năm. Mùa Tết (vùng xám) lên 18.000–19.000, gấp gần ba lần, rồi rơi đột ngột khi kho nghỉ; bão Yagi (nét đứt) trùng một đỉnh khoảng 16.000.

Mỗi kiểu hàng có hình dạng nhu cầu riêng: ổn định, mùa vụ (bánh trung thu, mứt Tết), tăng khi bão (mì gói), rời rạc. Chu kỳ tuần: Thứ Bảy 1,16 lần mức trung bình, Chủ nhật 0,53 lần, nên chu kỳ 7 ngày là bắt buộc (@hinh:chu-ky-tuan).

Đồ chơi mùa thu gấp 3,75 lần, đồ trang trí mùa đông 2,47 lần, kem mùa hạ 1,96 lần (@hinh:eda-chi-so-mua).

![Chỉ số mùa theo nhóm hàng](reports/eda/h04_chi_so_mua.png){#hinh:eda-chi-so-mua width=8cm}

Mỗi ô là số bán của nhóm hàng trong mùa đó chia cho trung bình cả năm (đỏ: bán mạnh, xanh: bán yếu). Hàng thiết yếu (thực phẩm khô, sữa, gia vị) ở mức 0,8–1,3 cả bốn mùa; đồ chơi gần như chỉ bán mùa thu (0,05 ở ba mùa còn lại), đồ trang trí gần như không bán mùa hạ (0,06). Đây là hàng nhóm Z mà trung bình trượt không theo kịp.

Phân rã chuỗi tổng xuất kho: xu hướng gần như đi ngang, mùa vụ năm mạnh, phần dư lớn ở tuần Tết vì Tết âm lịch đổi ngày mỗi năm, cần biến ngày lễ riêng. Ma trận ABC × XYZ ở @bang:ma-tran-abc-xyz-so và @hinh:ma-tran-abc-xyz; theo Syntetos – Boylan có 58 mã đều, 54 thất thường, 9 rời rạc và thất thường.

Tác động của khuyến mãi được đo bằng hệ số của từng mã: số bán bình quân ngày có khuyến mãi chia cho ngày không khuyến mãi, so trong cùng tháng để không lẫn với mùa vụ. Trung vị tăng 60%; 4 mã có hệ số dưới 1 (@hinh:eda-tac-dong-khuyen-mai).

![Tác động của khuyến mãi lên số bán](reports/eda/h08_tac_dong_khuyen_mai.png){#hinh:eda-tac-dong-khuyen-mai width=10.5cm}

Phần lớn mã có hệ số 1,4–1,8 (bán tăng 40–80% khi khuyến mãi), vài mã tăng hơn gấp đôi; bốn mã bên trái mốc 1,0 không bán chạy hơn.

**Một bài học về nhiễu chéo.** Cách tính đầu tiên của @hinh:eda-tac-dong-khuyen-mai so ngày khuyến mãi với mọi ngày không khuyến mãi, và cho thấy 11 mã như thể "khuyến mãi làm giảm bán". Nguyên nhân là khuyến mãi của các mã này thường rơi vào lúc trái mùa, khi nhu cầu vốn thấp; so như vậy là so lẫn tác động của khuyến mãi với tác động của mùa. Khi đổi sang so trong cùng tháng, hiện tượng này gần như biến mất. Đây là ví dụ cụ thể của nhiễu chéo (confounding): một yếu tố thứ ba (mùa vụ) ảnh hưởng đồng thời tới cả "có khuyến mãi" và "lượng bán".

**Hàm ý cho mô hình:** cần biến thứ trong tuần, biến ngày lễ có cửa sổ trước–sau, biến theo âm lịch cho Tết và Trung thu, biến khuyến mãi; nhóm Z và hàng mùa vụ là nơi mô hình có thông tin sự kiện được kỳ vọng thắng phương pháp mốc.

## 4.3. Đặc trưng {#muc:o4-3}
Bảng đặc trưng của bộ mô phỏng có 132.616 dòng × 64 cột (`src/dac_trung.py`); các nhóm cột và cột nào biết trước khi dự báo ở @bang:dac-trung (Chương 2). Bão, thời tiết, dịch bệnh không biết trước nên chỉ dùng để giải thích và loại khỏi chấm điểm, không đưa vào mô hình.

Hai quyết định để tránh rò rỉ thông tin:

- Phân loại ABC/XYZ trong danh mục gốc tính trên cả 36 tháng, tức có nhìn vào giai đoạn kiểm tra. Phân loại được tính lại chỉ trên tập huấn luyện; 2 mã đổi nhóm ABC, 3 mã đổi nhóm XYZ. Mô hình dùng bản tính lại.
- Mục tiêu học và chấm (`y_cham`) bỏ các ngày hết hàng, kho đóng cửa và đơn hàng lớn đột xuất (đơn B2B không biết trước): 8.706 dòng hết hàng hoặc kho đóng cửa được bỏ khỏi mục tiêu.

**Số bán cùng ngày âm lịch năm trước** là đặc trưng riêng cho Việt Nam: vì Tết và Trung thu lệch vài tuần mỗi năm theo dương lịch, giá trị "cùng ngày năm trước" (364 ngày) đặt đỉnh Tết sai chỗ. Đặc trưng âm lịch dịch theo khoảng cách giữa hai Tết (hoặc hai Trung thu) gần nhất, nên so đúng "8 ngày trước Tết năm nay" với "8 ngày trước Tết năm ngoái".

## 4.4. Khung đánh giá {#muc:o4-4}
**Chia tập theo thời gian** (bộ mô phỏng; bộ M5 chia theo cùng quy tắc, tự suy từ ngày cuối dữ liệu):

- Huấn luyện: 01/10/2023 – 30/09/2025 (24 tháng, đủ 2 mùa Tết).
- Kiểm định (validation2): 13 mốc từ 30/09/2024 đến 01/09/2025, cùng ngày với các mốc kiểm tra nhưng sớm hơn một năm, nên có đủ Tết, Trung thu và bão.
- Kiểm tra (test): 12 tháng cuối, 01/10/2025 – 30/09/2026.

**Kiểm định cuốn chiếu:** tại mỗi mốc, mô hình học từ dữ liệu đến mốc và dự báo 28 ngày tiếp theo. Ban đầu các mốc cách nhau 28 ngày; từ vòng 4 các mốc cách nhau **7 ngày**, đúng như cách dùng thực tế là cập nhật dự báo mỗi tuần, và mỗi ngày được chấm trên bản dự báo **mới nhất** có trước nó.

**Chỉ số:** WMAPE theo ngày (chỉ số chính), WMAPE theo tuần, Bias, MASE, và WMAPE theo nhóm X, Y, Z (mục @muc:o2-3-1). Chỉ chấm trên nhu cầu tin được (`y_cham`).

**Luật chọn, ghi trước khi chạy, dùng chung cho mọi vòng:** chọn phương án có WMAPE kiểm định thấp nhất; chỉ thay mô hình đang dùng nếu WMAPE giảm ít nhất 0,005 và |Bias| không tăng quá 1 điểm phần trăm; chênh lệch nhỏ hơn thì giữ phương án đơn giản hơn.

**Kiểm tra không nhìn trước:** mọi ngày dự báo nằm sau mốc; giá trị trễ ở ngày xa nhất bằng đúng số bán ngày mốc; với mô hình học sâu, đổi toàn bộ nhu cầu sau mốc thành số ngẫu nhiên thì đầu vào mô hình không đổi.

## 4.5. Kết quả dự báo trên bộ mô phỏng {#muc:o4-5}
Bộ mô phỏng được dùng để xây dựng và chọn mô hình qua 5 vòng. Mỗi vòng có luật ghi trước, chọn trên kiểm định.

### 4.5.1. Phương pháp mốc {#muc:o4-5-1}
Trong các phương pháp mốc, **trung bình trượt 28 ngày** tốt nhất (WMAPE test 0,640, giảm 17,2% so với Seasonal Naive 0,773). Seasonal Naive kém nhất dù dữ liệu có chu kỳ tuần rõ, vì chép nguyên một tuần là chép cả nhiễu của tuần đó. ARIMA chạy cho 28 mã nhóm A nhưng vẫn kém Croston trên nhóm này (0,493 so với 0,484) mà chậm gấp khoảng 20 lần, nên không mở rộng. ETS dự báo thừa có hệ thống (Bias −16,7%). Croston và TSB không thắng ngay cả ở nhóm "rời rạc và thất thường", vì 9 mã nhóm này trong dữ liệu là hàng thời vụ chứ không phải hàng bán lẻ tẻ ngẫu nhiên. **Điểm yếu chung là nhóm Z**: phương pháp mốc tốt nhất vẫn sai 127%, vì không phương pháp nào biết sắp tới Tết hay Trung thu.

### 4.5.2. Prophet và LightGBM {#muc:o4-5-2}
- **Prophet** (mỗi mã một mô hình, lịch lễ và khuyến mãi biết trước, dạng cộng chọn trên kiểm định): WMAPE test 0,454, giảm 29% so với trung bình trượt. Lợi thế đến từ lịch lễ: nhóm Z giảm từ 1,272 xuống 0,638, nhóm X chỉ cải thiện nhẹ (0,408 → 0,383).
- **LightGBM** (một mô hình chung cho 121 mã, hàm mất mát Tweedie chọn trên kiểm định): WMAPE test 0,399, chính xác nhất theo ngày ở thời điểm đó, nhanh hơn Prophet khoảng 20 lần. Nhưng **dự báo thiếu hàng mùa vụ trước cao điểm**: Bias nhóm Z +40,2%. Với kho, thiếu hàng trước Tết là sai lầm đắt nhất.

Độ quan trọng đặc trưng của LightGBM: mã hàng 35,5%, trung bình 7 ngày (tính đến 28 ngày trước) 10,8%, số bán cùng ngày năm trước 7,7%, loại mùa vụ 7,3%, số ngày đến Tết 5,5%. Khuyến mãi chỉ xếp hạng 13 dù làm bán tăng 60%: khuyến mãi chỉ chiếm khoảng 8% số ngày, và độ quan trọng kiểu "gain" đo tổng đóng góp chứ không đo độ lớn tác động mỗi lần.

### 4.5.3. Chọn mô hình: bài học về tập kiểm định {#muc:o4-5-3}
Hai mô hình mạnh ở hai chỗ khác nhau, nên các phương án kết hợp được thử: dự báo = w × LightGBM + (1 − w) × Prophet, với w chung hoặc theo nhóm XYZ.

**Vòng 1** dùng tập kiểm định là 6 mốc tháng 4–9/2025, một giai đoạn không có Tết hay cao điểm lớn. Luật chọn ra LightGBM. Trên test, phương án trung bình hai mô hình lại tốt hơn ở mọi chỉ số. Nguyên nhân: giai đoạn kiểm định "êm" không làm lộ điểm yếu dự báo thiếu trước cao điểm của LightGBM. Đề tài **không** đổi sang phương án trung bình dựa trên kết quả test, vì như vậy là chọn theo đề thi.

**Vòng 2** chỉ đổi một điều: tập kiểm định thành 13 mốc cùng ngày với các mốc test nhưng sớm hơn một năm (validation2), có đủ mùa cao điểm. Validation2 lộ đúng điểm yếu của LightGBM (Bias +12,9%, sát mức +11,7% trên test), và thứ hạng trên validation2 khớp với test. Phương án được chọn là **kết hợp theo nhóm XYZ** (w LightGBM: X 0,9, Y 1,0, Z 0,6): hàng ổn định dựa gần hết vào LightGBM, hàng mùa vụ lấy 40% từ Prophet. WMAPE test 0,375.

**Bài học phương pháp:** tập kiểm định phải có cùng đặc điểm với giai đoạn sẽ áp dụng mô hình, ở đây là phải có mùa cao điểm.

@hinh:cac-vong tóm tắt năm vòng cải tiến mô hình theo luật ghi trước (luật ở @hinh:chon-mo-hinh); các mục tiếp theo trình bày vòng 3 đến vòng 5.

![Quá trình năm vòng cải tiến mô hình](reports/so_do/do_an/9_cac_vong.png){#hinh:cac-vong width=16cm}

Mỗi ô là một vòng, ghi thay đổi được thử và quyết định giữ hay bỏ theo luật. Qua năm vòng, WMAPE validation2 giảm từ 0,403 xuống 0,358; tập kiểm tra 0,356, Bias +3,0%.

### 4.5.4. Vòng 3: dùng dữ liệu đúng nghiệp vụ {#muc:o4-5-4}
Chẩn đoán trên validation2 cho thấy dự báo 1–7 ngày tới không chính xác hơn 15–28 ngày tới, vì LightGBM chỉ dùng số bán từ 28 ngày trước trở về, trong khi 58% mã có lead time không quá 7 ngày. Ba cải tiến được thử lần lượt, mỗi bước chỉ giữ nếu đạt luật. Mỗi dòng của @bang:vong-3 là một bước, so với dòng ngay trên nó; cột cuối ghi quyết định giữ hay bỏ theo luật ở @hinh:chon-mo-hinh (WMAPE giảm ít nhất 0,005, |Bias| không tăng quá 1 điểm):

Table: Các bước của vòng 3 trên validation2 {#bang:vong-3}

| Bước (validation2) | WMAPE | Bias | Theo luật |
|---|---:|---:|---|
| Gốc (LightGBM cũ) | 0,403 | +12,9% | — |
| A: dự báo theo tầm (3 mô hình cho ngày 1–7, 8–14, 15–28) | 0,392 | +11,8% | Giữ |
| B: thêm lịch sự kiện và số bán cùng ngày âm lịch năm trước | 0,385 | +10,2% | Giữ |
| F: dò 8 cấu hình tham số | 0,384 | +9,8% | Bỏ (chỉ giảm 0,0016) |
| Ghép với Prophet theo nhóm XYZ (`ket_hop_v3`) | **0,379** | +7,1% | Thay mô hình vòng 2 |

Trên test, `ket_hop_v3` đạt WMAPE 0,368 và **Bias +3,9%, lần đầu nằm trong ngưỡng ±5%**. Độ chính xác tăng nhờ cách dùng dữ liệu đúng nghiệp vụ (dùng số bán gần nhất cho dự báo ngắn hạn, so theo âm lịch), không nhờ chỉnh tham số.

### 4.5.5. Vòng 4: cập nhật mỗi tuần và khoảng dự báo {#muc:o4-5-5}

@bang:vong-4 ghi kết quả từng bước của vòng 4 trên validation2 và quyết định theo luật ghi trước.

Table: Các bước của vòng 4 trên validation2 {#bang:vong-4}

| Bước (validation2) | WMAPE | Bias | Theo luật |
|---|---:|---:|---|
| Đang giữ `ket_hop_v3` (cập nhật mỗi 28 ngày) | 0,379 | +7,1% | |
| B1: tự hiệu chỉnh lệch từ sai số đã qua | 0,383 | +3,5% | Bỏ: lệch giảm một nửa nhưng WMAPE tăng |
| B2: cảnh báo bão 4 ngày trước | 0,384 | +5,8% | Bỏ: sai số trong cửa sổ bão tăng |
| **B3: cập nhật dự báo mỗi tuần** (`ket_hop_v4`) | **0,358** | +5,5% | Giữ |
| Sàn sai số (đối chiếu) | ≈ 0,286 | | |

*Sàn sai số là sai số còn lại nếu biết đúng nhu cầu kỳ vọng từng ngày; chỉ tính được trên dữ liệu mô phỏng.*

Ba điều rút ra:

- **Sửa lệch ở khâu dự báo làm WMAPE tệ đi.** Với nhu cầu lệch phải, con số làm WMAPE nhỏ nhất là trung vị, thấp hơn trung bình; nên dự báo "hơi thấp" lại là tối ưu theo WMAPE. Lệch được xử lý ở khâu tồn kho (hệ số hiệu chỉnh, mục @muc:o4-7).
- **Rủi ro hiếm như bão không sửa được bằng một hệ số cố định** khi chỉ có một vài trận để học; xử lý bằng khoảng dự báo và tồn kho an toàn.
- **Cải thiện lớn nhất đến từ quy trình** (dùng số liệu mới nhất mỗi tuần), không từ mô hình phức tạp hơn.

**Khoảng dự báo 80% và 95%** lấy theo phân vị thực nghiệm của sai số, học trực tuyến qua các mốc (mốc k chỉ học từ dòng đã có thực tế tại mốc). Trên test, tỉ lệ thực tế rơi vào khoảng 80% là 80,9%, khoảng 95% là 96,0%; với tổng nhu cầu trong lead time là 81,3% và 95,5%. Các tỉ lệ này khớp mức danh nghĩa.

@hinh:k-tin-cay-khoang chia nhỏ kết quả này. Theo nhóm hàng, nhóm X và Y khớp gần đúng mức danh nghĩa (80,0% và 79,8% cho khoảng 80%; 95,0% cho khoảng 95%); nhóm Z rộng hơn cần thiết một chút (82,8% và 98,0%), tức là khoảng dự báo của hàng mùa vụ thận trọng hơn. Theo số tuần dự báo trước, tỉ lệ gần như không đổi từ tuần 1 đến tuần 4 (81,0–81,4% và 96,1–96,3%): khoảng tự rộng ra khi dự báo xa hơn, đúng mức cần thiết. Đây là điều kiện để dùng khoảng dự báo khi tính tồn kho an toàn.

![Độ tin cậy của khoảng dự báo 80% và 95%, tập kiểm tra, bộ mô phỏng](reports/ket_qua/k11_do_tin_cay_khoang.png){#hinh:k-tin-cay-khoang width=15cm}

### 4.5.6. Vòng 5: học sâu {#muc:o4-5-6}
LSTM, RNN (mã hóa – giải mã, một mô hình chung cho 121 mã, cấu hình cố định trước khi chạy) và ba mô hình TiDE, N-HiTS, TFT (thư viện NeuralForecast) được đưa vào cùng khung đánh giá. Theo luật, **hệ thống giữ `ket_hop_v4`**: không ứng viên nào vừa giảm WMAPE validation2 ít nhất 0,005 vừa giữ được Bias (phương án ghép v4 với LSTM giảm WMAPE 0,0065 nhưng |Bias| tăng 2,2 điểm; phương án ghép v4 với TFT giảm WMAPE 0,006 — từ 0,358 xuống 0,352 — nhưng |Bias| tăng 1,8 điểm, từ +5,5% lên +7,3%, vượt mức tối đa 1 điểm).

**Ghi nhận trung thực:** trên test, RNN (0,349), phương án ghép v4 với LSTM (0,351), phương án ghép v4 với TFT (0,354) và LSTM (0,355) đều có WMAPE **thấp hơn** `ket_hop_v4` (0,356), đổi lại dự báo thiếu nhiều hơn (Bias +7,2%, +4,8%, +5,0%, +5,2% so với +3,0%). Quyết định không đổi vì đã chọn trên validation2 và chênh lệch nhỏ. Một giải thích có thể là validation2 bắt đầu khi mới có một năm dữ liệu, trong khi học sâu cần nhiều dữ liệu hơn; giải thích này **chưa được kiểm chứng**.

### 4.5.7. Tổng hợp trên tập kiểm tra (bộ mô phỏng) {#muc:o4-5-7}
@bang:wmape-tren-tap-kiem-tra tổng hợp sai số trên tập kiểm tra của các mô hình chính: theo ngày, theo tuần và theo nhóm X, Y, Z.

Table: WMAPE trên tập kiểm tra, bộ mô phỏng (chọn lọc) {#bang:wmape-tren-tap-kiem-tra}
| Mô hình | WMAPE ngày | WMAPE tuần | Bias | X | Y | Z |
|------------|----:|----:|---:|--:|--:|--:|
| **Kết hợp v4, cập nhật tuần (đang dùng)** | **0,356** | 0,203 | +3,0% | 0,310 | 0,378 | 0,477 |
| RNN (không đạt luật trên validation2) | 0,349 | 0,209 | +7,2% | 0,301 | 0,367 | 0,474 |
| Kết hợp v4 + TFT (không đạt luật) | 0,354 | 0,205 | +5,0% | 0,308 | 0,370 | 0,477 |
| LSTM (không đạt luật) | 0,355 | 0,210 | +5,2% | 0,314 | 0,383 | 0,459 |
| Kết hợp v3, cập nhật 28 ngày | 0,368 | 0,226 | +3,9% | 0,319 | 0,392 | 0,496 |
| LightGBM | 0,399 | 0,269 | +11,7% | 0,312 | 0,391 | 0,638 |
| TFT | 0,425 | 0,302 | +17,1% | 0,322 | 0,409 | 0,710 |
| Prophet | 0,454 | 0,257 | −4,9% | 0,383 | 0,486 | 0,638 |
| Hồi quy tuyến tính Ridge (thêm theo góp ý) | 0,461 | 0,318 | −0,2% | 0,317 | 0,442 | 0,860 |
| TiDE | 0,477 | 0,357 | +17,8% | 0,373 | 0,446 | 0,767 |
| TB trượt 28 ngày, cập nhật tuần | 0,584 | 0,443 | −0,2% | 0,391 | 0,558 | 1,116 |
| TB trượt 28 ngày | 0,640 | 0,511 | −0,8% | 0,408 | 0,653 | 1,272 |
| Croston SBA | 0,651 | 0,516 | +0,4% | 0,395 | 0,589 | 1,365 |
| Seasonal Naive | 0,773 | 0,598 | −11,0% | 0,475 | 0,597 | 1,636 |

*Bias dương là dự báo thấp hơn thực tế. Hồi quy tuyến tính Ridge: mỗi mã một phương trình, thêm theo góp ý, không tham gia chọn mô hình (mục @muc:hoi-quy).*

Bảng chia ba lớp: mô hình đang dùng, học sâu và phương án ghép ở 0,35–0,36 (mô hình đang dùng có Bias nhỏ nhất); mô hình đơn lẻ 0,40–0,48; phương pháp mốc từ 0,58. Khoảng cách chủ yếu nằm ở nhóm Z (0,46 so với 1,64).

@hinh:k-tet so dự báo với thực tế ở hai mốc trước Tết và trước Trung thu.

![Dự báo 28 ngày so với thực tế, tổng toàn kho, hai mốc trước Tết và trước Trung thu](reports/ket_qua/k02_du_bao_vs_thuc_te_tet.png){#hinh:k-tet width=15cm}

Trước Tết (trái), trung bình trượt là đường thẳng khoảng 8.000 đơn vị/ngày; mô hình đi lên cùng thực tế nhưng thấp hơn ở đỉnh (15.000–16.000 so với hơn 20.000), đúng với Bias dương. Trước Trung thu (phải), mô hình bám sát cả nhịp tuần lẫn đợt tăng giữa tháng.

Để đánh giá đầy đủ, @hinh:k-du-chi-so-mp đặt cạnh nhau cả năm chỉ số sai số của mọi mô hình trên tập kiểm tra: WMAPE, MAE, RMSE, MASE và Bias.

![Đủ năm chỉ số sai số của các mô hình, tập kiểm tra, bộ mô phỏng](reports/ket_qua/k08_chi_so_day_du_mp.png){#hinh:k-du-chi-so-mp width=15cm}

Thứ hạng theo WMAPE, MAE và MASE gần như trùng nhau, vì cùng đo sai số tuyệt đối. RMSE phạt nặng những ngày sai nhiều, nên các mô hình hay trượt ở đỉnh mùa vụ (LightGBM, TFT) tụt hạng. Bias cho thấy mô hình nào dự báo thiếu có hệ thống. MASE của mọi mô hình trí tuệ nhân tạo (Prophet, LightGBM, học sâu, các phương án ghép) đều dưới 1, tức là tốt hơn lặp lại tuần trước tính trên cùng mã.

@hinh:k-theo-tam cho thấy sai số tăng theo số ngày dự báo trước. Đây là lý do đồ án cập nhật dự báo mỗi tuần: đặt hàng luôn dùng phần dự báo gần, chính xác hơn.

![Sai số theo số ngày dự báo trước, tập kiểm tra, mô hình được chọn so với trung bình trượt, hai bộ dữ liệu](reports/ket_qua/k09_sai_so_theo_tam.png){#hinh:k-theo-tam width=15cm}

Ở bộ mô phỏng (trái), sai số trung bình trượt vọt trên 110% cứ mỗi 7 ngày (ngày 5, 12, 19, 26) vì không có chu kỳ tuần, còn mô hình được chọn ổn định ở 33–38%. Ở M5 (phải), cả hai tăng dần theo số ngày dự báo trước (mô hình từ khoảng 29% lên 36%, trung bình trượt từ 33% lên 42%), khoảng cách hẹp hơn nhiều.

Mô hình đang dùng giảm WMAPE **54%** so với Seasonal Naive và **39%** so với trung bình trượt cùng cập nhật mỗi tuần (0,356 so với 0,584), đạt tiêu chí "giảm ít nhất 20%" và Bias trong ±5%. Tuy nhiên, như Chương 2 đã nêu, nhu cầu mô phỏng được sinh từ chính các yếu tố mà mô hình biết trước, nên con số này **lạc quan hơn thực tế**. Mục @muc:o4-6 cho thấy lạc quan đến đâu.

## 4.6. Kết quả dự báo trên số bán thật M5 {#muc:o4-6}
Quy trình được chạy lại trên bộ M5 với **cấu hình mô hình giữ nguyên, không dò thêm**: trung bình trượt 28 ngày, lặp tuần trước, Prophet, LightGBM theo tầm, LSTM, RNN, tất cả cập nhật mỗi 7 ngày. Trọng số ghép dò trên validation2 của M5. Ba câu hỏi kiểm chứng được ghi trước khi chạy: (a) mô hình chọn có thấp hơn trung bình trượt trên test không; (b) thứ hạng các mô hình có giống bộ mô phỏng không; (c) mức giảm sai số so với trung bình trượt lớn đến đâu so với 39% của bộ mô phỏng.

Kết quả trên tập kiểm tra của M5 ở @bang:ket-qua-tren-m5-tap.

Table: Kết quả trên M5, tập kiểm tra {#bang:ket-qua-tren-m5-tap}
| Mô hình | WMAPE ngày | WMAPE tuần | Bias | X | Y | Z |
|------------|----:|----:|---:|--:|--:|--:|
| **Ghép RNN với (LightGBM + Prophet), được chọn** | **0,307** | 0,162 | +3,1% | 0,299 | 0,328 | 0,930 |
| RNN | 0,311 | 0,170 | +4,4% | 0,303 | 0,331 | 0,906 |
| LightGBM + Prophet | 0,313 | 0,164 | +2,0% | 0,305 | 0,337 | 0,989 |
| LightGBM | 0,314 | 0,165 | +2,0% | 0,306 | 0,337 | 1,001 |
| LSTM | 0,317 | 0,178 | +4,6% | 0,308 | 0,343 | 0,792 |
| TB trượt 28 ngày | 0,356 | 0,187 | +0,4% | 0,343 | 0,390 | 0,989 |
| Hồi quy tuyến tính Ridge (thêm theo góp ý) | 0,365 | 0,225 | −2,0% | 0,340 | 0,439 | 1,000 |
| Prophet | 0,389 | 0,250 | +1,1% | 0,350 | 0,502 | 1,038 |
| Lặp tuần trước | 0,420 | 0,200 | +0,5% | 0,410 | 0,446 | 1,173 |

*Mô hình được chọn trên validation2 (WMAPE 0,331); nhóm Z của M5 chỉ có 1 mã. Hồi quy tuyến tính Ridge: mỗi mã một phương trình, thêm theo góp ý, không tham gia chọn mô hình (mục @muc:hoi-quy).*

**Trả lời ba câu hỏi ghi trước:**

- **(a) Có, nhưng ít hơn nhiều:** mô hình được chọn giảm WMAPE **13,8%** so với trung bình trượt.
- **(b) Giống một phần.** Trên cả hai bộ, mô hình ghép và học sâu đứng đầu, sát nhau, và Prophet kém LightGBM. Khác biệt: trên M5, trung bình trượt (0,356) **tốt hơn Prophet** (0,389), còn trên bộ mô phỏng trung bình trượt kém xa Prophet.
- **(c) Mức giảm 13,8% trên số thật, so với 39% trên bộ mô phỏng**, chỉ bằng khoảng một phần ba. Đây là con số quan trọng nhất của phần dự báo: dữ liệu mô phỏng có quy luật rõ, sinh từ chính các yếu tố mà mô hình được biết trước, nên làm trí tuệ nhân tạo trông tốt hơn nhiều so với trên số bán thật. **Con số 39% không được trình bày như hiệu quả dự kiến khi áp dụng thực tế.**

Ba mô hình TiDE, N-HiTS, TFT trên M5 đều kém mô hình đang dùng (WMAPE test 0,328; 0,341; 0,325, Bias +5,5% đến +10,9%); phương án ghép thêm TiDE không đạt luật thay mô hình trên validation2 (`reports/so_lieu_do_an.md`, mục 10.2). Một điểm đáng chú ý là trên M5, mô hình được chọn có dùng học sâu (RNN), còn trên bộ mô phỏng thì không. M5 có hơn 5 năm dữ liệu so với 3 năm của bộ mô phỏng; đây có thể là lý do học sâu đóng góp được vào mô hình ghép, nhưng điều này chưa được kiểm chứng riêng.

@hinh:k-du-chi-so-m5 là năm chỉ số sai số của các mô hình trên M5. Khác bộ mô phỏng, các mô hình trên số bán thật sát nhau hơn nhiều: trung bình trượt chỉ kém mô hình được chọn khoảng 10–17% ở WMAPE, MAE, RMSE và MASE, và còn có Bias gần 0 hơn (+0,4% so với +3,1%).

![Đủ năm chỉ số sai số của các mô hình, tập kiểm tra, số bán thật M5](reports/ket_qua/k08_chi_so_day_du_m5.png){#hinh:k-du-chi-so-m5 width=16cm}

### Hồi quy tuyến tính: bổ sung theo góp ý của giảng viên {#muc:hoi-quy}
Theo góp ý của giảng viên, hồi quy tuyến tính Ridge (mục @muc:o2-2-4) được bổ sung sau khi mô hình của đồ án đã chọn, theo đúng quy trình chung (`src/mo_hinh_hoi_quy.py`): chọn trong 12 cấu hình (một phương trình chung / mỗi nhóm hàng / mỗi mã × có hoặc không lịch lễ × alpha 1 hoặc 10) chỉ trên validation2, chạy tập kiểm tra đúng một lần, cập nhật mỗi 7 ngày, không thay mô hình được chọn. Trên cả hai bộ, cấu hình thắng là **mỗi mã một phương trình, alpha 10** (bộ mô phỏng bỏ lịch lễ, M5 giữ); một phương trình chung kém nhất (WMAPE validation2 0,644 và 0,401) vì tác động lễ của vài mã bị rải sang mọi mã. Kết quả test nằm trong @bang:wmape-tren-tap-kiem-tra và @bang:ket-qua-tren-m5-tap:

- **Bộ mô phỏng:** hồi quy giảm 21% sai số so với trung bình trượt nhưng vẫn kém mô hình được chọn khoảng 29%. Ở nhóm X (hàng bán đều), hồi quy gần bằng mô hình được chọn (0,317 so với 0,310): với hàng ổn định, một phương trình tuyến tính theo thứ, tháng và số bán các ngày trước đã đủ. Ở nhóm Z (mùa vụ), hồi quy kém xa (0,860 so với 0,477): đỉnh mùa ngắn và đột ngột cần tương tác giữa các yếu tố (cây quyết định) hoặc thành phần ngày lễ riêng (Prophet).
- **Số bán thật M5:** hồi quy (0,365) còn kém trung bình trượt (0,356) một chút. LightGBM đạt 0,314. Với số bán thật nhiễu và ít mùa vụ rõ, phương trình tuyến tính không thêm được gì so với trung bình đơn giản.
- **Kết luận của đồ án không đổi:** hồi quy là mốc trung gian giữa phương pháp đơn giản và mô hình cây, và củng cố nhận định trí tuệ nhân tạo có giá trị nhất ở hàng mùa vụ.

### Số lượng hàng tồn kho tính từ dự báo nhu cầu {#muc:ton-tu-du-bao}
Theo yêu cầu của giảng viên, chỉ số cần dự đoán là **số lượng hàng tồn kho**, được tính từ dự báo nhu cầu. Tại mỗi mốc dự báo của tập kiểm tra (mỗi tuần một mốc), tồn kho dự kiến của từng mã cho 28 ngày sau mốc được tính bằng đẳng thức tồn kho:

$$\text{tồn dự kiến}_t = \max\left(0;\ \text{tồn dự kiến}_{t-1} + \text{nhập theo lịch}_t - \text{nhu cầu dự báo}_t\right)$$ {#ct:ton-du-kien}

Điểm xuất phát là tồn kho thật cuối ngày mốc. Lượng nhập 28 ngày tới được giả định đã biết (đơn đã đặt, hàng đang về). Kết quả được so với tồn kho thật từng ngày. Phép kiểm tra: thay dự báo bằng đúng lượng xuất thật thì tồn kho dự kiến trùng tồn kho thật ở mọi dòng (lệch 0). Vì vậy sai số của tồn kho dự kiến chỉ đến từ sai số dự báo nhu cầu, và cộng dồn theo ngày. Cách tính này dùng chung một hàm với màn Thử nghiệm mô hình (mục @muc:thu-nghiem).

@hinh:k-ton-tu-du-bao so tồn kho tính từ dự báo với tồn kho thật trên tập kiểm tra.

![Số lượng hàng tồn kho tính từ dự báo nhu cầu so với tồn kho thật, tập kiểm tra](reports/ket_qua/k10_ton_kho_tu_du_bao.png){#hinh:k-ton-tu-du-bao width=15cm}

*Tồn kho đi kèm bộ M5 là mô phỏng trên số bán thật.*

- **Bộ mô phỏng:** tồn kho tính từ dự báo của mô hình được chọn sai 9,3% (WMAPE trên 166.012 điểm mã × ngày), so với 20,4% khi tính từ trung bình trượt. Sai số tăng dần theo số ngày sau mốc nhưng chậm hơn nhiều: tuần 1 là 3,8% so với 7,2%; tuần 4 là 14,1% so với 32,7%. Ví dụ mốc trước Tết (phần trên của hình): dự báo trung bình trượt không thấy được đợt bán tăng trước Tết, nên sau 4 tuần tồn kho dự kiến cao hơn thật khoảng 12,4 tỷ đồng (theo giá vốn); với dự báo của mô hình được chọn, mức chênh là khoảng 4,0 tỷ đồng: còn thiếu đỉnh Tết nhưng bám sát hơn nhiều. Trên 13 mốc chung với cách lặp lại tuần trước, mức sai lần lượt là 10,1% (mô hình được chọn), 20,1% (trung bình trượt) và 20,5% (lặp lại tuần trước).
- **Số bán thật M5:** mô hình được chọn chỉ hơn trung bình trượt một chút (18,1% so với 18,8%); ở tuần thứ 4 hai cách gần như ngang nhau (31,3% so với 31,0%). Kết quả này nhất quán với mục @muc:o4-6: trên số bán thật, lợi thế của dự báo nhỏ hơn nhiều. Đường sai số có dạng răng cưa vì tồn kho đi kèm bộ M5 được mô phỏng theo quy tắc đặt hàng mỗi 7 ngày: ngày hàng về, tồn kho tăng lên nên sai số tính theo tỉ lệ giảm xuống.

## 4.7. Chính sách tồn kho {#muc:o4-7}
### 4.7.1. Thiết kế mô phỏng {#muc:o4-7-1}
Mô phỏng so sánh bốn chính sách đặt hàng (@bang:bon-chinh-sach-dat-hang):

Table: Bốn chính sách đặt hàng được so sánh {#bang:bon-chinh-sach-dat-hang}

| Chính sách | Mô tả |
|---|---|
| Hiện trạng | Bộ mô phỏng: đơn hàng có sẵn trong dữ liệu, người lập kế hoạch dùng đường nhu cầu kỳ vọng của tương lai, chỉ lệch ±10%: **đối thủ mạnh hơn thực tế**. Bộ M5: không có tồn kho thật, dùng một quy tắc kinh nghiệm (mỗi 7 ngày đặt đủ 21 ngày bán theo trung bình 28 ngày trước) |
| Công thức + dự báo mốc | SS, ROP, lượng đặt theo Chương 1, dự báo bằng trung bình trượt 28 ngày cập nhật mỗi tuần |
| Công thức + dự báo AI | Như trên, dự báo bằng mô hình đã chọn |
| AI + hiệu chỉnh lệch | Như trên, dự báo nhân thêm hệ số hiệu chỉnh lệch theo nhóm XYZ ước lượng trên validation2 |

**So sánh chính là AI với dự báo mốc dùng cùng công thức, cùng tần suất cập nhật**: chỉ khác nhau ở dự báo, nên chênh lệch đo đúng giá trị của dự báo.

Mô phỏng vận hành kho trong 12 tháng của tập kiểm tra, cho 121 mã. Mọi chính sách dùng **chung** nhu cầu thật (kể cả nhu cầu ở ngày hết hàng, chỉ dùng để chấm), thời gian giao hàng thực tế (bốc ngẫu nhiên một lần với hạt giống cố định, cộng chậm do bão và nhà cung cấp), tồn kho ban đầu, chi phí và mức phục vụ. Mỗi ngày kho mở cửa: nếu tồn hiện có cộng hàng đang về không vượt ROP thì đặt hàng; hết hàng thì mất bán. Chỉ dùng dự báo của mốc gần nhất đã qua.

@hinh:k-rang-cua minh họa cách quy tắc đặt hàng vận hành trên một mã: tồn kho giảm dần, chạm điểm đặt hàng thì đặt, hàng về sau thời gian chờ.

![Mô hình răng cưa của một mã hàng: tồn kho, điểm đặt hàng và các lần đặt](reports/ket_qua/k06_rang_cua_sku001.png){#hinh:k-rang-cua width=13cm}

Mỗi "răng" gồm đoạn tồn giảm theo bán hàng, lần đặt khi chạm ROP (chấm đen) và bước nhảy khi hàng về (tam giác). ROP lên cao vào tháng 12 và đầu tháng 2 trước Tết; giữa tháng 2 tồn đi ngang vì kho nghỉ Tết; cuối tháng 2 tồn về 0 một lần trước khi hàng về, đúng giai đoạn nhu cầu khó dự báo nhất.

### 4.7.2. Chọn quy tắc lượng đặt: vấn đề của hàng chỉ bán dịp lễ {#muc:o4-7-2}
Vòng đầu dùng EOQ cho mọi mã. Kết quả cho thấy ở nhóm Z, chính sách AI giữ tồn gần gấp đôi hiện trạng, phần lớn chênh lệch nằm ở 5 mã chỉ bán dịp lễ (cây thông Noel, bánh quy Noel, đồ hóa trang và kẹo Halloween, dây đèn LED). Cơ chế: gần lễ dự báo tăng vọt, ROP tăng vọt, công thức đặt nhiều lần EOQ, hàng về khi mùa đã qua, nên vừa thiếu trong mùa vừa tồn tới cuối năm. **EOQ giả định nhu cầu đều**, không hợp với hàng thời vụ.

Vì phát hiện này đến từ tập kiểm tra, cách sửa được chọn trên validation2 theo luật mới: ba quy tắc lượng đặt (EOQ; đặt đến mức; lai = EOQ cho nhóm X, Y và đặt đến mức cho nhóm Z) × hai chính sách AI, chọn cặp có chi phí liên quan thấp nhất. Với dự báo cập nhật mỗi tuần, cặp được chọn là **quy tắc lai, AI + hiệu chỉnh** (chi phí liên quan validation2 4,05 tỷ đồng, so với 4,36 tỷ của EOQ). Quy tắc này được áp cho mọi chính sách theo công thức rồi chạy test một lần.

### 4.7.3. Kết quả trên bộ mô phỏng {#muc:o4-7-3}
@bang:truoc-sau-tap-kiem-tra so sánh bốn chính sách trên 12 tháng kiểm tra, mức phục vụ 95%.

Table: Trước – sau, tập kiểm tra, mức phục vụ 95%, bộ mô phỏng {#bang:truoc-sau-tap-kiem-tra}
| Chỉ số | Hiện trạng | Công thức + dự báo mốc | Công thức + dự báo AI | **AI + hiệu chỉnh** |
|---|---:|---:|---:|---:|
| Fill Rate | 93,57% | 91,69% | 95,33% | **95,82%** |
| Số ngày-mã thiếu hàng | 1.564 | 916 | 793 | **735** |
| Tồn kho bình quân (triệu đ) | 11.993,6 | 19.669,7 | 9.208,7 | 11.906,0 |
| Số lần nhập hàng | 1.910 | 3.575 | 3.467 | 3.192 |
| Chi phí đặt + lưu (triệu đ) | 2.766,8 | 4.567,0 | 2.427,4 | 2.915,7 |
| Lợi nhuận mất (triệu đ) | 3.693,3 | 4.444,0 | 2.902,2 | 2.912,4 |
| **Chi phí liên quan (triệu đ)** | 6.460,1 | 9.011,0 | 5.329,6 | 5.828,1 |

*Dữ liệu mô phỏng.*

- **So với dự báo mốc dùng cùng công thức:** Fill Rate tăng 4,1 điểm, số ngày-mã thiếu giảm 20%, tồn kho giảm 39,5%, **chi phí liên quan giảm 35,3%**.
- **So với hiện trạng** (đối thủ biết trước nhu cầu kỳ vọng): Fill Rate tăng 2,3 điểm, số ngày-mã thiếu giảm 53%, tồn kho thấp hơn 0,7%, chi phí liên quan giảm 9,8%; đổi lại số lần nhập hàng tăng 67%.
- **Ghi nhận trung thực:** trên test, chính sách AI **không** hiệu chỉnh còn rẻ hơn (5,33 tỷ so với 5,83 tỷ) nhưng Fill Rate thấp hơn (95,33%). Trên validation2, AI + hiệu chỉnh rẻ hơn, nên theo luật vẫn giữ AI + hiệu chỉnh.

**Theo nhóm hàng (mức phục vụ 95%, @bang:ket-qua-theo-nhom-hang):**

Table: Kết quả theo nhóm hàng, mức phục vụ 95%, bộ mô phỏng {#bang:ket-qua-theo-nhom-hang}

| Nhóm | Chính sách | Fill Rate | Tồn TB (triệu đ) | Lợi nhuận mất (triệu đ) |
|--|--------|-----:|-----:|-----:|
| X | AI + hiệu chỉnh | 95,6% | 3.663,3 | 2.381,8 |
| X | Dự báo mốc | 95,6% | 4.151,9 | 2.509,9 |
| X | Hiện trạng | 93,8% | 5.180,2 | 2.749,6 |
| Z | AI + hiệu chỉnh | 96,1% | 7.730,3 | 390,3 |
| Z | Dự báo mốc | 79,8% | 14.838,2 | 1.801,4 |
| Z | Hiện trạng | 91,9% | 6.340,5 | 805,0 |

Ở hàng ổn định (X), chính sách AI đáp ứng cao hơn hiện trạng mà tồn kho thấp hơn 29%. Ở hàng mùa vụ (Z), khác biệt lớn nhất là so với dự báo mốc: trung bình trượt không biết sắp tới mùa nên vừa thiếu hàng trong mùa (Fill Rate 79,8%) vừa giữ tồn gấp đôi.

**Mức phục vụ:** chi phí liên quan của AI + hiệu chỉnh ở 90%, 95%, 99% lần lượt là 5,99; 5,83; 5,38 tỷ đồng. Lợi nhuận mất lớn so với chi phí lưu kho nên mức phục vụ cao hơn có lợi hơn trong dữ liệu này. Mức 95% đã chốt trước nên không đổi; muốn đổi phải chọn lại trên validation2.

### 4.7.4. Kết quả trên bộ M5 {#muc:o4-7-4}
@bang:tap-kiem-tra-muc-phuc là kết quả của cùng bốn chính sách trên bộ kho dựng từ số bán M5.

Table: Tập kiểm tra, mức phục vụ 95%, bộ kho dựng từ M5 {#bang:tap-kiem-tra-muc-phuc}
| Chính sách | Fill Rate | Ngày-mã thiếu | Tồn TB (triệu đ) | Số lần nhập | Chi phí liên quan (triệu đ) |
|---|---:|---:|---:|---:|---:|
| AI + hiệu chỉnh | 99,71% | 126 | 1.623,3 | 1.500 | 594,9 |
| AI | 99,64% | 127 | 1.584,4 | 1.511 | 597,2 |
| Dự báo mốc | 99,67% | 112 | 1.658,6 | 1.483 | 605,1 |
| Quy tắc kinh nghiệm | 99,38% | 303 | 1.195,0 | 5.830 | 1.245,0 |

*Lead time, chi phí, tồn kho là giả định.*

**Trên số bán thật, lợi ích của dự báo AI đối với tồn kho gần như biến mất:** so với dự báo mốc, chi phí liên quan chỉ giảm 1,7%, tồn kho giảm 2,1%, Fill Rate tăng 0,04 điểm, và số ngày-mã thiếu còn cao hơn (126 so với 112). Hai bộ không so trực tiếp được với nhau về "hiện trạng" vì đối thủ khác nhau, nhưng so sánh AI với dự báo mốc (cùng công thức) thì so được: **35,3% trên bộ mô phỏng so với 1,7% trên M5**.

### 4.7.5. Vì sao lợi ích khác nhau giữa hai bộ {#muc:o4-7-5}
Giả thuyết đầu tiên là chi phí đặt hàng giả định (165.000 đ/lần) làm lượng đặt lớn (khoảng 35 ngày bán), che gần hết sai số dự báo. Giả thuyết này được kiểm tra bằng thử độ nhạy theo chi phí đặt (luật ghi trước: "lợi ích AI phụ thuộc chi phí đặt" nếu lợi ích ở S × 0,1 cao hơn ở S × 1 ít nhất 5 điểm). Với mỗi mức chi phí đặt, @bang:do-nhay-cua-loi-ich ghi lượng đặt mỗi đơn tính bằng số ngày bán và lợi ích của AI, tức mức giảm chi phí liên quan so với dự báo mốc, cho cả hai bộ:

Table: Độ nhạy của lợi ích AI theo chi phí đặt hàng {#bang:do-nhay-cua-loi-ich}

| Chi phí đặt so với gốc | M5: lượng đặt (ngày bán) | M5: lợi ích AI | Mô phỏng: lượng đặt (ngày bán) | Mô phỏng: lợi ích AI |
|---:|---:|---:|---:|---:|
| × 0,1 | 11,6 | +6,4% | 4,8 | +37,1% |
| × 0,5 | 26,0 | +2,6% | 10,8 | +36,5% |
| × 1 (gốc) | 36,7 | +1,7% | 15,3 | +35,3% |
| × 2 | 51,9 | +0,1% | 21,6 | +34,9% |

*Lợi ích AI = mức giảm chi phí liên quan của AI + hiệu chỉnh so với dự báo mốc.*

Theo luật, ở **cả hai bộ** lợi ích "không phụ thuộc rõ" vào chi phí đặt (M5 tăng 4,7 điểm, mô phỏng 1,8 điểm), nên giả thuyết ban đầu **sai** và đã được đính chính.

**Lời giải thích có số liệu:** trên bộ mô phỏng, **nhóm Z (40 mã mùa vụ) đóng góp 91,6% mức giảm tồn kho và 92,1% mức giảm lợi nhuận mất** của AI + hiệu chỉnh so với dự báo mốc; dự báo mốc ở nhóm này chỉ đạt Fill Rate 79,8%. Bộ M5 chỉ có 1 mã nhóm Z, và dự báo mốc đã đạt 99,7% ở nhóm X. Nói cách khác, **trí tuệ nhân tạo có giá trị chủ yếu ở hàng mùa vụ, hàng theo sự kiện**; với hàng bán đều, trung bình trượt cộng tồn kho an toàn đã đủ.

Kết luận này phù hợp với kết quả dự báo: lợi thế của mô hình đến từ thông tin lịch lễ và mùa vụ (mục @muc:o4-5-2), mà hàng bán quanh năm thì không có thông tin đó để khai thác.

### 4.7.6. Thử độ nhạy (bộ mô phỏng) {#muc:o4-7-6}
Mỗi kịch bản chỉ đổi một yếu tố, chạy lại nguyên hàm mô phỏng, chính sách AI + hiệu chỉnh, mức phục vụ 95% (@bang:thu-do-nhay-hang-ve):

Table: Thử độ nhạy: hàng về trễ và chi phí tăng {#bang:thu-do-nhay-hang-ve}

| Kịch bản | Fill Rate | Chi phí liên quan (triệu đ) | Đổi chi phí |
|-----------|---:|----:|---:|
| Gốc | 95,82% | 5.828,1 | |
| Tắc cảng +3 ngày (trung bình 13 đợt) | 95,33% | 6.168,8 | +5,8% |
| Tắc cảng +7 ngày (trung bình 13 đợt) | 94,30% | 6.859,2 | +17,7% |
| Lead time +2 ngày, **không** cập nhật công thức | 90,76% | 9.250,4 | +58,7% |
| Lead time +2 ngày, **có** cập nhật | 95,39% | 6.044,2 | +3,7% |
| Chi phí lưu kho +15% | 95,91% | 6.076,2 | +4,3% |

*Mức tác động của các kịch bản là giả định.*

- **Tắc cảng tạm thời** chỉ làm Fill Rate giảm 0,5–1,5 điểm; chính sách dùng dự báo AI có chi phí thấp nhất ở cả 39 lần thử (13 đợt × 3 mức trễ). Đợt nguy hiểm nhất là ngay trước Tết, đúng lúc tồn kho đang được đẩy lên cho cao điểm.
- **Lead time dài ra lâu dài mà không cập nhật tham số** nguy hiểm hơn nhiều: Fill Rate giảm 5,1 điểm, chi phí tăng 59%. Cập nhật lead time vào công thức thì gần như hồi phục. **Công thức chỉ tốt khi tham số được cập nhật**; kho cần theo dõi lead time thực tế của từng nhà cung cấp.

## 4.8. Các nghiệp vụ kho bổ sung {#muc:o4-8}
Ngoài quyết định đặt hàng chính, một số nghiệp vụ được phân tích riêng, mỗi phần có luật ghi trước và báo cả kết quả bất lợi. Phần lớn chạy trên bộ mô phỏng vì M5 không có dữ liệu tương ứng (tên hàng, hạn sử dụng, thể tích). @bang:cac-nghiep-vu-kho-bo tóm tắt các nghiệp vụ này.

Table: Các nghiệp vụ kho bổ sung {#bang:cac-nghiep-vu-kho-bo}

| Nghiệp vụ | Cách làm | Kết quả chính |
|---|---|---|
| Chỉ số kho | Vòng quay, số ngày tồn, tồn dư (phần vượt nhu cầu 28 ngày kế tiếp) | Mô phỏng: AI + hiệu chỉnh vòng quay 24,2 lần/năm, 15,1 ngày tồn (dự báo mốc 14,2 lần, 25,7 ngày); M5: số ngày tồn chỉ giảm 2,3% so với dự báo mốc |
| Gom đơn theo nhà cung cấp | Gom các mã cùng nhà cung cấp cùng ngày vào một phiếu; đặt kèm mã sắp tới điểm đặt (k ngày) | Mô phỏng: gom cùng ngày −1,1% chi phí; đặt kèm k = 1 (chọn trên validation2) −4,7%, tồn +2,5%. M5: gom cùng ngày −5,8%; đặt kèm k = 3 thêm −4,0%, tồn +8,3%. Phụ thuộc giả định tỉ lệ chi phí chung của phiếu |
| Chấm điểm nhà cung cấp | 60% đúng hạn + 40% độ ổn định; cảnh báo khi 8 đơn gần nhất trễ trung bình ≥ 2 ngày | Test: 3.285 đơn, đúng hạn 77,6%. Cảnh báo bắt được đợt giao chậm nhưng **chậm 18–21 ngày**, dài hơn chính đợt đó: dùng để nhận ra nhà cung cấp đang xấu đi, không để phản ứng sớm |
| Hàng chỉ bán dịp lễ | Newsvendor (mục @muc:o2-1-6) so với quy tắc hiện tại | Validation2 chọn "newsvendor, đặt một lần" trong môi trường có hạn sử dụng; chi tiết `reports/newsvendor_mua_vu.md` |
| Hạn sử dụng, sức chứa | Hàng quá hạn bị loại; trần lượng đặt theo hạn; đỉnh thể tích kho | Giá trị hàng loại tập trung ở vài mã thời vụ (bánh trung thu, mứt Tết); chi tiết `reports/rang_buoc_kho.md`. Hạn dùng, thể tích là giả định |
| Đối chiếu giả định với Dominick's | Đo hệ số tăng bán khi khuyến mãi, biên lãi gộp, tài trợ của nhà sản xuất trên dữ liệu thật của một chuỗi siêu thị Mỹ | Biên lãi dùng làm giá vốn cho bộ M5 (mục @muc:o3-3-4); giả định của phần trữ hàng cho phiên livestream được chạy lại với số đo thật, báo cả trước và sau đối chiếu (`reports/dominicks.md`, `reports/tru_hang_live_sau_doi_chieu.md`) |

Theo cột "Kết quả chính": chỉ số kho và gom đơn có lợi rõ trên bộ mô phỏng nhưng nhỏ trên M5; chấm điểm nhà cung cấp chỉ dùng để theo dõi; các dòng còn lại xử lý ràng buộc riêng của kho. Mỗi dòng ghi rõ con số nào là giả định.

### 4.8.1. Cảnh báo dự báo bắt đầu lệch: một kết quả âm tính {#muc:o4-8-1}
Mục tiêu: báo sớm cho người lập kế hoạch khi một mã đang bị dự báo lệch kéo dài, bằng tín hiệu theo dõi (mục @muc:o2-3-4). Luật ghi trước yêu cầu cảnh báo phải (a) cùng chiều với lệch thật ở phần lớn trường hợp, (b) những mã bị cảnh báo phải lệch nhiều hơn rõ rệt so với mã không bị cảnh báo, (c) tỉ lệ cảnh báo không quá cao. Hai vòng được thử (theo ngày, rồi theo tuần kèm đo riêng thay đổi đột ngột).

Kết quả: **không ngưỡng nào đạt luật ở cả hai bộ**. Ở ngưỡng 4, trên M5, 72,8% cảnh báo cùng chiều với lệch thật, nhưng mã bị cảnh báo chỉ lệch gấp 1,32 lần mã không bị cảnh báo; trên bộ mô phỏng chỉ 50,2% cùng chiều. Phần đo thay đổi đột ngột phát hiện được 32,1% số lần nhưng báo nhầm gấp 6,4 lần. Theo luật, tính năng này **không đưa vào hệ thống**; kết quả được giữ lại vì cho biết với dự báo cập nhật mỗi tuần, phần lệch còn lại phần lớn là nhiễu ngắn hạn, khó báo trước.

## Những khó khăn, cách làm chưa thành công và bài học {#muc:kho-khan}

Phần này ghi lại những chỗ đề tài đã làm sai, đã thử mà không thành công và các khó khăn gặp phải; mọi lần thử đều có luật ghi trước và lưu trong nhật ký thực hiện.

### Khó khăn về dữ liệu

- **Không có dữ liệu của đơn vị thực tập.** Kế hoạch ban đầu là dùng tệp xuất – nhập – tồn thật của một kho (hạn chót nhận dữ liệu 08/11/2026). Không có dữ liệu, ngày 05/11/2026 đề tài quyết định dùng hai bộ với vai trò khác nhau: số bán thật M5 để kiểm chứng dự báo, dữ liệu mô phỏng cho các nghiệp vụ kho mà M5 không có; kho dựng từ M5 phải giả định lead time, chi phí, tồn ban đầu và được đối chiếu với số bán thật của Dominick's. Quyết định này cần giảng viên hướng dẫn xác nhận.
- **Dữ liệu mô phỏng "biết đề"** và **nhu cầu bị che** ở ngày hết hàng (3,05% số dòng theo đáp án của bộ mô phỏng, tài liệu mô tả ban đầu ghi khoảng 1,8%): đã nêu ở mục @muc:o4-6 và Chương 2.
- **Số liệu M5 không có tồn kho, giá vốn, nhà cung cấp.** Mỗi phòng ban được coi là một nhà cung cấp, biên lãi lấy từ Dominick's; kết quả tồn kho trên M5 chỉ có giá trị so sánh tương đối giữa các chính sách.

### Các cách làm sai hoặc không thành công

Những cách làm chưa thành công trong quá trình chọn mô hình và chính sách đã trình bày cùng kết quả ở các mục trước: tập kiểm định "êm" ở vòng 1 (mục @muc:o4-5-3), tác động khuyến mãi bị nhiễu chéo (mục @muc:o4-2), EOQ cho hàng chỉ bán dịp lễ (mục @muc:o4-7-2), dò tham số, tự hiệu chỉnh lệch và cảnh báo bão (mục @muc:o4-5-4, @muc:o4-5-5), học sâu (mục @muc:o4-5-6), giả thuyết chi phí đặt (mục @muc:o4-7-5) và cảnh báo dự báo lệch (mục @muc:o4-8-1). @bang:cach-lam-sai ghi thêm các trường hợp chưa nêu ở đâu khác.

Table: Các cách làm chưa thành công khác và cách xử lý {#bang:cach-lam-sai}

| Cách làm | Điều xảy ra | Nguyên nhân | Cách xử lý / bài học |
|---|---|---|---|
| Dự báo chính xác hơn để giảm chi phí (v3 so với v2) | Fill Rate tăng nhưng tồn kho +6,8%, chi phí liên quan +2,0% | Bớt dự báo thiếu ở nhóm Z, nhưng EOQ đặt quá tay với hàng chỉ bán dịp lễ | Đánh giá dự báo qua quyết định tồn kho, không chỉ qua sai số |
| Đo hệ số khuyến mãi một lần rồi dùng mãi | Trên số thật Dominick's, phép kiểm chỉ đạt ở 4/27 ngành | Nhu cầu giai đoạn sau khác giai đoạn trước; trên mô phỏng đạt vì cùng một quy luật sinh dữ liệu | Hệ số phải đo lại định kỳ |
| Bảng lãi phiên livestream theo mức giảm giá | Lãi tụt mạnh khi giảm sâu | Giữ nguyên nhu cầu khi đổi mức giảm, bỏ quên độ co giãn theo giá | Đính chính: tính cả độ co giãn thì lãi phẳng hơn nhiều |
| Cộng khoảng dự báo của từng mã thành khoảng của tổng | Khoảng của tổng rộng quá mức | Các khoảng không cộng được như vậy | Bỏ cột này; khoảng chỉ báo cho từng mã |

Bốn trường hợp có chung một kiểu lỗi: dùng một giả định trông hợp lý mà không kiểm lại trong điều kiện thật; cách sửa chung là đo lại trên dữ liệu và đánh giá qua kết quả tồn kho cuối cùng.

### Khó khăn về kỹ thuật

- **Máy tính cấu hình hạn chế** (7,6 GB bộ nhớ): tối đa 4 tiến trình song song; ARIMA chỉ chạy cho 28 mã nhóm A; Prophet cho 121 mã mất nhiều giờ; TiDE, N-HiTS, TFT trên M5 tràn bộ nhớ card đồ họa, phải đặt trần 75% và chia lô.
- **Lỗi giao diện chỉ thấy khi bấm thật** (Streamlit báo "Unrecognized data set" khi chuyển màn): nên mọi màn được thử bằng thao tác chuột thật trên trình duyệt.
- **Ghi cứng theo một bộ dữ liệu:** khi chạy trên M5, một số chỗ ghi cứng ngày, số mã của bộ mô phỏng làm kết quả sai; đã gỡ và thêm bước kiểm tra đầu vào.

### Bài học rút ra

- Tập kiểm định phải có cùng đặc điểm với giai đoạn sẽ áp dụng; ghi luật chọn trước và chỉ dùng tập kiểm tra một lần.
- Cải thiện lớn nhất đến từ cách dùng dữ liệu đúng nghiệp vụ (dự báo theo tầm, so theo âm lịch, cập nhật mỗi tuần, quy tắc riêng cho hàng mùa vụ), không từ mô hình phức tạp hơn.
- Đánh giá dự báo qua quyết định tồn kho, và kiểm chứng kết quả mô phỏng trên số thật; kết quả âm tính cũng là kết quả.

## Tiểu kết chương

Chương này đã xây dựng và đánh giá toàn bộ chuỗi từ dữ liệu đến quyết định đặt hàng, mọi lựa chọn đều theo luật ghi trước trên tập kiểm định. Về dự báo, mô hình kết hợp `ket_hop_v4` (LightGBM theo tầm ghép Prophet theo nhóm XYZ, cập nhật mỗi tuần) đạt WMAPE 0,356 trên tập kiểm tra của bộ mô phỏng, giảm 39% so với trung bình trượt; trên số bán thật M5, mức giảm chỉ còn 13,8%. Về tồn kho, chính sách AI + hiệu chỉnh đạt Fill Rate 95,82% và giảm chi phí liên quan 35,3% so với dự báo mốc trên bộ mô phỏng, nhưng chỉ 1,7% trên kho dựng từ M5, vì khoảng 92% lợi ích nằm ở nhóm hàng mùa vụ Z. Các hướng không đạt luật (học sâu, cảnh báo dự báo lệch, giả thuyết chi phí đặt) đều được báo đủ. Chương 5 trình bày cách đưa các kết quả này vào hệ thống hỗ trợ quyết định và đánh giá theo các tiêu chí đặt ra.

Ba kết quả của chương này được dùng trực tiếp ở Chương 5. Thứ nhất, mô hình được chọn và tham số tồn kho của từng mã đã lưu trong cơ sở dữ liệu, nên dashboard đọc lại trực tiếp. Thứ hai, quy tắc lượng đặt lai (EOQ cho nhóm X, Y; đặt đến mức cho nhóm Z) là quy tắc màn Hôm nay dùng để đề xuất đơn. Thứ ba, các giới hạn đã nêu, bộ mô phỏng có lợi thế cho mô hình và kho dựng từ M5 có tồn kho, chi phí giả định, là cơ sở để đánh giá hệ thống một cách thận trọng. Phần đánh giá ở Chương 5 đối chiếu từng chỉ tiêu đặt ra ở phần Mở đầu với các con số của chương này để kết luận mức đạt của từng chỉ tiêu.
