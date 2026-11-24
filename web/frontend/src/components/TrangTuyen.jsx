import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react'
import BanDoNho from './BanDoNho.jsx'
import XeLan from './XeLan.jsx'
import { ChipNgay } from './KhungNhap.jsx'
import { layDanhSachTuyen, layTuyen } from '../api.js'
import { TEN_LOAI_NGAY, loaiNgayCuaNgay, ngayHomNay, boDau, giayHienTai, giayTuGio, mauChu, mauNet, soVN, tienVN } from '../tien_ich.js'

// Trang Tuyến xe buýt, theo cách Go!Bus / BusMap trình bày:
// - Danh sách đầy đủ mọi tuyến, kéo xuống được: mỗi dòng "01  Ga Ba Son - Bến xe buýt Chợ Lớn", màu riêng của tuyến.
// - Bấm một tuyến: thông tin chi tiết (điểm khởi hành, điểm đến, thời gian hoạt động, loại tuyến, thời gian hành trình,
//   cự ly, giãn cách, đơn vị vận tải, giá vé), chọn Lượt đi / Lượt về, danh sách trạm dừng, giờ chạy và bản đồ tuyến.
// Bố cục trên màn hình rộng (từ 768 px): một cột bên trái rộng cố định (danh sách tuyến, hoặc chi tiết tuyến đang chọn,
// cuộn riêng) và bản đồ lớn chiếm phần còn lại, cao bằng cả màn hình. Màn hình hẹp: danh sách và chi tiết như trước,
// bản đồ nằm trong phần chi tiết.

const SO_TRAM_DAU = 8        // dãy trạm dài: hiện vài trạm đầu + trạm cuối, bấm để hiện hết

function SoTuyen({ so, mau, to = false }) {
  return (
    <span className={`inline-flex shrink-0 items-center justify-center rounded-lg font-extrabold tabular-nums
                      ${to ? 'h-12 min-w-14 px-2.5 text-2xl' : 'h-8 min-w-12 px-1.5 text-sm'}`}
          style={{ background: mau, color: mauChu(mau), boxShadow: mauChu(mau) === '#0E2A33' ? 'inset 0 0 0 1px rgba(14,42,51,.2)' : undefined }}>
      {so}
    </span>
  )
}

function DanhSach({ ds, loi, idTuyen, loc, setLoc, che, setChe, nguon }) {
  const hoTro = useMemo(() => ds.filter((t) => t.xe_ho_tro_khuyet_tat), [ds])
  const daLoc = useMemo(() => {
    const goc = che === 'ho_tro' ? hoTro : ds
    const q = boDau(loc)
    if (!q) return goc
    return goc.filter((t) => boDau(`${t.so} ${t.ten}`).includes(q))
  }, [ds, hoTro, che, loc])
  const soMienVe = ds.filter((t) => t.gia_ve === 0).length

  return (
    <div className="flex max-h-[calc(100dvh-110px)] flex-col overflow-hidden rounded-2xl border border-vien bg-white md:h-full md:max-h-none">
      <div className="border-b border-vien p-4">
        <label className="block text-xs font-semibold text-phu">
          Tìm tuyến
          <input type="search" value={loc} onChange={(e) => setLoc(e.target.value)} placeholder="Số tuyến hoặc tên, vd 18, Hiệp Thành"
                 className="mt-1 h-11 w-full rounded-[10px] border border-vien-dam px-3 text-[15px] font-medium text-chu outline-none
                            placeholder:font-normal placeholder:text-mo focus:border-nhan focus:ring-2 focus:ring-nhan-nhat" />
        </label>
        <p className="mt-2 text-xs text-mo">
          {ds.length ? `Danh sách ${ds.length} tuyến · ${soMienVe} tuyến miễn vé` : loi ? '' : 'Đang tải danh sách…'}
          {loc && ds.length > 0 && ` · khớp ${daLoc.length}`}
        </p>
        {loi && <p role="alert" className="mt-2 rounded-lg bg-red-50 p-2 text-xs text-red-800">{loi}</p>}
        <div role="tablist" aria-label="Danh sách tuyến" className="mt-3 flex flex-wrap gap-1 rounded-xl bg-xam-nhat p-1">
          {[['tat_ca', `Tất cả (${ds.length})`], ['ho_tro', <><XeLan loai="tuyen" /> Có xe hỗ trợ người khuyết tật ({hoTro.length})</>]].map(([ma, chu]) => (
            <button key={ma} type="button" role="tab" aria-selected={che === ma} onClick={() => setChe(ma)}
                    className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-[13px]
                                ${che === ma ? 'bg-white font-bold text-chu shadow-sm' : 'font-semibold text-phu hover:bg-white/60'}`}>
              {chu}
            </button>
          ))}
        </div>
        {che === 'ho_tro' && (
          <p className="mt-2 text-[11px] leading-snug text-mo">
            Theo {nguon || 'nguồn ghi tay'}. Dữ liệu eBMS và GTFS không có thông tin xe hỗ trợ người khuyết tật ở cấp tuyến.
          </p>
        )}
      </div>
      <ul className="min-h-0 flex-1 overflow-y-auto">
        {daLoc.map((t) => (
          <li key={t.route_id} className="border-b border-vien last:border-0">
            <a href={`#tuyen/${t.route_id}`} aria-current={t.route_id === idTuyen ? 'page' : undefined}
               className={`flex items-center gap-3 px-4 py-2.5 no-underline
                           ${t.route_id === idTuyen ? 'bg-nhan-nhat' : 'hover:bg-xam-nhat'}`}>
              <SoTuyen so={t.so} mau={t.mau} />
              <span className="min-w-0 flex-1">
                <span className="block text-[14px] font-semibold leading-snug text-chu">
                  {t.ten}{t.xe_ho_tro_khuyet_tat && <XeLan loai="tuyen" className="ml-1.5" />}
                </span>
                <span className="block text-xs text-phu">
                  {t.gio_dau ? `${t.gio_dau} – ${t.gio_cuoi}` : 'Không chạy ngày thường'} · {tienVN(t.gia_ve)}
                </span>
              </span>
            </a>
          </li>
        ))}
        {ds.length > 0 && daLoc.length === 0 && (
          <li className="px-4 py-3 text-sm text-phu">
            {che === 'ho_tro' && !loc ? 'Chưa có tuyến nào trong danh sách hỗ trợ người khuyết tật.' : `Không có tuyến nào khớp “${loc}”.`}
          </li>
        )}
      </ul>
    </div>
  )
}

const soTramHoTro = (c) => c.so_tram_ho_tro ?? c.cac_tram.filter((t) => t.ho_tro_khuyet_tat).length

function ThongTin({ duLieu, c }) {
  const dong = [
    ['Điểm khởi hành', c.diem_khoi_hanh],
    ['Điểm đến', c.diem_ket_thuc],
    ['Thời gian hoạt động', `${c.gio_dau} – ${c.gio_cuoi}`],
    ['Loại tuyến', duLieu.loai_tuyen],
    ['Thời gian hành trình', `Khoảng ${c.phut_hanh_trinh} phút`],
    ['Cự ly', c.cu_ly_km ? `${soVN(c.cu_ly_km)} km` : '—'],
    ['Giãn cách chuyến', c.gian_cach ? (c.gian_cach.tu === c.gian_cach.den ? `${c.gian_cach.tu} phút` : `${c.gian_cach.tu} – ${c.gian_cach.den} phút`) : '—'],
    ['Số chuyến', `${c.so_chuyen} chuyến/ngày (lượt này)`],
    ['Số trạm dừng', `${c.cac_tram.length} trạm`],
    ['Trạm có hỗ trợ người khuyết tật', `${soTramHoTro(c)}/${c.cac_tram.length} trạm (lượt này)`],
    ['Đơn vị vận tải', duLieu.don_vi || '—'],
    ['Giá vé', tienVN(duLieu.gia_ve)],
  ]
  return (
    <dl className="divide-y divide-vien">
      {dong.map(([nhan, giaTri]) => (
        <div key={nhan} className="grid grid-cols-[minmax(0,140px)_minmax(0,1fr)] gap-3 py-2.5">
          <dt className="text-[13px] text-phu">{nhan}</dt>
          <dd className={`m-0 text-[14px] font-semibold ${nhan === 'Giá vé' && duLieu.gia_ve === 0 ? 'text-nhan' : 'text-chu'}`}>{giaTri}</dd>
        </div>
      ))}
    </dl>
  )
}

function DayTram({ chieu, mau }) {
  const [moHet, setMoHet] = useState(false)
  const [chiHoTro, setChiHoTro] = useState(false)       // chỉ liệt kê các trạm có hỗ trợ người khuyết tật của lượt này
  const tatCa = chieu.cac_tram.map((t, i) => ({ ...t, thuTu: i + 1 }))
  const hoTro = tatCa.filter((t) => t.ho_tro_khuyet_tat)
  const ds = chiHoTro ? hoTro : tatCa
  const an = !chiHoTro && !moHet && ds.length > SO_TRAM_DAU + 2
  const hien = an ? [...ds.slice(0, SO_TRAM_DAU), null, ds[ds.length - 1]] : ds
  const net = mauNet(mau)
  const nutChe = (dang, chu, onClick) => (
    <button type="button" role="tab" aria-selected={dang} onClick={onClick}
            className={`flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-[13px] ${dang ? 'bg-white font-bold text-chu shadow-sm' : 'font-semibold text-phu hover:bg-white/60'}`}>
      {chu}
    </button>
  )
  return (
    <div>
      <div role="tablist" aria-label="Các trạm hiển thị" className="mb-3 flex flex-wrap gap-1 rounded-xl bg-xam-nhat p-1">
        {nutChe(!chiHoTro, `Tất cả trạm (${tatCa.length})`, () => setChiHoTro(false))}
        {nutChe(chiHoTro, <><XeLan /> Có hỗ trợ người khuyết tật ({hoTro.length})</>, () => setChiHoTro(true))}
      </div>
      {chiHoTro && hoTro.length === 0 && (
        <p className="rounded-lg bg-xam-nhat p-3 text-[13px] text-phu">Lượt này không có trạm nào được ghi là có hỗ trợ người khuyết tật.</p>
      )}
      {ds.length > 0 && (
        <ol className="relative">
          <span className="absolute bottom-3 left-[13px] top-3 w-1.5 rounded-full" style={{ background: chiHoTro ? '#C5D1D6' : net }} aria-hidden="true" />
          {hien.map((t, i) => t === null ? (
            <li key="an" className="relative flex items-center gap-3 py-1.5 pl-10">
              <button type="button" onClick={() => setMoHet(true)} className="text-[13px] font-semibold text-nhan hover:underline">
                Hiện thêm {ds.length - SO_TRAM_DAU - 1} trạm ▾
              </button>
            </li>
          ) : (
            <li key={`${t.ma}-${t.thuTu}`} className="relative flex items-start gap-3 py-1.5 pl-10">
              <span className={!chiHoTro && (i === 0 || i === hien.length - 1)
                ? 'absolute left-[9px] top-[9px] box-border h-[14px] w-[14px] rounded-full border-[3px] bg-white'
                : 'absolute left-[11px] top-[11px] box-border h-2.5 w-2.5 rounded-full border-2 bg-white'}
                    style={{ borderColor: net }} aria-hidden="true" />
              <a href={`#tram/${t.ma}`} className="min-w-0 text-sm text-chu no-underline hover:underline">
                {chiHoTro && <span className="mr-1.5 text-xs tabular-nums text-phu">Trạm {t.thuTu}</span>}
                <span className={!chiHoTro && (i === 0 || i === hien.length - 1) ? 'font-bold' : 'font-medium'}>{t.ten}</span>
                {t.ma_hien_thi && <span className="ml-1.5 text-xs text-phu">{t.ma_hien_thi}</span>}
                {t.ho_tro_khuyet_tat && <XeLan className="ml-1.5" />}
              </a>
            </li>
          ))}
          {!chiHoTro && moHet && ds.length > SO_TRAM_DAU + 2 && (
            <li className="pl-10 pt-1">
              <button type="button" onClick={() => setMoHet(false)} className="text-[13px] font-semibold text-nhan hover:underline">Thu gọn ▴</button>
            </li>
          )}
        </ol>
      )}
    </div>
  )
}

function BieuDoGio({ chieu, laHomNay }) {
  const theoGio = useMemo(() => {
    const m = new Map()
    for (const g of chieu.cac_gio) {
      const [h, p] = g.split(':')
      if (!m.has(h)) m.set(h, [])
      m.get(h).push(p)
    }
    return [...m.entries()]
  }, [chieu])
  // Đồng hồ chạy theo thời gian thật (cập nhật mỗi 15 giây), để trang để mở lâu vẫn chỉ đúng chuyến kế tiếp.
  // Chuyến kế tiếp = chuyến đầu tiên có giờ xuất bến SAU thời điểm hiện tại (so tới giây): lúc 20:15:xx thì chuyến 20:15 đã chạy.
  const [bay, setBay] = useState(giayHienTai)
  useEffect(() => {
    const hen = setInterval(() => setBay(giayHienTai()), 15000)
    return () => clearInterval(hen)
  }, [])
  const viTriKe = laHomNay ? chieu.cac_gio.findIndex((g) => giayTuGio(g) > bay) : -1
  const ke = viTriKe >= 0 ? chieu.cac_gio[viTriKe] : null
  const sauDo = viTriKe >= 0 ? chieu.cac_gio[viTriKe + 1] : null
  const conPhut = ke ? Math.ceil((giayTuGio(ke) - bay) / 60) : null
  return (
    <div>
      <p className="mb-2 text-xs text-phu">
        Giờ xuất bến từ {chieu.cac_tram[0]?.ten} · {chieu.so_chuyen} chuyến
        {ke && <> · chuyến kế tiếp <b className="text-nhan">{ke}</b> (còn {conPhut} phút){sauDo && <>, sau đó {sauDo}</>}</>}
        {laHomNay && !ke && <> · đã hết chuyến hôm nay</>}
      </p>
      <table className="w-full border-collapse text-sm">
        <tbody>
          {theoGio.map(([h, ds]) => (
            <tr key={h} className="border-b border-vien align-top last:border-0">
              <th scope="row" className="w-12 py-1.5 pr-2 text-left font-extrabold tabular-nums">{h} giờ</th>
              <td className="py-1.5">
                <span className="flex flex-wrap gap-1">
                  {ds.map((p, i) => (
                    <span key={i} className={`rounded-md px-1.5 py-0.5 text-xs tabular-nums
                                               ${ke === `${h}:${p}` ? 'bg-nhan font-bold text-white' : 'bg-xam-nhat text-chu'}`}>{h}:{p}</span>
                  ))}
                </span>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

const CAC_THE = [['thong_tin', 'Thông tin'], ['tram', 'Trạm dừng'], ['gio', 'Giờ chạy']]
const KHONG_CO = []          // mảng rỗng cố định cho bản đồ khi chưa chọn tuyến (tránh vẽ lại mỗi lần trang vẽ lại)
const TRUY_VAN_RONG = '(min-width: 768px)'
const DEM_BAN_DO_LON = { top: 56, bottom: 96, left: 56, right: 72 }   // chừa chỗ cho khung ghi chú ở góc dưới và nút phóng to

// Màn hình có đủ rộng để đặt bản đồ lớn cạnh cột thông tin không
function useManHinhRong() {
  const [rong, setRong] = useState(() => typeof window !== 'undefined' && window.matchMedia(TRUY_VAN_RONG).matches)
  useEffect(() => {
    const mq = window.matchMedia(TRUY_VAN_RONG)
    const doi = () => setRong(mq.matches)
    mq.addEventListener('change', doi)
    return () => mq.removeEventListener('change', doi)
  }, [])
  return rong
}

// Chiều cao còn lại từ đầu khung tới đáy cửa sổ (thanh trên cùng có thể xuống hai dòng khi cửa sổ hẹp, nên đo chứ không cố định)
function useCaoConLai(ref, bat) {
  const [cao, setCao] = useState(null)
  useLayoutEffect(() => {
    if (!bat) { setCao(null); return undefined }
    const tinh = () => {
      const el = ref.current
      if (!el) return
      const tren = el.getBoundingClientRect().top + window.scrollY
      setCao(Math.max(480, Math.floor(window.innerHeight - tren)))
    }
    tinh()
    window.addEventListener('resize', tinh)
    return () => window.removeEventListener('resize', tinh)
  }, [ref, bat])
  return cao
}

// Nạp chi tiết một tuyến; giữ lượt đang xem khi chỉ đổi loại ngày
function useDuLieuTuyen(idTuyen, loaiNgay) {
  const [duLieu, setDuLieu] = useState(null)
  const [loi, setLoi] = useState(null)
  const [chieu, setChieu] = useState(0)
  const truoc = useRef(null)
  useEffect(() => {
    setLoi(null)
    if (!idTuyen) { setDuLieu(null); truoc.current = null; return undefined }
    const boHuy = new AbortController()
    if (truoc.current !== idTuyen) { setDuLieu(null); setChieu(0); truoc.current = idTuyen }
    layTuyen(idTuyen, loaiNgay, boHuy.signal)
      .then((d) => { setDuLieu(d); setChieu((x) => Math.min(x, Math.max(0, d.cac_chieu.length - 1))) })
      .catch((e) => { if (e.name !== 'AbortError') setLoi(e.message) })
    return () => boHuy.abort()
  }, [idTuyen, loaiNgay])
  return { duLieu, loi, chieu, setChieu }
}

function ChiTietTuyen({ duLieu, loi, chieu, setChieu, loaiNgay, ngay, setNgay, banDo }) {
  const [the, setThe] = useState('thong_tin')
  const quayLai = (
    <a href="#tuyen" className="inline-flex items-center gap-1 text-sm font-semibold text-nhan no-underline hover:underline">‹ Tất cả tuyến</a>
  )

  if (loi) return <div className="space-y-3">{quayLai}<p role="alert" className="rounded-2xl bg-red-50 p-4 text-sm text-red-800">{loi}</p></div>
  if (!duLieu) {
    return (
      <div className="space-y-3" aria-busy="true">
        {quayLai}
        <div className="h-28 animate-pulse rounded-2xl bg-white" />
        <div className="h-96 animate-pulse rounded-2xl bg-white" />
      </div>
    )
  }

  const c = duLieu.cac_chieu[chieu]
  const laHomNay = ngay === ngayHomNay()
  return (
    <div className="space-y-4">
      {quayLai}

      <section className="flex items-center gap-4 rounded-2xl border border-vien bg-white p-4">
        <SoTuyen so={duLieu.so} mau={duLieu.mau} to />
        <div className="min-w-0 flex-1">
          <h1 className="text-lg font-extrabold leading-snug tracking-tight md:text-xl">{duLieu.ten}</h1>
          <p className="mt-0.5 text-[13px] text-phu">{duLieu.loai_tuyen} · {duLieu.don_vi}</p>
          <span className="mt-1.5 flex flex-wrap items-center gap-1.5">
            <span className="inline-block rounded-full bg-nhan-nhat px-2.5 py-0.5 text-[13px] font-bold text-nhan">{tienVN(duLieu.gia_ve)}</span>
            {duLieu.xe_ho_tro_khuyet_tat && (
              <span className="inline-flex items-center gap-1.5 rounded-full bg-[#DBEAFE] px-2.5 py-0.5 text-[13px] font-semibold text-[#1E3A8A]"
                    title={duLieu.nguon_tuyen_ho_tro ? `Nguồn: ${duLieu.nguon_tuyen_ho_tro}` : undefined}>
                <XeLan loai="tuyen" /> Xe hỗ trợ người khuyết tật
              </span>
            )}
          </span>
        </div>
      </section>

      <div className="flex flex-wrap items-center justify-between gap-2">
        <div role="tablist" aria-label="Lượt đi, lượt về" className="flex flex-wrap gap-1 rounded-xl bg-xam-nhat p-1">
          {duLieu.cac_chieu.map((x, i) => (
            <button key={x.huong} type="button" role="tab" aria-selected={i === chieu} onClick={() => setChieu(i)}
                    className={`rounded-lg px-3 py-1.5 text-left ${i === chieu ? 'bg-white shadow-sm' : 'hover:bg-white/60'}`}>
              <span className={`block text-[13px] ${i === chieu ? 'font-bold text-chu' : 'font-semibold text-phu'}`}>{i === 0 ? 'Lượt đi' : 'Lượt về'}</span>
              <span className="block text-[11px] text-phu">Đến {x.ten_huong}</span>
            </button>
          ))}
        </div>
        <ChipNgay ngay={ngay} setNgay={setNgay} />
      </div>

      {!c && <p className="rounded-2xl bg-canh-nen p-4 text-sm text-canh">Tuyến này không chạy vào {TEN_LOAI_NGAY[loaiNgay].toLowerCase()}.</p>}
      {c && banDo && <div className="h-[50dvh] min-h-72">{banDo}</div>}
      {c && (
        <section className="rounded-2xl border border-vien bg-white">
          <div role="tablist" aria-label="Nội dung tuyến" className="grid grid-cols-3 border-b border-vien">
            {CAC_THE.map(([ma, ten]) => (
              <button key={ma} type="button" role="tab" aria-selected={the === ma} onClick={() => setThe(ma)}
                      className={`border-b-[3px] py-3 text-sm
                                  ${the === ma ? 'border-nhan font-extrabold text-chu' : 'border-transparent font-semibold text-phu hover:text-chu'}`}>
                {ten}
              </button>
            ))}
          </div>
          <div className="p-4">
            {the === 'thong_tin' && <ThongTin duLieu={duLieu} c={c} />}
            {the === 'tram' && <DayTram key={`${duLieu.route_id ?? duLieu.so}-${chieu}`} chieu={c} mau={duLieu.mau} />}
            {the === 'gio' && <BieuDoGio chieu={c} laHomNay={laHomNay} />}
          </div>
        </section>
      )}
      <p className="text-xs leading-relaxed text-mo">
        Theo lịch chạy {TEN_LOAI_NGAY[loaiNgay].toLowerCase()}. Thời gian hành trình là trung vị các chuyến trong ngày;
        giãn cách tính trên các chuyến 06:00–20:00. Loại tuyến suy từ số hiệu tuyến (60-x, 61-x, 62-x, 63-x, 70-x, 72-x là liên tỉnh) và giá vé.
        Biểu tượng xe lăn cạnh tên trạm: trạm có hỗ trợ người khuyết tật theo dữ liệu eBMS. Cạnh tên tuyến: tuyến có xe hỗ trợ người khuyết tật
        theo {duLieu.nguon_tuyen_ho_tro || 'nguồn ghi tay'}, vì eBMS và GTFS không có thông tin này ở cấp tuyến.
      </p>
    </div>
  )
}

export default function TrangTuyen({ idTuyen, ngay: ngay0 }) {
  const [ngay, setNgay] = useState(ngay0)                  // riêng cho trang này
  const loaiNgay = loaiNgayCuaNgay(ngay)
  const [ds, setDs] = useState([])
  const [loi, setLoi] = useState(null)
  const [loc, setLoc] = useState('')
  const [che, setChe] = useState('tat_ca')                 // 'tat_ca' hoặc 'ho_tro' (tuyến có xe hỗ trợ người khuyết tật)
  const [nguon, setNguon] = useState('')
  const rong = useManHinhRong()
  const khung = useRef(null)
  const cao = useCaoConLai(khung, rong)
  const { duLieu, loi: loiTuyen, chieu, setChieu } = useDuLieuTuyen(idTuyen, loaiNgay)

  useEffect(() => {
    const boHuy = new AbortController()
    layDanhSachTuyen(boHuy.signal).then((d) => { setDs(d.cac_tuyen); setNguon(d.nguon_tuyen_ho_tro ?? '') }).catch((e) => { if (e.name !== 'AbortError') setLoi(e.message) })
    return () => boHuy.abort()
  }, [])

  // Đường và trạm của lượt đang xem; trạm đầu và trạm cuối vẽ to hơn để thấy ngay tuyến chạy từ đâu tới đâu
  const c = idTuyen ? duLieu?.cac_chieu[chieu] : null
  const duong = useMemo(() => (c ? [{ toaDo: c.duong, mau: duLieu.mau }] : KHONG_CO), [c, duLieu])
  const diem = useMemo(() => (c ? c.cac_tram.map((t, i) => ({
    ...t, ten: t.ho_tro_khuyet_tat ? `${t.ten} · ♿ có hỗ trợ người khuyết tật` : t.ten,
    loai: i === 0 || i === c.cac_tram.length - 1 ? 'chinh' : 'tram',
  })) : KHONG_CO), [c])
  const banDo = (
    <BanDoNho duong={duong} diem={diem} onBamDiem={(ma) => { window.location.hash = `tram/${ma}` }} dem={rong ? DEM_BAN_DO_LON : 36}
              nhanTroGiup={duLieu && c ? `Bản đồ tuyến ${duLieu.so}` : 'Bản đồ tuyến'} />
  )

  const chiTiet = (
    <ChiTietTuyen key={idTuyen} duLieu={duLieu} loi={loiTuyen} chieu={chieu} setChieu={setChieu}
                  loaiNgay={loaiNgay} ngay={ngay} setNgay={setNgay} banDo={rong ? null : banDo} />
  )

  // ---------- Màn hình hẹp: danh sách hoặc chi tiết (bản đồ nằm trong chi tiết) ----------
  if (!rong) {
    return (
      <div className="px-4 py-5">
        {idTuyen ? chiTiet : <DanhSach ds={ds} loi={loi} idTuyen={idTuyen} loc={loc} setLoc={setLoc} che={che} setChe={setChe} nguon={nguon} />}
      </div>
    )
  }

  // ---------- Màn hình rộng: cột trái (danh sách hoặc chi tiết, cuộn riêng) + bản đồ lớn ----------
  return (
    <div ref={khung} style={cao ? { height: cao } : undefined}
         className="grid grid-cols-[400px_minmax(0,1fr)] gap-4 px-4 py-4 lg:px-6 xl:grid-cols-[440px_minmax(0,1fr)]">
      <aside className="min-h-0">
        {/* Danh sách giữ nguyên khi đang xem một tuyến (chỉ ẩn), để quay lại vẫn đúng chỗ cuộn và chữ đang lọc */}
        <div className={idTuyen ? 'hidden' : 'h-full'}>
          <DanhSach ds={ds} loi={loi} idTuyen={idTuyen} loc={loc} setLoc={setLoc} che={che} setChe={setChe} nguon={nguon} />
        </div>
        {idTuyen && <div className="h-full overflow-y-auto pr-1">{chiTiet}</div>}
      </aside>

      <div className="relative min-h-0">
        {banDo}
        {c && (
          <div className="pointer-events-none absolute bottom-9 left-4 flex max-w-[calc(100%-2rem)] items-center gap-2.5 rounded-xl bg-white/95 px-3 py-2 shadow-md">
            <SoTuyen so={duLieu.so} mau={duLieu.mau} />
            <span className="min-w-0 text-[13px] leading-snug">
              <b>{chieu === 0 ? 'Lượt đi' : 'Lượt về'}</b> · {c.cac_tram[0]?.ten} → {c.cac_tram[c.cac_tram.length - 1]?.ten}
              <span className="block text-xs text-phu">
                {c.cac_tram.length} trạm{c.cu_ly_km ? ` · ${soVN(c.cu_ly_km)} km` : ''}
                {soTramHoTro(c) > 0 && <> · <XeLan className="mx-0.5" /> {soTramHoTro(c)} trạm có hỗ trợ (viền xanh dương)</>}
                {' · '}bấm chấm trạm để xem chuyến kế tiếp
              </span>
            </span>
          </div>
        )}
        {!idTuyen && (
          <div className="pointer-events-none absolute inset-x-0 top-6 flex justify-center px-4">
            <div className="max-w-md rounded-2xl bg-white/95 px-5 py-4 text-center shadow-md">
              <h1 className="text-lg font-extrabold">Tra cứu tuyến xe buýt</h1>
              <p className="mt-1 text-[13px] leading-relaxed text-phu">
                Bấm một tuyến trong danh sách bên trái để xem lộ trình trên bản đồ, các trạm dừng, giờ chạy và giá vé.
              </p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
