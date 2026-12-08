# Ứng dụng trí tuệ nhân tạo trong dự báo nhu cầu và tối ưu hóa quản lý tồn kho

Đồ án tốt nghiệp ngành Công nghệ thông tin, Khoa Công nghệ thông tin, Trường Đại học Kiến trúc Đà Nẵng (12/2026).
Sinh viên: Trần Viết Tiến, lớp 22CT3. Giảng viên hướng dẫn: TS. Đỗ Phúc Hảo.

Hệ thống dự báo nhu cầu **theo ngày cho từng mã hàng**. Từ dự báo đó, hệ thống lập **kế hoạch đặt hàng mỗi ngày** cho kho tổng của một chuỗi siêu thị: tồn kho an toàn (SS), điểm đặt hàng (ROP), lượng đặt (EOQ) và phiếu đặt hàng theo từng nhà cung cấp. Người lập kế hoạch dùng kết quả qua một dashboard 6 màn. Người quản lý xem báo cáo Power BI.

> **Về dữ liệu.** Đề tài không có số liệu của một kho Việt Nam cụ thể, nên hệ thống được đánh giá trên hai bộ dữ liệu, mỗi bộ 121 mã hàng:
> - **M5 (Walmart, Mỹ, 2011–2016):** số bán thật, dùng cho kết quả chính về dự báo.
> - **Bộ mô phỏng nghiệp vụ kho hàng tiêu dùng Việt Nam:** 01/10/2023 – 30/09/2026, sinh bằng Python. Bộ này có những yếu tố M5 không có: Tết âm lịch, bão lũ, hàng mùa vụ, khuyến mãi, kho nghỉ, hết hàng, lỗi nhập liệu.
>
> Mọi con số dưới đây là kết quả của quy trình trên hai bộ dữ liệu này, **không phải hiệu quả dự kiến của một kho thật**. Tồn kho, lead time, chi phí và nhà cung cấp của kho dựng từ M5 là giả định.

## Kết quả chính

| | Bộ mô phỏng | Số bán thật M5 |
|---|---|---|
| Sai số dự báo WMAPE của mô hình được chọn | 0,356 (giảm 39% so với trung bình trượt, 54% so với Seasonal Naive) | 0,307 (giảm **13,8%** so với trung bình trượt) |
| Chi phí tồn kho liên quan, so với dự báo mốc dùng cùng công thức | giảm **35,3%** | giảm **1,7%** |
| Tỷ lệ đáp ứng (Fill Rate) của chính sách AI + hiệu chỉnh | 95,82% | — |
| So với cách đặt hàng hiện trạng | số ngày-mã thiếu hàng giảm 53%, chi phí liên quan giảm 9,8%, tồn kho không tăng (−0,7%) | — |

**Kết luận:** trí tuệ nhân tạo có giá trị lớn nhất ở **hàng mùa vụ và hàng theo dịp lễ**: trên bộ mô phỏng, khoảng 92% lợi ích tồn kho nằm ở nhóm Z (hàng mùa vụ). Với hàng bán đều, phương pháp đơn giản cộng tồn kho an toàn tính đúng cho kết quả gần tương đương. Vì vậy mức giảm 35,3% trên bộ mô phỏng là con số lạc quan: dữ liệu mô phỏng được sinh từ chính các yếu tố mà mô hình biết trước.

Mô hình được chọn là `ket_hop_v4`: LightGBM theo tầm dự báo ghép với Prophet theo nhóm XYZ, cập nhật mỗi tuần. Mô hình được chọn theo luật ghi trước trên tập kiểm định, còn tập kiểm tra chỉ mở **một lần**. Trên tập kiểm tra, vài mô hình học sâu (RNN, LSTM) có WMAPE thấp hơn một chút nhưng dự báo thiếu nhiều hơn. Lựa chọn được giữ nguyên, và cả hai kết quả đều được ghi trong báo cáo.

## Hệ thống làm gì

![Quy trình dự báo](reports/so_do/do_an/26_quy_trinh_du_bao.png)

1. **Làm sạch dữ liệu** xuất – nhập – tồn theo đẳng thức kho: xuất = tồn đầu + nhập − tồn cuối. Loại 198 dòng trùng, sửa 687 dòng thiếu số hoặc nhập sai gấp 10–100 lần. Đối chiếu với đáp án: 0 dòng còn sai.
2. **Tạo đặc trưng:** lịch lễ, Tết âm lịch, khuyến mãi, bão, giá trị trễ, trung bình trượt; phân loại ABC × XYZ và kiểu nhu cầu (Syntetos–Boylan).
3. **Dự báo:** so sánh trên cùng một khung kiểm định cuốn chiếu (tầm 28 ngày). Các phương pháp gồm Naive, Seasonal Naive, trung bình trượt, ETS, ARIMA, Croston, TSB, hồi quy tuyến tính, Prophet, LightGBM, các phương án kết hợp, và học sâu (LSTM, RNN, TiDE, N-HiTS, TFT). Mỗi dự báo có khoảng 80% và 95%.
4. **Cơ sở dữ liệu:** SQLite 21 bảng (`data/kho_hang.db`), tự kiểm tra toàn vẹn khi nạp. Truy vấn mẫu nằm ở `database/truy_van_mau.sql`.
5. **Tồn kho:** tính SS, ROP, EOQ từ dự báo; mô phỏng vận hành kho 12 tháng để so sánh 4 chính sách; thử độ nhạy (tắc cảng, lead time dài thêm, chi phí tăng). Hệ thống còn gom đơn theo nhà cung cấp, chấm điểm nhà cung cấp và tính các ràng buộc hạn sử dụng, sức chứa.
6. **Trình bày:** dashboard Streamlit cho người lập kế hoạch và báo cáo Power BI 4 trang cho người quản lý.

## Dashboard (6 màn)

| Màn | Dùng để |
|---|---|
| Hôm nay | Phiếu kế hoạch đặt hàng mỗi sáng: số mã hết hàng / cần đặt / hàng đang về / đủ hàng; duyệt, sửa hoặc bỏ qua từng đơn đề xuất (lý do ghi bằng số); tải phiếu đặt hàng theo nhà cung cấp |
| Dự báo | Dự báo 28 ngày tới cho từng mã kèm khoảng tin cậy; chạy lại mô hình ngay trên màn hình |
| Mặt hàng | Tồn kho 12 tháng của một mã; "Thử nếu…" tính lại SS / ROP / EOQ theo mức phục vụ và độ trễ hàng về |
| Kịch bản & kết quả | So sánh trước – sau các chính sách, theo nhóm XYZ; chỉ số kho, gom đơn, chấm điểm nhà cung cấp, độ nhạy |
| Thử nghiệm mô hình | Tự chọn dự báo cái gì, thuật toán nào, chỉnh tham số rồi bấm Thực thi; xem chỉ số sai số và biểu đồ ngay |
| Dữ liệu & phương pháp | Phần nào là số thật, phần nào là giả định; công thức và cách đọc |

Các màn dùng chung bộ lọc (ngày, chính sách, nhóm ABC/XYZ) và có lọc chéo, đi sâu theo kiểu Power BI. Dashboard **chỉ đọc** cơ sở dữ liệu, không ghi gì.

## Công nghệ

Python 3.12 · pandas, NumPy · statsmodels, statsforecast · Prophet · LightGBM · PyTorch, NeuralForecast (học sâu, môi trường riêng `.venv_nf`) · SQLite · Streamlit · Power BI Desktop (.pbip) · matplotlib · python-docx + pandoc (tạo báo cáo Word) · pytest

## Cài đặt và chạy

```bash
pip install -r requirements.txt
```

Cơ sở dữ liệu (~190 MB), bảng đặc trưng và dữ liệu M5 **không nằm trong repo**. Trên máy mới, chạy quy trình để tạo lại các tệp này. Mở terminal tại thư mục gốc rồi chạy theo thứ tự:

```bash
python src/lam_sach.py           # 1. làm sạch dữ liệu thô -> data/clean/
python src/dac_trung.py          # 2. tạo đặc trưng -> data/features/
python src/eda.py                # 3. 8 hình khám phá dữ liệu -> reports/eda/
python src/mo_hinh_baseline.py   # 4. mô hình mốc (~45 phút)
python src/mo_hinh_prophet.py    # 5. Prophet từng mã (~25 phút)
python src/mo_hinh_lightgbm.py   # 6. LightGBM chung 121 mã (~2 phút)
python src/nap_database.py       # 7. nạp CSDL data/kho_hang.db (~2 phút)
python src/ton_kho.py            # 8. mô phỏng tồn kho 12 tháng
streamlit run app/dashboard.py   # 9. mở dashboard tại http://localhost:8501
```

<details>
<summary>Danh sách đầy đủ các bước</summary>

```bash
python src/lam_sach.py      # 1. làm sạch dữ liệu thô -> data/clean/, báo cáo -> reports/bao_cao_lam_sach.md
python src/dac_trung.py     # 2. tạo đặc trưng -> data/features/, báo cáo -> reports/bao_cao_dac_trung.md
python src/eda.py           # 3. vẽ 8 hình khám phá -> reports/eda/, nhận xét -> reports/bao_cao_eda.md
python src/danh_gia.py      # 4. khung đánh giá với Naive, Seasonal Naive -> reports/ket_qua_mo_hinh.csv
python src/mo_hinh_baseline.py   # 5. TB trượt, ETS, ARIMA (nhóm A), Croston, TSB (~45 phút)
python src/mo_hinh_prophet.py    # 6. Prophet từng SKU (~25 phút; chạy tiếp được, --lam-lai để chạy lại từ đầu)
python src/mo_hinh_lightgbm.py   # 7. LightGBM chung 121 SKU (~2 phút) + độ quan trọng đặc trưng
python src/mo_hinh_lightgbm.py --tap validation2 ; python src/mo_hinh_prophet.py --tap validation2   # 8. dự báo validation vòng 2 (~15 phút)
python src/chon_mo_hinh.py --vong 2   # 9. chọn/kết hợp mô hình -> reports/chon_mo_hinh_vong2.md
python src/nang_cap_du_bao.py --buoc goc   # 9b. vòng 3 (lần lượt --buoc goc, A, B, F, ghep, test, bao_cao) -> reports/nang_cap_du_bao.md
python src/nang_cap_du_bao_v4.py --buoc rui_ro   # 9c. vòng 4 (lần lượt rui_ro, B3_chay lgb, B3_chay prophet, B1, B2, B3, B4, bao_cao) -> reports/nang_cap_du_bao_v4.md
python src/tong_hop_ket_qua.py   # 10. bảng so sánh mọi mô hình -> reports/bang_so_sanh_test.md
python src/nap_database.py       # 11. nạp dữ liệu + kết quả vào data/kho_hang.db, tự kiểm tra toàn vẹn (~2 phút)
python src/tao_trang_luong.py    # 12. trang trình bày luồng hệ thống -> trinh_bay/luong_he_thong.html
python src/ton_kho.py            # 13. chọn quy tắc trên validation, mô phỏng tồn kho 12 tháng test -> reports/ton_kho_so_sanh.md
python src/do_nhay.py            # 13b. thử độ nhạy: tắc cảng, lead time dài thêm, chi phí tăng -> reports/do_nhay.md (~2 phút)
python src/bieu_do_ket_qua.py    # 14. biểu đồ kết quả cho Chương 4 -> reports/ket_qua/
streamlit run app/dashboard.py   # 15. dashboard (chỉ đọc CSDL), http://localhost:8501
python src/xuat_power_bi.py      # 16. xuất CSV cho Power BI -> reports/power_bi/ (hướng dẫn: docs/12_power_bi.md)
python src/xem_database.py       # chạy các truy vấn mẫu trong database/truy_van_mau.sql
```

Lệnh phụ:

```bash
python src/sinh_du_lieu.py <thu_muc_ra>        # sinh lại toàn bộ dữ liệu mô phỏng (hạt giống cố định, ra đúng bộ cũ)
python src/cap_nhat_gia.py                     # áp giá thị trường vào sku_master; chạy lại sau khi sinh lại dữ liệu, trước dac_trung
python src/cham_lai.py                         # sau khi đổi giá / nhóm ABC: chấm lại dự báo đã lưu
python src/nguon/m5.py data/m5 du_lieu_nguon/m5   # chuyển số bán M5 (tải từ Zenodo vào data/m5/) về cấu trúc của hệ thống
python src/nguon/m5_kho.py                     # dựng bộ kho đầy đủ từ M5 -> du_lieu_nguon/m5_kho/
python src/bao_cao_word/tao_do_an.py           # tạo quyển đồ án Word từ do_an/*.md
```

Dashboard trên bộ M5: chạy `DASHBOARD_M5.cmd` (cổng 8503). Lệnh này dùng cùng dashboard nhưng đọc cơ sở dữ liệu `du_lieu_nguon/m5_kho`.

</details>

### Chạy lại toàn bộ từ đầu

Toàn bộ hệ thống chạy lại được trên một bản sạch (chỉ mã nguồn và dữ liệu đầu vào), gồm cả bộ M5 và các bước học sâu (cần GPU). Lần chạy lại gần nhất cho kết quả: 226 tệp giống hệt, 8 tệp khác nhưng không lệch số.

```bash
python src/chay_lai_toan_bo.py --ds                  # danh sách 114 bước theo thứ tự
python src/chay_lai_toan_bo.py --tao <thu_muc>       # tạo bản sạch
python src/chay_lai_toan_bo.py --chay <thu_muc>      # chạy các bước chưa xong (lỗi thì dừng, chạy lại thì tiếp)
python src/so_sanh_chay_lai.py <thu_muc> [--chi_co]  # so kết quả chạy lại với kết quả hiện có (chỉ đọc)
```

### Kiểm thử

```bash
python -m pytest tests
```

## Cấu trúc thư mục

| Thư mục | Nội dung |
|---|---|
| `data/raw` | Dữ liệu thô có lỗi cài sẵn (thiếu số xuất, nhập sai gấp 10–100 lần, dòng trùng) |
| `data/reference` | Danh mục mã hàng, lịch lễ (định dạng Prophet), ngày kho nghỉ, sự kiện đột biến, lịch khuyến mãi, giá thị trường |
| `data/answer_key` | Bản sạch gốc và nhật ký lỗi; chỉ dùng để kiểm tra bước làm sạch, không đưa vào mô hình |
| `src` | Toàn bộ quy trình: làm sạch, đặc trưng, mô hình, tồn kho, CSDL, xuất Power BI, tạo báo cáo |
| `src/nguon` | Bộ chuyển đổi dữ liệu công khai (M5) về cùng cấu trúc của hệ thống |
| `app` | Dashboard Streamlit: `dashboard.py`, `chung.py` (đọc CSDL, bộ lọc chung), `trang/` (6 màn) |
| `database` | Truy vấn SQL mẫu |
| `reports` | Báo cáo từng bước, bảng so sánh mô hình, biểu đồ kết quả, sơ đồ, dự án Power BI |
| `do_an` | Nội dung quyển đồ án (Markdown) và mẫu của trường |
| `docs` | Tài liệu dự án: thuật ngữ, mô tả dữ liệu, thuật toán, lộ trình, báo cáo giai đoạn, hướng dẫn Power BI |
| `trinh_bay` | Các trang HTML trình bày luồng hệ thống và tiến độ |
| `tests` | Kiểm thử tự động |

## Tài liệu

- `do_an/`: nội dung đầy đủ của đồ án (tóm tắt, 5 chương, kết luận, phụ lục).
- `reports/so_lieu_do_an.md`: sổ số liệu, sinh tự động từ CSDL và tệp kết quả.
- `docs/06_thuat_toan_va_danh_gia.md`: thuật toán và cách đánh giá. `docs/10_bao_cao_giai_doan_2.md`: nhật ký các vòng thử nghiệm và luật chọn mô hình.
- `CLAUDE.md`: ngữ cảnh và quy tắc làm việc cho trợ lý AI dùng trong quá trình phát triển.
