// Logo, mục chính (Tìm đường · Tuyến xe buýt · Trạm dừng) và thanh đầu trang của các trang tra cứu.
// Bản F:\Bus: logo và mục chính nằm trên "dải xe buýt" (nền xanh, sọc vàng phía dưới, xem .dai-xe-buyt trong index.css).

export function Logo({ nho = false }) {
  const kt = nho ? 32 : 40
  return (
    <a href="#" className="flex items-center gap-3 text-white no-underline" aria-label="Trợ lý xe buýt, về trang Tìm đường">
      {/* Đầu xe buýt nhìn thẳng: kính lái, bảng số tuyến, hai đèn */}
      <svg width={kt} height={kt} viewBox="0 0 40 40" aria-hidden="true" className="shrink-0">
        <rect x="0" y="0" width="40" height="40" rx="11" fill="#FFC21A" />
        <rect x="10" y="8" width="20" height="24" rx="4" fill="#0E2A33" />
        <rect x="13" y="10.5" width="14" height="3" rx="1" fill="#FFC21A" />
        <rect x="12.5" y="15.5" width="15" height="8" rx="1.5" fill="#FFFFFF" />
        <circle cx="14.5" cy="28" r="1.6" fill="#FFFFFF" />
        <circle cx="25.5" cy="28" r="1.6" fill="#FFFFFF" />
        <rect x="11" y="32" width="4" height="3" rx="1" fill="#0E2A33" />
        <rect x="25" y="32" width="4" height="3" rx="1" fill="#0E2A33" />
      </svg>
      <span className="flex flex-col">
        <span className={`${nho ? 'text-base' : 'text-[19px]'} font-extrabold leading-tight tracking-[-0.01em]`}>Trợ lý xe buýt</span>
        {!nho && <span className="hidden text-xs font-medium text-white/80 md:block">Lộ trình xe buýt TP.HCM theo lịch chạy</span>}
      </span>
    </a>
  )
}

const MUC = [['tim', '#', 'Tìm đường'], ['tuyen', '#tuyen', 'Tuyến xe buýt'], ['tram', '#tram', 'Trạm dừng']]

// Mục chính đặt trên dải xanh: mục đang mở có gạch vàng dày, trùng với sọc vàng của dải
export function MucChinh({ trang, className = '' }) {
  return (
    <nav aria-label="Mục chính" className={`flex gap-1 overflow-x-auto ${className}`}>
      {MUC.map(([ma, href, ten]) => (
        <a key={ma} href={href} aria-current={trang === ma ? 'page' : undefined}
           className={`relative shrink-0 px-3 pb-3.5 pt-2 text-sm no-underline transition-colors
                       ${trang === ma ? 'font-bold text-white' : 'font-medium text-white/75 hover:text-white'}`}>
          {ten}
          {trang === ma && <span aria-hidden="true" className="absolute inset-x-2 bottom-0 h-1 rounded-t-full bg-white" />}
        </a>
      ))}
    </nav>
  )
}

// Thanh trên cùng cho các trang Tuyến, Trạm. Trang Tuyến dùng hết bề ngang (bản đồ lớn), nên thanh trên cũng trải hết để thẳng hàng.
export default function DauTrang({ trang }) {
  const traiHet = trang === 'tuyen'
  return (
    <header className="dai-xe-buyt sticky top-0 z-20">
      <div className={`mx-auto flex flex-wrap items-end justify-between gap-x-6 gap-y-1 px-4 pt-3 ${traiHet ? 'lg:px-6' : 'max-w-[1280px] md:px-8'}`}>
        <div className="pb-3"><Logo nho /></div>
        <MucChinh trang={trang} />
      </div>
    </header>
  )
}
