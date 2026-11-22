"""H7.12: kết luận có giữ qua các ngày: K1 và trung vị W_A − W_B theo 5 loại ngày, điểm + KTC 95% (khối đầy đủ).

Đọc outputs/hinh/H7_12.csv và outputs/bang/F5_theo_ngay.csv (src.danh_gia.f5_theo_ngay). Phân tích khám phá.
Chạy: python -s -m src.hinh.H7_12
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.hinh import kieu_hinh as kh
from src.tien_ich import OUTPUTS


def ve() -> None:
    u = pd.read_csv(OUTPUTS / "hinh" / "H7_12.csv")
    kd = pd.read_csv(OUTPUTS / "bang" / "F5_theo_ngay.csv", dtype={"p": str})
    p = lambda ct, pk: kd[(kd["chi_so"] == ct) & (kd["phep_kiem"].str.startswith(pk))]["p"].iloc[0]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
    x = range(len(u))
    for ax, (c, lo, hi, nhan, nguong) in zip((a1, a2), [("k1_pt", "k1_duoi", "k1_tren", "K1: % A ≠ B", 50),
                                                        ("k2_m", "k2_duoi", "k2_tren", "K2: trung vị W_A − W_B (m)", 200)]):
        for i, r in u.iterrows():
            mau = kh.NGAY_MAU[r["loai_ngay"]]
            ax.errorbar(i, r[c], yerr=[[r[c] - r[lo]], [r[hi] - r[c]]], fmt="o", color=mau, capsize=4, ms=7)
        ax.axhline(nguong, color="#D55E00", ls="--", lw=1)
        ax.set_xticks(list(x), [kh.NGAY_TEN[n] for n in u["loai_ngay"]], fontsize=8)
        ax.set_ylabel(nhan)
        ax.grid(axis="x", visible=False)
    a1.set_title(f"K1 (Cochran's Q: p = {p('A ≠ B', 'Cochran')})", fontsize=10)
    a2.set_title(f"K2 (Friedman: p = {p('W_A − W_B', 'Friedman')})", fontsize=10)
    fig.suptitle("Kết quả gần như không đổi giữa 5 loại ngày", fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.03, f"S2, {int(u['n'].iloc[0])} truy vấn có hành trình ở cả 5 lịch. Thanh: KTC 95%; vạch đứt: ngưỡng của "
             "giả thuyết. Phân tích khám phá: p chỉ là số mô tả.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_12")


if __name__ == "__main__":
    ve()
