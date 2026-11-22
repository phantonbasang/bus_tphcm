# A3. Kiểm điều kiện nội suy (cách C)

Điều kiện đạt theo kế hoạch: hai dòng có dieu_kien_ke_hoach = True. Các dòng còn lại là kiểm phụ.

| phep_kiem | so_vi_pham | dat | dieu_kien_ke_hoach |
|---|---|---|---|
| Giờ không giảm dọc chuyến (giây đã làm tròn) | 0 | True | True |
| Tốc độ đoạn trong 8–60 km/h (theo giờ nội suy chưa làm tròn) | 0 | True | True |
| Không có đoạn dài > 0 m mà thời gian = 0 | 0 | True | False |
| Giờ ở trạm đầu = giờ xuất bến | 0 | True | False |
| Giờ ở trạm cuối = giờ về bến | 0 | True | False |
| Số dòng = số chuyến × số điểm dừng của chiều | 0 | True | False |
