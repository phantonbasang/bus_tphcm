import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// - react(): JSX và tự tải lại khi sửa mã.
// - tailwindcss(): Tailwind CSS bản 4 (chỉ cần dòng @import "tailwindcss" trong src/index.css).
// - proxy: mọi đường dẫn /api chuyển sang back-end FastAPI ở cổng 8000, nên không cần CORS.
// - worker.format 'es': worker của MapLibre (bản 6) chạy dạng module, khi build phải giữ dạng ES.
// Bản đồ nền tự chọn lúc chạy: có mạng thì online, không thì đọc thư mục ban_do trên máy (xem src/kieu_ban_do.js).
export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
  worker: { format: 'es' },
})