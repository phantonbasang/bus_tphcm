"""H4.8: mẫu khác quần thể thế nào: phân bố khoảng cách đường chim bay của quần thể tham chiếu (1 triệu cặp) so với S1, S2.

Quần thể: mau_phu.khoang_cach_quan_the (hạt giống 20261201, như giao thức); S1, S2: cột khoang_cach_m của mẫu. Mật độ trên
trục log; vạch 5 và 15 km (ranh giới tầng). Lý do cần trọng số hậu phân tầng: mẫu chia đều 3 tầng, quần thể dồn về > 15 km.
Chạy: python -s -m src.hinh.H4_8
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.du_lieu.lich_ngay import DATA_PROCESSED, LICH_CHINH, LichChay
from src.hinh import kieu_hinh as kh
from src.mau.mau_phu import khoang_cach_quan_the
from src.mau.sinh_mau import TANG, THU_MUC_MAU


def ve() -> None:
    lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{LICH_CHINH}.npz")   # giao thức: quần thể rút trên lịch thứ Tư
    qt, _ = khoang_cach_quan_the(lich)
    s1 = pd.read_csv(THU_MUC_MAU / "truy_van_S1.csv")["khoang_cach_m"].to_numpy()
    s2 = pd.read_csv(THU_MUC_MAU / "truy_van_S2.csv")["khoang_cach_m"].to_numpy()
    bins = np.logspace(np.log10(1), np.log10(max(qt.max(), s1.max(), s2.max()) / 1000), 50)
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    ax.hist(qt / 1000, bins=bins, density=True, color=kh.MAU_MO, alpha=0.45, label=f"Quần thể tham chiếu (n = {kh.so(len(qt))})")
    ax.hist(s1 / 1000, bins=bins, density=True, histtype="step", lw=1.8, color="#56B4E9", label=f"S1 (n = {kh.so(len(s1))})")
    ax.hist(s2 / 1000, bins=bins, density=True, histtype="step", lw=1.8, color="#000000", label=f"S2 (n = {kh.so(len(s2))})")
    for v in (5, 15):
        ax.axvline(v, color="#D55E00", ls="--", lw=1)
    ax.set_xscale("log")
    ax.set_xticks([1, 2, 5, 10, 15, 20, 50, 100], ["1", "2", "5", "10", "15", "20", "50", "100"])
    ax.set_xlabel("Khoảng cách đường chim bay giữa trạm đi và trạm đến (km, thang log)")
    ax.set_ylabel("Mật độ")
    ty = [float(((qt >= lo) & (qt < hi)).mean()) for _, lo, hi in TANG]
    ax.set_title(f"Mẫu chia đều 3 tầng, quần thể thì {kh.so(100 * ty[2])}% cặp xa hơn 15 km: cần trọng số hậu phân tầng")
    ax.legend(fontsize=8, loc="upper right")
    fig.text(0.01, -0.03, "Vạch đứt: ranh giới tầng 5 km và 15 km. Cặp gần hơn 1 km bị loại khỏi quần thể nghiên cứu.", fontsize=8, color=kh.MAU_MO)
    dem = pd.DataFrame({"khoang_km_tu": bins[:-1], "khoang_km_den": bins[1:],
                        "quan_the": np.histogram(qt / 1000, bins)[0], "S1": np.histogram(s1 / 1000, bins)[0],
                        "S2": np.histogram(s2 / 1000, bins)[0]})
    kh.luu(fig, "H4_8", dem)


if __name__ == "__main__":
    ve()
