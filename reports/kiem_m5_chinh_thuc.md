# Đối chiếu bộ M5 với nguồn chính thức

Nguồn chính thức: cuộc thi **M5 Forecasting – Accuracy** trên Kaggle, do Đại học Nicosia (MOFC) tổ chức: https://www.kaggle.com/competitions/m5-forecasting-accuracy. Bản dùng trong đề tài: `data/m5/`, tải từ bản sao trên Zenodo (bản ghi 12636070). Tạo bằng `python src/kiem_m5_chinh_thuc.py`.

## 1. Các tệp đang dùng

| Tệp | Kích thước (byte) | SHA-256 |
|---|---:|---|
| `calendar.csv` | 103.469 | `d12b5914ef03e66649adf5dd9e996e6602251c22b7a6af8f1f7e3aa12f8860f5` |
| `sales_train_evaluation.csv` | 121.736.518 | `4b4a47c44c38380d2a9168216fea8c9ff2f31b1ddb772f8a0995952a038b8aa0` |
| `sales_train_validation.csv` | 120.007.726 | `f368e66ed1dbecb48b2cc8fc589bf68b3deddbbb36bf5c88b4d6d0a09b9b6724` |
| `sample_submission.csv` | 5.228.786 | `eb7597afbec367475ef25dc6dbbc009b8faa47fa2107252c72a029e3cdf72343` |
| `sell_prices.csv` | 203.395.785 | `9da3ad1f8b8ccacdbdc70612191dd375ec24a4ac6625c24b75b3bc60b0bed2ef` |

## 2. So với mô tả chính thức của cuộc thi

| Hạng mục | Chính thức | Bản đang dùng | Khớp |
|---|---:|---:|---|
| Số mặt hàng | 3.049 | 3.049 | ✅ |
| Số cửa hàng | 10 | 10 | ✅ |
| Số bang | 3 | 3 | ✅ |
| Số dòng (mặt hàng × cửa hàng) | 30.490 | 30.490 | ✅ |
| Số ngày bán | 1.941 | 1.941 | ✅ |
| Số ngày của lịch | 1.969 | 1.969 | ✅ |
| Ngày đầu | 2011-01-29 | 2011-01-29 | ✅ |
| Ngày bán cuối | 2016-05-22 | 2016-05-22 | ✅ |

## 3. So từng byte với bản tải từ Kaggle

Chưa có bản tải từ Kaggle. Cách làm: đăng nhập Kaggle, vào https://www.kaggle.com/competitions/m5-forecasting-accuracy/data, chấp nhận điều lệ cuộc thi, tải `m5-forecasting-accuracy.zip`, giải nén vào `data/m5_kaggle/`, rồi chạy lại lệnh này.
