# Bieu do ket qua (Chuong 4)

Dữ liệu mô phỏng, không phải số liệu kho thật. Hinh luu o `reports/ket_qua/`.

- `k01_xep_hang_mo_hinh.png`: AI được chọn (cập nhật mỗi tuần) sai 35,6% (cùng mô hình cập nhật mỗi 28 ngày: 36,8%); mốc TB trượt 28 ngày cập nhật mỗi tuần 58,4% (mỗi 28 ngày: 64,0%); Seasonal Naive 77,3%. Hai mô hình cập nhật mỗi tuần chấm trên bản mới nhất cho mỗi ngày (cách dùng thật); các mô hình khác chấm trên mốc 28 ngày × 28 ngày.
- `k02_du_bao_vs_thuc_te_tet.png`: Mốc 20/01/2026 (trước Tết): đỉnh thực tế 22.559, đỉnh dự báo AI 16.410, đỉnh mốc 8.096; Mốc 01/09/2026 (trước Trung thu): đỉnh thực tế 14.576, đỉnh dự báo AI 13.888, đỉnh mốc 7.697. Ngày thiếu dữ liệu tin được (kho đóng cửa) để trống.
- `k03_sai_so_theo_nhom.png`: Lợi ích lớn nhất của AI ở nhóm mùa vụ Z (TB trượt 112% → AI 48%); nhóm ổn định X chênh ít hơn (39% → 31%).
- `k04_ton_kho_theo_thoi_gian.png`: Tồn kho theo thời gian của 4 chính sách; các đỉnh trước Tết là hàng chuẩn bị cho mùa cao điểm.
- `k05_truoc_sau.png`: Chi phí liên quan = đặt hàng + lưu kho + lợi nhuận mất do thiếu hàng. Cùng công thức, AI giảm 35% so với dự báo mốc.
- `k06_rang_cua_sku001.png`: Mỗi khi tồn + hàng đang về chạm ROP thì đặt hàng; ROP tăng trước Tết theo dự báo. Minh họa thực tế cho lý thuyết EOQ/ROP ở Chương 2.
- `k07_do_nhay_lead_time.png`: Tắc cảng tạm thời làm Fill Rate giảm 0,5–1,5 điểm; chính sách dùng dự báo AI rẻ nhất ở 39/39 lần thử; lead time dài ra lâu dài không cập nhật công thức thì giảm 5,1 điểm, có cập nhật thì giảm 0,4 điểm.
- `k08_chi_so_day_du_mp.png`: WMAPE, MAE, RMSE, MASE, Bias của mọi mô hình trên tập kiểm tra, bộ mô phỏng; vạch MASE = 1 là ngang lặp tuần.
- `k08_chi_so_day_du_m5.png`: WMAPE, MAE, RMSE, MASE, Bias của mọi mô hình trên tập kiểm tra, số bán thật M5.
- `k09_sai_so_theo_tam.png`: Bộ mô phỏng: AI tuần 1 35,0%, tuần 4 36,7%; mốc tuần 1 60,7%, tuần 4 73,1%; Số bán thật M5: AI tuần 1 31,0%, tuần 4 34,3%; mốc tuần 1 36,0%, tuần 4 38,4%.
- `k10_ton_kho_tu_du_bao.png`: Tồn kho dự kiến = tồn ngày mốc + hàng nhập theo lịch − dự báo nhu cầu cộng dồn (không âm). Bộ mô phỏng: WMAPE tồn kho AI 9,3% (tuần 1 3,8%, tuần 4 14,1%), mốc 20,4% (tuần 1 7,2%, tuần 4 32,7%); Bộ mô phỏng, 13 mốc chung với lặp lại tuần trước: AI 10,1%, TB trượt 20,1%, lặp lại tuần trước 20,5%; Số bán thật M5 (tồn kho mô phỏng): WMAPE tồn kho AI 18,1% (tuần 1 6,3%, tuần 4 31,3%), mốc 18,8% (tuần 1 7,4%, tuần 4 31,0%).
- `k11_do_tin_cay_khoang.png`: Bản mới nhất mỗi ngày: khoảng 80% chứa 80,9% ngày thực tế, khoảng 95% chứa 96,0%; Nhóm X: 80,0% / 95,0%; Nhóm Y: 79,8% / 95,0%; Nhóm Z: 82,8% / 98,0%; Tuần 1: 81,1% / 96,1%; Tuần 2: 81,4% / 96,2%; Tuần 3: 81,3% / 96,3%; Tuần 4: 81,0% / 96,2%.
