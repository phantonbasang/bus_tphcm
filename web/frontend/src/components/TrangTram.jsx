import { useEffect, useMemo, useState } from 'react'
import BanDoNho from './BanDoNho.jsx'
import XeLan from './XeLan.jsx'
import ODiaDiem from './ODiaDiem.jsx'
import { ChipGio, ChipNgay } from './KhungNhap.jsx'
import { TheTuyen } from './ThanhPhuongAn.jsx'
import { layTram, layTramGan } from '../api.js'
import { TEN_LOAI_NGAY, giayHienTai, loaiNgayCuaNgay, trongVung } from '../tien_ich.js'

// Trang Trạm (W6): tìm trạm theo tên/mã, hoặc xem các trạm quanh một địa điểm / vị trí của tôi.
// Một trạm: tuyến đi qua, các chuyến kế tiếp theo lịch GTFS (không phải dự báo thời gian thực),
// nút "Đi từ trạm này" / "Đến trạm này" chuyển sang trang Tìm đường.

function gioLamTronLen() {
  const g = Math.min(24 * 3600 - 60, Math.ceil(giayHienTai() / 60) * 60)
  return `${String(Math.floor(g / 3600)).padStart(2, '0')}:${String(Math.floor((g % 3600) / 60)).padStart(2, '0')}`
}

function DongTramGan({ t }) {
  return (
    <li>
      <a href={`#tram/${t.ma}`} className="block rounded-xl px-3 py-2.5 no-underline hover:bg-xam-nhat">
        <span className="flex items-baseline justify-between gap-2">
          <span className="flex min-w-0 items-center gap-1.5"><span className="truncate text-sm font-semibold text-chu">{t.ten}</span>{t.ho_tro_khuyet_tat && <XeLan />}</span>
          <span className="shrink-0 text-xs text-phu">{t.khoang_cach_m} m</span>
        </span>
        <span className="block text-xs text-phu">{t.ma_hien_thi} · {t.dia_chi}</span>
        <span className="mt-1 flex flex-wrap gap-1">
          {t.cac_tuyen.slice(0, 8).map((r) => <TheTuyen key={r.route_id} so={r.so} mau={r.mau} nho />)}
          {t.cac_tuyen.length > 8 && <span className="text-[11px] text-phu">+{t.cac_tuyen.length - 8}</span>}
        </span>
      </a>
    </li>
  )
}

function TimTram() {
  const [tam, setTam] = useState(null)          // địa điểm để tìm trạm quanh đó
  const [ds, setDs] = useState(null)
  const [loi, setLoi] = useState(null)
  const [dangDinhVi, setDangDinhVi] = useState(false)

  useEffect(() => {
    if (!tam) return undefined
    const boHuy = new AbortController()
    setDs(null)
    layTramGan(tam.vi_do, tam.kinh_do, 600, boHuy.signal).then((d) => setDs(d.cac_tram))
      .catch((e) => { if (e.name !== 'AbortError') setLoi(e.message) })
    return () => boHuy.abort()
  }, [tam])

  function chon(muc) {
    if (!muc) { setTam(null); setDs(null); return }
    if (muc.loai === 'tram' && muc.ma) window.location.hash = `tram/${muc.ma}`
    else setTam(muc)
  }

  function quanhToi() {
    if (!navigator.geolocation) { setLoi('Trình duyệt này không lấy được vị trí.'); return }
    setDangDinhVi(true)
    navigator.geolocation.getCurrentPosition((p) => {
      setDangDinhVi(false)
      const { latitude: vd, longitude: kd } = p.coords
      if (!trongVung(vd, kd)) { setLoi('Vị trí của bạn nằm ngoài vùng dữ liệu xe buýt TP.HCM.'); return }
      setLoi(null)
      setTam({ ten: 'vị trí của bạn', vi_do: vd, kinh_do: kd })
    }, () => { setDangDinhVi(false); setLoi('Không lấy được vị trí. Hãy gõ tên một địa điểm gần bạn.') },
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 })
  }

  return (
    <div className="rounded-2xl border border-vien bg-white p-4">
      <ODiaDiem nhan="Tìm trạm" giaTri={tam?.loai === 'dia_diem' ? tam : null} onChon={chon} goiYNhap="Tên trạm, mã trạm (Q1 049) hoặc địa điểm" />
      <button type="button" onClick={quanhToi}
              className="mt-2 flex h-10 w-full items-center justify-center gap-2 rounded-[10px] border border-vien-dam text-[13px] font-semibold hover:bg-xam-nhat">
        {dangDinhVi
          ? <span className="h-4 w-4 animate-spin rounded-full border-2 border-vien-dam border-t-nhan" />
          : <svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="4" fill="none" stroke="#007550" strokeWidth="2" /><path d="M10 1v4M10 15v4M1 10h4M15 10h4" stroke="#007550" strokeWidth="2" strokeLinecap="round" /></svg>}
        Trạm quanh vị trí của tôi
      </button>
      {loi && <p role="alert" className="mt-2 rounded-lg bg-red-50 p-2 text-xs text-red-800">{loi}</p>}
      {tam && (
        <div className="mt-3">
          <h2 className="px-1 text-[15px] font-bold text-chu">Trạm quanh {tam.ten}</h2>
          {!ds && <div className="mt-2 h-24 animate-pulse rounded-xl bg-xam-nhat" />}
          {ds && ds.length === 0 && <p className="mt-2 px-1 text-sm text-phu">Không có trạm nào trong 600 m.</p>}
          {ds && ds.length > 0 && <ul className="mt-1 max-h-[50dvh] overflow-y-auto">{ds.map((t) => <DongTramGan key={t.ma} t={t} />)}</ul>}
        </div>
      )}
      {!tam && (
        <p className="mt-3 px-1 text-xs leading-relaxed text-mo">
          Gõ tên trạm để mở trạm đó. Gõ tên một địa điểm (trường, chợ, bệnh viện…) để xem các trạm quanh đó.
          Ví dụ: <a href="#tram/2773" className="font-semibold">Chợ Bến Thành (Q1 049)</a>.
        </p>
      )}
    </div>
  )
}

function ChiTietTram({ maTram, cheDoGio, setCheDoGio, gioChon, setGioChon, loaiNgay, ngay, setNgay, onDiTu, onDenDay }) {
  const [duLieu, setDuLieu] = useState(null)
  const [gan, setGan] = useState([])
  const [loi, setLoi] = useState(null)
  const [nhip, setNhip] = useState(0)                  // "Bây giờ": tải lại mỗi 30 giây

  useEffect(() => {
    if (cheDoGio !== 'bay_gio') return undefined
    const hen = setInterval(() => setNhip((x) => x + 1), 30000)
    return () => clearInterval(hen)
  }, [cheDoGio])

  useEffect(() => {
    const boHuy = new AbortController()
    // "Bây giờ": làm tròn LÊN tới phút kế tiếp, để chuyến vừa rời trạm (ví dụ 20:15 khi đã 20:15:30) không còn được tính là chuyến kế tiếp
    const gio = cheDoGio === 'bay_gio' ? gioLamTronLen() : gioChon
    setLoi(null)
    layTram(maTram, gio, loaiNgay, boHuy.signal).then(setDuLieu).catch((e) => { if (e.name !== 'AbortError') setLoi(e.message) })
    return () => boHuy.abort()
  }, [maTram, cheDoGio, gioChon, loaiNgay, nhip])

  const t = duLieu?.tram
  useEffect(() => {
    if (!t) return undefined
    const boHuy = new AbortController()
    layTramGan(t.vi_do, t.kinh_do, 400, boHuy.signal).then((d) => setGan(d.cac_tram)).catch(() => {})
    return () => boHuy.abort()
  }, [t])

  const diemBanDo = useMemo(() => (t ? [
    ...gan.filter((x) => x.ma !== t.ma).map((x) => ({ ...x, loai: 'tram' })),
    { ...t, loai: 'chinh' },
  ] : []), [t, gan])

  if (loi) return <p role="alert" className="rounded-2xl bg-red-50 p-4 text-sm text-red-800">{loi}</p>
  if (!duLieu || duLieu.tram.ma !== maTram) {
    return <div className="space-y-3" aria-busy="true"><div className="h-44 animate-pulse rounded-2xl bg-white" /><div className="h-80 animate-pulse rounded-2xl bg-white" /></div>
  }

  const diemTram = { loai: 'tram', ma: t.ma, ten: `${t.ten} (${t.ma_hien_thi})`, vi_do: t.vi_do, kinh_do: t.kinh_do }
  const gioXem = duLieu.gio

  return (
    <div className="space-y-4">
      <a href="#tram" className="inline-block text-sm font-semibold text-nhan no-underline md:hidden">‹ Tìm trạm khác</a>
      <section className="rounded-2xl border border-vien bg-white p-4 md:p-6">
        <p className="text-xs font-semibold text-phu">Trạm xe buýt · {t.ma_hien_thi}</p>
        <h1 className="mt-0.5 text-2xl font-extrabold tracking-tight">{t.ten}</h1>
        <p className="mt-0.5 text-sm text-phu">{t.dia_chi}</p>
        {t.ho_tro_khuyet_tat && (
          <p className="mt-2 inline-flex items-center gap-1.5 rounded-full bg-[#DBEAFE] px-2.5 py-1 text-[13px] font-semibold text-[#1E3A8A]">
            <XeLan /> Trạm có hỗ trợ người khuyết tật
          </p>
        )}
        <div className="mt-4 grid grid-cols-2 gap-2 sm:max-w-md">
          <button type="button" onClick={() => onDiTu(diemTram)}
                  className="h-11 rounded-xl border border-nhan bg-white text-sm font-bold text-nhan hover:bg-nhan-nhat">Đi từ trạm này</button>
          <button type="button" onClick={() => onDenDay(diemTram)}
                  className="h-11 rounded-xl bg-nhan text-sm font-bold text-white hover:bg-nhan-dam">Đến trạm này</button>
        </div>
      </section>

      <div className="grid grid-cols-[minmax(0,1fr)] gap-4 lg:grid-cols-[minmax(0,1.1fr)_minmax(0,1fr)]">
        <section className="rounded-2xl border border-vien bg-white p-4 md:p-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-base font-extrabold">Chuyến kế tiếp</h2>
            <div className="flex flex-wrap gap-2">
              <ChipGio cheDoGio={cheDoGio} setCheDoGio={setCheDoGio} gioChon={gioChon} setGioChon={setGioChon} chuBayGio="Bây giờ" chuLuc="Từ" />
              <ChipNgay ngay={ngay} setNgay={setNgay} />
            </div>
          </div>
          {duLieu.chuyen_ke_tiep.length === 0 && (
            <p className="mt-3 rounded-xl bg-canh-nen p-3 text-sm text-canh">Theo lịch, không còn chuyến nào dừng ở trạm này sau {gioXem}.</p>
          )}
          <ul className="mt-3 divide-y divide-vien rounded-xl border border-vien">
            {duLieu.chuyen_ke_tiep.map((c, i) => (
              <li key={i} className="flex items-center gap-3 px-3 py-2.5">
                <a href={`#tuyen/${c.route_id}`} className="w-14 shrink-0 no-underline"><TheTuyen so={c.so} mau={c.mau} /></a>
                <span className="min-w-0 flex-1 truncate text-[13px] text-phu">Hướng {c.huong}</span>
                <span className="text-[15px] font-extrabold tabular-nums">{c.gio}</span>
                <span className={`w-16 text-right text-xs ${c.sau_phut <= 15 ? 'font-bold text-nhan' : 'text-phu'}`}>
                  {c.sau_phut <= 0 ? 'đang tới' : c.sau_phut < 60 ? `${c.sau_phut} phút` : ''}
                </span>
              </li>
            ))}
          </ul>
          <p className="mt-3 text-[11px] leading-relaxed text-mo">
            Theo lịch chạy {TEN_LOAI_NGAY[duLieu.loai_ngay].toLowerCase()}, tính từ {gioXem}.
            Không phải vị trí xe thời gian thực: xe có thể đến sớm hoặc trễ vài phút.
          </p>
        </section>

        <div className="space-y-4">
          <section className="rounded-2xl border border-vien bg-white p-4 md:p-5">
            <h2 className="text-base font-extrabold">Tuyến đi qua <span className="font-semibold text-phu">({duLieu.cac_tuyen.length})</span></h2>
            <ul className="mt-2 space-y-1">
              {duLieu.cac_tuyen.map((r, i) => (
                <li key={`${r.route_id}-${i}`}>
                  <a href={`#tuyen/${r.route_id}`} className="flex items-center gap-3 rounded-xl px-2 py-2 no-underline hover:bg-xam-nhat">
                    <span className="w-14 shrink-0"><TheTuyen so={r.so} mau={r.mau} /></span>
                    <span className="min-w-0 flex-1">
                      <span className="block truncate text-[13px] font-semibold text-chu">{r.huong ? `Hướng ${r.huong}` : r.ten}</span>
                      <span className="block text-xs text-phu">{r.chuyen_ke ? `Chuyến kế: ${r.chuyen_ke}` : 'Hết chuyến sau giờ này'}</span>
                    </span>
                  </a>
                </li>
              ))}
            </ul>
          </section>
          <div className="h-64">
            <BanDoNho diem={diemBanDo} onBamDiem={(ma) => { window.location.hash = `tram/${ma}` }} nhanTroGiup={`Bản đồ quanh trạm ${t.ten}`} />
          </div>
          <p className="-mt-2 text-[11px] text-mo">Chấm xanh: trạm đang xem. Chấm trắng: trạm khác trong 400 m, bấm để mở.</p>
        </div>
      </div>
    </div>
  )
}

// Giờ và loại ngày ở trang này là riêng (lấy giá trị ban đầu từ trang Tìm đường), đổi ở đây không làm mất kết quả tìm đường
export default function TrangTram({ maTram, cheDoGio: gio0, gioChon: gioChon0, ngay: ngay0, onDiTu, onDenDay }) {
  const [cheDoGio, setCheDoGio] = useState(gio0)
  const [gioChon, setGioChon] = useState(gioChon0)
  const [ngay, setNgay] = useState(ngay0)
  const loaiNgay = loaiNgayCuaNgay(ngay)
  const props = { maTram, cheDoGio, setCheDoGio, gioChon, setGioChon, loaiNgay, ngay, setNgay, onDiTu, onDenDay }
  return (
    <div className="mx-auto grid max-w-[1280px] grid-cols-[minmax(0,1fr)] gap-5 px-4 py-5 md:grid-cols-[330px_minmax(0,1fr)] md:px-8 md:py-6">
      <aside className={`${maTram ? 'hidden md:block' : ''} md:sticky md:top-[72px] md:self-start`}>
        <TimTram />
      </aside>
      <div className={maTram ? '' : 'hidden md:block'}>
        {maTram
          ? <ChiTietTram {...props} />
          : (
            <div className="rounded-2xl border border-dashed border-vien-dam bg-white p-8 text-center">
              <h1 className="text-xl font-extrabold">Tra cứu trạm</h1>
              <p className="mx-auto mt-2 max-w-md text-sm text-phu">
                Xem tuyến nào đi qua một trạm và các chuyến kế tiếp theo lịch. Bấm vào tên trạm ở trang Tìm đường hay trang Tuyến cũng mở được trang này.
              </p>
            </div>
          )}
      </div>
    </div>
  )
}