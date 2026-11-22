# Bảng 7.11. Tốc độ 11 thuật toán

Mẫu do_toc_do (260 truy vấn S2), lịch T4; mỗi truy vấn 3 lần, lấy trung vị; một lần khởi động không tính; tuần tự, một tiến trình. Máy: Windows-11-10.0.26200-SP0, CPU AMD64 Family 25 Model 80 Stepping 0, AuthenticAMD, 12 luồng, RAM 7.3 GB, Python 3.12.16. dung_pt: % truy vấn có F, A, B (hoặc T* với RAPTOR, Dijkstra nhiều lớp) trùng bản đầy đủ E3; chi phí tổng quát chỉ cho một hành trình nên không áp dụng.

| thuat_toan | ten | n | p50_ms | p90_ms | p99_ms | trung_binh_ms | duoi_300ms_pt | duoi_1s_pt | so_nhan_trung_vi | dung_pt |
|---|---|---|---|---|---|---|---|---|---|---|
| raptor | RAPTOR (chỉ F) | 260 | 28.5 | 44.9 | 58.2 | 28.5 | 100.0 | 100.0 | nan | 100.0 |
| gan_dung_100m | McRAPTOR gần đúng (W so ở bậc 100 m) + giới hạn + cận dưới | 260 | 88.8 | 409.8 | 707.4 | 163.4 | 81.9 | 99.6 | 2206.5 | 65.8 |
| ung_dung | McRAPTOR giới hạn + cận dưới (bản ứng dụng) | 260 | 102.2 | 551.3 | 1028.4 | 208.4 | 76.2 | 98.8 | 2647.5 | 100.0 |
| cp_phat_30 | Chi phí tổng quát, phạt lên xe 30 phút | 260 | 203.6 | 2193.1 | 4768.6 | 678.4 | 55.4 | 77.7 | nan | nan |
| mcraptor_gioi_han | McRAPTOR giới hạn (hai giai đoạn, không cận dưới) | 260 | 255.0 | 1094.3 | 1545.9 | 421.8 | 53.8 | 87.7 | 9299.5 | 100.0 |
| ung_vien | Ứng viên từ RAPTOR | 260 | 314.6 | 658.7 | 1036.0 | 362.6 | 46.9 | 97.7 | nan | 26.2 |
| cp_di_bo_4 | Chi phí tổng quát, đi bộ ×4 | 260 | 438.9 | 5082.0 | 9934.5 | 1572.5 | 42.7 | 61.2 | nan | nan |
| dijkstra_lop | Dijkstra nhiều lớp (chỉ F) | 260 | 551.1 | 674.8 | 881.4 | 534.6 | 10.0 | 99.6 | nan | 100.0 |
| mcraptor_day_du | McRAPTOR đầy đủ | 260 | 849.5 | 1800.3 | 2852.1 | 973.6 | 18.8 | 55.8 | 31513.5 | 100.0 |
| dijkstra_nhan_gioi_han | Dijkstra nhiều nhãn, giới hạn số chuyến | 260 | 2543.8 | 11104.2 | 18529.3 | 4304.7 | 15.0 | 31.2 | nan | 100.0 |
| dijkstra_nhan | Dijkstra nhiều nhãn | 260 | 6330.5 | 19323.9 | 35488.3 | 8847.2 | 5.8 | 15.8 | nan | 100.0 |
