# Web tìm lộ trình xe buýt TP.HCM: tài liệu kỹ thuật (bản 1)

Tài liệu chi tiết cho người làm và người chấm: cấu trúc mã, kiến trúc, các quy tắc web thêm vào, thuật ngữ, kiểm thử, API, sơ đồ và hạn chế. Cách cài đặt, cách chạy, cách dùng web và cách demo xem `README.md` cùng thư mục.

## 1. Cấu trúc thư mục

```
web\
├── chay_web.bat                 một lệnh chạy cả hệ thống
├── README.md                    cài đặt, cách chạy online/offline, chức năng, demo, ERD
├── LuanVanF_Report-WebKyThuat_v1.md   tài liệu kỹ thuật (tệp này)
├── backend\                     back-end: nhận yêu cầu, gọi lõi định tuyến, trả JSON (Python + FastAPI)
│   ├── api.py                   các đường dẫn API, kiểm đầu vào (lỗi 422 tiếng Việt), làm nóng khi khởi động
│   ├── dich_vu_dinh_tuyen.py    lớp dịch vụ định tuyến: gọi lõi trong src\, đổi kết quả sang JSON
│   ├── thong_tin_mang.py        tra cứu tuyến, trạm; tần suất; đường vẽ theo shape; lộ trình cùng nghiệm (tuyến chung)
│   ├── goi_y_tram.py            gợi ý trạm khi gõ (bỏ dấu, cụm từ liền, gõ dở)
│   ├── goi_y_dia_diem.py        gợi ý địa điểm, địa chỉ (OpenStreetMap trên máy)
│   ├── trich_dia_diem.py        trích địa điểm từ tệp OSM đã lưu → du_lieu\dia_diem_osm_tphcm.csv
│   ├── requirements.txt         thư viện thêm cho back-end
│   └── du_lieu\                 dữ liệu riêng của web (bảng địa điểm, log trích)
├── frontend\                    front-end (giao diện người dùng), React 19 + Vite + Tailwind 4 + MapLibre
│   ├── src\App.jsx              bố cục, trạng thái, gọi API
│   ├── src\components\          ô tìm địa điểm, tùy chọn, thẻ phương án, chi tiết chặng, bản đồ, trang Tuyến, trang Trạm
│   ├── src\api.js               mọi lời gọi back-end
│   ├── src\tien_ich.js          loại ngày, định dạng số, giờ, chia sẻ đường dẫn, "nếu lỡ chuyến"
│   ├── src\kieu_ban_do.js       bản đồ nền: có mạng dùng online (OpenStreetMap), không có mạng dùng offline
│   └── public\ban_do\           bản đồ nền offline, 86 MB (không đưa lên git)
├── tests\
│   ├── kiem_web.py              W1–W5 (xem mục 4)
│   └── ket_qua\                 kết quả kiểm thử (.md, .csv), tong_hop.md
├── so_do\                       sơ đồ cho khóa luận: mã nguồn Mermaid (.mmd) và ảnh (.png)
└── anh_chup\                    ảnh chụp giao diện (1440 px và 390 px)
```

Web **chỉ đọc** phần nghiên cứu (`src\`, `data\`, `giao_thuc\`, `outputs\`), không ghi gì vào đó.

---

## 2. Kiến trúc

![Sơ đồ tổng quát](so_do/S1_tong_quat.png)

Bốn tầng, từ trên xuống:

| Tầng | Thành phần | Việc |
|---|---|---|
| Front-end | React + MapLibre (`web\frontend`) | Nhập điểm đi, điểm đến (gợi ý khi gõ, bấm bản đồ, vị trí hiện tại), chọn giờ, loại ngày; hiện ba phương án, chi tiết chặng, bản đồ; trang Tuyến, trang Trạm |
| Back-end | FastAPI (`web\backend\api.py`) | Nhận yêu cầu HTTP/JSON, kiểm đầu vào, gọi lớp dịch vụ, trả JSON |
| Lõi định tuyến | `src\dinh_tuyen` của phần nghiên cứu | RAPTOR, McRAPTOR ba tiêu chí, vùng Ω, chọn F, A, B, quy tắc quay đầu, quy tắc hòa, truy vấn theo tọa độ |
| Dữ liệu | tệp, nạp vào bộ nhớ khi khởi động | GTFS, lịch chạy 5 loại ngày, mạng đi bộ OSM, định nghĩa đã khóa, bảng địa điểm |

**Không dùng hệ quản trị cơ sở dữ liệu**: thuật toán duyệt mảng liên tục trong bộ nhớ (truy vấn cơ sở dữ liệu ở mỗi bước sẽ chậm hơn nhiều); dữ liệu chỉ đọc, cập nhật theo đợt bằng quy trình A1–A10; nguyên mẫu không có tài khoản. Dữ liệu vẫn có thiết kế quan hệ (GTFS), xem ERD ở mục 7.

**Nguyên tắc "một nguồn thuật toán"**: back-end không viết lại thuật toán. Mọi kết quả F, A, B đến từ các hàm đã kiểm định:

| Hàm của `src\` | Dùng khi | Đã kiểm ở nghiên cứu |
|---|---|---|
| `dinh_tuyen.phuong_an.tim_phuong_an` | mọi truy vấn | E6: trùng McRAPTOR đầy đủ trên toàn S2, 5 lịch |
| `dinh_tuyen.diem_toi_diem.TimTuToaDo` | có đầu là tọa độ | E9 (mẫu tọa độ) |
| `dinh_tuyen.dai_dien.dai_dien` | chọn hành trình hiển thị khi nhiều hành trình bằng nhau | quy tắc hòa của giao thức (E3, E4) |
| `danh_gia.tuyen_chung.tuyen_chung_mot_chang` | lộ trình cùng nghiệm | phụ lục 02 của giao thức |
| `danh_gia.e3_fab.doc_dinh_nghia` | đọc định nghĩa | kiểm mã băm `dinh_nghia_chot.json` với nhật ký chốt |

### 2.1. Điểm không có trạm trong 500 m đi bộ (đoạn xa trạm)

Mô hình đã kiểm định chỉ cho mỗi đoạn đi bộ tối đa 500 m, nên điểm ở xa trạm (vùng ven, khu công nghiệp, bãi biển…) không có hành trình. Để người dùng vẫn có hướng đi, back-end làm thêm (`DichVuDinhTuyen._tim_xa_tram`, `gan_doan_xa_tram`):

1. Lấy 3 trạm gần điểm đó nhất theo đường phố (trong 3 km; xa hơn thì theo đường thẳng).
2. Thử lần lượt từng trạm (gần trước; nếu cả hai đầu đều xa trạm thì thử các cặp theo tổng khoảng cách): thay điểm bằng trạm, tìm F, A, B bằng `tim_phuong_an` như mọi truy vấn. Điểm đi xa trạm thì giờ lên ở trạm = giờ đi + thời gian xe ôm ước lượng.
3. Trạm đầu tiên có lộ trình được dùng. Mỗi lộ trình thêm chặng `xe_om` ở đầu hoặc cuối; giờ đến và tổng thời gian tính cả đoạn này.
4. Không trạm nào có chuyến phù hợp (ví dụ đêm muộn): hiện 3 trạm gần nhất, khuyên đi xe ôm, taxi hoặc thử giờ khác.

Thời gian đoạn xe ôm là **ước lượng theo giả định**, không lấy từ dữ liệu: tốc độ trung bình 20 km/giờ, cộng 5 phút gọi và chờ xe; khi chỉ có khoảng cách đường thẳng thì quãng đường lấy bằng 1,3 lần đường thẳng (hằng số `TOC_DO_XE_OM_KMH`, `PHUT_DON_XE`, `HE_SO_DUONG_VONG` ở đầu `dich_vu_dinh_tuyen.py`). Phần này **nằm ngoài mô hình**, chỉ là tiện ích của web: kết quả trả về vẫn ghi `trang_thai_mo_hinh = "khong_co_tram_gan"` và W3 so đúng trạng thái này với nghiên cứu.

Ví dụ: từ Trường ĐH Công nghiệp tới tọa độ 10,40; 107,10 (Vũng Tàu), 07:00 thứ Tư: xe buýt 18 › 72-1 › 72-4 tới trạm KCN Đông Xuyên, rồi xe ôm khoảng 2,2 km (~12 phút); tổng 222 phút. Ảnh: `anh_chup/1440_07_xa_tram_xe_om.png`, `anh_chup/1440_08_chi_tiet_xe_om.png`.

### 2.2. Tuyến thưa chuyến và các lộ trình khác để chọn

Phương án F là "đến sớm nhất theo lịch", nên đôi khi chọn một tuyến thưa chuyến chỉ vì giờ chạy khớp. Ví dụ IUH → sân bay Tân Sơn Nhất, 08:00 thứ Hai: F đi 148 › 72-1, tới 08:30. Chặng 72-1 chỉ là 3 trạm cuối (Quán Vườn Dừa → sân bay) của chuyến chạy từ Bến xe Vũng Tàu (eBMS ghi thời gian chạy 210 phút). Buổi sáng tuyến này mỗi giờ một chuyến, và giờ ở trạm giữa là giờ nội suy, nên khó chắc xe tới đúng giờ. Mô phỏng trễ X2 của nghiên cứu cũng cho thấy F có tỷ lệ lỡ nối cao nhất (khoảng 25% ở kịch bản σ = 3 phút).

Web **giữ đúng 3 tiêu chí**: thẻ "Nhanh nhất", "Ít chuyển tuyến", "Ít đi bộ" luôn hiện đúng lộ trình thuật toán chọn. Web chỉ thêm thông tin để người dùng tự chọn:

| Phần thêm | Cách làm | Trên giao diện |
|---|---|---|
| Tuyến thưa chuyến | Chặng xe mà lỡ chuyến phải đợi chuyến sau cùng tuyến từ 30 phút trở lên, hoặc là chuyến cuối trong ngày (`CHO_THUA_PHUT` trong `thong_tin_mang.py`) | Nhãn cam "72-1: 60′ đợi/chuyến" |
| Nếu lỡ chuyến | Mỗi chặng xe: lỡ chuyến đó thì đi chuyến kế cùng tuyến; các chặng sau đi chuyến kế của đúng các tuyến cũ (`them_neu_lo_chuyen`) | "lỡ xe +60′" ở thẻ; "lỡ → 09:30" ở từng chặng |
| Lộ trình cùng quãng đi bộ | Thay một chặng xe bằng tuyến khác chạy đúng từ trạm lên tới trạm xuống đó (tuyến chung); giữ lộ trình còn trong vùng đủ nhanh Ω; tối đa 3 lộ trình mỗi phương án (`them_lua_chon_khac`) | Dòng trong mục "Hoặc đi" |
| Lộ trình tránh tuyến thưa | Front-end gọi lại `/api/tim` với `tranh_tuyen` = các tuyến thưa (thuật toán chạy như mọi truy vấn, chỉ là không lên được chuyến của tuyến bị tránh); lặp tối đa 3 lần, mỗi lần tránh thêm tuyến thay thế vừa tìm được; dừng khi vượt Ω. Chạy nền sau khi kết quả chính đã hiện | Dòng trong mục "Hoặc đi" |

Mỗi dòng "Hoặc đi" gồm chuỗi tuyến, giờ tới, chênh lệch so với lộ trình đang xem (−4′, cùng giờ, +10′) và tần suất ("↻ 12′", hoặc nhãn cam nếu có tuyến thưa). Bấm một dòng thì xem lộ trình đó trên bản đồ và ở phần chi tiết. Ví dụ trên: 148 › 152 (08:34, +4′, ↻12′), 148 › 103 (08:34, +4′, ↻12–15′), 148 › 72-2B (08:40, +10′, ↻20′).

W1–W3 vẫn so đúng F, A, B với nghiên cứu. Ngưỡng 30 phút là lựa chọn hiển thị của web, không thuộc giao thức. Trong luận văn, phần này trình bày là tiện ích của hệ thống, kèm hướng phát triển: tìm đường có tính độ tin cậy (dựa trên X2, H-R1).

Ảnh: `anh_chup/1440_03_tuyen_thua_hoac_di.png`, `anh_chup/1440_09_chi_tiet_tuyen_thua.png`.

Tham số mô hình (đi bộ 1,33 m/s; mỗi đoạn đi bộ tối đa 500 m theo đường phố; đệm 120 giây mỗi lần chuyển) và định nghĩa (nới 25%, sàn 15 phút, h = 50 m, c = 1, cách chọn B1) **không cho người dùng đổi**, để kết quả trên web đúng là kết quả đã kiểm định. Giao diện chỉ hiện chúng để người dùng biết.

---

## 3. Thuật ngữ và chữ viết tắt

### Ba phương án và ba tiêu chí

| Ký hiệu | Nghĩa |
|---|---|
| **T** | Thời gian hành trình (giây) = giờ tới − giờ xuất phát, gồm cả thời gian chờ chuyến đầu |
| **K** | Số lần chuyển tuyến = số chuyến xe − 1 |
| **W** | Tổng quãng đi bộ theo đường phố (mét) |
| **Tập Pareto** | Mọi hành trình không bị hành trình nào khác hơn ở cả T, K và W |
| **T\*** | T của hành trình nhanh nhất |
| **Ω (vùng đủ nhanh)** | Hành trình có T ≤ T\* + max(25%·T\*, 15 phút) |
| **F – Nhanh nhất** | Đến sớm nhất; hòa thì ít chuyển hơn, rồi ít đi bộ hơn |
| **A – Ít chuyển tuyến** | Trong Ω, ít lần chuyển nhất; hòa thì nhanh hơn, rồi ít đi bộ hơn |
| **B – Ít đi bộ** | Trong Ω và không chuyển nhiều hơn A quá 1 lần, quãng đi bộ so theo bậc 50 m; cùng bậc thì ít chuyển hơn, rồi nhanh hơn (cách chọn B1) |
| **Định nghĩa đã khóa** | `B1_noi25_san15_h50_c1` trong `giao_thuc\dinh_nghia_chot.json`, chọn trên mẫu S1 và khóa (mã băm SHA-256) trước khi kiểm định trên S2 |
| **Quy tắc hòa** | Nhiều hành trình cùng T, K, W: hiện hành trình có dãy mã tuyến nhỏ nhất (theo thứ tự từ điển) |
| **Tuyến thưa chuyến** | Chặng xe mà lỡ chuyến phải đợi chuyến sau cùng tuyến từ 30 phút, hoặc là chuyến cuối trong ngày (mục 2.2). Trên giao diện: nhãn cam "60′ đợi/chuyến" |
| **Hoặc đi** | Các lộ trình khác web gợi ý cho cùng một phương án (mục 2.2): cùng quãng đi bộ và cùng số lần chuyển nhưng đi tuyến khác (`F_K1`…), hoặc lộ trình nhanh nhất không đi tuyến thưa (`F_TT1`…) |
| **Tuyến chung, lộ trình cùng nghiệm** | Một chặng xe có tuyến khác chạy đúng từ trạm lên tới trạm xuống và vẫn kịp chặng sau: hiện thêm lộ trình thay chặng đó (ví dụ "148 hoặc 07 › 103"). T, K, W không đổi. Ra trạm, xe nào tới trước thì lên |
| **Điểm ngoài 500 m, đoạn xa trạm** | Không có trạm nào trong 500 m đi bộ: theo mô hình thì không có hành trình (`trang_thai_mo_hinh = khong_co_tram_gan`). Web vẫn gợi ý: thay điểm đó bằng trạm gần nhất (thử lần lượt 3 trạm gần nhất, gần trước), tìm phần xe buýt bằng đúng thuật toán đã kiểm định, đoạn từ điểm tới trạm hiện thành chặng **xe ôm, xe máy** kèm lời khuyên đi xe ôm, xe ôm công nghệ, taxi hoặc nhờ người đưa. Không trạm nào có chuyến phù hợp thì hiện 3 trạm gần nhất để người dùng chọn (mục 2.1) |
| **Điểm đón** | Địa điểm rộng (sân bay, khu đại học, công viên): tọa độ lấy theo một trạm trong khuôn viên (ưu tiên trạm trùng tên, nhiều tuyến) thay vì tâm khuôn viên |

### Loại ngày (5 lịch)

| Mã | Ngày | Ngày đại diện trong dữ liệu |
|---|---|---|
| T2 | Thứ Hai | 12/10/2026 |
| T4 | Thứ Ba, Tư, Năm (cùng một lịch) | 14/10/2026 (lịch chính của nghiên cứu) |
| T6 | Thứ Sáu | 16/10/2026 |
| T7 | Thứ Bảy | 17/10/2026 |
| CN | Chủ nhật | 18/10/2026 |

Dữ liệu: eBMS lưu ngày 09/10/2026, GTFS hiệu lực 10/10–31/12/2026. Giờ là giờ theo lịch kế hoạch, không phải vị trí xe thời gian thực.

### Mẫu và bước của phần nghiên cứu được nhắc tới

| Mã | Nghĩa |
|---|---|
| S1 | Mẫu 1.200 truy vấn dùng để chọn định nghĩa |
| S2 | Mẫu 1.200 truy vấn dùng để kiểm định (chạy sau khi khóa định nghĩa) |
| E3, E4 | Chạy S2 trên lịch thứ Tư (E3) và 4 lịch còn lại (E4); bảng `outputs\thuc_nghiem\E3_FAB_S2.parquet`, `E4_FAB_S2_<lịch>.parquet` |
| E6 | Hàm ứng dụng so với bản đầy đủ trên toàn S2 |
| E7 | Đo tốc độ 11 thuật toán (mẫu 260 truy vấn) |
| E9 | Mẫu phụ: tọa độ bất kỳ, vùng ven, liên tỉnh |
| A1–A10 | Các bước dữ liệu: đọc eBMS, làm sạch, nội suy giờ, đóng gói GTFS, kiểm validator, mạng đi bộ, lịch 5 loại ngày… |

### Thuật ngữ hệ thống

| Thuật ngữ | Nghĩa |
|---|---|
| **Back-end** | Tầng xử lý phía sau giao diện: nhận yêu cầu HTTP, gọi thuật toán, trả kết quả. Ở đây là FastAPI (Python) |
| **Front-end** | Giao diện người dùng chạy trên trình duyệt. Ở đây là React |
| **API** | Các đường dẫn back-end cung cấp cho front-end (mục 5) |
| **Lớp dịch vụ định tuyến** | `dich_vu_dinh_tuyen.py`: lớp trung gian giữa API và lõi định tuyến |
| **Chế độ trạm / chế độ tọa độ** | Hai đầu đều là trạm thì tìm như mẫu S2; có đầu là tọa độ thì nối điểm vào các trạm trong 500 m bằng mạng đi bộ (như mẫu tọa độ E9) |
| **GTFS** | Định dạng chuẩn cho lịch giao thông công cộng (routes, trips, stops, stop_times, shapes…) |
| **OSM** | OpenStreetMap: mạng đường phố để tính đi bộ và nguồn địa điểm cho ô tìm kiếm |

---

## 4. Kiểm thử (W1–W5)

Chạy từ gốc dự án (W1–W3 mất khoảng 15 phút; W5 bật back-end riêng ở cổng 8001):

```powershell
python -s -m web.tests.kiem_web W1 W2 W3 W4 W5
```

| Mã | Kiểm gì | Làm thế nào | Đạt khi | Kết quả |
|---|---|---|---|---|
| **W1** | Web trả F, A, B **trùng tuyệt đối** kết quả nghiên cứu | Gửi toàn bộ 1.200 truy vấn S2 (lịch thứ Tư, chế độ trạm) qua `/api/tim`; so T, K, W và dãy mã tuyến của F, A, B với bảng FAB của E3; truy vấn không có hành trình phải không có ở cả hai | 1.200/1.200 | **Đạt** 1.200/1.200 (1.041 có hành trình, 159 không có) |
| **W2** | Đúng **lịch theo loại ngày** | 5 lịch × 200 truy vấn đầu của S2; so với E3 (thứ Tư) và E4 (thứ Hai, Sáu, Bảy, Chủ nhật) | 1.000/1.000 | **Đạt** 1.000/1.000 (mỗi lịch 200/200) |
| **W3** | **Chế độ tọa độ** đúng như nghiên cứu | 200 truy vấn mẫu tọa độ E9; so T, K, W của F, A, B (hoặc trạng thái không có trạm gần, không có hành trình) với `TimTuToaDo.tim` gọi thẳng từ `src\`. Ca không có trạm gần so theo `trang_thai_mo_hinh`; lộ trình qua trạm gần nhất (đoạn xe ôm) chỉ được đếm, không tính vào phép so | 200/200 | **Đạt** 200/200 (98 có hành trình, 82 không có trạm gần, 20 không có hành trình; 64/82 điểm xa trạm có thêm lộ trình qua trạm gần nhất) |
| **W4** | **Lỗi đầu vào** rõ ràng | 12 ca sai (thiếu tọa độ, giờ 25:00, loại ngày sai, tọa độ ngoài vùng, mã trạm không có, điểm đến trùng điểm đi…) | Mọi ca trả 422 kèm thông báo tiếng Việt nói lỗi gì và sửa thế nào | **Đạt** 12/12 |
| **W5** | **Tốc độ** đầu-cuối | 100 truy vấn đầu của mẫu đo tốc độ E7, gửi tuần tự qua HTTP thật | P50 < 300 ms và P90 < 1 s | **Đạt** P50 192 ms, P90 818 ms (P99 2.254 ms); riêng thuật toán trung vị 97 ms |

W1–W4 dùng `TestClient` của FastAPI (cùng mã xử lý yêu cầu như HTTP thật, trong cùng tiến trình). Kết quả chi tiết: `web\tests\ket_qua\W*.md`, `W*.csv`, tổng hợp ở `tong_hop.md`.

Ngoài ra, mỗi lần tìm đường back-end **tự kiểm**: tính lại T, K, W từ danh sách chặng và kiểm hành trình hợp lệ theo mô hình (`kiem_hanh_trinh` của `src\`); kết quả ở `thuat_toan.tu_kiem_dat` trong JSON.

---

## 5. API

Back-end ở `http://127.0.0.1:8000`; tài liệu tương tác ở `/docs`.

| Phương thức | Đường dẫn | Tham số | Trả về |
|---|---|---|---|
| GET | `/api/suc_khoe` | | đã nạp xong chưa, định nghĩa, 5 lịch |
| POST | `/api/tim` | `vi_do_di`, `kinh_do_di`, `vi_do_den`, `kinh_do_den`, `gio` (HH:MM), `loai_ngay` (T2, T4, T6, T7, CN), `ma_tram_di`, `ma_tram_den` (tùy chọn, khi điểm là trạm), `day_du` (tùy chọn: kèm tập Pareto đầy đủ), `tranh_tuyen` (tùy chọn: danh sách route_id không đi, dùng cho lộ trình tránh tuyến thưa) | `trang_thai`, `phuong_an` (F, A, B và các lộ trình cùng nghiệm F1, A1…), `nhom_trung` (phương án trùng nhau), `bien_the`, `lua_chon_khac` (lộ trình cùng quãng đi bộ, mục 2.2), mỗi chặng xe có `thua_chuyen`, `cho_neu_lo_phut`, `cham_them_neu_lo_giay` (muộn thêm nếu lỡ chuyến này), `trang_thai_mo_hinh` và `mo_rong` (khi điểm ngoài 500 m: `ket_qua` = `doan_xa_tram` kèm `xe_om_di`, `xe_om_den`, giả định ước lượng; hoặc `ngoai_ban_kinh` kèm 3 trạm gần nhất), chặng `xe_om` trong `cac_chang`, `thuat_toan` (T\*, giờ muộn nhất của Ω, thời gian, tự kiểm), `dinh_nghia`, `ms_xu_ly` |
| GET | `/api/goi_y` | `q`, `gioi_han`, `dia_chi` | gợi ý trạm và địa điểm |
| GET | `/api/tuyen` | | danh sách tuyến |
| GET | `/api/tuyen/{route_id}` | `loai_ngay` | hai chiều, dãy trạm, đường vẽ, giờ xuất bến, giãn cách |
| GET | `/api/tram/{ma}` | `gio`, `loai_ngay`, `so_chuyen` | tuyến qua trạm, các chuyến kế tiếp theo lịch |
| GET | `/api/tram_gan` | `vi_do`, `kinh_do`, `ban_kinh`, `gioi_han` | trạm quanh một tọa độ |
| GET | `/api/ten_diem` | `vi_do`, `kinh_do` | tên gọi cho điểm bấm trên bản đồ |
| GET | `/api/thong_tin` | | định nghĩa, mã băm, tham số, kết quả kiểm định K1, K2, K4 của nghiên cứu |

Ví dụ:

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:8000/api/tim -ContentType 'application/json' -Body '{"vi_do_di":10.821984,"kinh_do_di":106.687491,"vi_do_den":10.772571,"kinh_do_den":106.698017,"gio":"07:00","loai_ngay":"T4"}'
```

---

## 6. Sơ đồ cho khóa luận

Mã nguồn Mermaid ở `web\so_do\*.mmd`, ảnh PNG cùng tên.

| Tệp | Sơ đồ |
|---|---|
| `S1_tong_quat` | Sơ đồ tổng quát hệ thống: 4 tầng của web, cạnh quy trình dữ liệu A1–A10 và quy trình thực nghiệm E, F |
| `S2_erd` | Sơ đồ thực thể – liên kết (ERD): các bảng GTFS (khóa chính, khóa ngoại), dữ liệu sau tiền xử lý (lịch chạy, route pattern, bảng đi bộ giữa trạm), bảng địa điểm |
| `S3_luong_du_lieu` | Luồng dữ liệu: eBMS → làm sạch → nội suy → GTFS → lịch 5 ngày; OSM → mạng đi bộ, bảng địa điểm → lõi, bộ gợi ý → back-end → front-end |
| `S4_tuan_tu_tim_duong` | Tuần tự một truy vấn `/api/tim` |
| `S5_ca_su_dung` | Ca sử dụng của tác nhân Hành khách |
| `S6_trien_khai` | Triển khai trên máy cá nhân |

![ERD](so_do/S2_erd.png)

---

## 7. Hạn chế đã biết

- **Giờ theo lịch kế hoạch**, không phải vị trí xe thời gian thực; giờ ở trạm giữa là giờ nội suy (bước A3).
- **Giá vé** lấy từ GTFS của nghiên cứu (mức cao nhất eBMS ghi cho tuyến). Vài tuyến liên tỉnh có mức rất cao (ví dụ 360.000 đ cho tuyến 72-1), nhiều khả năng là giá vé tháng hoặc vé chặng dài nhất; web hiển thị nguyên dữ liệu, chưa đối chiếu với bảng giá thực tế.
- **Tuyến thưa chuyến, "Hoặc đi"**: chỉ dựa trên lịch kế hoạch (tần suất, giờ chuyến sau), chưa có dữ liệu xe thực tế; ngưỡng 30 phút và cách dựng các lộ trình khác là lựa chọn của web, không được kiểm định như F, A, B.
- **Đoạn xa trạm** (điểm ngoài 500 m đi bộ): thời gian xe ôm là ước lượng theo giả định (20 km/giờ, 5 phút gọi xe), không có giá cước; web chỉ chọn trong 3 trạm gần nhất, không tìm trạm xa hơn có thể nhanh hơn.
- **Điểm đón của địa điểm rộng** chọn theo quy tắc tự động (trạm trùng tên, nhiều tuyến, gần tâm); một số khuôn viên không có trạm bên trong nên vẫn dùng tâm khung bao.
- **ESLint** báo 14 lỗi về quy tắc mới của React (gọi setState trong effect); các lỗi này có sẵn từ mã giao diện cũ, không ảnh hưởng build và chạy.
- **Không làm** (hướng phát triển): tài khoản, lưu lịch sử, vị trí xe thời gian thực, triển khai lên Internet.
