"""H7.9 (X1): ECDF của trọng số hòa vốn P* (phút mỗi lần chuyển), m = 2 (chính), 1,5 và 3 (phụ).

Đọc outputs/hinh/H7_9.csv (do src.danh_gia.x1_e8 ghi); xuất outputs/hinh/H7_9.png. Dải tham chiếu theo kế hoạch luận văn:
OTP mặc định 10 phút; Madrid 15,2–17,7 phút; Currie 5–50 phút. Người có mức ngại chuyển tuyến P < P* thì B rẻ hơn A.
Chạy: python -s -m src.hinh.H7_9
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.hinh import kieu_hinh  # đặt kiểu hình chung; đổi ký hiệu trước khi lưu
from src.hinh import mau_sac as ms
from src.tien_ich import OUTPUTS


def ve() -> None:
    d = pd.read_csv(OUTPUTS / "hinh" / "H7_9.csv")
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.axvspan(5, 50, color="0.92", zorder=0, label="Currie: 5–50 phút")
    ax.axvspan(15.2, 17.7, color=ms.A, alpha=0.25, zorder=1, label="Madrid: 15,2–17,7 phút")
    ax.axvline(10, color=ms.DO, ls="--", lw=1.3, label="OTP mặc định: 10 phút")
    for m, kieu, rong in [(2.0, "-", 2.2), (1.5, ":", 1.3), (3.0, "--", 1.3)]:
        s = np.sort(d[f"P_sao_m{m:g}_phut"].dropna().to_numpy())
        ax.step(s, np.arange(1, len(s) + 1) / len(s), where="post", color=ms.B, ls=kieu, lw=rong,
                label=f"P*, m = {m:g}".replace(".", ",") + (" (chính)" if m == 2 else ""))
    s2 = d["P_sao_m2_phut"].dropna()
    ax.set_xlim(-30, 60)
    ax.set_ylim(0, 1)
    ax.set_xlabel("P* (phút mỗi lần chuyển)")
    ax.set_ylabel("Tỷ lệ cặp có P* ≤ x")
    ax.set_title(f"Trọng số hòa vốn: B rẻ hơn A khi mức ngại chuyển tuyến < P* (n = {len(s2)} cặp)", fontsize=10)
    ax.text(0.99, 0.04, f"m = 2: P* > 10 phút: {100 * (s2 > 10).mean():.1f}%; > 15 phút: {100 * (s2 > 15).mean():.1f}%; "
            f"P* < 0: {100 * (s2 < 0).mean():.1f}%".replace(".", ","), transform=ax.transAxes, ha="right", fontsize=8)
    ax.legend(fontsize=7.5, loc="upper left")
    fig.tight_layout()
    kieu_hinh.doi_ky_hieu(fig)
    fig.savefig(OUTPUTS / "hinh" / "H7_9.png", dpi=ms.DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    ve()
