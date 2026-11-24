import { useEffect, useId, useRef, useState } from 'react'
import ODiaDiem from './ODiaDiem.jsx'
import TuyChon from './TuyChon.jsx'
import { gioHienTai, ngayVN, thuCuaNgay } from '../tien_ich.js'
import ChonNgay from './ChonNgay.jsx'

// Phần nhập: điểm đi, điểm đến, nút đổi chiều, khung Tùy chọn tìm đường và nút Tìm đường.
// Chip, ChipGio, ChipNgay vẫn để dùng ở trang Trạm và trang Tuyến.

function DuongRay() {
  // Chấm điểm đi, đường chấm, ghim điểm đến bên trái hai ô nhập (như bản thiết kế)
  return (
    <div className="flex flex-col items-center gap-1 pb-3 pt-[34px]" aria-hidden="true">
      <span className="box-border h-3 w-3 rounded-full border-[3px] border-nhan bg-white" />
      <span className="w-0 flex-1 border-l-2 border-dotted border-[#94A6AD]" />
      <svg width="14" height="18" viewBox="0 0 14 18"><path d="M7 17s6-6.2 6-10A6 6 0 0 0 1 7c0 3.8 6 10 6 10z" fill="#D6461A" /><circle cx="7" cy="7" r="2.2" fill="#FFFFFF" /></svg>
    </div>
  )
}

// Chip bấm vào thì mở một khung nhỏ bên dưới; bấm ra ngoài hoặc Esc thì đóng
export function Chip({ nhan, bieuTuong, children, nhanTroGiup }) {
  const [mo, setMo] = useState(false)
  const [canhPhai, setCanhPhai] = useState(false)     // chip sát mép phải màn hình: khung bật ra canh theo mép phải để không tràn
  const khung = useRef(null)
  const id = useId()
  useEffect(() => {
    if (!mo) return undefined
    const ngoai = (e) => { if (!khung.current?.contains(e.target)) setMo(false) }
    const esc = (e) => { if (e.key === 'Escape') setMo(false) }
    document.addEventListener('mousedown', ngoai)
    document.addEventListener('keydown', esc)
    return () => { document.removeEventListener('mousedown', ngoai); document.removeEventListener('keydown', esc) }
  }, [mo])
  return (
    <div ref={khung} className="relative">
      <button type="button" aria-expanded={mo} aria-controls={id} aria-label={nhanTroGiup}
              onClick={() => {
                const r = khung.current?.getBoundingClientRect()
                setCanhPhai(Boolean(r) && r.left + 288 > window.innerWidth - 16)
                setMo((x) => !x)
              }}
              className={`flex h-9 items-center gap-1.5 rounded-full border px-3 text-[13px] text-chu
                          ${mo ? 'border-nhan bg-nhan-nhat' : 'border-vien-dam bg-white hover:bg-xam-nhat'}`}>
        {bieuTuong}{nhan}
        <svg width="10" height="10" viewBox="0 0 10 10" aria-hidden="true"><path d="M2 3.5 5 6.5 8 3.5" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" /></svg>
      </button>
      {mo && (
        <div id={id} className={`absolute ${canhPhai ? 'right-0' : 'left-0'} top-11 z-30 w-72 max-w-[calc(100vw-2rem)] rounded-2xl border border-vien bg-white p-3.5 shadow-[0_12px_32px_rgba(14,42,51,0.16)]`}>
          {children(() => setMo(false))}
        </div>
      )}
    </div>
  )
}

// Chip giờ đi: "Đi bây giờ" (tự nhảy theo phút) hoặc một giờ chọn sẵn. Dùng ở trang Tìm đường và trang Trạm.
export function ChipGio({ cheDoGio, setCheDoGio, gioChon, setGioChon, chuBayGio = 'Đi bây giờ', chuLuc = 'Đi lúc' }) {
  const [gioBayGio, setGioBayGio] = useState(gioHienTai)
  useEffect(() => {
    if (cheDoGio !== 'bay_gio') return undefined
    setGioBayGio(gioHienTai())
    const hen = setInterval(() => setGioBayGio(gioHienTai()), 20000)
    return () => clearInterval(hen)
  }, [cheDoGio])
  const tenNhom = useId()
  const nhanGio = cheDoGio === 'bay_gio' ? `${chuBayGio} · ${gioBayGio}` : `${chuLuc} ${gioChon}`
  return (
    <Chip nhan={nhanGio} bieuTuong={BieuTuongDongHo} nhanTroGiup={`Giờ đi: ${nhanGio}`}>
      {(dong) => (
        <div className="space-y-2 text-sm">
          <label className="flex cursor-pointer items-center gap-2">
            <input type="radio" name={tenNhom} checked={cheDoGio === 'bay_gio'} className="accent-[#007550]"
                   onChange={() => { setCheDoGio('bay_gio'); dong() }} />
            {chuBayGio}
          </label>
          <label className="flex cursor-pointer items-center gap-2">
            <input type="radio" name={tenNhom} checked={cheDoGio === 'chon'} className="accent-[#007550]"
                   onChange={() => setCheDoGio('chon')} />
            Chọn giờ đi
            <input type="time" value={gioChon} aria-label="Giờ đi"
                   onChange={(e) => { setGioChon(e.target.value || '07:00'); setCheDoGio('chon') }}
                   className="ml-auto h-9 rounded-lg border border-vien-dam px-2 text-sm" />
          </label>
          <p className="text-[11px] leading-snug text-mo">Giờ tính theo lịch chạy GTFS, không phải vị trí xe thời gian thực.</p>
        </div>
      )}
    </Chip>
  )
}

// Chip ngày đi (trang Trạm, trang Tuyến): "Thứ Ba 24/11/2026", bấm để đổi ngày
export function ChipNgay({ ngay, setNgay }) {
  const nhan = `${thuCuaNgay(ngay)} ${ngayVN(ngay)}`
  return (
    <Chip nhan={nhan} nhanTroGiup={`Ngày đi: ${nhan}`}>
      {() => <ChonNgay ngay={ngay} setNgay={setNgay} />}
    </Chip>
  )
}

const BieuTuongDongHo = (
  <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><circle cx="7" cy="7" r="5.5" fill="none" stroke="currentColor" strokeWidth="1.5" /><path d="M7 4v3l2 1.5" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" /></svg>
)
export default function KhungNhap({
  diemDi, diemDen, setDiemDi, setDiemDen, onDoiChieu, onViTriCuaToi,
  cheDoGio, setCheDoGio, gioChon, setGioChon, ngay, setNgay,
  dangTim, onTim, onViDu, coKetQua,
}) {
  return (
    <div>
      <section aria-label="Điểm đi và điểm đến" className="flex items-stretch gap-2.5">
        <DuongRay />
        <div className="flex min-w-0 flex-1 flex-col gap-2.5">
          <ODiaDiem nhan="Điểm đi" giaTri={diemDi} onChon={setDiemDi} onViTriCuaToi={onViTriCuaToi}
                    goiYNhap="Trạm, địa điểm hoặc số nhà…" />
          <ODiaDiem nhan="Điểm đến" giaTri={diemDen} onChon={setDiemDen}
                    goiYNhap="Bạn muốn đi đâu?" />
        </div>
        <div className="flex flex-col justify-center pt-5">
          <button type="button" onClick={onDoiChieu} disabled={!diemDi && !diemDen}
                  aria-label="Đổi chiều điểm đi và điểm đến" title="Đổi chiều"
                  className="flex h-11 w-11 items-center justify-center rounded-[10px] border border-vien-dam bg-white text-chu
                             hover:bg-xam-nhat disabled:cursor-not-allowed disabled:opacity-40">
            <svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M6 3v13M6 16l-3-3M6 16l3-3M14 17V4M14 4l-3 3M14 4l3 3" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" /></svg>
          </button>
        </div>
      </section>

      <TuyChon cheDoGio={cheDoGio} setCheDoGio={setCheDoGio} gioChon={gioChon} setGioChon={setGioChon}
               ngay={ngay} setNgay={setNgay} thuGon={coKetQua} />

      <button type="button" onClick={onTim} disabled={!diemDi || !diemDen || dangTim}
              className="mt-4 flex h-[52px] w-full items-center justify-center gap-2 rounded-2xl bg-nhan text-base font-bold text-white
                         shadow-[0_6px_16px_rgba(0,117,80,0.28)] transition-colors hover:bg-nhan-dam
                         disabled:cursor-not-allowed disabled:bg-vien-dam disabled:text-white disabled:shadow-none">
        {dangTim && <span className="h-4 w-4 animate-spin rounded-full border-2 border-white/40 border-t-white" />}
        {dangTim ? 'Đang tìm…' : 'Tìm đường'}
      </button>

      {!diemDi && !diemDen && (
        <button type="button" onClick={onViDu}
                className="mt-2 w-full rounded-lg py-1.5 text-center text-[13px] font-semibold text-nhan hover:bg-nhan-nhat">
          Thử ví dụ: Chợ Bến Thành → ĐH Công nghiệp, 07:00
        </button>
      )}
    </div>
  )
}