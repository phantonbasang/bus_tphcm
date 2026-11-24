import { useEffect, useRef, useState } from 'react'
import { Map as BanDoMapLibre, NavigationControl } from 'maplibre-gl'
import 'maplibre-gl/dist/maplibre-gl.css'
import { mauChu } from '../tien_ich.js'
import { chonNen } from '../kieu_ban_do.js'

// Bản đồ nhỏ cho trang Tuyến và trang Trạm (cùng nền với bản đồ chính: có mạng thì online, không thì offline).
// duong: [{ toaDo: [[kinh độ, vĩ độ], ...], mau }]  ·  diem: [{ ma, kinh_do, vi_do, mau, loai: 'chinh' | 'tram', ten, ho_tro_khuyet_tat }]
// Bấm vào một chấm trạm thì gọi onBamDiem(ma). Khung nhìn tự vừa với dữ liệu mỗi khi dữ liệu đổi (dem: khoảng chừa quanh tuyến,
// một số hoặc { top, bottom, left, right } tính bằng px, để tuyến không bị khung ghi chú đè lên).

const RONG = { type: 'FeatureCollection', features: [] }
const KHONG_CO = []          // mảng rỗng cố định: tránh vẽ lại và đưa khung nhìn về chỗ cũ mỗi lần trang vẽ lại

function doiGeoJSON(duong, diem) {
  return {
    duong: { type: 'FeatureCollection', features: duong.map((d) => ({
      type: 'Feature', properties: { mau: d.mau, vien: mauChu(d.mau) === '#0E2A33' ? '#46595F' : '#FFFFFF' },
      geometry: { type: 'LineString', coordinates: d.toaDo } })) },
    diem: { type: 'FeatureCollection', features: diem.map((p) => ({
      type: 'Feature', properties: { ma: p.ma ?? '', mau: p.mau ?? '#0E2A33', loai: p.loai ?? 'tram', ten: p.ten ?? '', ho_tro: Boolean(p.ho_tro_khuyet_tat) },
      geometry: { type: 'Point', coordinates: [p.kinh_do, p.vi_do] } })) },
  }
}

export default function BanDoNho({ duong = KHONG_CO, diem = KHONG_CO, onBamDiem, nhanTroGiup = 'Bản đồ', dem = 36 }) {
  const khung = useRef(null)
  const banDo = useRef(null)
  const goiLai = useRef(onBamDiem)
  goiLai.current = onBamDiem
  const [daSan, setDaSan] = useState(false)
  const [loi, setLoi] = useState(null)
  const [tenDangChi, setTenDangChi] = useState(null)
  const [phienNen, setPhienNen] = useState(0)        // tăng mỗi lần đổi nền online/offline (các lớp vẽ lại từ đầu)
  const nenHienTai = useRef(null)

  useEffect(() => {
    let m = null
    let theoDoi = null
    let daGo = false                                   // bản đồ đã bị gỡ (StrictMode tạo hai lần): bỏ qua sự kiện muộn
    const themLopNho = () => {
      m.addSource('duong', { type: 'geojson', data: RONG })
      m.addSource('diem', { type: 'geojson', data: RONG })
      m.addLayer({ id: 'duong-vien', type: 'line', source: 'duong', layout: { 'line-cap': 'round', 'line-join': 'round' },
        paint: { 'line-color': ['get', 'vien'], 'line-width': 9 } })
      m.addLayer({ id: 'duong', type: 'line', source: 'duong', layout: { 'line-cap': 'round', 'line-join': 'round' },
        paint: { 'line-color': ['get', 'mau'], 'line-width': 5 } })
      m.addLayer({ id: 'diem', type: 'circle', source: 'diem',
        paint: {
          'circle-radius': ['case', ['==', ['get', 'loai'], 'chinh'], 9, 5],
          'circle-color': ['case', ['==', ['get', 'loai'], 'chinh'], '#007550', '#FFFFFF'],
          'circle-stroke-width': ['case', ['==', ['get', 'loai'], 'chinh'], 3, ['get', 'ho_tro'], 3, 2],
          'circle-stroke-color': ['case', ['==', ['get', 'loai'], 'chinh'], '#FFFFFF', ['get', 'ho_tro'], '#1D4ED8', '#0E2A33'],   // viền xanh dương: trạm có hỗ trợ người khuyết tật
        } })
    }
    const tao = (chon) => {
      if (daGo) return
      try {
        m = new BanDoMapLibre({ container: khung.current, style: chon.kieu, center: [106.7, 10.776], zoom: 12, attributionControl: { compact: true } })
      } catch {
        setLoi('Trình duyệt không vẽ được bản đồ (cần WebGL2).')
        return
      }
      nenHienTai.current = chon.nguon
      let daTai = false
      m.addControl(new NavigationControl({ showCompass: false }), 'top-right')
      m.on('error', () => { if (!daTai) setLoi(nenHienTai.current === 'offline' ? 'Không đọc được bản đồ offline trên máy (thư mục ban_do).' : 'Không tải được bản đồ: máy chưa có mạng và chưa có bản đồ offline. Tìm đường vẫn dùng được.') })
      m.on('load', () => {
        if (daGo) return
        daTai = true
        setLoi(null)
        themLopNho()
        m.on('click', 'diem', (e) => { const ma = e.features[0]?.properties.ma; if (ma) goiLai.current?.(ma) })
        m.on('mousemove', 'diem', (e) => { m.getCanvas().style.cursor = 'pointer'; setTenDangChi(e.features[0]?.properties.ten || null) })
        m.on('mouseleave', 'diem', () => { m.getCanvas().style.cursor = ''; setTenDangChi(null) })
        setDaSan(true)
      })
      banDo.current = m
      theoDoi = new ResizeObserver(() => m.resize())
      theoDoi.observe(khung.current)
    }
    chonNen().then(tao)
    // Mạng đổi trong lúc dùng: chọn lại nền; khác nền đang dùng thì đổi và vẽ lại các lớp của web
    const doiMang = () => chonNen().then((chon) => {
      if (daGo || !m || chon.nguon === nenHienTai.current) return
      nenHienTai.current = chon.nguon
      m.once('style.load', () => { if (!daGo) { themLopNho(); setLoi(null); setPhienNen((x) => x + 1) } })
      m.setStyle(chon.kieu, { diff: false })
    })
    window.addEventListener('online', doiMang)
    window.addEventListener('offline', doiMang)
    return () => {
      daGo = true
      window.removeEventListener('online', doiMang)
      window.removeEventListener('offline', doiMang)
      theoDoi?.disconnect()
      m?.remove()
      banDo.current = null
      setDaSan(false)
    }
  }, [])

  useEffect(() => {
    const m = banDo.current
    if (!m || !daSan) return
    const g = doiGeoJSON(duong, diem)
    m.getSource('duong')?.setData(g.duong)
    m.getSource('diem')?.setData(g.diem)
    const toaDo = [...duong.flatMap((d) => d.toaDo), ...diem.map((p) => [p.kinh_do, p.vi_do])]
    if (toaDo.length === 1) m.jumpTo({ center: toaDo[0], zoom: 16 })
    else if (toaDo.length > 1) {
      const kd = toaDo.map((p) => p[0]); const vd = toaDo.map((p) => p[1])
      m.fitBounds([[Math.min(...kd), Math.min(...vd)], [Math.max(...kd), Math.max(...vd)]], { padding: dem, maxZoom: 16.5, duration: 0 })
    }
  }, [duong, diem, daSan, dem, phienNen])

  return (
    <div className="relative h-full w-full overflow-hidden rounded-2xl bg-ban-do" role="region" aria-label={nhanTroGiup}>
      <div ref={khung} className="h-full w-full" />
      {tenDangChi && (
        <div className="pointer-events-none absolute left-3 top-3 rounded-lg bg-white px-2.5 py-1.5 text-xs font-semibold shadow-md">{tenDangChi}</div>
      )}
      {loi && <div className="absolute inset-0 flex items-center justify-center p-4 text-center text-sm text-phu">{loi}</div>}
    </div>
  )
}