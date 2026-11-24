// Biểu tượng xe lăn (ký hiệu quốc tế về khả năng tiếp cận), hai nghĩa với hai nguồn khác nhau:
// - loai="tram": trạm có hỗ trợ người khuyết tật. Nguồn: trường SupportDisability của eBMS ("Có"), cột wheelchair_boarding = 1 của GTFS.
// - loai="tuyen": tuyến có xe hỗ trợ người khuyết tật. eBMS/GTFS không có thông tin này; lấy từ tệp ghi tay
//   data\raw\tuyen_ho_tro_khuyet_tat.csv (nguồn: ứng dụng MULTI Go, ghi nhận 19/10/2026).

export const CHU_HO_TRO = 'Trạm có hỗ trợ người khuyết tật (theo dữ liệu eBMS)'
export const CHU_TUYEN_HO_TRO = 'Tuyến có xe hỗ trợ người khuyết tật (theo ứng dụng MULTI Go)'

export default function XeLan({ to = false, className = '', loai = 'tram' }) {
  const kt = to ? 20 : 16
  const chu = loai === 'tuyen' ? CHU_TUYEN_HO_TRO : CHU_HO_TRO
  return (
    <span role="img" aria-label={chu} title={chu}
          className={`inline-flex shrink-0 items-center justify-center rounded-[4px] bg-[#1D4ED8] align-[-2px] text-white ${className}`}
          style={{ width: kt, height: kt }}>
      <svg width={kt - 4} height={kt - 4} viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">
        <circle cx="11" cy="3.6" r="2.1" />
        <path d="M9.6 7h2.6v4.6h4.4c.4 0 .8.2 1 .6l2.7 5.4-1.9.9-2.4-4.9h-5.4c-.6 0-1-.4-1-1V7z" />
        <path d="M7.7 9.9l.7 2a4.6 4.6 0 1 0 6 6.3l1.9.8A6.6 6.6 0 1 1 7.7 9.9z" />
      </svg>
    </span>
  )
}
