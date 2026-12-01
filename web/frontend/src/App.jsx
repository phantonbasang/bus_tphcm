import { useEffect, useRef, useState } from 'react'
import BanDo from './components/BanDo.jsx'
import KhungNhap from './components/KhungNhap.jsx'
import { ChonUuTien, DanhSachLoTrinh, KhungChoKetQua } from './components/ThanhPhuongAn.jsx'
import ChiTiet from './components/ChiTiet.jsx'
import TrangTuyen from './components/TrangTuyen.jsx'
import TrangTram from './components/TrangTram.jsx'
import DauTrang, { Logo, MucChinh } from './components/DauTrang.jsx'
import { layTenDiem, timDuong } from './api.js'
import { khoangGio, lyDoTram } from './components/GioHoatDong.jsx'
import {
  CAC_PHUONG_AN, VI_DU, docThamSoUrl, gioHienTai, kmVN, loaiNgayCuaNgay, ngayGanNhatCuaLoai, ngayHomNay, taoUrl, trongVung,
} from './tien_ich.js'

// Bố cục theo bản thiết kế:
// - Máy tính: khung trái 420 px (logo, mục chính, nhập điểm, chip, ba thẻ F/A/B, chi tiết) + bản đồ bên phải.
// - Điện thoại: bản đồ phía trên (bấm thanh kéo để phóng to / thu nhỏ), khung nhập và kết quả trượt lên bên dưới.
// - Các trang khác theo phần sau dấu #: #tuyen, #tuyen/<route_id>, #tram, #tram/<mã trạm>.
//   Trang Tìm đường luôn nằm trong trang (chỉ ẩn đi) để bản đồ và kết quả không mất khi chuyển qua lại.

const KHOA_LUU = 'tro_ly_xe_buyt_uu_tien'      // nhớ phương án ưu tiên trên trình duyệt này

function docUuTien() {
  try {
    const ma = localStorage.getItem(KHOA_LUU)
    return CAC_PHUONG_AN.some((p) => p.ma === ma) ? ma : 'F'
  } catch {
    return 'F'
  }
}

function ghiUuTien(ma) {
  try { localStorage.setItem(KHOA_LUU, ma) } catch { /* trình duyệt chặn lưu: bỏ qua */ }
}

// "#tuyen/40" -> { trang: 'tuyen', id: '40' }
function docTrang() {
  const [trang, ...con] = decodeURIComponent(window.location.hash.replace(/^#\/?/, '')).split('/')
  return ['tuyen', 'tram'].includes(trang) ? { trang, id: con.join('/') || null } : { trang: 'tim', id: null }
}

// Khóa của một bộ đầu vào: kết quả chỉ hiện khi khóa lúc tìm khớp với đầu vào hiện tại
// (đổi điểm, giờ, ngày hay tùy chọn thì kết quả cũ tự ẩn, không lo kết quả về muộn ghi đè).
function khoaTim({ diemDi, diemDen, cheDoGio, gioChon, loaiNgay }) {
  if (!diemDi || !diemDen) return null
  return [diemDi.vi_do, diemDi.kinh_do, diemDi.ma ?? '', diemDen.vi_do, diemDen.kinh_do, diemDen.ma ?? '',
    cheDoGio === 'bay_gio' ? 'bay_gio' : gioChon, loaiNgay].join('|')
}

// Điểm là trạm (chọn trong gợi ý, trên trang Trạm, hoặc trạm gần nhất) thì gửi mã trạm: back-end tìm đúng như mẫu S2
const maTram = (d) => (d?.loai === 'tram' && d.ma ? String(d.ma) : null)

// Điểm đi / điểm đến không có trạm nào trong 500 m đi bộ: theo mô hình đã kiểm định thì không có hành trình.
// Hiện các trạm gần nhất (khoảng cách theo đường phố) để người dùng chọn làm điểm đi / điểm đến rồi tìm lại.
function BaoMoRong({ moRong, loaiNgay, onDungTram }) {
  if (moRong.ket_qua === 'doan_xa_tram') {
    const doan = [['di', 'điểm đi', moRong.xe_om_di, moRong.diem_di], ['den', 'điểm đến', moRong.xe_om_den, moRong.diem_den]]
      .filter(([, , x]) => x)
    return (
      <div role="status" className="mb-3 rounded-2xl border border-[#F6D9A8] bg-canh-nen px-4 py-2.5 text-[13px] leading-relaxed text-canh"
           title="Không có trạm trong 500 m đi bộ. Thời gian xe ôm là ước lượng (20 km/giờ, cộng 5 phút gọi xe)">
        {doan.map(([loai, nhan, x, ds]) => {
          // Điểm đi: các trạm gần hơn trạm được chọn mà không dùng được (hết chuyến, chưa có chuyến, không có tuyến tới điểm đến)
          const boQua = loai === 'di' ? (ds ?? []).filter((t) => t.ma !== x.tram.ma && t.met < x.tram.met) : []
          return (
            <div key={loai}>
              {boQua.map((t) => (
                <p key={t.ma}>Trạm gần {nhan} nhất <b>{t.ten_tram}</b> (cách {kmVN(t.met)}) {lyDoTram(t, loaiNgay)}.</p>
              ))}
              <p>
                {boQua.length > 0 ? 'Nên ra trạm' : `Trạm gần ${nhan} nhất`} <b>{x.tram.ten_tram}</b> cách {kmVN(x.met)} · xe ôm ~{x.phut}′
                {x.tram.gio_dau && <> · trạm {khoangGio(x.tram)}</>}
              </p>
            </div>
          )
        })}
      </div>
    )
  }
  if (moRong.ket_qua !== 'ngoai_ban_kinh') return null
  const phan = [['di', 'điểm đi', moRong.diem_di], ['den', 'điểm đến', moRong.diem_den]].filter(([, , ds]) => ds?.length)
  return (
    <div role="status" className="mb-3 rounded-2xl border border-[#F6D9A8] bg-canh-nen px-4 py-3 text-[13px] leading-relaxed text-canh">
      <p className="font-bold">Không có trạm xe buýt trong {moRong.ban_kinh} m đi bộ</p>
      <p className="mt-1">Giờ này từ các trạm gần nhất cũng không có chuyến phù hợp tới điểm đến (giờ chạy của từng trạm ghi bên dưới). Đi xe ôm, taxi, hoặc chọn một trạm rồi thử giờ khác.</p>
      {phan.map(([loai, nhan, ds]) => (
        <div key={loai} className="mt-2">
          <p className="font-semibold">Trạm gần {nhan} nhất:</p>
          <ul className="mt-1 space-y-1.5">
            {ds.map((t) => (
              <li key={t.ma}>
                <button type="button" onClick={() => onDungTram(loai, t)}
                        className="flex min-h-11 w-full items-center justify-between gap-3 rounded-xl border border-vien-dam bg-white px-3 py-2 text-left text-chu hover:bg-nhan-nhat">
                  <span className="min-w-0"><span className="block font-semibold">{t.ten_tram}</span>
                    <span className="block text-xs text-phu">Mã {t.ma_hien_thi}</span></span>
                  <span className="shrink-0 text-right text-xs text-phu">{kmVN(t.met)}{t.theo_duong_pho ? '' : ' (đường thẳng)'}<br />~{t.phut_di_bo} phút đi bộ
                    {t.gio_dau && <><br />chuyến {t.gio_dau}–{t.gio_cuoi}</>}</span>
                </button>
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  )
}

export default function App() {
  const [{ trang, id: idTrang }, setTrang] = useState(docTrang)
  const [diemDi, setDiemDi] = useState(null)
  const [diemDen, setDiemDen] = useState(null)
  const [cheDoGio, setCheDoGio] = useState('bay_gio')     // 'bay_gio' | 'chon'
  const [gioChon, setGioChon] = useState('07:00')
  const [ngay, setNgay] = useState(ngayHomNay)              // ngày đi (YYYY-MM-DD); lịch chạy suy ra từ thứ
  const loaiNgay = loaiNgayCuaNgay(ngay)
  const [phuongAn, setPhuongAn] = useState(docUuTien)    // phương án đang chọn; cũng là ưu tiên cho lần sau
  const [ketQua, setKetQua] = useState(null)              // { khoa, duLieu }
  const [dangTim, setDangTim] = useState(false)
  const [loi, setLoi] = useState(null)
  const [daSaoChep, setDaSaoChep] = useState(false)
  const [dangDinhVi, setDangDinhVi] = useState(false)
  const [banDoLon, setBanDoLon] = useState(false)          // chỉ dùng trên điện thoại
  const vungKetQua = useRef(null)

  const dauVao = { diemDi, diemDen, cheDoGio, gioChon, loaiNgay }
  const khoaHienTai = khoaTim(dauVao)
  const kq = ketQua && ketQua.khoa === khoaHienTai ? ketQua.duLieu : null
  const ketQuaCu = Boolean(ketQua) && !kq
  // Lộ trình đang xem: các lộ trình cùng giờ đến khác tuyến (F1, B1…) chỉ có ở một lần tìm; lần tìm mới không có thì quay về F
  const dangChon = kq?.phuong_an?.[phuongAn] ? phuongAn : 'F'

  useEffect(() => {
    const doi = () => { setTrang(docTrang()); window.scrollTo(0, 0) }
    window.addEventListener('hashchange', doi)
    return () => window.removeEventListener('hashchange', doi)
  }, [])

  useEffect(() => { setLoi(null) }, [diemDi, diemDen])

  // Lộ trình dự phòng: nhóm phương án nào có chặng xe thưa chuyến (lỡ chuyến phải chờ từ 30 phút) thì tìm lại với
  // tranh_tuyen = các tuyến thưa đó. Lặp tối đa 3 lần, mỗi lần tránh thêm các tuyến thay thế vừa tìm được (giữ các tuyến
  // của lộ trình gốc), để có nhiều lựa chọn (vd 148 › 152 rồi 148 › 103); dừng khi giờ tới vượt vùng đủ nhanh Ω.
  // Chạy nền sau khi kết quả chính đã hiện; lỗi thì bỏ qua.
  async function timDuPhong(khoa, yeuCau, duLieu) {
    const them = {}
    const han = duLieu.thuat_toan?.gio_muon_nhat ?? '99:99'
    for (const n of duLieu.nhom_trung) {
      const goc = duLieu.phuong_an[n[0]]
      const changThua = goc.cac_chang.filter((c) => c.loai === 'xe' && c.thua_chuyen)
      if (changThua.length === 0) continue
      const tuyenGoc = new Set(goc.cac_chang.filter((c) => c.loai === 'xe').map((c) => c.route_id))
      const soThua = [...new Set(changThua.map((c) => c.so_tuyen))]
      let tranh = [...new Set(changThua.map((c) => c.route_id))]
      const ds = []
      try {
        for (let lan = 0; lan < 3 && tranh.length <= 5; lan++) {
          const kq = await timDuong({ ...yeuCau, tranh_tuyen: tranh })
          const pa = kq.trang_thai === 'co_hanh_trinh' ? kq.phuong_an.F : null
          if (!pa || pa.gio_den > han) break
          ds.push({ ...pa, la_lua_chon_cua: n[0], loai_lua_chon: 'tranh_tuyen_thua', tranh: soThua, cham_hon_giay: pa.giay - goc.giay })
          const moi = [...new Set(pa.cac_chang.filter((c) => c.loai === 'xe' && !tuyenGoc.has(c.route_id)).map((c) => c.route_id))]
          if (moi.length === 0) break
          tranh = [...tranh, ...moi]
        }
      } catch { /* lộ trình dự phòng chỉ là thông tin thêm */ }
      if (ds.length) them[n[0]] = ds
    }
    if (Object.keys(them).length === 0) return
    setKetQua((cu) => {
      if (!cu || cu.khoa !== khoa) return cu
      const d = cu.duLieu
      const phuongAn = { ...d.phuong_an }
      const luaChon = { ...(d.lua_chon_khac ?? {}) }
      const chuoi = (p) => p.cac_chang.filter((c) => c.loai === 'xe').map((c) => c.route_id).join('>')
      for (const [ma, ds] of Object.entries(them)) {
        ds.forEach((pa, i) => {
          const trung = Object.entries(phuongAn).find(([, p]) => chuoi(p) === chuoi(pa))
          if (trung) {        // đã có lộ trình cùng chuỗi tuyến: ghi thêm là nó tránh được tuyến thưa
            if (trung[1].la_lua_chon_cua === ma) phuongAn[trung[0]] = { ...trung[1], tranh: pa.tranh }
            return
          }
          phuongAn[`${ma}_TT${i + 1}`] = pa
          luaChon[ma] = [...(luaChon[ma] ?? []), `${ma}_TT${i + 1}`]
        })
        luaChon[ma] = [...luaChon[ma] ?? []].sort((a, b) => phuongAn[a].giay - phuongAn[b].giay)
      }
      return { ...cu, duLieu: { ...d, phuong_an: phuongAn, lua_chon_khac: luaChon } }
    })
  }

  async function thucHienTim(dv) {
    const gio = dv.cheDoGio === 'bay_gio' ? gioHienTai() : dv.gioChon
    const khoa = khoaTim(dv)
    setDangTim(true)
    setLoi(null)
    try {
      const yeuCau = {
        vi_do_di: dv.diemDi.vi_do, kinh_do_di: dv.diemDi.kinh_do,
        vi_do_den: dv.diemDen.vi_do, kinh_do_den: dv.diemDen.kinh_do,
        gio, loai_ngay: dv.loaiNgay, ma_tram_di: maTram(dv.diemDi), ma_tram_den: maTram(dv.diemDen),
      }
      const goc = await timDuong(yeuCau)
      // Ngoài giờ hoạt động (đêm khuya, rạng sáng, hoặc chỉ có lộ trình chờ qua đêm): back-end vẫn trả kết quả thuật toán,
      // web không đề xuất lộ trình mà chỉ báo giờ chạy của các trạm và gợi ý tìm lại đúng giờ có xe.
      const duLieu = goc.ngoai_gio_hoat_dong
        ? { ...goc, trang_thai: 'ngoai_gio_hoat_dong', trang_thai_thuat_toan: goc.trang_thai, phuong_an: undefined, nhom_trung: undefined }
        : goc
      setKetQua({ khoa, duLieu })
      if (duLieu.trang_thai === 'co_hanh_trinh' && window.matchMedia('(max-width: 767px)').matches) {
        setTimeout(() => vungKetQua.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 50)
      }
      if (duLieu.trang_thai === 'co_hanh_trinh') timDuPhong(khoa, yeuCau, duLieu)
    } catch (e) {
      setLoi(e.message === 'Failed to fetch' ? 'Không kết nối được hệ thống tìm đường (back-end). Kiểm tra cửa sổ chạy chay_web.bat còn mở không.' : e.message)
    } finally {
      setDangTim(false)
    }
  }

  // Mở trang bằng đường dẫn đã chia sẻ: điền lại đầu vào và tìm ngay (chỉ một lần, kể cả khi StrictMode chạy hai lần)
  const daDocUrl = useRef(false)
  useEffect(() => {
    if (daDocUrl.current) return
    daDocUrl.current = true
    const ts = docThamSoUrl()
    if (!ts) return
    const dv = { diemDi: ts.diemDi, diemDen: ts.diemDen, cheDoGio: 'chon', gioChon: ts.gio, loaiNgay: ts.loaiNgay }
    setDiemDi(dv.diemDi); setDiemDen(dv.diemDen); setCheDoGio('chon'); setGioChon(ts.gio)
    setNgay(ts.ngay)
    if (ts.phuongAn) setPhuongAn(ts.phuongAn)
    thucHienTim(dv)
    // chỉ chạy một lần khi mở trang bằng đường dẫn đã chia sẻ
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  function chayViDu() {
    const dv = { diemDi: VI_DU.diemDi, diemDen: VI_DU.diemDen, cheDoGio: 'chon', gioChon: VI_DU.gio, loaiNgay: VI_DU.loaiNgay }
    setDiemDi(dv.diemDi); setDiemDen(dv.diemDen); setCheDoGio('chon'); setGioChon(VI_DU.gio); setNgay(ngayGanNhatCuaLoai(VI_DU.loaiNgay))
    thucHienTim(dv)
  }

  function doiChieu() {
    setDiemDi(diemDen)
    setDiemDen(diemDi)
  }

  function chonPhuongAn(ma) {
    setPhuongAn(ma)
    // Chỉ nhớ ưu tiên F, A, B; các lộ trình cùng giờ đến khác tuyến (F1, B1…) chỉ có trong một lần tìm
    if (CAC_PHUONG_AN.some((p) => p.ma === ma)) ghiUuTien(ma)
  }

  // Ngoài giờ hoạt động: tìm lại đúng giờ có xe (cùng ngày, hoặc sáng hôm sau khi đã hết chuyến)
  function timLucKhac(gio, ngayMoi = ngay) {
    setCheDoGio('chon'); setGioChon(gio); setNgay(ngayMoi)
    thucHienTim({ ...dauVao, cheDoGio: 'chon', gioChon: gio, loaiNgay: loaiNgayCuaNgay(ngayMoi) })
  }

  // Dùng trạm gần nhất (khi điểm ngoài 500 m) làm điểm đi / điểm đến rồi tìm lại ngay
  function dungTramGan(loai, t) {
    const tram = { loai: 'tram', ma: t.ma, ten: `${t.ten_tram} (${t.ma_hien_thi})`, vi_do: t.vi_do, kinh_do: t.kinh_do }
    const dv = { ...dauVao, [loai === 'di' ? 'diemDi' : 'diemDen']: tram }
    if (loai === 'di') setDiemDi(tram)
    else setDiemDen(tram)
    thucHienTim(dv)
  }

  // Điểm bấm trên bản đồ: đặt ngay bằng tọa độ, rồi hỏi back-end tên địa điểm / trạm gần nhất để đổi tên cho dễ đọc
  function chonDiemTuBanDo(loai, diem) {
    const dat = loai === 'di' ? setDiemDi : setDiemDen
    dat(diem)
    layTenDiem(diem.vi_do, diem.kinh_do)
      .then((d) => {
        if (!d.ten) return
        dat((hienTai) => (hienTai && hienTai.vi_do === diem.vi_do && hienTai.kinh_do === diem.kinh_do ? { ...hienTai, ten: d.ten } : hienTai))
      })
      .catch(() => {})
  }

  // Từ trang Trạm: "Đi từ trạm này" / "Đến trạm này" rồi quay về Tìm đường
  function datTuTrangTram(loai, diem) {
    if (loai === 'di') setDiemDi(diem)
    else setDiemDen(diem)
    window.location.hash = ''
  }

  function viTriCuaToi() {
    if (!navigator.geolocation) {
      setLoi('Trình duyệt này không lấy được vị trí.')
      return
    }
    setDangDinhVi(true)
    navigator.geolocation.getCurrentPosition(
      (p) => {
        setDangDinhVi(false)
        const { latitude: viDo, longitude: kinhDo } = p.coords
        if (!trongVung(viDo, kinhDo)) {
          setLoi('Vị trí của bạn nằm ngoài vùng dữ liệu xe buýt TP.HCM.')
          return
        }
        setDiemDi({ loai: 'vi_tri', ten: 'Vị trí của tôi', vi_do: viDo, kinh_do: kinhDo })
      },
      (e) => {
        setDangDinhVi(false)
        setLoi(e.code === 1
          ? 'Bạn chưa cho phép trang lấy vị trí. Có thể bấm vào bản đồ để chọn điểm đi.'
          : 'Không lấy được vị trí lúc này. Có thể bấm vào bản đồ để chọn điểm đi.')
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 },
    )
  }

  async function saoChepDuongDan() {
    const dv = kq.dau_vao
    const url = taoUrl({ diemDi, diemDen, gio: dv.gio, ngay, loaiNgay: dv.loai_ngay, phuongAn })
    try {
      await navigator.clipboard.writeText(url)
      setDaSaoChep(true)
      setTimeout(() => setDaSaoChep(false), 2000)
    } catch {
      setLoi(`Không sao chép tự động được. Đường dẫn: ${url}`)
    }
  }

  const tenDi = diemDi?.ten ?? 'Điểm đi'
  const tenDen = diemDen?.ten ?? 'Điểm đến'

  return (
    <>
      {/* ---------- Trang Tìm đường (luôn giữ trong trang để bản đồ không phải tải lại) ---------- */}
      <div className={`h-dvh flex-col overflow-hidden md:flex-row ${trang === 'tim' ? 'flex' : 'hidden'}`}>
        <div className={`relative shrink-0 transition-[height] duration-300 md:order-2 md:h-full md:min-w-0 md:flex-1
                         ${banDoLon ? 'h-[62dvh]' : 'h-[34dvh]'}`}>
          <BanDo diemDi={diemDi} diemDen={diemDen} ketQua={kq} dangChon={dangChon}
                 onChonPhuongAn={chonPhuongAn} onChonDiem={chonDiemTuBanDo}
                 onViTriCuaToi={viTriCuaToi} dangDinhVi={dangDinhVi} dangHien={trang === 'tim'} />
        </div>

        <aside className="relative z-10 -mt-5 flex min-h-0 flex-1 flex-col overflow-y-auto rounded-t-[24px] bg-white
                          shadow-[0_-8px_24px_rgba(14,42,51,0.16)] md:order-1 md:mt-0 md:w-[432px] md:flex-none
                          md:rounded-none md:border-r md:border-vien md:shadow-[4px_0_24px_rgba(14,42,51,0.06)]">
          {/* Dải đầu khung: màu thân xe buýt, sọc vàng phía dưới */}
          <div className="dai-xe-buyt shrink-0">
            <button type="button" onClick={() => setBanDoLon((x) => !x)} aria-label={banDoLon ? 'Thu nhỏ bản đồ' : 'Phóng to bản đồ'}
                    className="flex w-full justify-center pb-1 pt-2.5 md:hidden">
              <span className="h-[5px] w-10 rounded-full bg-white/45" />
            </button>
            <header className="px-6 pt-2 md:pt-6"><Logo /></header>
            <MucChinh trang={trang} className="mt-3 px-4 md:mt-5" />
          </div>

          <div className="px-6 pt-[18px]">
            <KhungNhap diemDi={diemDi} diemDen={diemDen} setDiemDi={setDiemDi} setDiemDen={setDiemDen}
                       onDoiChieu={doiChieu} onViTriCuaToi={viTriCuaToi}
                       cheDoGio={cheDoGio} setCheDoGio={setCheDoGio} gioChon={gioChon} setGioChon={setGioChon}
                       ngay={ngay} setNgay={setNgay} dangTim={dangTim}
                       onTim={() => thucHienTim(dauVao)} onViDu={chayViDu} coKetQua={Boolean(kq)} />
          </div>

          {loi && (
            <p role="alert" className="mx-6 mt-3 break-words rounded-2xl border border-red-200 bg-red-50 px-4 py-3 text-[13px] text-red-800">{loi}</p>
          )}
          {ketQuaCu && !dangTim && (
            <p className="mx-6 mt-3 rounded-xl bg-xam-nhat p-3 text-[13px] text-phu">
              Bạn đã đổi điểm, giờ hoặc tùy chọn. Bấm Tìm đường để cập nhật kết quả.
            </p>
          )}

          <div className="px-6 pt-[22px]">
            <ChonUuTien dangChon={phuongAn} onChon={chonPhuongAn} />
          </div>

          <div ref={vungKetQua} className="scroll-mt-2 px-6 pt-5">
            {dangTim && <KhungChoKetQua />}
            {!dangTim && kq?.mo_rong && kq.trang_thai !== 'ngoai_gio_hoat_dong' && (
              <BaoMoRong moRong={kq.mo_rong} loaiNgay={kq.dau_vao.loai_ngay} onDungTram={dungTramGan} />
            )}
            {!dangTim && kq?.trang_thai === 'co_hanh_trinh' && (
              <DanhSachLoTrinh ketQua={kq} dangChon={dangChon} onChon={chonPhuongAn} theoGioThuc={cheDoGio === 'bay_gio'} />
            )}
          </div>

          {kq && !dangTim && (
            <div className="mt-[18px] border-t border-vien px-6 pb-8 pt-5">
              <ChiTiet ketQua={kq} dangChon={dangChon} tenDiemDi={tenDi} tenDiemDen={tenDen}
                       onSaoChep={saoChepDuongDan} daSaoChep={daSaoChep} ngay={ngay} onTimLai={timLucKhac} />
            </div>
          )}
          {!kq && <div className="pb-8" />}
        </aside>
      </div>

      {/* ---------- Các trang Tuyến, Trạm ---------- */}
      {trang !== 'tim' && (
        <div className="min-h-dvh bg-nen">
          <DauTrang trang={trang} />
          {trang === 'tuyen' && <TrangTuyen idTuyen={idTrang} ngay={ngay} />}
          {trang === 'tram' && (
            <TrangTram maTram={idTrang} cheDoGio={cheDoGio} gioChon={gioChon} ngay={ngay}
                       onDiTu={(d) => datTuTrangTram('di', d)} onDenDay={(d) => datTuTrangTram('den', d)} />
          )}
        </div>
      )}
    </>
  )
}