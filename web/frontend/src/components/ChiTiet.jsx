import { useState } from 'react'
import { DiBoTungDoan, TheTuyen } from './ThanhPhuongAn.jsx'
import XeLan from './XeLan.jsx'
import { TEN_LOAI_NGAY, chenhChu, chuyenTuyenChu, congPhut, tenPhuongAn, kmVN, mauNet, phutTuGio, soVN, tienVN } from '../tien_ich.js'

// Chi tiết hành trình của phương án đang chọn, dạng dòng thời gian:
// giờ bên trái, đường ray ở giữa (chấm đi bộ / vạch màu tuyến), tên trạm và hướng dẫn bên phải.

const BAO_TRANG_THAI = {
  khong_co_tram_gan: {
    tieu_de: 'Không có trạm xe buýt trong 500 m đi bộ',
    chu: 'Từ các trạm gần nhất cũng không có chuyến xe buýt phù hợp vào giờ này. Nên đi xe ôm, xe ôm công nghệ hoặc taxi; hoặc bấm một trạm gần nhất ở khung phía trên và thử giờ khác.',
  },
  khong_co_hanh_trinh: {
    tieu_de: 'Không tìm được hành trình',
    chu: 'Không có chuyến xe buýt phù hợp vào giờ và loại ngày này. Thử giờ khác (xe buýt thường chạy khoảng 05:00–21:00) hoặc loại ngày khác.',
  },
}

const COT_GIO = 'w-11 shrink-0 text-[13px] font-bold tabular-nums'
const COT_RAY = 'flex w-4 shrink-0 justify-center'

function BieuTuongDiBo() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true" className="shrink-0">
      <circle cx="8" cy="2.2" r="1.4" fill="currentColor" />
      <path d="M7.5 4.5 6 8l2 2 .5 3M6 8 4.5 13M7.5 4.5l2 2.5 2 .5" fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

function Cham({ mau }) {
  return <span className="box-border h-3 w-3 rounded-full border-[3px] bg-white" style={{ borderColor: mau }} />
}

function DongTram({ gio, mau, ten, ma, maTram, dam = false, hoTro = false }) {
  const chu = <>{ten} {ma && <span className="text-xs font-normal text-phu">{ma}</span>}{hoTro && <XeLan className="ml-1.5" />}</>
  return (
    <li className="flex items-start gap-3">
      <span className={`${COT_GIO} pt-0.5`}>{gio}</span>
      <span className={`${COT_RAY} pt-[5px]`}><Cham mau={mau} /></span>
      {maTram
        ? <a href={`#tram/${maTram}`} title="Xem trạm: tuyến đi qua, chuyến kế tiếp"
             className={`min-w-0 text-sm text-chu no-underline hover:underline ${dam ? 'font-bold' : 'font-semibold'}`}>{chu}</a>
        : <span className={`min-w-0 text-sm ${dam ? 'font-bold' : 'font-semibold'}`}>{chu}</span>}
    </li>
  )
}

function BieuTuongDongHo() {
  return (
    <svg width="12" height="12" viewBox="0 0 14 14" aria-hidden="true" className="shrink-0"><circle cx="7" cy="7" r="5.5" fill="none" stroke="currentColor" strokeWidth="1.5" /><path d="M7 4v3l2 1.5" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" /></svg>
  )
}

function ChangXe({ ch, cho, gioDen }) {
  const [moDs, setMoDs] = useState(false)
  const net = mauNet(ch.mau)
  const tramGiua = ch.cac_tram.slice(1, -1)
  const len = ch.cac_tram[0]
  const xuong = ch.cac_tram[ch.cac_tram.length - 1]
  return (
    <>
      <DongTram gio={ch.gio_len} mau={net} ten={len.ten} ma={len.ma_hien_thi} maTram={len.ma} hoTro={len.ho_tro_khuyet_tat} />
      <li className="flex items-stretch gap-3">
        <span className={COT_GIO} />
        <span className={COT_RAY}><span className="w-1.5 rounded-full" style={{ background: net }} /></span>
        <span className="flex min-w-0 flex-col gap-1 pb-3 pt-2">
          <span className="flex flex-wrap items-center gap-2">
            <a href={`#tuyen/${ch.route_id}`} title={`Xem tuyến ${ch.so_tuyen}`} className="no-underline"><TheTuyen so={ch.so_tuyen} mau={ch.mau} /></a>
            {ch.xe_ho_tro_khuyet_tat && <XeLan loai="tuyen" />}
            {ch.huong && <span className="text-[13px] font-semibold">Hướng {ch.huong}</span>}
          </span>
          {ch.ten_tuyen && <span className="text-xs text-phu">{ch.ten_tuyen}</span>}
          {cho > 0 && (
            <span className="self-start rounded-md bg-canh-nen px-2 py-0.5 text-xs text-canh">Chờ xe khoảng {cho} phút</span>
          )}
          {(ch.tan_suat || ch.chuyen_sau) && (
            <span className="flex items-center gap-1 text-xs text-phu">
              <BieuTuongDongHo />
              {ch.tan_suat && (ch.tan_suat.tu === ch.tan_suat.den ? `Mỗi ${ch.tan_suat.tu} phút` : `Mỗi ${ch.tan_suat.tu}–${ch.tan_suat.den} phút`)}
              {ch.tan_suat && ch.chuyen_sau && ' · '}
              {ch.chuyen_sau && `chuyến sau ${ch.chuyen_sau}`}
            </span>
          )}
          {(ch.thua_chuyen || 'cham_them_neu_lo_giay' in ch) && (
            <span className="flex flex-wrap gap-1.5">
              {ch.thua_chuyen && (
                <span className="rounded-full bg-canh-nen px-2 py-0.5 text-[11px] font-bold text-canh" title="Tuyến thưa chuyến: lỡ chuyến phải đợi chuyến sau">
                  {ch.cho_neu_lo_phut != null ? `${ch.cho_neu_lo_phut}′ đợi/chuyến` : 'chuyến cuối trong ngày'}
                </span>
              )}
              {'cham_them_neu_lo_giay' in ch && (
                <span className="rounded-full bg-xam-nhat px-2 py-0.5 text-[11px] font-bold text-phu" title="Nếu lỡ chuyến này thì tới điểm đến lúc">
                  lỡ → {ch.cham_them_neu_lo_giay == null ? 'hết chuyến' : congPhut(gioDen, Math.round(ch.cham_them_neu_lo_giay / 60))}
                </span>
              )}
            </span>
          )}
          {ch.gia_ve > 0 && <span className="text-xs text-phu">Giá vé tuyến này: <b className="text-chu">{tienVN(ch.gia_ve)}</b></span>}
          <button type="button" aria-expanded={moDs} onClick={() => setMoDs((x) => !x)} disabled={tramGiua.length === 0}
                  className="self-start p-0 text-xs font-semibold text-nhan hover:underline disabled:no-underline disabled:text-phu">
            Đi qua {ch.so_tram_di_qua} trạm{ch.km != null && ` · ${soVN(ch.km)} km`}{tramGiua.length > 0 && (moDs ? ' ▴' : ' ▾')}
          </button>
          {moDs && (
            <ol className="mt-1 space-y-1 border-l border-vien pl-3">
              {tramGiua.map((t) => (
                <li key={t.ma} className="text-xs text-phu">{t.ten} <span className="text-mo">{t.ma_hien_thi}</span>{t.ho_tro_khuyet_tat && <XeLan className="ml-1" />}</li>
              ))}
            </ol>
          )}
        </span>
      </li>
      <DongTram gio={ch.gio_xuong} mau={net} ten={xuong.ten} ma={xuong.ma_hien_thi} maTram={xuong.ma} hoTro={xuong.ho_tro_khuyet_tat} />
    </>
  )
}

// Tên các phương án của nhóm có mã đầu là ma, vd "Nhanh nhất, Ít chuyển tuyến"
function nhomTen(ketQua, ma) {
  return (ketQua.nhom_trung.find((n) => n[0] === ma) ?? [ma]).map(tenPhuongAn).join(', ')
}

export default function ChiTiet({ ketQua, dangChon, tenDiemDi, tenDiemDen, onSaoChep, daSaoChep }) {
  if (ketQua.trang_thai !== 'co_hanh_trinh') {
    const bao = BAO_TRANG_THAI[ketQua.trang_thai] ?? { tieu_de: 'Không có kết quả', chu: ketQua.trang_thai }
    return (
      <div role="status" className="rounded-xl border border-[#F6D9A8] bg-canh-nen p-4 text-canh">
        <p className="text-sm font-bold">{bao.tieu_de}</p>
        <p className="mt-1 text-[13px] leading-relaxed">{bao.chu}</p>
      </div>
    )
  }

  const pa = ketQua.phuong_an[dangChon]
  let moc = phutTuGio(pa.gio_di)               // mốc để tính thời gian chờ xe ở mỗi chặng
  const dong = []
  pa.cac_chang.forEach((ch, i) => {
    if (ch.loai === 'xe_om') {
      moc = phutTuGio(ch.gio_ket_thuc)
      const raTram = ch.tu?.loai === 'diem_di'
      dong.push(
        <li key={i} className="flex min-h-11 items-stretch gap-3">
          <span className={COT_GIO} />
          <span className={COT_RAY}><span className="border-l-[3px] border-dashed border-[#E08A00]" /></span>
          <span className="flex flex-col justify-center gap-1 py-2.5 text-[13px] text-phu">
            <span className="min-w-0">
              <b className="text-chu">{raTram ? `Xe ôm ra trạm ${ch.den.ten}` : 'Xe ôm tới điểm đến'}</b>
              {' '}· {kmVN(ch.met)} · ~{Math.round(ch.giay / 60)}′
            </span>
            <span className="self-start rounded-full bg-canh-nen px-2 py-0.5 text-[11px] font-bold text-canh"
                  title="Không có trạm trong 500 m đi bộ. Thời gian ước lượng: 20 km/giờ, cộng 5 phút gọi xe">
              xa trạm · ước lượng
            </span>
          </span>
        </li>,
      )
      return
    }
    if (ch.loai === 'di_bo') {
      moc = phutTuGio(ch.gio_ket_thuc)
      if (ch.met < 1) {                          // điểm chọn trùng trạm: không đi bộ, chỉ nối đường ray cho liền
        dong.push(
          <li key={i} aria-hidden="true" className="flex h-3 gap-3">
            <span className={COT_GIO} />
            <span className={COT_RAY}><span className="border-l-[3px] border-dotted border-[#94A6AD]" /></span>
          </li>,
        )
        return
      }
      dong.push(
        <li key={i} className="flex min-h-11 items-stretch gap-3">
          <span className={COT_GIO} />
          <span className={COT_RAY}><span className="border-l-[3px] border-dotted border-[#94A6AD]" /></span>
          <span className="flex flex-col justify-center gap-1 py-2.5 text-[13px] text-phu">
            <span className="flex items-start gap-1.5">
              <BieuTuongDiBo />
              <span className="min-w-0">
                {ch.tu?.loai === 'diem_di' ? 'Đi bộ ra trạm' : ch.den?.loai === 'diem_den' ? 'Đi bộ tới điểm đến' : 'Đi bộ chuyển tuyến'}{' '}
                <b className="text-chu">{kmVN(ch.met)}</b> · khoảng {Math.max(1, Math.ceil(ch.giay / 60))} phút
              </span>
            </span>
            {ch.doan_dai && (
              <span className="self-start rounded-md bg-canh-nen px-2 py-0.5 text-xs text-canh">
                Đoạn xa trạm: có thể đi xe ôm, xe máy hoặc nhờ đưa ra trạm
              </span>
            )}
          </span>
        </li>,
      )
      return
    }
    const cho = phutTuGio(ch.gio_len) - moc
    moc = phutTuGio(ch.gio_xuong)
    dong.push(<ChangXe key={`${dangChon}-${i}`} ch={ch} cho={cho} gioDen={pa.gio_den} />)
  })

  const dv = ketQua.dau_vao
  return (
    <section aria-label="Chi tiết hành trình">
      <p className="mb-1 text-base font-extrabold tracking-[-0.01em] text-chu">Chi tiết lộ trình</p>
      <div className="flex items-baseline justify-between gap-3">
        <h2 className="text-xl font-extrabold tracking-tight">
          {pa.gio_di} → {pa.gio_den} <span className="text-base font-bold text-phu">· {Math.round(pa.phut)} phút</span>
        </h2>
        <span className="shrink-0 rounded-full bg-nhan-nhat px-2.5 py-0.5 text-[13px] font-semibold text-nhan">
          {tienVN(pa.gia_ve)}
        </span>
      </div>
      <p className="mb-3.5 mt-1 text-[13px] leading-relaxed text-phu">
        Đi bộ tổng {kmVN(pa.di_bo_m)}{pa.km_xe != null && ` · đi xe buýt ${soVN(pa.km_xe)} km`}{pa.km_xe_om != null && ` · xe ôm, xe máy ~${soVN(pa.km_xe_om)} km`} · {chuyenTuyenChu(pa.so_chuyen)}
      </p>
      <DiBoTungDoan pa={pa} className="-mt-2.5 mb-3.5" />
      {pa.la_lua_chon_cua && (
        <p className="mb-3.5 text-xs text-phu"
           title="Lộ trình web gợi ý thêm, ngoài ba phương án F, A, B của thuật toán">
          Lộ trình khác của <b className="text-chu">{nhomTen(ketQua, pa.la_lua_chon_cua)}</b> · {chenhChu(pa.cham_hon_giay)} so với lộ trình đề xuất
        </p>
      )}
      {(pa.gio_di >= '20:30' || pa.gio_di < '05:00') && (
        <p className="mb-3.5 rounded-lg bg-canh-nen px-3 py-2 text-xs leading-relaxed text-canh">
          Gần hết giờ hoạt động: nhiều tuyến chỉ chạy tới khoảng 21:00–22:00 và thưa chuyến. Nên kiểm tra giờ chuyến cuối ở trang Tuyến.
        </p>
      )}

      <ol className="flex flex-col">
        <DongTram gio={pa.gio_di} mau="#007550" ten={tenDiemDi} dam />
        {dong}
        <li className="mt-3.5 flex items-start gap-3">
          <span className={`${COT_GIO} pt-0.5`}>{pa.gio_den}</span>
          <span className={COT_RAY}>
            <svg width="14" height="18" viewBox="0 0 14 18" aria-hidden="true"><path d="M7 17s6-6.2 6-10A6 6 0 0 0 1 7c0 3.8 6 10 6 10z" fill="#D6461A" /><circle cx="7" cy="7" r="2.2" fill="#FFFFFF" /></svg>
          </span>
          <span className="min-w-0 text-sm font-bold">{tenDiemDen}</span>
        </li>
      </ol>

      <div className="mt-5 flex flex-wrap gap-2">
        <button type="button" onClick={onSaoChep} aria-live="polite"
                className="h-10 rounded-[10px] border border-vien-dam bg-white px-3.5 text-[13px] font-semibold hover:bg-xam-nhat">
          {daSaoChep ? 'Đã sao chép' : 'Sao chép đường dẫn'}
        </button>
      </div>
      <p className="mt-3.5 text-[11px] leading-relaxed text-mo">
        Giờ theo lịch chạy {TEN_LOAI_NGAY[dv.loai_ngay].toLowerCase()}, không phải vị trí xe thời gian thực:
        xe có thể đến sớm hoặc trễ vài phút. Giá vé theo bảng giá trong dữ liệu GTFS.
      </p>
    </section>
  )
}