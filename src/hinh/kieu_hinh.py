"""Kiểu hình chung của luận văn (bỏ viền trên, phải; lưới mờ; tiêu đề đậm căn trái nói kết luận) và hàm vẽ bản đồ.

Bản đồ: không dùng nền tải từ mạng (quy tắc 9: không tải dữ liệu bản đồ mới); vẽ thẳng theo kinh độ, vĩ độ với tỷ lệ trục
1/cos(10,8°), lưới mờ; trạm Côn Đảo (vĩ độ < 9,5°) không vẽ để bản đồ không bị co lại, ghi chú ở góc dưới trái.
Màu F, A, B cố định theo mau_sac.py (Okabe–Ito). Màu 5 loại ngày cố định ở NGAY_MAU.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import re

import numpy as np

from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.hinh import mau_sac as ms
from src.tien_ich import OUTPUTS, ghi_bang_bam

MAU_CHU = "#0b0b0b"
MAU_MO = "#898781"
MAU_LUOI = "#e6e5e1"
MAU_CHINH = ms.F
VI_DO_CON_DAO = 9.5
# Theo thứ tự NAM_LOAI_NGAY (T2, T4, T6, T7, CN); lịch chính đánh dấu "(chính)"
NGAY_MAU = dict(zip(NAM_LOAI_NGAY, ["#56B4E9", "#000000", "#CC79A7", "#D55E00", "#7F7F7F"]))
NGAY_TEN = {n: t + (" (chính)" if n == LICH_CHINH else "")
            for n, t in zip(NAM_LOAI_NGAY, ["Thứ Hai", "Thứ Ba–Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"])}
THU_MUC = OUTPUTS / "hinh"


def dat_kieu() -> None:
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": ms.DPI, "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MAU_MO, "axes.labelcolor": MAU_CHU,
        "xtick.color": MAU_MO, "ytick.color": MAU_MO, "axes.grid": True, "grid.color": MAU_LUOI, "grid.linewidth": 0.6,
        "axes.axisbelow": True, "axes.titleweight": "bold", "axes.titlelocation": "left",
    })


# Chữ hiển thị trên hình: đổi ký hiệu ngắn (mã bước, mã mẫu, mã giả thuyết, mã lịch, F/A/B) sang tên đầy đủ.
# Chỉ đổi chữ khi lưu ảnh; dữ liệu vẽ (CSV) và kết quả không đổi.
_CUM = [
    ("S1 (mẫu chỉnh tham số)", "Mẫu chọn định nghĩa"), ("Mẫu chỉnh tham số S1", "Mẫu chọn định nghĩa"),
    ("mẫu S1", "mẫu chọn định nghĩa"), ("mẫu S2", "mẫu kiểm định"), ("Dữ liệu A6.", ""), ("\nA=B ", "\ntrùng "),
    ("A (chia đều theo số trạm)", "Cách A (chia đều theo số trạm)"),
    ("B (đường chim bay cộng dồn)", "Cách B (đường chim bay cộng dồn)"), (" tuyến, T4)", " tuyến)"),
    ("A trùng B", "hai phương án trùng"), ("k4 (%)", "Vi phạm Giả thuyết 3 (%)"), ("(k4 > 5%", "(vi phạm > 5%"),
    ("K1: % A ≠ B", "Giả thuyết 1: % khác nhau"), ("K2: trung vị W_A − W_B (m)", "Giả thuyết 2: bớt đi bộ (m)"),
    ("K4: % vi phạm", "Giả thuyết 3: % vi phạm"), (" m (A ≠ B)", " m"), ("A − F", "Ít chuyển tuyến\n− Nhanh nhất"),
    ("B − F", "Ít đi bộ\n− Nhanh nhất"), ("B − A", "Ít đi bộ\n− Ít chuyển tuyến"),
    ("Trọng số hòa vốn: B rẻ hơn A khi mức ngại chuyển tuyến < P*", "Trọng số hòa vốn P*: Ít đi bộ đáng chọn khi phạt mỗi lần chuyển < P*"),
    ("A, B là điểm Pareto có / không có hỗ trợ", "Điểm Pareto có / không có hỗ trợ"),
    ("Mẫu mo_phong_tre", "Mẫu mô phỏng"), ("truy vấn do_toc_do", "truy vấn của mẫu đo tốc độ"),
    ("route pattern FIFO", "nhóm chuyến vào trước ra trước"), ("K1, K2, K4 (Holm);", "3 giả thuyết (Holm);"),
    ("S2 × 5 lịch; ", "Mẫu kiểm định, 5 lịch:\n"), ("→ F, A, B", "→ ba phương án"),
    ("chờ E11", "chưa có số đo thực địa"), ("kịch bản hiệu chỉnh thực địa: chưa có số đo thực địa", "chưa có kịch bản hiệu chỉnh thực địa"),
    (" (E3)", ""), ("(E3)", ""), ("ở E7", "ở phần đo tốc độ"), ("AL3. ", ""), ("Lệch với bảng A3", "Lệch theo bảng nội suy"),
    ("Mẫu do_nhay", "Mẫu độ nhạy"), ("X1, E8, AL4…", "hòa vốn, chi phí tổng quát, ca vi phạm…"),
    ("B1_noi25_san15_h50_c1", "B1 (nới 25%, sàn 15 phút, h = 50 m, c = 1)"),
    ("Kiểm định tầng 1", "Kiểm định ba giả thuyết chính"), ("mẫu chỉnh tham số", "mẫu chọn định nghĩa"),
    ("Mẫu chỉnh tham số", "Mẫu chọn định nghĩa"), (" (chỉnh)", ""), (" (xác nhận)", ""),
]
_MA = [("K1", "Giả thuyết 1"), ("K2", "Giả thuyết 2"), ("K4", "Giả thuyết 3"), ("H-R1", "giả thuyết phụ"),
       ("S1", "mẫu chọn định nghĩa"), ("S2", "mẫu kiểm định"), ("M0", "mẫu kiểm thuật toán"),
       ("T2", "thứ Hai"), ("T4", "thứ Ba–Năm"), ("T6", "thứ Sáu"), ("T7", "thứ Bảy"), ("CN", "Chủ nhật"),
       ("k1", "tỷ lệ khác nhau"), ("k4", "vi phạm Giả thuyết 3"), ("F", "Nhanh nhất"), ("A", "Ít chuyển tuyến"), ("B", "Ít đi bộ")]
_RE_MA = re.compile(r"(?<!Cách )(?<!cách )(?<![\w$\\_^])(" + "|".join(re.escape(m) for m, _ in _MA) + r")(?![\w_$])")


def doi_chu(chu: str) -> str:
    """Đổi ký hiệu ngắn trong một chuỗi; bỏ qua phần công thức $...$."""
    if not chu:
        return chu
    chu = re.sub(r"\s*\(S[12]_\d{4}\)", "", chu)          # mã truy vấn trong ngoặc
    chu = re.sub(r"S[12]_\d{4}[.,]?\s*", "", chu)            # mã truy vấn đứng riêng
    for cu, moi in _CUM:
        chu = chu.replace(cu, moi)
    ten = dict(_MA)
    phan = re.split(r"(\$[^$]*\$)", chu)
    for i, ph in enumerate(phan):
        if ph.startswith("$"):
            continue
        phan[i] = _RE_MA.sub(lambda m: ten[m.group(1)], ph)
    ra = "".join(phan)
    # ký hiệu đứng đầu chuỗi (S2, T4…) thành chữ thường sau khi đổi thì viết hoa lại chữ cái đầu
    if chu[:1].isupper() and ra[:1].islower():
        ra = ra[0].upper() + ra[1:]
    return ra


def doi_ky_hieu(fig) -> None:
    """Áp doi_chu cho mọi chữ trên hình: tiêu đề, nhãn trục, chú giải, ghi chú, nhãn vạch chia."""
    from matplotlib.text import Text
    fig.canvas.draw()
    for ax in fig.axes:
        for truc in (ax.xaxis, ax.yaxis):
            cu = [t.get_text() for t in truc.get_ticklabels()]
            moi = [doi_chu(t) for t in cu]
            if moi != cu:
                truc.set_ticks(truc.get_ticklocs())
                truc.set_ticklabels(moi)
    for t in fig.findobj(Text):
        c = t.get_text()
        m = doi_chu(c)
        if m != c:
            t.set_text(m)


def luu(fig, ma: str, du_lieu=None) -> None:
    """Lưu PNG 300 dpi và (nếu có) CSV dữ liệu vẽ vào outputs/hinh/<mã>.{png,csv}; ghi mã băm CSV."""
    THU_MUC.mkdir(parents=True, exist_ok=True)
    doi_ky_hieu(fig)
    fig.savefig(THU_MUC / f"{ma}.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    if du_lieu is not None:
        du_lieu.to_csv(THU_MUC / f"{ma}.csv", index=False, encoding="utf-8")
        ghi_bang_bam([THU_MUC / f"{ma}.csv"], ghi_chu=f"{ma} dữ liệu vẽ")


def truc_ban_do(ax) -> None:
    """Trục kinh độ, vĩ độ đúng tỷ lệ quanh 10,8° N."""
    ax.set_aspect(1 / np.cos(np.radians(10.8)))
    ax.ticklabel_format(useOffset=False)
    ax.set_xlabel("Kinh độ")
    ax.set_ylabel("Vĩ độ")


def ghi_chu(ax, chu: str) -> None:
    ax.annotate(chu, (0.01, 0.01), xycoords="axes fraction", fontsize=8, color=MAU_MO)


def so(x) -> str:
    """Số kiểu Việt Nam: 5.870; 12,3."""
    if isinstance(x, (int, np.integer)):
        return f"{int(x):,}".replace(",", ".")
    return f"{x:,.1f}".replace(",", "#").replace(".", ",").replace("#", ".")


dat_kieu()
