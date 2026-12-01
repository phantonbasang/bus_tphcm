import { TEN_LOAI_NGAY, kmVN, loaiNgayCuaNgay, themNgay, thuCuaNgay } from '../tien_ich.js'

// Giờ hoạt động của trạm (chuyến đầu, chuyến cuối lên được xe theo lịch của loại ngày), do back-end tính trong
// dich_vu_dinh_tuyen.py. Đây là thông tin hiển thị của web, không thuộc mô hình đã kiểm định.
// - Có lộ trình: nói rõ trạm gần hơn nào đã hết chuyến / chưa có chuyến và vì sao lộ trình đi từ trạm khác (GhiChuGioTram).
// - Không có xe giờ này (đêm khuya, rạng sáng): không đề xuất lộ trình, báo giờ chạy và nút tìm lại đúng giờ có xe (BaoNgoaiGio).

export const NHAN_TINH_TRANG = {
  het_chuyen: 'hết chuyến',
  chua_chay: 'chưa có chuyến',
  khong_co_chuyen: 'không chạy ngày này',
  dang_chay: 'đang có chuyến',
}

// "có chuyến từ 05:28 đến 22:33"
export function khoangGio(t) {
  if (!t?.gio_dau) return 'không có chuyến'
  return `có chuyến từ ${t.gio_dau} đến ${t.gio_cuoi}`
}

// Vì sao trạm không dùng được lúc này
export function lyDoTram(t, loaiNgay) {
  if (t.tinh_trang === 'het_chuyen') return `chỉ có chuyến đến ${t.gio_cuoi}, giờ này đã hết chuyến`
  if (t.tinh_trang === 'chua_chay') return `chỉ có chuyến từ ${t.gio_dau}, giờ này chưa có chuyến`
  if (t.tinh_trang === 'khong_co_chuyen') return `không có chuyến vào ${TEN_LOAI_NGAY[loaiNgay]?.toLowerCase() ?? 'ngày này'}`
  return 'không có tuyến đi tới điểm đến vào giờ này'
}

// Giờ dạng HH:MM dùng được cho ô chọn giờ (bỏ giờ "hôm sau")
const gioChonDuoc = (g) => (g && /^\d{2}:\d{2}$/.test(g) && g < '24:00' ? g : null)

function NutTim({ children, onClick }) {
  return (
    <button type="button" onClick={onClick}
            className="mt-3 inline-flex min-h-10 items-center rounded-xl border border-vien-dam bg-white px-3.5 text-[13px] font-semibold text-chu hover:bg-nhan-nhat">
      {children}
    </button>
  )
}

function DanhSachTram({ ds, loaiNgay, tieuDe }) {
  if (!ds?.length) return null
  return (
    <div className="mt-2.5">
      <p className="font-semibold">{tieuDe}</p>
      <ul className="mt-1 space-y-1">
        {ds.map((t) => (
          <li key={t.ma} className="flex items-baseline justify-between gap-3">
            <span className="min-w-0">
              {t.ten} <span className="text-xs opacity-80">{t.ma_hien_thi}</span>
              <span className="text-xs opacity-80"> · {kmVN(t.met)}</span>
            </span>
            <span className="shrink-0 text-right text-xs tabular-nums">
              {t.gio_dau ? `${t.gio_dau}–${t.gio_cuoi}` : '—'}
              {t.tinh_trang && t.tinh_trang !== 'dang_chay' && (
                <span className="ml-1 rounded-full bg-white/70 px-1.5 py-px font-bold">{NHAN_TINH_TRANG[t.tinh_trang]}</span>
              )}
            </span>
          </li>
        ))}
      </ul>
      {loaiNgay && <p className="mt-1 text-[11px] opacity-80">Giờ theo lịch {TEN_LOAI_NGAY[loaiNgay].toLowerCase()}: chuyến đầu và chuyến cuối lên được xe ở trạm.</p>}
    </div>
  )
}

// Không có lộ trình đề xuất: ngoài giờ hoạt động, hoặc còn xe ở điểm đi nhưng không còn chuyến nối tới điểm đến
export function BaoNgoaiGio({ ketQua, ngay, onTimLai }) {
  const dv = ketQua.dau_vao
  const gh = ketQua.gio_hoat_dong
  const lo = ketQua.lo_trinh_som_nhat
  const gtd = ketQua.gio_toi_den
  const tenNgay = TEN_LOAI_NGAY[dv.loai_ngay].toLowerCase()
  const ngayMai = ngay ? themNgay(ngay, 1) : null
  const loaiMai = ngayMai ? loaiNgayCuaNgay(ngayMai) : null
  const gioMai = gioChonDuoc(gh?.chuyen_dau_theo_loai?.[loaiMai])
  const nutMai = gioMai && onTimLai && (
    <NutTim onClick={() => onTimLai(gioMai, ngayMai)}>
      Tìm sáng hôm sau ({thuCuaNgay(ngayMai)}) lúc {gioMai}
    </NutTim>
  )

  if (ketQua.trang_thai === 'ngoai_gio_hoat_dong') {
    // "chưa có chuyến" (còn xe trong ngày, chờ tới chuyến đầu) hay "đã hết chuyến" (chỉ còn xe sáng hôm sau)
    const conChuyenSau = lo ? !lo.hom_sau : (gh?.tram_di ?? []).some((t) => t.tinh_trang === 'chua_chay')
    const gioSom = gioChonDuoc(lo?.gio_di ?? gh?.chuyen_som_nhat)
    const xa = gh?.xa_tram
    return (
      <div role="status" className="rounded-xl border border-[#F6D9A8] bg-canh-nen p-4 text-[13px] leading-relaxed text-canh">
        <p className="text-sm font-bold">{conChuyenSau ? `Lúc ${dv.gio} chưa có chuyến xe buýt` : `Lúc ${dv.gio} đã hết chuyến xe buýt`}</p>
        {conChuyenSau && lo && (
          <p className="mt-1">
            Giờ này không có xe đi tới điểm đến, nên web không đề xuất lộ trình (đi lúc này phải chờ ở trạm tới sáng).
            Chuyến sớm nhất đi được là tuyến <b>{lo.so_tuyen}</b> lúc <b>{lo.gio_len}</b> ở trạm <b>{lo.tram}</b>
            {lo.ma_hien_thi && ` (${lo.ma_hien_thi})`}; trạm này có chuyến từ {lo.gio_dau_tram} đến {lo.gio_cuoi_tram}.
          </p>
        )}
        {conChuyenSau && !lo && gh?.som_nhat && (
          <p className="mt-1">
            Các trạm {xa ? 'gần nhất' : 'quanh điểm đi'} giờ này chưa có chuyến nào, nên web không đề xuất lộ trình.
            Sớm nhất có xe lúc <b>{gh.som_nhat.gio_dau}</b> ở trạm <b>{gh.som_nhat.ten}</b> ({gh.som_nhat.ma_hien_thi}).
          </p>
        )}
        {!conChuyenSau && lo && (
          <p className="mt-1">
            Giờ này không còn chuyến nào đi tới điểm đến trong ngày ({tenNgay}), nên web không đề xuất lộ trình (đi lúc này phải
            chờ ở trạm qua đêm). Chuyến sớm nhất đi được là tuyến <b>{lo.so_tuyen}</b> lúc <b>{lo.gio_len}</b> ở trạm <b>{lo.tram}</b>
            {lo.ma_hien_thi && ` (${lo.ma_hien_thi})`}; theo lịch {tenNgay}, trạm này có chuyến từ {lo.gio_dau_tram} đến {lo.gio_cuoi_tram}.
          </p>
        )}
        {!conChuyenSau && !lo && !gh?.muon_nhat && (
          <p className="mt-1">
            Các trạm {xa ? 'gần nhất' : 'quanh điểm đi'} không có chuyến nào vào {tenNgay}. Web không đề xuất lộ trình cho ngày này.
          </p>
        )}
        {!conChuyenSau && !lo && gh?.muon_nhat && (
          <p className="mt-1">
            Các trạm {xa ? 'gần nhất' : 'quanh điểm đi'} đã hết chuyến trong ngày ({tenNgay})
            {gh?.muon_nhat && <>: chuyến cuối lúc <b>{gh.muon_nhat.gio_cuoi}</b> ở trạm <b>{gh.muon_nhat.ten}</b> ({gh.muon_nhat.ma_hien_thi})</>}.
            Web không đề xuất lộ trình cho giờ này.
          </p>
        )}
        <DanhSachTram ds={gh?.tram_di?.slice(0, 4)} loaiNgay={dv.loai_ngay}
                      tieuDe={xa ? 'Trạm gần điểm đi nhất (ngoài 500 m đi bộ):' : 'Giờ hoạt động các trạm gần điểm đi:'} />
        <div className="flex flex-wrap gap-2">
          {conChuyenSau && gioSom && onTimLai && <NutTim onClick={() => onTimLai(gioSom)}>Tìm lộ trình lúc {gioSom}</NutTim>}
          {!conChuyenSau && nutMai}
        </div>
      </div>
    )
  }

  // khong_co_hanh_trinh: xe vẫn chạy ở điểm đi nhưng không có chuyến nối tới điểm đến
  const muonDi = gh?.muon_nhat
  const muonDen = gtd?.muon_nhat
  return (
    <div role="status" className="rounded-xl border border-[#F6D9A8] bg-canh-nen p-4 text-[13px] leading-relaxed text-canh">
      <p className="text-sm font-bold">Không tìm được hành trình lúc {dv.gio}</p>
      {muonDen ? (
        <p className="mt-1">
          {muonDi && <>Các trạm quanh điểm đi vẫn còn xe (chuyến cuối {muonDi.gio_cuoi} ở trạm {muonDi.ten}), nhưng </>}
          {muonDi ? 'không' : 'Không'} còn chuyến nào nối được tới điểm đến: xe tới các trạm quanh điểm đến chỉ chạy đến{' '}
          <b>{muonDen.gio_cuoi}</b> (trạm {muonDen.ten}, {muonDen.ma_hien_thi}). Thử giờ sớm hơn hoặc sáng hôm sau.
        </p>
      ) : (
        <p className="mt-1">Không có chuyến xe buýt phù hợp vào giờ và loại ngày này ({tenNgay}). Thử giờ khác hoặc ngày khác.</p>
      )}
      <DanhSachTram ds={gtd?.tram_den?.slice(0, 3)} tieuDe="Giờ có xe tới các trạm gần điểm đến:" />
      <div className="flex flex-wrap gap-2">{nutMai}</div>
    </div>
  )
}

// Có lộ trình: trạm gần hơn không dùng được (hết chuyến, chưa có chuyến) và giờ hoạt động của trạm lên xe
export function GhiChuGioTram({ ketQua, pa }) {
  const iXe = pa.cac_chang.findIndex((c) => c.loai === 'xe')
  if (iXe < 0) return null
  const xe = pa.cac_chang[iXe]
  const tram = xe.cac_tram[0]
  const gl = xe.gio_tram_len
  const truoc = pa.cac_chang.slice(0, iXe)
  const quaXeOm = truoc.some((c) => c.loai === 'xe_om')
  const metRaTram = truoc.filter((c) => c.loai === 'di_bo').reduce((s, c) => s + c.met, 0)
  const loaiNgay = ketQua.dau_vao.loai_ngay
  const khongDung = quaXeOm ? [] : (ketQua.gio_hoat_dong?.tram_di ?? [])
    .filter((t) => t.tinh_trang !== 'dang_chay' && t.ma !== tram.ma && t.met < metRaTram - 1)
    .slice(0, 2)
  const muon = pa.gio_di >= '20:30' || xe.gio_len >= '20:30'
  if (!gl || (khongDung.length === 0 && !muon)) return null
  return (
    <div className="mb-3.5 rounded-lg bg-canh-nen px-3 py-2 text-xs leading-relaxed text-canh">
      {khongDung.map((t) => (
        <p key={t.ma}>
          Trạm <b>{t.ten}</b> ({t.ma_hien_thi}, cách {kmVN(t.met)}) {lyDoTram(t, loaiNgay)}.
        </p>
      ))}
      {khongDung.length > 0 ? (
        <p>
          Nên đi từ trạm <b>{tram.ten}</b> ({tram.ma_hien_thi}{metRaTram >= 1 && `, cách ${kmVN(metRaTram)}`}): trạm này {khoangGio(gl)}.
        </p>
      ) : (
        <p>
          Trạm lên xe <b>{tram.ten}</b> ({tram.ma_hien_thi}) {khoangGio(gl)}.
        </p>
      )}
      {muon && (
        <p>Đi muộn: sau {gl.gio_cuoi} trạm này không còn xe, tuyến thưa chuyến dần. Lỡ chuyến thì xem giờ chuyến cuối ở trang Tuyến.</p>
      )}
    </div>
  )
}
