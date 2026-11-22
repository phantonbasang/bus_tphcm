"""H7.19: K1, K2, K4 theo khung giờ xuất phát (lịch chính), điểm + KTC 95%. Phân tích khám phá.

Đọc outputs/hinh/H7_19.csv (src.danh_gia.f5_theo_ngay). Chạy: python -s -m src.hinh.H7_19
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.hinh import kieu_hinh as kh
from src.tien_ich import OUTPUTS


def ve() -> None:
    u = pd.read_csv(OUTPUTS / "hinh" / "H7_19.csv")
    fig, truc = plt.subplots(1, 3, figsize=(12, 3.8))
    for ax, (c, lo, hi, nhan, nguong) in zip(truc, [("k1_pt", "k1_duoi", "k1_tren", "K1: % A ≠ B", 50),
                                                    ("k2_m", "k2_duoi", "k2_tren", "K2: trung vị W_A − W_B (m)", 200),
                                                    ("k4_pt", "k4_duoi", "k4_tren", "K4: % vi phạm", 5)]):
        ax.errorbar(range(len(u)), u[c], yerr=[u[c] - u[lo], u[hi] - u[c]], fmt="o", color=kh.MAU_CHU, capsize=4)
        ax.axhline(nguong, color="#D55E00", ls="--", lw=1)
        ax.set_xticks(range(len(u)), [f"{w}\n(n = {n})" for w, n in zip(u["cua_so"], u["n"])], fontsize=8)
        ax.set_title(nhan, fontsize=10)
        ax.grid(axis="x", visible=False)
    thap = u.loc[u["k1_pt"].idxmin()]
    khac = u.drop(index=u["k1_pt"].idxmin())
    fig.suptitle(f"A khác B ít hơn ở khung {thap['cua_so']} ({kh.so(float(thap['k1_pt']))}% so với "
                 f"{kh.so(float(khac['k1_pt'].min()))}–{kh.so(float(khac['k1_pt'].max()))}% các khung khác; n = {int(thap['n'])})",
                 fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.05, "S2, lịch chính. Thanh: KTC 95% (Clopper–Pearson; trung vị: thống kê thứ tự); vạch đứt: ngưỡng của "
             "giả thuyết. Phân tích khám phá.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_19")


if __name__ == "__main__":
    ve()
