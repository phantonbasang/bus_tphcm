"""Kiểu hình chung của luận văn (bỏ viền trên, phải; lưới mờ; tiêu đề đậm căn trái nói kết luận) và hàm vẽ bản đồ.

Bản đồ: không dùng nền tải từ mạng (quy tắc 9: không tải dữ liệu bản đồ mới); vẽ thẳng theo kinh độ, vĩ độ với tỷ lệ trục
1/cos(10,8°), lưới mờ; trạm Côn Đảo (vĩ độ < 9,5°) không vẽ để bản đồ không bị co lại, ghi chú ở góc dưới trái.
Màu F, A, B cố định theo mau_sac.py (Okabe–Ito). Màu 5 loại ngày cố định ở NGAY_MAU.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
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
            for n, t in zip(NAM_LOAI_NGAY, ["Thứ Hai", "Thứ Tư", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"])}
THU_MUC = OUTPUTS / "hinh"


def dat_kieu() -> None:
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": ms.DPI, "font.size": 10,
        "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MAU_MO, "axes.labelcolor": MAU_CHU,
        "xtick.color": MAU_MO, "ytick.color": MAU_MO, "axes.grid": True, "grid.color": MAU_LUOI, "grid.linewidth": 0.6,
        "axes.axisbelow": True, "axes.titleweight": "bold", "axes.titlelocation": "left",
    })


def luu(fig, ma: str, du_lieu=None) -> None:
    """Lưu PNG 300 dpi và (nếu có) CSV dữ liệu vẽ vào outputs/hinh/<mã>.{png,csv}; ghi mã băm CSV."""
    THU_MUC.mkdir(parents=True, exist_ok=True)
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
