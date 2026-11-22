# Đề xuất cách trình bày và kiểm chứng phần thuật toán

**Dùng cho:** Chương 5 (Giải pháp), mục Xác minh và Thẩm định ở Chương 7, và phần trả lời hội đồng.
**Liên quan:** Kế hoạch bản 5, Phần IX, mục A1–A5. Tài liệu này thêm **A6 (xe cùng tuyến không được vượt nhau)**, một điểm có thể làm sai tính chính xác của RAPTOR. **Mục B** ghi rõ mỗi phép kiểm lấy chuẩn từ đâu. **Mục C** nối sáu điều hội đồng xem với bằng chứng.

Mỗi mục gồm bốn phần:
- **Vấn đề:** chỗ hở trong bài hiện tại.
- **Đề xuất viết trong bài:** câu chữ hoặc định nghĩa đưa thẳng vào Chương 5.
- **Kiểm bằng code:** phép kiểm `pytest` cần thêm.
- **Câu trả lời khi bị hỏi.**

---

## 0. Khung trình bày Chương 5 theo kiểu "định nghĩa → mệnh đề → chứng minh"

Hội đồng chấm phần thuật toán chủ yếu dựa vào việc bài có **phát biểu chính xác bài toán** và **chứng minh được các khẳng định** hay không. Code đúng mà bài viết mơ hồ thì vẫn bị hỏi vặn. Đề xuất khung:

| Mục | Nội dung | Gắn với |
|---|---|---|
| 5.1 Mạng giao thông | **Định nghĩa 1.** Mạng gồm trạm S, chuyến xe R (mỗi chuyến là dãy (trạm, giờ đến, giờ đi)), nhóm chuyến cùng lộ trình (route pattern), cạnh đi bộ E_đb | A1, A6 |
| 5.2 Hành trình hợp lệ | **Định nghĩa 2.** Hành trình là dãy xen kẽ: đoạn đi xe, đoạn đi bộ giữa hai chuyến, ràng buộc giờ và đệm chuyển tuyến | A1, A2 |
| 5.3 Ba tiêu chí | **Định nghĩa 3.** T, K, W | A2 |
| 5.4 Trội Pareto, tập Pareto | **Định nghĩa 4** | A3 |
| 5.5 Tập Pareto giới hạn Ω | **Định nghĩa 5** | — |
| 5.6 Ba phương án F, A, B | **Định nghĩa 6** (thứ tự từ điển) | A3 |
| 5.7 Các tính chất | **Mệnh đề 1** (một đoạn đi bộ ⇔ tổng đi bộ ≤ r) · **Mệnh đề 2** (P3: chậm gấp đôi chỉ khi T* ≤ 900 s) · **Mệnh đề 3** (quy tắc quay đầu giữ tính chính xác) · **Mệnh đề 4** (chi phí tổng quát với m_chờ = 1 có nghiệm tối ưu trong tập Pareto) | A1, X1 |
| 5.8 Thuật toán | RAPTOR, McRAPTOR, cắt tỉa, hàm hai giai đoạn; độ phức tạp | A4 |
| 5.9 Giả định và phạm vi | Liệt kê mọi giả định trong một bảng | A1–A6 |

---

## A1. Mô hình đi bộ giữa hai chuyến

**Vấn đề.** RAPTOR gốc (Delling, Pajor & Werneck 2015) giả định tập cạnh đi bộ có **bao đóng bắc cầu**: đi được từ a tới b, từ b tới c thì phải có sẵn cạnh từ a tới c. Đề tài dùng cạnh đi bộ "≤ 500 m theo đường phố", và mỗi vòng RAPTOR chỉ nới cạnh đi bộ một lần. Nếu bài không nói rõ thì hội đồng có thể hỏi: hành khách có được đi bộ a → b → c (400 m + 400 m) không? Thuật toán của em có bỏ sót hành trình đó không?

**Đề xuất viết trong bài.**

> **Định nghĩa 2 (một phần).** Giữa hai đoạn đi xe liên tiếp, hành khách đi bộ đúng một đoạn từ trạm xuống s tới trạm lên s′ (s′ có thể bằng s), với điều kiện d(s, s′) ≤ r, trong đó d là quãng đường ngắn nhất theo mạng đường phố OSM và r = 500 m. Thời gian đi bộ là d(s, s′)/v.

> **Mệnh đề 1.** Vì d là quãng đường ngắn nhất nên thỏa bất đẳng thức tam giác. Do đó mô hình "một đoạn, dài ≤ r" cho cùng tập giá trị tiêu chí Pareto với mô hình "nhiều đoạn nối nhau, tổng ≤ r".
>
> *Chứng minh.* Xét chuỗi đi bộ s₀ → s₁ → … → s_k có tổng L ≤ r, không lên xe ở giữa. Theo bất đẳng thức tam giác, d(s₀, s_k) ≤ L ≤ r, nên cạnh trực tiếp (s₀, s_k) tồn tại. Đi thẳng tới s_k không muộn hơn và đi bộ không nhiều hơn chuỗi. Vì vậy mọi hành trình dùng chuỗi đều bị một hành trình dùng cạnh trực tiếp trội yếu, và tập giá trị Pareto không đổi. ∎

Từ đó, câu phát biểu mô hình trong bài nên là: **"Giữa hai chuyến xe, tổng quãng đi bộ không quá 500 m theo đường phố."** Câu này tự nhiên với người đọc, và Mệnh đề 1 bảo đảm RAPTOR chỉ cần một lần nới cạnh đi bộ mỗi vòng.

Ghi vào **bảng giả định (5.9):** mô hình **không** cho phép đi bộ tổng hơn 500 m giữa hai chuyến (ví dụ 400 m + 400 m). Cấu hình độ nhạy r = 800 m ở E5 cho biết điều này ảnh hưởng tới kết quả đến đâu.

**Kiểm bằng code.**
- Bước tiền xử lý: kiểm cạnh đi bộ được tính bằng **đường ngắn nhất**, không phải đường bất kỳ. Lấy mẫu 1.000 bộ ba (a, b, c) có cạnh, kiểm d(a, c) ≤ d(a, b) + d(b, c). Mọi vi phạm phải bằng 0 (sai số làm tròn ≤ 1 m).
- `test_mo_hinh_di_bo`: dựng mạng đồ chơi có ba trạm a, b, c với d(a, b) = d(b, c) = 400 m, d(a, c) = 700 m. Kiểm cả McRAPTOR và Dijkstra tham chiếu **không** trả về hành trình xuống ở a rồi lên ở c.
- Dijkstra tham chiếu phải dùng đồ thị trạng thái có biến "vừa đi bộ" để cấm hai đoạn đi bộ liền nhau. Nếu không thì phép kiểm T1 đang so hai mô hình khác nhau.

**Câu trả lời khi bị hỏi.** *"Em giới hạn tổng quãng đi bộ giữa hai chuyến là 500 m. Vì khoảng cách là đường ngắn nhất trên mạng đường phố nên thỏa bất đẳng thức tam giác, và Mệnh đề 1 chứng minh chỉ cần xét một đoạn trực tiếp. Trường hợp đi bộ dài hơn 500 m em kiểm bằng cấu hình 800 m ở phân tích độ nhạy."*

---

## A2. Định nghĩa chính xác ba tiêu chí

**Vấn đề.** Bài chưa nói T tính từ lúc nào, K đếm thế nào, W gồm những đoạn nào. Ω, P3, so sánh với Google và mô phỏng trễ đều phụ thuộc các định nghĩa này.

**Đề xuất viết trong bài.**

> **Định nghĩa 3.** Cho truy vấn (s_đi, s_đến, τ), với τ là giờ hành khách có mặt tại s_đi. Với hành trình j:
> - **T(j) = giờ tới s_đến − τ** (giây). T **gồm cả thời gian chờ ở trạm đầu**.
> - **K(j) = số chuyến xe đã đi − 1**. Lên lại chính tuyến cũ sau khi xuống (kể cả ở chiều ngược lại) vẫn tính là một lần chuyển.
> - **W(j) = tổng quãng đi bộ theo đường phố** (mét), gồm các đoạn chuyển tuyến. Với truy vấn theo tọa độ, W gồm thêm đoạn từ điểm đi tới trạm đầu và từ trạm cuối tới điểm đến.
> - T* = min T(j) trên mọi hành trình hợp lệ. Hành trình nhanh nhất có thể không duy nhất.

Đặt T tính từ τ là cách làm đúng với trải nghiệm người dùng: người dùng hỏi "bây giờ đi thì mấy giờ tới". Cách này cũng giống Google Maps khi chọn "Khởi hành lúc".

**Kiểm bằng code.**
- `test_dinh_nghia_tieu_chi`: với 50 hành trình ngẫu nhiên, tính lại T, K, W từ danh sách chặng (độc lập với thuật toán), so với nhãn trong McRAPTOR. Phải khớp tuyệt đối.
- Khi so với Google ở E10: đặt "Khởi hành lúc τ", ghi lại cả giờ tới lẫn số chuyến, quãng đi bộ của Google.

**Câu trả lời khi bị hỏi.** *"T tính từ lúc hành khách có mặt ở trạm, nên bao gồm cả thời gian chờ chuyến đầu. Đó cũng là cách các ứng dụng tính khi người dùng chọn giờ khởi hành."*

---

## A3. Tập Pareto phải dùng giá trị W chính xác

**Vấn đề.** B được chọn theo bậc đi bộ ⌊W/100⌋. Nếu code làm tròn W **ngay trong quan hệ trội của McRAPTOR** thì nhiều hành trình bị loại sớm. Khi đó tập lưu lại chỉ là tập Pareto xấp xỉ, và câu "thuật toán chính xác" trong bài sẽ sai.

**Đề xuất viết trong bài.**

> **Định nghĩa 4.** j trội j′ khi T(j) ≤ T(j′), K(j) ≤ K(j′), W(j) ≤ W(j′), và ít nhất một bất đẳng thức chặt. W được so ở độ phân giải 1 m (làm tròn đến mét để tránh sai số số thực; dữ liệu OSM không chính xác hơn mức này).
>
> **Định nghĩa 6.** F = lexmin(T, K, W) trên tập Pareto P; A = lexmin(K, T, W) trên Ω; B = lexmin(⌊W/100⌋, K, T, W) trên {j ∈ Ω : K(j) ≤ K(A) + 2}. **Bậc 100 m chỉ dùng ở bước chọn B, không dùng khi tính P.**
>
> **Quy tắc chọn khi trùng:** nếu hai hành trình bằng nhau trên cả (T, K, W) thì giữ hành trình có mã tuyến nhỏ hơn theo thứ tự từ điển, để kết quả lặp lại được.

**Kiểm bằng code.**
- Đọc lại hàm so sánh nhãn trong McRAPTOR. Hàm này **không được** có phép chia cho 100 hay gom bậc.
- `test_pareto_khong_lam_tron` (phép kiểm thứ 13): trên 100 cặp, so tập Pareto khi W được so ở độ phân giải 1 m với khi so ở độ phân giải 0,01 m. Hai tập phải bằng nhau về giá trị.
- `test_pareto_khong_troi_nhau`: mọi cặp phần tử trong P không trội nhau.
- Phép kiểm số 3 cũ (McRAPTOR = Dijkstra nhiều nhãn) đã kiểm tính đầy đủ. Ghi rõ trong bài là kiểm trên **giá trị** (T, K, W), không trên hành trình cụ thể, vì có thể có nhiều hành trình cùng giá trị.

**Câu trả lời khi bị hỏi.** *"Tập Pareto tính trên quãng đi bộ chính xác đến mét. Bậc 100 m chỉ là quy tắc chọn B sau khi đã có tập Pareto đầy đủ, nên không ảnh hưởng tính chính xác của thuật toán."*

---

## A4. Ngưỡng tốc độ 300 ms và 1 giây

**Vấn đề.** Các ngưỡng "trung vị < 300 ms" và "≥ 90% truy vấn dưới 1 s" chưa có nguồn.

**Đề xuất viết trong bài.**

> Nielsen (1993) đưa ra ba mốc thời gian phản hồi: dưới 0,1 s người dùng thấy tức thì; dưới 1 s mạch suy nghĩ không bị ngắt; trên 10 s người dùng mất tập trung [Cần kiểm trang trích]. Đề tài đặt mục tiêu toàn bộ phản hồi của ứng dụng dưới 1 s. Trong 1 s đó, phần tìm đường được dành tối đa 300 ms (trung vị), phần còn lại cho truyền mạng và vẽ bản đồ.

Bổ sung cho T2:
- Báo P50, P90, P99, không chỉ trung vị. P99 cho biết truy vấn tệ nhất.
- Ghi cấu hình máy (CPU, RAM, phiên bản Python), chạy mỗi truy vấn 3 lần, lấy trung vị, bỏ lần chạy khởi động.
- Đo thêm **thời gian đầu-cuối của API web** trên 100 truy vấn (gồm đọc yêu cầu, tìm đường, trả JSON) để nối T2 với mốc 1 s.
- Độ phức tạp: RAPTOR có thời gian O(K_max · (Σ độ dài các route pattern + |E_đb|)) (Delling và cộng sự 2015). McRAPTOR nhân thêm với kích thước túi nhãn. Hình H7.20 (thời gian theo kích thước tập Pareto) cho thấy thực tế khớp lý thuyết đến đâu.

**Câu trả lời khi bị hỏi.** *"Mốc 1 giây theo Nielsen là ngưỡng người dùng không bị ngắt mạch suy nghĩ. Em dành 300 ms cho tìm đường và đo cả thời gian đầu-cuối của API."*

---

## A5. Tách xác minh và thẩm định

**Vấn đề.** Bài cũ gộp "thuật toán đúng" với "kết quả đúng với thực tế". Hội đồng hay hỏi "đúng so với cái gì?".

**Đề xuất viết trong bài.** Chương 7 mở đầu bằng bảng sau. Khái niệm theo cách dùng trong mô hình hóa mô phỏng (Sargent 2013, *Journal of Simulation* [Cần kiểm]):

| | **Xác minh (verification)** | **Thẩm định (validation)** |
|---|---|---|
| Câu hỏi | Code có làm đúng điều mô hình nói không? | Mô hình có phản ánh đúng thực tế không? |
| Đối chiếu với | Định nghĩa trong Chương 5, thuật toán tham chiếu viết độc lập | Giờ xe thật, hệ thống bên ngoài, độ trễ |
| Bằng chứng | 16 phép kiểm `pytest` (đối sánh, biến hình, vét cạn), 0 ca sai | Đối chiếu R5 (E13), thực địa E11, Google E10, mô phỏng trễ X2, kiểm OSM D3 |
| Kết luận được phép viết | "Cài đặt đúng mô hình" | "Mô hình sai lệch thực tế trong khoảng …" |

**Câu trả lời khi bị hỏi.** *"Phần xác minh cho thấy code đúng với mô hình, 0 ca sai so với Dijkstra viết độc lập. Phần thẩm định cho thấy mô hình lệch thực tế bao nhiêu, đo bằng thực địa và mô phỏng trễ. Em không dùng phần thứ nhất để khẳng định phần thứ hai."*

---

## A6 (mới). Xe cùng route pattern không được vượt nhau

**Vấn đề.** RAPTOR gom các chuyến có **cùng dãy trạm** thành một route pattern, rồi giả định các chuyến trong pattern **không vượt nhau**: chuyến xuất phát sớm hơn thì tới mọi trạm sớm hơn hoặc cùng lúc (tính chất FIFO). Nhờ giả định này, RAPTOR chỉ cần tìm "chuyến sớm nhất còn bắt được". Dijkstra phụ thuộc thời gian cũng cần FIFO.

Dữ liệu được nội suy, và mỗi chuyến có thể có tổng thời gian chạy khác nhau (ví dụ chuyến cao điểm chạy lâu hơn). Khi đó một chuyến xuất phát muộn nhưng chạy nhanh có thể tới trạm giữa sớm hơn chuyến trước. Nếu điều này xảy ra, RAPTOR có thể **bỏ sót hành trình tốt hơn**, và phép kiểm T1 có thể không phát hiện ra vì Dijkstra tham chiếu cũng dựa trên giả định đó.

**Đề xuất viết trong bài.**

> **Giả định (5.9).** Trong mỗi route pattern, các chuyến thỏa FIFO: nếu chuyến r xuất phát trước chuyến r′ thì với mọi trạm s, giờ đến của r tại s không muộn hơn giờ đến của r′. Đề tài kiểm tính chất này trên toàn bộ dữ liệu. Pattern nào vi phạm được tách thành các pattern con thỏa FIFO trước khi chạy RAPTOR.

**Kiểm bằng code.**
- Bước tiền xử lý `kiem_fifo.py`: với mỗi pattern, sắp xếp chuyến theo giờ xuất phát, kiểm giờ đến ở mọi trạm cũng tăng dần. Báo số pattern và số cặp chuyến vi phạm (đưa vào bảng chất lượng dữ liệu, chiều "Nhất quán").
- Nếu có vi phạm: tách pattern, ghi số pattern trước và sau khi tách.
- `test_fifo` (phép kiểm thứ 14): sau tiền xử lý, mọi pattern đều thỏa FIFO.
- Nếu không có vi phạm thì vẫn báo con số 0 trong bài. Một câu "đã kiểm, không có vi phạm" có giá trị hơn việc không nhắc tới.

**Câu trả lời khi bị hỏi.** *"RAPTOR cần các chuyến cùng lộ trình không vượt nhau. Vì giờ trạm giữa là nội suy, em đã kiểm điều này trên toàn bộ dữ liệu: có x pattern vi phạm và em đã tách chúng trước khi chạy (hoặc: không có vi phạm)."*

---

---

## B. Các phép kiểm lấy chuẩn từ đâu

Hội đồng hỏi "kiểm như vậy theo chuẩn nào" thì không trả lời "em tự nghĩ ra". Mọi phép kiểm trong đề tài thuộc một trong năm kỹ thuật **đã được công bố và dùng rộng rãi**. Bài viết nên gọi đúng tên kỹ thuật và trích nguồn.

### B.1 Năm kỹ thuật kiểm thử và nguồn

| Kỹ thuật | Ý tưởng | Nguồn chuẩn | Độ tin cậy |
|---|---|---|---|
| **Vấn đề "lời giải mẫu" (test oracle)** | Muốn biết kết quả đúng hay sai thì phải có một thứ để so. Với bài toán tìm đường trên mạng thật, không ai biết trước đáp án, nên phải dùng các kỹ thuật bên dưới | Barr, Harman, McMinn, Shahbaz & Yoo (2015), *IEEE Transactions on Software Engineering* 41(5), 507–525 | [Sự thật] |
| **Kiểm thử đối sánh (differential testing)** | Cho cùng đầu vào chạy qua hai cài đặt độc lập của cùng một đặc tả. Kết quả khác nhau tức là có lỗi | Gulzar, Zhu & Han (2019), "Perception and practices of differential testing", *ICSE-SEIP 2019*, 71–80 (bản PDF mở của tác giả). Nguồn gốc thường trích: McKeeman (1998) [Cần kiểm, chưa tìm được bản gốc] | [Sự thật] (Gulzar) |
| **Kiểm thử biến hình (metamorphic testing)** | Khi không biết đáp án đúng, kiểm **quan hệ** giữa các lần chạy. Ví dụ: tăng bán kính đi bộ thì T* không thể tăng | Segura, Fraser, Sanchez & Ruiz-Cortés (2016), *IEEE TSE* 42(9), 805–824 | [Sự thật] |
| **Kiểm thử theo tính chất (property-based testing)** | Sinh ngẫu nhiên nhiều mạng nhỏ, kiểm một tính chất luôn phải đúng (ví dụ: không phần tử nào trong P trội phần tử khác) | Claessen & Hughes (2000), QuickCheck, ICFP; thư viện Python `hypothesis` (MacIver và cộng sự, 2019, JOSS) [Cần kiểm] | Kỹ thuật phổ biến |
| **So với Dijkstra làm chuẩn** | Thực hành chuẩn của ngành tìm đường: thuật toán mới phải cho cùng kết quả với Dijkstra trên cùng mô hình | Bast, Delling, Goldberg, Müller-Hannemann, Pajor, Sanders, Wagner & Werneck (2016), *Route planning in transportation networks*, trong *Algorithm Engineering*, LNCS 9220 [Cần kiểm số tập]; Müller-Hannemann và cộng sự [35] | [Sự thật] về bài |

### B.2 Gắn từng phép kiểm với kỹ thuật

| # | Phép kiểm | Kỹ thuật | Vì sao đáng tin |
|---|---|---|---|
| 1 | RAPTOR = Dijkstra phụ thuộc thời gian (T*) | Đối sánh | Hai thuật toán khác nhau hoàn toàn về cách làm, cùng một đặc tả |
| 2 | McRAPTOR tắt đi bộ = RAPTOR | Biến hình | Bỏ một tiêu chí thì kết quả phải về bài toán đơn |
| 3 | McRAPTOR = Dijkstra nhiều nhãn (tập giá trị Pareto) | Đối sánh | Như 1, cho bài toán đa tiêu chí |
| 4 | Hàm ứng dụng = chọn từ tập Pareto đầy đủ | Đối sánh | Bản tăng tốc so với bản đầy đủ |
| 5 | Hành trình đi được theo lịch | Tính chất | Kiểm lại từng chặng với bảng giờ gốc |
| 6 | Đường phố ≥ đường thẳng; đối xứng; bất đẳng thức tam giác | Tính chất | Tính chất toán học của khoảng cách |
| 7 | Truy vấn tại điểm = truy vấn trạm tới trạm khi điểm trùng trạm | Biến hình | |
| 8 | Không xuống ở trạm đối ứng khi quay đầu | Tính chất | Quy tắc M4 |
| 9 | F, A, B ∈ P; A, B ∈ Ω | Tính chất | Định nghĩa 6 |
| 10 | Cùng hạt giống, cùng kết quả | Tái lập | |
| 11 | min C trên P = min C bằng Dijkstra chi phí tổng quát | Đối sánh | Mệnh đề 4 |
| 12 | Phát hiện điểm không hỗ trợ trên ví dụ biết trước | Lời giải mẫu dựng tay | |
| 13 | Tập Pareto không đổi khi tăng độ phân giải W | Biến hình | A3 |
| 14 | Mọi route pattern thỏa FIFO | Tính chất | A6 |
| **15 (mới)** | Tăng bán kính 500 → 800 m thì T* không tăng; thêm một chuyến xe vào lịch thì T* không tăng; dời τ sớm hơn thì giờ tới không muộn hơn | Biến hình | Ba quan hệ đơn điệu luôn phải đúng, kiểm trên 200 cặp thật |
| **16 (mới)** | Sinh ngẫu nhiên 500 mạng nhỏ (5–15 trạm, 2–5 tuyến), so McRAPTOR với **liệt kê vét cạn** mọi hành trình | Tính chất + lời giải mẫu vét cạn | Trên mạng nhỏ, vét cạn là đáp án chắc chắn đúng, không phụ thuộc Dijkstra của mình |

Phép kiểm 16 rất quan trọng. Nó trả lời câu "lỡ Dijkstra tham chiếu của em cũng sai giống McRAPTOR thì sao?". Vét cạn không dùng chung ý tưởng nào với hai thuật toán kia.

### B.3 Đối chiếu với phần mềm độc lập của bên thứ ba (đề xuất thêm, E13)

Đây là bằng chứng mạnh nhất cho chữ "tin cậy", vì người viết code đối chứng không phải nhóm tác giả.

- **Công cụ:** R5 của Conveyal, gọi từ Python qua `r5py` (Fink, Klumpenhouwer, Saraiva, Pereira & Tenkanen, 2022, Zenodo DOI 10.5281/zenodo.7060437). Thư viện này dựng mạng giao thông từ OSM và GTFS rồi tính ma trận thời gian đi. Có thể dùng OpenTripPlanner thay thế.
- **Cách làm:** đưa **chính bộ GTFS của đề tài** và cùng tệp OSM vào R5. Đặt tham số giống nhau nhất có thể (tốc độ đi bộ, thời gian đi bộ tối đa, giờ xuất phát). Tính T* cho 200 cặp của S2, đặt điểm đi và điểm đến tại tọa độ trạm.
- **So sánh:** chênh lệch T* (phút), trung vị, P90, tỷ lệ cặp lệch ≤ 2 phút. Cặp lệch lớn thì xem từng cặp và phân loại nguyên nhân (mô hình đi bộ khác, R5 tính theo cửa sổ thời gian…).
- **Cách viết:** đây là **đối chiếu**, không phải đáp án đúng. Hai phần mềm có mô hình đi bộ hơi khác nhau, nên mục tiêu là *"lệch nhỏ và giải thích được"*, không phải *"bằng nhau tuyệt đối"*.
- **Công sức:** ½–1 ngày (cài Java, r5py, chạy, phân tích). Xếp vào ngày 3 hoặc 4.
- **Lợi ích phụ:** chạy được bộ GTFS trên một phần mềm của bên thứ ba cũng chứng minh bộ dữ liệu của đề tài dùng được ngoài code của nhóm (đóng góp M3).

### B.4 Chuẩn cho phần dữ liệu, thống kê, tái lập

| Phần | Chuẩn | Dùng thế nào trong bài |
|---|---|---|
| Định dạng dữ liệu | Đặc tả GTFS + bộ kiểm tra GTFS của MobilityData | A5: 0 lỗi ERROR |
| Chất lượng dữ liệu | **ISO/IEC 25012:2008**: mô hình chất lượng dữ liệu gồm 15 đặc tính theo hai góc nhìn (vốn có của dữ liệu và phụ thuộc hệ thống) | Bảng chất lượng dữ liệu (VIII.3 của kế hoạch) đổi tên các chiều theo ISO: **Chính xác** (Accuracy), **Đầy đủ** (Completeness), **Nhất quán** (Consistency), **Cập nhật** (Currentness), **Tuân thủ** (Compliance, ứng với GTFS validator) |
| Xác minh và thẩm định mô hình | Sargent (2013) [Cần kiểm] | Mục A5 |
| So sánh nhiều thuật toán | Demšar (2006), JMLR 7 | Friedman, Nemenyi hoặc Wilcoxon + Holm, biểu đồ chênh lệch tới hạn |
| Khoảng tin cậy tỷ lệ | Brown, Cai & DasGupta (2001) | Clopper–Pearson (thận trọng) + Wilson (phụ lục) |
| Nhiều phép kiểm | Holm (1979) | Họ giả thuyết chính |
| Bootstrap | Efron & Tibshirani (1993) [Cần kiểm] | KTC trung vị, bootstrap theo cụm |
| Ghi trước giao thức | Nosek, Ebersole, DeHaven & Mellor (2018), "The preregistration revolution", *PNAS* [Cần kiểm] | Giao thức v2, commit + email |
| Tái lập | Tiêu chí huy hiệu hiện vật của ACM (Artifact Review and Badging) [Cần kiểm phiên bản] | Chương 6: tự đánh giá theo ba mức "có sẵn", "chạy được", "tái lập được" |

**Kiểm chéo phần mềm thống kê:** chạy lại ba con số chính (K1, K2, K4) bằng phần mềm thứ hai (R: `binom.test`, `wilcox.test`, hoặc `statsmodels` nếu bản chính dùng `scipy`). Ghi vào phụ lục là hai phần mềm cho cùng kết quả. Việc này mất khoảng 30 phút nhưng bịt hẳn câu hỏi "em có tính sai thống kê không".

---

## C. Sáu điều hội đồng xem và bằng chứng tương ứng

| Hội đồng xem | Câu trả lời một dòng | Bằng chứng trong bài | Chuẩn tham chiếu |
|---|---|---|---|
| **1. Cách xử lý** | Tự dựng GTFS từ eBMS → mạng đi bộ OSM → McRAPTOR ba tiêu chí → chọn F, A, B bằng thứ tự từ điển trên Ω | Chương 4, 5; Định nghĩa 1–6; Mệnh đề 1–4 | GTFS, RAPTOR [12], tập Pareto giới hạn [11] |
| **2. Có gì mới** | M1–M7 (kế hoạch bản 5, II.5), tách rõ phần dùng lại | Bảng "mới và dùng lại" ở Chương 1 | Nhật ký tìm tài liệu |
| **3. Giải quyết được gì** | Lựa chọn "ít chuyển, ít đi bộ" có định nghĩa công khai, chạy chính xác dưới 1 s, trên dữ liệu TP.HCM vốn không có GTFS | Q8 | — |
| **4. Thực nghiệm gì** | Ba lớp mẫu (thử, chỉnh S1, xác nhận S2), 5 loại ngày, 13 cấu hình độ nhạy, 108 bộ trọng số, mô phỏng trễ | Chương 7, Phụ lục giao thức | Nosek 2018, Demšar 2006 |
| **5. Kết quả đánh giá** | K1, K2, K4 có KTC đồng thời và Holm; T5 trọng số; X1–X4 | Bảng 7.3, H7.6, H7.9–H7.11 | Brown 2001, Holm 1979, Marler & Arora 2010 |
| **6. Kiểm định tin cậy** | Xác minh: 16 phép kiểm, gồm đối sánh, biến hình, vét cạn. Thẩm định: R5 bên thứ ba, thực địa, Google, mô phỏng trễ. Dữ liệu: ISO/IEC 25012 + validator. Thống kê: kiểm chéo hai phần mềm | Bảng 7.1, mục Xác minh và Thẩm định | Barr 2015, Segura 2016, Gulzar 2019, Bast 2016, ISO/IEC 25012, Sargent 2013 |

## Tổng hợp việc cần làm

| Mã | Việc trong code | Việc trong bài | Thời gian |
|---|---|---|---|
| A1 | Kiểm bất đẳng thức tam giác; `test_mo_hinh_di_bo`; sửa Dijkstra tham chiếu nếu cần | Định nghĩa 2, Mệnh đề 1, bảng giả định | 2 giờ |
| A2 | `test_dinh_nghia_tieu_chi` | Định nghĩa 3 | 1 giờ |
| A3 | Đọc hàm trội; phép kiểm 13; `test_pareto_khong_troi_nhau` | Định nghĩa 4, 6, quy tắc khi trùng | 1–2 giờ |
| A4 | P50/P90/P99; đo API đầu-cuối | Đoạn Nielsen, độ phức tạp | 1 giờ |
| A5 | — | Bảng xác minh và thẩm định | 30 phút |
| A6 | `kiem_fifo.py`, tách pattern; phép kiểm 14 | Giả định FIFO, con số vi phạm | 1–2 giờ |

Tổng khoảng một buổi làm, xếp vào **Ngày 1** cùng C1–C2. A1, A3, A6 phải xong **trước E1**, vì nếu sai thì mọi kết quả sau đều phải chạy lại.

Bộ `pytest` tăng từ 12 lên **16 phép kiểm** (13: Pareto không làm tròn; 14: FIFO; 15: ba quan hệ biến hình; 16: vét cạn trên 500 mạng ngẫu nhiên), cộng ba phép kiểm phụ (mô hình đi bộ, định nghĩa tiêu chí, Pareto không trội nhau). Thêm **E13: đối chiếu T* với R5** trên 200 cặp (½–1 ngày) và **kiểm chéo thống kê bằng phần mềm thứ hai** (30 phút).

## Tài liệu dẫn thêm

- Delling, D., Pajor, T., & Werneck, R. F. (2015). Round-based public transit routing. *Transportation Science, 49*(3), 591–604. (đã có trong danh mục cũ [12]: giả định cạnh đi bộ có bao đóng bắc cầu và độ phức tạp)
- Nielsen, J. (1993). *Usability engineering*. Academic Press. [Cần kiểm trang]
- Sargent, R. G. (2013). Verification and validation of simulation models. *Journal of Simulation, 7*(1), 12–24. [Cần kiểm]
- Barr, E. T., Harman, M., McMinn, P., Shahbaz, M., & Yoo, S. (2015). The oracle problem in software testing: A survey. *IEEE Transactions on Software Engineering, 41*(5), 507–525. https://doi.org/10.1109/TSE.2014.2372785
- Segura, S., Fraser, G., Sanchez, A. B., & Ruiz-Cortés, A. (2016). A survey on metamorphic testing. *IEEE Transactions on Software Engineering, 42*(9), 805–824. https://doi.org/10.1109/TSE.2016.2532875
- Gulzar, M. A., Zhu, Y., & Han, X. (2019). Perception and practices of differential testing. In *Proceedings of the 41st International Conference on Software Engineering: Software Engineering in Practice* (pp. 71–80). IEEE. Bản mở: https://people.cs.vt.edu/~gulzar/assets/pdf/p71-gulzar.pdf
- McKeeman, W. M. (1998). Differential testing for software. *Digital Technical Journal, 10*(1). [Cần kiểm: chưa tìm được bản gốc; chỉ trích nếu đọc được]
- Bast, H., Delling, D., Goldberg, A., Müller-Hannemann, M., Pajor, T., Sanders, P., Wagner, D., & Werneck, R. F. (2016). Route planning in transportation networks. In *Algorithm Engineering* (LNCS 9220). Springer. https://doi.org/10.1007/978-3-319-49487-6_2
- ISO/IEC 25012:2008. *Software engineering — Software product Quality Requirements and Evaluation (SQuaRE) — Data quality model.*
- Fink, C., Klumpenhouwer, W., Saraiva, M., Pereira, R., & Tenkanen, H. (2022). *r5py: Rapid realistic routing with R5 in Python* [Phần mềm]. https://doi.org/10.5281/zenodo.7060437
- Claessen, K., & Hughes, J. (2000). QuickCheck: A lightweight tool for random testing of Haskell programs. *ICFP 2000*. [Cần kiểm]
- Nosek, B. A., Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. *PNAS, 115*(11), 2600–2606. [Cần kiểm]
- Efron, B., & Tibshirani, R. J. (1993). *An introduction to the bootstrap*. Chapman & Hall. [Cần kiểm]

### Đường dẫn đọc được cho các nguồn chính

Trích theo DOI trong danh mục tài liệu. Đường dẫn dưới đây chỉ để đọc bản toàn văn.

| Nguồn | DOI (để trích) | Bản đọc miễn phí |
|---|---|---|
| Barr và cộng sự 2015 | 10.1109/TSE.2014.2372785 | Bản CC BY 3.0 trên kho UCL Discovery (thử discovery.ucl.ac.uk/id/eprint/1471263; địa chỉ "discovery-pp" là máy chạy thử, chặn truy cập ngoài); bản PDF trong học liệu: https://web.eecs.umich.edu/~weimerw/2018-481/readings/testoracles.pdf |
| Segura và cộng sự 2016 | 10.1109/TSE.2016.2532875 | https://eprints.whiterose.ac.uk/110335/ |
| Bast và cộng sự 2016 | 10.1007/978-3-319-49487-6_2 | https://arxiv.org/abs/1504.05140 |
| Gulzar và cộng sự 2019 | — | https://people.cs.vt.edu/~gulzar/assets/pdf/p71-gulzar.pdf |
| ISO/IEC 25012:2008 | — | Trang chuẩn: https://www.iso.org/standard/35736.html (toàn văn phải mua; trích tên chuẩn và năm) |
| r5py | 10.5281/zenodo.7060437 | https://github.com/r5py/r5py |

**Không trích trong khóa luận:** Wikipedia và các bản sao của nó (IPFS, Wikiwand), trang danh mục thư viện (katalog.lib.cas.cz…), trang tổng hợp. Đó chỉ là nơi công cụ tìm kiếm thấy thông tin, không phải nguồn học thuật.
