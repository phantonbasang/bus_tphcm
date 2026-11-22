# A4. Kiểm tham chiếu giữa các tệp GTFS

| phep_kiem | dat |
|---|---|
| Khóa chính duy nhất (route_id, stop_id, service_id, trip_id, (trip_id, stop_sequence)) | True |
| trips.route_id ⊆ routes; service_id = calendar | True |
| stop_times.trip_id = trips; stop_id ⊆ stops | True |
| trips.shape_id = shapes | True |
| fare_rules phủ mọi tuyến; fare_id ⊆ fare_attributes | True |
| Trạm trong GTFS có tọa độ hợp lệ | True |
| Không lịch nào đã bị thay thế; không ngày nào hai lịch chồng nhau | True |
| Ngày bắt đầu ≤ ngày kết thúc ở mọi lịch | True |
| shape_dist_traveled tăng ngặt dọc chuyến | True |
| Trạm xa nhất không vượt độ dài đường đi | True |
| Mọi tuyến đều có chuyến | True |
| Tuyến thu tiền nào cũng có giá | True |
