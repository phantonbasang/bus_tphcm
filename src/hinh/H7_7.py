"""H7.7: B bớt đi bộ bao nhiêu: phân bố W_A − W_B theo tầng (3 bảng con), vạch 50 m, ghi trung vị.

S2, lịch chính, mọi truy vấn có hành trình (cặp A = B có W_A − W_B = 0, ghi tỷ lệ). Chạy: python -s -m src.hinh.H7_7
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np

from src.danh_gia.f1_kiem_dinh import doc_fab
from src.du_lieu.lich_ngay import LICH_CHINH
from src.hinh import kieu_hinh as kh
from src.hinh import mau_sac as ms

TANG = ["<5km", "5-15km", ">15km"]


def ve(ten_mau: str = "S2") -> None:
    fab = doc_fab(ten_mau, LICH_CHINH)
    d = fab.assign(W_A_tru_W_B=fab["W_A"] - fab["W_B"])[["ma_truy_van", "tang", "a_trung_b", "W_A_tru_W_B"]]
    fig, truc = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
    bins = np.arange(0, d["W_A_tru_W_B"].max() + 51, 50)
    for ax, t in zip(truc, TANG):
        g = d[d["tang"] == t]
        khac = g[~g["a_trung_b"]]["W_A_tru_W_B"]
        ax.hist(khac, bins=bins, color=ms.B, alpha=0.8)
        ax.axvline(50, color=ms.DO, ls="--", lw=1)
        tv = float(khac.median())
        ax.axvline(tv, color=kh.MAU_CHU, lw=1.2)
        ax.set_title(f"{t}: trung vị {tv:.0f} m (A ≠ B)", fontsize=10)
        ax.set_xlabel("W_A − W_B (m)")
        ax.text(0.98, 0.95, f"n = {len(g)}; A = B: {kh.so(100 * float(g['a_trung_b'].mean()))}%", transform=ax.transAxes,
                ha="right", va="top", fontsize=8)
    truc[0].set_ylabel("Số truy vấn có A ≠ B")
    khac_all = d[~d["a_trung_b"]]["W_A_tru_W_B"]
    fig.suptitle(f"B bớt đi bộ ở mọi tầng: trung vị {khac_all.median():.0f} m trên các cặp A ≠ B; nhiều nhất ở cặp "
                 f"{d[~d['a_trung_b']].groupby('tang')['W_A_tru_W_B'].median().idxmax()}", fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.03, f"{ten_mau}, lịch chính. Vạch đứt: 50 m (ngưỡng của K4); vạch liền: trung vị.", fontsize=8,
             color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_7", d)


if __name__ == "__main__":
    ve()
