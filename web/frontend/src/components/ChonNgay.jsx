import { TEN_NGAN_LOAI_NGAY, loaiNgayCuaNgay, ngayHomNay, ngoaiHieuLuc, thuCuaNgay } from '../tien_ich.js'

// Ô chọn ngày/tháng/năm, hiện ngay thứ của ngày đó và lịch chạy được dùng (Thứ 2, Thứ 3–5, Thứ 6, Thứ 7, CN)
export default function ChonNgay({ ngay, setNgay }) {
  return (
    <div className="space-y-1">
      <div className="flex flex-wrap items-center gap-2">
        <input type="date" value={ngay} aria-label="Ngày đi" onChange={(e) => { if (e.target.value) setNgay(e.target.value) }}
               className="h-9 rounded-lg border border-vien-dam bg-white px-2 text-sm font-semibold text-chu" />
        <span className="text-sm font-bold text-chu">{thuCuaNgay(ngay)}</span>
        {ngay === ngayHomNay() && <span className="rounded-full bg-nhan-nhat px-2 py-0.5 text-[11px] font-bold text-nhan">Hôm nay</span>}
      </div>
      <p className="text-[11px] text-mo">
        Lịch {TEN_NGAN_LOAI_NGAY[loaiNgayCuaNgay(ngay)]}{ngoaiHieuLuc(ngay) ? ' · ngoài 10/10–31/12/2026, dùng lịch theo thứ' : ''}
      </p>
    </div>
  )
}
