# Tuyến chung của các chặng xe trong F, A, B (S2, 5 lịch)

Phân tích khám phá theo giao_thuc/phu_luc_02.json; không đổi T, K, W, F, A, B. Tuyến chung: mã tuyến khác cho lên tại cùng trạm lên và xuống tại cùng trạm xuống; xét chuyến sớm nhất kịp lên (đệm 120 s). Giữ hành trình: tới trạm xuống kịp chặng xe kế (hoặc không muộn hơn chặng chính nếu là chặng xe cuối), nên T, K, W không đổi. Đi trước: rời trạm trước xe của phương án. so_ca_toi_som_hon_chang_chinh: phép kiểm nhất quán (chỉ có thể khác 0 khi quy tắc quay đầu cấm lần chuyển đó).

| loai_ngay | vai_tro | phuong_an | so_phuong_an | so_chang_xe | chang_co_tuyen_chung_pt | chang_co_tuyen_chung_giu_pt | chang_co_tc_giu_di_truoc_pt | tuyen_chung_trung_binh | phuong_an_co_chang_giu_pt | phuong_an_moi_chang_giu_pt | so_ca_toi_som_hon_chang_chinh |
|---|---|---|---|---|---|---|---|---|---|---|---|
| T2 | khám phá | F | 1042 | 2653 | 24.7 | 3.4 | 1.4 | 0.44 | 8.4 | 0.0 | 0 |
| T2 | khám phá | A | 1042 | 2346 | 19.7 | 3.2 | 1.4 | 0.33 | 7.0 | 0.0 | 0 |
| T2 | khám phá | B | 1042 | 2925 | 21.3 | 5.0 | 3.0 | 0.4 | 13.5 | 0.0 | 0 |
| T4 | chính (giao thức) | F | 1041 | 2646 | 24.4 | 3.5 | 1.5 | 0.43 | 8.6 | 0.0 | 0 |
| T4 | chính (giao thức) | A | 1041 | 2343 | 19.5 | 3.3 | 1.5 | 0.32 | 7.2 | 0.0 | 0 |
| T4 | chính (giao thức) | B | 1041 | 2919 | 21.2 | 5.1 | 2.9 | 0.4 | 13.5 | 0.0 | 0 |
| T6 | khám phá | F | 1041 | 2646 | 24.5 | 3.5 | 1.4 | 0.44 | 8.6 | 0.0 | 0 |
| T6 | khám phá | A | 1041 | 2342 | 19.6 | 3.3 | 1.5 | 0.33 | 7.3 | 0.0 | 0 |
| T6 | khám phá | B | 1041 | 2919 | 21.3 | 5.0 | 2.9 | 0.4 | 13.5 | 0.0 | 0 |
| T7 | khám phá | F | 1038 | 2637 | 24.6 | 3.5 | 1.5 | 0.44 | 8.5 | 0.0 | 0 |
| T7 | khám phá | A | 1038 | 2337 | 19.9 | 3.2 | 1.5 | 0.33 | 6.9 | 0.0 | 0 |
| T7 | khám phá | B | 1038 | 2908 | 21.2 | 5.1 | 3.0 | 0.4 | 13.6 | 0.0 | 0 |
| CN | khám phá | F | 1033 | 2620 | 24.7 | 3.5 | 1.6 | 0.44 | 8.6 | 0.0 | 0 |
| CN | khám phá | A | 1033 | 2321 | 19.9 | 3.3 | 1.5 | 0.33 | 7.1 | 0.0 | 0 |
| CN | khám phá | B | 1033 | 2890 | 21.4 | 5.2 | 3.1 | 0.4 | 13.9 | 0.0 | 0 |
