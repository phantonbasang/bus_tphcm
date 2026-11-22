# D0. Kiểm giao thức trước khi chốt

Nguồn: giao_thuc/giao_thuc_v2.json

| phep_kiem | ket_qua | dat |
|---|---|---|
| 1. Giờ xuất phát ngẫu nhiên đều trong cửa sổ ±30 phút quanh 06:30, 09:00, 12:00, 17:00, 21:00 | 06:30: 06:00:00–07:00:00; 09:00: 08:30:00–09:30:00; 12:00: 11:30:00–12:30:00; 17:00: 16:30:00–17:30:00; 21:00: 20:30:00–21:30:00 | True |
| 2. Câu định nghĩa quần thể nghiên cứu | Quần thể là mọi truy vấn có trạm đi có đón khách, trạm đến có trả khách, hai trạ… | True |
| 3. K2: trung vị W_A − W_B trên các cặp A ≠ B, ngưỡng ≥ 200 m | Trên các cặp A ≠ B: trung vị(W_A − W_B) > δ, δ = max(200 m, 2h), h là bậc đi bộ của định nghĩa chốt (h = không làm tròn thì 2h = 2 m). | True |
| 4. Phân cấp kết quả chính / phụ ghi trước / khám phá | chính ['K1', 'K2', 'K4'], phụ ['H-R1', 'U1'] | True |
| 5. Mô hình đi bộ (một đoạn ≤ 500 m theo đường phố) và T gồm chờ ở trạm đầu | Giữa hai chuyến xe, hành khách đi bộ tối đa một đoạn, dài kh… | T = giờ tới − τ, gồm thời gian chờ ở trạm đầu. | True |
| 6. Lưới 108 bộ, H-R1, mô hình nhiễu X2, biến X4 | 9 × 12 bộ; 7 biến X4 | True |
| Mẫu M0: hạt giống và cỡ mỗi tầng khớp src/mau/sinh_mau.py | 20261212, [67, 67, 66] | True |
| Mẫu S1: hạt giống và cỡ mỗi tầng khớp src/mau/sinh_mau.py | 20261121, [400, 400, 400] | True |
| Mẫu S2: hạt giống và cỡ mỗi tầng khớp src/mau/sinh_mau.py | 20261122, [400, 400, 400] | True |
| Cửa sổ giờ khớp sinh_mau.CUA_SO | 06:30, 09:00, 12:00, 17:00, 21:00 | True |
| Tầng khoảng cách khớp sinh_mau.TANG | <5km, 5-15km, >15km | True |
| Tham số mô hình khớp ThamSo (v, r, đệm, quay đầu) | v=1.33, r=500.0, đệm=120, quay_dau=mo_rong_an_toan | True |
| Chốt an toàn số vòng = 30 | code: 30 | True |
| Lưới định nghĩa 5 × 2 × 4 × 3 × 3 = 360, cộng D1 | 360 + D1 | True |
| Hạt giống phép kiểm 16 khớp mang_nho | 20261213 | True |
| Mọi hạt giống khác nhau | 15 hạt giống | True |
| Hạt giống đúng bảng đặc tả (S1 20261121, S2 20261122, M0 20261212, mẫu phụ 20261201–20261211, 20261213) | 20261121, 20261122, 20261201, 20261202, 20261203, 20261204, 20261205, 20261206, 20261207, 20261208, 20261209, 20261210, 20261211, 20261212, 20261213 | True |
| Cỡ mẫu phụ đúng đặc tả mục 3.5 | quan_the_tham_chieu 1000000, toa_do 200, vung_ven 160, lien_tinh 200, google_maps 30, doi_chieu_r5 200, mo_phong_tre 300, do_nhay 300, do_toc_do 260, mang_nho_phep_kiem_16 500 | True |
| Không nhắc bản trước (quy tắc 11) | không có | True |
