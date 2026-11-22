"""H7.1: sơ đồ luồng mẫu S2: số truy vấn có và không có hành trình theo tầng × cửa sổ giờ (lịch chính).

Đọc outputs/bang/F1_mau_so.csv (src.danh_gia.f1_kiem_dinh). Chạy: python -s -m src.hinh.H7_1
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.hinh import kieu_hinh as kh
from src.tien_ich import OUTPUTS


def ve() -> None:
    d = pd.read_csv(OUTPUTS / "bang" / "F1_mau_so.csv")
    tong = d[d["tang"] == "Tổng"].iloc[0]
    d = d[d["tang"] != "Tổng"]
    tang = list(dict.fromkeys(d["tang"]))
    fig, truc = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
    for ax, t in zip(truc, tang):
        g = d[d["tang"] == t]
        x = np.arange(len(g))
        ax.bar(x, g["co_hanh_trinh"], color=kh.MAU_CHINH, alpha=0.8, label="có hành trình")
        ax.bar(x, g["khong_hanh_trinh"], bottom=g["co_hanh_trinh"], color="#D55E00", alpha=0.8, label="không có hành trình")
        for xi, k in zip(x, g["khong_hanh_trinh"]):
            if k:
                ax.text(xi, 81, str(int(k)), ha="center", fontsize=8, color="#D55E00")
        ax.set_xticks(x, g["cua_so"])
        ax.set_title(f"{t}: {int(g['co_hanh_trinh'].sum())}/{int(g['so_truy_van'].sum())} có hành trình", fontsize=10)
        ax.set_ylim(0, 88)
        ax.grid(axis="x", visible=False)
    truc[0].set_ylabel("Số truy vấn (80 mỗi ô)")
    truc[0].legend(fontsize=8, loc="lower left")
    fig.suptitle(f"S2: {int(tong['so_truy_van'])} truy vấn → {int(tong['co_hanh_trinh'])} có hành trình (mẫu số chung); "
                 f"{int(tong['khong_hanh_trinh'])} không có, gần hết ở khung 21:00 và cặp xa", fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.04, "Lịch chính. Số màu cam trên cột: số truy vấn không có hành trình.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_1", d)


if __name__ == "__main__":
    ve()
