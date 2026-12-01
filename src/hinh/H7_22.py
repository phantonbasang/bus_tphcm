"""H7.22 (AL4): 4 cặp vi phạm K4 tiêu biểu trên bản đồ (tọa độ trạm, không nền bản đồ tải về).

Đọc outputs/hinh/H7_22.csv (do src.danh_gia.al4_ca_dien_hinh ghi) và lịch chính; xuất outputs/hinh/H7_22.png.
Chặng xe vẽ qua các trạm dọc route pattern (nét liền), chặng đi bộ nét đứt; A cam, B xanh lá; ★ điểm đi, ■ điểm đến;
chấm xám là các trạm trong khung. Chạy: python -s -m src.hinh.H7_22
"""
from __future__ import annotations

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.danh_gia.e1_pareto import _lich
from src.du_lieu.lich_ngay import LICH_CHINH
from src.hinh import kieu_hinh  # đặt kiểu hình chung; đổi ký hiệu trước khi lưu
from src.hinh import mau_sac as ms
from src.tien_ich import OUTPUTS


def _duong(lich, chi_so, cac_chang: str):
    """Các đoạn (kinh độ, vĩ độ, loại) của một hành trình."""
    ra = []
    for c in json.loads(cac_chang):
        if c["loai"] == "xe":
            tram = lich.tuyen_tram[c["tuyen"]][c["vi_tri_len"]:c["vi_tri_xuong"] + 1]
        else:
            tram = [chi_so[c["tu"]], chi_so[c["den"]]]
        ra.append((lich.kinh_do[tram], lich.vi_do[tram], c["loai"], c.get("route_id", "")))
    return ra


def ve() -> None:
    d = pd.read_csv(OUTPUTS / "hinh" / "H7_22.csv")
    lich, _ = _lich(LICH_CHINH)
    chi_so = {str(m): i for i, m in enumerate(lich.ma_tram)}
    fig, truc = plt.subplots(2, 2, figsize=(11, 9.5))
    for ax, r in zip(truc.ravel(), d.itertuples()):
        da, db = _duong(lich, chi_so, r.cac_chang_A), _duong(lich, chi_so, r.cac_chang_B)
        xs = np.concatenate([x for x, _, _, _ in da + db])
        ys = np.concatenate([y for _, y, _, _ in da + db])
        le = 0.15 * max(xs.max() - xs.min(), ys.max() - ys.min(), 0.005)
        khung = (xs.min() - le, xs.max() + le, ys.min() - le, ys.max() + le)
        trong = ((lich.kinh_do >= khung[0]) & (lich.kinh_do <= khung[1]) & (lich.vi_do >= khung[2]) & (lich.vi_do <= khung[3]))
        ax.scatter(lich.kinh_do[trong], lich.vi_do[trong], s=3, color="0.8", zorder=0)
        for duong, mau, lech, nhan in [(da, ms.A, 0.0, "A"), (db, ms.B, 0.00012, "B")]:
            for k, (x, y, loai, rid) in enumerate(duong):
                ax.plot(x + lech, y + lech, color=mau, lw=2.4 if loai == "xe" else 1.4, ls="-" if loai == "xe" else "--",
                        zorder=2 if nhan == "B" else 1)
                if loai == "xe":
                    ax.annotate(rid, (x[len(x) // 2] + lech, y[len(y) // 2] + lech), fontsize=7, color=mau,
                                fontweight="bold", zorder=3)
        x0, y0 = da[0][0][0], da[0][1][0]
        x1, y1 = da[-1][0][-1], da[-1][1][-1]
        ax.plot(x0, y0, "*", ms=13, color="black", zorder=4)
        ax.plot(x1, y1, "s", ms=8, color="black", zorder=4)
        ax.set_xlim(khung[0], khung[1]); ax.set_ylim(khung[2], khung[3])
        ax.set_aspect(1 / np.cos(np.radians(10.8)))
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{r.ma_truy_van} ({r.tang}, {r.cua_so}): B bớt {r.W_A_tru_W_B} m đi bộ, thêm {r.K_B - r.K_A} lần chuyển",
                     fontsize=9)
        ax.text(0.01, 0.01, f"A: {r.tuyen_A} | K = {r.K_A}, W = {r.W_A} m, T = {r.T_A / 60:.1f} ph\n"
                f"B: {r.tuyen_B} | K = {r.K_B}, W = {r.W_B} m, T = {r.T_B / 60:.1f} ph".replace(".", ","),
                transform=ax.transAxes, fontsize=7.5, va="bottom", bbox=dict(fc="white", ec="0.7", alpha=0.9))
        from matplotlib.lines import Line2D
        ax.legend([Line2D([], [], color=ms.A, lw=2.4), Line2D([], [], color=ms.B, lw=2.4), Line2D([], [], color="0.3", ls="--")],
                  ["A", "B", "đi bộ"], fontsize=8, loc="upper right")
    fig.suptitle("Ca vi phạm K4 tiêu biểu: W_A, W_B nằm hai bên một ranh giới bậc 50 m (★ điểm đi, ■ điểm đến)", fontsize=11)
    fig.tight_layout()
    kieu_hinh.doi_ky_hieu(fig)
    fig.savefig(OUTPUTS / "hinh" / "H7_22.png", dpi=ms.DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    ve()
