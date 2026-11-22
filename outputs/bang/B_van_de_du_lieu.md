# Sổ vấn đề dữ liệu eBMS (A2)

Không xóa dòng nào; chỉ gắn nhãn. Việc giữ hay bỏ quyết định ở bước xuất GTFS (A4).

| ma | bang | van_de | so_luong | cach_xu_ly_du_kien |
|---|---|---|---|---|
| V01 | Tuyến | Không phải xe buýt đường bộ (metro, đường sông) | 2 | Không đưa vào GTFS |
| V02 | Chiều | Không có chuyến nào theo lịch đang dùng | 6 | Không sinh chuyến trong GTFS |
| V03 | Chiều | Chỉ có hai trạm đầu cuối | 17 | Không cần nội suy |
| V04 | Chiều | Thời gian chạy thiếu hoặc cho tốc độ ngoài 8 đến 60 km/h | 6 | Dùng giờ của từng chuyến, soi riêng |
| V05 | Chiều | Hai chiều của một tuyến ghi cùng một hướng | 6 | Gán lại hướng khi xuất GTFS |
| V06 | Trạm | Không ở trạng thái đang khai thác | 184 | Giữ, trạm đã hủy hoặc tạm ngưng thì không đón trả khách |
| V07 | Lịch | Bị lịch mới hơn thay thế | 2 | Không xuất |
| V08 | Lịch | Chưa có hiệu lực vào ngày tải | 2 | Xuất kèm ngày bắt đầu |
| V09 | Lịch | Không có chuyến nào | 2 | Không sinh chuyến |
| V10 | Chuyến | Thuộc lịch không dùng cho ngày tải | 136 | Lọc theo nhãn của lịch |
| V11 | Đường đi | Điểm trùng với điểm liền trước | 32778 | Bỏ khi xuất GTFS |
| V12 | Giá vé | Tuyến miễn vé mà eBMS còn ghi giá lớn hơn 0 | 141 | Dùng cột giá áp dụng |
