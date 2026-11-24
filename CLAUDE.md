# Dự án: Khóa luận tìm đường xe buýt đa tiêu chí TP.HCM (làm lại từ đầu)

Đề tài: *Xây dựng hệ thống trợ lý thông minh hỗ trợ tìm kiếm và đề xuất lộ trình xe buýt theo đa tiêu chí tại TP.HCM.*
Mốc: nộp GVHD trước 06/12/2026, bảo vệ 23/12/2026.

## Ghi chú về git

Kế hoạch v5 nhắc tới "commit" ở nhiều chỗ. Trong giai đoạn chưa dùng git, hiểu "commit" là "chốt và tạo bản lưu" theo quy tắc 2 và 5 dưới đây.

## Đọc trước khi làm bất cứ việc gì

1. `LuanVanF_Report-KeHoachLamLai3Ngay_v5.md`: kế hoạch đầy đủ. **Phần IX ghi đè các phần trước khi có mâu thuẫn.**
2. `LuanVanF_Brief-DeXuatThuatToan_v1.md`: định nghĩa, mệnh đề, 16 phép kiểm `pytest`, nguồn chuẩn của từng phép kiểm.
3. **`LuanVanF_Brief-GiaoThucThucNghiem_v2.md` (bản 1 đã hết hiệu lực, không dùng): nguồn duy nhất về mẫu, thực nghiệm, giả thuyết, phép kiểm thống kê.** `giao_thuc_v2.json` viết từ tài liệu này. Về thực nghiệm và kiểm định, tài liệu này đúng hơn kế hoạch v5 và Brief thuật toán. Mọi quyết định đã chốt (mục 5 và 12), không còn chỗ chờ. Kế hoạch v5 có nhắc "bản 2": không có tệp đó, mọi nội dung cần thiết đã nằm trong tài liệu số 3.

Thứ tự ưu tiên khi mâu thuẫn: tài liệu số 3 (thực nghiệm, kiểm định) > Brief thuật toán (định nghĩa, phép kiểm phần mềm) > kế hoạch v5. Khi các tài liệu và yêu cầu trong cuộc trò chuyện mâu thuẫn, dừng lại và hỏi.

## Quy tắc bắt buộc

1. **`F:\Luan van new` chỉ được đọc.** Được đọc để tham khảo code cũ và chép dữ liệu eBMS thô. Tuyệt đối không ghi, sửa, xóa, đổi tên hay chạy lệnh làm thay đổi bất cứ thứ gì trong đó. Mọi việc làm trong `F:\bus_tphcm`.
2. **Khóa trước, chạy sau.** `giao_thuc\giao_thuc_v2.json` phải được **chốt** **trước** khi sinh mẫu S1, S2. `giao_thuc\dinh_nghia_chot.json` phải được **chốt** **trước** khi chạy bất cứ gì trên S2. "Chốt" nghĩa là: tự tính mã băm SHA-256, ghi vào `giao_thuc\nhat_ky_chot.md` (tên tệp, mã băm, ngày giờ), tạo bản lưu (mục 5), rồi làm tiếp. **Không** dừng lại hay yêu cầu người dùng gửi email. Sau khi chốt, không sửa hai tệp này.
3. **Không chỉnh định nghĩa, ngưỡng, tham số hay phép kiểm dựa trên kết quả của S2.** Kết quả ra sao báo đúng như vậy, kể cả khi không đạt.
4. **Không viết lại thuật toán để chạy nhanh hơn** khi 16 phép kiểm chưa qua hết. Đúng trước, nhanh sau. Mục tiêu tốc độ (trung vị < 300 ms) bản cũ đã đạt.
5. **Chưa dùng git** (người dùng quyết định; sẽ khởi tạo git khi làm xong). Không chạy `git init` hay lệnh git nào nếu người dùng chưa yêu cầu. Thay vào đó, ở 4 mốc (chốt giao thức; sinh xong S1, S2; chốt định nghĩa; xong kết quả S2) tạo **bản lưu** `_ban_luu\<YYYYMMDD-HHMM>_<moc>.zip` gồm `giao_thuc\`, `src\`, `tests\`, `outputs\` (không gồm dữ liệu thô), rồi ghi tên bản lưu và mã băm vào `giao_thuc\nhat_ky_chot.md`. Mã băm SHA-256 mọi tệp dữ liệu ghi vào `outputs\bang_bam.csv`.
6. **Không bịa số liệu.** Mọi con số trong bảng, hình, bài viết phải sinh từ code và lưu ở `outputs\`. Các số dùng trong bài ghi vào `outputs\so_lieu.json`.
7. **Hạt giống ngẫu nhiên** lấy từ giao thức (S1: 20261121, S2: 20261122, mẫu phụ và mô phỏng: ghi trong giao thức). Không dùng hạt giống khác.
8. Không tải lại dữ liệu eBMS; dùng bản đã lưu ngày 09/10/2026.
9. **Mạng đi bộ OSM không tải mới.** Bản đồ OSM thay đổi hằng ngày, tải lại sẽ làm khoảng cách đi bộ khác bản cũ. Trước bước A6: tìm tệp OSM hoặc đồ thị đi bộ đã lưu của bản cũ trong `F:\Luan van new` (chỉ đọc), chép sang `data\raw\osm\`, ghi ngày của tệp vào `data\raw\osm\_thong_tin.json`. Chỉ khi không có mới tải, tải đúng một lần, lưu lại kèm ngày tải, và báo người dùng rằng A6 sẽ không khớp tuyệt đối với bản cũ.
10. **Chạy lại phải ra y hệt.** Sau mỗi bước, chạy lại bước đó lần hai, so mã băm các tệp đầu ra (với parquet: so nội dung bảng sau khi sắp xếp). Khác nhau thì tìm nguyên nhân (thứ tự duyệt, hạt giống, chạy song song) trước khi làm tiếp. Các bước A1–A4, A6 còn được đối chiếu với dữ liệu cũ **chỉ để kiểm code** (quy tắc 11); lệch thì dừng và báo, không chỉnh số cho khớp.

11. **Đây là bản làm mới, chốt theo cách tối ưu nhất; không so với bản cũ.** Trong `giao_thuc\`, nhật ký chốt, mọi bảng trong `outputs\bang\`, mọi hình, `outputs\so_lieu.json` và notebook: chỉ ghi **quyết định cuối cùng và lý do**. Không nhắc "bản cũ", "Sửa đổi 01–04", "dự án cũ", không có cột hay dòng so sánh với bản cũ.
   - Ngoại lệ duy nhất: đối chiếu dữ liệu A1–A6 với dữ liệu cũ để kiểm code đúng. Kết quả đối chiếu chỉ ghi trong `outputs\log\kiem_noi_bo\`, không đưa vào bảng hay số liệu dùng cho bài viết.
   - Việc cần làm ngay: chuyển `A3_doi_chieu_ban_cu.*`, `A4_doi_chieu_gtfs_cu.*` sang `outputs\log\kiem_noi_bo\`; bỏ cột `so_luong_ban_cu`, `khop_ban_cu` khỏi `B_van_de_du_lieu.*` (giữ bản có cột đó trong `kiem_noi_bo`); bỏ dòng ghi chú nhắc `F:\Luan van new` trong bảng.
   - Các định nghĩa (B0, B1, B2, quy tắc quay đầu, K2, số vòng) lấy đúng theo mục 5 và 12 của đặc tả bản 2, ghi như định nghĩa của đề tài, không ghi nguồn gốc từ bản cũ.

## Sáu việc phải có trong giao thức trước khi chốt (kế hoạch, mục IX.6)

- Giờ xuất phát ngẫu nhiên đều trong cửa sổ ±30 phút quanh 06:30, 09:00, 12:00, 17:00, 21:00
- Câu định nghĩa quần thể nghiên cứu
- K2 mới: trung vị W_A − W_B trên các cặp A ≠ B ≥ 200 m (người dùng xác nhận với thầy trước)
- Phân cấp kết quả: chính (K1, K2, K4, Holm) / phụ ghi trước (H-R1, tỷ lệ điểm không hỗ trợ) / khám phá
- Mô hình đi bộ: giữa hai chuyến tổng đi bộ ≤ 500 m theo đường phố; T tính từ giờ truy vấn, gồm chờ ở trạm đầu
- Lưới 108 bộ hệ số, H-R1, mô hình nhiễu X2, danh sách biến X4

## Cấu trúc thư mục

```
F:\bus_tphcm\
├── giao_thuc\        giao_thuc_v2.json, dinh_nghia_chot.json, nhat_ky_thay_doi.md
├── data\raw\         JSON eBMS (chép từ thư mục cũ)
├── data\interim\  data\processed\  data\gtfs\
├── src\du_lieu\  src\dinh_tuyen\  src\mau\  src\danh_gia\  src\hinh\
├── tests\            16 phép kiểm pytest
├── notebooks\        nơi người dùng chạy từng bước (Run All); chỉ gọi hàm trong src
├── outputs\bang\  outputs\hinh\  outputs\log\
└── requirements.txt  ghim phiên bản
```

## Thứ tự làm việc

Theo đường găng ở kế hoạch, mục IX.5:

1. **Ngày 1:** A1–A4, A6, A7 (dữ liệu); C1–C2 và các mục A1, A3, A6 trong Brief (mô hình đi bộ, Pareto không làm tròn, FIFO): **phải xong trước E1**; D0 chốt giao thức (theo quy tắc 2); D1–D2 sinh và kiểm mẫu.
2. **Ngày 2:** E1 → E2 (chốt định nghĩa theo quy tắc 2) → E3 → F1.
3. **Ngày 3 trở đi:** theo kế hoạch.

**Tầng 1 phải xong trước khi làm tầng 2.** Tầng 2 theo thứ tự: X2 mô phỏng trễ → đối chiếu R5 → ablation → X3 không gian → X4 hồi quy.
**Web làm sau cùng**, chỉ khi qua cổng nghiệm thu (kế hoạch, Phần VI).

## Cách người dùng chạy: notebook là giao diện, `src\` là nơi chứa code

Người dùng quen chạy bằng notebook. Vì vậy:

- **Mỗi giai đoạn một notebook**, đặt tên theo thứ tự: `01_A_du_lieu.ipynb`, `02_B_kham_pha.ipynb`, `03_C_thuat_toan.ipynb`, `04_D_mau.ipynb`, `05_E_thuc_nghiem.ipynb`, `06_F_danh_gia.ipynb`. Mỗi bước (A1, A2…) là một phần có tiêu đề markdown nói bước đó làm gì và điều kiện đạt.
- **Mỗi ô code chỉ gọi hàm trong `src\`** rồi hiển thị bảng kiểm Đạt/Không đạt, bảng hoặc hình kết quả. Không viết logic tính toán trong notebook. Người dùng bấm Run All là chạy được cả giai đoạn và thấy kết quả ngay dưới ô.
- Notebook phải chạy lại từ đầu (Restart & Run All) mà không lỗi và ra cùng kết quả. Lưu notebook **kèm đầu ra** để mở ra xem là thấy kết quả.
- **Việc chạy trên 10 phút** (E1, E3, E4, E5, E7, E12): ô trong notebook chỉ in ra lệnh PowerShell để người dùng chạy riêng, và một ô khác đọc kết quả khi chạy xong. Lý do: chạy hàng giờ trong notebook dễ mất kết quả khi kernel chết, và chạy song song trong Jupyter trên Windows hay lỗi.
- Code vẫn nằm trong `.py` ở `src\` vì `pytest` và các script chạy lâu cần như vậy.

## Việc chạy lâu (trên 10 phút)

- **Ước lượng trước:** chạy thử 20 cặp, đo thời gian, nhân ra tổng thời gian; báo người dùng trước khi chạy thật.
- **Lưu từng phần, chạy tiếp được:** ghi kết quả theo lô (mỗi 50 cặp một tệp parquet trong thư mục tạm của bước). Chạy lại thì bỏ qua lô đã xong. Mất điện hay máy ngủ không mất kết quả.
- **Chạy song song theo cặp** (`multiprocessing`, số tiến trình = số nhân CPU − 1) cho E1, E3, E4, E5, E8, E12. Các truy vấn độc lập nhau nên kết quả không đổi; phải kiểm lại trên 20 cặp rằng chạy song song và chạy tuần tự cho kết quả giống hệt nhau.
- **Riêng E7 (đo tốc độ) chạy tuần tự, một tiến trình**, không chạy kèm việc nặng khác, để số đo công bằng.
- **Không bắt người dùng chờ:** việc trên 10 phút thì viết thành script `python -m src.<...>`, hướng dẫn người dùng chạy trong một cửa sổ PowerShell riêng (ghi log vào `outputs\log\`). Sau đó đọc log để kiểm tra, không giữ phiên chờ hàng giờ.
- **pytest phải nhanh:** phép kiểm thường chạy dưới 5 phút. Phép kiểm chậm (vét cạn 500 mạng, so Dijkstra trên nhiều cặp) gắn nhãn `@pytest.mark.cham`; chạy nhanh bằng `pytest -m "not cham"` sau mỗi lần sửa, chạy đủ bằng `pytest` một lần trước mỗi mốc chốt.

## Quy chuẩn code

- Python, tách hàm vào `src\`, có docstring tiếng Việt ngắn.
- Đường dẫn tương đối từ gốc dự án (dùng `pathlib`), không dùng đường dẫn cứng.
- Mỗi hình: một tệp `src\hinh\<mã_hình>.py`, xuất PNG 300 dpi + CSV dữ liệu vẽ vào `outputs\hinh\`. Màu cố định: F xanh dương, A cam, B xanh lá (Okabe–Ito).
- Mỗi bảng: CSV + .md trong `outputs\bang\`.
- Chạy `pytest` sau mỗi thay đổi ở `src\dinh_tuyen\`.

## Ngôn ngữ và đặt tên

- Trao đổi với người dùng bằng tiếng Việt có đầy đủ dấu. Ngắn gọn, nói rõ cái gì là sự thật, giả định hay ý kiến.
- Tài liệu bàn giao đặt tên `project_content-type_vN.ext`, ví dụ `LuanVanF_Report-KetQuaS2_v1.md`. Đã có tệp cùng tên thì tăng số phiên bản.

## Giai đoạn web (H)

Đọc `LuanVanF_Brief-WebHeThong_v2.md` trước khi làm web (bản 1 hết hiệu lực, không dùng). Bản 2 có quy trình làm trọn H0–H7, đặc tả tìm địa điểm tiếng Việt, điểm dừng bắt buộc ở mục 13.2. Nguyên tắc bắt buộc: máy chủ gọi thẳng hàm trong `src\`, định nghĩa đọc từ `giao_thuc\dinh_nghia_chot.json`, lịch theo đúng loại ngày, không viết lại thuật toán. Web cũ ở `F:\Luan van new` và bản thiết kế lại ở `F:\Bus` chỉ đọc. Mọi thứ của web nằm trong `web\` (`backend\`, `frontend\`, `tests\`, `anh_chup\`), tách khỏi phần nghiên cứu; web không ghi gì vào `src\`, `tests\`, `outputs\`, `giao_thuc\`, `data\`. Không thay đổi kết quả nghiên cứu nào.
