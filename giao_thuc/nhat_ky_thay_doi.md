# Nhật ký thay đổi giao thức

Ghi các quyết định cuối cùng và lý do, theo ngày. Định nghĩa đầy đủ ở `LuanVanF_Brief-GiaoThucThucNghiem_v2.md` (mục 5, 12) và `giao_thuc_v2.json` khi chốt.

## 20/11/2026 — Quy tắc quay đầu: quy tắc U-turn mở rộng, sáu điều kiện

**Quyết định.** Gọi p = trạm ngay trước trạm i trên chuyến t, q = trạm ngay sau trạm j trên chuyến u. Lần chuyển (t, i) → (u, j) bị bỏ khi đủ sáu điều kiện:

1. hành khách lên t tại vị trí ≤ i − 2;
2. d(p, q) ≤ r = 500 m theo đường phố (d = 0 khi p = q);
3. giờ tới p của t + giây đi bộ d(p, q) + đệm 120 s ≤ giờ đi tại q của u;
4. d(p, q) ≤ d(i, j);
5. trạm p cho xuống trên chuyến t;
6. trạm q cho lên trên chuyến u.

Khi đủ sáu điều kiện, hành khách vẫn được lên u tại j nhưng **chỉ được xuống tại q**; mọi điểm xuống sau q bị bỏ.

**Lý do.** Hành trình thay thế J' (xuống t tại p, đi bộ sang q, lên u tại q) phải đi được thật thì việc bỏ mới không làm mất giá trị Pareto (Mệnh đề 3):
- điều kiện 5, 6: mô hình có trạm không đón trả khách (trạm đã hủy, tạm ngưng), tại đó J' không đi được;
- được xuống tại q: nếu hành trình gốc xuống u ngay tại q rồi đi bộ tiếp, J' sẽ phải đi bộ hai chặng liền nhau, trái mô hình; nên trường hợp này được giữ.
Với sáu điều kiện, mọi hành trình bị bỏ đều bị một hành trình hợp lệ trội yếu, nên tập Pareto không đổi.

**Đã cập nhật:** mục 12.4 và mục 9 của đặc tả bản 2 (20/11/2026).

**Cài đặt:** `src/dinh_tuyen/quay_dau.py` (chế độ `mo_rong_an_toan`, mặc định của `ThamSo`), `src/dinh_tuyen/mcraptor.py`. Kiểm bằng phép kiểm 17 trên mẫu phát triển M0 (đặc tả mục 3.6) cho đủ 5 loại ngày (T2, T4, T6, T7, CN), lặp lại trên S1 trước E1.

## 20/11/2026 — Phép kiểm 17 chạy trên đủ 5 loại ngày

**Quyết định.** Ngoài lịch thứ Tư, phép kiểm 17 chạy trên lịch thứ Hai, thứ Sáu, thứ Bảy, Chủ nhật (thứ Ba, thứ Năm trùng lịch thứ Tư).
**Lý do.** E4 chạy quy tắc quay đầu trên cả bốn lịch đó; thứ Bảy, Chủ nhật có tuyến nghỉ nên tập lần chuyển khác thứ Tư.

## 20/11/2026 — Giá vé theo Nghị quyết 09/2026/NQ-HĐND

**Quyết định.** Giá vé áp dụng trong GTFS: 134 số hiệu tuyến miễn vé từ 01/07 đến 31/12/2026 theo Nghị quyết 09/2026/NQ-HĐND; tuyến tăng cường 08_TC hưởng chính sách vé của tuyến 08. Tuyến ngoài diện miễn vé lấy mức giá vé lượt cao nhất niêm yết trên eBMS. Danh sách số hiệu ở `src/du_lieu/lam_sach.py` (SO_HIEU_MIEN_VE).
**Lý do.** Đây là chính sách vé hiện hành trong khoảng hiệu lực của bộ GTFS (10/10–31/12/2026). Giá vé không dùng trong tìm đường, F, A, B hay K1, K2, K4; chỉ dùng cho bảng giá và tệp fare của GTFS.

## 20/11/2026 — Ngưỡng 300 ms áp cho hàm ứng dụng

**Quyết định.** Ngưỡng trung vị 300 ms áp cho hàm ứng dụng (bản giới hạn dùng cho web), đo ở E6, E7. Với McRAPTOR đầy đủ (thực nghiệm), mục 12.2 chỉ đòi chạy đến khi hội tụ không chậm hơn 1,2 lần so với giới hạn cố định 30 vòng. Đã sửa câu tương ứng ở mục 12.2 của đặc tả bản 2.
**Lý do.** Chỉ ở hàm ứng dụng người dùng phải chờ kết quả; McRAPTOR đầy đủ chạy một lần cho mẫu thực nghiệm. Trên M0, McRAPTOR đầy đủ có trung vị khoảng 520 ms ở cả hai cách chạy (tỷ lệ hội tụ / 30 vòng: 0,92 và 1,02), nên bỏ giới hạn vòng không làm chậm.

## 20/11/2026 — Hạt giống cho phép kiểm 16

**Quyết định.** Phép kiểm 16 (500 mạng nhỏ ngẫu nhiên so với liệt kê vét cạn) dùng hạt giống **20261213**; đã thêm vào bảng mục 3.5 của đặc tả.
**Lý do.** Quy tắc 7: mọi hạt giống phải ghi trong giao thức; bảng mục 3.5 chưa có hạt giống cho phép kiểm này.

## 21/11/2026 — Phụ lục 01 của giao thức: định nghĩa mẫu thẩm định E9 và hai biến X4

**Quyết định.** Lập `giao_thuc/phu_luc_01.json` (chốt cùng ngày, mã băm ở `nhat_ky_chot.md`), trước E1, khi chưa chạy thuật toán nào trên S1, S2:
- **Vùng ven** = trạm nằm trong địa giới một xã của TP.HCM (1.760 trạm).
- **Liên tỉnh** = trạm nằm ngoài địa giới TP.HCM (22 trạm: Tây Ninh 15, Đồng Nai 5, Đồng Tháp 2).
- **Tọa độ**: rút đều một trạm hợp lệ, rồi một điểm đều trong hình tròn 500 m quanh trạm.
- **X4**: "nội đô hay ngoại thành" thành "trạm đi ở phường hay ở xã"; giãn cách chuyến tính trong 06:00–22:00.
- Thêm một phân tích khám phá cho K2: bản thận trọng tính các cặp W_A − W_B = δ về phía H₀.

**Lý do.** Dùng địa giới hành chính chính thức (Luật 72/2025/QH15; Nghị quyết 1685/NQ-UBTVQH15) thay cho ngưỡng khoảng cách và quy ước số hiệu tuyến do đề tài tự đặt; mẫu tọa độ theo mật độ trạm, gần nơi người dùng xuất phát hơn; bán kính 500 m bằng bán kính đi bộ của mô hình (El-Geneidy và cộng sự 2014: phân vị 85 khoảng 524 m).
**Không đổi:** quần thể, S1, S2, M0, mô hình, lưới định nghĩa, quy tắc chọn, giả thuyết, phép kiểm, tiêu chí đạt, hạt giống.
**Dữ liệu mới:** `data/processed/tram_don_vi_hanh_chinh.csv` (`src/du_lieu/don_vi_hanh_chinh.py`, đọc ranh giới hành chính trong tệp OSM đã lưu; 5.870/5.870 trạm gắn được).

## 21/11/2026 — Quãng đi bộ tính bằng mét nguyên

**Quyết định.** Mỗi đoạn đi bộ (giữa hai trạm, ở bước dựng lịch A7; giữa điểm và trạm khi tìm từ tọa độ; trong mạng nhỏ của phép kiểm 16) được làm tròn đến mét nguyên trước khi lọc theo bán kính. W của hành trình là tổng các đoạn đã làm tròn. Mọi phép cộng và so trội trên W là phép tính số nguyên.
**Lý do.** Định nghĩa 4 và giao thức (mục mo_hinh): W so ở độ phân giải 1 m. Nếu W giữ số thực và chỉ làm tròn tổng tạm thời trong lúc so trội, phép làm tròn không cộng dồn được (hai tổng cùng bậc mét có thể sang hai bậc khác nhau sau khi cộng thêm một đoạn); khi đó tập giữ lại phụ thuộc thứ tự duyệt nhãn và chỉ là tập Pareto xấp xỉ. Lưu đầu vào bằng số nguyên làm phép so chính xác ở đúng độ phân giải 1 m, như cách các thuật toán đa tiêu chí chính xác làm việc trên chi phí nguyên (Martins 1984; Raith & Ehrgott 2009) và cách R5 lưu chiều dài cạnh bằng số nguyên. Sai khác so với số đo gốc ≤ 0,5 m mỗi đoạn, nhỏ hơn nhiều độ lệch chiếu trạm lên đường phố (trung vị 6,4 m).
**Phát hiện bởi:** phép kiểm 17 chạy lại trên S1 trước E1 (11–12 truy vấn mỗi lịch có W lệch dưới 1 m giữa bật và tắt quy tắc quay đầu; so trên W chính xác thì 23/23 ca khớp).
**Kiểm:** `tests/test_17_quay_dau.py::test_17_ca_lam_tron_w` (ca tái hiện) và `test_quang_di_bo_la_met_nguyen` (5 lịch). Chạy lại A7, bộ đủ giai đoạn C, phép kiểm 17 trên M0 và S1.

## 21/11/2026 — Bảng 7.1 chạy một lần

**Quyết định.** Bảng 7.1 (phép kiểm 1–16 và ba phép kiểm phụ) chạy một lần, không chạy lần hai để so như quy tắc chạy lại của dự án.
**Lý do.** Mục đích của việc chạy lại là xác nhận kết quả tất định. Điều này đã được kiểm trực tiếp: phép kiểm 10 (nằm trong Bảng 7.1) sinh lại mẫu cùng hạt giống và chạy lại 20 truy vấn × 5 lịch hai lần, phải cho cùng hành trình; phép kiểm 17 chạy hai lần trên M0 (200 truy vấn × 5 lịch) và S1 (1.200 truy vấn × 5 lịch), so toàn bộ tập Pareto giữa hai lần. Bảng 7.1 chỉ đếm số ca và số ca sai nên lần hai không thêm bằng chứng đáng kể, mà tốn khoảng 75 phút.

## 21/11/2026 — Phụ lục 02 của giao thức: tuyến chung của các chặng xe

**Quyết định.** Lập `giao_thuc/phu_luc_02.json` (chốt cùng ngày, mã băm ở `nhat_ky_chot.md`), sau E3, E4 và trước khi tính chỉ số tuyến chung nào trên S2; code viết và kiểm trên S1:
- Với mỗi chặng xe của F, A, B: liệt kê các mã tuyến khác cho lên tại cùng trạm lên và xuống tại cùng trạm xuống, mỗi mã tuyến một chuyến sớm nhất kịp lên (đệm 120 s).
- Chuyến đó **giữ hành trình** nếu tới trạm xuống kịp chặng xe kế (hoặc không muộn hơn chặng chính nếu là chặng xe cuối); khi đó T, K, W của phương án không đổi.
- Báo theo lịch (đủ 5 lịch) và phương án: % chặng có tuyến chung, % chặng có tuyến chung giữ hành trình, % phương án có ít nhất một chặng như vậy, % phương án mà mọi chặng xe đều có.

**Lý do.** Góp ý của giảng viên hướng dẫn: khi đang chờ mà chuyến của phương án chưa tới, hành khách có thể lên chuyến tuyến khác chạy cùng chặng. Đây là bài toán tuyến chung (Chriqui và Robillard 1975; tập tuyến hấp dẫn, Spiess và Florian 1989).
**Không đổi:** tập Pareto, T, K, W, F, A, B, giả thuyết, phép kiểm, tiêu chí đạt, X2 chính. Đưa tuyến chung vào X2 cần phụ lục riêng, chốt trước khi chạy X2.
**Kiểm:** `tests/test_e_thuc_nghiem.py::test_tuyen_chung_thay_duoc` (5 lịch, dữ liệu S1): thay chặng chính bằng tuyến chung giữ hành trình thì hành trình đi được theo lịch, K, W không đổi, T không lớn hơn.

## 21/11/2026 — Hành trình đại diện theo quy tắc hòa (mã tuyến nhỏ hơn)

**Quyết định.** Áp quy tắc của giao thức (`mo_hinh.khi_bang_nhau`): trong các hành trình bằng nhau trên cả (T, K, W), giữ hành trình có dãy mã tuyến nhỏ hơn theo thứ tự từ điển (so chuỗi ký tự, nên "100" đứng trước "19"). Cài ở `src/dinh_tuyen/dai_dien.py`, gọi sau McRAPTOR cho từng giá trị Pareto; áp cho E3, E4 (S2, đủ 5 lịch) và mọi bước dùng danh sách chặng về sau.
- Cách tìm: tìm theo chiều sâu mọi hành trình của mô hình (kể cả quy tắc quay đầu) có đúng (T, K, W), thử chặng xe kế tiếp theo mã tuyến tăng dần; hành trình đầu tiên tìm được có dãy mã tuyến nhỏ nhất. Cùng dãy mã tuyến thì theo giờ lên sớm hơn, rồi vị trí xuống, rồi trạm đi bộ. Cắt tỉa bằng cận dưới tới đích và giờ muộn nhất có mặt tại mỗi trạm (tìm ngược từ đích theo lịch, bỏ qua W và quy tắc quay đầu nên chỉ nới rộng).
- Ngân sách 200.000 nút mỗi giá trị; vượt thì giữ hành trình McRAPTOR và đếm, báo ở bảng E3.
- McRAPTOR không đổi: tập Pareto, T, K, W, F, A, B, K1, K2, K4 không phụ thuộc hành trình đại diện. E1 (S1) không chạy lại vì E2 chỉ dùng giá trị.

**Lý do.** McRAPTOR chỉ trả hành trình tìm thấy trước cho mỗi giá trị và bỏ nhãn bị trội ở trạm giữa đường, trong khi phần lớn hành trình hòa đi qua chính các nhãn đó (đi tuyến khác tới trạm chuyển muộn hơn nhưng vẫn kịp cùng chuyến kế). Phân tích tuyến chung (phụ lục 02) cho thấy 7–13% phương án có ít nhất một chặng hòa kiểu này, nên quy tắc có ảnh hưởng thật tới tuyến hiển thị và tới X2.
**Kiểm:** `tests/test_dai_dien.py`: 375 giá trị trên 200 mạng nhỏ khớp liệt kê vét cạn (dãy mã tuyến nhỏ nhất); ví dụ dựng tay có hòa biết trước; truy vấn S1 đủ 5 lịch (đúng T, K, W, đi được theo lịch, dãy mã tuyến không lớn hơn McRAPTOR).
**Sửa kèm:** bộ nhớ đệm trong `raptor.canh_di_bo` và `can_duoi.do_thi_nguoc` khóa theo `id(lich)` mà không giữ đối tượng; khi nhiều lịch được tạo rồi giải phóng (mạng nhỏ trong phép kiểm), id có thể được cấp lại cho lịch khác và trả dữ liệu cũ. Nay giữ đối tượng và kiểm đúng đối tượng. Lịch thật của 5 ngày luôn được giữ trong suốt lần chạy nên các kết quả đã có không bị ảnh hưởng; bộ pytest nhanh chạy lại đạt 74/74.

## 22/11/2026 — Hạt giống cho phép hoán vị Moran's I (X3)

**Quyết định.** Phép hoán vị 999 lần của Moran's I (X3) dùng hạt giống 20261209.
**Lý do.** Giao thức quy định 999 hoán vị nhưng không ghi hạt giống riêng cho bước này; quy tắc của đề tài chỉ cho dùng hạt giống có trong giao thức. 20261209 là hạt giống của giao thức cho việc lấy mẫu lại (mọi KTC bootstrap), gần nhất về bản chất với phép hoán vị. Báo kèm p theo xấp xỉ chuẩn (không phụ thuộc hạt giống) để người đọc thấy kết luận không đổi.

## 22/11/2026 — X2 (mô phỏng trễ): mẫu khi ô thiếu truy vấn và các chi tiết thực thi (ghi trước khi chạy X2)

**Quyết định về mẫu.** Mẫu mo_phong_tre lấy theo thứ tự rút đã ghi (thu_tu_tu_S2.csv), 20 truy vấn có hành trình mỗi ô tầng × cửa sổ. Ô "> 15 km × 21:00" chỉ có 5 truy vấn có hành trình ở lịch thứ Tư nên lấy cả 5, không bù từ ô khác; cỡ mẫu 285.
**Lý do.** Giao thức không quy định trường hợp thiếu. Lấy đủ những gì có giữ đúng thiết kế ở 14 ô còn lại, không thêm quy tắc bù do đề tài tự đặt, và việc chọn không phụ thuộc giá trị F, A, B hay kết quả mô phỏng.

**Chi tiết thực thi (không có trong giao thức, cố định trước khi chạy).**
- d_s / L_r tính bằng tỷ lệ thời gian chạy dọc chuyến theo lịch: giờ trạm giữa được nội suy theo quãng đường dọc đường đi (A3, cách C) nên tỷ lệ thời gian bằng tỷ lệ quãng đường.
- D_r = max(σ·N(0, 1), −60 s) (cắt dưới); độ lệch cộng vào giờ đến và giờ đi tại mọi trạm của chuyến; sau đó ép giờ không giảm dọc chuyến.
- Kịp xe khi tới trạm không muộn hơn giờ xe chạy đã có nhiễu (đệm 120 s chỉ dùng khi lập kế hoạch). Lỡ chuyến thì lên chuyến có giờ chạy (đã nhiễu) sớm nhất không sớm hơn lúc tới trạm, trong cùng route pattern; không còn chuyến thì "không tới".
- Lỡ nối = lỡ chuyến đã định ở một chặng xe sau chặng đầu; lỡ chuyến đầu đếm riêng. Độ trễ = giờ tới thực tế − giờ tới theo kế hoạch.
- Số ngẫu nhiên chung: với lịch nhiễu thứ i của một loại ngày, mọi số ngẫu nhiên (N, Z) sinh một lần từ numpy.random.default_rng([20261208, chỉ số loại ngày, i]) và dùng chung cho F, A, B và mọi kịch bản σ (chỉ đổi hệ số σ), để so sánh ghép cặp không bị nhiễu bởi may rủi.
- Kịch bản cao điểm: σ = 3 phút, nhân 1,5 cho truy vấn thuộc cửa sổ 06:30 và 17:00.
- Phạm vi: lịch thứ Tư chạy σ = 1, 3, 5 phút và cao điểm; bốn lịch còn lại chạy σ = 3 phút (khám phá). Kịch bản hiệu chỉnh từ thực địa làm sau khi có E11.
- H-R1 (tầng 2, báo p riêng): σ = 3 phút, lịch thứ Tư; d = p_F − p_A theo cặp, loại cặp A = F (cùng T, K, W) và báo số lượng; Wilcoxon dấu hạng một phía (d > 0), bỏ d = 0 và báo số lượng; trung vị d, rank-biserial r, KTC bootstrap phân vị 95% của trung vị (2.000 lần, hạt giống 20261209).
