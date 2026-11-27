# Bằng chứng chạy lại toàn bộ từ đầu (10–12/11/2026)

Lệnh: `python src/chay_lai_toan_bo.py --tao <thư mục>` rồi `--chay <thư mục>`; so sánh: `python src/so_sanh_chay_lai.py <thư mục>`.
Bản sạch = các tệp đang commit + dữ liệu đầu vào, **không có kết quả cũ**: mọi bảng, báo cáo, dự báo đều phải tạo lại.

| Tệp | Nội dung |
|---|---|
| `nhat_ky_chay_lai.log` | Nhật ký 114 bước, dòng cuối: `XONG 114 / 114 buoc, tong 11.0 gio` |
| `nhat_ky_chay_lai_kho_m5.log` | Chạy lại 16 bước kho M5 + tổng hợp sau khi sửa thứ tự (NF phải chạy trước kho M5) |
| `doi_chieu.json` | Kết quả so từng tệp: 226 giống hệt, 8 khác |

## 8 tệp khác: không lệch con số nào

| Tệp | Vì sao khác |
|---|---|
| `reports/bang_so_sanh_test.csv/.md` | Bản cũ tạo trước khi có TiDE/N-HiTS/TFT nên thiếu 4 dòng; 22 dòng chung giống hệt. **Đã tạo lại trong repo**, trùng từng byte với bản chạy lại |
| `reports/du_bao_tuong_lai.md` | Bản cũ tạo bằng code cũ (có cột "khoảng 80% của tổng" bị cộng sai, code mới đã bỏ); số dự báo 28 ngày giống hệt |
| `reports/mo_hinh_nf.md`, `mo_hinh_nf_trang_thai.json` | Code mới ghi thêm "Batch 32"; số giống hệt |
| `reports/nang_cap_du_bao_v4.md`, `..._trang_thai.json` | Lần chạy gốc chạy bước B2 hai lần nên nhật ký có thêm một dòng; số giống hệt |
| `reports/so_lieu_do_an.md` | Chỉ do chép lại nội dung hai tệp `du_bao_tuong_lai.md`, `mo_hinh_nf.md` ở trên |

Ba lỗi thứ tự trong script chạy lại đã sửa (chi tiết: `docs/10`, dòng 12/11): nạp CSDL tạm với mô hình chọn lúc đó (`ket_hop_v3`) trước vòng 4 B3;
TiDE/N-HiTS/TFT chạy trước kho M5; sổ số liệu chạy trước sơ đồ báo cáo.
