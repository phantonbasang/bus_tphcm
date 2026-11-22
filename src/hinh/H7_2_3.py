"""H7.2 (ECDF thời gian truy vấn 11 thuật toán, thang log, vạch 300 ms và 1 s) và H7.3 (biểu đồ chênh lệch tới hạn: thứ hạng
trung bình; nối các thuật toán không khác biệt theo Wilcoxon + Holm). Đọc outputs/hinh/H7_2.csv, H7_3.csv, H7_3_cap.csv
(src.danh_gia.f7_toc_do). Chạy: python -s -m src.hinh.H7_2_3
"""
from __future__ import annotations

import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.danh_gia.f7_toc_do import TEN
from src.hinh import kieu_hinh as kh
from src.hinh import mau_sac as ms
from src.tien_ich import OUTPUTS

MAU = {"ung_dung": ms.F, "raptor": "#000000", "gan_dung_100m": "#56B4E9", "mcraptor_gioi_han": "#0072B2",
       "mcraptor_day_du": "#CC79A7", "dijkstra_lop": "#7F7F7F", "dijkstra_nhan": "#D55E00", "dijkstra_nhan_gioi_han": "#E69F00",
       "cp_phat_30": "#009E73", "cp_di_bo_4": "#9ACD32", "ung_vien": "#8B4513"}
KIEU = {"mcraptor_gioi_han": "--", "dijkstra_nhan_gioi_han": "--", "cp_di_bo_4": "--"}


def ve() -> None:
    d = pd.read_csv(OUTPUTS / "hinh" / "H7_2.csv")
    p50 = d.groupby("thuat_toan")["ms"].median().sort_values()
    fig, ax = plt.subplots(figsize=(9, 5))
    for ma in p50.index:
        x = np.sort(d[d["thuat_toan"] == ma]["ms"].to_numpy())
        ax.step(x, np.arange(1, len(x) + 1) / len(x), where="post", color=MAU[ma], ls=KIEU.get(ma, "-"),
                lw=2.6 if ma == "ung_dung" else 1.3, label=f"{TEN[ma]} (P50 {np.median(x):.0f} ms)")
    for v, t in [(300, "300 ms"), (1000, "1 s")]:
        ax.axvline(v, color=kh.MAU_MO, ls=":", lw=1)
        ax.text(v, 1.01, t, transform=ax.get_xaxis_transform(), ha="center", fontsize=8)
    ax.set_xscale("log")
    ax.set_xlabel("Thời gian một truy vấn (ms, thang log)")
    ax.set_ylabel("Tỷ lệ truy vấn có thời gian ≤ x")
    u = d[d["thuat_toan"] == "ung_dung"]["ms"]
    ax.set_title(f"Bản ứng dụng: trung vị {u.median():.0f} ms, {kh.so(100 * float((u < 300).mean()))}% truy vấn dưới 300 ms", pad=16)
    ax.legend(fontsize=6.8, loc="lower right")
    fig.text(0.01, -0.03, "260 truy vấn do_toc_do, lịch chính; trung vị 3 lần đo; tuần tự, một tiến trình.", fontsize=8, color=kh.MAU_MO)
    kh.luu(fig, "H7_2")

    hang = pd.read_csv(OUTPUTS / "hinh" / "H7_3.csv").set_index("thuat_toan")["hang_trung_binh"].sort_values()
    cap = pd.read_csv(OUTPUTS / "hinh" / "H7_3_cap.csv")
    khong_khac = {frozenset((r.a, r.b)) for r in cap.itertuples() if r.p_holm >= 0.05}
    thu_tu = list(hang.index)
    nhom = []
    for i in range(len(thu_tu)):
        j = i
        while j + 1 < len(thu_tu) and all(frozenset((thu_tu[a], thu_tu[b])) in khong_khac
                                          for a in range(i, j + 2) for b in range(a + 1, j + 2)):
            j += 1
        if j > i and not any(s <= i and j <= e for s, e in nhom):
            nhom.append((i, j))
    fig, ax = plt.subplots(figsize=(10, 2.9))
    ax.set_xlim(0.5, len(thu_tu) + 0.5)
    ax.set_ylim(-len(thu_tu) / 2 * 0.55 - 0.9, 0.6)
    ax.axhline(0, color=kh.MAU_CHU, lw=1)
    for k in range(1, len(thu_tu) + 1):
        ax.plot([k, k], [0, 0.15], color=kh.MAU_CHU, lw=1)
        ax.text(k, 0.3, str(k), ha="center", fontsize=8)
    for i, ma in enumerate(thu_tu):
        r = hang[ma]
        trai = i < len(thu_tu) / 2
        y = -(i if trai else len(thu_tu) - 1 - i) * 0.55 - 0.6
        x_chu = 0.6 if trai else len(thu_tu) + 0.4
        ax.plot([r, r, x_chu], [0, y, y], color=MAU[ma], lw=1.2)
        ax.text(x_chu + (-0.05 if trai else 0.05), y, f"{TEN[ma]} ({r:.2f})".replace(".", ","), ha="right" if trai else "left",
                va="center", fontsize=7.5, color=MAU[ma], fontweight="bold" if ma == "ung_dung" else "normal")
    for n_, (i, j) in enumerate(nhom):
        y = -0.25 - 0.12 * n_
        ax.plot([hang[thu_tu[i]] - 0.05, hang[thu_tu[j]] + 0.05], [y, y], color=kh.MAU_CHU, lw=3)
    ax.axis("off")
    from src.tien_ich import OUTPUTS as _O
    import json as _j
    sl = _j.loads((_O / "so_lieu.json").read_text(encoding="utf-8"))
    p = sl["F7_friedman_p"]
    ghi = (f"Friedman: χ² = {sl['F7_friedman_chi2']:.1f}, p {'< 0,001' if p < 0.001 else '= ' + format(p, '.3g')}, "
           f"N = 260, k = 11; Kendall W = {sl['F7_kendall_w']:.3f}. Lịch chính.").replace(".", ",", 2)
    ax.set_title("Thứ hạng tốc độ trung bình (1 = nhanh nhất); vạch đậm nối các thuật toán không khác biệt (Wilcoxon + Holm)",
                 fontsize=10)
    fig.text(0.01, 0.01, ghi, fontsize=8, color=kh.MAU_MO)
    kh.luu(fig, "H7_3")


if __name__ == "__main__":
    ve()
