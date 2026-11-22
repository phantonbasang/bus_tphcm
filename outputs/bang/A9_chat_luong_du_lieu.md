# A9. Chất lượng dữ liệu theo ISO/IEC 25012:2008

Năm đặc tính theo Brief thuật toán B.4. Mọi giá trị đọc từ đầu ra của code; 'chưa đo' là chỉ số cần thực địa.

| dac_tinh_iso_25012 | chi_so | gia_tri | nguon_buoc |
|---|---|---|---|
| Chính xác (Accuracy) | Độ lệch chiếu trạm lên mạng đường phố OSM (m): trung vị / P90 / P99 / lớn nhất | 6.43 / 11.64 / 22.31 / 56.99 | A6 |
| Chính xác (Accuracy) | Độ lệch chiếu trạm lên đường đi eBMS (m): trung vị / P99 / lớn nhất | 0.1 / 7.29 / 57.09 | A3 |
| Chính xác (Accuracy) | Lệch giờ nội suy giữa cách B (đường chim bay) và C (dọc đường đi), trung vị (phút) | 0.55 | A3 |
| Chính xác (Accuracy) | Thời gian chạy kế hoạch so với chuyến nhanh nhất cùng chiều, cửa sổ 06:30 / 12:00 / 17:00 | T2: 1.0137 / 1.0110 / 1.0137; T4: 1.0135 / 1.0110 / 1.0137; T6: 1.0137 / 1.0110 / 1.0137; T7: 1.0127 / 1.0111 / 1.0138; CN: 1.0127 / 1.0111 / 1.0138 | A3b, 5 loại ngày (lịch gần như không kéo dài giờ cao điểm: hạn chế) |
| Chính xác (Accuracy) | Sai số giờ nội suy so với giờ xe thực tế tại trạm giữa | chưa đo | E11 (thực địa) |
| Đầy đủ (Completeness) | Tuyến có chi tiết, chiều và lịch | 181/181 (100,0%) | A1, A2 |
| Đầy đủ (Completeness) | Chiều có danh sách trạm và đường đi (shape) | 338/338 (100,0%) | A2 |
| Đầy đủ (Completeness) | Trạm có tọa độ hợp lệ | 5906/5906 (100,0%) | A2 |
| Đầy đủ (Completeness) | Lịch có ít nhất một chuyến | 366/368 (99,5%) | A2 |
| Đầy đủ (Completeness) | Chiều sẵn sàng nội suy (có chuyến, > 2 trạm, thời gian chạy hợp lý) | 314/338 (92,9%) | A2 |
| Đầy đủ (Completeness) | Chuyến trong GTFS có shape | 20366/20366 (100,0%) | A4 |
| Đầy đủ (Completeness) | Trạm GTFS gắn được vào mạng đi bộ | 5870/5870 (100,0%) | A6 |
| Nhất quán (Consistency) | Phép kiểm toàn vẹn khóa giữa các bảng eBMS đạt | 15/15 (100,0%) | A2 |
| Nhất quán (Consistency) | Phép kiểm tham chiếu giữa các tệp GTFS đạt | 12/12 (100,0%) | A4 |
| Nhất quán (Consistency) | Chuyến có giờ giảm dọc hành trình (sau nội suy) | 0 | A3 |
| Nhất quán (Consistency) | Đoạn có tốc độ ngoài 8–60 km/h (sau nội suy) | 0 | A3 |
| Nhất quán (Consistency) | Route pattern vi phạm FIFO (trước tách) / số cặp chuyến vượt nhau | T2: 3/308 / 9; T4: 3/308 / 9; T6: 3/308 / 9; T7: 2/300 / 2; CN: 2/293 / 2 | FIFO, 5 loại ngày |
| Nhất quán (Consistency) | Route pattern vi phạm FIFO sau khi tách (5 loại ngày) | 0 | A7 |
| Nhất quán (Consistency) | Chiều thuộc tuyến có hai chiều ghi cùng một hướng (toàn bộ eBMS, trước khi lọc phạm vi) | 6 | A2 |
| Nhất quán (Consistency) | Lượt dừng được xếp lại thứ tự cho khớp đường đi | 14 lượt, 5 chiều | A3 |
| Cập nhật (Currentness) | Ngày tải dữ liệu eBMS | 2026-10-09 | A1 |
| Cập nhật (Currentness) | Khoảng hiệu lực của bộ GTFS | 20261010–20261231 | A4 |
| Cập nhật (Currentness) | Thời điểm dữ liệu OSM | 2026-10-14T20:21:12Z | A6 |
| Cập nhật (Currentness) | Số ngày từ ngày tải eBMS tới ngày bảo vệ | 75 | — |
| Cập nhật (Currentness) | Lịch chưa có hiệu lực / bị lịch mới thay thế vào ngày tải | 2 / 2 | A2 |
| Tuân thủ (Compliance) | GTFS validator MobilityData: số ERROR / WARNING / INFO | 0 / 981 / 1568 | A5 (v8.0.1) |
