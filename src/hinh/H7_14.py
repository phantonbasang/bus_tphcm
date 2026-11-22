"""H7.14 (X3): ở đâu B có ích: bản đồ lục giác H3 (độ phân giải 7), 2 bảng con: % A ≠ B; trung vị W_A − W_B. Ô < 10 truy vấn
tô xám. Ghi Moran's I. Kiểu bản đồ như kieu_hinh (không nền tải về; không vẽ Côn Đảo).
Đọc outputs/hinh/H7_14.csv và outputs/bang/X3_moran.csv (src.danh_gia.x3_khong_gian). Chạy: python -s -m src.hinh.H7_14
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.collections import PolyCollection

from src.danh_gia.e1_pareto import _lich
from src.du_lieu.lich_ngay import LICH_CHINH
from src.hinh import kieu_hinh as kh
from src.tien_ich import OUTPUTS


def ve() -> None:
    o = pd.read_csv(OUTPUTS / "hinh" / "H7_14.csv")
    m = pd.read_csv(OUTPUTS / "bang" / "X3_moran.csv")
    m = m[m["loai_ngay"] == LICH_CHINH].set_index("dai_luong")
    lich, _ = _lich(LICH_CHINH)
    dl = lich.vi_do > kh.VI_DO_CON_DAO
    da_giac = [np.array([[float(p.split(",")[1]), float(p.split(",")[0])] for p in s.split(";")]) for s in o["ranh_gioi"]]
    fig, truc = plt.subplots(1, 2, figsize=(13, 6.3))
    for ax, (cot, ten, cmap) in zip(truc, [("a_khac_b_pt", "% truy vấn có A ≠ B", "Blues"),
                                           ("trung_vi_W_A_tru_W_B", "Trung vị W_A − W_B (m)", "Greens")]):
        ax.scatter(lich.kinh_do[dl], lich.vi_do[dl], s=0.5, color="#d9d8d3", linewidths=0, zorder=0)
        du = o["du_n"].to_numpy() & o[cot].notna().to_numpy()
        ax.add_collection(PolyCollection([p for p, k in zip(da_giac, du) if not k], facecolors="#bdbcb7", edgecolors="white",
                                         linewidths=0.3, zorder=1))
        pc = PolyCollection([p for p, k in zip(da_giac, du) if k], array=o.loc[du, cot].to_numpy(), cmap=cmap,
                            edgecolors="white", linewidths=0.3, zorder=2)
        ax.add_collection(pc)
        fig.colorbar(pc, ax=ax, shrink=0.7, label=ten)
        r = m.loc[cot]
        ax.set_title(f"{ten}\nMoran's I = {r['moran_I']:.3f}, p (hoán vị) = {r['p_hoan_vi']:.2f}".replace(".", ","), fontsize=10)
        kh.truc_ban_do(ax)
        x = np.concatenate([p[:, 0] for p in da_giac]); y = np.concatenate([p[:, 1] for p in da_giac])
        ax.set_xlim(x.min() - 0.03, x.max() + 0.03); ax.set_ylim(y.min() - 0.03, y.max() + 0.03)
    fig.suptitle(f"Trong {int(o['du_n'].sum())} ô đủ dữ liệu (chủ yếu nội thành) không thấy cụm không gian của A ≠ B hay mức bớt "
                 "đi bộ của B", fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, 0.01, f"S1 + S2 gộp, lịch chính. Ô H3 độ phân giải 7 theo trạm đi; ô xám: < 10 truy vấn (không tính). Chấm nhạt: "
             "trạm. Phân tích khám phá.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    kh.luu(fig, "H7_14")


if __name__ == "__main__":
    ve()
