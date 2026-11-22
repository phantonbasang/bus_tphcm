# Sổ vấn đề dữ liệu eBMS (A2)

Không xóa dòng nào; chỉ gắn nhãn. Cột so_luong_ban_cu lấy từ F:\Luan van new\outputs\bang_van_de_du_lieu.csv.

| ma | bang | van_de | so_luong | cach_xu_ly_du_kien | so_luong_ban_cu | khop_ban_cu |
|---|---|---|---|---|---|---|
| V01 | Tuyến | Không phải xe buýt đường bộ (metro, đường sông) | 2 | Không đưa vào GTFS | 2 | True |
| V02 | Chiều | Không có chuyến nào theo lịch đang dùng | 6 | Không sinh chuyến trong GTFS | 6 | True |
| V03 | Chiều | Chỉ có hai trạm đầu cuối | 17 | Không cần nội suy | 17 | True |
| V04 | Chiều | Thời gian chạy thiếu hoặc cho tốc độ ngoài 8 đến 60 km/h | 6 | Dùng giờ của từng chuyến, soi riêng | 6 | True |
| V05 | Chiều | Hai chiều của một tuyến ghi cùng một hướng | 6 | Gán lại hướng khi xuất GTFS | 6 | True |
| V06 | Trạm | Không ở trạng thái đang khai thác | 184 | Giữ, trạm đã hủy hoặc tạm ngưng thì không đón trả khách | 184 | True |
| V07 | Lịch | Bị lịch mới hơn thay thế | 2 | Không xuất | 2 | True |
| V08 | Lịch | Chưa có hiệu lực vào ngày tải | 2 | Xuất kèm ngày bắt đầu | 2 | True |
| V09 | Lịch | Không có chuyến nào | 2 | Không sinh chuyến | 2 | True |
| V10 | Chuyến | Thuộc lịch không dùng cho ngày tải | 136 | Lọc theo nhãn của lịch | 136 | True |
| V11 | Đường đi | Điểm trùng với điểm liền trước | 32778 | Bỏ khi xuất GTFS | 32778 | True |
| V12 | Giá vé | Tuyến miễn vé mà eBMS còn ghi giá lớn hơn 0 | 141 | Dùng cột giá áp dụng | 141 | True |
