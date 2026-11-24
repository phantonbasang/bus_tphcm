import { useEffect, useState } from 'react'
import { CAC_PHUONG_AN, loChuyenXauNhat, kmVN, mauChu, phutDiBo, phutTuGio, tachDiBo, tienVN } from '../tien_ich.js'

// Hai phần:
// - ChonUuTien: ba lựa chọn riêng "Nhanh nhất / Ít chuyển tuyến / Ít đi bộ", luôn hiện, có lời giải thích (nhớ cho lần sau).
// - DanhSachLoTrinh: "Lộ trình đề xuất" kiểu Go!Bus: mỗi thẻ có chuỗi đi bộ › tuyến › tuyến, quãng đi bộ, quãng đi xe,
//   giá vé, tổng phút, xe đến lúc nào tại trạm nào. Bấm thẻ để xem chi tiết và vẽ đường trên bản đồ.

export function TheTuyen({ so, mau, nho = false }) {
  return (
    <span className={`inline-block whitespace-nowrap rounded-[5px] font-extrabold leading-tight ${nho ? 'px-1.5 py-0.5 text-[11px]' : 'px-2 py-0.5 text-xs'}`}
          style={{ background: mau, color: mauChu(mau), boxShadow: mauChu(mau) === '#0E2A33' ? 'inset 0 0 0 1px rgba(14,42,51,.25)' : undefined }}>
      {so}
    </span>
  )
}

const BIEU_TUONG = {
  F: <path d="M10 2.5a7.5 7.5 0 1 0 0 15 7.5 7.5 0 0 0 0-15zm0 3.5v4.2l2.8 1.8" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />,
  A: <path d="M3 7h11m0 0-3-3m3 3-3 3M17 13H6m0 0 3-3m-3 3 3 3" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />,
  B: <g fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"><circle cx="11" cy="3.5" r="1.6" fill="currentColor" stroke="none" /><path d="M10.5 6.5 8.5 11l2.5 2.5.7 4M8.5 11l-2 6.5M10.5 6.5l2.7 3.3 2.6.7" /></g>,
}

export function ChonUuTien({ dangChon, onChon }) {
  return (
    <section aria-label="Bạn muốn ưu tiên điều gì">
      <h2 className="mb-2 text-[13px] font-bold text-chu">Bạn muốn ưu tiên điều gì?</h2>
      <div role="radiogroup" aria-label="Ưu tiên" className="grid grid-cols-3 gap-2">
        {CAC_PHUONG_AN.map((p) => {
          const chon = p.ma === dangChon
          return (
            <button key={p.ma} type="button" role="radio" aria-checked={chon} onClick={() => onChon(p.ma)}
                    className={`relative flex flex-col items-center gap-1 rounded-2xl px-1.5 py-3 text-center transition
                                ${chon ? 'border-2 border-nhan bg-nhan-nhat text-nhan' : 'border border-vien bg-white text-phu hover:border-vien-dam hover:bg-nen'}`}>
              <span className="absolute left-2 top-2"><ChamChon chon={chon} /></span>
              <svg width="22" height="22" viewBox="0 0 20 20" aria-hidden="true">{BIEU_TUONG[p.ma]}</svg>
              <span className={`text-[13px] leading-tight ${chon ? 'font-extrabold text-chu' : 'font-semibold text-chu'}`}>{p.ten}</span>
              <span className="text-[11px] leading-tight">{p.mo_ta}</span>
            </button>
          )
        })}
      </div>
    </section>
  )
}

// Chặng xe ôm, xe máy (điểm không có trạm trong 500 m đi bộ; ngoài mô hình, thời gian ước lượng)
export function XeOmNho({ met }) {
  return (
    <span className="whitespace-nowrap rounded-md bg-canh-nen px-1.5 py-0.5 text-[11px] font-bold text-canh" title="Không có trạm trong 500 m: đi xe ôm, xe máy">
      xe ôm{met ? ` ${kmVN(met)}` : ''}
    </span>
  )
}

function DiBoNho() {
  return (
    <svg width="16" height="16" viewBox="0 0 14 14" aria-label="đi bộ" role="img" className="text-phu">
      <circle cx="8" cy="2.2" r="1.4" fill="currentColor" />
      <path d="M7.5 4.5 6 8l2 2 .5 3M6 8 4.5 13M7.5 4.5l2 2.5 2 .5" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

// đi bộ › 62-1 › 18 › đi bộ
function ChuoiChang({ pa, motDong = false }) {
  const phan = pa.cac_chang.filter((c) => c.loai === 'xe' || c.met >= 30)
  return (
    <span className={`flex items-center gap-1 ${motDong ? 'shrink-0 flex-nowrap' : 'flex-wrap'}`}>
      {phan.map((c, i) => (
        <span key={i} className="flex items-center gap-1">
          {i > 0 && <span className="text-xs text-[#94A6AD]">›</span>}
          {c.loai === 'xe' ? <TheTuyen so={c.so_tuyen} mau={c.mau} nho /> : c.loai === 'xe_om' ? <XeOmNho met={c.met} /> : <DiBoNho />}
        </span>
      ))}
    </span>
  )
}

// Chặng xe đầu tiên: lên xe lúc mấy giờ, ở trạm nào, chờ bao lâu
function xeDauTien(pa) {
  let moc = phutTuGio(pa.gio_di)
  for (const c of pa.cac_chang) {
    if (c.loai !== 'xe') { moc = phutTuGio(c.gio_ket_thuc); continue }
    return { so: c.so_tuyen, gio: c.gio_len, tram: c.cac_tram[0].ten, cho: phutTuGio(c.gio_len) - moc }
  }
  return null
}

// Quãng đi bộ tách ba phần: ra trạm, chuyển tuyến (nếu có), tới điểm đến. Dùng ở thẻ lộ trình và phần chi tiết.
export function DiBoTungDoan({ pa, className = '' }) {
  const p = tachDiBo(pa)
  const doan = (nhan, d) => (
    <span className="whitespace-nowrap">
      {nhan} <b className="text-chu">{d.met < 1 ? '0 m' : kmVN(d.met)}</b>
      {d.met >= 1 && <span className="text-phu"> (~{phutDiBo(d.giay, d.met)} phút)</span>}
    </span>
  )
  return (
    <span className={`flex flex-wrap gap-x-2 gap-y-0.5 text-xs text-phu ${className}`}>
      {doan('Ra trạm', p.raTram)}
      {p.chuyenTuyen.met >= 1 && <><span aria-hidden="true">·</span>{doan(p.chuyenTuyen.so > 1 ? `Chuyển tuyến (${p.chuyenTuyen.so} lần)` : 'Chuyển tuyến', p.chuyenTuyen)}</>}
      <span aria-hidden="true">·</span>{doan('Tới điểm đến', p.toiDich)}
    </span>
  )
}

// Các lộ trình của một nhóm: lộ trình thuật toán chọn và các lộ trình cùng giờ đến, cùng quãng đi bộ, cùng số chuyến nhưng
// khác tuyến ở một chặng (vd 18 › 103 và 24 › 103; back-end dựng từ tuyến chung của nghiên cứu). Xếp theo giờ xe đầu tiên chạy.
function cacLoTrinhCuaNhom(ketQua, n) {
  const ds = [n[0], ...(ketQua.bien_the?.[n[0]] ?? [])].filter((ma) => ketQua.phuong_an[ma])
  return ds.sort((a, b) => (xeDauTien(ketQua.phuong_an[a])?.gio ?? '').localeCompare(xeDauTien(ketQua.phuong_an[b])?.gio ?? ''))
}

// Chuỗi đi bộ › tuyến › tuyến, gộp các tuyến thay thế nhau ở cùng một chặng: 18/24 › 103
function ChuoiChangGop({ ketQua, ds }) {
  const cac = ds.map((ma) => ketQua.phuong_an[ma].cac_chang.filter((c) => c.loai === 'xe' || c.met >= 30))
  return (
    <span className="flex flex-wrap items-center gap-1">
      {cac[0].map((c, i) => {
        const cacTuyen = c.loai === 'xe'
          ? [...new Map(cac.map((x) => [x[i]?.so_tuyen, x[i]])).values()].filter(Boolean) : []
        return (
          <span key={i} className="flex items-center gap-1">
            {i > 0 && <span className="text-xs text-[#94A6AD]">›</span>}
            {c.loai === 'xe'
              ? cacTuyen.map((t, j) => (
                  <span key={t.so_tuyen} className="flex items-center gap-1">
                    {j > 0 && <span className="text-[11px] font-semibold text-phu">hoặc</span>}
                    <TheTuyen so={t.so_tuyen} mau={t.mau} nho />
                  </span>
                ))
              : c.loai === 'xe_om' ? <XeOmNho met={c.met} /> : <DiBoNho />}
          </span>
        )
      })}
    </span>
  )
}

// "Xe tới sau bao lâu": tính từ mốc = giờ đi đã chọn; nếu tìm theo "Bây giờ" thì mốc là đồng hồ máy, cập nhật mỗi 30 giây.
// Giờ xe lấy theo lịch GTFS, không phải vị trí xe thực.
function phutHienTai() {
  const d = new Date()
  return d.getHours() * 60 + d.getMinutes()
}

function toiSau(gioLen, moc) {
  const d = phutTuGio(gioLen) - moc
  if (d < 0) return 'đã chạy'
  return d === 0 ? 'tới ngay' : `tới sau ${d}′`
}

// Chấm chọn (kiểu nút radio): đặc khi đang chọn
export function ChamChon({ chon }) {
  return (
    <span aria-hidden="true" className={`flex h-4 w-4 shrink-0 items-center justify-center rounded-full border-2 ${chon ? 'border-nhan' : 'border-[#94A6AD]'}`}>
      {chon && <span className="h-2 w-2 rounded-full bg-nhan" />}
    </span>
  )
}

// Nhãn nhỏ dạng viên thuốc; mau: 'canh' (cam, cảnh báo) | 'tot' (xanh) | 'xam'
function Nhan({ mau = 'xam', children, title }) {
  const lop = mau === 'canh' ? 'bg-canh-nen text-canh' : mau === 'tot' ? 'bg-nhan-nhat text-nhan' : 'bg-xam-nhat text-phu'
  return <span title={title} className={`inline-flex items-center gap-1 whitespace-nowrap rounded-full px-2 py-0.5 text-[11px] font-bold ${lop}`}>{children}</span>
}

// Tần suất, gọn: có chặng thưa thì "72-1: 60′ đợi/chuyến" (cam), không thì "12–15′/chuyến" của chặng thưa nhất.
// cacChang: chỉ xét các chặng này (mặc định: mọi chặng của lộ trình)
export function NhanTanSuat({ pa, cacChang }) {
  const xe = (cacChang ?? pa.cac_chang).filter((c) => c.loai === 'xe')
  const thua = xe.filter((c) => c.thua_chuyen)
  if (thua.length) {
    const c = thua.reduce((a, b) => ((b.cho_neu_lo_phut ?? 999) > (a.cho_neu_lo_phut ?? 999) ? b : a))
    return (
      <Nhan mau="canh" title={`Tuyến ${c.so_tuyen} thưa chuyến: lỡ chuyến phải đợi chuyến sau. Giờ theo lịch, xe có thể lệch.`}>
        {c.so_tuyen}: {c.cho_neu_lo_phut != null ? `${c.cho_neu_lo_phut}′ đợi/chuyến` : 'chuyến cuối'}
      </Nhan>
    )
  }
  const co = xe.filter((c) => c.tan_suat)
  if (!co.length) return null
  const c = co.reduce((a, b) => (b.tan_suat.den > a.tan_suat.den ? b : a))
  const t = c.tan_suat.tu === c.tan_suat.den ? `${c.tan_suat.tu}′` : `${c.tan_suat.tu}–${c.tan_suat.den}′`
  return <Nhan title={`Tuyến ${c.so_tuyen}: khoảng ${t} có một chuyến (theo lịch)`}>{t}/chuyến</Nhan>
}

// Chênh giờ tới so với lộ trình đề xuất: "−4′" (sớm hơn), "cùng giờ", "+10′"
function chenhPhut(giay) {
  const p = Math.round(giay / 60)
  return p === 0 ? 'cùng giờ' : p < 0 ? `−${-p}′` : `+${p}′`
}

// Các chặng hiện trong chuỗi (bỏ đoạn đi bộ rất ngắn) và khóa để so: tuyến xe, xe ôm, đi bộ
const chang = (pa) => pa.cac_chang.filter((c) => c.loai === 'xe' || c.met >= 30)
const khoaChang = (c) => (c.loai === 'xe' ? `xe:${c.route_id}` : c.loai)

function ChipChang({ c }) {
  if (c.loai === 'xe') return <TheTuyen so={c.so_tuyen} mau={c.mau} nho />
  return c.loai === 'xe_om' ? <XeOmNho met={c.met} /> : <DiBoNho />
}

function ChuoiChip({ ds }) {
  return (
    <span className="inline-flex flex-wrap items-center gap-1">
      {ds.map((c, i) => (
        <span key={i} className="flex items-center gap-1">
          {i > 0 && <span className="text-xs text-[#94A6AD]">›</span>}
          <ChipChang c={c} />
        </span>
      ))}
    </span>
  )
}

// "Hoặc đi": mọi lộ trình của nhóm, thứ tự cố định theo giờ tới; lộ trình đang xem có chấm chọn, không dòng nào nhảy chỗ.
// Phần chung (đầu, cuối) ghi một lần ở trên; mỗi dòng chỉ hiện chặng khác nhau, giờ tới, chênh so với lộ trình đề xuất
// và tần suất của chính chặng khác nhau đó.
function HoacDi({ ketQua, cacMa, maDeXuat, dangXem, onChonMa }) {
  if (cacMa.length < 2) return null
  const ds = cacMa.map((ma) => chang(ketQua.phuong_an[ma]))
  const khoa = ds.map((x) => x.map(khoaChang))
  let dau = 0
  while (khoa.every((k) => dau < k.length && k[dau] === khoa[0][dau])) dau += 1
  let cuoi = 0
  while (khoa.every((k) => cuoi < k.length - dau && k[k.length - 1 - cuoi] === khoa[0][khoa[0].length - 1 - cuoi])) cuoi += 1
  const goc = ketQua.phuong_an[maDeXuat]
  const chungDau = ds[0].slice(0, dau)
  const chungCuoi = cuoi ? ds[0].slice(ds[0].length - cuoi) : []
  return (
    <span className="block pt-1" onClick={(e) => e.stopPropagation()}>
      <span className="mb-1 block text-[11px] font-semibold text-phu">Chọn lộ trình</span>
      {(chungDau.length > 0 || chungCuoi.length > 0) && (
        <span className="mb-1.5 flex flex-wrap items-center gap-1 text-[11px] text-phu">
          Đi chung:
          {chungDau.length > 0 && <ChuoiChip ds={chungDau} />}
          <span className="rounded border border-dashed border-[#94A6AD] px-1.5 font-bold">chọn bên dưới</span>
          {chungCuoi.length > 0 && <><span className="text-[#94A6AD]">›</span><ChuoiChip ds={chungCuoi} /></>}
        </span>
      )}
      <span role="radiogroup" aria-label="Chọn lộ trình" className="flex flex-col gap-1">
        {cacMa.map((ma, k) => {
          const p = ketQua.phuong_an[ma]
          const rieng = ds[k].slice(dau, ds[k].length - cuoi)
          const dang = ma === dangXem
          const d = p.giay - goc.giay
          return (
            <button key={ma} type="button" role="radio" aria-checked={dang} onClick={() => onChonMa(ma)}
                    className={`flex flex-wrap items-center gap-x-2 gap-y-1 rounded-lg px-2 py-1.5 text-left text-xs
                                ${dang ? 'bg-nhan-nhat ring-2 ring-nhan' : 'bg-white ring-1 ring-vien hover:ring-mo'}`}>
              <ChamChon chon={dang} />
              <span className="flex flex-1 basis-20 flex-wrap items-center gap-x-1.5 gap-y-1">
                {rieng.length ? <ChuoiChip ds={rieng} /> : <span className="text-phu">cùng tuyến, chuyến khác</span>}
                {ma === maDeXuat && <span className="text-[11px] text-phu">· đề xuất</span>}
              </span>
              <span className="so-deu shrink-0 whitespace-nowrap text-chu">
                {p.gio_den}{ma !== maDeXuat && <b className={`ml-1 ${d < -30 ? 'text-nhan' : 'text-phu'}`}>{chenhPhut(d)}</b>}
              </span>
              <span className="shrink-0"><NhanTanSuat pa={p} cacChang={rieng.length ? rieng : null} /></span>
            </button>
          )
        })}
      </span>
    </span>
  )
}

const BieuTuong = ({ d }) => (
  <svg width="13" height="13" viewBox="0 0 14 14" aria-hidden="true" className="shrink-0"><path d={d} fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" /></svg>
)
const BT_DI_BO = 'M7.5 4.5 6 8l2 2 .5 3M6 8 4.5 13M7.5 4.5l2 2.5 2 .5M8 1.2v.1'
const BT_DOI = 'M2 5h9m0 0L9 3m2 2L9 7M12 9H3m0 0 2-2m-2 2 2 2'
const BT_DONG_HO = 'M7 1.5a5.5 5.5 0 1 0 0 11 5.5 5.5 0 0 0 0-11zM7 4v3l2 1.5'
const BT_LO = 'M7 1.5 1 12.5h12L7 1.5zM7 5.5v3M7 10.5v.1'

export function DanhSachLoTrinh({ ketQua, dangChon, onChon, theoGioThuc = false }) {
  const [bayGio, setBayGio] = useState(phutHienTai)
  useEffect(() => {
    if (!theoGioThuc) return undefined
    const id = setInterval(() => setBayGio(phutHienTai()), 30000)
    return () => clearInterval(id)
  }, [theoGioThuc])
  const nhom = [...ketQua.nhom_trung].sort((a, b) => ketQua.phuong_an[a[0]].giay - ketQua.phuong_an[b[0]].giay)
  return (
    <section aria-label="Lộ trình đề xuất">
      <h2 className="mb-2 flex items-center justify-between text-[13px] font-bold text-chu">
        Lộ trình đề xuất <span className="text-xs font-normal text-mo">{nhom.length} lộ trình</span>
      </h2>
      <ul className="space-y-2">
        {nhom.map((n) => {
          const ds = cacLoTrinhCuaNhom(ketQua, n)
          const luaChon = (ketQua.lua_chon_khac?.[n[0]] ?? []).filter((ma) => ketQua.phuong_an[ma])
          const cuaNhom = [...new Set([n[0], ...ds, ...luaChon])]
          // lộ trình đang xem: mặc định là lộ trình thuật toán chọn; bấm một dòng "Hoặc đi" thì xem lộ trình đó
          const dangXem = cuaNhom.includes(dangChon) ? dangChon : n[0]
          const pa = ketQua.phuong_an[dangXem]
          const laThayThe = luaChon.includes(dangXem)
          const chon = n.includes(dangChon) || cuaNhom.includes(dangChon)
          const xe = xeDauTien(pa)
          const moc = theoGioThuc ? Math.max(bayGio, phutTuGio(pa.gio_di)) : phutTuGio(pa.gio_di)
          const xau = loChuyenXauNhat(pa)
          const thuTu = [...cuaNhom].sort((a, b) => ketQua.phuong_an[a].giay - ketQua.phuong_an[b].giay || (a === n[0] ? -1 : b === n[0] ? 1 : 0))
          const chonNhom = () => { if (!chon) onChon(n[0]) }
          return (
            <li key={n.join()}>
              <div role="button" tabIndex={0} onClick={chonNhom} aria-pressed={chon}
                   onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); chonNhom() } }}
                   className={`w-full cursor-pointer rounded-[18px] p-3.5 text-left transition
                               ${chon ? 'border-2 border-nhan bg-white shadow-[0_8px_22px_rgba(0,117,80,0.16)]' : 'border border-vien bg-white hover:border-vien-dam hover:shadow-[0_4px_14px_rgba(14,42,51,0.06)]'}`}>
                <span className="flex items-start gap-3">
                  <span className="min-w-0 flex-1 space-y-2">
                    {ds.length > 1 && !laThayThe && dangXem === n[0] ? <ChuoiChangGop ketQua={ketQua} ds={ds} /> : <ChuoiChang pa={pa} />}
                    <span className="flex flex-wrap items-center gap-1.5">
                      {!laThayThe && n.map((m) => (
                        <Nhan key={m} mau="tot">{CAC_PHUONG_AN.find((p) => p.ma === m)?.ten ?? m}</Nhan>
                      ))}
                      {laThayThe && <Nhan>Lộ trình khác</Nhan>}
                      <NhanTanSuat pa={pa} />
                    </span>
                    <span className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-phu">
                      <span className="flex items-center gap-1"><BieuTuong d={BT_DI_BO} />{kmVN(pa.di_bo_m)}</span>
                      <span className="flex items-center gap-1"><BieuTuong d={BT_DOI} />{pa.so_chuyen <= 1 ? 'Đi thẳng' : `${pa.so_chuyen - 1} lần đổi`}</span>
                      {xe && (
                        <span className="flex items-center gap-1" title={`Xe tuyến ${xe.so} tới trạm ${xe.tram} lúc ${xe.gio} (theo lịch)`}>
                          <BieuTuong d={BT_DONG_HO} />Xe {xe.so} {toiSau(xe.gio, moc)}
                        </span>
                      )}
                      {xau !== undefined && (
                        <span className={`flex items-center gap-1 ${xau == null || xau >= 30 ? 'font-semibold text-canh' : ''}`}
                              title="Nếu lỡ một chuyến (theo lịch) thì tới muộn thêm bao lâu">
                          <BieuTuong d={BT_LO} />lỡ xe {xau == null ? 'hết chuyến' : `+${xau}′`}
                        </span>
                      )}
                    </span>
                    {chon && <HoacDi ketQua={ketQua} cacMa={thuTu} maDeXuat={n[0]} dangXem={dangXem} onChonMa={onChon} />}
                  </span>
                  <span className="flex shrink-0 flex-col items-end gap-1.5">
                    <span className="so-deu rounded-md border border-dashed border-[#E9B200] bg-vang-nhat px-2 py-0.5 text-xs font-bold text-vang-dam" title="Giá vé">{tienVN(pa.gia_ve)}</span>
                    <span className="text-right leading-none">
                      <span className={`so-deu block text-[30px] font-extrabold tracking-[-0.02em] ${chon ? 'text-nhan' : 'text-chu'}`}>{Math.round(pa.phut)}</span>
                      <span className="so-deu text-xs text-phu">phút · {pa.gio_den}</span>
                    </span>
                  </span>
                </span>
              </div>
            </li>
          )
        })}
      </ul>
      <p className="mt-2 text-[11px] text-mo">Giờ theo lịch chạy, xe thực tế có thể lệch vài phút.</p>
    </section>
  )
}

export function KhungChoKetQua() {
  return (
    <div className="space-y-2" aria-busy="true" aria-label="Đang tìm lộ trình">
      {[0, 1].map((i) => <div key={i} className="h-28 animate-pulse rounded-[18px] bg-xam-nhat" />)}
    </div>
  )
}