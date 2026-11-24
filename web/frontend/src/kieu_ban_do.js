// Bản đồ nền dùng chung cho BanDo.jsx và BanDoNho.jsx. Tự chọn lúc chạy (không phải build lại):
// - CÓ MẠNG: bản đồ online OpenFreeMap (kiểu "liberty", dữ liệu OpenStreetMap), luôn mới nhất.
// - KHÔNG CÓ MẠNG: bản đồ offline trên máy (thư mục ban_do: tphcm.pmtiles, phông chữ, biểu tượng; dữ liệu OpenStreetMap
//   qua bản dựng của Protomaps). Tạo thư mục này: npm run ban-do-offline (xem HUONG_DAN_BAN_DO_OFFLINE.md).
// Mạng đổi trong lúc dùng (mất mạng, có mạng lại) thì BanDo.jsx, BanDoNho.jsx gọi lại chonNen() và đổi nền.
import { addProtocol } from 'maplibre-gl'
import { Protocol } from 'pmtiles'
import * as protomaps from '@protomaps/basemaps'

export const KIEU_TRUC_TUYEN = 'https://tiles.openfreemap.org/styles/liberty'
const TEP_NGOAI_TUYEN = '/ban_do/tphcm.pmtiles'

// Lớp nền theo phong cách "light" của Protomaps, nhãn ưu tiên tiếng Việt.
// Gói @protomaps/basemaps bản 5 dùng namedFlavor(); bản 4 nhận thẳng tên kiểu.
export function lopNen() {
  if (typeof protomaps.namedFlavor === 'function') {
    return protomaps.layers('protomaps', protomaps.namedFlavor('light'), { lang: 'vi' })
  }
  return protomaps.layers('protomaps', 'light', { lang: 'vi' })
}

let kieuMay = null
function kieuNgoaiTuyen() {
  if (kieuMay) return kieuMay
  addProtocol('pmtiles', new Protocol().tile)
  const goc = window.location.origin
  kieuMay = {
    version: 8,
    glyphs: `${goc}/ban_do/fonts/{fontstack}/{range}.pbf`,
    sprite: `${goc}/ban_do/sprites/light`,
    sources: {
      protomaps: {
        type: 'vector',
        url: `pmtiles://${goc}${TEP_NGOAI_TUYEN}`,
        attribution: '© <a href="https://openstreetmap.org/copyright">OpenStreetMap</a> · <a href="https://protomaps.com">Protomaps</a>',
      },
    },
    layers: lopNen(),
  }
  return kieuMay
}

async function taiDuoc(url, ms, method = 'GET') {
  try {
    const r = await fetch(url, { method, cache: 'no-store', signal: AbortSignal.timeout(ms) })
    return r.ok
  } catch {
    return false
  }
}

// { nguon: 'online' | 'offline', kieu }: có mạng (tải được kiểu bản đồ online) thì online, không thì offline nếu máy có
// thư mục ban_do; không có cả hai thì vẫn trả online (bản đồ báo lỗi cần mạng, tìm đường vẫn chạy).
export async function chonNen() {
  const [mang, may] = await Promise.all([
    navigator.onLine ? taiDuoc(KIEU_TRUC_TUYEN, 3000) : Promise.resolve(false),
    taiDuoc(TEP_NGOAI_TUYEN, 2000, 'HEAD'),
  ])
  if (mang) return { nguon: 'online', kieu: KIEU_TRUC_TUYEN }
  if (may) return { nguon: 'offline', kieu: kieuNgoaiTuyen() }
  return { nguon: 'online', kieu: KIEU_TRUC_TUYEN }
}
