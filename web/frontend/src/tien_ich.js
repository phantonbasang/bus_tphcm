// Các hàm nhỏ dùng chung: tên phương án, định dạng số và giờ, màu chữ trên nền màu tuyến,
// tóm tắt hành trình, đọc/ghi tham số trên đường dẫn (để chia sẻ một lần tìm).

export const CAC_PHUONG_AN = [
  { ma: 'F', ten: 'Nhanh nhất', mo_ta: 'Đến nơi sớm nhất' },
  { ma: 'A', ten: 'Ít chuyển tuyến', mo_ta: 'Ít lần đổi xe nhất' },
  { ma: 'B', ten: 'Ít đi bộ', mo_ta: 'Đi bộ ít nhất' },
]

export const tenPhuongAn = (ma) => CAC_PHUONG_AN.find((p) => p.ma === ma)?.ten ?? ma

// Ví dụ cố định để thử nhanh (và để trình bày trước hội đồng): cùng số liệu với bản thiết kế
export const VI_DU = {
  diemDi: { loai: 'dia_diem', ten: 'Chợ Bến Thành', vi_do: 10.772661, kinh_do: 106.699337 },
  diemDen: { loai: 'tram', ma: '2046', ten: 'Trường Đại học Công nghiệp (QGV 152)', vi_do: 10.821598, kinh_do: 106.688774 },
  gio: '07:00',
  loaiNgay: 'T4',
}

// Vùng tọa độ thô để loại vị trí rõ ràng ngoài vùng; back-end kiểm chặt hơn theo khung các trạm (api.py)
export function trongVung(viDo, kinhDo) {
  return viDo >= 9.5 && viDo <= 12 && kinhDo >= 105.5 && kinhDo <= 108
}

// Bỏ dấu để lọc không phân biệt dấu: "Hiệp Thành" -> "hiep thanh"
export function boDau(chuoi) {
  return (chuoi ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/đ/g, 'd').replace(/Đ/g, 'D').toLowerCase().trim()
}

// 28.7 -> "28,7"; 2362 -> "2.362"
export function soVN(x, chuSo = 1) {
  return Number(x).toLocaleString('vi-VN', { maximumFractionDigits: chuSo })
}

// 247 -> "247 m"; 1247 -> "1,2 km"
export function kmVN(met) {
  return met < 1000 ? `${Math.round(met)} m` : `${soVN(met / 1000, 1)} km`
}

// Tách quãng đi bộ của một phương án thành ba phần (mét và giây):
// - raTram: từ điểm đi tới trạm lên xe đầu tiên; - chuyenTuyen: đi bộ giữa hai trạm khi đổi xe; - toiDich: từ trạm xuống cuối tới điểm đến.
// Chặng có điểm đầu là điểm đi tính vào raTram, chặng có điểm cuối là điểm đến tính vào toiDich, còn lại là chuyển tuyến.
export function tachDiBo(pa) {
  const phan = { raTram: { met: 0, giay: 0 }, chuyenTuyen: { met: 0, giay: 0, so: 0 }, toiDich: { met: 0, giay: 0 } }
  for (const c of pa.cac_chang) {
    if (c.loai !== 'di_bo') continue
    const p = c.tu?.loai === 'diem_di' ? phan.raTram : c.den?.loai === 'diem_den' ? phan.toiDich : phan.chuyenTuyen
    p.met += c.met
    p.giay += c.giay ?? 0
    if (p === phan.chuyenTuyen && c.met >= 1) p.so += 1
  }
  return phan
}

// Số phút đi bộ để hiển thị (làm tròn lên, tối thiểu 1 phút nếu có đi bộ)
export const phutDiBo = (giay, met) => (met < 1 ? 0 : Math.max(1, Math.ceil(giay / 60)))

// 60000 -> "60.000 đ"; 0 -> "Miễn vé"
export function tienVN(dong) {
  return dong > 0 ? `${Number(dong).toLocaleString('vi-VN')} đ` : 'Miễn vé'
}

// số chuyến xe -> câu về chuyển tuyến
export function chuyenTuyenChu(soChuyen) {
  return soChuyen <= 1 ? 'Không chuyển tuyến' : `Chuyển tuyến ${soChuyen - 1} lần`
}

export function phutTuGio(hhmm) {
  const [h, m] = hhmm.split(':').map(Number)
  return h * 60 + m
}

// Số giây từ 0 giờ hôm nay (để so chính xác tới giây, không chỉ tới phút)
export function giayHienTai() {
  const d = new Date()
  return d.getHours() * 3600 + d.getMinutes() * 60 + d.getSeconds()
}

// "20:15" -> 72900
export const giayTuGio = (hhmm) => { const [h, p] = hhmm.split(':').map(Number); return h * 3600 + p * 60 }

export function gioHienTai() {
  const d = new Date()
  return `${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

// Dữ liệu có 5 lịch (bước A7 của nghiên cứu): thứ Hai; thứ Tư (dùng cho cả thứ Ba và thứ Năm); thứ Sáu; thứ Bảy; Chủ nhật.
const LICH_THEO_THU = ['CN', 'T2', 'T4', 'T4', 'T4', 'T6', 'T7']
export function loaiNgayHomNay() {
  return LICH_THEO_THU[new Date().getDay()]
}

export const TEN_LOAI_NGAY = { T2: 'Thứ Hai', T4: 'Thứ Ba, Tư, Năm', T6: 'Thứ Sáu', T7: 'Thứ Bảy', CN: 'Chủ nhật' }
export const TEN_NGAN_LOAI_NGAY = { T2: 'Thứ 2', T4: 'Thứ 3–5', T6: 'Thứ 6', T7: 'Thứ 7', CN: 'CN' }

// ---------- Ngày đi: người dùng chọn ngày/tháng/năm; loại lịch suy ra từ thứ của ngày đó ----------
// Lịch GTFS của đề tài hiệu lực 10/10–31/12/2026; ngoài khoảng này vẫn dùng lịch theo thứ (eBMS ghi lịch theo thứ, không theo ngày).
export const HIEU_LUC_LICH = { tu: '2026-10-10', den: '2026-12-31' }
const TEN_THU = ['Chủ nhật', 'Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy']
const hai = (n) => String(n).padStart(2, '0')
const docNgay = (iso) => new Date(`${iso}T12:00:00`)
export const ngayISO = (d) => `${d.getFullYear()}-${hai(d.getMonth() + 1)}-${hai(d.getDate())}`
export const ngayHomNay = () => ngayISO(new Date())
export const hopLeNgay = (iso) => /^\d{4}-\d{2}-\d{2}$/.test(iso ?? '') && !Number.isNaN(docNgay(iso).getTime())
export const thuCuaNgay = (iso) => TEN_THU[docNgay(iso).getDay()]
export const loaiNgayCuaNgay = (iso) => LICH_THEO_THU[docNgay(iso).getDay()]
export const themNgay = (iso, soNgay) => { const d = docNgay(iso); d.setDate(d.getDate() + soNgay); return ngayISO(d) }
export const ngoaiHieuLuc = (iso) => iso < HIEU_LUC_LICH.tu || iso > HIEU_LUC_LICH.den
// Ngày gần nhất (từ hôm nay) có loại lịch cho trước, vd 'T4' -> thứ Ba/Tư/Năm gần nhất
export function ngayGanNhatCuaLoai(loai, tu = ngayHomNay()) {
  const d = docNgay(tu)
  for (let i = 0; i < 7; i++) {
    if (LICH_THEO_THU[d.getDay()] === loai) return ngayISO(d)
    d.setDate(d.getDate() + 1)
  }
  return tu
}

// "2026-10-14" -> "14/10/2026"
export function ngayVN(iso) {
  const [y, m, d] = (iso ?? '').split('-')
  return d ? `${d}/${m}/${y}` : iso
}

// Màu chữ đọc được trên nền màu tuyến (vd tuyến 156D nền xanh lá rất sáng thì chữ phải tối)
export function mauChu(nen) {
  const m = /^#?([0-9a-f]{6})$/i.exec(nen ?? '')
  if (!m) return '#FFFFFF'
  const [r, g, b] = [0, 2, 4].map((i) => parseInt(m[1].slice(i, i + 2), 16) / 255)
  return 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.6 ? '#0E2A33' : '#FFFFFF'
}

// Màu đậm hơn một chút để vẽ chấm/vạch khi màu tuyến quá sáng (nền trắng nhìn không thấy)
export function mauNet(nen) {
  return mauChu(nen) === '#0E2A33' ? tronMau(nen, '#0E2A33', 0.35) : nen
}

function tronMau(a, b, t) {
  const doc = (x) => [1, 3, 5].map((i) => parseInt(x.slice(i, i + 2), 16))
  const [x, y] = [doc(a), doc(b)]
  return '#' + x.map((v, i) => Math.round(v + (y[i] - v) * t).toString(16).padStart(2, '0')).join('')
}

// Nhóm các phương án ra cùng một hành trình, vd [["F","A"],["B"]]
export function nhomCua(ketQua, ma) {
  return ketQua?.nhom_trung?.find((n) => n.includes(ma)) ?? [ma]
}

export function chuoiTuyen(pa) {
  return pa.cac_chang.filter((c) => c.loai === 'xe').map((c) => ({ so: c.so_tuyen, mau: c.mau }))
}

// Câu tóm tắt một hành trình, vd "Đi bộ 247 m › tuyến 18 (20 trạm). Không chuyển xe."
export function tomTat(pa) {
  const phan = []
  for (const c of pa.cac_chang) {
    if (c.loai === 'di_bo') {
      if (c.met >= 1) phan.push(`đi bộ ${Math.round(c.met)} m`)
    } else if (c.loai === 'xe_om') {
      phan.push(`xe ôm, xe máy khoảng ${soVN(c.met / 1000)} km`)
    } else {
      phan.push(`tuyến ${c.so_tuyen} (${c.so_tram_di_qua} trạm)`)
    }
  }
  const cau = phan.join(' › ')
  const chuyen = pa.so_chuyen <= 1 ? 'Không chuyển xe.' : `Chuyển xe ${pa.so_chuyen - 1} lần.`
  return `${cau.charAt(0).toUpperCase()}${cau.slice(1)}. ${chuyen}`
}

// ---------- tham số trên đường dẫn (nút "Sao chép đường dẫn") ----------
// ?di=10.772661,106.699337&tdi=Chợ+Bến+Thành&mdi=<mã trạm>&den=...&tden=...&mden=...&gio=07:00&ngay=T4&pa=F
function docDiem(chuoi, ten, ma) {
  const [vd, kd] = (chuoi ?? '').split(',').map(Number)
  if (!Number.isFinite(vd) || !Number.isFinite(kd) || !trongVung(vd, kd)) return null
  return ma ? { loai: 'tram', ma, ten: ten || `Trạm ${ma}`, vi_do: vd, kinh_do: kd }
    : { loai: 'lien_ket', ten: ten || 'Điểm đã chia sẻ', vi_do: vd, kinh_do: kd }
}

export function docThamSoUrl() {
  const p = new URLSearchParams(window.location.search)
  const diemDi = docDiem(p.get('di'), p.get('tdi'), p.get('mdi'))
  const diemDen = docDiem(p.get('den'), p.get('tden'), p.get('mden'))
  if (!diemDi || !diemDen) return null
  const gio = /^\d{1,2}:\d{2}$/.test(p.get('gio') ?? '') ? p.get('gio') : '07:00'
  // d=YYYY-MM-DD (ngày đã chọn); đường dẫn cũ chỉ có ngay=T2…CN thì lấy ngày gần nhất có lịch đó
  const ngay = hopLeNgay(p.get('d')) ? p.get('d')
    : Object.keys(TEN_LOAI_NGAY).includes(p.get('ngay')) ? ngayGanNhatCuaLoai(p.get('ngay')) : ngayHomNay()
  const phuongAn = ['F', 'A', 'B'].includes(p.get('pa')) ? p.get('pa') : null
  return { diemDi, diemDen, gio, ngay, loaiNgay: loaiNgayCuaNgay(ngay), phuongAn }
}

export function taoUrl({ diemDi, diemDen, gio, ngay, loaiNgay, phuongAn }) {
  const p = new URLSearchParams({
    di: `${diemDi.vi_do.toFixed(6)},${diemDi.kinh_do.toFixed(6)}`, tdi: diemDi.ten,
    den: `${diemDen.vi_do.toFixed(6)},${diemDen.kinh_do.toFixed(6)}`, tden: diemDen.ten,
    gio, d: ngay, ngay: loaiNgay, pa: phuongAn,
  })
  if (diemDi.loai === 'tram' && diemDi.ma) p.set('mdi', diemDi.ma)
  if (diemDen.loai === 'tram' && diemDen.ma) p.set('mden', diemDen.ma)
  return `${window.location.origin}${window.location.pathname}?${p.toString()}`
}

// Chênh giờ đến của lộ trình thay thế: "cùng giờ đến" (dưới 1 phút) hoặc "muộn hơn N phút"
export function chenhChu(giay) {
  const p = Math.round(giay / 60)
  return p <= 0 ? 'cùng giờ đến' : `muộn hơn ${p} phút`
}

// ---------- Nếu lỡ chuyến (tiện ích của web, không thuộc định nghĩa F, A, B) ----------
// '08:30' + 60 phút -> '09:30' (quá 24 giờ vẫn ghi 24:10 như GTFS)
export function congPhut(hhmm, phut) {
  const t = phutTuGio(hhmm) + phut
  return `${String(Math.floor(t / 60)).padStart(2, '0')}:${String(t % 60).padStart(2, '0')}`
}

// Nếu lỡ từng chuyến: [{ so, gioLen, phut (muộn thêm; null: không còn chuyến), toi }]
export function neuLoChuyen(pa) {
  return pa.cac_chang.filter((c) => c.loai === 'xe' && 'cham_them_neu_lo_giay' in c).map((c) => {
    const phut = c.cham_them_neu_lo_giay == null ? null : Math.round(c.cham_them_neu_lo_giay / 60)
    return { so: c.so_tuyen, gioLen: c.gio_len, phut, toi: phut == null ? null : congPhut(pa.gio_den, phut) }
  })
}

// Muộn thêm nhiều nhất khi lỡ một chuyến (null nếu có chuyến lỡ là hết xe)
export function loChuyenXauNhat(pa) {
  const ds = neuLoChuyen(pa)
  if (ds.length === 0) return undefined
  if (ds.some((x) => x.phut == null)) return null
  return Math.max(...ds.map((x) => x.phut))
}

