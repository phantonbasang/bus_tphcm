# Bản đồ nền ngoại tuyến

Back-end (tìm đường, gợi ý địa điểm, tra tuyến, tra trạm) chạy hoàn toàn trên máy. Front-end cần mạng cho hai thứ: bản đồ nền và phông chữ của bản đồ. Thư mục `public\ban_do\` chứa sẵn cả hai, nên khi có thư mục này thì web chạy được không cần Internet.

## Cách hoạt động

- `vite.config.js` kiểm có tệp `public/ban_do/tphcm.pmtiles` hay không (lúc build hoặc lúc chạy `npm run dev`).
  - Có: `src/kieu_ban_do.js` dựng kiểu bản đồ "light" của Protomaps, đọc ô bản đồ, phông, biểu tượng từ máy.
  - Không: dùng bản đồ nền OpenFreeMap trực tuyến.
- Phông chữ giao diện Be Vietnam Pro đóng gói bằng `@fontsource`, không gọi Google Fonts.
- Các lớp của ứng dụng (đường xe, đường đi bộ, trạm, nhãn phút) vẽ từ dữ liệu back-end trả về, không phụ thuộc bản đồ nền.

`public\ban_do\` (86 MB) không đưa lên git. Có sẵn thư mục này thì chép vào và build lại (`npm run build`).

## Tạo lại thư mục bản đồ nền (chỉ khi không có bản sẵn)

Cần mạng, làm một lần trong `web\frontend`:

1. `npm install`
2. `npm run ban-do-offline`. Script:
   - tải công cụ pmtiles vào `tools\`;
   - cắt bản đồ nền vùng 105,9–107,7° Đ × 10,2–11,7° B từ bản dựng của Protomaps vào `public\ban_do\tphcm.pmtiles`;
   - tải phông chữ và biểu tượng bản đồ vào `public\ban_do\fonts\`, `public\ban_do\sprites\`.
3. `npm run build`.

Bản đồ nền chỉ dùng để hiển thị. Khoảng cách đi bộ trong tìm đường tính trên mạng đi bộ OSM đã lưu của phần nghiên cứu (`data\raw\osm\`), không dùng bản đồ nền này.

## Kiểm tra

Tắt wifi, chạy `web\chay_web.bat`, bấm "Thử ví dụ". Bản đồ phải hiện đủ đường phố, nhãn tiếng Việt và ba phương án.
