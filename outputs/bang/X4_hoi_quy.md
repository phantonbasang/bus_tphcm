# X4. Hồi quy logistic: đặc điểm nào làm A khác B

Khớp trên S1, lịch T4: n = 1037 truy vấn có hành trình (bỏ 2 vì trạm đi thiếu giãn cách). Sai số chuẩn theo cụm trạm đi; KTC 95%. Pseudo R² (McFadden) = 0.039; AUC trên S1 = 0.629. Phân tích khám phá.

| ten | he_so | OR | OR_duoi_95 | OR_tren_95 | p |
|---|---|---|---|---|---|
| Cửa sổ 06:30 (so với 12:00) | 0.358 | 1.431 | 0.945 | 2.167 | 0.0907 |
| Cửa sổ 09:00 (so với 12:00) | 0.171 | 1.186 | 0.782 | 1.799 | 0.421 |
| Cửa sổ 17:00 (so với 12:00) | 0.065 | 1.067 | 0.697 | 1.632 | 0.766 |
| Cửa sổ 21:00 (so với 12:00) | -0.21 | 0.81 | 0.484 | 1.356 | 0.423 |
| log khoảng cách (km) | 0.026 | 1.026 | 0.688 | 1.531 | 0.899 |
| Số tuyến trong 500 m trạm đi (mỗi tuyến) | 0.038 | 1.039 | 1.004 | 1.075 | 0.0282 |
| Số tuyến trong 500 m trạm đến (mỗi tuyến) | 0.074 | 1.077 | 1.039 | 1.116 | 4.34e-05 |
| Giãn cách tại trạm đi (mỗi phút) | -0.006 | 0.994 | 0.987 | 1.001 | 0.091 |
| Trạm đi ở xã (so với phường) | -0.399 | 0.671 | 0.464 | 0.972 | 0.0346 |
| log T* (phút) | 0.412 | 1.51 | 0.822 | 2.772 | 0.184 |
