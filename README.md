# Tìm lộ trình xe buýt đa tiêu chí tại TP.HCM

Khóa luận: *Xây dựng hệ thống trợ lý thông minh hỗ trợ tìm kiếm và đề xuất lộ trình xe buýt theo đa tiêu chí tại TP.HCM.*

Với một truy vấn (trạm đi, trạm đến, giờ xuất phát), hệ thống tìm mọi hành trình không bị trội theo ba tiêu chí: thời gian, số lần chuyển, quãng đi bộ. Từ tập đó nó đề xuất ba phương án: **F** (nhanh nhất), **A** (ít chuyển nhất trong giới hạn thời gian) và **B** (ít đi bộ). Phần thực nghiệm kiểm xem A và B có thật sự khác F và có ích hay không, theo một giao thức đã khóa trước khi chạy.

Kế hoạch thực nghiệm đã khóa nằm trong thư mục `giao_thuc/`:

1. `giao_thuc_v2.json`: quần thể, cách rút mẫu, giả thuyết, phép kiểm thống kê và ngưỡng đạt.
2. `dinh_nghia_chot.json`: định nghĩa ba phương án F, A, B được chọn trên mẫu S1.
3. `nhat_ky_chot.md`: mã băm SHA-256 và thời điểm khóa từng tệp.

Mọi con số trong README này lấy từ `outputs/so_lieu.json`.

---

## 1. Cấu trúc thư mục

```
giao_thuc/      Giao thức đã khóa (json) + nhật ký chốt + nhật ký thay đổi
data/raw/       JSON eBMS lưu ngày 09/10/2026, tệp OSM (không tải lại)
data/interim/   Bảng trung gian (parquet)
data/processed/ Lịch chạy theo loại ngày (npz), mạng đi bộ
data/gtfs/      GTFS xuất ra
src/du_lieu/    Bước A: đọc, làm sạch, nội suy, GTFS, mạng đi bộ, lịch ngày
src/dinh_tuyen/ Thuật toán: RAPTOR, McRAPTOR, Dijkstra, cận dưới, quay đầu, chọn F/A/B
src/mau/        Bước D: sinh mẫu S1, S2, M0, mẫu phụ; kiểm mẫu
src/danh_gia/   Bước E, F, X, AL: thực nghiệm và kiểm định
src/hinh/       Mỗi hình một tệp H*.py, xuất PNG 300 dpi + CSV dữ liệu vẽ
tests/          pytest
notebooks/      01_A … 06_F: giao diện chạy từng giai đoạn (chỉ gọi hàm trong src)
outputs/bang/   Bảng (CSV + .md)
outputs/hinh/   Hình (PNG + CSV)
outputs/thuc_nghiem/  Kết quả thực nghiệm (parquet)
outputs/log/    Log; outputs/log/kiem_noi_bo/ là log kiểm code nội bộ
outputs/so_lieu.json  Mọi số dùng trong bài viết
outputs/bang_bam.csv  SHA-256 của mọi tệp dữ liệu
_ban_luu/       Bản lưu zip ở các mốc chốt
```

## 2. Cài đặt và chạy

```powershell
conda create -n bus_tphcm -c conda-forge --override-channels python=3.12.16 --file requirements.txt
conda activate bus_tphcm
```

Luôn `conda activate bus_tphcm` trước khi chạy. Gọi thẳng `python.exe` của môi trường mà không activate thì numpy/matplotlib có thể chết với mã 0xc06d007f (thiếu `Library\bin` trong PATH).

- Notebook: mở `notebooks/0X_*.ipynb`, Restart & Run All. Mỗi bước có bảng Đạt/Không đạt ngay dưới ô.
- Việc chạy trên 10 phút (E1, E3, E4, E5, E7, X2…): notebook chỉ in lệnh `python -m src.danh_gia.<...>` để chạy ở cửa sổ PowerShell riêng; ô sau đọc kết quả. Các việc này ghi theo lô (mỗi 50 cặp một parquet) nên chạy lại sẽ bỏ qua lô đã xong.
- Kiểm nhanh sau mỗi sửa đổi: `pytest -m "not cham"`. Kiểm đủ trước mốc chốt: `pytest`.

### Những gì không có trong repo

| Thứ | Lý do | Ảnh hưởng |
|---|---|---|
| `data/raw/osm/vietnam-latest.osm.pbf` (315 MB) | GitHub chặn tệp trên 100 MB. Ngày dữ liệu ghi ở `data/raw/osm/_thong_tin.json` | Không chạy lại được A6 từ tệp gốc và A10. Kết quả của hai bước đã có sẵn: `data/interim/osm_*.parquet`, `data/processed/mang_di_bo.npz`, `data/processed/tram_don_vi_hanh_chinh.csv`. Không tải bản OSM mới để thay, vì bản đồ đổi hằng ngày nên khoảng cách đi bộ sẽ khác |
| `_ban_luu/` | Bản lưu zip ở các mốc chốt, giữ ở máy chủ dự án | Mã băm của từng bản lưu ghi trong `giao_thuc/nhat_ky_chot.md` |
| `cong_cu/` | GTFS validator MobilityData v8.0.1 (tệp .jar), tải được từ trang phát hành của MobilityData | Cần Java để chạy A5. Kết quả đã có ở `outputs/gtfs_validator/` |

Mọi bước khác chạy được ngay sau khi clone: dữ liệu eBMS thô, dữ liệu trung gian, GTFS, lịch chạy 5 loại ngày, mẫu và kết quả thực nghiệm đều nằm trong repo.

`.gitattributes` đặt `* -text` để Git giữ nguyên từng byte. Nhờ vậy mã SHA-256 của các tệp đã khóa khớp với `giao_thuc/nhat_ky_chot.md` trên mọi máy. Đừng bỏ dòng này.

## 3. Chữ viết tắt và ký hiệu

### 3.1. Biến số và phương án

| Ký hiệu | Nghĩa |
|---|---|
| τ | Giờ xuất phát của truy vấn |
| T | Thời gian hành trình (giây) = giờ tới − τ, gồm thời gian chờ ở trạm đầu |
| K | Số lần chuyển = số chuyến xe − 1 (lên lại chính tuyến cũ vẫn tính một lần chuyển) |
| W | Tổng quãng đi bộ theo đường phố (m), so ở độ phân giải 1 m trong quan hệ trội |
| P | Tập Pareto đầy đủ theo (T, K, W) của một truy vấn |
| T* | min T trên P |
| Ω | Tập hành trình đủ nhanh: T ≤ T* + max(nới·T*, sàn) |
| F | lexmin(T, K, W) trên P: nhanh nhất |
| A | lexmin(K, T, W) trên Ω: ít chuyển nhất trong Ω |
| U | Ứng viên cho B: hành trình trong Ω có K ≤ K_A + c |
| h | Bậc đi bộ: W được so theo ⌊W/h⌋ khi chọn B |
| B0, B1, B2 | Ba cách chọn B trên U (B0: lexmin(⌊W/h⌋, T, K, W); B1: lexmin(⌊W/h⌋, K, T, W); B2: trong W ≤ W_min + h lấy lexmin(K, T, W)) |
| D1 | Định nghĩa thuần túy: A = lexmin(K, T, W), B = lexmin(W, K, T), đều trên P |
| r | Bán kính đi bộ giữa hai chuyến: 500 m theo đường phố |
| v | Tốc độ đi bộ 1,33 m/s |
| Đệm | 120 s cho mỗi lần chuyển tuyến |

**Định nghĩa đã chốt** (`giao_thuc/dinh_nghia_chot.json`): `B1_noi25_san15_h50_c1`, nghĩa là nới 25%, sàn 15 phút, h = 50 m, c = 1, cách chọn B1. Ngưỡng K2: δ = 200 m.

### 3.2. Mẫu và hạt giống

| Mã | Nghĩa | Hạt giống |
|---|---|---|
| Quần thể | Mọi truy vấn: trạm đi có đón, trạm đến có trả, cách ≥ 1 km chim bay, ngoài Côn Đảo, τ trong 5 cửa sổ giờ, theo eBMS 09/10/2026 | 20261201 (ước lượng tỷ lệ tầng) |
| S1 | Mẫu chọn định nghĩa (1.200 truy vấn) | 20261121 |
| S2 | Mẫu khẳng định, chỉ chạy sau khi khóa định nghĩa (1.200 truy vấn) | 20261122 |
| M0 | Mẫu kiểm thuật toán (200 truy vấn) | 20261212 |
| Tầng | < 5 km, 5–15 km, > 15 km; 400 truy vấn mỗi tầng | |
| Cửa sổ giờ | 06:30, 09:00, 12:00, 17:00, 21:00, τ ngẫu nhiên đều trong ±30 phút | |
| Mẫu phụ | toa_do (20261202), vung_ven (20261203), lien_tinh (20261204), google_maps (20261205), doi_chieu_r5 (20261206), mo_phong_tre (20261207), nhieu_lich (20261208) | |
| Hạt giống khác | bootstrap 20261209, do_nhay 20261210, do_toc_do 20261211, phép kiểm 16 20261213 | |

### 3.3. Loại ngày

T2, T4, T6, T7, CN: lịch chạy của 5 loại ngày. **T4 (thứ Tư 14/10/2026) là lịch cho kết quả chính.** Mọi phép kiểm, đo và phân tích đều chạy đủ cả 5 lịch; `tests/test_du_5_lich.py` chặn việc cứng một lịch.

### 3.4. Giả thuyết

| Mã | Tầng | Phát biểu | Kiểm định |
|---|---|---|---|
| K1 | Chính | p₁ = P[A ≠ B] > 0,5 | Nhị thức chính xác một phía, cận dưới Clopper–Pearson |
| K2 | Chính | Trung vị (W_A − W_B) > δ = 200 m trên các cặp A ≠ B | Kiểm định dấu, cận dưới trung vị theo thống kê thứ tự |
| K4 | Chính | P[K_B > K_A và (W_A − W_B)/(K_B − K_A) < 50 m] < 5% | Nhị thức chính xác, cận trên Clopper–Pearson |
| Holm | | Hiệu chỉnh 3 phép kiểm chính; KTC đồng thời một phía 98,33% | |
| P3 | Tính chất (không phải giả thuyết) | Tỷ lệ B chậm gấp đôi F, tách nhóm T* ≤ 900 s và T* > 900 s; nhóm sau phải bằng 0 theo chứng minh | Đếm; khác 0 là lỗi code |
| H-R1 | Phụ, ghi trước | Tỷ lệ lỡ nối của A thấp hơn của F (mô phỏng X2, σ = 3 phút) | Wilcoxon dấu hạng một phía theo cặp, loại cặp A = F |
| U1 | Phụ, ghi trước | Tỷ lệ A, B là điểm Pareto không hỗ trợ (không chọn được bằng tổng có trọng số) | Mô tả + Clopper–Pearson 95%, không đặt ngưỡng |
| Khám phá | | Theo ngày, theo khung giờ, không gian, hồi quy | Báo mô tả, không kết luận giả thuyết |

### 3.5. Các bước

| Mã | Việc | Mã | Việc |
|---|---|---|---|
| A1 | Đọc JSON eBMS | E1 | McRAPTOR đầy đủ trên S1, lưu tập Pareto |
| A2 | Gắn nhãn 12 loại vấn đề dữ liệu (V01–V12) | E2 | Lưới 360 định nghĩa + D1 trên S1, chọn và khóa định nghĩa |
| A3 | Nội suy giờ trạm giữa theo quãng đường dọc shape | E3 | S2 lịch T4: tập Pareto và F, A, B |
| A3b | Kiểm thời gian chạy theo khung giờ | E4 | Như E3 trên 4 lịch còn lại |
| A4 | Đóng gói GTFS | E5 | Độ nhạy 13 cấu hình |
| A5 | GTFS validator (MobilityData) | E6 | Hàm ứng dụng so với bản đầy đủ |
| A6 | Mạng đi bộ OSM, khoảng cách đường phố giữa trạm | E7 | Đo tốc độ 11 thuật toán + ablation |
| A7 | Lịch chạy 5 loại ngày | E8 | Chọn theo chi phí tổng quát, lưới 108 bộ hệ số |
| A8 | Từ điển dữ liệu + bảng băm | E9 | Mẫu phụ: tọa độ, vùng ven, liên tỉnh |
| A9 | Bảng chỉ số chất lượng dữ liệu | E10 | Đối chiếu Google Maps (làm tay) |
| A10 | Gắn trạm vào đơn vị hành chính | E11 | Thực địa (không thực hiện) |
| C | 17 phép kiểm thuật toán + P1–P3 | E13 | Đối chiếu R5 (chưa làm) |
| D0 | Khóa giao thức | F1 | Kiểm định K1, K2, K4 |
| D1, D2 | Sinh và kiểm mẫu | F2 | P3 |
| F3 | S1 so với S2 | F4 | Trọng số mẫu (hậu phân tầng, nhu cầu) |
| F5 | Theo ngày, khung giờ (Cochran's Q, Friedman) | F6 | So ghép F, A, B (Wilcoxon, rank-biserial r) |
| F7 | Tốc độ (Friedman, Kendall W, biểu đồ CD) | AL2–AL4 | Mở rộng, kích thước Pareto, ca điển hình và ca lỗi |
| X1 | Hòa vốn P*, điểm có hỗ trợ | X2 | Mô phỏng xe trễ, H-R1 |
| X3 | Không gian: Moran's I trên lưới H3 | X4 | Hồi quy logistic: yếu tố làm A ≠ B |

Hình mang mã H4.x (dữ liệu), H5.x (thuật toán), H7.x (thực nghiệm), tệp ở `src/hinh/H*.py`.

## 4. Dữ liệu

- eBMS lưu ngày 09/10/2026: 181 tuyến, 338 chiều, 21.570 chuyến, 5.906 trạm.
- Sau làm sạch và nội suy, GTFS có 166 tuyến, 5.870 trạm, 20.366 chuyến. GTFS validator 8.0.1: 0 ERROR.
- Nội suy (A3) dùng quãng đường dọc shape. Hai cách so sánh: chia đều theo số trạm, và theo đường thẳng cộng dồn.
- Mạng đi bộ (A6): OSM đã lưu, mỗi cạnh băng qua đường cộng thêm 50 m, trạm chiếu lên cạnh gần nhất (lệch trung vị 6,4 m), hệ số đường vòng trung vị 1,10.

## 5. Thuật toán

- **McRAPTOR** (Delling, Pajor & Werneck 2015): duyệt theo vòng, mỗi vòng thêm một chuyến xe, giữ túi nhãn Pareto (T, K, W) ở mỗi trạm. Chạy tới khi một vòng không cải thiện trạm nào (chốt an toàn 30 vòng).
- **Mô hình đi bộ:** giữa hai chuyến đi bộ tối đa một đoạn ≤ 500 m theo đường phố; không có hai đoạn đi bộ liền nhau.
- **Cận dưới:** Dijkstra ngược từ trạm đến cho cận dưới thời gian, dùng để cắt nhãn chắc chắn ra ngoài Ω.
- **Quy tắc quay đầu mở rộng:** bỏ các lần chuyển vòng vô ích (xuống rồi lên xe chạy ngược) khi đủ 6 điều kiện; Mệnh đề 3 chứng minh tập Pareto không đổi, phép kiểm 17 kiểm lại.
- **FIFO:** route pattern có chuyến vượt nhau được tách thành nhóm không vượt.
- **Hàm ứng dụng:** McRAPTOR giới hạn trong Ω + cận dưới + quay đầu; trả F, A, B trùng bản đầy đủ trên 1.200/1.200 truy vấn S2.
- **Quy tắc hòa:** hai hành trình bằng nhau trên (T, K, W) thì lấy dãy mã tuyến nhỏ hơn theo thứ tự từ điển (`src/dinh_tuyen/dai_dien.py`).
- **Tuyến chung** (phụ lục 02): với mỗi chặng xe, liệt kê các tuyến khác cùng đi được đoạn đó để hành khách lên chuyến nào tới trước.
- Thuật toán đối chứng trong E7: RAPTOR một tiêu chí, Dijkstra theo lớp, Dijkstra nhãn (có và không giới hạn), chi phí phạt, ứng viên, gần đúng 100 m…

## 6. Kết quả chính (S2, lịch T4, 1.041 truy vấn có hành trình)

| | Ước lượng | Cận KTC 98,33% | Ngưỡng | Kết luận |
|---|---|---|---|---|
| K1: A ≠ B | 71,4% | dưới 68,3% | > 50% | Đạt |
| K2: trung vị W_A − W_B | 229 m | dưới 210 m | > 200 m | Đạt |
| K4: tỷ lệ đổi chuyển "rẻ" | 5,4% | trên 7,1% | < 5% | Không đạt (p Holm 0,741) |

K4 không đạt được báo như vậy, không sửa định nghĩa. AL4 cho thấy 56 vi phạm đều có K_B − K_A = 1. Quy tắc chọn trên S1 dùng ước lượng điểm (S1: 4,8%) nên không có biên an toàn so với tiêu chí cận trên.

Các kết quả khác: S1 và S2 gần như trùng (F3); K1 > 50% ở cả 13 cấu hình độ nhạy (E5); hàm ứng dụng trung vị 102 ms, 76% truy vấn dưới 300 ms, đúng 100% (F7); H-R1 đạt trong mô phỏng trễ (X2); Moran's I không có ý nghĩa (X3).

## 7. Kiểm thử

- `tests/test_c_thuat_toan.py`: phép kiểm 1 đến 16 và ba phép kiểm phụ (so Dijkstra, vét cạn mạng nhỏ, Pareto không làm tròn, FIFO…).
- `tests/test_17_quay_dau.py`: phép kiểm 17, quy tắc quay đầu không làm đổi tập Pareto.
- `tests/test_dai_dien.py`: quy tắc hòa.
- `tests/test_e_thuc_nghiem.py`, `test_f1.py`, `test_x1_e8.py`, `test_x2.py`: thực nghiệm và kiểm định trên ví dụ biết trước đáp án.
- `tests/test_du_5_lich.py`: chặn code cứng một lịch.
- Phép kiểm chậm gắn `@pytest.mark.cham`.

## 8. Quy tắc làm việc

1. **Khóa trước, chạy sau.** `giao_thuc_v2.json` khóa trước khi sinh S1, S2; `dinh_nghia_chot.json` khóa trước khi chạy S2. Khóa = tính SHA-256, ghi vào `giao_thuc/nhat_ky_chot.md`, tạo bản lưu (`python -m src.chot <mốc> <tệp>`). Đã khóa thì không sửa.
2. Không chỉnh định nghĩa, ngưỡng hay phép kiểm theo kết quả S2.
3. Hạt giống chỉ lấy từ giao thức.
4. Không tải lại eBMS, OSM.
5. Chạy lại mỗi bước hai lần, so mã băm (parquet: so nội dung sau sắp xếp).
6. Mọi con số trong bài phải sinh từ code và nằm ở `outputs/so_lieu.json`.
7. Thay đổi sau khi khóa ghi vào `giao_thuc/nhat_ky_thay_doi.md`, kèm lý do và thời điểm (trước khi chạy).

Mã băm các tệp đã khóa:

| Tệp | SHA-256 |
|---|---|
| giao_thuc_v2.json | 3578d345f655074c9105ceaca3676e022f361f0a4e22891af7d0f439e0d8e48f |
| phu_luc_01.json | f730b2ec0cad124ae07416ed644b710f1eca4c402272699116007a4346061bf7 |
| dinh_nghia_chot.json | 1522989bba4eada563ea58a1d7803b4ce556d57140bc3e9d82ae0cf7163056cf |
| phu_luc_02.json | xem `giao_thuc/nhat_ky_chot.md` |
