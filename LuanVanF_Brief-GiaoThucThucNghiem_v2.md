# Đặc tả thực nghiệm và kiểm định (nguồn duy nhất), bản 2

**Vai trò:** Đây là tài liệu **duy nhất** quy định mẫu, thực nghiệm, giả thuyết và phép kiểm thống kê. Tệp `giao_thuc\giao_thuc_v2.json` được viết từ tài liệu này. Khi tài liệu này khác kế hoạch v5 hoặc Brief thuật toán, **tài liệu này đúng**.
**Đã áp dụng:** mọi điểm sửa ở Phần IX của kế hoạch v5 (cửa sổ giờ, quần thể, K2 mới, phân cấp kết quả, mô hình đi bộ, định nghĩa T) và phần trọng số của bản 3.
**Bản 2 (20/11/2026).**
**Trạng thái:** mọi quyết định đã chốt. Đây là bản làm mới: tài liệu chỉ ghi quyết định cuối cùng và lý do, không so với bất kỳ phiên bản nào trước đó.

---

## 1. Quần thể và đơn vị phân tích

- **Đơn vị:** một truy vấn (trạm đi, trạm đến, giờ xuất phát τ) trên lịch của một loại ngày.
- **Quần thể:** mọi truy vấn có trạm đi có đón khách, trạm đến có trả khách, hai trạm cách nhau ≥ 1 km đường chim bay, không thuộc Côn Đảo, τ nằm trong một trong 5 cửa sổ giờ (mục 3.3), trên mạng xe buýt TP.HCM theo dữ liệu eBMS ngày 09/10/2026.
- **Kết quả chính** tính trên lịch **thứ Tư 14/10/2026**.

## 2. Lịch theo ngày

- Dữ liệu có 5 lịch khác nhau: (thứ Ba = thứ Tư = thứ Năm), thứ Hai, thứ Sáu, thứ Bảy, Chủ nhật.
- So với thứ Tư: thứ Hai lệch 3 tuyến, 41 chuyến; thứ Sáu lệch 2 tuyến, 21 chuyến; thứ Bảy lệch 15 tuyến (5 tuyến nghỉ), 76 chuyến; Chủ nhật lệch 18 tuyến (9 tuyến nghỉ), 89 chuyến. A7 phải tái tạo đúng các con số này.
- Kết luận K1, K2, K4 chỉ dựa trên thứ Tư. Bốn lịch còn lại dùng cho phân tích khám phá (mục 7.3).

## 3. Mẫu

### 3.1 Hai mẫu chính

| Lớp | Mẫu | Hạt giống | Cỡ | Dùng để | Không được dùng để |
|---|---|---|---|---|---|
| 1 | **S1** (chỉnh tham số) | 20261121 | 1.200 | Chạy lưới định nghĩa, chọn định nghĩa | Kiểm định giả thuyết |
| 2 | **S2** (xác nhận) | 20261122 | 1.200 | Kiểm định K1, K2, K4 **một lần** và mọi phân tích khác | Chọn hay chỉnh bất cứ thứ gì |

- S1 và S2 không trùng nhau (so theo cặp trạm đi, trạm đến, bỏ qua giờ).

### 3.2 Phân tầng

- Ba tầng theo khoảng cách đường chim bay: **< 5 km**, **5–15 km**, **> 15 km**. Mỗi tầng 400 cặp.
- Trong mỗi tầng, chia đều 5 cửa sổ giờ: **80 truy vấn mỗi cửa sổ**.
- Cách rút: trong mỗi tầng, rút ngẫu nhiên đều có hoàn lại theo trạm đi rồi trạm đến; loại cặp không thỏa mục 1; rút đến khi đủ. Mọi phép rút dùng `numpy.random.default_rng(hạt_giống)`.

### 3.3 Giờ xuất phát

- Năm cửa sổ: **06:00–07:00, 08:30–09:30, 11:30–12:30, 16:30–17:30, 20:30–21:30**.
- τ rút **ngẫu nhiên đều theo giây** trong cửa sổ. Lý do: tránh việc kết quả phụ thuộc vào phút tròn trùng với giờ xe chạy.
- Báo cáo theo tên cửa sổ (06:30, 09:00, 12:00, 17:00, 21:00).

### 3.4 Lý do cỡ mẫu 1.200

Khoảng 1.040 cặp có hành trình. Với K1, nửa độ rộng KTC khoảng 2,9 điểm %. Với K4 khoảng 3,5%, cận trên KTC khoảng 4,6%, dưới ngưỡng 5%. Với 600 cặp, cận trên khoảng 5,0%, sát ngưỡng.

### 3.5 Mẫu phụ và hạt giống

| Mẫu | Cỡ | Rút từ | Hạt giống | Dùng cho |
|---|---|---|---|---|
| Quần thể tham chiếu | 1.000.000 cặp | Toàn mạng theo mục 1 | 20261201 | Tỷ lệ tầng, trọng số hậu phân tầng |
| Tọa độ | 200 | Điểm ngẫu nhiên trong vùng phủ | 20261202 | E9 |
| Vùng ven | 160 | Trạm vùng ven | 20261203 | E9 |
| Liên tỉnh | 200 | Tuyến liên tỉnh | 20261204 | E9 |
| Google Maps | 30 | S2 (thứ Tư) | 20261205 | E10 |
| Đối chiếu R5 | 200 | S2 (thứ Tư) | 20261206 | E13 |
| Mô phỏng trễ | 300 | S2 (thứ Tư), 20 cặp mỗi tầng mỗi cửa sổ | 20261207 | E12 |
| Nhiễu lịch (mô phỏng) | — | — | 20261208 | E12 |
| Bootstrap | — | — | 20261209 | Mọi KTC bootstrap |
| Độ nhạy | 300 (100 mỗi tầng) | S2 (thứ Tư) | 20261210 | E5 |
| Đo tốc độ | 260 | S2 (thứ Tư) | 20261211 | E7 |
| Kiểm thử phần mềm (mạng nhỏ ngẫu nhiên) | 500 mạng | Sinh ngẫu nhiên, 5–15 trạm, 2–5 tuyến | 20261213 | Phép kiểm 16 |

### 3.6 Mẫu phát triển M0 (dùng trước khi chốt giao thức)

- **Vì sao cần:** phép kiểm số 17 và phép đo thời gian (mục 12.2) phải chạy trên dữ liệu thật **trước** khi chốt giao thức, mà S1 chỉ được sinh **sau** khi chốt.
- **Cách lấy:** 200 truy vấn theo cùng điều kiện quần thể (mục 1), chia đều 3 tầng và 5 cửa sổ giờ như S1, hạt giống **20261212**.
- **Chỉ dùng để kiểm code và đo thời gian.** Không dùng để chọn định nghĩa, ngưỡng hay tham số nào; không báo kết quả nghiên cứu nào trên M0.
- **Tách khỏi S1, S2:** khi sinh S1, S2, loại các cặp (trạm đi, trạm đến) đã có trong M0, báo số cặp bị loại.
- Sau khi chốt và sinh S1: chạy lại phép kiểm 17 và phép đo thời gian trên S1 trước E1, báo cả hai lần (M0 và S1).

## 4. Mô hình và tham số mặc định

| Mục | Giá trị | Ghi chú |
|---|---|---|
| Tốc độ đi bộ v | 1,33 m/s | |
| Đi bộ giữa hai chuyến | **Một đoạn, d ≤ 500 m theo đường phố** (tương đương tổng ≤ 500 m nhờ bất đẳng thức tam giác) | Brief A1 |
| Đệm chuyển tuyến | 120 s | |
| T | giờ tới − τ, **gồm chờ ở trạm đầu** | Brief A2 |
| K | số chuyến xe − 1; lên lại chính tuyến cũ vẫn tính một lần chuyển | |
| W | tổng quãng đi bộ theo đường phố (m), so ở độ phân giải 1 m | Brief A3 |
| Quy tắc quay đầu | **Quy tắc U-turn mở rộng** (mục 12.4), r = 500 m | Mở rộng Witt (2015); chính xác có chứng minh; kiểm bằng pytest số 17 |
| Số vòng | **Không đặt giới hạn: chạy đến khi hội tụ** (vòng không còn trạm nào được cải thiện), như RAPTOR gốc. Chốt an toàn 30 vòng, chạm chốt thì báo lỗi | Mục 12.2 |
| FIFO | Mọi route pattern thỏa FIFO; vi phạm thì tách pattern | Brief A6 |

## 5. Định nghĩa phương án và lưới định nghĩa (chạy trên S1)

### 5.1 Định nghĩa

- P = tập Pareto đầy đủ theo (T, K, W).
- T* = min T trên P.
- Ω = { j ∈ P : T(j) ≤ T* + max(nới · T*, sàn) }.
- **F** = lexmin(T, K, W) trên P.
- **A** = lexmin(K, T, W) trên Ω.
- **B** = chọn trên { j ∈ Ω : K(j) ≤ K(A) + c } theo cách phân xử, dùng bậc đi bộ h.
- Khi bằng nhau trên cả (T, K, W): giữ hành trình có mã tuyến nhỏ hơn theo thứ tự từ điển.

### 5.2 Lưới 360 định nghĩa + D1

| Thành phần | Giá trị |
|---|---|
| Mức nới | 0, 10, 25, 50, 100% |
| Sàn | 0, 15 phút |
| Bậc đi bộ h | không làm tròn, 50, 100, 200 m |
| Chuyến thêm c | 1, 2, không giới hạn |
| Cách phân xử | B0, B1, B2 |

5 × 2 × 4 × 3 × 3 = **360**, cộng **D1** (định nghĩa thuần túy: A = lexmin(K, T, W) trên P, B = lexmin(W, K, T) trên P).
- **B1** = lexmin(⌊W/h⌋, K, T, W).
- **B0** = lexmin(⌊W/h⌋, T, K, W): cùng bậc đi bộ thì ưu tiên nhanh hơn.
- **B2**: gọi W_min là W nhỏ nhất trên tập ứng viên {j ∈ Ω : K(j) ≤ K(A) + c}; trong các hành trình có W ≤ W_min + h, chọn lexmin(K, T, W): đi bộ không quá mức ít nhất cộng một bậc thì ưu tiên ít chuyển hơn.
- Khi h = "không làm tròn": dùng W chính xác tới mét (h = 1 m). Khi đó B2 trùng B1; báo cáo lưới phải ghi số định nghĩa thật sự khác nhau.
- Lưới chỉ chọn lại trên tập Pareto đã lưu từ E1, không chạy lại thuật toán.

### 5.3 Quy tắc chọn (ghi trước, áp trên S1)

1. Loại mọi định nghĩa có > 1% cặp mà B chậm gấp đôi F trở lên (T_B ≥ 2·T_F).
2. **Cố định nới 25% kèm sàn 15 phút.** Đây là quyết định thiết kế, không chọn từ dữ liệu.
3. Trong các định nghĩa còn lại, xét cách phân xử theo thứ tự **B0 → B1 → B2**. Với mỗi cách phân xử, tìm bậc h nhỏ nhất, rồi c nhỏ nhất, sao cho trên S1: **ước lượng điểm của K4 ≤ 5%** và **tỷ lệ A trùng B ≤ 50%**. Lấy định nghĩa đầu tiên tìm được.
4. Không định nghĩa nào đạt: lấy định nghĩa có K4 thấp nhất trong các định nghĩa thỏa bước 1–2, ghi "không đạt quy tắc".

**Báo kèm (để trả lời câu "chọn định nghĩa cho K1 đạt"):** trong 360 định nghĩa, tỷ lệ có K1 > 50% trên S1, tỷ lệ có K4 ≤ 5% trên S1 (Hình H7.4b).
**Kết quả:** ghi `giao_thuc\dinh_nghia_chot.json`, tính mã băm, tạo bản lưu, **rồi** mới chạy S2.

## 6. Giả thuyết và tiêu chí (S2, thứ Tư)

**Mẫu số chung:** các cặp có cả F, A, B (có ít nhất một hành trình). Mọi bảng ghi mẫu số và số cặp không có hành trình theo tầng và cửa sổ (sơ đồ luồng mẫu H7.1).

### 6.1 Tầng 1: giả thuyết chính (quyết định Đạt / Không đạt)

| Mã | Phát biểu | Phép kiểm (một phía, α = 0,05) | Khoảng tin cậy báo cáo | Đạt khi |
|---|---|---|---|---|
| **K1** | p₁ = P[(T_A, K_A, W_A) ≠ (T_B, K_B, W_B)] > 0,5 | Nhị thức chính xác, H₀: p₁ ≤ 0,5 | Cận dưới Clopper–Pearson một phía, mức đồng thời 98,33% | Cận dưới > 50% |
| **K2** | Trên các cặp A ≠ B: trung vị(W_A − W_B) > δ, với **δ = max(200 m, 2h)**, h là bậc đi bộ chốt ở E2. Đây là **kiểm định hiệu ứng tối thiểu** (mục 12.1) | Kiểm định dấu trên (W_A − W_B − δ), H₀: trung vị ≤ δ | Cận dưới một phía của trung vị theo thống kê thứ tự nhị thức (chính xác), mức 98,33% | Cận dưới > δ |
| **K4** | p₄ = P[K_B > K_A và (W_A − W_B)/(K_B − K_A) < 50 m] ≤ 5% | Nhị thức chính xác, H₀: p₄ ≥ 0,05 | Cận trên Clopper–Pearson một phía, mức 98,33% | Cận trên < 5% |

- **Hiệu chỉnh:** Holm trên p của K1, K2, K4. Báo p gốc, p sau Holm, kết luận.
- **Mức 98,33%** = 1 − 0,05/3 (Bonferroni), một phía.
- **Phụ lục:** báo kèm khoảng Wilson (Brown, Cai & DasGupta 2001) và KTC bootstrap 2.000 lần.
- **Kiểm độ bền (không đổi kết luận chính):** bootstrap theo cụm trạm đi (lấy lại trạm đi có hoàn lại, giữ mọi truy vấn của trạm đó), 2.000 lần, cho K1, K2, K4.
- **Kiểm chéo phần mềm:** tính lại p và KTC của K1, K2, K4 bằng phần mềm thứ hai (`statsmodels` nếu bản chính dùng `scipy`, hoặc R). Ghi kết quả hai bên vào phụ lục.
- **Ý nghĩa thực tế:** mỗi kết quả ghi kèm quy đổi (mét ↔ giây đi bộ với v = 1,33 m/s; phút).

**Tính chất P3 (không phải giả thuyết):** báo tỷ lệ B chậm gấp đôi F trong nhóm T* ≤ 900 s và nhóm T* > 900 s. Nhóm sau phải là 0 theo chứng minh; khác 0 nghĩa là code có lỗi, phải dừng.

### 6.2 Tầng 2: giả thuyết phụ ghi trước (báo p riêng, không gộp vào kết luận chính)

| Mã | Phát biểu | Phép kiểm | Báo |
|---|---|---|---|
| **H-R1** | Tỷ lệ lỡ nối chuyến của A thấp hơn của F (mô phỏng X2, kịch bản σ = 3 phút) | Wilcoxon dấu hạng một phía trên (p_F − p_A) theo cặp; loại cặp A = F và báo số lượng | Trung vị chênh lệch, rank-biserial r, KTC bootstrap |
| **U1** | Tỷ lệ A, B là điểm Pareto **không hỗ trợ** | Mô tả: tỷ lệ + Clopper–Pearson 95%, theo tầng. Không đặt ngưỡng | Bảng 7.7, H7.10 |

### 6.3 Tầng 3: khám phá (chỉ ước lượng và KTC 95%, không dùng chữ "có ý nghĩa thống kê", không dùng để kết luận)

Theo ngày, theo cửa sổ giờ, 12 cấu hình độ nhạy, 3 cách trọng số mẫu, trọng số hòa vốn P* và m*, lưới chi phí tổng quát 108 bộ, X3 không gian, X4 hồi quy, ablation. Riêng các phép kiểm theo ngày (Cochran's Q, Friedman, hậu kiểm McNemar / Wilcoxon + Holm) báo như số mô tả, kèm câu "phân tích khám phá".

## 7. Danh sách thực nghiệm

### 7.1 Thực nghiệm chính

| Mã | Mẫu | Việc | Đầu ra |
|---|---|---|---|
| E1 | S1, thứ Tư | McRAPTOR đầy đủ; lưu tập Pareto (mã truy vấn, T, K, W, thời gian chờ, danh sách chặng) | `outputs\thuc_nghiem\E1_pareto_S1.parquet` |
| E2 | S1 | Lưới 361 định nghĩa → quy tắc 5.3 → `dinh_nghia_chot.json` | Bảng lưới, H7.4, H7.4b, H7.5 |
| E3 | S2, thứ Tư | McRAPTOR đầy đủ; F, A, B theo định nghĩa chốt | `E3_pareto_S2.parquet`, `E3_FAB_S2.parquet` |
| E4 | S2, 4 lịch còn lại | Như E3 | `E4_FAB_S2_<ngày>.parquet` |
| E6 | S2 | Hàm ứng dụng trên toàn S2: trùng bản đầy đủ không, thời gian | Bảng |

### 7.2 Độ nhạy E5 (300 cặp, thứ Tư): 12 cấu hình + gốc = 13

| # | Thay đổi | | # | Thay đổi |
|---|---|---|---|---|
| 1 | v = 1,0 m/s | | 7 | Đệm 300 s |
| 2 | v = 1,2 m/s | | 8 | Sàn 0 |
| 3 | r = 300 m | | 9 | Sàn 10 phút |
| 4 | r = 800 m | | 10 | Sàn 20 phút |
| 5 | Đệm 60 s | | 11 | Khoảng cách đường thẳng thay đường phố |
| 6 | Đệm 180 s | | 12 | Tắt quy tắc quay đầu |

Mỗi cấu hình báo K1, K2, K4 (ước lượng + KTC 95%) → H7.13.

### 7.3 Đối chứng chi phí tổng quát E8 (S2, thứ Tư)

- C(j) = T + (m − 1)·W/v + P·K, hệ số chờ cố định bằng 1 (khi đó min C luôn nằm trong P, chọn từ P là chính xác).
- **Lưới 108 bộ:** m ∈ {1,0; 1,25; 1,5; 1,75; 2,0; 2,5; 3,0; 4,0; 5,0} × P ∈ {0, 1, 2, 5, 8, 10, 15, 20, 30, 45, 60, 90} phút.
- Hai biến thể: min C trên P (không chặn) và min C trên Ω (có chặn).
- Mỗi bộ báo: % cặp đạt bậc đi bộ của B; % cặp kết quả vượt Ω (bản không chặn); % trùng A, trùng B.
- Đánh dấu: OTP mặc định (m = 2, P = 10), Madrid (m = 2, P = 15).
- **Lưới mịn** cho bản đồ vùng trọng số: m ∈ [1, 5] × P ∈ [0, 90] phút, 50 × 50 điểm.
- **E8b (tùy chọn):** m_chờ ∈ {1,5; 2,0} trên 300 cặp, bằng tìm kiếm có lưu thời gian chờ trong nhãn.

### 7.4 X1: trọng số hòa vốn và điểm có hỗ trợ (S2, thứ Tư)

- **P*** cho cặp có K_B > K_A và W_B < W_A: P* = [(m − 1)(W_A − W_B)/v − (T_B − T_A)] / (K_B − K_A), tính với m = 2 (chính) và m = 1,5; 3 (phụ). Đơn vị phút.
- **m*** cho cặp có K_B = K_A và W_B < W_A: m* = 1 + v(T_B − T_A)/(W_A − W_B).
- Báo ECDF; tỷ lệ cặp có P* > 10 phút và > 15 phút.
- **Điểm có hỗ trợ:** chuẩn hóa T, K, W về [0, 1] theo min–max trong P của từng cặp (cặp có |P| = 1 thì bỏ qua và báo số lượng). Với x ∈ {A, B}, giải quy hoạch tuyến tính tìm w ≥ 10⁻⁶, Σw = 1, w·(f_j − f_x) ≥ 0 với mọi j ∈ P (`scipy.optimize.linprog`, phương pháp `highs`). Có nghiệm thì có hỗ trợ.

### 7.5 X2: mô phỏng trễ E12 (300 cặp, thứ Tư)

- **Mô hình nhiễu:** độ lệch tại trạm s của chuyến r = D_r + σ·√(d_s / L_r)·Z_{r,s}, với D_r ~ N(0, σ²) cắt dưới tại −60 s (xe không xuất bến sớm quá 1 phút), Z_{r,s} ~ N(0, 1) độc lập; d_s là quãng đường từ đầu tuyến tới s, L_r là chiều dài tuyến. Sau khi cộng nhiễu, ép giờ không giảm dọc chuyến.
- **Kịch bản:** σ = 1, 3, 5 phút (giả định), và một kịch bản **hiệu chỉnh từ thực địa**: chọn σ sao cho P90 của |sai số| mô phỏng tại trạm giữa bằng P90 đo được ở E11. Thêm một kịch bản **cao điểm**: σ nhân 1,5 cho cửa sổ 06:30 và 17:00.
- **200 lịch nhiễu** mỗi kịch bản, hạt giống 20261208.
- **Thực thi:** hành khách đi đúng kế hoạch F, A hoặc B. Lỡ chuyến nối thì lên chuyến kế tiếp của cùng route pattern tại trạm đó; không còn chuyến thì ghi "không tới" và đếm riêng.
- **Chỉ số:** lỡ nối (0/1), giờ tới thực tế, độ trễ so với kế hoạch. Mỗi cặp: tỷ lệ lỡ nối p_F, p_A, p_B.
- H-R1 kiểm trên kịch bản σ = 3 phút; các kịch bản khác báo mô tả.
- **E12b (tùy chọn):** chạy lại McRAPTOR trên 20 lịch nhiễu cho 200 cặp, báo K1.

### 7.6 X3: không gian (S1 + S2 gộp, khám phá)

- Lưới lục giác H3 độ phân giải 7, gắn theo trạm đi.
- Ô có < 10 truy vấn: tô xám, loại khỏi thống kê.
- Hai đại lượng: tỷ lệ A ≠ B; trung vị W_A − W_B.
- Moran's I với láng giềng chung cạnh, 999 hoán vị (`esda`).

### 7.7 X4: mô hình giải thích (khám phá)

- Biến phụ thuộc: A ≠ B (0/1).
- Biến độc lập: log khoảng cách; cửa sổ giờ (biến phân loại, gốc 12:00); số tuyến trong 500 m của trạm đi; số tuyến trong 500 m của trạm đến; trung vị giãn cách chuyến tại trạm đi; nội đô hay ngoại thành; log T*.
- Hồi quy logistic (`statsmodels`), sai số chuẩn theo cụm trạm đi. Khớp trên S1, đánh giá trên S2: AUC, đường hiệu chuẩn (10 nhóm). Báo OR và KTC 95%.

### 7.8 Tốc độ E7 và ablation (260 cặp, thứ Tư)

- 11 thuật toán, mỗi truy vấn chạy 3 lần, lấy trung vị, bỏ lần khởi động. Chạy **tuần tự, một tiến trình**, không chạy việc nặng khác.
- Báo P50, P90, P99, % dưới 300 ms, % dưới 1 s. Ghi cấu hình máy.
- Friedman + Kendall W; hậu kiểm Wilcoxon + Holm; biểu đồ chênh lệch tới hạn (Demšar 2006).
- **Ablation:** tắt lần lượt Ω, cắt tỉa cận dưới, quy tắc quay đầu, hàm hai giai đoạn. Báo ms, số nhãn, số vòng, F/A/B có đổi không (Bảng 7.12).
- **API đầu-cuối:** 100 truy vấn qua API web (làm khi có web).

### 7.9 Thẩm định

| Mã | Việc | Cỡ | Báo |
|---|---|---|---|
| E9 | Tọa độ, vùng ven, liên tỉnh | 200, 160, 200 | Tỷ lệ có hành trình, K1 |
| E10 | Google Maps, "Khởi hành lúc τ", ghi giờ tới, số chuyến, đi bộ, chụp màn hình | 30 | Chênh lệch ΔT, ΔK, ΔW; gọi là "đối chiếu", không gọi là sai số |
| E11 | Thực địa: ghi giờ xe tới trạm giữa bằng ảnh có dấu thời gian, ưu tiên 16:30–18:30 | mục tiêu 40–60 lượt, tối thiểu 20 | Trung vị, P90 sai số, KTC bootstrap |
| E13 | R5 qua `r5py`, cùng GTFS và OSM, cùng v, cùng thời gian đi bộ tối đa | 200 | Chênh lệch T*: trung vị, P90, % ≤ 2 phút; phân loại nguyên nhân cặp lệch lớn |
| D3 | OSM thiếu hẻm: cặp trạm có hệ số đường vòng > 2, so với chỉ đường đi bộ Google | 30 | % cặp OSM dài hơn > 20% |

## 8. Trọng số mẫu

| Cách | Công thức |
|---|---|
| Không trọng số (chính) | Mỗi truy vấn như nhau |
| Hậu phân tầng | w_h = (N_h / N) / (n_h / n), N_h từ mẫu 1.000.000 cặp |
| Đại diện nhu cầu | w ∝ (số chuyến qua trạm đi) × (số chuyến qua trạm đến) |

Báo K1, K2 theo cả ba cách (Bảng 7.10).

## 9. Kiểm thử phần mềm (`pytest`)

16 phép kiểm theo `LuanVanF_Brief-DeXuatThuatToan_v1.md`, mục B.2, **cộng phép kiểm số 17** (mục 12.4): bật và tắt quy tắc quay đầu cho cùng tập giá trị Pareto (T, K, W) trên mẫu phát triển M0 (mục 3.6) cho đủ 5 lịch (T2, T4, T6, T7, CN), lặp lại trên S1 trước E1. Tổng 17. Phép kiểm chậm gắn `@pytest.mark.cham`. Phải qua hết trước E1; chạy lại đủ bộ trước mỗi mốc chốt.

## 10. Quy tắc báo cáo

- Mọi tỷ lệ: phần trăm, 1 chữ số thập phân; mét: số nguyên; phút: 1 chữ số thập phân; p: 3 chữ số có nghĩa (p < 0,001 ghi "< 0,001").
- Mọi bảng và hình ghi n và mẫu số.
- Mọi con số dùng trong bài ghi vào `outputs\so_lieu.json` với khóa dạng `<mã bước>_<tên>`, ví dụ `F1_K1_uoc_luong`.
- Giả thuyết tầng 1 và 2 luôn có dòng trong bảng kết quả, kể cả khi không đạt.
- Chữ "có ý nghĩa thống kê" chỉ dùng cho tầng 1 và 2.

## 11. Trình tự bắt buộc

1. 17 phép kiểm qua hết (phép kiểm 17 trên M0) → 2. Chốt giao thức (từ tài liệu này) → 3. Sinh S1, S2 và mẫu phụ → 4. E1 → 5. E2, chốt định nghĩa → 6. E3 → 7. F1 (tầng 1) → 8. Các bước còn lại.

## 12. Bốn quyết định đã chốt (bản 2) và cơ sở tài liệu

Quy ước: **[Paper]** = cách làm lấy từ tài liệu; **[Đề tài]** = giá trị hoặc câu chữ do đề tài chọn, có lý do nhưng không lấy từ paper.

### 12.1 K2: kiểm định hiệu ứng tối thiểu

- **Quyết định:** H₁: trung vị(W_A − W_B) > δ trên các cặp A ≠ B, δ = max(200 m, 2h).
- **[Paper] Cách làm:** ngưỡng là "hiệu ứng nhỏ nhất có ý nghĩa" (smallest effect size of interest), phải chọn và lý giải **trước khi thấy dữ liệu**, dựa trên lý do thực tế; kiểm xem hiệu ứng có lớn hơn ngưỡng đó, không chỉ khác 0 (Lakens 2017; Lakens, Scheel & Isager 2018).
- **[Đề tài] Giá trị:** 200 m ≈ 2,5 phút đi bộ ở 1,33 m/s, mức người dùng cảm nhận được. Lấy 2h để ngưỡng luôn bằng 2 bậc: cách định nghĩa B chỉ bảo đảm khoảng 1 bậc, nên 2 bậc mới là điều phải kiểm thật (ngưỡng không bị bảo đảm sẵn bởi chính cách định nghĩa).
- **Ghi trong bài:** gọi đúng tên "kiểm định hiệu ứng tối thiểu", nêu lý do chọn δ, nêu rằng δ cố định trước khi chạy S2.

### 12.2 Số vòng: chạy đến khi hội tụ (làm theo RAPTOR gốc)

- **Quyết định:** không giới hạn số vòng. Thuật toán dừng khi một vòng không còn trạm nào được cải thiện (không còn trạm được đánh dấu). Đây là điều kiện dừng của RAPTOR gốc. Giới hạn K vòng chỉ là tùy chọn của thuật toán, không bắt buộc.
- **[Paper]:** Delling, Pajor & Werneck (2015). Vì không cắt vòng, thuật toán chính xác với **mọi** số lần chuyển, không cần lý giải một con số giới hạn.
- **Chốt an toàn:** 30 vòng. Mạng hữu hạn nên thuật toán luôn dừng trước đó; nếu chạm 30 thì đó là lỗi code, phải dừng và báo.
- **Báo trong bài:** phân bố số vòng thực tế mỗi truy vấn trên S1 và S2 (lớn nhất, P99), và số lần chuyển lớn nhất trong các hành trình Pareto.
- **Nếu chạy không giới hạn làm chậm rõ rệt** (với McRAPTOR đầy đủ, trên 100 cặp đầu của M0: trung vị thời gian khi chạy đến khi hội tụ vượt 1,2 lần trung vị khi giới hạn cố định 30 vòng): báo người dùng trước khi đổi; không tự đặt lại giới hạn.
- **Ngưỡng 300 ms** (trung vị) áp cho **hàm ứng dụng** (bản giới hạn dùng cho web, người dùng chờ kết quả), đo ở E6, E7; không áp cho McRAPTOR đầy đủ dùng trong thực nghiệm.

### 12.3 Cách phân xử B0, B1, B2

- **[Paper] Cách làm chung:** tính tập Pareto đầy đủ rồi chọn hành trình tiêu biểu ở bước hậu xử lý (Delling, Dibbelt, Pajor, Wagner & Werneck 2013, dùng chấm điểm mờ). Tập Ω theo hướng tập Pareto giới hạn của Delling và cộng sự.
- **Vì sao không dùng nguyên chấm điểm mờ:** chấm điểm mờ cho ra một thứ hạng chung, không trả lời được câu hỏi của từng nút ("ít chuyển nhất", "ít đi bộ nhất"), và cần thêm các hàm thành viên mờ có tham số phải tự chọn, tức là thêm tham số khó biện luận. Thứ tự từ điển có bậc không thêm tham số mới ngoài h, c (đã chọn trên S1), luôn ra đúng một hành trình cho mỗi nút. Đây là đóng góp M1 của đề tài.
- **[Đề tài] Định nghĩa cụ thể:** B0 = lexmin(⌊W/h⌋, T, K, W); B1 = lexmin(⌊W/h⌋, K, T, W); B2 = trong {W ≤ W_min + h}: lexmin(K, T, W) (mục 5.2). Cả ba luôn chọn đúng một hành trình nhờ quy tắc khi bằng nhau ở mục 5.1.

### 12.4 Quy tắc quay đầu: quy tắc U-turn mở rộng

- **[Paper] Gốc:** Witt (2015), Trip-Based Public Transit Routing, Algorithm 2 "Remove U-turn transfers": bỏ lần chuyển từ chuyến t (tại trạm thứ i) sang chuyến u (tại trạm thứ j) nếu trạm trước của t trùng trạm sau của u và hành khách kịp đổi xe ngay tại trạm trước đó. Quy tắc này vẫn được dùng trong nghiên cứu gần đây (FLASH-TB, 2023).
- **[Đề tài] Mở rộng cho TP.HCM:** trạm hai bên đường là hai mã trạm khác nhau, nên điều kiện "trùng trạm" gần như không xảy ra. Mở rộng thành "gần nhau", **kèm điều kiện đi bộ** để giữ tính chính xác với tiêu chí W.
- **Quy tắc.** Gọi p = trạm ngay trước trạm i trên chuyến t, q = trạm ngay sau trạm j trên chuyến u. Lần chuyển (t, i) → (u, j) bị hạn chế khi **đủ cả sáu điều kiện**:
  1. Hành khách đã ngồi trên t từ trước trạm p (trạm lên t có thứ tự ≤ i − 2);
  2. d(p, q) ≤ r = 500 m theo đường phố (d = 0 khi p = q);
  3. Kịp đổi xe sớm hơn: giờ tới p của t + d(p, q)/v + đệm 120 s ≤ giờ đi tại q của u;
  4. **d(p, q) ≤ d(trạm i của t, trạm j của u)** (đổi sớm không phải đi bộ nhiều hơn);
  5. Trạm p cho xuống trên chuyến t;
  6. Trạm q cho lên trên chuyến u.
- **Khi đủ sáu điều kiện:** hành khách vẫn được lên u tại j nhưng **chỉ được xuống tại q**; mọi điểm xuống sau q bị bỏ.
- **Mệnh đề 3 (phác thảo chứng minh):** với hành trình J dùng lần chuyển bị hạn chế và xuống u tại một trạm sau q, xét J' giống J nhưng xuống t tại p, đi bộ sang q, lên u tại q. Theo (5), (6), J' được xuống ở p và lên ở q; theo (3), J' kịp lên u. Từ q trở đi J' đi đúng chuyến u như J nên tới đích cùng giờ: T(J') = T(J). Số chuyến xe như nhau: K(J') = K(J). Theo (4): W(J') ≤ W(J). Vậy J' trội yếu J, bỏ J không làm mất giá trị Pareto nào. Điều kiện (1) bảo đảm J' không phải ghép thêm đoạn đi bộ vào trước chuyến t. Trường hợp J xuống u ngay tại q được giữ lại: nếu sau q hành khách đi bộ tiếp, J' sẽ phải đi bộ hai chặng liền nhau, trái mô hình.
- **So với Witt nguyên bản:** trên toàn bộ dữ liệu, đếm số lần chuyển bị bỏ theo (a) quy tắc Witt nguyên bản (p = q) và (b) quy tắc mở rộng. Đưa hai con số vào bài để cho thấy vì sao phải mở rộng (dự kiến (a) rất nhỏ vì trạm hai bên đường ở TP.HCM khác mã).
- **Phép kiểm số 17 (bắt buộc, trước E1):** trên mẫu phát triển M0 (mục 3.6), lặp lại trên S1 trước E1, cho **đủ 5 lịch (T2, T4, T6, T7, CN)**, tập giá trị Pareto (T, K, W) khi bật và khi tắt quy tắc phải **bằng nhau tuyệt đối**. Khác nhau thì dừng, tìm lỗi, không chạy E1.
- **Độ nhạy (E5, cấu hình 12):** tắt quy tắc quay đầu. Vì quy tắc mới chính xác, K1, K2, K4 phải không đổi (chỉ khác ở trường hợp hòa nhau được chọn theo mã tuyến). Đây cũng là một kiểm tra.

### 12.5 Tài liệu cho mục 12

- Lakens, D. (2017). Equivalence tests: A practical primer for t tests, correlations, and meta-analyses. *Social Psychological and Personality Science, 8*(4), 355–362. https://doi.org/10.1177/1948550617697177
- Lakens, D., Scheel, A. M., & Isager, P. M. (2018). Equivalence testing for psychological research: A tutorial. *Advances in Methods and Practices in Psychological Science, 1*(2), 259–269. [Cần kiểm]
- Delling, D., Pajor, T., & Werneck, R. F. (2015). Round-based public transit routing. *Transportation Science, 49*(3), 591–604. https://doi.org/10.1287/trsc.2014.0534
- Delling, D., Dibbelt, J., Pajor, T., Wagner, D., & Werneck, R. F. (2013). Computing multimodal journeys in practice. In *Experimental Algorithms (SEA 2013)*, LNCS 7933, 260–271. Springer. https://doi.org/10.1007/978-3-642-38527-8_24 [Cần kiểm số trang]
- Witt, S. (2015). Trip-based public transit routing. In *Algorithms – ESA 2015*, LNCS 9294, 1025–1036. Springer. Bản mở: https://arxiv.org/abs/1504.07149 [Cần kiểm số trang]
