# D2. Kiểm mẫu

Nguồn: data/processed/mau; quy tắc theo giao_thuc/giao_thuc_v2.json

| mau | phep_kiem | ket_qua | dat |
|---|---|---|---|
| M0 | Cỡ mẫu | 200 | True |
| M0 | Số truy vấn mỗi tầng | [67, 67, 66] | True |
| M0 | Cửa sổ chia đều trong tầng (lệch ≤ 1) | 13–14 | True |
| M0 | Không trùng cặp (mã trạm đi, mã trạm đến) trong mẫu | 0 | True |
| M0 | Mã trạm khớp chỉ số trạm của lịch thứ Tư | khớp | True |
| M0 | Trạm đi có đón khách, trạm đến có trả khách, ngoài Côn Đảo | 0 trạm đi, 0 trạm đến sai | True |
| M0 | Hai trạm cách ≥ 1 km (min, m) | 1065.9 | True |
| M0 | Tầng khớp khoảng cách tính lại | 0 | True |
| M0 | τ trong cửa sổ [đầu, đầu + 3600) | 24–3594 s | True |
| S1 | Cỡ mẫu | 1200 | True |
| S1 | Số truy vấn mỗi tầng | [400, 400, 400] | True |
| S1 | 80 truy vấn mỗi cửa sổ mỗi tầng | 80–80, 15 ô | True |
| S1 | Không trùng cặp (mã trạm đi, mã trạm đến) trong mẫu | 0 | True |
| S1 | Mã trạm khớp chỉ số trạm của lịch thứ Tư | khớp | True |
| S1 | Trạm đi có đón khách, trạm đến có trả khách, ngoài Côn Đảo | 0 trạm đi, 0 trạm đến sai | True |
| S1 | Hai trạm cách ≥ 1 km (min, m) | 1067.7 | True |
| S1 | Tầng khớp khoảng cách tính lại | 0 | True |
| S1 | τ trong cửa sổ [đầu, đầu + 3600) | 5–3597 s | True |
| S2 | Cỡ mẫu | 1200 | True |
| S2 | Số truy vấn mỗi tầng | [400, 400, 400] | True |
| S2 | 80 truy vấn mỗi cửa sổ mỗi tầng | 80–80, 15 ô | True |
| S2 | Không trùng cặp (mã trạm đi, mã trạm đến) trong mẫu | 0 | True |
| S2 | Mã trạm khớp chỉ số trạm của lịch thứ Tư | khớp | True |
| S2 | Trạm đi có đón khách, trạm đến có trả khách, ngoài Côn Đảo | 0 trạm đi, 0 trạm đến sai | True |
| S2 | Hai trạm cách ≥ 1 km (min, m) | 1015.6 | True |
| S2 | Tầng khớp khoảng cách tính lại | 0 | True |
| S2 | τ trong cửa sổ [đầu, đầu + 3600) | 3–3598 s | True |
| S1, S2 | Không trùng cặp giữa S1 và S2 | 0 | True |
| M0, S1 | Không trùng cặp giữa M0 và S1 | 0 | True |
| M0, S2 | Không trùng cặp giữa M0 và S2 | 0 | True |
| vung_ven | Cỡ mẫu | 160 | True |
| vung_ven | 32 truy vấn mỗi cửa sổ | 32–32 | True |
| vung_ven | Không trùng cặp (mã trạm đi, mã trạm đến) trong mẫu | 0 | True |
| vung_ven | Mã trạm khớp chỉ số trạm của lịch thứ Tư | khớp | True |
| vung_ven | Trạm đi có đón khách, trạm đến có trả khách, ngoài Côn Đảo | 0 trạm đi, 0 trạm đến sai | True |
| vung_ven | Hai trạm cách ≥ 1 km (min, m) | 3818.1 | True |
| vung_ven | Tầng khớp khoảng cách tính lại | 0 | True |
| vung_ven | τ trong cửa sổ [đầu, đầu + 3600) | 71–3584 s | True |
| vung_ven | Đầu được chỉ định là trạm ở xã của TP.HCM (chẵn: trạm đi, lẻ: trạm đến; phụ lục 01) | 160/160 | True |
| lien_tinh | Cỡ mẫu | 200 | True |
| lien_tinh | 40 truy vấn mỗi cửa sổ | 40–40 | True |
| lien_tinh | Không trùng cặp (mã trạm đi, mã trạm đến) trong mẫu | 0 | True |
| lien_tinh | Mã trạm khớp chỉ số trạm của lịch thứ Tư | khớp | True |
| lien_tinh | Trạm đi có đón khách, trạm đến có trả khách, ngoài Côn Đảo | 0 trạm đi, 0 trạm đến sai | True |
| lien_tinh | Hai trạm cách ≥ 1 km (min, m) | 2439.5 | True |
| lien_tinh | Tầng khớp khoảng cách tính lại | 0 | True |
| lien_tinh | τ trong cửa sổ [đầu, đầu + 3600) | 56–3599 s | True |
| lien_tinh | Đầu được chỉ định là trạm ngoài TP.HCM (chẵn: trạm đi, lẻ: trạm đến; phụ lục 01) | 200/200 | True |
| toa_do | Cỡ mẫu | 200 | True |
| toa_do | 40 truy vấn mỗi cửa sổ | 40–40 | True |
| toa_do | Điểm di cách trạm gốc ≤ 500 m (lớn nhất, m; làm tròn tọa độ lệch < 0,2 m) | 498.7 | True |
| toa_do | Trạm gốc di là trạm hợp lệ | 0 | True |
| toa_do | Điểm den cách trạm gốc ≤ 500 m (lớn nhất, m; làm tròn tọa độ lệch < 0,2 m) | 499.4 | True |
| toa_do | Trạm gốc den là trạm hợp lệ | 0 | True |
| toa_do | Hai điểm cách ≥ 1 km (min, m) | 1131.8 | True |
| toa_do | τ trong cửa sổ | 14–3589 s | True |
| quan_the_tham_chieu | Tổng N_h = 1.000.000 | 1000000 | True |
| google_maps | Thứ tự rút phủ đủ 1.200 truy vấn S2, 15 nhóm; cỡ cần 30 | 1200 dòng, 15 nhóm | True |
| doi_chieu_r5 | Thứ tự rút phủ đủ 1.200 truy vấn S2, 1 nhóm; cỡ cần 200 | 1200 dòng, 1 nhóm | True |
| mo_phong_tre | Thứ tự rút phủ đủ 1.200 truy vấn S2, 15 nhóm; cỡ cần 300 | 1200 dòng, 15 nhóm | True |
| do_nhay | Thứ tự rút phủ đủ 1.200 truy vấn S2, 3 nhóm; cỡ cần 300 | 1200 dòng, 3 nhóm | True |
| do_toc_do | Thứ tự rút phủ đủ 1.200 truy vấn S2, 1 nhóm; cỡ cần 260 | 1200 dòng, 1 nhóm | True |
