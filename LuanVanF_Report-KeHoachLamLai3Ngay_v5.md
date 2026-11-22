# Kế hoạch làm lại khóa luận (bản 5): trọng số, phần bổ sung, quy trình và hình kết quả

**Đề tài:** Xây dựng hệ thống trợ lý thông minh hỗ trợ tìm kiếm và đề xuất lộ trình xe buýt theo đa tiêu chí tại TP.HCM
**Bản này thay bản 4.** Khác bản 4: thêm **Phần IX (rà soát lần cuối)** gồm 20 điểm sửa ở thuật toán, dữ liệu, đánh giá, trình bày. Các điểm sửa trong Phần IX **ghi đè** mục tương ứng ở bản 2 và các phần trước. Khác bản 3: bỏ hẳn khảo sát người dùng (X5); thêm Phần VIII (phần còn thiếu ở đánh giá thuật toán, kiểm định, dữ liệu; quyết định về dashboard và cơ sở dữ liệu). Khung của bản 2 vẫn giữ (9 câu hỏi Q1–Q9, 7 tính chất T1–T7, giao thức ba lớp mẫu). Các phần chính:

1. **Phần I.** Biện luận cho từng trọng số, tham số và ngưỡng: lấy từ đâu, tài liệu nào, trả lời hội đồng thế nào.
2. **Phần II.** Đánh giá thẳng: làm như hiện tại đã đủ chưa, và cần thêm gì để khóa luận không chỉ là "chạy thuật toán có sẵn trên dữ liệu có sẵn".
3. **Phần III.** Quy trình chi tiết từng bước, có tên tệp, lệnh chạy, điều kiện đạt.
4. **Phần IV.** Danh mục hình và bảng kết quả: mỗi hình trả lời câu hỏi nào, vẽ từ dữ liệu nào, kiểu biểu đồ, trục, chú thích.

**Mốc:** hôm nay 20/11/2026 · nộp GVHD trước 06/12/2026 · bảo vệ 23/12/2026
**Nguyên tắc giữ nguyên:** `F:\Luan van new` để nguyên, không sửa. Mọi việc làm ở thư mục mới (gọi là `D:\LuanVan_v2`). Nghiên cứu xong 100% mới làm web.

Ký hiệu độ tin cậy dùng trong tài liệu:
- **[Sự thật]** có nguồn đã kiểm.
- **[Cần kiểm]** nguồn có thật nhưng con số hoặc thông tin xuất bản phải đọc lại bài gốc trước khi đưa vào khóa luận.
- **[Quy ước]** do đề tài tự đặt, phải nói rõ là quy ước và kiểm độ nhạy.
- **[Ý kiến]** nhận định của người lập kế hoạch.

---

# PHẦN I. TRỌNG SỐ VÀ THAM SỐ: VÌ SAO DÙNG GIÁ TRỊ NÀY

## I.1 Nguyên tắc trả lời hội đồng

Khi bị hỏi "tại sao dùng trọng số đó mà không dùng giá trị khác", câu trả lời mạnh nhất có ba lớp:

1. **Phương pháp đề xuất không cần trọng số hành vi.** Phương án A và B được định nghĩa bằng thứ tự từ điển trên tập Pareto giới hạn Ω. Không có hệ số đi bộ, hệ số chờ hay phạt chuyển tuyến nào trong định nghĩa. Trọng số hành vi chỉ xuất hiện ở **phương pháp đối chứng** (chi phí tổng quát kiểu OTP).
2. **Giá trị nào phải chọn thì lấy từ tài liệu**, kèm khoảng giá trị mà tài liệu báo cáo, không lấy một con số đơn lẻ.
3. **Không bảo vệ một con số, mà cho thấy kết luận không đổi trong cả khoảng hợp lý.** Mỗi tham số có phân tích độ nhạy. Riêng trọng số hành vi, đề tài **đảo ngược câu hỏi**: thay vì chọn một bộ trọng số, tính xem với những bộ trọng số nào thì A tốt hơn, với những bộ nào thì B tốt hơn (mục I.3).

Câu mẫu khi trả lời: *"Thưa thầy cô, định nghĩa A và B của em không dùng trọng số. Trọng số chỉ có ở phương pháp so sánh, em lấy theo mặc định OTP và theo khoảng giá trị trong tài liệu, rồi quét toàn bộ lưới 108 bộ. Ngoài ra em tính trọng số hòa vốn cho từng cặp trạm, nên hội đồng có thể thấy với hành khách có mức ngại chuyển tuyến bao nhiêu thì B là lựa chọn hợp lý."*

## I.2 Ba loại "trọng số" trong khóa luận (phải tách rõ trong bài)

| Loại | Ở đâu | Vai trò | Có ảnh hưởng tới kết luận chính không |
|---|---|---|---|
| **(a) Trọng số hành vi** | Chi phí tổng quát của phương pháp đối chứng: hệ số đi bộ, hệ số chờ, phạt chuyển tuyến | Đại diện cho cách các phần mềm khác (OTP) gộp tiêu chí | Không. Chỉ dùng ở T5 |
| **(b) Tham số mô hình** | Tốc độ đi bộ, bán kính đi bộ, đệm chuyển tuyến, mức nới Ω, bậc đi bộ, giới hạn chuyến thêm | Mô tả mạng và định nghĩa phương án | Có. Phải có nguồn + độ nhạy |
| **(c) Trọng số thống kê** | Trọng số hậu phân tầng, trọng số đại diện nhu cầu | Đưa kết quả từ mẫu phân tầng về quần thể | Có thể. Báo cả ba cách (không trọng số, hậu phân tầng, nhu cầu) |

Lỗi hay gặp khi bảo vệ: trộn ba loại này thành "trọng số" chung chung. Trong bài, gọi (a) là **hệ số cảm nhận**, (b) là **tham số**, (c) là **trọng số mẫu**.

## I.3 Hệ số cảm nhận (loại a): tài liệu và cách dùng

### I.3.1 Công thức chi phí tổng quát dùng làm đối chứng

Với một hành trình j có tổng thời gian T (giây), số lần chuyển tuyến K, quãng đi bộ W (mét):

> C(j) = T + (m_đb − 1) · W / v + P · K

- m_đb: hệ số cảm nhận đi bộ (1 phút đi bộ "nặng" bằng m_đb phút ngồi xe).
- P: phạt thuần cho mỗi lần chuyển tuyến (phút ngồi xe tương đương), ngoài thời gian đi bộ và chờ.
- v: tốc độ đi bộ.
- Hệ số chờ m_chờ được cố định bằng 1 (giống mặc định OTP). **Lý do kỹ thuật cần ghi trong bài:** khi m_chờ = 1, C chỉ phụ thuộc (T, K, W) và tăng theo cả ba, nên phương án tối ưu theo C luôn nằm trong tập Pareto đã lưu. Khi đó chọn lại từ tập Pareto là **chính xác**, không phải xấp xỉ. Nếu m_chờ ≠ 1 thì cần lưu thêm thời gian chờ vào nhãn; việc này đưa vào phân tích phụ (mục III, bước E8b).
- Phạt mỗi lần lên xe của OTP (boardCost) tương đương P cộng một hằng số, vì số lần lên xe = K + 1. Hằng số không làm đổi phương án tối ưu, nên mặc định OTP ứng với **m_đb = 2, P = 10 phút**.

### I.3.2 Giá trị tham khảo

| Hệ số | Giá trị | Nguồn | Độ tin cậy |
|---|---|---|---|
| m_đb (OTP mặc định) | 2,0 | OpenTripPlanner, tài liệu RouteRequest: walkReluctance 2.0, waitReluctance 1.0, boardCost 600 s, transferPenalty 0, transferSlack 2 phút | [Sự thật], đã tra |
| m_đb, m_chờ (tổng hợp quốc tế) | khoảng 1,5–2 lần thời gian ngồi xe, khác nhau theo nước và mục đích chuyến đi | Wardman, Chintakayala & de Jong (2016), tổng hợp 3.109 giá trị từ 389 nghiên cứu ở châu Âu | [Cần kiểm] đọc bảng hệ số trong bài gốc để lấy con số chính xác |
| P (phạt thuần mỗi lần chuyển) | tương đương 15,2–17,7 phút ngồi xe | Garcia-Martinez và cộng sự (2018), khảo sát SP ở Madrid | [Sự thật] |
| P (tổng quan cũ) | trung bình 22 phút cho chuyển buýt–buýt, dao động 5–50 phút | Currie (2005), trích lại trong tài liệu của ETH Zürich | [Cần kiểm] đọc bài gốc Currie |
| P (so sánh quốc tế) | có thử tìm một mức quy đổi chung giữa các thành phố | Jara-Diaz và cộng sự (2022), Transport Policy 125 | [Sự thật] về nội dung nghiên cứu; con số cần đọc bài |
| P (dữ liệu thẻ thông minh) | ước lượng từ dữ liệu thực tế (revealed preference) | Yap, Wong & Cats (2024), Journal of Public Transportation 26 | [Cần kiểm] con số |
| Bối cảnh Việt Nam | giá trị thời gian, mô hình lựa chọn ở TP.HCM, Hà Nội | Van & Fukuda (2017, EASTS); Nguyen và cộng sự (2019, SAGE Open: sẵn lòng trả 976 và 667 đồng mỗi phút cho metro); Binh, Abe & Kato (2017, EASTS) | [Cần kiểm] |

**Kết luận dùng trong bài [Ý kiến]:** tài liệu cho thấy P dao động rất rộng (5 đến 50 phút). Vì vậy chọn một giá trị P duy nhất là không bảo vệ được. Đề tài quét cả lưới và tính trọng số hòa vốn.

### I.3.3 Lưới 108 bộ hệ số (thay lưới cũ, ghi vào Giao thức v2)

- m_đb ∈ {1,0; 1,25; 1,5; 1,75; 2,0; 2,5; 3,0; 4,0; 5,0} (9 giá trị)
- P ∈ {0, 1, 2, 5, 8, 10, 15, 20, 30, 45, 60, 90} phút (12 giá trị)
- 9 × 12 = **108 bộ**. Lưới chứa mặc định OTP (2,0; 10), giá trị Madrid (2,0; 15), giá trị trung bình của Currie (≈ 20) và hai đầu khoảng 5–50 phút.
- Mỗi bộ chạy hai biến thể: **không chặn** (chọn min C trên toàn tập Pareto) và **có chặn** (chọn min C trên Ω). Biến thể có chặn công bằng hơn với phương pháp đối chứng.

### I.3.4 Ba phân tích biến "chọn trọng số" thành kết quả (phần mới, rất nên làm)

**(1) Trọng số hòa vốn cho từng cặp trạm.** Với cặp có K_B > K_A và W_B < W_A, hành khách có hệ số m_đb chọn B thay A khi

> P < P* = [ (m_đb − 1) · (W_A − W_B) / v − (T_B − T_A) ] / (K_B − K_A)

P* là **mức phạt chuyển tuyến hòa vốn** (phút). Tính P* cho mọi cặp ở S2 với m_đb = 2. Vẽ phân bố tích lũy (ECDF) của P*, tô các dải tài liệu: OTP 10 phút, Madrid 15,2–17,7 phút, Currie 5–50 phút.
Cách đọc: tỷ lệ cặp có P* > 15 phút là tỷ lệ cặp mà một hành khách "trung bình theo tài liệu" sẽ chọn B. Nếu tỷ lệ này thấp, kết luận trung thực là **B phục vụ nhóm ngại đi bộ** (người lớn tuổi, trời mưa, mang đồ), không phải lựa chọn tốt nhất cho mọi người. Kết luận nào cũng là kết quả có giá trị.
Trường hợp K_B = K_A (B cùng số chuyến, đi bộ ít hơn, mất thêm thời gian): tính **hệ số đi bộ hòa vốn** m* = 1 + v · (T_B − T_A) / (W_A − W_B).

**(2) Điểm Pareto "có hỗ trợ" và "không hỗ trợ".** Lý thuyết tối ưu đa mục tiêu: tổng có trọng số dương chỉ tìm được các điểm Pareto nằm trên bao lồi; các điểm nằm ở phần lõm của mặt Pareto không bao giờ được chọn, dù trọng số là gì (Marler & Arora 2010; Miettinen 1999). Với mỗi cặp, kiểm A và B có phải điểm có hỗ trợ không bằng một bài toán quy hoạch tuyến tính nhỏ:

> Tìm w = (w_T, w_K, w_W) ≥ ε, tổng = 1, sao cho w · (f_j − f_x) ≥ 0 với mọi j trong tập Pareto (f đã chuẩn hóa).

Có nghiệm thì x có hỗ trợ; vô nghiệm thì **không bộ trọng số nào chọn ra x**. Dùng `scipy.optimize.linprog`. Báo tỷ lệ A, B không có hỗ trợ theo tầng khoảng cách.
Ý nghĩa: đây là bằng chứng vừa lý thuyết vừa thực nghiệm cho câu "gộp trọng số cố định không thay được thứ tự từ điển", trả lời trực tiếp cho đóng góp M2.

**(3) Bản đồ vùng trọng số.** Trên lưới (m_đb, P) mịn hơn (ví dụ 50 × 50), với mỗi ô tính tỷ lệ cặp mà phương án tối ưu theo C trùng B (hoặc đạt bậc đi bộ của B). Vẽ bản đồ nhiệt, đánh dấu vị trí OTP, Madrid, dải Currie. Đây là hình tổng kết cho T5.

## I.4 Tham số mô hình (loại b)

| Tham số | Giá trị chính | Lý do và nguồn | Độ nhạy (E5) | Cách trả lời hội đồng |
|---|---|---|---|---|
| Tốc độ đi bộ v | 1,33 m/s (4,8 km/h) | Mặc định OTP. Knoblauch, Pietrucha & Nitzburg (1996): phân vị 15 là 1,25 m/s (người trẻ) và 0,97 m/s (người lớn tuổi); giá trị thiết kế 1,22 và 0,91 m/s [Cần kiểm lại bảng gốc] | 1,0 và 1,2 m/s | "Em dùng giá trị phổ biến, và kiểm thêm tốc độ người lớn tuổi; kết luận không đổi chiều (hoặc: đổi ở chỗ…)" |
| Bán kính đi bộ tới trạm | 500 m (đường phố) | El-Geneidy và cộng sự (2014): chuẩn quy hoạch 400 m cho buýt, 800 m cho đường sắt; quãng đi bộ thực tế thay đổi theo chất lượng dịch vụ [Sự thật, đã tra] | 300 và 800 m | "500 m nằm giữa chuẩn 400 m và mức thực tế lớn hơn mà El-Geneidy đo được" |
| Đệm chuyển tuyến | 120 s | Mặc định OTP transferSlack 2 phút [Sự thật] | 60, 180, 300 s | "Đệm lớn hơn làm giảm khả năng nối chuyến; em có kiểm đến 5 phút" |
| Mức nới Ω | 25% kèm sàn 15 phút | Ý tưởng tập Pareto giới hạn theo hành trình neo [11]. Mức 25% là **quyết định thiết kế**: nghiên cứu thử không có điểm bão hòa, nên không thể "tối ưu" mức nới từ dữ liệu | Đường đánh đổi 0–100%; ứng dụng cho chọn 10/25/50% | "Đây là tham số người dùng chọn. Em công bố cả đường đánh đổi để hội đồng thấy giá phải trả ở mỗi mức" |
| Sàn 15 phút | 900 s | Không có sàn thì với chuyến ngắn, 25% chỉ còn vài phút, B gần như không bao giờ khác A (bài học nghiên cứu thử) | 0, 10, 20 phút | Kèm chứng minh P3: chậm gấp đôi chỉ có thể xảy ra khi T* ≤ 900 s |
| Bậc đi bộ | 100 m (chọn trên S1 theo quy tắc ghi trước) | 100 m ≈ 75 giây đi bộ. Sai số chiếu trạm lên đường phố trung vị 6,4 m nên 100 m lớn hơn nhiều lần sai số đo. Dưới 100 m, khác biệt khó cảm nhận [Quy ước] | Lưới {không, 50, 100, 200} trên S1 | "Em không tự chọn: quy tắc chọn được commit trước, chạy trên mẫu chỉnh tham số S1" |
| Giới hạn chuyến thêm | K_B ≤ K_A + 2 | Chọn trên S1 trong lưới {1, 2, không giới hạn} | như trên | như trên |

## I.5 Ngưỡng của giả thuyết

| Ngưỡng | Giá trị | Biện luận |
|---|---|---|
| K1 > 50% | đa số cặp | Nếu dưới một nửa số cặp có A ≠ B thì hai nút "ít chuyển tuyến", "ít đi bộ" ít khi có ích. 50% là mốc tự nhiên cho "đa số" [Quy ước] |
| K2 | **Đề xuất sửa, xem IX, mục E1.** Bản cũ: trung vị W_A − W_B ≥ 50 m trên mọi cặp | Bản cũ gần như được bảo đảm bởi K1 và bậc đi bộ 100 m, nên hội đồng có thể nói là hiển nhiên |
| K4: mỗi chuyến thêm bớt < 50 m là vô lý | 50 m/chuyến | **Ngưỡng rất bảo thủ.** Quy đổi phạt chuyển tuyến của tài liệu sang mét đi bộ: 15 phút / m_đb 2 × 80 m/phút ≈ 600 m; theo Currie 5–50 phút là ≈ 200–2.000 m. Đổi một lần chuyển lấy dưới 50 m đi bộ thấp hơn mức tài liệu từ 4 đến 40 lần, nên chắc chắn vô lý. Kèm hình độ nhạy của tỷ lệ K4 theo ngưỡng 25–600 m |
| K4 ≤ 5% | cận trên KTC | Mức sai sót chấp nhận được, cùng tinh thần mức ý nghĩa 5% [Quy ước] |
| Loại định nghĩa có > 1% cặp chậm gấp đôi | 1% | Quy tắc chọn trên S1 [Quy ước]; P3 cho biết trường hợp này chỉ xảy ra khi T* ≤ 900 s |

**Về khoảng tin cậy:** Clopper–Pearson là khoảng "chính xác" nhưng bảo thủ (rộng hơn cần thiết). Brown, Cai & DasGupta (2001) khuyên dùng Wilson hoặc Jeffreys cho n nhỏ. Với K4 (kiểm cận trên < 5%), dùng Clopper–Pearson khiến kết luận khó đạt hơn, tức là **thận trọng hơn**. Ghi câu này trong bài; báo kèm Wilson ở phụ lục.

## I.6 Trọng số mẫu (loại c)

| Cách | Công thức | Nguồn | Vai trò |
|---|---|---|---|
| Không trọng số | mỗi cặp như nhau | — | Kết quả chính (vì giả thuyết được phát biểu trên quần thể phân tầng) |
| Hậu phân tầng | w_h = (N_h / N) / (n_h / n), N_h ước lượng từ 1 triệu cặp ngẫu nhiên | Lohr, *Sampling: Design and Analysis* [Cần kiểm ấn bản] | Đưa về phân bố khoảng cách của toàn mạng |
| Đại diện nhu cầu | w = (số chuyến qua trạm đi) × (số chuyến qua trạm đến), chuẩn hóa | [Quy ước]; nêu là thay thế tạm cho dữ liệu hành khách | Cặp trạm đông xe nặng ký hơn |

Nếu kết luận K1, K2 không đổi chiều qua ba cách thì nói "kết luận không phụ thuộc cách gán trọng số". Nếu đổi chiều thì báo đúng và giải thích. Lưu ý thêm: hậu phân tầng với tầng có ít cặp sẽ làm tăng phương sai; mỗi tầng có 400 cặp nên vấn đề này nhỏ.

---

# PHẦN II. LÀM NHƯ HIỆN TẠI ĐÃ ĐỦ CHƯA?

## II.1 Đánh giá thẳng [Ý kiến]

**Không đúng khi nói khóa luận chỉ là "thuật toán có sẵn trên dữ liệu có sẵn":**
- Dữ liệu không có sẵn. Bộ GTFS xe buýt TP.HCM được tự dựng từ eBMS, có nội suy và làm sạch. Đây là đóng góp thật nếu có kiểm định độc lập (validator, thực địa).
- Định nghĩa A, B và quy tắc quay đầu có điều kiện là phần tự đề xuất.

**Nhưng hội đồng ngành Khoa học dữ liệu có thể vẫn thấy mỏng ở ba chỗ:**
1. **Phân tích còn mô tả.** Kết quả chính là vài tỷ lệ (K1, K2, K4). Chưa trả lời "vì sao" và "ở đâu": cặp trạm nào, khu vực nào, giờ nào thì A khác B nhiều.
2. **Chưa có mô hình hóa sự không chắc chắn.** Lịch là kế hoạch, giờ trạm giữa là nội suy. Hội đồng dễ hỏi: "xe trễ thì phương án của em còn đúng không?"
3. **Trọng số hành vi chưa được xử lý như một đối tượng phân tích.** Hiện chỉ là "quét lưới rồi so". Mục I.3.4 sửa chỗ này.

## II.2 Năm phần bổ sung, xếp theo giá trị trên công sức

| Mã | Phần bổ sung | Trả lời câu hỏi nào của hội đồng | Thuộc nhóm IUH | Công sức | Khuyến nghị |
|---|---|---|---|---|---|
| **X1** | Trọng số hòa vốn + điểm có/không hỗ trợ + bản đồ vùng trọng số (I.3.4) | "Sao dùng trọng số đó?", "Sao không gộp trọng số như OTP?" | Tối ưu | ½ ngày; chỉ dùng tập Pareto đã lưu | **Bắt buộc** |
| **X2** | Mô phỏng Monte Carlo độ trễ: phương án nào dễ lỡ chuyến nối | "Xe trễ thì sao?", "Dữ liệu nội suy thì tin được không?" | Mô hình hóa, mô phỏng | 1 ngày (phần mô phỏng thực thi rất nhẹ) | **Rất nên làm.** Đây là phần "mới" rõ nhất |
| **X3** | Phân tích không gian: bản đồ lục giác tỷ lệ A ≠ B và trung vị W_A − W_B theo nơi đi | "Ở đâu thì có ích?", góc nhìn công bằng (vùng ven) | Khoa học dữ liệu | ½ ngày | **Nên làm** |
| **X4** | Mô hình giải thích: hồi quy logistic P(A ≠ B) theo đặc trưng của cặp trạm | "Vì sao có cặp A khác B, có cặp không?" | Khoa học dữ liệu | ½ ngày | **Nên làm** |

**Không làm khảo sát nào** (đã chốt). Khảo sát người dùng và khảo sát SP để ước lượng hệ số riêng cho TP.HCM được ghi vào hướng phát triển; trích Van & Fukuda (2017), Nguyen và cộng sự (2019) làm bối cảnh. Thiếu dữ liệu người dùng được bù bằng trọng số hòa vốn (X1): thay vì hỏi người dùng thích gì, bài cho thấy với mức ưa thích nào thì phương án nào hợp lý.

**Rủi ro khi thêm quá nhiều:** mỗi phần thêm vào phải có hình, bảng, đoạn viết và câu trả lời khi bị hỏi. Thêm X1–X4 là vừa. Nếu thiếu thời gian, bỏ X4 trước.

## II.3 Thiết kế X2: mô phỏng Monte Carlo độ trễ

**Câu hỏi:** Khi xe chạy lệch lịch, phương án F (nhanh nhất), A (ít chuyển), B (ít đi bộ) bị ảnh hưởng thế nào? Giả thuyết ghi trước (**H-R1**): tỷ lệ lỡ chuyến nối của A thấp hơn F.

**Tài liệu:** tìm hành trình chịu được trễ (Dibbelt, Strasser & Wagner 2014, ATMOS); tìm hành trình tin cậy từ dữ liệu quá khứ (Böhmová và cộng sự 2013, ATMOS); Delay-ULTRA (arXiv 2310.20554) [Cần kiểm thông tin xuất bản].

**Mô hình nhiễu** (ghi trong giao thức):
- Giờ tới trạm s của chuyến r: t̃(r, s) = t(r, s) + D_r + ε(r, s).
- D_r: độ lệch cả chuyến; ε: sai số cộng dồn theo quãng đường tới trạm s.
- Ba kịch bản: σ = 1, 3, 5 phút. Thêm một kịch bản **hiệu chỉnh từ dữ liệu thực địa E11** (dùng trung vị và P90 sai số đo được). Ghi rõ ba kịch bản đầu là giả định, không phải đo đạc.

**Cách chạy (rẻ):**
1. Lấy 300 cặp từ S2 (60 cặp × 5 khung giờ, giữ tỷ lệ tầng). Tính F, A, B trên lịch kế hoạch (đã có từ E3).
2. Với mỗi kịch bản, sinh 200 lịch nhiễu. Cho hành khách **đi theo đúng kế hoạch**: lỡ chuyến nối thì lên chuyến kế tiếp của cùng tuyến.
3. Ghi: có lỡ nối không; giờ tới thực tế; độ trễ so với kế hoạch.
4. Khối lượng: 300 × 3 phương án × 200 × 4 kịch bản = 720.000 lần mô phỏng thực thi. Mỗi lần chỉ là tra lịch, không chạy McRAPTOR, nên vài phút đến vài chục phút.

**Phân tích:**
- Mỗi cặp có tỷ lệ lỡ nối p_F, p_A, p_B. So ghép cặp A với F bằng Wilcoxon một phía, kèm rank-biserial r. Cặp A = F loại khỏi so sánh và báo số lượng.
- Báo độ trễ thực tế: trung vị, P90 theo phương án và kịch bản.
- Phần tùy chọn (chạy qua đêm): chạy lại McRAPTOR trên 20 lịch nhiễu cho 200 cặp để xem K1 có giữ không.

**Ý nghĩa nếu ra kết quả:** "Trên mạng xe buýt TP.HCM, hành trình ít chuyển tuyến lỡ nối ít hơn x điểm %, đổi lại chậm hơn y phút theo kế hoạch." Đây là một phát hiện định lượng riêng cho TP.HCM, nối thẳng với nhóm Mô hình hóa, Mô phỏng và Tối ưu.

## II.4 Thiết kế X3 và X4

**X3. Không gian:**
- Dùng lưới lục giác (H3 độ phân giải 7, cạnh khoảng 1,2 km) thay cho ranh giới quận huyện. Lý do: đơn vị hành chính TP.HCM đã thay đổi sau sáp nhập 2025, lục giác ổn định và có diện tích bằng nhau [Cần kiểm thời điểm, phạm vi sáp nhập để ghi đúng trong bài].
- Gộp S1 + S2 cho đủ dày (ghi rõ đây là phân tích khám phá). Ô có dưới 10 cặp thì tô xám, không tô màu.
- Hai bản đồ: tỷ lệ A ≠ B, trung vị W_A − W_B theo trạm đi. Thêm thống kê Moran's I để biết có cụm không gian không (thư viện `esda` hoặc tự viết).

**X4. Mô hình giải thích:**
- Biến phụ thuộc: A ≠ B (0/1). Biến độc lập: log khoảng cách; khung giờ; số tuyến trong bán kính 500 m của trạm đi và trạm đến; giãn cách chuyến trung vị tại trạm đi; nội đô hay ngoại thành; T* (thời gian nhanh nhất).
- Mô hình: hồi quy logistic, sai số chuẩn theo cụm trạm đi. Báo tỷ số chênh (OR) và KTC 95%, AUC và hiệu chuẩn (calibration) để biết mô hình có ăn khớp dữ liệu không.
- Dữ liệu: S1 (khớp mô hình) → S2 (kiểm trên mẫu ngoài). Ghi là **khám phá**, không phải giả thuyết xác nhận.
- Không dùng mô hình hộp đen. Mục đích là giải thích, và hồi quy logistic đủ cho việc đó.

## II.5 Cập nhật bảng đóng góp (Q7)

| Mã | Đóng góp | Bằng chứng |
|---|---|---|
| M1 | Định nghĩa hình thức A, B bằng thứ tự từ điển trên Ω có sàn | Công thức, T3, T4 |
| M2 | Gộp trọng số cố định không thay được: **tỷ lệ điểm không hỗ trợ**, bản đồ vùng trọng số, trọng số hòa vốn | X1, T5 |
| M3 | Bộ GTFS xe buýt TP.HCM có kiểm định | A5, E11 |
| M4 | Quy tắc quay đầu có điều kiện, giữ tính chính xác | Chứng minh, T1 |
| M5 | Quy trình ba lớp mẫu có mốc git | Phụ lục |
| **M6 (mới)** | Định lượng đánh đổi giữa tốc độ và độ tin cậy nối chuyến của F, A, B dưới độ trễ | X2 |
| **M7 (mới)** | Bản đồ và mô hình giải thích nơi nào, khi nào lựa chọn ít đi bộ có ích | X3, X4 |

---

# PHẦN III. QUY TRÌNH CHI TIẾT

## III.0 Cấu trúc thư mục mới

```
D:\LuanVan_v2\
├── giao_thuc\        giao_thuc_v2.json, dinh_nghia_chot.json, nhat_ky_thay_doi.md
├── data\
│   ├── raw\          JSON eBMS (bạn tự chép từ thư mục cũ, KHÔNG sửa thư mục cũ)
│   ├── interim\      parquet sau đọc và làm sạch
│   ├── processed\    mạng đi bộ, lịch chạy 5 loại ngày
│   └── gtfs\
├── src\
│   ├── du_lieu\      doc_ebms.py, lam_sach.py, noi_suy.py, dong_goi_gtfs.py, mang_di_bo.py, lich_ngay.py
│   ├── dinh_tuyen\   raptor.py, mcraptor.py, chon_phuong_an.py, chi_phi.py, quay_dau.py
│   ├── mau\          sinh_mau.py, trong_so.py
│   ├── danh_gia\     gia_thuyet.py, thong_ke.py, trong_so_hoa_von.py, ho_tro.py, mo_phong.py, khong_gian.py, hoi_quy.py
│   └── hinh\         kieu_hinh.py (quy chuẩn chung) + một tệp cho mỗi hình
├── tests\            10 phép kiểm pytest
├── notebooks\        01_du_lieu … 12_mo_phong (chỉ gọi hàm trong src, không chứa logic)
├── outputs\
│   ├── bang\         mỗi bảng một tệp CSV + một tệp .md
│   ├── hinh\         PNG 300 dpi + CSV dữ liệu vẽ
│   └── log\          thời gian chạy, phiên bản thư viện, mã băm git
├── requirements.txt  ghim phiên bản
└── chay_tat_ca.py    chạy toàn bộ bằng một lệnh, theo thứ tự giai đoạn
```

**Quy tắc commit:** mỗi bước có đầu ra thì commit kèm thông điệp dạng `[E3] S2 thu Tu: F, A, B`. Không commit dữ liệu thô lớn; ghi mã băm SHA-256 vào `outputs\bang_bam.csv`.

## III.1 Giai đoạn A. Dữ liệu

| Bước | Lệnh / tệp | Việc làm chi tiết | Đầu ra | Điều kiện đạt | Nếu không đạt |
|---|---|---|---|---|---|
| A1 | `src\du_lieu\doc_ebms.py` | Đọc JSON eBMS đã lưu (09/10/2026). Không gọi API | `interim\tuyen.parquet`, `chieu.parquet`, `lich.parquet`, `chuyen.parquet`, `tram.parquet` | 181 tuyến, 338 chiều, 368 lịch, 21.570 chuyến, 5.906 trạm | Dừng. So mã băm tệp thô với bản cũ |
| A2 | `lam_sach.py` | Gắn nhãn 12 loại vấn đề (trạm ngưng, lịch chồng, giá lệch, điểm trùng…). Không xóa dữ liệu gốc; lọc khi xuất | `outputs\bang\B_van_de_du_lieu.csv` | Đủ 12 loại, số lượng khớp bản cũ | Ghi khác biệt vào nhật ký |
| A3 | `noi_suy.py` | Nội suy giờ trạm giữa theo quãng đường dọc shape (cách C). Chạy thêm cách A (đều theo số trạm), B (theo đường thẳng) để so | `stop_times.txt`; bảng lệch giữa ba cách | Giờ không giảm dọc chuyến; tốc độ đoạn trong 8–60 km/h | Liệt kê chuyến vi phạm, sửa shape |
| A4 | `dong_goi_gtfs.py` | Xuất GTFS | `data\gtfs\*.txt` | 166 tuyến, 5.870 trạm, 20.366 chuyến | Dừng |
| A5 | GTFS validator (MobilityData) | Chạy bản dòng lệnh (Java) | `outputs\gtfs_validator\report.html` | 0 lỗi ERROR; mỗi WARNING có giải thích | Sửa, chạy lại |
| A6 | `mang_di_bo.py` | Tải mạng đi bộ OSM (OSMnx), gắn trạm vào cạnh gần nhất, tính khoảng cách đường phố giữa các trạm trong 500 m (và 800 m cho độ nhạy) | `processed\mang_di_bo.npz` | 5.870 trạm gắn được; độ lệch chiếu trung vị ≈ 6,4 m | Kiểm trạm chiếu xa > 100 m bằng tay |
| A7 | `lich_ngay.py` | Dựng lịch chạy cho 5 loại ngày | `lich_chay_{T2,T4,T6,T7,CN}.npz` | Số tuyến, số chuyến lệch so với thứ Tư khớp bảng 2.3 của bản 2 | Dừng |
| A8 | `tu_dien.py` | Từ điển dữ liệu + bảng băm | `tu_dien_du_lieu.md`, `bang_bam.csv` | — | — |

## III.2 Giai đoạn B. Khám phá dữ liệu

Sinh 9 hình H4.1–H4.9 (Phần IV). Mỗi hình chạy bằng `python -m src.hinh.H4_x`. Sau khi sinh, **mở từng ảnh xem lại** theo danh sách kiểm ở IV.1.

## III.3 Giai đoạn C. Thuật toán và tính đúng

| Bước | Việc | Điều kiện đạt |
|---|---|---|
| C1 | Đưa code thuật toán sang `src\dinh_tuyen\`. Bỏ mọi đường dẫn cứng | Import được, không lỗi |
| C2 | 10 phép kiểm `pytest` (danh sách giữ như bản 2, mục C4) | Tất cả qua. Lưu `outputs\log\pytest.txt` |
| C3 | `chi_phi.py`: hàm chọn min C trên tập Pareto, có và không có chặn Ω | Kiểm bằng tay 5 cặp: kết quả bằng chọn thủ công |
| C4 **[Mới]** | Phép kiểm thứ 11: với m_chờ = 1, min C trên tập Pareto bằng min C khi chạy Dijkstra trên đồ thị với chi phí C (100 cặp) | 0 ca sai. Đây là bằng chứng cho lập luận ở I.3.1 |
| C5 **[Mới]** | `ho_tro.py`: kiểm điểm có hỗ trợ bằng `linprog`; phép kiểm thứ 12 trên ví dụ dựng tay (một điểm lõm biết trước) | Phát hiện đúng điểm lõm |

## III.4 Giai đoạn D. Giao thức và mẫu

| Bước | Việc chi tiết | Đầu ra |
|---|---|---|
| D0 | Viết `giao_thuc_v2.json` gồm: mẫu (2.1, 2.2 bản 2); lịch (2.3); lưới định nghĩa + quy tắc chọn (2.4); K1, K2, K4, P3 (2.5); **mới:** lưới 108 bộ (I.3.3), H-R1 và mô hình nhiễu X2 (II.3), danh sách biến X4, quy tắc ô < 10 cặp ở X3. **Commit trước mọi bước sau** | Mã băm commit |
| D1 | `sinh_mau.py` sinh S1 (hạt giống 20261121), S2 (20261122), mẫu phụ | `truy_van_S1.csv`, `truy_van_S2.csv`, `truy_van_phu_*.csv` |
| D2 | Kiểm: không trùng dự án cũ (so với danh sách cặp cũ nếu bạn chép sang), không trùng nhau, 400 cặp mỗi tầng, 80 cặp mỗi khung giờ mỗi tầng | `bang\D_kiem_mau.csv` |
| D3 | `trong_so.py`: 1 triệu cặp ngẫu nhiên → tỷ lệ tầng N_h/N → trọng số hậu phân tầng; trọng số nhu cầu | `trong_so.csv` |

## III.5 Giai đoạn E. Thực nghiệm

| Bước | Mẫu | Việc | Thời gian |
|---|---|---|---|
| E1 | S1, thứ Tư | McRAPTOR đầy đủ, lưu tập Pareto (parquet, mỗi dòng một hành trình: mã cặp, T, K, W, thời gian chờ, danh sách chặng) | 20–25 phút |
| E2 | S1 | Lưới 361 định nghĩa → quy tắc chọn → **commit `dinh_nghia_chot.json`** | vài phút |
| E3 | S2, thứ Tư | McRAPTOR đầy đủ, lưu tập Pareto; F, A, B theo định nghĩa chốt | 20–25 phút |
| E4 | S2, 4 lịch còn lại | Như E3 | ~1,5 giờ (qua đêm) |
| E5 | S2, 100 cặp mỗi tầng | 13 cấu hình độ nhạy: v ∈ {1,0; 1,2}; bán kính ∈ {300; 800}; đệm ∈ {60; 180; 300}; sàn ∈ {0; 10; 20 phút}; đường thẳng thay đường phố; tắt quay đầu | 1,5–2 giờ (qua đêm) |
| E6 | S2 | Hàm ứng dụng trên toàn S2: trùng bản đầy đủ không, thời gian ms | ~5 phút |
| E7 | 260 cặp S2 | Tốc độ 11 thuật toán, mỗi truy vấn chạy 3 lần lấy trung vị, ghi cấu hình máy | ~1 giờ (qua đêm) |
| E8 | S2 | 108 bộ × {không chặn, có chặn}; lưới mịn 50 × 50 cho bản đồ vùng trọng số | vài phút |
| E8b | 300 cặp S2 | (Tùy chọn) m_chờ ∈ {1,5; 2,0} bằng tìm kiếm chi phí tổng quát thật (lưu thời gian chờ trong nhãn) | ~30 phút |
| E9 | Mẫu phụ | Tọa độ, vùng ven, liên tỉnh | ~30 phút |
| E10 | 30 cặp | Google Maps: ghi bằng biểu mẫu, chụp màn hình, ghi giờ tra | 2–3 giờ làm tay |
| E11 | 20–30 lượt | Thực địa: 5 tuyến, mỗi tuyến 4–6 trạm; ghi giờ xe tới bằng điện thoại (ảnh có dấu thời gian); chỉ quan sát xe, không thu thông tin cá nhân | nửa ngày |
| **E12 [Mới]** | 300 cặp S2 | X2: mô phỏng Monte Carlo, 4 kịch bản × 200 lịch nhiễu | < 1 giờ |
| E12b | 200 cặp S2 | (Tùy chọn) chạy lại McRAPTOR trên 20 lịch nhiễu | qua đêm |

## III.6 Giai đoạn F. Đánh giá (mỗi bước ra bảng và hình cụ thể ở Phần IV)

| Bước | Phân tích | Phương pháp | Ra |
|---|---|---|---|
| F1 | K1, K2, K4 trên S2 thứ Tư | Nhị thức chính xác; kiểm định dấu; Clopper–Pearson (kèm Wilson ở phụ lục); Holm; KTC đồng thời 98,33% | Bảng 7.3, H7.6 |
| F2 | P3 | Tách nhóm T* ≤ 900 s | Bảng 7.4 |
| F3 | S1 so với S2 | Bảng cạnh nhau | Bảng 7.2 |
| F4 | Trọng số mẫu | K1, K2 theo 3 cách | Bảng 7.10 |
| F5 | Theo ngày | Cochran's Q (K1), Friedman (W_A − W_B), hậu kiểm McNemar / Wilcoxon + Holm | H7.12 |
| F6 | So ghép F, A, B | Wilcoxon + rank-biserial r + Holm trên T, K, W | Bảng 7.5, H7.8 |
| F7 | Tốc độ | Friedman + Kendall W; hậu kiểm Wilcoxon + Holm; biểu đồ chênh lệch tới hạn (Demšar 2006) | H7.2, H7.3 |
| F8 | T5 đối chứng trọng số | 108 bộ, có/không chặn | H7.11, Bảng 7.6 |
| **F8b [Mới]** | X1 trọng số hòa vốn | ECDF P*, m* | H7.9 |
| **F8c [Mới]** | X1 điểm có hỗ trợ | Tỷ lệ A, B không hỗ trợ theo tầng, KTC Clopper–Pearson | H7.10 |
| F9 | T7 thực địa, Google Maps | Trung vị, P90 sai số, KTC bootstrap 2.000 lần | H7.17, H7.18 |
| F10 | Độ nhạy | Forest plot K1, K2, K4 qua 13 cấu hình + 5 ngày | H7.13 |
| **F12 [Mới]** | X2 mô phỏng | H-R1: Wilcoxon một phía p_A < p_F; độ trễ thực tế | H7.16 |
| **F13 [Mới]** | X3 không gian | Bản đồ lục giác, Moran's I | H7.14 |
| **F14 [Mới]** | X4 hồi quy | OR + KTC; AUC, hiệu chuẩn trên S2 | H7.15 |
| F11 | Đối chiếu số liệu | Mọi con số trong bài trỏ được tới một tệp ở `outputs\` | Danh sách kiểm |

## III.7 Lịch làm việc đến ngày nộp

| Ngày | Việc | Qua đêm |
|---|---|---|
| **1** (21/11) | Thư mục mới, git, requirements. A1–A8. Giai đoạn B. C1–C5. **Viết và commit Giao thức v2 (D0)**. D1–D3 | — |
| **2** (22/11) | E1 → E2 (**commit định nghĩa chốt**) → E3. F1–F3. E6, E8, E9 | E4, E5, E7 |
| **3** (23/11) | F4–F8c, F10. E10 Google Maps | E12b (nếu làm) |
| **4** (24/11) | E11 thực địa (buổi sáng giờ cao điểm). E12 + F12 (Monte Carlo, dùng sai số thực địa cho kịch bản 4) | — |
| **5** (25/11) | F13 không gian, F14 hồi quy. F9, F11. Rà toàn bộ hình theo IV.1 | — |
| 6–9 (26–29/11) | Viết Chương 1–8 theo bản đồ lập luận; nhật ký tìm tài liệu; phụ lục | — |
| 10 (30/11) | Tự phản biện: trả lời 24 câu hỏi ở Phần V thành tiếng, sửa chỗ còn yếu | — |
| 11–14 (1–4/12) | Web (giai đoạn H) | — |
| 15 (5/12) | Kiểm cổng nghiệm thu, đối chiếu số liệu lần cuối, nộp | — |
| 6–22/12 | Slide, tập bảo vệ | — |

**Nếu thiếu thời gian, bỏ theo thứ tự:** E12b → E8b → X4 → E9 (dùng kết quả cũ, ghi rõ) → E10 rút còn 15 cặp.
**Không bỏ:** Giao thức v2 + commit, S1/S2 tách biệt, F1, pytest, validator, X1.

---

# PHẦN IV. DANH MỤC HÌNH VÀ BẢNG KẾT QUẢ

## IV.1 Quy chuẩn chung cho mọi hình

- Thư viện: matplotlib (+ geopandas cho bản đồ). Một tệp `src\hinh\kieu_hinh.py` đặt phông, cỡ chữ, màu, kích thước chung.
- Kích thước: rộng 16 cm (cả trang) hoặc 8 cm (nửa trang); xuất PNG 300 dpi và PDF.
- Màu: bảng Okabe–Ito (thân thiện với người mù màu). Gán cố định: **F = xanh dương, A = cam, B = xanh lá** trong mọi hình để người đọc không phải tra lại.
- Mỗi hình **một thông điệp**. Tiêu đề hình nói kết luận, không nói tên biến. Ví dụ: "B bớt đi bộ ở đa số cặp, nhiều nhất ở cặp xa" thay cho "Phân bố W_A − W_B".
- Chú thích dưới hình theo mẫu: *"Hình 7.x. [Kết luận]. Mẫu S2, thứ Tư 14/10/2026, n = … cặp có hành trình. Đường đứt: ngưỡng … Nguồn: tính toán của nhóm tác giả từ dữ liệu eBMS."*
- Luôn ghi n. Có KTC thì vẽ thanh KTC, ghi mức (95% hoặc 98,33%).
- Mỗi hình lưu kèm CSV dữ liệu đã vẽ, để hội đồng hỏi số nào cũng tra được.
- **Danh sách kiểm sau khi vẽ:** chữ đọc được khi in A4; trục có đơn vị; không có nhãn chồng nhau; màu F/A/B đúng quy ước; số trong hình khớp số trong bảng.

## IV.2 Chương 4: Dữ liệu (giai đoạn B)

| Mã | Câu hỏi | Dữ liệu | Kiểu biểu đồ | Trục / mã hóa | Ghi chú |
|---|---|---|---|---|---|
| H4.1 | Mạng lưới trông thế nào? | GTFS, shape | Bản đồ | Tuyến tô theo nhóm (nội đô, mở rộng, liên tỉnh); trạm là chấm nhỏ | Bản đồ nền mờ; thước tỷ lệ; hướng bắc |
| H4.2 | Chờ xe mất bao lâu? | Giãn cách chuyến theo tuyến, khung giờ | Hộp (boxplot) | x: 5 khung giờ; y: giãn cách (phút, thang log) | Ghi số tuyến mỗi hộp |
| H4.3 | Tối muộn còn bao nhiêu tuyến chạy? | Lịch 5 loại ngày | Đường | x: giờ trong ngày; y: số tuyến đang chạy; 5 đường cho 5 loại ngày | Giải thích vì sao 21:00 ít hành trình |
| H4.4 | Các ngày khác nhau ở đâu? | So lịch với thứ Tư | Bảng nhiệt | Hàng: tuyến có khác biệt; cột: 5 loại ngày; màu: số chuyến lệch | Kèm bảng số 2.3 |
| H4.5 | Vì sao đi bộ phải đo theo đường phố? | Cặp trạm trong 800 m | Biểu đồ tán xạ + histogram | x: đường thẳng; y: đường phố; đường y = x; histogram hệ số đường vòng | Báo trung vị, P90 hệ số đường vòng |
| H4.6 | Ba cách nội suy khác nhau bao nhiêu? | Giờ trạm giữa theo A, B, C | ECDF | x: chênh lệch so với cách C (phút) | Đường dọc tại 1 và 3 phút |
| H4.7 | Làm sạch bỏ đi bao nhiêu? | Bảng vấn đề dữ liệu | Thác nước (waterfall) | Từ 5.906 trạm thô xuống 5.870; tương tự cho chuyến | Mỗi bậc ghi loại vấn đề |
| H4.8 | Mẫu khác quần thể thế nào? | 1 triệu cặp ngẫu nhiên, S1, S2 | Histogram chồng | x: khoảng cách (km, log); mật độ quần thể so với mẫu; vạch 5 và 15 km | Lý do cần trọng số hậu phân tầng |
| H4.9 | Mẫu có phủ khắp thành phố không? | Trạm đi S1, S2 | Bản đồ chấm | Hai màu cho S1, S2 | Thêm ranh vùng ven |

## IV.3 Chương 5: Giải pháp

| Mã | Câu hỏi | Dữ liệu | Kiểu | Mã hóa |
|---|---|---|---|---|
| H5.1 | F, A, B nằm ở đâu trong tập Pareto? | Một cặp minh họa có A ≠ B | Tán xạ hai chiều | x: T (phút); y: W (m); màu hoặc hình dạng: K; vùng tô: Ω; đánh dấu F, A, B; đường dọc T* và T* + max(25%, 15 phút) |
| H5.2 | Quy trình tính F, A, B | — | Sơ đồ khối | McRAPTOR → Pareto → Ω → lexmin |
| H5.3 | Bộ trọng số nào chọn ra phương án nào? | Cùng cặp ở H5.1 | Bản đồ vùng | x: m_đb; y: P (phút); màu: phương án tối ưu theo C; đánh dấu OTP, Madrid. Nếu B không hỗ trợ thì không có vùng màu của B, nói rõ trong chú thích |
| H5.4 | Quay đầu vô ích trông thế nào? | Một ví dụ thật | Bản đồ nhỏ | Hai hành trình trước và sau quy tắc |

## IV.4 Chương 7: Đánh giá

| Mã | Tính chất | Câu hỏi | Kiểu | Trục / mã hóa | Ghi chú |
|---|---|---|---|---|---|
| Bảng 7.1 | T1 | Có ca sai nào không? | Bảng | 12 phép kiểm × số ca × số sai | — |
| H7.2 | T2 | Thuật toán nào nhanh? | ECDF | x: ms (log); y: tỷ lệ truy vấn; 11 đường; vạch 300 ms, 1 s | n = 260 |
| H7.3 | T2 | Khác biệt có ý nghĩa không? | Biểu đồ chênh lệch tới hạn | Thứ hạng trung bình; nối các thuật toán không khác biệt | Kèm Friedman, Kendall W |
| H7.4 | Chọn định nghĩa (S1) | Định nghĩa nào đạt quy tắc? | Bảng nhiệt nhiều ô | Ô: tỷ lệ K4; hàng: bậc đi bộ; cột: chuyến thêm; mỗi bảng con một cách phân xử; viền đậm ô được chọn | Ghi rõ "mẫu chỉnh tham số S1" |
| H7.5 | Đánh đổi theo mức nới (S1) | Nới nhiều thì được gì, mất gì? | Đường, 3 bảng con | x: mức nới (0–100%); y: % A ≠ B; trung vị W_A − W_B; % chậm gấp đôi | Vạch 25% |
| **H7.6** | **T3, T4 (kết quả chính)** | **K1, K2, K4 có đạt không?** | Điểm + KTC | Ba bảng con, mỗi giả thuyết một bảng; điểm ước lượng; thanh KTC đồng thời 98,33%; đường đứt là ngưỡng | Hình quan trọng nhất; ghi p sau Holm |
| H7.7 | T3 | B bớt đi bộ bao nhiêu? | Histogram/ECDF, 3 bảng con theo tầng | x: W_A − W_B (m); vạch 50 m; ghi trung vị | Chỉ cặp có hành trình |
| H7.8 | T3 | Đổi lại B mất gì? | Biểu đồ chênh lệch ghép cặp | Ba cột ΔT, ΔK, ΔW của A và B so với F; hộp + điểm mờ | Kèm r rank-biserial |
| **H7.9** | T5 (X1) | Ai thì nên chọn B? | ECDF | x: P* (phút); y: tỷ lệ cặp; dải tô OTP 10, Madrid 15,2–17,7, Currie 5–50 | Hình trả lời "vì sao trọng số" |
| **H7.10** | T5 (X1) | Gộp trọng số có tìm ra A, B không? | Cột chồng | Theo tầng: % A, B có hỗ trợ / không hỗ trợ; KTC | Kèm câu lý thuyết Marler & Arora |
| H7.11 | T5 | Ở bộ trọng số nào chi phí tổng quát cho ra B? | Bản đồ nhiệt | x: m_đb; y: P; màu: % cặp đạt bậc đi bộ của B; hai bảng con: không chặn / có chặn; đánh dấu OTP, Madrid | — |
| H7.12 | T6 | Kết luận có giữ qua các ngày? | Điểm + KTC | x: 5 loại ngày; y: K1 và trung vị W_A − W_B (hai bảng con) | Kèm Cochran's Q, Friedman |
| H7.13 | T6 | Kết luận có giữ khi đổi tham số? | Forest plot | Hàng: 13 cấu hình; cột: K1, K2, K4; vạch ngưỡng | Hàng gốc in đậm |
| **H7.14** | X3 | Ở đâu B có ích? | Bản đồ lục giác, 2 bảng con | Màu: % A ≠ B; trung vị W_A − W_B; ô < 10 cặp tô xám | Ghi Moran's I |
| **H7.15** | X4 | Đặc điểm nào làm A khác B? | Forest plot OR | Mỗi biến một hàng; OR + KTC 95%; thang log; vạch OR = 1 | Kèm AUC và hình hiệu chuẩn nhỏ |
| **H7.16** | X2 | Phương án nào dễ lỡ nối? | Điểm + KTC, 2 bảng con | (a) x: kịch bản σ; y: tỷ lệ lỡ nối; 3 màu F/A/B. (b) ECDF độ trễ thực tế ở kịch bản thực địa | Ghi rõ kịch bản giả định và kịch bản hiệu chỉnh |
| H7.17 | T7 | Giờ nội suy lệch giờ thật bao nhiêu? | Tán xạ + hộp | x: giờ nội suy; y: giờ quan sát; đường y = x; hộp sai số theo tuyến | n nhỏ: ghi rõ |
| H7.18 | T7 | Khác Google Maps bao nhiêu? | Chênh lệch ghép cặp | ΔT, ΔK, ΔW giữa F và Google | n = 30 |
| H7.19 | Phụ | Kết quả theo giờ xuất phát | Điểm + KTC | x: 5 khung giờ; y: K1 | — |

**Bảng trong Chương 7:**

| Bảng | Nội dung |
|---|---|
| 7.1 | Kết quả 12 phép kiểm đúng đắn |
| 7.2 | S1 và S2 cạnh nhau: số cặp, tỷ lệ có hành trình, K1, K2, K4 |
| 7.3 | **Kết quả xác nhận K1, K2, K4**: ước lượng, KTC đồng thời, p, p sau Holm, Đạt/Không đạt |
| 7.4 | P3: tỷ lệ chậm gấp đôi trong nhóm T* ≤ 900 s và T* > 900 s (nhóm sau phải là 0) |
| 7.5 | So ghép F, A, B: trung vị chênh lệch, r, p sau Holm |
| 7.6 | Đối chứng chi phí tổng quát: mặc định OTP, Madrid, tốt nhất trong lưới; có và không chặn |
| 7.7 | Tỷ lệ điểm không hỗ trợ (X1) |
| 7.8 | Mô phỏng X2: tỷ lệ lỡ nối, độ trễ trung vị và P90 theo phương án, kịch bản |
| 7.9 | Hồi quy X4: OR, KTC, AUC S1 và S2 |
| 7.10 | K1, K2 theo 3 cách trọng số mẫu |
| 7.11 | Sai số thực địa, Google Maps |

## IV.5 Thứ tự đưa hình vào slide bảo vệ (khoảng 12 hình)

H4.1 → H4.3 → H5.1 → H7.6 → H7.7 → H7.8 → H7.9 → H7.10 → H7.11 → H7.16 → H7.14 → H7.13. Mạch kể: mạng lưới → bài toán → định nghĩa → kết quả chính → đánh đổi → vì sao không dùng trọng số → độ tin cậy dưới độ trễ → ở đâu có ích → kết luận bền.

---

# PHẦN V. 24 CÂU HỘI ĐỒNG DỄ HỎI VÀ CHỖ LẤY CÂU TRẢ LỜI

| # | Câu hỏi | Trả lời ngắn | Bằng chứng |
|---|---|---|---|
| 1 | Sao dùng trọng số đó? | Định nghĩa A, B không dùng trọng số; trọng số chỉ ở đối chứng, lấy theo OTP và tài liệu, quét 108 bộ | I.1, H7.11 |
| 2 | Sao không gộp trọng số cho đơn giản như OTP? | Có những phương án không bộ trọng số nào chọn ra được (điểm không hỗ trợ) | H7.10, Marler & Arora |
| 3 | Vậy hành khách nào nên chọn B? | Người có mức ngại chuyển tuyến dưới P*; phân bố P* so với tài liệu | H7.9 |
| 4 | Sao nới 25%? | Quyết định thiết kế; có đường đánh đổi; người dùng chọn được | H7.5 |
| 5 | Sao sàn 15 phút? | Không sàn thì chuyến ngắn không có lựa chọn; P3 chứng minh giới hạn rủi ro | Bảng 7.4 |
| 6 | Sao bậc 100 m, sao +2 chuyến? | Chọn theo quy tắc ghi trước trên S1, commit trước khi chạy S2 | H7.4, git log |
| 7 | Sao ngưỡng 50 m? | Bảo thủ: thấp hơn phạt chuyển tuyến của tài liệu 4–40 lần; có độ nhạy | I.5 |
| 8 | Sao tốc độ 1,33 m/s, bán kính 500 m? | Mặc định OTP; El-Geneidy 2014; Knoblauch 1996; độ nhạy | H7.13 |
| 9 | Sao 1.200 cặp, sao phân tầng? | Tính cỡ mẫu cho K4 (cận trên < 5%); khoảng cách chi phối kết quả | Bản 2, mục 2.2 |
| 10 | Mẫu phân tầng thì suy ra thành phố được không? | Trọng số hậu phân tầng và nhu cầu; kết luận không đổi chiều | Bảng 7.10 |
| 11 | Sao chọn thứ Tư? | Đại diện ngày thường; quy tắc ghi trước; đã chạy cả 5 loại ngày | H7.12 |
| 12 | Dữ liệu nội suy thì tin được không? | Validator, thực địa, mô phỏng độ trễ | H7.17, H7.16 |
| 13 | Xe trễ thì phương án còn đúng không? | Mô phỏng Monte Carlo: A lỡ nối ít hơn F bao nhiêu | H7.16 |
| 14 | Có tối ưu tham số trên chính tập kiểm không? | Không. S1 chỉnh, S2 xác nhận, commit theo thứ tự | git log, Phụ lục |
| 15 | Mới ở đâu? | M1–M7, tách rõ phần dùng lại | II.5 |
| 16 | Khác BusMap, Google Maps chỗ nào? | Công bố quy tắc, định nghĩa hình thức, kiểm chứng thống kê; so Google 30 cặp | H7.18 |
| 17 | Sao không dùng học máy? | Bài toán là tối ưu chính xác trên lịch; học máy dùng ở phần giải thích (X4) | H7.15 |
| 18 | Có hỏi người dùng không? | Không; nêu là hạn chế. Bù bằng trọng số hòa vốn: cho thấy với mức ưa thích nào thì phương án nào hợp lý, không áp một ý thích chung cho mọi người | H7.9, Chương 8 |
| 19 | Thuật toán đúng không? | 12 phép kiểm, 0 ca sai so với Dijkstra viết độc lập | Bảng 7.1 |
| 20 | Chạy lại được không? | Một lệnh `python chay_tat_ca.py`; mã băm dữ liệu; ghim phiên bản | Chương 6 |
| 21 | Sao không dùng cơ sở dữ liệu? | Dữ liệu lưu theo mô hình quan hệ (GTFS, có ERD); khi chạy chuyển sang mảng vì RAPTOR cần tốc độ; web chưa có dữ liệu người dùng | VIII.5, Chương 4 |
| 22 | Các cặp trạm có độc lập không? | Không hoàn toàn; đã kiểm bằng bootstrap theo cụm trạm đi | VIII.2 |
| 23 | Thành phần nào của thuật toán quan trọng nhất? | Bảng loại bỏ: tắt từng thành phần | Bảng 7.12 |
| 24 | Dữ liệu tốt đến đâu? | Bảng 5 chiều chất lượng + validator + thực địa | VIII.3 |

---

# PHẦN VI. CỔNG NGHIỆM THU TRƯỚC KHI LÀM WEB

- [ ] `F:\Luan van new` không bị thay đổi
- [ ] A1–A4 khớp số liệu bản cũ; validator 0 lỗi ERROR
- [ ] 12 phép kiểm `pytest` qua hết
- [ ] `git log` đúng thứ tự: Giao thức v2 → S1 → định nghĩa chốt → kết quả S2
- [ ] Bảng 7.3 có KTC đồng thời và Holm; Bảng 7.4 có chứng minh P3
- [ ] X1 xong: H7.9, H7.10, H7.11
- [ ] T6 có 13 cấu hình và 5 ngày
- [ ] X2 có ít nhất kịch bản giả định; kịch bản thực địa nếu có E11
- [ ] Mọi hình qua danh sách kiểm IV.1
- [ ] Nhật ký tìm tài liệu cho câu "chưa có nghiên cứu nào…"
- [ ] Mọi con số ở Tóm tắt, Chương 7, Chương 8 trỏ được tới `outputs\`
- [ ] Mọi tài liệu đánh dấu [Cần kiểm] đã đọc bản gốc hoặc đã bỏ
- [ ] Bảng chất lượng dữ liệu 5 chiều, sơ đồ dòng dữ liệu, ERD
- [ ] Bảng loại bỏ (ablation), bootstrap theo cụm, mục đe dọa tính hợp lệ
- [ ] Đủ 20 điểm ở Phần IX đã xử lý hoặc ghi lý do không xử lý
- [ ] `kiem_so_lieu.py` báo 0 số lệch

---

# PHẦN VII. NẾU KẾT QUẢ KHÔNG NHƯ MONG ĐỢI

| Tình huống | Cách viết |
|---|---|
| K4 trên S2 > 5% | Báo không đạt; phân tích cặp vi phạm; nêu cách phân xử khác là hướng sửa. Không đổi định nghĩa trên S2 |
| Hầu hết P* < 10 phút | B là lựa chọn cho nhóm ngại đi bộ, không phải mặc định. Đổi cách giới thiệu B trong ứng dụng |
| Hầu hết A, B đều có hỗ trợ | M2 yếu đi: gộp trọng số tìm được, nhưng cần biết trước trọng số. Lợi thế còn lại là công bố quy tắc và giới hạn Ω |
| A không lỡ nối ít hơn F (H-R1 không đạt) | Báo đúng; thảo luận vì sao (ví dụ A đi tuyến tần suất thấp) |
| Không có cụm không gian (Moran's I không có ý nghĩa) | Báo là lợi ích của B phân bố đều, không tập trung |
| Kết luận đổi chiều ở thứ Bảy, Chủ nhật | Giới hạn kết luận cho ngày thường |
| Sai số thực địa P90 > 10 phút | Kết luận chỉ là tương đối giữa các phương án; ưu tiên hiệu chỉnh thời gian chạy trong hướng phát triển |

---

# PHẦN VIII. PHẦN CÒN THIẾU, DASHBOARD VÀ CƠ SỞ DỮ LIỆU

## VIII.1 Đánh giá thuật toán: đã có gì, thêm gì

**Đã có:** T1 tính đúng (12 phép kiểm, so với Dijkstra viết độc lập), T2 tốc độ (11 thuật toán, Friedman + Kendall W). Phần này đủ chắc.

**Thêm (ít công, hội đồng hay hỏi):**

| Mã | Việc | Cách làm | Ra | Công sức |
|---|---|---|---|---|
| AL1 | **Phân tích loại bỏ (ablation)**: mỗi thành phần đóng góp bao nhiêu | Tắt lần lượt: giới hạn Ω, cắt tỉa cận dưới, quy tắc quay đầu, hàm hai giai đoạn. Đo ms, số nhãn, số vòng, và F, A, B có đổi không. Nếu 11 thuật toán ở E7 đã gồm các biến thể này thì chỉ cần trình bày lại thành bảng loại bỏ | Bảng 7.12 | dùng lại E7 |
| AL2 | **Khả năng mở rộng** | Thời gian truy vấn theo khoảng cách, theo kích thước tập Pareto, theo số vòng; bộ nhớ; thời gian tiền xử lý | H7.20 (tán xạ ms theo kích thước tập Pareto, thang log, tô màu theo tầng) | dùng lại E3, E7 |
| AL3 | **Phân bố kích thước tập Pareto** | Histogram số hành trình Pareto mỗi cặp, theo tầng | H7.21 | vài phút |
| AL4 | **Phân tích ca điển hình và ca lỗi** | 10 cặp W_A − W_B lớn nhất; 10 cặp truy vấn chậm nhất; mọi cặp vi phạm K4. Vẽ 3–4 cặp lên bản đồ, nhận xét vì sao | H7.22 + đoạn thảo luận | ½ buổi |
| AL5 | **Độ phức tạp lý thuyết** | Viết độ phức tạp RAPTOR theo số vòng, số tuyến, số chuyển; McRAPTOR thêm kích thước túi nhãn. Trích [12] | Chương 5 | viết |

## VIII.2 Kiểm định: đã ổn, cần thêm bốn điểm

Thiết kế hiện tại (ghi trước, tách S1/S2, Holm, KTC đồng thời, độ lớn hiệu ứng) đã tốt hơn mức thường gặp ở khóa luận đại học [Ý kiến]. Bốn điểm còn hở:

1. **Quan sát không hoàn toàn độc lập.** Một trạm đi có thể xuất hiện ở nhiều cặp và nhiều khung giờ. Thêm **bootstrap theo cụm trạm đi** (lấy lại theo trạm, không theo cặp) như kiểm tra độ bền cho K1, K2, K4. KTC rộng hơn một chút là bình thường; nếu kết luận vẫn giữ thì ghi vào bài.
2. **Kiểm tra giả định của phép kiểm.** Wilcoxon dấu hạng giả định phân bố hiệu gần đối xứng. Vẽ histogram hiệu trước khi dùng; nếu lệch nhiều thì dựa vào kiểm định dấu (K2 đã dùng kiểm định dấu, đúng hướng).
3. **Ý nghĩa thực tế cạnh ý nghĩa thống kê.** Với ~1.000 cặp, chênh lệch rất nhỏ cũng có p < 0,05. Mỗi kết quả ghi thêm một câu "chênh lệch này tương đương bao nhiêu giây đi bộ, bao nhiêu phút".
4. **Mục "Các mối đe dọa đến tính hợp lệ"** trong Chương 7 (dạng bảng):

| Loại | Đe dọa | Đã xử lý bằng |
|---|---|---|
| Nội tại | Chỉnh tham số theo kết quả | S1/S2, commit trước |
| Nội tại | Lỗi cài đặt | 12 phép kiểm, Dijkstra độc lập |
| Cấu trúc (construct) | "Ít đi bộ" có thật là điều người dùng muốn? | Trọng số hòa vốn X1; nêu là hạn chế |
| Cấu trúc | Lịch nội suy khác thực tế | Thực địa E11, mô phỏng X2 |
| Ngoại suy | Mẫu theo mạng lưới, không theo nhu cầu | Trọng số hậu phân tầng và nhu cầu |
| Ngoại suy | Chỉ một đợt dữ liệu (09/10/2026) | Nêu là hạn chế |
| Kết luận thống kê | Nhiều phép kiểm | Holm, KTC đồng thời |
| Kết luận thống kê | Quan sát phụ thuộc theo trạm | Bootstrap theo cụm |

## VIII.3 Dữ liệu: thêm ba thứ

1. **Bảng chất lượng dữ liệu theo 5 chiều** (bước A9, Chương 4):

| Chiều | Chỉ số | Cách đo |
|---|---|---|
| Hợp lệ | Số lỗi ERROR, WARNING | GTFS validator (A5) |
| Đầy đủ | % chuyến có shape; % trạm có tọa độ; % tuyến có lịch | Đếm trong A2–A4 |
| Nhất quán | Giờ không giảm dọc chuyến; tốc độ đoạn trong 8–60 km/h; trạm hai chiều khớp nhau | A3 |
| Chính xác | Sai số giờ nội suy so với thực tế; độ lệch chiếu trạm | E11, A6 |
| Kịp thời | Ngày tải dữ liệu, khoảng hiệu lực lịch, độ trễ so với ngày bảo vệ | A1 |

2. **Đối chiếu với nguồn ngoài:** so số tuyến, lộ trình vài tuyến tiêu biểu với trang thông tin chính thức về xe buýt TP.HCM (kiểm địa chỉ hiện hành trước khi trích) và với Google Maps (E10).
3. **Sơ đồ dòng dữ liệu** (H4.10): eBMS → bảng trung gian → GTFS → mảng cho RAPTOR → kết quả. Kèm **phiếu mô tả bộ dữ liệu** theo mẫu "Datasheets for Datasets" (Gebru và cộng sự, 2021, Communications of the ACM) [Cần kiểm]: ai tạo, từ nguồn nào, khi nào, dùng cho việc gì, không nên dùng cho việc gì. Đặt ở phụ lục.

## VIII.4 Có cần Power BI không?

**Không cần [Ý kiến].** Lý do:
- Đề tài không yêu cầu, và hội đồng chấm trên khóa luận in và slide; hình tĩnh trong bài mới là bằng chứng.
- Power BI là nơi thứ hai tính và hiển thị số liệu. Hai nơi thì dễ lệch nhau, và hội đồng bắt được một số lệch là mất điểm nặng hơn lợi ích của dashboard.
- Python đã thể hiện năng lực trực quan hóa; Power BI không thêm năng lực nào được chấm.

**Nếu muốn có phần tương tác để demo khi bảo vệ:** làm một trang **"Kết quả nghiên cứu"** ngay trong web, đọc thẳng các tệp CSV ở `outputs\`, không tính lại gì. Bộ lọc: loại ngày, khung giờ, tầng khoảng cách. Hiển thị: K1, K2 kèm KTC; bản đồ lục giác; chọn một cặp để xem F, A, B và tập Pareto. Công sức ½–1 ngày, làm ở giai đoạn H, sau cùng.

**Nếu thầy yêu cầu Power BI:** cho Power BI đọc chính các CSV trong `outputs\`, chỉ vẽ, không tạo phép tính mới.

## VIII.5 Có cần cơ sở dữ liệu không?

| Phần | Cần không | Lý do |
|---|---|---|
| Thuật toán | **Không** | RAPTOR duyệt mảng liên tục trong bộ nhớ; mỗi bước mà truy vấn CSDL thì chậm hơn rất nhiều. Dữ liệu chỉ đọc, cập nhật theo đợt bằng quy trình A |
| Web hiện tại | **Không** | Không có tài khoản, không lưu lịch sử người dùng. Chỉ cần khi thêm tài khoản, hành trình yêu thích, nhật ký truy vấn (ghi vào hướng phát triển) |
| Phân tích thực nghiệm | Tùy chọn | DuckDB (một tệp, không cần máy chủ) truy vấn thẳng tệp parquet kết quả, tiện khi phân tích. Không bắt buộc |

**Nhưng phải có thiết kế dữ liệu trong bài.** Tên đề tài là "Xây dựng hệ thống", nên hội đồng sẽ tìm phần thiết kế dữ liệu. Cách làm:
- Vẽ **sơ đồ quan hệ (ERD) của GTFS**: agency, routes, trips, stop_times, stops, calendar, shapes, transfers, kèm khóa chính, khóa ngoại. GTFS vốn là mô hình quan hệ, nên đây là thiết kế CSDL thật.
- Vẽ thêm sơ đồ các bảng kết quả (truy vấn, tập Pareto, phương án F/A/B).
- Một đoạn giải thích: dữ liệu lưu theo mô hình quan hệ (GTFS, parquet), khi chạy thì chuyển sang mảng để đạt tốc độ. Đây chính là câu trả lời khi bị hỏi "sao không dùng CSDL".

## VIII.6 Cập nhật lịch

| Ngày | Thêm việc |
|---|---|
| 1 | A9 bảng chất lượng dữ liệu; H4.10 sơ đồ dòng dữ liệu |
| 3 | AL1–AL3 (dùng lại E3, E7); bootstrap theo cụm |
| 5 | AL4 ca điển hình |
| 6–9 | Viết mục đe dọa tính hợp lệ, độ phức tạp, ERD, phiếu mô tả bộ dữ liệu |
| 11–14 | (Tùy chọn) trang "Kết quả nghiên cứu" trong web |

---

# PHẦN IX. RÀ SOÁT LẦN CUỐI: 20 ĐIỂM CẦN SỬA HOẶC LÀM RÕ

Cách đọc: mỗi điểm có **vấn đề**, **vì sao hội đồng bắt được**, **cách sửa**, **công sức**, **mức độ** (Cao: có thể làm hỏng một kết luận; Vừa: mất điểm nếu bị hỏi mà không trả lời được; Thấp: làm bài gọn hơn).
Các điểm đánh dấu **[Trước commit]** phải đưa vào `giao_thuc_v2.json` **trước** khi commit D0. Sau commit thì không sửa được nữa.

## IX.1 Thuật toán

| # | Vấn đề | Vì sao hội đồng bắt | Cách sửa | Công sức | Mức |
|---|---|---|---|---|---|
| A1 | **Mô hình đi bộ chưa phát biểu rõ.** RAPTOR gốc giả định các đoạn đi bộ có bao đóng bắc cầu (A đi được tới B, B đi được tới C thì có cạnh A tới C). Bán kính 500 m theo đường phố không có tính chất này | "Thuật toán chính xác" chỉ đúng trong một mô hình cụ thể. Nếu Dijkstra tham chiếu dùng mô hình khác (cho nối nhiều đoạn đi bộ) thì T1 so hai thứ khác nhau | Viết rõ một câu trong Chương 5: *"Giữa hai chuyến xe, hành khách đi bộ tối đa một đoạn, dài không quá 500 m theo đường phố."* Kiểm Dijkstra tham chiếu dùng đúng quy tắc này. Thêm vào mục hạn chế | 1 giờ | Cao |
| A2 | **Định nghĩa T chưa rõ**: tính từ giờ truy vấn hay từ lúc lên xe đầu tiên | Ảnh hưởng Ω, P3, so sánh với Google | Ghi: T = giờ tới − giờ truy vấn, **gồm thời gian chờ ở trạm đầu**. So Google theo cùng cách | 30 phút | Vừa |
| A3 | **W trong tập Pareto phải là giá trị chính xác**, chỉ làm tròn bậc 100 m khi chọn B. Nếu code làm tròn ngay trong quan hệ trội thì tập Pareto chỉ là xấp xỉ | "Chính xác" sẽ sai | Kiểm trong code. Thêm phép kiểm thứ 13: tập Pareto không đổi khi tắt làm tròn | 1 giờ | Cao nếu có lỗi |
| A4 | **Ngưỡng tốc độ 300 ms và 1 s chưa có nguồn** | "Sao 300 ms?" | Dẫn ngưỡng thời gian phản hồi 0,1 s / 1 s / 10 s của Nielsen (1993, *Usability Engineering*) [Cần kiểm]. 300 ms để chừa chỗ cho mạng và vẽ bản đồ trong mốc 1 s | 30 phút | Thấp |
| A5 | **Trộn "xác minh" với "thẩm định"** | Hội đồng ngành dữ liệu rất hay hỏi "đúng với cái gì?" | Trong Chương 7 tách hai mục: **Xác minh** (code đúng với mô hình: pytest, Dijkstra) và **Thẩm định** (mô hình đúng với thực tế: thực địa, Google Maps, mô phỏng trễ) | viết | Vừa |

## IX.2 Dữ liệu

| # | Vấn đề | Vì sao hội đồng bắt | Cách sửa | Công sức | Mức |
|---|---|---|---|---|---|
| D1 | **Thời gian chạy xe có đổi theo giờ không?** Nếu eBMS cho mỗi tuyến một thời gian chạy cố định thì giờ cao điểm 17:00 bị tính lạc quan | Người TP.HCM biết 17:00 kẹt xe | Bước A3b: kiểm trong dữ liệu, thời gian chạy hết tuyến có khác nhau giữa các chuyến trong ngày không. Báo kết quả trong Chương 4. Nếu không khác: dồn quan sát thực địa E11 vào 16:30–18:30; thêm kịch bản "cao điểm" trong mô phỏng X2 (trễ lớn hơn ở 06:30 và 17:00); ghi là hạn chế | 1–2 giờ | **Cao** |
| D2 | **Giờ xuất phát đúng phút (06:30, 09:00…)** trùng với giờ xe chạy tròn phút (:00, :15, :30), có thể làm kết quả nghiêng | Hiệu ứng căn lịch: kết quả phụ thuộc phút chọn | **[Trước commit]** Giờ xuất phát lấy ngẫu nhiên đều trong cửa sổ ±30 phút quanh mỗi mốc (06:00–07:00, 08:30–09:30…), hạt giống ghi trong giao thức. Báo theo cửa sổ | 30 phút | **Cao** |
| D3 | **OSM ở TP.HCM có thể thiếu hẻm**, làm đường đi bộ dài hơn thực tế | "Mạng đi bộ của em có thiếu đường không?" | Lấy 30 cặp trạm có hệ số đường vòng > 2, đối chiếu chỉ đường đi bộ của Google Maps. Báo % cặp OSM dài hơn Google > 20%. Cấu hình "đường thẳng" trong E5 là cận dưới | ½ buổi | Vừa |
| D4 | **Trọng số nhu cầu thô** (tích số chuyến qua hai trạm) | "Số chuyến đâu phải số người đi" | Tùy chọn: dân số trong 500 m quanh mỗi trạm từ lưới dân số mở WorldPop 100 m [Cần kiểm giấy phép, năm]; trọng số cặp = dân số đi × dân số đến. Không làm thì ghi rõ trọng số hiện tại chỉ là xấp xỉ | ½ ngày | Thấp |
| D5 | **Chưa phát biểu quần thể nghiên cứu** | Câu đầu tiên người làm thống kê hỏi: "kết luận áp cho ai?" | **[Trước commit]** Một câu: *"Quần thể là mọi truy vấn (trạm đi có đón khách, trạm đến có trả khách, cách nhau ≥ 1 km đường chim bay, ngoài Côn Đảo, xuất phát trong 5 cửa sổ giờ của một ngày thường) trên mạng xe buýt TP.HCM theo dữ liệu ngày 09/10/2026."* | 15 phút | Vừa |

## IX.3 Đánh giá

| # | Vấn đề | Vì sao hội đồng bắt | Cách sửa | Công sức | Mức |
|---|---|---|---|---|---|
| E1 | **K2 gần như được bảo đảm bởi cách xây dựng.** B chọn bậc đi bộ 100 m trước tiên, nên khi A ≠ B thì B thường bớt ít nhất ~100 m. Khi K1 > 50% thì trung vị W_A − W_B trên mọi cặp gần như chắc chắn > 50 m. Đây là cùng loại lỗi với K3 cũ | Hội đồng đã thấy K3 là hiển nhiên thì sẽ nhìn K2 theo cách đó | **[Trước commit]** Sửa K2 thành: *trung vị W_A − W_B **trên các cặp A ≠ B** ≥ 200 m* (hai bậc, ≈ 2,5 phút đi bộ). Cách xây dựng chỉ bảo đảm ≥ 1 bậc, nên ngưỡng 2 bậc là điều phải kiểm thật. Ghi trong bài vì sao đổi (học từ K3). Bàn với thầy trước khi commit | 30 phút | **Cao** |
| E2 | **Quy tắc chọn trên S1 có điều kiện "A trùng B ≤ 50%"**, chính là K1. Kiểm K1 trên S2 vẫn hợp lệ (S2 chưa dùng), nhưng dễ bị hỏi "em chọn định nghĩa để K1 đạt" | Nghi ngờ tự chứng minh | Báo thêm: trong 360 định nghĩa của lưới, bao nhiêu % cho K1 > 50% trên S1. Nếu đa số định nghĩa đều đạt thì K1 không phụ thuộc lựa chọn. Thêm H7.4b (cột: tỷ lệ định nghĩa đạt K1, K4) | 1 giờ | Vừa |
| E3 | **Quá nhiều phép kiểm phụ**: theo ngày, 13 cấu hình, X2, X3, X4, T5. Nếu báo p cho tất cả, hội đồng có thể nói là "câu cá p" | Lỗi hay bị bắt nhất ở ngành dữ liệu | **[Trước commit]** Phân cấp ba tầng trong giao thức: **Chính** (K1, K2, K4; Holm; quyết định Đạt/Không đạt). **Phụ, ghi trước** (H-R1 của X2; tỷ lệ điểm không hỗ trợ ở X1): báo p riêng, không gộp vào kết luận chính. **Khám phá** (theo ngày, độ nhạy, X3, X4, theo giờ): chỉ báo ước lượng và KTC, không dùng chữ "chứng minh" hay "có ý nghĩa thống kê" | 30 phút | **Cao** |
| E4 | **Mẫu số của tỷ lệ chưa rõ.** 1.200 cặp nhưng chỉ ~1.040 cặp có hành trình; chủ yếu mất ở 21:00 | "K1 tính trên bao nhiêu cặp?" | Sơ đồ luồng mẫu **H7.1** (kiểu CONSORT): 1.200 → không có hành trình (theo tầng, giờ, lý do) → phân tích. Ghi mẫu số trong mọi bảng | 1 giờ | Vừa |
| E5 | **Bằng chứng thời điểm ghi trước còn yếu.** Ngày commit git có thể sửa được | Hội đồng khó tính có thể hỏi "lấy gì chứng minh em viết giao thức trước?" | Đẩy git lên GitHub (kho riêng tư cũng được) ngay sau commit D0 và sau commit định nghĩa chốt; **và gửi email tệp giao thức kèm mã băm cho thầy** trước khi chạy S2. Email có dấu thời gian của bên thứ ba | 15 phút | Vừa |
| E6 | **Google Maps không phải đáp án đúng** | Viết "sai lệch so với Google" sẽ bị hỏi "Google đúng sao?" | Gọi là "đối chiếu với một hệ thống bên ngoài". Báo chênh lệch, giải thích nguyên nhân (dữ liệu khác nguồn, cách tính đi bộ khác), không gọi là sai số | viết | Thấp |
| E7 | **Bootstrap theo cụm** (VIII.2) cần nói cụm là gì | — | Cụm = trạm đi. Lấy lại trạm đi có hoàn lại, giữ mọi cặp của trạm đó. 2.000 lần | — | Vừa |

## IX.4 Kết quả và trình bày

| # | Vấn đề | Cách sửa | Công sức | Mức |
|---|---|---|---|---|
| R1 | **Số liệu chép tay vào bài dễ lệch** | Mọi số trong bài sinh từ một tệp `outputs\so_lieu.json` (ví dụ `"K1_S2_T4": 0.6334`). Viết `kiem_so_lieu.py`: đọc tệp .docx, tìm từng số, so với `so_lieu.json`, in danh sách lệch. Chạy trước khi nộp | ½ buổi | **Cao** |
| R2 | **Kết quả chỉ có con số** | Mỗi kết quả chính viết theo khuôn 4 phần: con số + KTC → ý nghĩa thực tế (bao nhiêu mét, phút) → so với ngưỡng hoặc tài liệu → giới hạn của kết quả | viết | Vừa |
| R3 | **Kết quả âm tính dễ bị giấu** | Mọi giả thuyết ghi trước đều có dòng trong Bảng 7.3 hoặc 7.8, kể cả khi không đạt. Không đạt thì phân tích nguyên nhân (Phần VII) | — | Vừa |

## IX.5 Lịch: Ngày 1 đang quá tải

Ngày 1 của bản 4 có A1–A9, B, C1–C5, D0–D3. Đó là khối lượng của gần hai ngày. Nếu code mới có lỗi thì cả lịch trượt. Sắp lại theo **đường găng** (việc mà chậm thì mọi việc sau chậm theo):

| Ngày | Đường găng (phải xong) | Làm song song hoặc dời được |
|---|---|---|
| 1 | A1–A4, A6, A7, C1–C2 (pytest), **D0 commit + email thầy**, D1–D2 | A5 validator, A3b (D1 ở trên): tối ngày 1 |
| 2 | E1 → E2 commit → E3 → F1 | D3 trọng số, A8, A9: chiều ngày 2 khi E3 chạy |
| 3 | F2–F8c (gồm X1), F10 | Giai đoạn B (hình Chương 4): dời sang ngày 5; C4, C5 |
| 4–5 | Như bản 4 (E11, X2, X3, X4, AL1–AL4) | — |

## IX.6 Danh sách việc phải làm **trước khi commit Giao thức v2**

- [ ] D2: cửa sổ giờ ±30 phút, ngẫu nhiên đều
- [ ] D5: câu định nghĩa quần thể
- [ ] E1: K2 mới (trên A ≠ B, ≥ 200 m), đã bàn với thầy
- [ ] E3: phân cấp chính / phụ / khám phá
- [ ] A1, A2: mô hình đi bộ, định nghĩa T
- [ ] Lưới 108 bộ, H-R1, mô hình nhiễu X2, biến X4 (đã có từ bản 3)

## IX.7 Không nên thêm gì nữa [Ý kiến]

Với kế hoạch này, rủi ro lớn nhất **không còn là thiếu phân tích**. Rủi ro lớn nhất là lỗi code, số liệu lệch giữa bài và kết quả, và trả lời lúng túng khi bị hỏi. Thời gian còn lại nên dùng cho R1 (kiểm số tự động), chạy lại toàn bộ một lần từ đầu bằng `chay_tat_ca.py`, và tập trả lời 24 câu ở Phần V. Thêm phân tích mới lúc này sẽ làm giảm chất lượng những phần đã có.

---

# TÀI LIỆU THAM KHẢO MỚI CHO PHẦN TRỌNG SỐ VÀ BỔ SUNG

Chỉ đưa vào khóa luận những tài liệu đã đọc. Các mục [Cần kiểm] phải đọc bản gốc trước.

1. Garcia-Martinez, A., Cascajo, R., Jara-Diaz, S. R., Chowdhury, S., & Monzon, A. (2018). Transfer penalties in multimodal public transport networks. *Transportation Research Part A, 114*, 52–66. [Sự thật]
2. Jara-Diaz, S., Monzon, A., Cascajo, R., & Garcia-Martinez, A. (2022). An international time equivalency of the pure transfer penalty in urban transit trips: Closing the gap. *Transport Policy, 125*, 48–55. [Sự thật]
3. Currie, G. (2005). The demand performance of bus rapid transit. *Journal of Public Transportation, 8*(1). [Cần kiểm: con số 22 phút (5–50) đang trích gián tiếp]
4. Yap, M., Wong, H., & Cats, O. (2024). Passenger valuation of interchanges in urban public transport. *Journal of Public Transportation, 26*, 100089. [Sự thật về bài; cần đọc con số]
5. Wardman, M., Chintakayala, V. P. K., & de Jong, G. (2016). Values of travel time in Europe: Review and meta-analysis. *Transportation Research Part A, 94*, 93–111. [Cần kiểm con số hệ số]
6. Marler, R. T., & Arora, J. S. (2010). The weighted sum method for multi-objective optimization: New insights. *Structural and Multidisciplinary Optimization, 41*(6), 853–862. https://doi.org/10.1007/s00158-009-0460-7 [Sự thật]
7. Miettinen, K. (1999). *Nonlinear multiobjective optimization*. Kluwer Academic. [Sự thật]
8. Ehrgott, M. (2005). *Multicriteria optimization* (2nd ed.). Springer. [Cần kiểm]
9. Brown, L. D., Cai, T. T., & DasGupta, A. (2001). Interval estimation for a binomial proportion. *Statistical Science, 16*(2), 101–133. https://doi.org/10.1214/ss/1009213286 [Sự thật]
10. Lohr, S. L. *Sampling: Design and analysis* (3rd ed.). CRC Press. [Cần kiểm năm xuất bản]
11. El-Geneidy, A., Grimsrud, M., Wasfi, R., Tétreault, P., & Surprenant-Legault, J. (2014). New evidence on walking distances to transit stops. *Transportation, 41*(1), 193–210. [Sự thật về bài; kiểm danh sách tác giả]
12. Knoblauch, R. L., Pietrucha, M. T., & Nitzburg, M. (1996). Field studies of pedestrian walking speed and start-up time. *Transportation Research Record, 1538*, 27–38. [Cần kiểm con số]
13. OpenTripPlanner. RouteRequest configuration (tài liệu trực tuyến, ghi ngày truy cập). [Sự thật]
14. Dibbelt, J., Strasser, B., & Wagner, D. (2014). Delay-robust journeys in timetable networks with minimum expected arrival time. *ATMOS 2014*. [Cần kiểm]
15. Böhmová, K., Mihalák, M., Pröger, T., Šrámek, R., & Widmayer, P. (2013). Robust routing in urban public transportation: How to find reliable journeys based on past observations. *ATMOS 2013*. [Cần kiểm]
16. Demšar, J. (2006). Statistical comparisons of classifiers over multiple data sets. *Journal of Machine Learning Research, 7*, 1–30. (đã có trong danh mục cũ [13])
17. Van, H. T., & Fukuda, A. (2017); Nguyen và cộng sự (2019); Binh, Abe & Kato (2017): bối cảnh hệ số thời gian ở Việt Nam. [Cần kiểm đầy đủ thông tin]
18. Gebru, T., Morgenstern, J., Vecchione, B., Vaughan, J. W., Wallach, H., Daumé III, H., & Crawford, K. (2021). Datasheets for datasets. *Communications of the ACM, 64*(12), 86–92. [Cần kiểm]
19. Nielsen, J. (1993). *Usability engineering*. Academic Press. (ngưỡng thời gian phản hồi 0,1 / 1 / 10 giây) [Cần kiểm]
20. WorldPop. Lưới dân số 100 m cho Việt Nam (tùy chọn, cho D4). [Cần kiểm năm, giấy phép]
