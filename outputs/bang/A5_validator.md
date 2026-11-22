# A5. Kết quả GTFS validator (MobilityData v8.0.1)

Bộ dữ liệu: data/gtfs_tphcm.zip. Báo cáo đầy đủ: outputs/gtfs_validator/report.html. Tổng: 0 ERROR, 981 WARNING, 1568 INFO.

| muc_do | ma | so_luong | theo_tep_truong_trong_mau | giai_thich |
|---|---|---|---|---|
| WARNING | mixed_case_recommended_field | 981 | trips.txt:trip_headsign (932); stops.txt:stop_name (48); routes.txt:route_short_name (1) | Tên viết toàn chữ hoa hoặc toàn chữ thường, chép nguyên từ eBMS (biển hiệu chuyến lấy từ tên trạm cuối của chiều; tên trạm; số hiệu '08_TC'). Chỉ ảnh hưởng cách hiển thị, không ảnh hưởng tìm đường. Giữ nguyên để bộ GTFS khớp dữ liệu nguồn eBMS. |
| INFO | trip_headsign_matches_intermediate_stop | 1568 |  | Biển hiệu chuyến trùng tên một trạm giữa hành trình: thường gặp ở tuyến vòng hoặc khi nhiều trạm cùng tên (3.891 trạm trùng tên với trạm khác). Mức INFO, không phải lỗi. |
