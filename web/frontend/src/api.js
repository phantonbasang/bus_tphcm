// Mọi lời gọi tới back-end (FastAPI, web/backend/api.py) đi qua tệp này.
// Lúc phát triển, Vite chuyển các đường dẫn /api sang http://127.0.0.1:8000 (xem vite.config.js),
// nên front-end và back-end coi như cùng một địa chỉ, không vướng CORS.

async function docJson(r) {
  const duLieu = await r.json().catch(() => ({}))
  if (!r.ok) {
    const chiTiet = typeof duLieu.detail === 'string' ? duLieu.detail : JSON.stringify(duLieu.detail ?? '')
    throw new Error(chiTiet || `Hệ thống trả lỗi ${r.status}.`)
  }
  return duLieu
}

async function lay(duongDan, signal) {
  try {
    return await docJson(await fetch(duongDan, { signal }))
  } catch (e) {
    if (e.name === 'TypeError') throw new Error('Không kết nối được hệ thống tìm đường (back-end). Kiểm tra cửa sổ chạy chay_web.bat còn mở không.')
    throw e
  }
}

export function goiY(cauGo, signal) {
  return lay(`/api/goi_y?q=${encodeURIComponent(cauGo)}&gioi_han=5`, signal)
}

export async function timDuong(yeuCau) {
  try {
    return await docJson(await fetch('/api/tim', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(yeuCau),
    }))
  } catch (e) {
    if (e.name === 'TypeError') throw new Error('Không kết nối được hệ thống tìm đường (back-end). Kiểm tra cửa sổ chạy chay_web.bat còn mở không.')
    throw e
  }
}

export const layDanhSachTuyen = (signal) => lay('/api/tuyen', signal)

export const layTuyen = (routeId, loaiNgay, signal) =>
  lay(`/api/tuyen/${encodeURIComponent(routeId)}?loai_ngay=${loaiNgay}`, signal)

export const layTram = (ma, gio, loaiNgay, signal) =>
  lay(`/api/tram/${encodeURIComponent(ma)}?gio=${encodeURIComponent(gio)}&loai_ngay=${loaiNgay}&so_chuyen=12`, signal)

export const layTramGan = (viDo, kinhDo, banKinh = 500, signal) =>
  lay(`/api/tram_gan?vi_do=${viDo}&kinh_do=${kinhDo}&ban_kinh=${banKinh}&gioi_han=10`, signal)

export const layTenDiem = (viDo, kinhDo, signal) =>
  lay(`/api/ten_diem?vi_do=${viDo}&kinh_do=${kinhDo}`, signal)