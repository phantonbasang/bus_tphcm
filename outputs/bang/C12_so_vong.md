# Số vòng: chạy đến khi hội tụ so với giới hạn cố định 30 vòng

Mẫu M0 (200 truy vấn; đặc tả mục 3.6, chỉ để kiểm code và đo thời gian). Quy tắc quay đầu: bản chốt sáu điều kiện (nhat_ky_thay_doi.md, 20/11/2026).

| chi_so | gia_tri |
|---|---|
| T2: số truy vấn đo / trung vị hội tụ (ms) / trung vị giới hạn 30 (ms) / tỷ lệ / Pareto giống nhau | 100 / 650.2 / 666.7 / 0.975 / 100 |
| T4: số truy vấn đo / trung vị hội tụ (ms) / trung vị giới hạn 30 (ms) / tỷ lệ / Pareto giống nhau | 100 / 695.0 / 666.2 / 1.043 / 100 |
| T6: số truy vấn đo / trung vị hội tụ (ms) / trung vị giới hạn 30 (ms) / tỷ lệ / Pareto giống nhau | 100 / 662.6 / 696.2 / 0.952 / 100 |
| T7: số truy vấn đo / trung vị hội tụ (ms) / trung vị giới hạn 30 (ms) / tỷ lệ / Pareto giống nhau | 100 / 664.7 / 645.9 / 1.029 / 100 |
| CN: số truy vấn đo / trung vị hội tụ (ms) / trung vị giới hạn 30 (ms) / tỷ lệ / Pareto giống nhau | 100 / 643.0 / 645.7 / 0.996 / 100 |
| Số truy vấn đo thời gian (5 lịch × 100; mỗi cấu hình 3 lần xen kẽ, lấy trung vị) | 500 |
| Trung vị thời gian, chạy đến khi hội tụ (ms, 5 lịch) | 662.6 |
| Trung vị thời gian, giới hạn cố định 30 vòng (ms, 5 lịch) | 666.1 |
| Tỷ lệ trung vị hội tụ / giới hạn 30 (5 lịch) | 0.995 |
| Tỷ lệ lớn nhất trong 5 lịch | 1.043 |
| Số truy vấn tập Pareto hội tụ = giới hạn 30 | 500 |
| Số vòng thực tế: lớn nhất (5 lịch) | 13 |
| Số vòng thực tế: P99 (5 lịch) | 11.0 |
| Số vòng thực tế: trung vị (5 lịch) | 7.0 |
| Số chuyến xe lớn nhất trong hành trình Pareto (K + 1) | 8 |
