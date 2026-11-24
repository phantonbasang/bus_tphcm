# Trợ lý xe buýt TP.HCM (web)

Web tìm lộ trình xe buýt TP.HCM theo 3 tiêu chí: **Nhanh nhất**, **Ít chuyển tuyến**, **Ít đi bộ**. Đây là phần ứng dụng của khóa luận. Web gọi thẳng thuật toán và định nghĩa đã kiểm định, nên kết quả trùng tuyệt đối với kết quả nghiên cứu.

Chi tiết kỹ thuật (kiến trúc, API, thuật ngữ, quy tắc, hạn chế): [LuanVanF_Report-WebKyThuat_v1.md](LuanVanF_Report-WebKyThuat_v1.md).

![Web](anh_chup/1440_03_tuyen_thua_hoac_di.png)

---

## 1. Chạy nhanh

Bấm đúp **`web\chay_web.bat`**. Khoảng 15–30 giây sau, trình duyệt tự mở `http://127.0.0.1:8000`.

- Giữ cửa sổ đen mở trong lúc dùng web.
- Muốn tắt: đóng cửa sổ đen, hoặc bấm `Ctrl+C` trong cửa sổ đó.

| Lệnh (PowerShell, đứng ở thư mục gốc `bus_tphcm`) | Dùng khi |
|---|---|
| `.\web\chay_web.bat` | Dùng trên máy này |
| `.\web\chay_web.bat lan` | Cho điện thoại, máy khác cùng Wi-Fi mở web (mục 5.2) |
| `.\web\chay_web.bat khong_mo` | Không tự mở trình duyệt |
| `.\web\chay_web.bat dev` | Sửa giao diện (cần Node.js) |

Đang đứng trong thư mục `web` thì bỏ `web\`: gõ `.\chay_web.bat lan`. PowerShell bắt buộc có `.\` ở đầu; thiếu nó sẽ báo "is not recognized".

Máy khác chạy lần đầu: làm mục 3 trước. Phải có **cả dự án `bus_tphcm`**, chỉ có thư mục `web` thì không chạy được (mục 3.1).

---

## 2. Online và offline

Web **tự chọn**, không phải cài đặt gì thêm:

| Tình huống | Bản đồ nền | Tìm đường, tra tuyến, tra trạm |
|---|---|---|
| Có Internet | **Online**: OpenStreetMap (OpenFreeMap), luôn mới | Chạy trên máy |
| Không có Internet | **Offline**: bản đồ lưu sẵn trên máy (`dist\ban_do`, 86 MB) | Chạy trên máy |
| Mất hoặc có mạng lại giữa chừng | Tự chuyển, không cần tải lại trang | Không ảnh hưởng |

Nhãn **Online** / **Offline** ở góc phải bản đồ cho biết đang dùng bản đồ nào.

Thử chạy offline: tắt Wi-Fi rồi mở web. Nhãn chuyển thành "Offline", tìm đường vẫn dùng bình thường.

Nếu muốn gửi bản nhẹ chỉ dùng bản đồ online: xóa thư mục `web\frontend\dist\ban_do`. Khi đó máy dùng web phải có Internet mới thấy bản đồ nền.

---

## 3. Cài lần đầu trên máy khác

### 3.1. Lấy mã nguồn: phải lấy **cả dự án**, không chỉ thư mục `web`

Thư mục `web` không tự chứa thuật toán và dữ liệu, mà gọi sang các phần của nghiên cứu. Chỉ chép riêng `web` thì web **không chạy được**.

| Phần web cần | Nằm ở | Dùng để |
|---|---|---|
| Thuật toán | `src\` (`dinh_tuyen`, `du_lieu`, `danh_gia`, `tien_ich.py`) | Tìm F, A, B; tuyến chung; đọc lịch chạy |
| Dữ liệu xe buýt | `data\gtfs\`, `data\processed\` (lịch chạy 5 loại ngày, mạng đi bộ) | Tuyến, trạm, giờ chạy, đường đi bộ |
| Định nghĩa đã khóa | `giao_thuc\dinh_nghia_chot.json`, `giao_thuc\nhat_ky_chot.md` | Web kiểm mã băm khi khởi động |
| Danh sách thư viện | `requirements.txt` (thư mục gốc), `web\backend\requirements.txt` | Tạo môi trường Python |
| Số liệu kiểm định (không bắt buộc) | `outputs\so_lieu.json` | Mục thông tin trên web |

Có hai cách lấy:

- **Từ GitHub** (nhánh `dev`), cần cài Git (https://git-scm.com/download/win):
  ```powershell
  git clone -b dev https://github.com/phantonbasang/bus_tphcm.git
  ```
  Lệnh này tải về thư mục `bus_tphcm` có đủ mọi phần ở bảng trên.
- **Nhận thư mục từ tác giả** (zip hoặc ổ cứng): chép **nguyên** thư mục `bus_tphcm`.

Đặt thư mục ở ổ C hoặc D. Đường dẫn nên không có dấu tiếng Việt, ví dụ `D:\bus_tphcm`.

**Hai thứ không có trên GitHub** (nằm trong `.gitignore`, vì nặng hoặc tự tạo lại được):

| Thiếu | Hậu quả | Cách xử lý |
|---|---|---|
| Giao diện đã build `web\frontend\dist` | Chưa có trang web để mở | Cài **Node.js LTS** (https://nodejs.org/en/download). Lần chạy đầu, `chay_web.bat` tự chạy `npm install` và `npm run build` (vài phút, cần mạng). Hoặc xin tác giả thư mục `dist` (khoảng 90 MB, đã kèm bản đồ offline), giải nén vào đúng chỗ `web\frontend\dist`: khi đó không cần Node.js |
| Bản đồ offline `web\frontend\public\ban_do` (86 MB) | Web chỉ dùng bản đồ online, cần Internet để thấy bản đồ nền. Tìm đường, tra tuyến, tra trạm vẫn chạy bình thường | Xin tác giả thư mục `ban_do`, chép vào `web\frontend\public\ban_do`, xóa `web\frontend\dist`, chạy lại `chay_web.bat` để build lại. Hoặc nhận thẳng thư mục `dist` như dòng trên |

Nhận nguyên thư mục từ tác giả thì đã có đủ cả hai, bỏ qua bảng này.

### 3.2. Cài đặt

**Cần tải**

| Thứ cần tải | Lấy ở đâu | Bắt buộc? |
|---|---|---|
| Mã nguồn dự án | Mục 3.1 | Có |
| Miniconda (Windows 64-bit) | https://www.anaconda.com/download/success (mục Miniconda). Tải thẳng: https://repo.anaconda.com/miniconda/Miniconda3-latest-Windows-x86_64.exe | Có, trừ khi máy đã có Anaconda |
| Thư viện Python | Tự tải bằng lệnh ở bước 2, 3 | Có |
| Node.js LTS | https://nodejs.org/en/download | Khi thiếu thư mục `web\frontend\dist` (lấy từ GitHub thì luôn thiếu) |
| Git | https://git-scm.com/download/win | Khi lấy mã từ GitHub |

Dữ liệu xe buýt (eBMS lưu ngày 09/10/2026) và đường phố (OSM) đã có sẵn trong dự án. Không tải lại, vì bản tải mới sẽ làm kết quả lệch với nghiên cứu.

**Các bước** (làm một lần, khoảng 20–40 phút, cần Internet)

1. Cài Miniconda: chọn **Just Me**, giữ mặc định.
2. Mở **Anaconda Prompt** (tìm trong menu Start), gõ (thay `D:\bus_tphcm` bằng chỗ bạn đặt thư mục):
   ```
   cd /d D:\bus_tphcm
   conda create -n bus_tphcm -c conda-forge --override-channels python=3.12.16 --file requirements.txt -y
   conda env config vars set PYTHONNOUSERSITE=1 -n bus_tphcm
   ```
3. Vẫn trong Anaconda Prompt:
   ```
   conda activate bus_tphcm
   pip install -r web\backend\requirements.txt
   ```
4. Bấm đúp `web\chay_web.bat`. Những lần sau chỉ cần bước này.

**Lỗi thường gặp**

| Hiện tượng | Cách xử lý |
|---|---|
| "Không bật được môi trường conda bus_tphcm" | Làm lại bước 2, 3. Kiểm bằng `conda env list` |
| Báo cổng 8000 đang bận (`10048`) | Đang có một cửa sổ web khác chạy: đóng nó đi |
| `chay_web.bat : The term ... is not recognized` | PowerShell cần `.\` ở đầu: gõ `.\chay_web.bat` (trong thư mục `web`) hoặc `.\web\chay_web.bat` (ở thư mục gốc) |
| "Không kết nối được hệ thống tìm đường" | Cửa sổ đen đã bị đóng: chạy lại `chay_web.bat` |
| Trang trắng | Thiếu `web\frontend\dist`: cài Node.js rồi chạy lại `chay_web.bat`, tệp sẽ tự build |
| Python tắt ngang không báo lỗi | Đừng chạy `python` trực tiếp; luôn chạy qua `chay_web.bat` |

---

## 4. Chức năng và cách dùng

| Chức năng | Thao tác |
|---|---|
| Chọn điểm đi, điểm đến | Gõ tên trạm, địa điểm hoặc số nhà (có gợi ý, gõ không dấu cũng được); hoặc bấm lên bản đồ rồi chọn "Điểm đi"/"Điểm đến"; hoặc bấm nút ◎ (vị trí của tôi). Kéo ghim trên bản đồ để chỉnh |
| Đổi chiều | Nút ⇅ cạnh hai ô |
| Giờ đi | "Đi bây giờ" hoặc "Chọn giờ khác" |
| Ngày đi | Chọn ngày/tháng/năm. Web hiện thứ của ngày đó và tự dùng đúng lịch chạy (Thứ 2, Thứ 3–5, Thứ 6, Thứ 7, Chủ nhật) |
| Chọn tiêu chí | **Nhanh nhất** · **Ít chuyển tuyến** · **Ít đi bộ** |
| Đọc thẻ lộ trình | Chuỗi tuyến (🚶 › 148 › 72-1), số phút, giờ tới, giá vé, quãng đi bộ, số lần đổi xe, "Xe 148 tới sau 9′" (xe đầu tiên tới trạm sau bao lâu), "lỡ xe +60′" (lỡ một chuyến thì tới muộn thêm bao lâu) |
| Tuyến thưa chuyến | Nhãn cam **"72-1: 60′ đợi/chuyến"**: tuyến này thưa, lỡ chuyến phải đợi 60 phút |
| Hoặc đi | Các lộ trình khác để chọn, mỗi dòng ghi giờ tới, chênh lệch (+4′) và tần suất (↻ 12′). Bấm một dòng để xem lộ trình đó |
| Chi tiết lộ trình | Từng chặng: đi bộ, lên xe ở trạm nào, chờ bao lâu, đi qua mấy trạm, tần suất, "lỡ → 09:30" |
| Bản đồ | Đường đi của các lộ trình. Bấm đường mờ hoặc nhãn phút để chọn lộ trình khác |
| Điểm xa trạm | Không có trạm trong 500 m đi bộ thì web tìm đường từ trạm gần nhất và ghi đoạn **xe ôm** (ví dụ "xe ôm 2,2 km") |
| Tuyến xe buýt | Danh sách tuyến, ô lọc theo số hoặc tên; mỗi tuyến có lượt đi/về, trạm dừng, giờ chạy theo ngày |
| Trạm dừng | Tìm trạm; xem tuyến qua trạm, chuyến kế tiếp; nút "Đi từ trạm này", "Đến trạm này" |
| Chia sẻ | Nút "Sao chép đường dẫn": người nhận mở ra thấy đúng lộ trình đó |
| Thử nhanh | Dòng "Thử ví dụ" dưới nút Tìm đường |

Giờ trên web là **lịch chạy** của eBMS, không phải vị trí xe thực tế, nên xe có thể lệch vài phút. Mỗi đoạn đi bộ (ra trạm, đổi xe, tới nơi) không quá 500 m, đi bộ 1,33 m/s.

---

## 5. Demo cho hội đồng

### 5.1. Trên máy của bạn (nối máy chiếu)

**Trước buổi bảo vệ:** chạy thử một lần; cắm sạc; tắt chế độ ngủ của máy.

**Khi demo:** bấm đúp `web\chay_web.bat`, chờ trình duyệt mở, rồi làm theo kịch bản dưới đây. Có thể mở sẵn các đường dẫn trong cột "Mở nhanh"; chúng dùng ngày bảo vệ 23/12/2026 (thứ Tư).

| # | Muốn cho xem | Cách làm | Mở nhanh |
|---|---|---|---|
| 1 | Ba tiêu chí | Bấm "Thử ví dụ"; bấm lần lượt Nhanh nhất, Ít chuyển tuyến, Ít đi bộ | |
| 2 | Tuyến thưa và "Hoặc đi" | ĐH Công nghiệp → Sân bay Tân Sơn Nhất, 08:00 | [mở](http://127.0.0.1:8000/?di=10.821984,106.687491&tdi=Tr%C6%B0%E1%BB%9Dng%20%C4%90H%20C%C3%B4ng%20nghi%E1%BB%87p&den=10.815592,106.66383&tden=S%C3%A2n%20bay%20T%C3%A2n%20S%C6%A1n%20Nh%E1%BA%A5t&mden=1945&gio=08:00&d=2026-12-23) |
| 3 | Chọn ngày | Đổi ngày sang Chủ nhật 27/12/2026, bấm Tìm đường: web dùng lịch Chủ nhật | |
| 4 | Điểm xa trạm, xe ôm | ĐH Công nghiệp → một điểm ở Vũng Tàu | [mở](http://127.0.0.1:8000/?di=10.821984,106.687491&tdi=Tr%C6%B0%E1%BB%9Dng%20%C4%90H%20C%C3%B4ng%20nghi%E1%BB%87p&den=10.40,107.10&gio=07:00&d=2026-12-23) |
| 5 | Tra tuyến, tra trạm | Mục "Tuyến xe buýt" → tuyến 19; mục "Trạm dừng" | [tuyến 19](http://127.0.0.1:8000/#tuyen/41) |
| 6 | Chạy offline | Tắt Wi-Fi: nhãn bản đồ chuyển "Offline", tìm đường vẫn chạy | |

### 5.2. Cho giảng viên dùng điện thoại

**Làm một lần trên máy tính** (đã làm rồi thì bỏ qua)

1. Đặt mạng Wi-Fi đang dùng là **Riêng tư**: Settings → Network & Internet → Wi-Fi → bấm tên mạng → **Network profile type: Private network**. Mạng để **Public** thì Windows chặn điện thoại truy cập.
2. Mở cổng 8000 cho mạng riêng. Bấm Start, gõ **PowerShell**, bấm chuột phải → **Run as administrator** → **Yes**. Cửa sổ phải có chữ *Administrator* trên thanh tiêu đề; cửa sổ thường sẽ báo `Access is denied`. Dán lệnh:
   ```powershell
   New-NetFirewallRule -DisplayName "Web xe buyt (cong 8000)" -Direction Inbound -Protocol TCP -LocalPort 8000 -Action Allow -Profile Private
   ```
   Thành công thì hiện một khối thông tin có dòng `Enabled : True`. Cách không gõ lệnh: chạy web ở bước 4, khi Windows hỏi tường lửa cho Python thì tích **Private networks** → **Allow access**.

**Mỗi lần demo**

3. Cho máy tính và điện thoại của giảng viên vào **cùng một mạng Wi-Fi**. Ở trường, cách chắc ăn nhất là bật **điểm phát Wi-Fi 4G trên điện thoại của bạn** cho cả hai cùng vào, vì Wi-Fi trường thường chặn các máy nhìn thấy nhau. Mạng mới thì đặt là Private như bước 1.
4. Chạy web ở chế độ mạng LAN:
   ```powershell
   .\web\chay_web.bat lan
   ```
   (đang ở trong thư mục `web` thì gõ `.\chay_web.bat lan`). Cửa sổ đen in ra địa chỉ IP của máy, ví dụ `IPv4 Address . . . : 192.168.1.9`, và dòng `Uvicorn running on http://0.0.0.0:8000`.
5. Trên máy tính, mở Edge với địa chỉ `http://192.168.1.9:8000` (thay bằng IP vừa in ra, **không dùng** `127.0.0.1`). Trang mở được nghĩa là mạng đã thông.
6. Tạo mã QR cho giảng viên quét:
   - Edge: **bấm chuột phải vào chỗ trống ở khung bên trái** (đừng bấm lên bản đồ, vì chuột phải trên bản đồ dùng để xoay) → **Tạo mã QR cho trang này**. Có thể bấm **Tải xuống** để lưu mã thành ảnh.
   - Chrome: bấm chuột phải lên trang → **Tạo mã QR cho trang này**.
7. Giảng viên dùng camera điện thoại quét mã, hoặc gõ thẳng `http://192.168.1.9:8000` (có `http://`). Khi điện thoại vào được, cửa sổ đen hiện các dòng bắt đầu bằng IP của điện thoại (`192.168.1.x`).

**Lưu ý**

- **IP đổi khi đổi mạng.** Đến chỗ demo, chạy lại bước 4 để xem IP mới rồi tạo mã QR mới; mã tạo ở nhà sẽ không dùng được.
- Nút ◎ "vị trí của tôi" không chạy trên điện thoại khi mở qua địa chỉ IP, vì trình duyệt chỉ cho lấy vị trí trên trang HTTPS. Giảng viên chọn điểm bằng ô tìm kiếm hoặc bấm lên bản đồ.
- Web không có đăng nhập: ai cùng mạng có địa chỉ đều mở được. Chỉ bật chế độ `lan` ở mạng nhà hoặc điểm phát của bạn, xong thì tắt cửa sổ đen. Muốn đóng hẳn cổng 8000 (PowerShell quyền quản trị):
  ```powershell
  Remove-NetFirewallRule -DisplayName "Web xe buyt (cong 8000)"
  ```

| Điện thoại không mở được | Cách xử lý |
|---|---|
| Quay vòng rồi báo không kết nối | Mạng đang là Public, hoặc chưa mở cổng: làm lại bước 1, 2 |
| Máy tính mở `http://IP:8000` cũng không được | Web chưa chạy chế độ `lan`: tắt cửa sổ đen, chạy lại bước 4 |
| Máy tính mở được, điện thoại không | Hai máy khác mạng, hoặc Wi-Fi chặn các máy nhìn thấy nhau: dùng điểm phát 4G (bước 3) |
| `Access is denied` khi chạy lệnh ở bước 2 | PowerShell chưa chạy bằng quyền quản trị: mở lại bằng **Run as administrator** |

---

## 6. ERD và các sơ đồ

### 6.1. ERD (sơ đồ thực thể – liên kết)

![ERD](so_do/S2_erd.png)

Web **không dùng hệ quản trị cơ sở dữ liệu**: dữ liệu là các tệp (GTFS dạng CSV, lịch chạy dạng mảng), nạp vào bộ nhớ khi khởi động. ERD mô tả cấu trúc quan hệ của các tệp đó.

| Thực thể | Nghĩa | Liên kết chính |
|---|---|---|
| `AGENCY` | Đơn vị vận hành | một đơn vị có nhiều tuyến |
| `ROUTES` | Tuyến xe (18, 148, 72-1…) | một tuyến có nhiều chuyến |
| `TRIPS` | Một chuyến xe chạy trong ngày | thuộc một tuyến, một lịch (`service_id`), một đường vẽ (`shape_id`) |
| `STOP_TIMES` | Giờ xe tới, rời từng trạm của một chuyến | nối `TRIPS` với `STOPS` |
| `STOPS` | Trạm dừng (tên, tọa độ, hỗ trợ xe lăn) | một trạm có nhiều giờ dừng |
| `CALENDAR` | Lịch theo thứ (Thứ 2 … Chủ nhật), hiệu lực 10/10–31/12/2026 | một lịch áp cho nhiều chuyến |
| `SHAPES` | Các điểm của đường xe chạy, để vẽ bản đồ | một đường vẽ dùng cho nhiều chuyến |
| `FARE_ATTRIBUTES`, `FARE_RULES` | Giá vé và tuyến áp dụng | giá vé gắn với tuyến |
| `DI_BO_GIUA_TRAM` | Cặp trạm cách nhau ≤ 500 m, mét theo đường phố | sinh ra từ `STOPS` và bản đồ OSM |
| `ROUTE_PATTERN` | Tuyến tách theo dãy trạm, để thuật toán RAPTOR chạy đúng | gồm nhiều chuyến cùng dãy trạm |
| `LICH_CHAY` | 5 loại lịch: T2, T3–5, T6, T7, CN | mỗi loại có các route pattern của ngày đó |
| `DIA_DIEM_OSM` | Địa điểm cho ô tìm kiếm (trường, chợ, sân bay…) | mỗi địa điểm gắn một trạm làm điểm đón |

**Đọc ký hiệu:** `PK` là khóa chính, `FK` là khóa ngoại. Đường nối hai thực thể có đầu "chân gà": `||--o{` là một – nhiều (có thể 0), `||--|{` là một – nhiều (ít nhất 1), `||--o|` là một – không hoặc một.

**Tự vẽ hoặc sửa ERD**

Mã ERD nằm ở `web\so_do\S2_erd.mmd`, viết bằng **Mermaid** (mô tả sơ đồ bằng chữ). Mỗi thực thể viết `TEN { kieu ten_cot PK }`, mỗi quan hệ viết `A ||--o{ B : "nhãn"`. Có bốn cách dùng, cách đầu dễ nhất:

1. **Mermaid Live Editor** (https://mermaid.live): mở tệp `.mmd` bằng Notepad, chép toàn bộ, dán vào khung Code; hình hiện bên phải. Bấm Actions → PNG hoặc SVG để tải ảnh về đưa vào luận văn.
2. **draw.io** (https://app.diagrams.net): Arrange → Insert → Advanced → Mermaid, dán mã, bấm Insert. Sau đó kéo, chỉnh màu bằng tay, rồi File → Export as → PNG.
3. **VS Code**: cài tiện ích "Markdown Preview Mermaid Support" để xem trực tiếp.
4. Muốn ERD kiểu bảng cơ sở dữ liệu: dùng **dbdiagram.io** (https://dbdiagram.io), viết theo cú pháp DBML, ví dụ:
   ```
   Table routes { route_id varchar [pk]
     route_short_name varchar }
   Table trips { trip_id varchar [pk]
     route_id varchar [ref: > routes.route_id] }
   ```

Các sơ đồ khác cũng sửa theo cùng cách: tệp `.mmd` trong `web\so_do\`.

### 6.2. Các sơ đồ khác (`web\so_do\`)

| Tệp | Sơ đồ |
|---|---|
| `S1_tong_quat` | Tổng quát: front-end, back-end, lõi định tuyến, dữ liệu; cạnh quy trình dữ liệu và thực nghiệm |
| `S3_luong_du_lieu` | Luồng dữ liệu: eBMS → làm sạch → GTFS → lịch 5 ngày → web |
| `S4_tuan_tu_tim_duong` | Tuần tự một lần tìm đường |
| `S5_ca_su_dung` | Ca sử dụng của hành khách |
| `S6_trien_khai` | Triển khai trên máy cá nhân |

---

## 7. Kiểm thử

Chạy (ở thư mục gốc, trong Anaconda Prompt đã `conda activate bus_tphcm`):
```
python -s -m web.tests.kiem_web W1 W2 W3 W4 W5
```

| Mã | Kiểm gì | Kết quả |
|---|---|---|
| W1 | Toàn bộ 1.200 truy vấn mẫu S2: web trả F, A, B trùng kết quả nghiên cứu | Đạt 1.200/1.200 |
| W2 | 5 loại lịch × 200 truy vấn: đúng lịch theo ngày | Đạt 1.000/1.000 |
| W3 | 200 truy vấn theo tọa độ (điểm bất kỳ, vùng ven) | Đạt 200/200 |
| W4 | 12 ca nhập sai: báo lỗi tiếng Việt rõ ràng | Đạt 12/12 |
| W5 | Tốc độ qua mạng thật, 100 truy vấn | Đạt: 50% truy vấn dưới 192 ms, 90% dưới 818 ms |

Kết quả chi tiết: `web\tests\ket_qua\`.

---

## 8. Thư mục

| Đường dẫn | Nội dung |
|---|---|
| `web\chay_web.bat` | Tệp chạy |
| `web\backend\` | Back-end (Python, FastAPI) gọi thuật toán của nghiên cứu |
| `web\frontend\` | Giao diện (React, MapLibre); `dist\` là bản đã build |
| `web\tests\` | Kiểm thử W1–W5 |
| `web\so_do\` | Sơ đồ (Mermaid và ảnh PNG) |
| `web\anh_chup\` | Ảnh chụp giao diện (máy tính 1440 px, điện thoại 390 px) |
| `web\LuanVanF_Report-WebKyThuat_v1.md` | Tài liệu kỹ thuật |
