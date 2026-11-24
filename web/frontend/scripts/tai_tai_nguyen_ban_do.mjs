// Tải phông chữ (glyph) và biểu tượng (sprite) cho bản đồ nền ngoại tuyến vào public/ban_do/.
// Được gọi bởi tai_ban_do_offline.ps1; cũng chạy riêng được: node scripts/tai_tai_nguyen_ban_do.mjs
import { mkdir, writeFile, access } from 'node:fs/promises'
import * as protomaps from '@protomaps/basemaps'

const GOC = 'https://protomaps.github.io/basemaps-assets'
const THU_MUC = new URL('../public/ban_do/', import.meta.url)

const lop = typeof protomaps.namedFlavor === 'function'
  ? protomaps.layers('protomaps', protomaps.namedFlavor('light'), { lang: 'vi' })
  : protomaps.layers('protomaps', 'light', { lang: 'vi' })

// Mọi bộ phông mà kiểu bản đồ dùng (text-font có thể là mảng hoặc biểu thức chứa mảng)
const boPhong = new Set()
const tim = (x) => {
  if (Array.isArray(x)) {
    if (x.length > 0 && x.every((t) => typeof t === 'string') && x.some((t) => /Noto|Sans|Serif|Regular|Bold|Italic|Medium/.test(t))) boPhong.add(x.join(','))
    else x.forEach(tim)
  }
}
for (const l of lop) tim(l.layout?.['text-font'])
if (boPhong.size === 0) ['Noto Sans Regular', 'Noto Sans Medium', 'Noto Sans Italic'].forEach((p) => boPhong.add(p))
console.log('Bộ phông cần tải:', [...boPhong].join(' | '))

async function tai(url, dich) {
  try { await access(dich); return 'co' } catch { /* chưa có thì tải */ }
  const r = await fetch(url)
  if (!r.ok) return r.status
  await writeFile(dich, Buffer.from(await r.arrayBuffer()))
  return 'moi'
}

async function chayDongThoi(viec, soLuong = 12) {
  let i = 0
  await Promise.all(Array.from({ length: soLuong }, async () => {
    while (i < viec.length) { const v = viec[i++]; await v() }
  }))
}

const viec = []
let thieu = 0
for (const bo of boPhong) {
  const tm = new URL(`fonts/${bo}/`, THU_MUC)
  await mkdir(tm, { recursive: true })
  for (let a = 0; a < 65536; a += 256) {
    const ten = `${a}-${a + 255}.pbf`
    viec.push(async () => {
      const kq = await tai(`${GOC}/fonts/${encodeURIComponent(bo)}/${ten}`, new URL(ten, tm))
      if (typeof kq === 'number') thieu++
    })
  }
}
console.log(`Đang tải ${viec.length} tệp phông...`)
await chayDongThoi(viec)
if (thieu) console.log(`(${thieu} khoảng ký tự không có ở nguồn tải, bỏ qua được)`)

const tmBieuTuong = new URL('sprites/', THU_MUC)
await mkdir(tmBieuTuong, { recursive: true })
for (const ten of ['light.json', 'light.png', 'light@2x.json', 'light@2x.png']) {
  const kq = await tai(`${GOC}/sprites/v4/${ten}`, new URL(ten, tmBieuTuong))
  if (typeof kq === 'number') { console.error(`Không tải được biểu tượng ${ten} (mã ${kq})`); process.exitCode = 1 }
}
console.log('Xong phông chữ và biểu tượng.')
