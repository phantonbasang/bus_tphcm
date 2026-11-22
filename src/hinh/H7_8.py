"""H7.8: đổi lại B mất gì: chênh lệch ghép cặp của A và B so với F trên T (phút), K, W (m); hộp + điểm mờ; kèm r.

S2, lịch chính, mọi truy vấn có hành trình. r rank-biserial lấy từ outputs/bang/F6_so_ghep.csv (cùng dữ liệu).
Chạy: python -s -m src.hinh.H7_8
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.danh_gia.f1_kiem_dinh import doc_fab
from src.du_lieu.lich_ngay import LICH_CHINH
from src.hinh import kieu_hinh as kh
from src.hinh import mau_sac as ms
from src.tien_ich import OUTPUTS

TIEU_CHI = [("T", "ΔT so với F (phút)", 1 / 60), ("K", "ΔK so với F (lần chuyển)", 1.0), ("W", "ΔW so với F (m)", 1.0)]


def ve(ten_mau: str = "S2") -> None:
    fab = doc_fab(ten_mau, LICH_CHINH)
    f6 = pd.read_csv(OUTPUTS / "bang" / "F6_so_ghep.csv")
    rng = np.random.default_rng(0)   # chỉ để rải điểm theo chiều ngang cho dễ nhìn, không ảnh hưởng số liệu
    fig, truc = plt.subplots(1, 3, figsize=(12, 4.2))
    du = []
    for ax, (tc, nhan, he) in zip(truc, TIEU_CHI):
        for i, (pa, mau) in enumerate([("A", ms.A), ("B", ms.B)]):
            d = (fab[f"{tc}_{pa}"] - fab[f"{tc}_F"]).to_numpy(dtype=float) * he
            du.append(pd.DataFrame({"ma_truy_van": fab["ma_truy_van"], "tieu_chi": tc, "phuong_an": pa, "chenh_so_voi_F": d}))
            ax.scatter(i + rng.uniform(-0.18, 0.18, len(d)), d, s=3, color=mau, alpha=0.15, linewidths=0)
            ax.boxplot([d], positions=[i], widths=0.5, showfliers=False, patch_artist=True,
                       boxprops=dict(facecolor="none", edgecolor=kh.MAU_CHU), medianprops=dict(color=kh.MAU_CHU, lw=2))
            r = f6[(f6["so_sanh"] == f"{pa} − F") & (f6["tieu_chi"] == tc)]["rank_biserial_r"].iloc[0]
            ax.text(i, 1.01, f"r = {r:.2f}".replace(".", ","), transform=ax.get_xaxis_transform(), ha="center", fontsize=8)
        ax.axhline(0, color=ms.F, lw=1)
        ax.set_xticks([0, 1], ["A − F", "B − F"])
        ax.set_ylabel(nhan)
        ax.grid(axis="x", visible=False)
    truc[0].set_ylim(-2, np.percentile(du[0]["chenh_so_voi_F"].tolist() + du[1]["chenh_so_voi_F"].tolist(), 99.5))
    g = lambda ss, tc, c: float(f6[(f6["so_sanh"] == ss) & (f6["tieu_chi"] == tc)][c].iloc[0])
    fig.suptitle(f"A ít chuyển hơn F ở {kh.so(g('A − F', 'K', 'ty_le_am_pt'))}% truy vấn, chậm thêm trung bình "
                 f"{kh.so(g('A − F', 'T', 'trung_binh_chenh'))} phút;\nB ít đi bộ hơn F ở {kh.so(g('B − F', 'W', 'ty_le_am_pt'))}% "
                 f"(trung vị {g('B − F', 'W', 'trung_vi_chenh'):.0f} m), chậm thêm trung vị {kh.so(g('B − F', 'T', 'trung_vi_chenh'))} phút",
                 fontweight="bold", x=0.01, ha="left", y=1.08)
    fig.text(0.01, -0.03, f"{ten_mau}, lịch chính, n = {len(fab)}. Đường xanh: bằng F. r: rank-biserial ghép cặp (Bảng 7.5). "
             "Trục ΔT cắt ở phân vị 99,5%.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_8", pd.concat(du, ignore_index=True))


if __name__ == "__main__":
    ve()
