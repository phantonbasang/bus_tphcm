"""H7.10 (X1): theo tầng, % A, B là điểm Pareto có hỗ trợ / không hỗ trợ, kèm KTC 95% (Clopper–Pearson).

Đọc outputs/hinh/H7_10.csv (do src.danh_gia.x1_e8 ghi); xuất outputs/hinh/H7_10.png. Không hỗ trợ: không bộ trọng số dương
nào chọn ra phương án đó (Marler và Arora 2004: tổng có trọng số chỉ tìm được điểm có hỗ trợ).
Chạy: python -s -m src.hinh.H7_10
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
    d = pd.read_csv(OUTPUTS / "hinh" / "H7_10.csv")
    tang = list(dict.fromkeys(d["tang"]))
    x = np.arange(len(tang))
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for lech, pa, mau in [(-0.2, "A", ms.A), (0.2, "B", ms.B)]:
        g = d[d["phuong_an"] == pa].set_index("tang").loc[tang]
        khong = g["khong_ho_tro_pt"].to_numpy()
        ax.bar(x + lech, 100 - khong, 0.38, color=mau, alpha=0.45, label=f"{pa} có hỗ trợ")
        ax.bar(x + lech, khong, 0.38, bottom=100 - khong, color=mau, hatch="///", edgecolor="black", lw=0.5,
               label=f"{pa} không hỗ trợ")
        ktc = np.array([[float(v) for v in s.split("–")] for s in g["ktc95"]])
        ax.errorbar(x + lech, 100 - khong, yerr=[ktc[:, 1] - khong, khong - ktc[:, 0]], fmt="none", ecolor="black",
                    capsize=3, lw=1)
        for xi, k in zip(x + lech, khong):
            ax.text(xi, 101, f"{k:.1f}%".replace(".", ","), ha="center", fontsize=7.5)
    ax.set_xticks(x, [f"{t}\n(n = {int(d[d['tang'] == t]['n'].iloc[0])})" for t in tang])
    ax.set_ylim(80, 104)
    ax.set_ylabel("% phương án (trục cắt từ 80%)")
    ax.set_title("A, B là điểm Pareto có / không có hỗ trợ (số trên cột: % không hỗ trợ; vạch: KTC 95%)", fontsize=10)
    ax.legend(fontsize=7.5, ncol=2, loc="lower left")
    fig.tight_layout()
    kieu_hinh.doi_ky_hieu(fig)
    fig.savefig(OUTPUTS / "hinh" / "H7_10.png", dpi=ms.DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    ve()
