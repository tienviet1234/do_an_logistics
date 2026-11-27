# Dự báo 28 ngày tương lai

Ngày lập: **2026-09-30** (ngày cuối của dữ liệu). Mô hình **ket_hop_v4**. Các ngày dưới đây **chưa xảy ra**, chưa có số thật để so.

- Lịch biết trước mở rộng theo quy tắc của lịch hiện có (`src/tuong_lai.py`). Sự kiện không tự suy ra (không biết trước hoặc không lặp theo ngày cố định): dich_cum, nang_nong, ret_dam, sot_xuat_huyet, the_thao, tin_don_gia.
- Khuyến mãi có lịch gửi trước trong 28 ngày: 0 dòng mã-ngày (chưa có lịch khuyến mãi: coi như không khuyến mãi).
- Ngày kho nghỉ: không.

Khoảng 80% / 95% có cho **từng mã** (cột thap_80, cao_80...). Không cộng các khoảng của từng mã thành khoảng của tổng: tổng các khoảng rộng hơn khoảng thật của tổng.

| Ngày | Thứ | Tổng dự báo toàn kho |
|---|---|---:|
| 2026-10-01 | Thứ Năm | 5.615 |
| 2026-10-02 | Thứ Sáu | 6.039 |
| 2026-10-03 | Thứ Bảy | 6.155 |
| 2026-10-04 | Chủ nhật | 2.743 |
| 2026-10-05 | Thứ Hai | 5.409 |
| 2026-10-06 | Thứ Ba | 5.528 |
| 2026-10-07 | Thứ Tư | 5.490 |
| 2026-10-08 | Thứ Năm | 5.763 |
| 2026-10-09 | Thứ Sáu | 6.247 |
| 2026-10-10 | Thứ Bảy | 6.405 |
| 2026-10-11 | Chủ nhật | 2.926 |
| 2026-10-12 | Thứ Hai | 5.474 |
| 2026-10-13 | Thứ Ba | 5.687 |
| 2026-10-14 | Thứ Tư | 5.734 |
| 2026-10-15 | Thứ Năm | 6.116 |
| 2026-10-16 | Thứ Sáu | 6.430 |
| 2026-10-17 | Thứ Bảy | 6.175 |
| 2026-10-18 | Chủ nhật | 2.903 |
| 2026-10-19 | Thứ Hai | 5.498 |
| 2026-10-20 | Thứ Ba | 5.695 |
| 2026-10-21 | Thứ Tư | 5.926 |
| 2026-10-22 | Thứ Năm | 6.252 |
| 2026-10-23 | Thứ Sáu | 6.933 |
| 2026-10-24 | Thứ Bảy | 7.291 |
| 2026-10-25 | Chủ nhật | 3.881 |
| 2026-10-26 | Thứ Hai | 6.688 |
| 2026-10-27 | Thứ Ba | 7.397 |
| 2026-10-28 | Thứ Tư | 7.746 |

## Kiểm tra độ hợp lý (tính tự động từ dữ liệu)

| So sánh, trung bình mỗi ngày | Số bán / dự báo |
|---|---:|
| Cùng kỳ 1 năm trước (2025-10-02 … 2025-10-29) | 7.542 |
| Cùng kỳ 1 năm trước, bỏ dòng có khuyến mãi | 6.490 |
| Cùng kỳ 2 năm trước (2024-10-03 … 2024-10-30) | 6.142 |
| Cùng kỳ 2 năm trước, bỏ dòng có khuyến mãi | 5.567 |
| 28 ngày gần nhất trước ngày lập | 9.472 |
| **Dự báo 28 ngày tới** | **5.719** |

Dự báo coi như không có khuyến mãi nếu chưa có lịch gửi trước; sự kiện theo âm lịch (Tết, Trung thu) rơi vào ngày khác nhau mỗi năm nên cùng kỳ năm trước có thể có hoặc không có sự kiện.
