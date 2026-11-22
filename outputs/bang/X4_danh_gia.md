# X4. Đánh giá mô hình trên S2 (AUC, hiệu chuẩn)

Mô hình khớp trên S1 (lịch chính), áp lên S2 từng lịch với biến tính trên lịch đó. sai_lech_hieu_chuan_tb: trung bình |xác suất dự báo − tỷ lệ thực tế| trên 10 nhóm thập phân vị.

| loai_ngay | vai_tro | n_S2 | bo_vi_thieu_gian_cach | AUC_S2 | sai_lech_hieu_chuan_tb |
|---|---|---|---|---|---|
| T2 | khám phá | 1042 | 0 | 0.625 | 0.026 |
| T4 | chính (giao thức) | 1041 | 0 | 0.625 | 0.025 |
| T6 | khám phá | 1041 | 0 | 0.625 | 0.025 |
| T7 | khám phá | 1032 | 6 | 0.63 | 0.029 |
| CN | khám phá | 1029 | 4 | 0.629 | 0.03 |
