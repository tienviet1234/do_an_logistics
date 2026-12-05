# PHỤ LỤC 3. HƯỚNG DẪN CÀI ĐẶT VÀ CHẠY LẠI HỆ THỐNG {-}

## Cài đặt

1. Cài Python 3.12 và các thư viện trong `requirements.txt` (`pip install -r requirements.txt`). Các mô hình TiDE, N-HiTS, TFT dùng một môi trường riêng `.venv_nf` có thư viện NeuralForecast và PyTorch hỗ trợ card đồ họa.
2. Dữ liệu đầu vào đặt trong `data/` (bộ mô phỏng) và `data/m5` (bộ M5 tải từ nguồn công khai của cuộc thi M5).

## Chạy từng khâu

Table: Lệnh chạy từng khâu của hệ thống {#bang:pl-lenh}

| Khâu | Lệnh |
|---|---|
| Làm sạch | `python src/lam_sach.py` |
| Đặc trưng | `python src/dac_trung.py` |
| Mô hình (ví dụ LightGBM) | `python src/mo_hinh_lightgbm.py` |
| Hồi quy tuyến tính (chọn trên validation2, rồi test một lần) | `python src/mo_hinh_hoi_quy.py --buoc chon`, sau đó `--buoc test` |
| Đối chiếu bộ M5 với mô tả chính thức | `python src/kiem_m5_chinh_thuc.py` |
| Biểu đồ kết quả Chương 4 | `python src/bieu_do_ket_qua.py` |
| Nạp cơ sở dữ liệu | `python src/nap_database.py` |
| Dự báo 28 ngày tới | `python src/du_bao_tuong_lai.py` |
| Tồn kho, mô phỏng | `python src/ton_kho.py` |
| Dashboard | `streamlit run app/dashboard.py` |
| Dữ liệu Power BI | `python src/xuat_power_bi.py` |

## Chạy lại toàn bộ từ đầu

```
python src/chay_lai_toan_bo.py --tao <thư mục mới>
python src/chay_lai_toan_bo.py --chay <thư mục mới>
python src/so_sanh_chay_lai.py <thư mục mới>
```

Lệnh thứ nhất tạo bản sạch (mã nguồn đã lưu và dữ liệu đầu vào, không có kết quả cũ); lệnh thứ hai chạy tuần tự 114 bước, dừng ở bước lỗi và chạy tiếp từ đó nếu gọi lại; lệnh thứ ba so từng tệp kết quả với bản hiện có.

## Dựng lại đồ án và sơ đồ

Sơ đồ: `python src/ve_so_do.py`. Đồ án Word: sửa `do_an/*.md` và `do_an/thong_tin.json`, rồi chạy `python src/bao_cao_word/tao_do_an.py` (mục lục, số chương, bảng, hình tự cập nhật).
