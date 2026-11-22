"""Dựng các notebook giai đoạn (CLAUDE.md: mỗi giai đoạn một notebook, ô code chỉ gọi hàm trong src).

Chạy: python -m src.tao_notebook 01_A [chay]   (thêm "chay" để chạy toàn bộ notebook và lưu kèm đầu ra)
"""
from __future__ import annotations

import sys

import nbformat as nbf

from src.tien_ich import GOC

M, C = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
DAU = C("import sys\nfrom pathlib import Path\n\nimport pandas as pd\n\n"
        "# Tìm gốc dự án (thư mục chứa src và CLAUDE.md) rồi thêm vào sys.path\n"
        "GOC = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'src').is_dir() and (p / 'CLAUDE.md').exists())\n"
        "if str(GOC) not in sys.path:\n    sys.path.insert(0, str(GOC))\n"
        "pd.set_option('display.max_colwidth', 120)\nGOC")


def bang(ten: str):
    """Ô đọc một bảng kết quả trong outputs/bang."""
    return C(f"pd.read_csv(GOC / 'outputs' / 'bang' / '{ten}.csv')")


def nb_01_a() -> list:
    """Giai đoạn A: dữ liệu."""
    return [
        M("# 01_A. Giai đoạn A: Dữ liệu\n\nNotebook chỉ gọi hàm trong `src\\`. Bấm **Run All** để chạy cả giai đoạn "
          "(khoảng 8–10 phút khi bảng đường OSM đã đọc sẵn ở `data\\interim`).\n\n"
          "Thứ tự: A1 → A2 → A3 → A4 → A5 → A3b + FIFO → A6 → A7 → A9 → kiểm chạy lại (quy tắc 10)."),
        DAU,
        M("## A1. Đọc dữ liệu eBMS đã lưu (09/10/2026)\n\nĐiều kiện đạt: 181 tuyến, 338 chiều, 368 lịch, 21.570 chuyến, 5.906 trạm."),
        C("from src.du_lieu import doc_ebms\n\nassert doc_ebms.chay(), 'A1 không đạt: dừng, so mã băm tệp thô'"),
        bang("A1_kiem_so_luong"),
        M("## A2. Làm sạch, gắn nhãn 12 loại vấn đề\n\nKhông xóa dòng nào; việc giữ hay bỏ quyết định ở A4. "
          "Điều kiện đạt: đủ 12 loại vấn đề, toàn vẹn khóa giữa các bảng."),
        C("from src.du_lieu import lam_sach\n\nassert lam_sach.chay(), 'A2 không đạt'"),
        bang("B_van_de_du_lieu"), bang("A2_kiem_toan_ven"),
        M("## A3. Nội suy giờ đến trạm giữa\n\nCách C (chính): theo quãng đường dọc đường đi; cách A, B để so. "
          "Điều kiện đạt: giờ không giảm dọc chuyến; tốc độ đoạn trong 8–60 km/h."),
        C("from src.du_lieu import noi_suy\n\nassert noi_suy.chay(), 'A3 không đạt: xem outputs/log/A3_doan_vi_pham.csv'"),
        bang("A3_kiem_dieu_kien"), bang("A3_so_sanh_noi_suy"),
        M("## A4. Đóng gói GTFS\n\nĐiều kiện đạt: 166 tuyến, 5.870 trạm, 20.366 chuyến; tham chiếu giữa các tệp đúng."),
        C("from src.du_lieu import dong_goi_gtfs\n\nassert dong_goi_gtfs.chay(), 'A4 không đạt'"),
        bang("A4_kiem_so_luong"), bang("A4_kiem_tham_chieu"), bang("A4_tong_ket_gtfs"),
        M("## A5. GTFS validator (MobilityData v8.0.1)\n\nĐiều kiện đạt: 0 lỗi ERROR; mỗi WARNING có giải thích. "
          "Báo cáo đầy đủ: `outputs/gtfs_validator/report.html`."),
        C("from src.du_lieu import kiem_gtfs\n\nassert kiem_gtfs.chay(), 'A5 không đạt: sửa, chạy lại'"),
        bang("A5_kiem_dieu_kien"), bang("A5_validator"),
        M("## A3b và FIFO (thứ Tư 14/10/2026)\n\n- **A3b:** thời gian chạy hết tuyến có khác nhau giữa các chuyến trong ngày không.\n"
          "- **FIFO:** chuyến cùng route pattern có vượt nhau không; pattern vi phạm được tách ở A7.\n\nĐây là phép đo, không có ngưỡng đạt."),
        C("from src.du_lieu import kiem_lich_trinh\n\nkiem_lich_trinh.chay()"),
        bang("A3b_tong_ket"), bang("A3b_theo_cua_so"), bang("FIFO_tong_ket"), bang("FIFO_pattern_vi_pham"),
        M("## A6. Mạng đi bộ theo đường phố (OpenStreetMap)\n\nĐọc `data/raw/osm/vietnam-latest.osm.pbf` (thông tin tệp: "
          "`data/raw/osm/_thong_tin.json`). Điều kiện đạt: 5.870 trạm gắn được; độ lệch chiếu trung vị ≈ 6,4 m."),
        C("from src.du_lieu import mang_di_bo\n\nassert mang_di_bo.chay(), 'A6 không đạt: kiểm tay các trạm chiếu xa > 100 m'"),
        bang("A6_kiem_dieu_kien"), bang("A6_tong_ket"), bang("A6_kiem_mang_di_bo"), bang("A6_theo_muc_bang_qua"),
        M("## A7. Lịch chạy 5 loại ngày\n\nT2 12/10, T4 14/10 (chính), T6 16/10, T7 17/10, CN 18/10/2026. Điều kiện đạt: lệch so với "
          "thứ Tư đúng số tuyến, số tuyến nghỉ, số chuyến (đặc tả mục 2); T3, T5 giống T4; 6 phép kiểm cấu trúc đạt ở cả 5 lịch."),
        C("from src.du_lieu import lich_ngay\n\nassert lich_ngay.chay(), 'A7 không đạt: dừng'"),
        bang("A7_kiem_dieu_kien"), bang("A7_so_voi_thu_tu"), bang("A7_cau_truc_lich"), bang("A7_kiem_cau_truc"),
        M("## A9. Chất lượng dữ liệu theo ISO/IEC 25012\n\nMọi giá trị đọc từ đầu ra của các bước trên."),
        C("from src.du_lieu import chat_luong\n\nchat_luong.chay()"),
        bang("A9_chat_luong_du_lieu"),
        M("## Kiểm chạy lại (quy tắc 10)\n\nChạy lại mỗi bước lần hai, so dấu vân tay mọi tệp đầu ra. Mất khoảng 20 phút nên "
          "**chạy riêng trong PowerShell** (ô dưới in lệnh), rồi chạy ô cuối để đọc kết quả."),
        C("print(f'cd \"{GOC}\"')\nprint('conda activate bus_tphcm')\n"
          "print('python -m src.kiem_lap_lai A1 A2 A3 A4 A5 A3b_FIFO A6 A7 A9 *> outputs\\\\log\\\\kiem_lap_lai.txt')"),
        C("bang_ll = pd.concat([pd.read_csv(t) for t in sorted((GOC / 'outputs' / 'log').glob('lap_lai_*.csv'))])\n"
          "bang_ll.groupby('buoc', sort=False).agg(so_tep=('tep', 'size'), giong_het=('giong_het', 'sum'))"),
    ]


def nb_03_c() -> list:
    """Giai đoạn C: thuật toán và 17 phép kiểm."""
    return [
        M("# 03_C. Giai đoạn C: Thuật toán và tính đúng\n\nNotebook chỉ gọi hàm trong `src\\`. Phần nhanh chạy ngay (vài phút); "
          "bộ đủ (khoảng 4,5 giờ) chạy riêng trong PowerShell, rồi đọc kết quả ở các ô cuối.\n\n"
          "**Xác minh** (code đúng với mô hình): 17 phép kiểm theo năm kỹ thuật: đối sánh (so hai cài đặt độc lập), biến hình "
          "(quan hệ phải đúng giữa các lần chạy), theo tính chất, so với Dijkstra, liệt kê vét cạn trên mạng nhỏ. "
          "Mẫu: S1 trên đủ 5 lịch (T2, T4, T6, T7, CN), kiểm theo phần khác biệt; phép kiểm 17 trên M0 và S1, mỗi mẫu chạy hai lần."),
        DAU,
        C("from src.dinh_tuyen import kiem_thuat_toan as k\nfrom src.du_lieu.lich_ngay import NAM_LOAI_NGAY\n\n"
          "pd.DataFrame([(ma, ten) for ma, ten in k.TEN_PHEP_KIEM.items()], columns=['ma', 'phep_kiem'])"),
        M("## Phần nhanh: hai truy vấn trên mỗi lịch (đủ 5 lịch), 50 mạng nhỏ\n\nĐiều kiện đạt: 0 ca sai ở mọi phép kiểm."),
        C("ten_mau, mau = k.doc_mau()\n"
          "kq = k.gop([k.kiem_truy_van((ngay, q.ma_truy_van, int(q.tram_di), int(q.tram_den), int(q.gio_xuat_phat), True, True))\n"
          "            for ngay in NAM_LOAI_NGAY for q in mau.head(2).itertuples()]\n"
          "           + [k.kiem_06(), k.kiem_12(), k.kiem_14(), k.kiem_16(50), k.kiem_p1()])\n"
          "nhanh = pd.DataFrame([(ma, k.TEN_PHEP_KIEM[ma], v[0], v[1]) for ma, v in sorted(kq.items())],\n"
          "                     columns=['ma', 'phep_kiem', 'so_ca', 'so_ca_sai'])\n"
          "nhanh['dat'] = nhanh['so_ca_sai'] == 0\nassert nhanh['dat'].all(), 'Có phép kiểm sai: dừng, tìm lỗi'\nnhanh"),
        M("## Bộ đủ (chạy riêng, khoảng 4,5 giờ)\n\nMột lệnh chạy: pytest nhanh; phép kiểm 17 trên M0 và S1 (mọi truy vấn × 5 lịch, "
          "mỗi mẫu hai lần, so giống hệt); Bảng 7.1 kiểm theo phần khác biệt (mô tả trong đầu bảng). Song song 11 tiến trình; "
          "đo thời gian chạy tuần tự. Ô dưới in lệnh."),
        C("print(f'cd \"{GOC}\"')\nprint('conda activate bus_tphcm')\n"
          "print('python -s -X utf8 -m src.chay_kiem_lai_toan_bo')"),
        M("### Bảng 7.1: kết quả bộ đủ\n\nĐiều kiện đạt: 0 ca sai ở cả 20 dòng."),
        bang("C_phep_kiem"),
        C("import json\nloi = json.loads((GOC / 'outputs' / 'log' / 'C_phep_kiem_loi.json').read_text(encoding='utf-8'))\n"
          "assert not loi, 'Có ca sai'\nprint('Không có ca sai')"),
        M("## Phép kiểm 17 và quy tắc quay đầu (đặc tả mục 12.4)\n\nĐiều kiện đạt: Pareto khi bật = khi tắt ở mọi truy vấn, cả 5 lịch, "
          "trên M0 và S1; hai lần chạy giống hệt."),
        bang("C17_phep_kiem_17"), bang("C17_phep_kiem_17_S1"), bang("C_quay_dau_dem"),
        M("## Số vòng (đặc tả mục 12.2)\n\nĐiều kiện đạt: tập Pareto khi chạy đến hội tụ = khi giới hạn 30 vòng ở mọi truy vấn đo."),
        bang("C12_so_vong"), bang("C12_so_vong_S1"),
        M("## Hình Chương 5\n\nH5.1: F, A, B trong tập Pareto của một cặp minh họa (S2, chọn tất định). H5.3: cùng cặp, bộ trọng số "
          "chi phí tổng quát nào chọn ra phương án nào. H5.4: ví dụ thật về quay đầu vô ích (S1; tìm tất định, khoảng 1 phút)."),
        C("from IPython.display import Image, display\nfrom src.hinh import H5_1_3, H5_4\n\nH5_1_3.ve(); H5_4.ve()\n"
          "for ten in ('H5_1', 'H5_3', 'H5_4'):\n    display(Image(filename=str(GOC / 'outputs' / 'hinh' / f'{ten}.png'), width=850))"),
    ]


def nb_04_d() -> list:
    """Giai đoạn D: giao thức và mẫu."""
    return [
        M("# 04_D. Giai đoạn D: Giao thức và mẫu\n\nNotebook chỉ gọi hàm trong `src\\`. Bấm **Run All** (khoảng 1 phút).\n\n"
          "Thứ tự: D0 kiểm giao thức đã chốt → D1 sinh mẫu → D2 kiểm mẫu. Giao thức `giao_thuc\\giao_thuc_v2.json` đã chốt "
          "(mã băm trong `giao_thuc\\nhat_ky_chot.md`) **trước** khi sinh S1, S2; notebook chỉ đọc, không sửa tệp này."),
        DAU,
        M("## D0. Giao thức đã chốt\n\nĐiều kiện đạt: đủ sáu việc bắt buộc; hạt giống, cửa sổ, tầng, tham số mô hình khớp code; "
          "mã băm hiện tại của tệp trùng mã băm đã chốt."),
        C("from src import kiem_giao_thuc\nfrom src.tien_ich import sha256_tep\n\n"
          "assert kiem_giao_thuc.chay(), 'D0 không đạt'\n"
          "bam = sha256_tep(GOC / 'giao_thuc' / 'giao_thuc_v2.json')\n"
          "assert bam in (GOC / 'giao_thuc' / 'nhat_ky_chot.md').read_text(encoding='utf-8'), 'Tệp giao thức đã bị sửa sau khi chốt'\n"
          "print('Mã băm giao thức khớp nhật ký chốt:', bam)"),
        bang("D0_kiem_giao_thuc"),
        M("### Phụ lục 01 (chốt trước E1)\n\nThay cách rút ba mẫu E9 (vùng ven = trạm ở xã; liên tỉnh = trạm ngoài TP.HCM; "
          "tọa độ = điểm quanh trạm ≤ 500 m) và hai biến X4. Đầu vào: đơn vị hành chính của trạm (A10), đọc từ ranh giới "
          "hành chính trong tệp OSM đã lưu (khoảng 3 phút). Điều kiện đạt: mã băm phụ lục và tệp A10 trùng nhật ký chốt."),
        C("from src.du_lieu import don_vi_hanh_chinh\n\ndon_vi_hanh_chinh.chay()\n"
          "nk = (GOC / 'giao_thuc' / 'nhat_ky_chot.md').read_text(encoding='utf-8')\n"
          "for t in ['giao_thuc/phu_luc_01.json', 'data/processed/tram_don_vi_hanh_chinh.csv']:\n"
          "    assert sha256_tep(GOC / t) in nk, f'{t} khác mã băm đã chốt'\n"
          "    print('Khớp nhật ký chốt:', t)"),
        bang("A10_don_vi_hanh_chinh"),
        C("from IPython.display import Markdown\nMarkdown((GOC / 'giao_thuc' / 'nhat_ky_chot.md').read_text(encoding='utf-8'))"),
        M("## D1, D2. Sinh và kiểm mẫu\n\nS1 (20261121), S2 (20261122): 1.200 truy vấn, 400 mỗi tầng, 80 mỗi cửa sổ mỗi tầng; "
          "S1 loại cặp của M0, S2 loại cặp của M0 và S1. Mẫu phụ: quần thể tham chiếu, ba mẫu E9 (theo phụ lục 01), thứ tự rút các mẫu từ S2. "
          "Điều kiện đạt: mọi phép kiểm D2 đạt."),
        C("from src.mau import kiem_mau\n\nassert kiem_mau.chay(sinh_lai=True), 'D2 không đạt'"),
        bang("D_kiem_mau"), bang("D_mau_tong_ket"),
        C("pd.read_csv(GOC / 'data' / 'processed' / 'mau' / 'quan_the_tham_chieu_tang.csv')"),
        M("## Kiểm chạy lại (quy tắc 10)\n\nKết quả lần chạy lại D1 (so dấu vân tay 12 tệp)."),
        C("pd.read_csv(GOC / 'outputs' / 'log' / 'lap_lai_D1.csv')"),
    ]


def _lenh(*cac_lenh: str):
    """Ô in lệnh PowerShell cho việc chạy lâu (người dùng chạy trong cửa sổ riêng)."""
    return C("print(f'cd \"{GOC}\"')\nprint('conda activate bus_tphcm')\n" + "\n".join(f"print({l!r})" for l in cac_lenh))


def _cuoi_log(ten: str, so_dong: int = 14):
    """Ô in các dòng cuối của một log trong outputs/log."""
    return C(f"print('\\n'.join((GOC / 'outputs' / 'log' / '{ten}').read_text(encoding='utf-8').splitlines()[-{so_dong}:]))")


def _khop_chot(*cac_tep: str):
    """Ô kiểm mã băm hiện tại của các tệp có trong nhật ký chốt."""
    ds = ", ".join(repr(t) for t in cac_tep)
    return C("from src.tien_ich import sha256_tep\n\nnk = (GOC / 'giao_thuc' / 'nhat_ky_chot.md').read_text(encoding='utf-8')\n"
             f"for t in [{ds}]:\n    assert sha256_tep(GOC / t) in nk, f'{{t}} khác mã băm đã ghi trong nhật ký chốt'\n"
             "    print('Khớp nhật ký chốt:', t)")


def _hinh(ma: str, tieu_de: str, mo_ta: str) -> list:
    """Một mục hình của giai đoạn B: markdown (câu hỏi, cách làm) + ô vẽ và hiển thị."""
    return [M(f"## {ma.replace('_', '.')}. {tieu_de}\n\n{mo_ta}"),
            C(f"from src.hinh import {ma}\n\n{ma}.ve()\nImage(filename=str(GOC / 'outputs' / 'hinh' / '{ma}.png'), width=900)")]


def nb_02_b() -> list:
    """Giai đoạn B: khám phá dữ liệu (Chương 4)."""
    return [
        M("# 02_B. Giai đoạn B: Khám phá dữ liệu\n\nNotebook chỉ gọi hàm trong `src\\hinh\\`. Bấm **Run All** (khoảng 2 phút). "
          "Mỗi hình trả lời một câu hỏi về dữ liệu; tiêu đề hình nói kết luận. Mỗi hình lưu PNG 300 dpi và CSV dữ liệu vẽ ở "
          "`outputs\\hinh\\`. Bản đồ vẽ theo kinh độ, vĩ độ, không dùng nền tải từ mạng; không vẽ Côn Đảo. Hình liên quan lịch "
          "chạy xét đủ 5 loại ngày (T2, T4, T6, T7, CN)."),
        DAU,
        C("from IPython.display import Image"),
        M("## Chất lượng dữ liệu (A9, A2)\n\nNăm đặc tính ISO/IEC 25012 và sổ 12 loại vấn đề dữ liệu (không xóa dòng nào ở A2)."),
        bang("A9_chat_luong_du_lieu"), bang("B_van_de_du_lieu"),
        *_hinh("H4_1", "Mạng lưới trông thế nào?", "Đường đi (shapes.txt) tô theo nhóm tuyến; nhóm xác định bằng địa giới hành "
               "chính của trạm tuyến dừng (như phụ lục 01): nội đô, ra vùng ven, liên tỉnh."),
        *_hinh("H4_2", "Chờ xe mất bao lâu?", "Giãn cách chuyến theo tuyến × hướng ở 5 khung giờ của giao thức, đủ 5 loại ngày."),
        *_hinh("H4_3", "Tối muộn còn bao nhiêu tuyến chạy?", "Số tuyến đang có xe trên đường theo giờ, 5 loại ngày. Giải thích vì "
               "sao cửa sổ 21:00 có nhiều cặp không có hành trình."),
        *_hinh("H4_4", "Các ngày khác nhau ở đâu?", "Số chuyến lệch so với thứ Tư theo tuyến. Bảng số: A7_so_voi_thu_tu."),
        bang("A7_so_voi_thu_tu"),
        *_hinh("H4_5", "Vì sao đi bộ phải đo theo đường phố?", "Cặp trạm trong 800 m: đường thẳng so với đường phố OSM, hệ số "
               "đường vòng."),
        *_hinh("H4_6", "Ba cách nội suy giờ trạm giữa khác nhau bao nhiêu?", "ECDF độ lệch của cách A, B so với cách C (dùng chính). "
               "Hàm vẽ tự kiểm trung vị trùng bảng A3."),
        *_hinh("H4_7", "Làm sạch, chọn phạm vi bỏ đi bao nhiêu?", "Thác nước tuyến, trạm, chuyến từ eBMS thô tới GTFS. Hàm vẽ "
               "tự kiểm số cuối trùng số dòng của routes.txt, stops.txt, trips.txt."),
        *_hinh("H4_8", "Mẫu khác quần thể thế nào?", "Phân bố khoảng cách của quần thể tham chiếu 1 triệu cặp (hạt giống của giao "
               "thức) so với S1, S2: lý do cần trọng số hậu phân tầng."),
        *_hinh("H4_9", "Mẫu có phủ khắp thành phố không?", "Trạm đi của S1, S2 trên nền mọi trạm; trạm ở xã (vùng ven) tô đậm hơn."),
        *_hinh("H4_10", "Dòng dữ liệu", "Sơ đồ các bước từ eBMS tới kết quả; mọi con số đọc từ bảng kết quả của từng bước."),
    ]


def nb_05_e() -> list:
    """Giai đoạn E: thực nghiệm E1–E4, quy tắc hòa, tuyến chung."""
    return [
        M("# 05_E. Giai đoạn E: Thực nghiệm\n\nNotebook chỉ gọi hàm trong `src\\`. E1, E3/E4 chạy trên 10 phút nên ô chỉ in lệnh "
          "PowerShell để chạy riêng; các ô khác đọc kết quả. Bấm **Run All** (khoảng 1 phút).\n\n"
          "Thứ tự: E1 (S1) → E2 chọn định nghĩa, chốt → E3/E4 (S2, đủ 5 lịch, có quy tắc hòa) → tuyến chung (phụ lục 02)."),
        DAU,
        M("## E1. McRAPTOR đầy đủ trên S1, đủ 5 lịch\n\nLưu tập Pareto từng truy vấn. Điều kiện đạt: 0 lỗi tự kiểm (T, K, W tính "
          "lại từ chặng; hành trình đi được theo lịch), số vòng dưới chốt an toàn, hai lần chạy giống hệt (quy tắc 10)."),
        _lenh("python -s -X utf8 -m src.danh_gia.e1_pareto S1 --uoc-luong",
              "python -s -X utf8 -m src.danh_gia.e1_pareto S1 *> outputs\\log\\E1_S1.txt",
              "python -s -X utf8 -m src.danh_gia.e1_pareto S1 --lan2 *> outputs\\log\\E1_S1_lan2.txt"),
        bang("E1_tom_tat_S1"), _cuoi_log("E1_S1_lan2.txt", 13),
        M("## E2. Lưới 361 định nghĩa, chọn theo quy tắc ghi trước, chốt\n\nLịch chính T4 theo giao thức; bốn lịch còn lại là "
          "khám phá. Định nghĩa chốt đã băm và ghi nhật ký chốt trước khi chạy S2; notebook không chạy lại E2 (sẽ ghi đè tệp "
          "đã chốt), chỉ kiểm mã băm và đọc bảng. Điều kiện đạt: mã băm khớp nhật ký chốt."),
        _khop_chot("giao_thuc/dinh_nghia_chot.json"),
        C("import json\nprint(json.dumps(json.loads((GOC / 'giao_thuc' / 'dinh_nghia_chot.json').read_text(encoding='utf-8'))"
          "['dinh_nghia'], ensure_ascii=False, indent=1))"),
        bang("E2_dinh_nghia_chon"), bang("E2_kham_pha_5_lich"),
        M("## E3 (T4), E4 (T2, T6, T7, CN) trên S2\n\nTập Pareto và F, A, B theo định nghĩa chốt; hành trình đại diện theo quy tắc "
          "hòa (mã tuyến nhỏ hơn). Điều kiện đạt: 0 lỗi tự kiểm, 0 lỗi phép kiểm 9, hai lần chạy giống hệt. Cột "
          "`dai_dien_doi_theo_quy_tac_hoa`: số giá trị Pareto đổi hành trình đại diện so với McRAPTOR; "
          "`dai_dien_vuot_ngan_sach`: số giá trị giữ hành trình McRAPTOR vì tìm quá ngân sách."),
        _lenh("python -s -X utf8 -m src.danh_gia.e3_fab S2 --uoc-luong",
              "python -s -X utf8 -m src.danh_gia.e3_fab S2 *> outputs\\log\\E3_S2.txt",
              "python -s -X utf8 -m src.danh_gia.e3_fab S2 --lan2 *> outputs\\log\\E3_S2_lan2.txt"),
        bang("E3_tom_tat_S2"), _cuoi_log("E3_S2_lan2.txt", 18),
        M("## Tuyến chung (phụ lục 02, khám phá)\n\nVới mỗi chặng xe của F, A, B: tuyến khác cùng trạm lên, trạm xuống; chuyến đầu "
          "tiên kịp lên có giữ được hành trình không. Chạy ngay (khoảng 10 giây). Điều kiện đạt: phụ lục 02 khớp nhật ký chốt; "
          "cột `so_ca_toi_som_hon_chang_chinh` bằng 0 (phép kiểm nhất quán)."),
        _khop_chot("giao_thuc/phu_luc_02.json"),
        C("from src.danh_gia import tuyen_chung\n\nassert tuyen_chung.chay('S2')"),
        bang("TC_tuyen_chung_S2"),
        C("tc = pd.read_csv(GOC / 'outputs' / 'bang' / 'TC_tuyen_chung_S2.csv')\n"
          "assert (tc['so_ca_toi_som_hon_chang_chinh'] == 0).all(), 'Phép kiểm nhất quán không đạt'\nprint('Phép kiểm nhất quán: 0 ca')"),
        M("## E6. Hàm ứng dụng trên toàn S2, đủ 5 lịch\n\nHàm ứng dụng (tìm trong phạm vi vừa đủ) so với bản đầy đủ (E3, E4). "
          "Điều kiện đạt: F, A, B trùng ở mọi truy vấn (cột `lech` bằng 0), hai lần chạy giống hệt. Khoảng 5 phút mỗi lần nên "
          "ô chỉ in lệnh."),
        _lenh("python -s -X utf8 -m src.danh_gia.e6_ham_ung_dung S2 *> outputs\\log\\E6_S2.txt",
              "python -s -X utf8 -m src.danh_gia.e6_ham_ung_dung S2 --lan2 *> outputs\\log\\E6_S2_lan2.txt"),
        bang("E6_ham_ung_dung_S2"), _cuoi_log("E6_S2_lan2.txt", 6),
        M("## E9. Thẩm định trên ba mẫu phụ (tọa độ, vùng ven, liên tỉnh)\n\nCách rút mẫu theo phụ lục 01; định nghĩa chốt; đủ 5 "
          "lịch. Khoảng 4 phút mỗi lần nên ô chỉ in lệnh; bảng đọc kết quả đã chạy (hai lần giống hệt)."),
        _lenh("python -s -X utf8 -m src.danh_gia.e9_tham_dinh *> outputs\\log\\E9.txt",
              "python -s -X utf8 -m src.danh_gia.e9_tham_dinh --lan2 *> outputs\\log\\E9_lan2.txt"),
        bang("E9_tham_dinh"), _cuoi_log("E9_lan2.txt", 5),
        M("## E5. Độ nhạy: 13 cấu hình (khoảng 50 phút mỗi lần)\n\nMẫu do_nhay 300 truy vấn S2, đủ 5 lịch. Chạy riêng trong "
          "PowerShell rồi chạy lại ô dưới để đọc bảng. Điều kiện đạt (kiểm tính đúng): cấu hình 12 (tắt quay đầu) trùng gốc."),
        _lenh("python -s -X utf8 -m src.danh_gia.e5_do_nhay *> outputs\\log\\E5.txt",
              "python -s -X utf8 -m src.danh_gia.e5_do_nhay --lan2 *> outputs\\log\\E5_lan2.txt"),
        C("tep = GOC / 'outputs' / 'bang' / 'E5_do_nhay.csv'\npd.read_csv(tep) if tep.exists() else print('Chưa chạy E5')"),
        M("## E7. Tốc độ 11 thuật toán và loại bỏ thành phần (khoảng 3–5 giờ, chạy qua đêm)\n\nChạy tuần tự, một tiến trình, "
          "không chạy việc nặng khác (không chạy cùng E5). Lịch chính: 11 thuật toán + 2 biến thể loại bỏ; bốn lịch còn lại: "
          "hàm ứng dụng. Lưu từng lô, mất điện thì chạy lại lệnh là chạy tiếp."),
        _lenh("python -s -X utf8 -m src.danh_gia.e7_toc_do --uoc-luong",
              "python -s -X utf8 -m src.danh_gia.e7_toc_do *> outputs\\log\\E7.txt"),
        M("## X2 (E12). Mô phỏng trễ\n\nMẫu mo_phong_tre (285 truy vấn S2: ô > 15 km × 21:00 chỉ có 5, xem nhật ký thay đổi); 200 lịch "
          "nhiễu mỗi kịch bản, số ngẫu nhiên chung. Chạy song song (khoảng 1 phút) nên ô chỉ in lệnh. Điều kiện đạt (quy tắc 10): hai "
          "lần giống hệt."),
        _lenh("python -s -X utf8 -m src.danh_gia.x2_mo_phong *> outputs\\log\\X2.txt",
              "python -s -X utf8 -m src.danh_gia.x2_mo_phong --lan2 *> outputs\\log\\X2_lan2.txt"),
        bang("X2_mo_ta"), _cuoi_log("X2_lan2.txt", 1),
        C("tep = GOC / 'outputs' / 'thuc_nghiem' / 'E7_toc_do.parquet'\n"
          "(pd.read_parquet(tep).groupby(['ngay', 'thuat_toan'])['ms'].describe(percentiles=[.5, .9, .99]).round(1)\n"
          " if tep.exists() else print('Chưa chạy E7'))"),
    ]


def nb_06_f() -> list:
    """Giai đoạn F: đánh giá (F1 kiểm định tầng 1, F2 P3, F3 S1 so với S2)."""
    return [
        M("# 06_F. Giai đoạn F: Đánh giá\n\nNotebook chỉ gọi hàm trong `src\\`. Bấm **Run All** (khoảng 1 phút).\n\n"
          "F1: kiểm định K1, K2, K4 trên S2 (lịch chính), kết luận theo khoảng tin cậy đồng thời 98,33%, p sau Holm báo kèm. "
          "F2: tính chất P3. F3: S1 so với S2. Kèm phân tích khám phá theo ngày (đủ 5 lịch)."),
        DAU,
        M("## F1, F2. Kiểm định tầng 1 và tính chất P3\n\nĐiều kiện chạy: định nghĩa chốt khớp nhật ký chốt. "
          "P3: nhóm T* > 900 s phải có 0 ca B chậm gấp đôi F (khác 0 là lỗi code). "
          "Kết quả báo đúng như ra, kể cả khi không đạt."),
        _khop_chot("giao_thuc/dinh_nghia_chot.json"),
        C("from src.danh_gia import f1_kiem_dinh\n\nassert f1_kiem_dinh.chay('S2'), 'P3 sai: dừng, tìm lỗi'"),
        M("### Bảng 7.3. K1, K2, K4"), bang("F1_kiem_dinh_tang_1"),
        M("### Phụ lục: Wilson, bootstrap, bootstrap theo cụm trạm đi, kiểm chéo statsmodels"), bang("F1_phu_luc"),
        M("### Mẫu số theo tầng × cửa sổ (dữ liệu H7.1)"), bang("F1_mau_so"),
        M("### Bảng 7.4. P3"), bang("F2_P3"),
        M("### Theo ngày (khám phá, đủ 5 lịch)"), bang("F1_theo_ngay"),
        M("## H7.6"),
        C("from IPython.display import Image\nfrom src.hinh import H7_6\n\nH7_6.ve()\n"
          "Image(filename=str(GOC / 'outputs' / 'hinh' / 'H7_6.png'), width=900)"),
        M("## F3 (Bảng 7.2). S1 so với S2\n\nĐiều kiện đạt: chỉ số S1 tính lại khớp `dinh_nghia_chot.json`."),
        C("from src.danh_gia import f3_s1_s2\n\nassert f3_s1_s2.chay(), 'S1 tính lại không khớp định nghĩa chốt'"),
        bang("F3_S1_S2"),
        M("## X1 (F8b, F8c) và E8 (F8): trọng số hòa vốn, điểm có hỗ trợ, chi phí tổng quát\n\nTính trên tập Pareto của E3, E4 "
          "(khoảng 30 giây). P*: B rẻ hơn A khi mức ngại chuyển tuyến P < P*; P* < 0 nghĩa là B không rẻ hơn A ở bất kỳ P ≥ 0 nào "
          "(với hệ số đi bộ m đó). Điểm không hỗ trợ: không bộ trọng số dương nào chọn ra. Lịch chính T4; bảng theo ngày là "
          "phân tích khám phá."),
        _khop_chot("giao_thuc/dinh_nghia_chot.json"),
        C("from src.danh_gia import x1_e8\n\nassert x1_e8.chay('S2')"),
        bang("X1_hoa_von"), M("### Bảng 7.7. Điểm không hỗ trợ theo tầng"), bang("X1_diem_ho_tro"),
        M("### Bảng 7.6. 108 bộ trọng số (OTP, Madrid được đánh dấu)"),
        C("b = pd.read_csv(GOC / 'outputs' / 'bang' / 'E8_luoi_108.csv')\nb[b['danh_dau'].notna()]"),
        bang("X1_E8_theo_ngay"),
        C("from IPython.display import Image, display\nfrom src.hinh import H7_9, H7_10, H7_11\n\nfor h in (H7_9, H7_10, H7_11):\n"
          "    h.ve()\nfor ten in ('H7_9', 'H7_10', 'H7_11'):\n"
          "    display(Image(filename=str(GOC / 'outputs' / 'hinh' / f'{ten}.png'), width=800))"),
        M("## AL4. Ca điển hình và ca lỗi (vì sao K4 không đạt)\n\nKhông đổi định nghĩa, không chạy lại thuật toán (quy tắc 3): "
          "liệt kê mọi cặp vi phạm K4, thống kê theo tầng, cửa sổ, (K_A, K_B), mức W_A − W_B; theo ngày (khám phá); 10 cặp "
          "W_A − W_B lớn nhất, 10 truy vấn chậm nhất; H7.22 vẽ 4 cặp tiêu biểu."),
        C("from src.danh_gia import al4_ca_dien_hinh\n\nassert al4_ca_dien_hinh.chay('S2')"),
        bang("AL4_nguyen_nhan_K4"), bang("AL4_thong_ke_K4"), bang("AL4_theo_ngay"), bang("AL4_vi_pham_K4"),
        bang("AL4_W_lon_nhat"), bang("AL4_cham_nhat"),
        C("from src.hinh import H7_22\n\nH7_22.ve()\nImage(filename=str(GOC / 'outputs' / 'hinh' / 'H7_22.png'), width=900)"),
        M("## H7.1. Sơ đồ luồng mẫu S2"),
        C("from src.hinh import H7_1\n\nH7_1.ve()\nImage(filename=str(GOC / 'outputs' / 'hinh' / 'H7_1.png'), width=900)"),
        M("## H7.4, H7.5. Chọn định nghĩa trên S1 (mẫu chỉnh tham số)"),
        C("from src.hinh import H7_4_5\n\nH7_4_5.ve()\nfor ten in ('H7_4', 'H7_5'):\n"
          "    display(Image(filename=str(GOC / 'outputs' / 'hinh' / f'{ten}.png'), width=900))"),
        M("## F6 (Bảng 7.5; H7.7, H7.8). So ghép F, A, B\n\nWilcoxon dấu hạng, rank-biserial ghép cặp, Holm trên 9 phép so. "
          "Mô tả, không thuộc giả thuyết tầng 1, 2."),
        C("from src.danh_gia import f6_so_ghep\n\nassert f6_so_ghep.chay('S2')"),
        bang("F6_so_ghep"),
        C("from src.hinh import H7_7, H7_8\n\nH7_7.ve(); H7_8.ve()\nfor ten in ('H7_7', 'H7_8'):\n"
          "    display(Image(filename=str(GOC / 'outputs' / 'hinh' / f'{ten}.png'), width=900))"),
        M("## F5 (H7.12, H7.19). Theo ngày, theo khung giờ (phân tích khám phá)\n\nCochran's Q, Friedman, hậu kiểm McNemar / "
          "Wilcoxon + Holm trên khối đầy đủ 5 lịch; báo như số mô tả."),
        C("from src.danh_gia import f5_theo_ngay\n\nassert f5_theo_ngay.chay('S2')"),
        bang("F5_theo_ngay"), bang("F5_theo_khung_gio"),
        C("from src.hinh import H7_12, H7_19\n\nH7_12.ve(); H7_19.ve()\nfor ten in ('H7_12', 'H7_19'):\n"
          "    display(Image(filename=str(GOC / 'outputs' / 'hinh' / f'{ten}.png'), width=900))"),
        M("## F4 (Bảng 7.10). Ba cách trọng số mẫu (phân tích khám phá)"),
        C("from src.danh_gia import f4_trong_so\n\nassert f4_trong_so.chay('S2')"), bang("F4_trong_so"),
        M("## AL2, AL3 (H7.20, H7.21). Thời gian theo kích thước tập Pareto; phân bố kích thước tập Pareto"),
        C("from src.hinh import H7_20_21\n\nH7_20_21.ve()\nfor ten in ('H7_20', 'H7_21'):\n"
          "    display(Image(filename=str(GOC / 'outputs' / 'hinh' / f'{ten}.png'), width=900))"),
        bang("AL3_kich_thuoc_pareto"),
        M("## F7 (Bảng 7.11, 7.12; H7.2, H7.3). Tốc độ 11 thuật toán, loại bỏ thành phần\n\nĐọc kết quả E7 (chạy riêng, "
          "tuần tự, một tiến trình). Friedman + Kendall W; hậu kiểm Wilcoxon + Holm; biểu đồ chênh lệch tới hạn. Điều kiện đạt: "
          "các bản loại bỏ thành phần không đổi F, A, B ở truy vấn nào."),
        C("from src.danh_gia import f7_toc_do\n\nassert f7_toc_do.chay(), 'Có bản loại bỏ thành phần làm đổi F, A, B'"),
        bang("F7_toc_do"), bang("F7_loai_bo"), bang("F7_ung_dung_5_lich"),
        C("from src.hinh import H7_2_3\n\nH7_2_3.ve()\nfor ten in ('H7_2', 'H7_3'):\n"
          "    display(Image(filename=str(GOC / 'outputs' / 'hinh' / f'{ten}.png'), width=900))"),
        M("## E5 (H7.13). Độ nhạy qua 13 cấu hình"),
        bang("E5_do_nhay"),
        C("from src.hinh import H7_13\n\nH7_13.ve()\nImage(filename=str(GOC / 'outputs' / 'hinh' / 'H7_13.png'), width=900)"),
        M("## X3 (H7.14). Không gian: ô lục giác H3, Moran's I (khám phá)\n\nS1 + S2 gộp; ô < 10 truy vấn loại khỏi thống kê; "
          "999 hoán vị (hạt giống 20261209, xem nhật ký thay đổi); đủ 5 lịch."),
        C("from src.danh_gia import x3_khong_gian\n\nassert x3_khong_gian.chay()"),
        bang("X3_moran"), bang("X3_theo_o_mo_ta"),
        C("from src.hinh import H7_14\n\nH7_14.ve()\nImage(filename=str(GOC / 'outputs' / 'hinh' / 'H7_14.png'), width=900)"),
        M("## X4 (H7.15). Hồi quy logistic: đặc điểm nào làm A khác B (khám phá)\n\nKhớp trên S1, đánh giá trên S2: AUC, hiệu chuẩn "
          "10 nhóm; sai số chuẩn theo cụm trạm đi. Biến theo giao thức và phụ lục 01."),
        C("from src.danh_gia import x4_hoi_quy\n\nassert x4_hoi_quy.chay()"),
        bang("X4_hoi_quy"), bang("X4_danh_gia"),
        C("from src.hinh import H7_15\n\nH7_15.ve()\nImage(filename=str(GOC / 'outputs' / 'hinh' / 'H7_15.png'), width=900)"),
        M("## X2 (H-R1, tầng 2; H7.16). Mô phỏng trễ\n\nH-R1: tỷ lệ lỡ nối của A thấp hơn của F ở σ = 3 phút; báo p riêng, không gộp "
          "vào kết luận chính. Các σ là giả định; kịch bản hiệu chỉnh từ thực địa chờ E11."),
        bang("X2_H_R1"), bang("X2_mo_ta"),
        C("from src.hinh import H7_16\n\nH7_16.ve()\nImage(filename=str(GOC / 'outputs' / 'hinh' / 'H7_16.png'), width=900)"),
    ]


NOTEBOOK = {"01_A": ("01_A_du_lieu.ipynb", nb_01_a), "02_B": ("02_B_kham_pha.ipynb", nb_02_b),
            "03_C": ("03_C_thuat_toan.ipynb", nb_03_c),
            "04_D": ("04_D_mau.ipynb", nb_04_d), "05_E": ("05_E_thuc_nghiem.ipynb", nb_05_e),
            "06_F": ("06_F_danh_gia.ipynb", nb_06_f)}


def dung(ma: str, chay: bool = False) -> None:
    """Dựng (và tùy chọn chạy) notebook theo mã."""
    ten, ham = NOTEBOOK[ma]
    tep = GOC / "notebooks" / ten
    nb = nbf.v4.new_notebook()
    nb.metadata["kernelspec"] = {"name": "bus_tphcm", "display_name": "Python (bus_tphcm)", "language": "python"}
    nb.cells = ham()
    if chay:
        from nbclient import NotebookClient
        NotebookClient(nb, kernel_name="bus_tphcm", timeout=3600, resources={"metadata": {"path": str(tep.parent)}}).execute()
    nbf.write(nb, tep)
    loi = [x for c in nb.cells if c.cell_type == "code" for x in c.get("outputs", []) if x.output_type == "error"]
    print("Đã ghi", tep, "| số ô code:", sum(c.cell_type == "code" for c in nb.cells), "| số ô lỗi:", len(loi))
    for x in loi:
        print("LỖI:", x.ename, x.evalue)


if __name__ == "__main__":
    dung(sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == "chay")
