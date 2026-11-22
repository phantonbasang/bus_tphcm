# Bảng 7.3. Kiểm định tầng 1: K1, K2, K4

S2, lịch T4, định nghĩa chốt B1_noi25_san15_h50_c1. Mẫu số chung: 1041 truy vấn có F, A, B. Kết luận theo khoảng tin cậy đồng thời 98,33% một phía (cột can_9833); p sau Holm báo kèm. K2 quy đổi: trung vị 229 m ≈ 2.9 phút đi bộ; cận dưới 210 m ≈ 2.6 phút; δ = 200 m ≈ 2.5 phút (v = 1,33 m/s).

| gia_thuyet | phat_bieu | n | so_dem | uoc_luong | can_9833 | loai_can | nguong | don_vi | p_goc | p_holm | dat_theo_ktc | dat_theo_holm | ghi_chu | ket_luan | hai_cach_khac_nhau |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K1 | P[A ≠ B] > 50% | 1041 | 743 | 71.4 | 68.3 | dưới | 50.0 | % | < 0,001 | < 0,001 | True | True |  | Đạt | False |
| K2 | trung vị(W_A − W_B) > δ = 200 m (cặp A ≠ B) | 743 | 418 | 229.0 | 210.0 | dưới | 200.0 | m | < 0,001 | < 0,001 | True | True | kiểm định dấu: 418/743 cặp d > 0; bỏ 0 cặp d = 0 | Đạt | False |
| K4 | P[K_B > K_A và (W_A − W_B)/(K_B − K_A) < 50 m] < 5% | 1041 | 56 | 5.4 | 7.1 | trên | 5.0 | % | 0,741 | 0,741 | False | False |  | Không đạt | False |
