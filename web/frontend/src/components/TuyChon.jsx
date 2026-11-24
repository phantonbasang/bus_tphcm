import { useEffect, useState } from 'react'
import { gioHienTai, ngayVN, thuCuaNgay } from '../tien_ich.js'
import ChonNgay from './ChonNgay.jsx'

// Khung "Tùy chọn tìm đường": giờ đi và loại ngày (5 lịch). Mở sẵn; có kết quả thì tự thu gọn, bấm "Sửa" để mở lại.
// Quãng đi bộ tối đa (500 m) và mức chấp nhận chậm hơn (25%, ít nhất 15 phút) là tham số của định nghĩa đã kiểm định
// trong khóa luận (giao_thuc/dinh_nghia_chot.json), nên chỉ hiện để người dùng biết, không cho đổi.

function Nhom({ nhan, giaiThich, children }) {
  return (
    <div className="space-y-1.5">
      <div className="text-[13px] font-semibold text-chu">{nhan}</div>
      {children}
      {giaiThich && <p className="text-[11px] leading-snug text-mo">{giaiThich}</p>}
    </div>
  )
}

function NutChon({ cacLuaChon, giaTri, onDoi, nhan }) {
  return (
    <div role="radiogroup" aria-label={nhan} className={`grid gap-1 rounded-xl bg-xam-nhat p-1`}
         style={{ gridTemplateColumns: `repeat(${cacLuaChon.length}, minmax(0, 1fr))` }}>
      {cacLuaChon.map(([gt, chu, phu]) => (
        <button key={String(gt)} type="button" role="radio" aria-checked={giaTri === gt} onClick={() => onDoi(gt)}
                className={`flex min-h-10 flex-col items-center justify-center rounded-lg px-1 py-1 text-center leading-tight
                            ${giaTri === gt ? 'bg-white text-nhan shadow-sm ring-1 ring-nhan' : 'text-phu hover:bg-white/70'}`}>
          <span className={`text-[13px] ${giaTri === gt ? 'font-bold' : 'font-medium'}`}>{chu}</span>
          {phu && <span className="text-[10px] text-mo">{phu}</span>}
        </button>
      ))}
    </div>
  )
}

export default function TuyChon({
  cheDoGio, setCheDoGio, gioChon, setGioChon, ngay, setNgay, thuGon,
}) {
  const [mo, setMo] = useState(true)
  useEffect(() => { if (thuGon) setMo(false) }, [thuGon])     // có kết quả thì tự thu gọn cho kết quả lên cao
  const [bayGio, setBayGio] = useState(gioHienTai)
  useEffect(() => {
    const hen = setInterval(() => setBayGio(gioHienTai()), 20000)
    return () => clearInterval(hen)
  }, [])

  const tomTat = [
    cheDoGio === 'bay_gio' ? `Đi bây giờ (${bayGio})` : `Đi lúc ${gioChon}`,
    `${thuCuaNgay(ngay)} ${ngayVN(ngay)}`,
  ].join(' · ')

  return (
    <section aria-label="Tùy chọn tìm đường" className="mt-3 rounded-2xl border border-vien bg-nen/60">
      <button type="button" onClick={() => setMo((x) => !x)} aria-expanded={mo}
              className="flex w-full items-center justify-between gap-2 px-3.5 py-2.5 text-left">
        <span className="min-w-0">
          <span className="block text-[13px] font-bold text-chu">Tùy chọn tìm đường</span>
          {!mo && <span className="block truncate text-xs text-phu">{tomTat}</span>}
        </span>
        <span className="shrink-0 text-xs font-semibold text-nhan">{mo ? 'Thu gọn ▴' : 'Sửa ▾'}</span>
      </button>

      {mo && (
        <div className="space-y-3.5 border-t border-vien px-3.5 pb-3.5 pt-3">
          <Nhom nhan="Giờ đi">
            <NutChon nhan="Giờ đi" giaTri={cheDoGio} onDoi={setCheDoGio}
                     cacLuaChon={[['bay_gio', 'Đi bây giờ', bayGio], ['chon', 'Chọn giờ khác', cheDoGio === 'chon' ? gioChon : 'bấm để chọn']]} />
            {cheDoGio === 'chon' && (
              <label className="flex items-center gap-2 text-[13px] text-phu">
                Giờ xuất phát
                <input type="time" value={gioChon} onChange={(e) => setGioChon(e.target.value || '07:00')}
                       className="h-9 rounded-lg border border-vien-dam bg-white px-2 text-sm font-semibold text-chu" />
              </label>
            )}
          </Nhom>

          <Nhom nhan="Ngày đi">
            <ChonNgay ngay={ngay} setNgay={setNgay} />
          </Nhom>

          <p className="rounded-lg bg-xam-nhat px-3 py-2 text-[11px] leading-snug text-phu">
            Theo định nghĩa đã kiểm định trong khóa luận: mỗi đoạn đi bộ (ra trạm, đổi trạm, tới nơi) không quá 500 m theo
            đường phố; lộ trình Ít chuyển tuyến và Ít đi bộ không đến muộn hơn lộ trình nhanh nhất quá 25% (ít nhất 15 phút).
          </p>

        </div>
      )}
    </section>
  )
}