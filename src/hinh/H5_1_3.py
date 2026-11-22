"""H5.1 và H5.3: một cặp minh họa (S2, lịch chính) cho Chương 5.

Chọn cặp tất định: trong các truy vấn có A ≠ B, F ≠ A, F ≠ B, tập Pareto 5–8 hành trình, lấy cặp có W_A − W_B gần trung vị
nhất (bằng nhau thì mã truy vấn nhỏ hơn).
H5.1: tập Pareto trên mặt phẳng (T phút, W m), hình dạng điểm theo K; vùng tô là Ω; đánh dấu F, A, B; vạch dọc T* và
T* + max(25%·T*, 15 phút).
H5.3: cùng cặp: với mỗi bộ (m, P) trên lưới m ∈ [1, 5] × P ∈ [0, 90] phút, phương án có chi phí tổng quát nhỏ nhất
(chọn trên P, như E8 không chặn); tô màu theo F, A, B hoặc phần tử khác của P; đánh dấu OTP (2; 10) và Madrid (2; 15).
Chạy: python -s -m src.hinh.H5_1_3
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap

from src.danh_gia import e3_fab, x1_e8
from src.danh_gia.e1_pareto import THU_MUC
from src.dinh_tuyen.chon import omega
from src.du_lieu.lich_ngay import LICH_CHINH
from src.hinh import kieu_hinh as kh
from src.hinh import mau_sac as ms
from src.tien_ich import ghi_so_lieu


def chon_cap(ten_mau: str = "S2") -> str:
    fab = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, LICH_CHINH))
    khac = lambda x, y: (fab[f"T_{x}"] != fab[f"T_{y}"]) | (fab[f"K_{x}"] != fab[f"K_{y}"]) | (fab[f"W_{x}"] != fab[f"W_{y}"])
    g = fab[~fab["a_trung_b"] & khac("F", "A") & khac("F", "B") & fab["so_pareto"].between(5, 8)].copy()
    tv = fab.loc[~fab["a_trung_b"], "chenh_W_A_B"].median()
    g["lech"] = (g["chenh_W_A_B"] - tv).abs()
    return g.sort_values(["lech", "ma_truy_van"], kind="mergesort").iloc[0]["ma_truy_van"]


def ve(ten_mau: str = "S2") -> None:
    dn, _ = e3_fab.doc_dinh_nghia()
    ma = chon_cap(ten_mau)
    q = next(x for x in x1_e8.doc(ten_mau, LICH_CHINH) if x["ma"] == ma)
    T, K, W = q["T"] / 60, q["K"], q["W"]
    om = omega(q["T"], dn)
    t_sao = q["T"].min() / 60
    gioi = t_sao + max(dn.noi * t_sao, dn.san_giay / 60)

    fig, ax = plt.subplots(figsize=(7.5, 4.8))
    ax.axvspan(t_sao, gioi, color=kh.MAU_LUOI, alpha=0.8, zorder=0, label="Ω (không chậm hơn T* quá mức nới)")
    hinh = {0: "o", 1: "s", 2: "^", 3: "D", 4: "v", 5: "P"}
    for k in sorted(set(K)):
        m = K == k
        ax.scatter(T[m], W[m], marker=hinh.get(int(k), "X"), s=60, facecolors="white", edgecolors=kh.MAU_CHU, zorder=2,
                   label=f"K = {int(k)} lần chuyển")
    for ten, mau in [("F", ms.F), ("A", ms.A), ("B", ms.B)]:
        i = q[ten]
        ax.scatter(T[i], W[i], marker=hinh.get(int(K[i]), "X"), s=160, color=mau, zorder=3, edgecolors=kh.MAU_CHU)
        ax.annotate(ten, (T[i], W[i]), xytext=(8, 6), textcoords="offset points", fontsize=12, fontweight="bold", color=mau)
    ax.axvline(t_sao, color=ms.F, ls="--", lw=1)
    ax.axvline(gioi, color=kh.MAU_MO, ls="--", lw=1)
    ax.text(t_sao, 1.01, "T* ", transform=ax.get_xaxis_transform(), ha="right", fontsize=8)
    ax.text(gioi, 1.01, " T* + max(25%·T*, 15 phút)", transform=ax.get_xaxis_transform(), ha="left", fontsize=8)
    ax.set_xlabel("T: thời gian đi (phút)")
    ax.set_ylabel("W: quãng đi bộ (m)")
    ax.set_title(f"F, A, B trong tập Pareto của một cặp ({ma}, {len(T)} hành trình)", pad=18)
    ax.legend(fontsize=7.5, loc="upper right")
    kh.luu(fig, "H5_1", pd.DataFrame({"T_phut": T, "K": K, "W_m": W, "trong_omega": om,
                                      "la": ["/".join(x for x in "FAB" if q[x] == i) for i in range(len(T))]}))

    m_luoi, p_luoi = np.linspace(1, 5, 201), np.linspace(0, 90, 181)
    mm, pp = np.meshgrid(m_luoi, p_luoi)
    j = x1_e8.chon_chi_phi(q, mm.ravel(), pp.ravel(), np.ones(len(T), bool)).reshape(mm.shape)
    ma_mau = np.select([j == q["F"], j == q["A"], j == q["B"]], [0, 1, 2], 3)
    fig, ax = plt.subplots(figsize=(7, 4.8))
    ax.pcolormesh(m_luoi, p_luoi, ma_mau, cmap=ListedColormap([ms.F, ms.A, ms.B, "#d9d8d3"]), vmin=-0.5, vmax=3.5,
                  shading="auto")
    for (m, p), ten, mau in [((2, 10), "OTP", "white"), ((2, 15), "Madrid", "black")]:
        ax.plot(m, p, "o", mfc="none", mec=mau, mew=2, ms=9)
        ax.annotate(ten, (m, p), xytext=(6, 4), textcoords="offset points", color=mau, fontsize=8)
    co = {t: bool((ma_mau == i).any()) for i, t in enumerate(["F", "A", "B", "khác"])}
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in [ms.F, ms.A, ms.B, "#d9d8d3"]],
              labels=["F", "A", "B", "phần tử khác của P"], fontsize=8, loc="upper right")
    ax.set_xlabel("m (hệ số đi bộ)")
    ax.set_ylabel("P (phút mỗi lần chuyển)")
    ax.set_title(f"Cùng cặp: bộ trọng số nào chọn ra phương án nào" + ("" if co["B"] else " (không bộ nào chọn ra B)"))
    fig.text(0.01, -0.03, f"{ma}. C = T + (m − 1)·W/v + P·K, chọn trên P. Vùng xám: hành trình Pareto khác F, A, B.", fontsize=8, color=kh.MAU_MO)
    kh.luu(fig, "H5_3", pd.DataFrame({"m": mm.ravel(), "P_phut": pp.ravel(), "chon": np.array(["F", "A", "B", "khác"])[ma_mau.ravel()]}))
    ghi_so_lieu({"H5_1_ma_truy_van": ma, "H5_3_B_co_vung": co["B"]})


if __name__ == "__main__":
    ve()
