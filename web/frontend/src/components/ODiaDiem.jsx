import { useEffect, useId, useRef, useState } from 'react'
import { goiY } from '../api.js'
import XeLan from './XeLan.jsx'

// Ô nhập điểm đi / điểm đến có gợi ý khi đang gõ.
// - Gọi /api/goi_y khi đã gõ từ 3 ký tự và ngừng gõ 0,3 giây; lời gọi cũ bị hủy khi có câu gõ mới.
// - Gợi ý chia hai nhóm: trạm xe buýt (GTFS) và địa điểm (OpenStreetMap trên máy).
// - Ô điểm đi: khi ô trống và đang được chọn, hiện thêm dòng "Vị trí của tôi".
// - Dùng được bằng bàn phím: mũi tên lên/xuống, Enter để chọn, Esc để đóng.
// - Danh sách gợi ý nổi ngay dưới ô, đè lên phần bên dưới (khung trái cuộn được nên không bị cắt).

const SO_KY_TU_TOI_THIEU = 3
const CHO_NGUNG_GO_MS = 300

function doiGoiY(duLieu) {
  const tram = (duLieu.tram ?? []).map((t) => ({
    loai: 'tram', khoa: `tram-${t.ma}`, ma: t.ma, ma_hien_thi: t.ma_hien_thi, ten: t.ten, phu: [t.ma_hien_thi, t.dia_chi].filter(Boolean).join(' · '),
    cacTuyen: t.cac_tuyen ?? [], vi_do: t.vi_do, kinh_do: t.kinh_do, hoTro: Boolean(t.ho_tro_khuyet_tat),
  }))
  const diaDiem = (duLieu.dia_chi ?? []).map((d, i) => ({
    loai: 'dia_diem', khoa: `dd-${i}-${d.vi_do}-${d.kinh_do}`, ten: d.ten, phu: d.mo_ta, cacTuyen: [],
    vi_do: d.vi_do, kinh_do: d.kinh_do,
  }))
  return [...tram, ...diaDiem]
}

function BieuTuongViTri() {
  return (
    <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" className="shrink-0">
      <circle cx="8" cy="8" r="5" fill="#2563EB" />
      <circle cx="8" cy="8" r="2" fill="#FFFFFF" />
    </svg>
  )
}

export default function ODiaDiem({ nhan, giaTri, onChon, goiYNhap, onViTriCuaToi }) {
  const [chu, setChu] = useState(giaTri?.ten ?? '')
  const [ds, setDs] = useState([])
  const [mo, setMo] = useState(false)
  const [dangChon, setDangChon] = useState(false)       // ô đang có tiêu điểm
  const [dangTai, setDangTai] = useState(false)
  const [loi, setLoi] = useState(null)
  const [khongThay, setKhongThay] = useState(false)    // đã tìm nhưng không có kết quả nào
  const [viTri, setViTri] = useState(-1)
  const huyLoiGoi = useRef(null)
  const idDs = useId()
  const idO = useId()

  // Điểm được đặt từ bên ngoài (đổi chiều, bấm bản đồ, ví dụ, đường dẫn) thì ô hiện đúng tên điểm đó.
  // Riêng khi điểm bị bỏ vì người dùng đang sửa chữ thì giữ nguyên chữ đang gõ.
  const giaTriTruoc = useRef(giaTri)
  useEffect(() => {
    const truoc = giaTriTruoc.current
    giaTriTruoc.current = giaTri
    if (giaTri) setChu(giaTri.ten)
    else setChu((c) => (truoc && c === truoc.ten ? '' : c))
  }, [giaTri])

  // Gọi gợi ý sau khi ngừng gõ
  useEffect(() => {
    const cau = chu.trim()
    if (cau.length < SO_KY_TU_TOI_THIEU || (giaTri && cau === giaTri.ten)) {
      setDs([])
      setDangTai(false)
      setLoi(null)
      setKhongThay(false)
      return undefined
    }
    const hen = setTimeout(async () => {
      huyLoiGoi.current?.abort()
      const boHuy = new AbortController()
      huyLoiGoi.current = boHuy
      setDangTai(true)
      try {
        const duLieu = await goiY(cau, boHuy.signal)
        const moi = doiGoiY(duLieu)
        setDs(moi)
        setKhongThay(moi.length === 0)
        setLoi(duLieu.loi_dia_chi ?? null)
        setViTri(-1)
        setMo(true)
      } catch (e) {
        if (e.name !== 'AbortError') {
          setDs([])
          setLoi('Không kết nối được hệ thống tìm đường (back-end). Kiểm tra cửa sổ chạy chay_web.bat còn mở không.')
          setMo(true)
        }
      } finally {
        if (huyLoiGoi.current === boHuy) setDangTai(false)
      }
    }, CHO_NGUNG_GO_MS)
    return () => clearTimeout(hen)
  }, [chu, giaTri])

  function chon(muc) {
    onChon(muc)
    setChu(muc.ten)
    setDs([])
    setMo(false)
  }

  function khiGo(e) {
    setChu(e.target.value)
    if (giaTri) onChon(null)          // sửa chữ sau khi đã chọn thì bỏ điểm đã chọn
  }

  function khiBamPhim(e) {
    if (!mo || ds.length === 0) return
    if (e.key === 'ArrowDown') {
      e.preventDefault()
      setViTri((v) => (v + 1) % ds.length)
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      setViTri((v) => (v <= 0 ? ds.length - 1 : v - 1))
    } else if (e.key === 'Enter') {
      e.preventDefault()
      chon(ds[Math.max(viTri, 0)])
    } else if (e.key === 'Escape') {
      setMo(false)
    }
  }

  const hienViTri = Boolean(onViTriCuaToi) && dangChon && chu.trim() === ''
  const hienDs = (mo && (ds.length > 0 || loi || khongThay)) || hienViTri
  const laViTri = giaTri?.loai === 'vi_tri'

  return (
    <div className="relative min-w-0">
      <label htmlFor={idO} className="mb-1 block text-xs font-semibold text-phu">{nhan}</label>
      <div className="relative">
        <input
          id={idO}
          type="text"
          role="combobox"
          autoComplete="off"
          aria-expanded={Boolean(hienDs)}
          aria-controls={idDs}
          aria-autocomplete="list"
          aria-activedescendant={viTri >= 0 ? `${idDs}-${viTri}` : undefined}
          className={`h-12 w-full rounded-xl border border-vien-dam bg-nen/50 pl-3.5 pr-16 text-[15px] font-medium outline-none
                      placeholder:font-normal placeholder:text-mo focus:border-nhan focus:bg-white focus:ring-4 focus:ring-nhan-nhat
                      ${laViTri ? 'text-blue-700' : 'text-chu'}`}
          placeholder={goiYNhap}
          value={chu}
          onChange={khiGo}
          onKeyDown={khiBamPhim}
          onFocus={() => { setDangChon(true); if (ds.length > 0) setMo(true) }}
          onBlur={() => { setDangChon(false); setMo(false) }}
        />
        <div className="absolute inset-y-0 right-2 flex items-center gap-1">
          {dangTai && <span className="h-4 w-4 animate-spin rounded-full border-2 border-vien-dam border-t-nhan" />}
          {chu && (
            <button
              type="button"
              aria-label={`Xóa ${nhan.toLowerCase()}`}
              className="flex h-8 w-8 items-center justify-center rounded-md text-xl leading-none text-mo hover:bg-xam-nhat hover:text-chu"
              onMouseDown={(e) => e.preventDefault()}
              onClick={() => { setChu(''); onChon(null) }}
            >
              ×
            </button>
          )}
        </div>
      </div>

      {hienDs && (
        <ul id={idDs} role="listbox" aria-label={`Gợi ý ${nhan.toLowerCase()}`}
            className="absolute inset-x-0 top-full z-20 mt-1.5 max-h-80 overflow-auto rounded-2xl border border-vien bg-white py-1.5 shadow-[0_12px_32px_rgba(14,42,51,0.16)]">
          {hienViTri && (
            <li role="presentation">
              <div role="option" aria-selected="false" tabIndex={-1}
                   className="flex cursor-pointer items-center gap-2 px-3 py-2.5 text-sm font-semibold text-blue-700 hover:bg-xam-nhat"
                   onMouseDown={(e) => e.preventDefault()}
                   onClick={() => onViTriCuaToi()}>
                <BieuTuongViTri /> Vị trí của tôi
              </div>
            </li>
          )}
          {!hienViTri && ds.map((muc, i) => (
            <li key={muc.khoa} role="presentation">
              {(i === 0 || ds[i - 1].loai !== muc.loai) && (
                <div className="px-3 pb-1 pt-2 text-xs font-semibold text-mo">
                  {muc.loai === 'tram' ? 'Trạm xe buýt' : 'Địa điểm'}
                </div>
              )}
              <div
                id={`${idDs}-${i}`}
                role="option"
                aria-selected={i === viTri}
                className={`cursor-pointer px-3 py-2 ${i === viTri ? 'bg-nhan-nhat' : 'hover:bg-xam-nhat'}`}
                onMouseDown={(e) => e.preventDefault()}   // giữ ô nhập không mất tiêu điểm trước khi chọn
                onMouseEnter={() => setViTri(i)}
                onClick={() => chon(muc)}
              >
                <div className="text-sm font-semibold text-chu">{muc.ten}{muc.hoTro && <XeLan className="ml-1.5" />}</div>
                {muc.phu && <div className="truncate text-xs text-phu">{muc.phu}</div>}
                {muc.cacTuyen.length > 0 && (
                  <div className="mt-1 flex flex-wrap gap-1">
                    {muc.cacTuyen.slice(0, 8).map((so) => (
                      <span key={so} className="rounded-[5px] bg-xam-nhat px-1.5 py-0.5 text-[11px] font-bold text-chu">{so}</span>
                    ))}
                    {muc.cacTuyen.length > 8 && (
                      <span className="px-1 text-[11px] text-phu">+{muc.cacTuyen.length - 8}</span>
                    )}
                  </div>
                )}
              </div>
            </li>
          ))}
          {!hienViTri && khongThay && !loi && (
            <li className="px-3 py-2.5 text-[13px] text-phu">Không thấy trạm hay địa điểm nào khớp. Thử gõ ngắn hơn, hoặc bấm chọn trên bản đồ.</li>
          )}
          {!hienViTri && loi && <li className="px-3 py-2 text-xs text-canh">{loi}</li>}
        </ul>
      )}
    </div>
  )
}