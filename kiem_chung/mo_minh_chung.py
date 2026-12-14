"""Gõ số slide, mở đúng tệp minh chứng của slide đó. Chỉ đọc, không ghi tệp nào.

  python kiem_chung\\mo_minh_chung.py            Hỏi số slide, mở xong hỏi tiếp
  python kiem_chung\\mo_minh_chung.py 20         Mở minh chứng của slide 20
  python kiem_chung\\mo_minh_chung.py kiem       Kiểm mọi tệp và mọi dòng cần chỉ còn đúng chỗ, không mở gì

Số in ra màn hình đọc thẳng từ tệp lúc chạy, không chép sẵn trong mã này.
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
BANG = "outputs/bang/"
DT = "src/dinh_tuyen/"

# Mỗi slide: tên, danh sách (tệp, [chữ để tìm dòng], [cột cần in; rỗng là in cả dòng]).
SLIDE = {
    4: ("Phát biểu bài toán", [(BANG + "E1_tom_tat_S1.md", ["| T4 |"], ["pareto_trung_vi", "pareto_lon_nhat"])]),
    5: ("Mục tiêu và giả thuyết", [("giao_thuc/giao_thuc_v2.json", ['"gia_thuyet"'], [])]),
    6: ("Kiến thức nền tảng", [(DT + "raptor.py", ["def raptor("], []), (DT + "mcraptor.py", ["def mcraptor"], []),
                              (DT + "chon.py", ["def lexmin"], [])]),
    8: ("Khoảng trống và hướng đề xuất", [
        (BANG + "A4_tong_ket_gtfs.md", ["| routes.txt", "| stops.txt", "| trips.txt"], ["tep", "so_dong"]),
        (BANG + "D_mau_tong_ket.md", ["| <5km | 06:30"], ["tang", "cua_so", "S1", "S2"])]),
    9: ("Yêu cầu của hệ thống", [("web/backend/api.py", ["/api/tim"], []), ("web/tests/ket_qua/tong_hop.md", ["[W1]", "[W5]"], [])]),
    10: ("Kiến trúc tổng thể", [(DT + "phuong_an.py", ["def tim_phuong_an"], []),
                                ("web/backend/api.py", ["/api/tim"], []),
                                ("giao_thuc/dinh_nghia_chot.json", ['"ma"'], [])]),
    11: ("Dữ liệu eBMS tới GTFS", [
        (BANG + "A4_tong_ket_gtfs.md", ["| routes.txt", "| stops.txt", "| trips.txt", "| stop_times.txt"], ["tep", "so_dong"]),
        (BANG + "A5_validator.md", ["Tổng: 0 ERROR"], []),
        (BANG + "B_van_de_du_lieu.md", ["| V01 |", "| V12 |"], ["ma", "van_de", "so_luong"])]),
    12: ("Nội suy giờ và mạng đi bộ", [
        (BANG + "A6_theo_muc_bang_qua.md", ["| Đường thẳng", "(chính)"], ["cach_tinh", "cap_le_500m"]),
        (BANG + "A3_kiem_dieu_kien.md", ["| Tốc độ đoạn"], ["phep_kiem", "so_vi_pham"]),
        ("src/du_lieu/noi_suy.py", ["def sinh_gio_den"], [])]),
    13: ("Định nghĩa ba phương án", [(DT + "chon.py", ["def omega", "def chon_phuong_an"], []),
                                     ("giao_thuc/dinh_nghia_chot.json", ['"noi"', '"san_giay"', '"h_m"', '"c":'], [])]),
    14: ("Ví dụ một truy vấn thật", [("outputs/hinh/H5_1.csv", ["True", "False"], [])]),
    15: ("Thuật toán", [(DT + "can_duoi.py", ["def can_duoi_toi_dich"], []), (DT + "raptor.py", ["def raptor("], []),
                      (DT + "mcraptor.py", ["def mcraptor"], []), (DT + "phuong_an.py", ["def tim_phuong_an"], [])]),
    16: ("Quy tắc quay đầu", [(DT + "quay_dau.py", ["def xet_quay_dau"], []), ("tests/test_17_quay_dau.py", ["def test_"], []),
                              (BANG + "C_phep_kiem.md", ["| 17 |"], ["phep_kiem", "so_ca", "so_ca_sai"])]),
    17: ("Ứng dụng web", []),
    18: ("Kiểm chứng tính đúng", [(BANG + "C_phep_kiem.md", ["| 01 |", "| 03 |", "| 04 |", "| 16 |", "| 17 |"],
                                   ["phep_kiem", "so_ca", "so_ca_sai"]),
                                  ("tests/test_c_thuat_toan.py", ["def test_"], [])]),
    19: ("Thiết kế thực nghiệm", [
        ("giao_thuc/nhat_ky_chot.md", ["| `giao_thuc/giao_thuc_v2.json`", "| `giao_thuc/dinh_nghia_chot.json`"], []),
        (BANG + "D_kiem_mau.md", ["| M0 | Cỡ mẫu"], []),
        (BANG + "E2_luoi_dinh_nghia.md", ["| B1_noi25_san15_h50_c1 |"], [])]),
    20: ("Kết quả ba giả thuyết", [
        (BANG + "F1_kiem_dinh_tang_1.md", ["| K1 |", "| K2 |", "| K4 |"],
         ["gia_thuyet", "so_dem", "n", "uoc_luong", "can_9833", "nguong", "ket_luan"]),
        (BANG + "F1_phu_luc.md", ["| K1 |", "| K2 |", "| K4 |"],
         ["gia_thuyet", "wilson_9833", "bootstrap_9833", "bootstrap_cum_9833", "statsmodels_can"])]),
    21: ("Vì sao giả thuyết 3 không đạt", [
        (BANG + "AL4_nguyen_nhan_K4.md", ["| Cặp vi phạm có", "| Cặp vi phạm mà"], ["chi_so", "gia_tri"]),
        (BANG + "AL4_vi_pham_K4.md", ["S2_0142"], ["ma_truy_van", "W_A", "W_B", "W_A_tru_W_B", "bac_A", "bac_B"])]),
    22: ("Cái giá của từng phương án", [
        (BANG + "F6_so_ghep.md", ["| B − A |", "| B − F |"], ["so_sanh", "tieu_chi", "don_vi", "trung_vi_chenh"]),
        (BANG + "X2_H_R1.md", ["| T4 |"], ["so_cap", "p_mot_phia"]),
        (BANG + "X2_mo_ta.md", ["| T4 |"], ["kich_ban", "phuong_an", "p_lo_noi_tb_pt"])]),
    23: ("Độ vững", [
        (BANG + "F1_theo_ngay.md", ["| T2 |", "| T4 |", "| T6 |", "| T7 |", "| CN |"], ["loai_ngay", "k1_pt", "k2_trung_vi_m", "k4_pt"]),
        (BANG + "F4_trong_so.md", ["| Hậu phân tầng", "| Đại diện"], ["cach", "k1_pt", "k2_trung_vi_m", "k4_pt"]),
        (BANG + "F3_S1_S2.md", ["| K1: A ≠ B", "| K2: trung vị"], []),
        (BANG + "E5_do_nhay.md", ["| T4 |"], ["mo_ta", "k1_pt", "k2_m"])]),
    24: ("So với chi phí gộp", [
        (BANG + "X1_diem_ho_tro.md", ["| Tổng | B |"], ["phuong_an", "khong_ho_tro", "n", "khong_ho_tro_pt"]),
        (BANG + "X1_hoa_von.md", ["| P_sao_m2 |", "| m_sao |"], ["chi_so", "trung_vi"]),
        (BANG + "E8_luoi_108.md", ["OTP mặc định"], ["bien_the", "m", "P_phut", "trung_A_pt", "trung_B_pt"])]),
    25: ("Tốc độ", [
        (BANG + "F7_toc_do.md", ["| ung_dung |", "| raptor |", "| gan_dung_100m |", "| mcraptor_day_du |"],
         ["ten", "p50_ms", "p90_ms", "dung_pt"]),
        (BANG + "F7_loai_bo.md", ["| Tắt "], ["bien_the", "p50_ms", "F_A_B_doi_so_truy_van"]),
        (BANG + "F7_ung_dung_5_lich.md", ["| T2 |", "| T4 |", "| T6 |", "| T7 |", "| CN |"], ["loai_ngay", "p50_ms", "dung_pt"])]),
    26: ("Kiểm thử hệ thống", [
        ("web/tests/ket_qua/tong_hop.md", ["[W1]", "[W2]", "[W3]", "[W4]", "[W5]"], []),
        ("web/tests/ket_qua/W3.md", ["Trùng:", "ngoài 500 m"], []),
        (BANG + "C_phep_kiem.md", ["| 01 |"], ["phep_kiem", "so_ca", "so_ca_sai"])]),
    27: ("Kết quả theo mục tiêu", []),
    28: ("Hạn chế và hướng phát triển", [(BANG + "AL4_nguyen_nhan_K4.md", ["| Số cặp vi phạm K4", "| Cặp vi phạm có"], ["chi_so", "gia_tri"])]),
}
# Slide không có số từ project: mở luận văn.
LUAN_VAN = {3: "mục 1.1", 7: "Bảng 2.2", 29: "Phụ lục D"}
TRUY_VAN = {14: ["S2_0161"], 21: ["S2_0142"], 27: []}  # 27: tính lại 25 số chính
GIAI_THICH = "K1, K2, K4 = giả thuyết 1, 2, 3 | F, A, B = nhanh nhất, ít chuyển tuyến, ít đi bộ | T4 = lịch thứ Ba đến thứ Năm"


def o(dong):
    """Tách một dòng bảng markdown thành các ô."""
    return [x.strip() for x in dong.strip().strip("|").split("|")]


def doc(tep, tim, cot):
    """Trả về [(số dòng, chữ để in)] theo thứ tự trong tệp; báo lỗi nếu có chữ nào không tìm thấy."""
    dong = (GOC / tep).read_text(encoding="utf-8-sig").splitlines()
    thieu = [t for t in tim if not any(t in d for d in dong)]
    if thieu:
        raise ValueError(f"{tep}: không thấy dòng {thieu}")
    ra = []
    for i, d in enumerate(dong):
        if not any(t in d for t in tim):
            continue
        if cot:
            k = i
            while not dong[k].startswith("|---"):
                k -= 1
            hang = dict(zip(o(dong[k - 1]), o(d), strict=True))
            d = "   ".join(f"{c}: {hang[c]}" for c in cot)
        ra.append((i + 1, d.strip()))
    return ra


def mo_tep(ds):
    """Mở các tệp trong VS Code đúng dòng; máy không có VS Code thì mở bằng Notepad."""
    code = shutil.which("code.cmd") or os.path.expandvars(r"%LOCALAPPDATA%\Programs\Microsoft VS Code\bin\code.cmd")
    if Path(code).exists():
        subprocess.run([code, str(GOC), "-g", *[f"{GOC / t}:{d}" for t, d in ds]], check=False, stdin=subprocess.DEVNULL)
    else:
        for t, _ in ds:
            subprocess.Popen(["notepad.exe", str(GOC / t)])


def slide(n, mo=True):
    """In phần cần chỉ của slide n, rồi mở tệp (mo=False thì chỉ in)."""
    if n in LUAN_VAN:
        print(f"\nSlide {n}: mở luận văn, {LUAN_VAN[n]}.")
        return
    if n not in SLIDE:
        print("\nSlide này không có minh chứng trong project." if 1 <= n <= 30 else "\nChỉ có slide 1 đến 30.")
        return
    ten, tep = SLIDE[n]
    print(f"\n===== Slide {n}. {ten} =====")
    can_mo = []
    for t, tim, cot in tep:
        ket = doc(t, tim, cot)
        can_mo.append((t, ket[0][0]))
        print(f"\n{t}")
        for so_dong, chu in ket:
            print(f"  dòng {so_dong}: {chu[:170]}")
    if any(t.startswith(BANG) for t, _ in can_mo):
        print(f"\n({GIAI_THICH})")
    if not mo:
        return
    if can_mo:
        mo_tep(can_mo)
    if n == 17:
        print("\nĐang mở ứng dụng web trong cửa sổ riêng, chờ khoảng 16 giây. Ảnh dự phòng: web\\anh_chup")
        subprocess.Popen(["cmd", "/c", "start", "", str(GOC / "web" / "chay_web.bat")])
    if n in TRUY_VAN:
        print(f"\nChạy ngay bây giờ: kiem_so_lieu.py {' '.join(TRUY_VAN[n])}", flush=True)
        subprocess.run([sys.executable, str(GOC / "kiem_chung" / "kiem_so_lieu.py"), *TRUY_VAN[n]], cwd=GOC, check=False)


def kiem():
    """Thử đọc mọi slide, không mở gì."""
    loi = 0
    for n in range(1, 31):
        try:
            slide(n, mo=False)
        except (OSError, ValueError, KeyError) as e:
            loi += 1
            print(f"  LỖI slide {n}: {e!r}")
    print(f"\nKiểm xong 30 slide, {loi} lỗi.")
    return loi


if __name__ == "__main__":
    ts = sys.argv[1:]
    if ts == ["kiem"]:
        sys.exit(1 if kiem() else 0)
    if ts:
        for x in ts:
            slide(int(x))
        sys.exit()
    while True:
        try:
            x = input("\nGõ số slide rồi Enter (Enter trống để thoát): ").strip()
        except EOFError:
            break
        if not x:
            break
        if not x.isdigit():
            print("Chỉ gõ số, ví dụ 20.")
            continue
        try:
            slide(int(x))
        except (OSError, ValueError, KeyError) as e:
            print(f"Không mở được: {e}")
