import { useEffect, useRef, useState } from 'react'
import { Map as BanDoMapLibre, Marker, NavigationControl, Popup, setWorkerUrl } from 'maplibre-gl'
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url'
import 'maplibre-gl/dist/maplibre-gl.css'
import { mauChu } from '../tien_ich.js'
import { chonNen } from '../kieu_ban_do.js'

// Bản đồ nền OpenFreeMap (dữ liệu OpenStreetMap), vẽ bằng MapLibre GL JS.
// - Vẽ cả các phương án: phương án đang chọn đậm, phương án khác mờ (bấm vào đường mờ để chọn nó).
// - Bấm một chỗ trống trên bản đồ: hiện khung "Đặt làm điểm đi / điểm đến".
// - Kéo ghim điểm đi / điểm đến để đổi vị trí.
// - Đường xe vẽ bám đường phố theo shapes.txt (back-end cắt sẵn trong ch.duong); thiếu thì nối thẳng các trạm.
// - Mỗi phương án có một nhãn nổi trên đường (số phút + tuyến) như Google Maps; bấm nhãn để chọn.
setWorkerUrl(workerUrl)

const TAM_TPHCM = [106.7, 10.776]          // [kinh độ, vĩ độ]: MapLibre dùng thứ tự kinh độ trước
const NGUON = 'hanh_trinh'
const RONG = { type: 'FeatureCollection', features: [] }
const LOP_MO = ['mo-xe', 'mo-bo']           // các lớp bấm được để chọn phương án khác

const la = (loai, chon) => ['all', ['==', ['get', 'loai'], loai], ['==', ['get', 'chon'], chon]]

// Kết quả tìm -> GeoJSON. Mỗi nhóm phương án trùng nhau chỉ vẽ một lần.
function taoGeoJSON(ketQua, dangChon) {
  if (ketQua?.trang_thai !== 'co_hanh_trinh') return RONG
  const features = []
  const duong = (toaDo, thuocTinh) => features.push({ type: 'Feature', properties: thuocTinh, geometry: { type: 'LineString', coordinates: toaDo } })
  const diem = (t, thuocTinh) => features.push({ type: 'Feature', properties: thuocTinh, geometry: { type: 'Point', coordinates: [t.kinh_do, t.vi_do] } })
  // Lộ trình cùng nghiệm (F1, B1…) không nằm trong nhom_trung: khi đang xem nó thì vẽ thêm nó ở dạng đang chọn
  const cacNhom = [...ketQua.nhom_trung]
  if (!cacNhom.some((n) => n.includes(dangChon)) && ketQua.phuong_an[dangChon]) cacNhom.push([dangChon])
  for (const nhom of cacNhom) {
    const ma = nhom[0]
    const chon = nhom.includes(dangChon)
    for (const ch of ketQua.phuong_an[ma].cac_chang) {
      if (ch.loai === 'xe_om') {
        duong([[ch.tu.kinh_do, ch.tu.vi_do], [ch.den.kinh_do, ch.den.vi_do]], { loai: 'xe_om', chon, nhom: ma })
        continue
      }
      if (ch.loai === 'di_bo') {
        if (ch.met < 1) continue
        // đoạn đi bộ dài (vùng ven) có thêm điểm qua: điểm thật -> trạm thay thế -> trạm lên xe
        duong([[ch.tu.kinh_do, ch.tu.vi_do], ...(ch.qua ?? []), [ch.den.kinh_do, ch.den.vi_do]], { loai: 'bo', chon, nhom: ma })
        continue
      }
      const vien = mauChu(ch.mau) === '#0E2A33' ? '#46595F' : '#FFFFFF'   // tuyến màu quá sáng thì viền tối cho dễ thấy
      duong(ch.duong ?? ch.cac_tram.map((t) => [t.kinh_do, t.vi_do]), { loai: 'xe', chon, nhom: ma, mau: ch.mau, vien })
      if (!chon) continue
      ch.cac_tram.slice(1, -1).forEach((t) => diem(t, { loai: 'tram_giua', chon, mau: ch.mau, vien }))
      for (const t of [ch.cac_tram[0], ch.cac_tram[ch.cac_tram.length - 1]]) diem(t, { loai: 'tram', chon, mau: ch.mau, vien, ten: t.ten })
    }
  }
  return { type: 'FeatureCollection', features }
}

function themLop(m) {
  m.addSource(NGUON, { type: 'geojson', data: RONG })
  const bo = { 'line-color': '#5A6C73', 'line-width': 4, 'line-dasharray': [0.5, 2] }
  m.addLayer({ id: 'mo-bo', type: 'line', source: NGUON, filter: la('bo', false), layout: { 'line-cap': 'round' },
    paint: { ...bo, 'line-opacity': 0.35 } })
  m.addLayer({ id: 'mo-xe-vien', type: 'line', source: NGUON, filter: la('xe', false), layout: { 'line-cap': 'round', 'line-join': 'round' },
    paint: { 'line-color': ['get', 'vien'], 'line-width': 9, 'line-opacity': 0.35 } })
  m.addLayer({ id: 'mo-xe', type: 'line', source: NGUON, filter: la('xe', false), layout: { 'line-cap': 'round', 'line-join': 'round' },
    paint: { 'line-color': ['get', 'mau'], 'line-width': 6, 'line-opacity': 0.35 } })
  m.addLayer({ id: 'ht-xe-om', type: 'line', source: NGUON, filter: la('xe_om', true), layout: { 'line-cap': 'round' },
    paint: { 'line-color': '#E08A00', 'line-width': 4, 'line-dasharray': [2, 1.5] } })
  m.addLayer({ id: 'ht-bo', type: 'line', source: NGUON, filter: la('bo', true), layout: { 'line-cap': 'round' }, paint: bo })
  m.addLayer({ id: 'ht-xe-vien', type: 'line', source: NGUON, filter: la('xe', true), layout: { 'line-cap': 'round', 'line-join': 'round' },
    paint: { 'line-color': ['get', 'vien'], 'line-width': 11 } })
  m.addLayer({ id: 'ht-xe', type: 'line', source: NGUON, filter: la('xe', true), layout: { 'line-cap': 'round', 'line-join': 'round' },
    paint: { 'line-color': ['get', 'mau'], 'line-width': 7 } })
  m.addLayer({ id: 'ht-tram-giua', type: 'circle', source: NGUON, filter: la('tram_giua', true), minzoom: 13,
    paint: { 'circle-radius': 3, 'circle-color': '#FFFFFF', 'circle-stroke-width': 1.5, 'circle-stroke-color': ['get', 'vien'] } })
  m.addLayer({ id: 'ht-tram', type: 'circle', source: NGUON, filter: la('tram', true),
    paint: { 'circle-radius': 6, 'circle-color': '#FFFFFF', 'circle-stroke-width': 3, 'circle-stroke-color': '#0E2A33' } })
}

function khungBao(toaDo) {
  const kd = toaDo.map((p) => p[0])
  const vd = toaDo.map((p) => p[1])
  return [[Math.min(...kd), Math.min(...vd)], [Math.max(...kd), Math.max(...vd)]]
}

function taoGhim(loai) {
  const el = document.createElement('div')
  if (loai === 'di') {
    el.style.cssText = 'width:22px;height:22px;border-radius:50%;background:#fff;border:6px solid #007550;box-sizing:border-box;box-shadow:0 2px 6px rgba(14,42,51,.35);cursor:grab'
    el.setAttribute('aria-label', 'Điểm đi (kéo để đổi vị trí)')
  } else {
    el.innerHTML = '<svg width="30" height="38" viewBox="0 0 14 18" aria-hidden="true"><path d="M7 17s6-6.2 6-10A6 6 0 0 0 1 7c0 3.8 6 10 6 10z" fill="#D6461A" stroke="#fff" stroke-width="1"/><circle cx="7" cy="7" r="2.2" fill="#fff"/></svg>'
    el.style.cssText = 'cursor:grab;filter:drop-shadow(0 2px 3px rgba(14,42,51,.35))'
    el.setAttribute('aria-label', 'Điểm đến (kéo để đổi vị trí)')
  }
  return el
}

// Vị trí và nội dung nhãn nổi của từng nhóm phương án: đặt trên chặng xe dài nhất, mỗi nhóm lệch một đoạn để khỏi chồng nhau.
// Nhóm đang xem một lộ trình cùng nghiệm (F1…) hoặc lộ trình thay thế (F_K1, F_TT) thì nhãn theo lộ trình đó.
function cacNhan(ketQua, dangChon) {
  if (ketQua?.trang_thai !== 'co_hanh_trinh') return []
  const n = ketQua.nhom_trung.length
  return ketQua.nhom_trung.map((nhom, g) => {
    const cuaNhom = [...(ketQua.bien_the?.[nhom[0]] ?? []), ...(ketQua.lua_chon_khac?.[nhom[0]] ?? [])]
    const pa = ketQua.phuong_an[cuaNhom.includes(dangChon) && ketQua.phuong_an[dangChon] ? dangChon : nhom[0]]
    const xe = pa.cac_chang.filter((c) => c.loai === 'xe')
    if (xe.length === 0) return null
    const dai = xe.reduce((a, b) => ((b.duong ?? b.cac_tram).length > (a.duong ?? a.cac_tram).length ? b : a))
    const toaDo = dai.duong ?? dai.cac_tram.map((t) => [t.kinh_do, t.vi_do])
    const ti = n === 1 ? 0.5 : 0.3 + (0.4 * g) / (n - 1)
    return { nhom, viTri: toaDo[Math.min(toaDo.length - 1, Math.floor(toaDo.length * ti))], phut: Math.round(pa.phut), tuyen: xe.map((c) => c.so_tuyen),
      dangXemThayThe: cuaNhom.includes(dangChon) }
  }).filter(Boolean)
}

function taoNhan(nhan, chon) {
  const el = document.createElement('button')
  el.type = 'button'
  el.setAttribute('aria-label', `Chọn phương án ${nhan.nhom.join(', ')}: ${nhan.phut} phút, tuyến ${nhan.tuyen.join(' rồi ')}`)
  el.style.cssText = `font:700 12px var(--font-sans);border-radius:10px;padding:4px 8px;white-space:nowrap;cursor:pointer;
    box-shadow:0 2px 6px rgba(14,42,51,.25);border:1px solid ${chon ? '#0E2A33' : '#C5D1D6'};
    background:${chon ? '#0E2A33' : '#FFFFFF'};color:${chon ? '#FFFFFF' : '#0E2A33'};z-index:${chon ? 2 : 1}`
  el.textContent = `${nhan.phut} phút · ${nhan.tuyen.join(' › ')}`
  return el
}

const diemBanDo = (lngLat) => ({
  loai: 'ban_do', ten: `Điểm trên bản đồ · ${lngLat.lat.toFixed(5)}, ${lngLat.lng.toFixed(5)}`,
  vi_do: lngLat.lat, kinh_do: lngLat.lng,
})

export default function BanDo({ diemDi, diemDen, ketQua, dangChon, onChonPhuongAn, onChonDiem, onViTriCuaToi, dangDinhVi, dangHien = true }) {
  const khung = useRef(null)
  const banDo = useRef(null)
  const ghim = useRef({})
  const popup = useRef(null)
  const nhanNoi = useRef([])                        // các nhãn phút nổi trên đường
  const goiLai = useRef({})                          // hàm mới nhất từ props, dùng trong các sự kiện của MapLibre
  goiLai.current = { onChonPhuongAn, onChonDiem, dangChon }
  const [loi, setLoi] = useState(null)
  const [daSan, setDaSan] = useState(false)          // kiểu bản đồ đã tải xong, thêm lớp vẽ được
  const [nen, setNen] = useState(null)               // 'online' | 'offline': bản đồ nền đang dùng
  const [phienNen, setPhienNen] = useState(0)        // tăng mỗi lần đổi nền (các lớp vẽ lại từ đầu)
  const nenHienTai = useRef(null)

  // Tạo bản đồ một lần, sau khi chọn nền online hay offline (kieu_ban_do.js: chonNen).
  // React StrictMode chạy hai lần lúc phát triển nên phải dọn khi gỡ.
  useEffect(() => {
    let m = null
    let theoDoi = null
    let daGo = false                                   // bản đồ đã bị gỡ (StrictMode tạo hai lần): bỏ qua sự kiện muộn
    const tao = (chon) => {
      if (daGo) return
      try {
        m = new BanDoMapLibre({ container: khung.current, style: chon.kieu, center: TAM_TPHCM, zoom: 11.5 })
      } catch {
        setLoi('Trình duyệt không vẽ được bản đồ (cần WebGL2).')
        return
      }
      nenHienTai.current = chon.nguon
      setNen(chon.nguon)
      let daTai = false
      m.addControl(new NavigationControl({ showCompass: false }), 'top-right')
      m.on('error', () => { if (!daTai) setLoi(nenHienTai.current === 'offline' ? 'Không đọc được bản đồ offline trên máy (thư mục ban_do).' : 'Không tải được bản đồ: máy chưa có mạng và chưa có bản đồ offline. Tìm đường vẫn dùng được.') })
      m.on('load', () => {
        if (daGo) return
        daTai = true
        setLoi(null)
        themLop(m)
        setDaSan(true)
        m.on('mouseenter', 'mo-xe', () => { m.getCanvas().style.cursor = 'pointer' })
        m.on('mouseleave', 'mo-xe', () => { m.getCanvas().style.cursor = '' })
      })

      // Bấm vào bản đồ: trúng đường mờ thì chọn phương án đó, còn lại thì hỏi đặt làm điểm đi hay điểm đến
      m.on('click', (e) => {
        popup.current?.remove()
        const o = 6
        const trung = daTai ? m.queryRenderedFeatures([[e.point.x - o, e.point.y - o], [e.point.x + o, e.point.y + o]], { layers: LOP_MO }) : []
        if (trung.length > 0) {
          goiLai.current.onChonPhuongAn(trung[0].properties.nhom)
          return
        }
        const el = document.createElement('div')
        el.innerHTML = `
          <p class="mb-2 text-xs font-semibold text-phu">Đặt chỗ này làm</p>
          <div class="flex gap-2">
            <button type="button" data-loai="di" class="h-9 rounded-lg bg-nhan px-3 text-[13px] font-bold text-white">Điểm đi</button>
            <button type="button" data-loai="den" class="h-9 rounded-lg border border-vien-dam bg-white px-3 text-[13px] font-bold text-chu">Điểm đến</button>
          </div>`
        el.querySelectorAll('button').forEach((nut) => nut.addEventListener('click', () => {
          goiLai.current.onChonDiem(nut.dataset.loai, diemBanDo(e.lngLat))
          popup.current?.remove()
        }))
        popup.current = new Popup({ closeButton: false, offset: 8, maxWidth: '260px' }).setLngLat(e.lngLat).setDOMContent(el).addTo(m)
      })

      banDo.current = m
      theoDoi = new ResizeObserver(() => m.resize())   // khung đổi cỡ (điện thoại phóng to bản đồ, đổi trang) thì vẽ lại cho khớp
      theoDoi.observe(khung.current)
    }
    chonNen().then(tao)
    // Mạng đổi trong lúc dùng: chọn lại nền; khác nền đang dùng thì đổi và vẽ lại các lớp của web
    const doiMang = () => chonNen().then((chon) => {
      if (daGo || !m || chon.nguon === nenHienTai.current) return
      nenHienTai.current = chon.nguon
      setNen(chon.nguon)
      m.once('style.load', () => { if (!daGo) { themLop(m); setLoi(null); setPhienNen((x) => x + 1) } })
      m.setStyle(chon.kieu, { diff: false })
    })
    window.addEventListener('online', doiMang)
    window.addEventListener('offline', doiMang)
    return () => {
      daGo = true
      window.removeEventListener('online', doiMang)
      window.removeEventListener('offline', doiMang)
      theoDoi?.disconnect()
      popup.current?.remove()
      Object.values(ghim.current).forEach((g) => g.remove())
      ghim.current = {}
      m?.remove()
      banDo.current = null
      setDaSan(false)
    }
  }, [])

  // Ghim điểm đi / điểm đến, kéo được
  useEffect(() => {
    const m = banDo.current
    if (!m) return
    for (const [loai, diem] of [['di', diemDi], ['den', diemDen]]) {
      if (!diem) {
        ghim.current[loai]?.remove()
        delete ghim.current[loai]
        continue
      }
      if (!ghim.current[loai]) {
        const g = new Marker({ element: taoGhim(loai), draggable: true, anchor: loai === 'den' ? 'bottom' : 'center' })
        g.on('dragend', () => goiLai.current.onChonDiem(loai, diemBanDo(g.getLngLat())))
        ghim.current[loai] = g.setLngLat([diem.kinh_do, diem.vi_do]).addTo(m)
      } else {
        ghim.current[loai].setLngLat([diem.kinh_do, diem.vi_do])
      }
    }
  }, [diemDi, diemDen, daSan])

  // Vẽ lại khi đổi kết quả hoặc đổi phương án
  useEffect(() => {
    if (daSan) banDo.current?.getSource(NGUON)?.setData(taoGeoJSON(ketQua, dangChon))
  }, [ketQua, dangChon, daSan, phienNen])

  // Nhãn phút nổi trên đường của từng phương án (bấm để chọn)
  useEffect(() => {
    const m = banDo.current
    nhanNoi.current.forEach((x) => x.remove())
    nhanNoi.current = []
    if (!m) return undefined
    for (const nhan of cacNhan(ketQua, dangChon)) {
      const el = taoNhan(nhan, nhan.nhom.includes(dangChon) || nhan.dangXemThayThe)
      el.addEventListener('click', (e) => { e.stopPropagation(); goiLai.current.onChonPhuongAn(nhan.nhom[0]) })
      nhanNoi.current.push(new Marker({ element: el, anchor: 'bottom', offset: [0, -8] }).setLngLat(nhan.viTri).addTo(m))
    }
    return () => { nhanNoi.current.forEach((x) => x.remove()); nhanNoi.current = [] }
  }, [ketQua, dangChon, daSan])

  // Đưa khung nhìn về vừa đủ thấy các điểm và mọi phương án (không chạy lại khi chỉ đổi phương án)
  useEffect(() => {
    const m = banDo.current
    if (!m) return
    const toaDo = [
      ...[diemDi, diemDen].filter(Boolean).map((d) => [d.kinh_do, d.vi_do]),
      ...taoGeoJSON(ketQua, null).features.flatMap((f) => (f.geometry.type === 'Point' ? [f.geometry.coordinates] : f.geometry.coordinates)),
    ]
    const dem = 56
    if (toaDo.length >= 2) m.fitBounds(khungBao(toaDo), { padding: dem, maxZoom: 15.5, duration: 700 })
    else if (toaDo.length === 1) m.flyTo({ center: toaDo[0], zoom: 15, duration: 700 })
  }, [diemDi, diemDen, ketQua, daSan])

  const coKetQua = ketQua?.trang_thai === 'co_hanh_trinh'
  return (
    <div className="absolute inset-0 bg-ban-do" aria-hidden={!dangHien}>
      <div ref={khung} className="h-full w-full" />

      {!coKetQua && (!diemDi || !diemDen) && (
        <div className="pointer-events-none absolute left-3 top-3 hidden items-center gap-2 rounded-xl bg-white px-3.5 py-2.5 text-[13px] shadow-md md:flex">
          <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 15s5-5.2 5-8.5A5 5 0 0 0 3 6.5C3 9.8 8 15 8 15z" fill="none" stroke="#0E2A33" strokeWidth="1.5" /><circle cx="8" cy="6.5" r="1.6" fill="#0E2A33" /></svg>
          Bấm vào bản đồ để chọn điểm đi hoặc điểm đến
        </div>
      )}

      <button type="button" onClick={onViTriCuaToi} aria-label="Dùng vị trí của tôi làm điểm đi" title="Vị trí của tôi"
              className="absolute bottom-10 right-2.5 flex h-11 w-11 items-center justify-center rounded-xl bg-white shadow-md hover:bg-xam-nhat md:bottom-12">
        {dangDinhVi
          ? <span className="h-5 w-5 animate-spin rounded-full border-2 border-vien-dam border-t-nhan" />
          : <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="4" fill="none" stroke="#007550" strokeWidth="2" /><path d="M10 1v4M10 15v4M1 10h4M15 10h4" stroke="#007550" strokeWidth="2" strokeLinecap="round" /></svg>}
      </button>

      {coKetQua && (
        <div className="pointer-events-none absolute bottom-3 left-3 hidden flex-wrap gap-4 rounded-xl bg-white px-3.5 py-2.5 text-xs text-phu shadow-md md:flex">
          <span className="flex items-center gap-1.5"><span className="w-6 border-t-[3px] border-dotted border-mo" />Đi bộ</span>
          <span className="flex items-center gap-1.5"><span className="h-[5px] w-6 rounded-full bg-[#677A04]" />Xe buýt (màu tuyến)</span>
          <span className="flex items-center gap-1.5"><span className="h-[5px] w-6 rounded-full bg-[#677A04] opacity-35" />Phương án khác (bấm để chọn)</span>
          {ketQua?.mo_rong?.ket_qua === 'doan_xa_tram' && (
            <span className="flex items-center gap-1.5"><span className="w-6 border-t-[3px] border-dashed border-[#E08A00]" />Xe ôm, xe máy (ước lượng)</span>
          )}
        </div>
      )}

      {nen && (
        <span title={nen === 'online' ? 'Có mạng: bản đồ online (OpenStreetMap)' : 'Không có mạng: bản đồ offline trên máy'}
              className="pointer-events-none absolute right-2.5 top-[84px] flex items-center gap-1 rounded-full bg-white px-2 py-0.5 text-[11px] font-semibold text-phu shadow">
          <span className={`h-1.5 w-1.5 rounded-full ${nen === 'online' ? 'bg-nhan' : 'bg-[#94A6AD]'}`} />
          {nen === 'online' ? 'Online' : 'Offline'}
        </span>
      )}

      {loi && (
        <div className="absolute inset-0 flex items-center justify-center bg-ban-do p-6 text-center text-sm text-phu">{loi}</div>
      )}
    </div>
  )
}