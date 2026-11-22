# Bảng 7.1. Mười bảy phép kiểm phần mềm và ba phép kiểm phụ

Kiểm theo phần khác biệt. Lịch đại diện T4: mọi truy vấn S1 (1200). Bốn lịch còn lại: mọi truy vấn có tập Pareto khác lịch đại diện (T2: 47, T6: 17, T7: 122, CN: 136) và 200 truy vấn đối chứng M0. Phép kiểm 3 và 11: 1/12 mẫu trên lịch đại diện, mọi truy vấn khác lịch đại diện, một nửa nhóm đối chứng. Phép kiểm 7: 50 truy vấn mỗi lịch; phép kiểm 10: 20 truy vấn mỗi lịch; phép kiểm 14: mọi route pattern của 5 lịch; phép kiểm 17: S1, mọi truy vấn × 5 lịch; phép kiểm 16: 500 mạng nhỏ (hạt giống 20261213). Danh sách việc: outputs/log/C_bang_7_1_viec.csv.

| ma | phep_kiem | so_ca | so_ca_sai | dat |
|---|---|---|---|---|
| 01 | RAPTOR = Dijkstra phụ thuộc thời gian (T* và giờ đến theo từng số chuyến) | 4376 | 0 | True |
| 02 | McRAPTOR tắt đi bộ = RAPTOR | 2322 | 0 | True |
| 03 | McRAPTOR = Dijkstra nhiều nhãn (tập giá trị Pareto) | 822 | 0 | True |
| 04 | Hàm ứng dụng = chọn từ tập Pareto đầy đủ (8 định nghĩa) | 16700 | 0 | True |
| 05 | Mọi hành trình Pareto đi được theo lịch | 16398 | 0 | True |
| 06 | Đi bộ đường phố ≥ đường thẳng; đối xứng; bất đẳng thức tam giác | 544616 | 0 | True |
| 07 | Truy vấn tại tọa độ trạm = truy vấn trạm tới trạm | 250 | 0 | True |
| 08 | Không hành trình Pareto nào dùng lần chuyển bị hạn chế (quay đầu) rồi xuống sau q | 16398 | 0 | True |
| 09 | F, A, B thuộc P; A, B thuộc Ω; B thuộc tập ứng viên | 16432 | 0 | True |
| 10 | Cùng hạt giống, cùng dữ liệu: cùng kết quả | 102 | 0 | True |
| 11 | min C trên P = Dijkstra chi phí tổng quát (hệ số chờ 1) | 2232 | 0 | True |
| 12 | Phát hiện đúng điểm không hỗ trợ trên ví dụ biết trước | 9 | 0 | True |
| 13 | Tập Pareto không đổi khi so W ở 1 m và 0,01 m | 2322 | 0 | True |
| 14 | Mọi route pattern thỏa FIFO (5 lịch) | 1530 | 0 | True |
| 15 | Ba quan hệ đơn điệu: bán kính 800 m, thêm chuyến, đi sớm hơn | 6698 | 0 | True |
| 16 | 500 mạng nhỏ: McRAPTOR = Dijkstra nhiều nhãn = liệt kê vét cạn | 1500 | 0 | True |
| 17 | Bật và tắt quy tắc quay đầu cho cùng tập Pareto (5 lịch) | 6000 | 0 | True |
| P1 | Phụ (Brief A1): mô hình đi bộ một đoạn ≤ r trên mạng dựng tay | 6 | 0 | True |
| P2 | Phụ (Brief A2): T, số chuyến, W tính lại từ các chặng khớp nhãn | 16398 | 0 | True |
| P3 | Phụ (Brief A3): các phần tử của tập Pareto không trội nhau | 16398 | 0 | True |
