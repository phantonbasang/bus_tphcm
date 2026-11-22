"""AL2 (H7.20) và AL3 (H7.21): thời gian truy vấn theo kích thước tập Pareto; phân bố kích thước tập Pareto theo tầng.

S2 (E3, E4). H7.20: lịch chính; ms là thời gian McRAPTOR đo khi chạy song song ở E3 (chỉ để thấy xu hướng; số tốc độ báo
cáo lấy từ E7). H7.21: lịch chính; bảng AL3 tóm tắt đủ 5 lịch. Chạy: python -s -m src.hinh.H7_20_21
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.hinh import kieu_hinh as kh
from src.tien_ich import OUTPUTS, ghi_so_lieu

TANG = [("<5km", "#56B4E9"), ("5-15km", "#CC79A7"), (">15km", "#D55E00")]


def doc(ten_mau: str, ngay: str) -> pd.DataFrame:
    tv = pd.read_parquet(THU_MUC / e3_fab.ten_tep("truy_van", ten_mau, ngay))
    tg = pd.read_parquet(THU_MUC / e3_fab.ten_tep("thoi_gian", ten_mau, ngay))
    return tv.merge(tg[["ma_truy_van", "ms"]], on="ma_truy_van")


def ve(ten_mau: str = "S2") -> None:
    from src.du_lieu.lam_sach import _ghi_md
    d = doc(ten_mau, LICH_CHINH)
    co = d[d["co_hanh_trinh"]]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for t, mau in TANG:
        g = co[co["tang"] == t]
        ax.scatter(g["so_pareto"], g["ms"], s=8, alpha=0.5, color=mau, linewidths=0, label=f"{t} (n = {len(g)})")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("Kích thước tập Pareto (số hành trình, thang log)")
    ax.set_ylabel("Thời gian McRAPTOR đầy đủ (ms, thang log)")
    rho = float(co[["so_pareto", "ms"]].corr(method="spearman").iloc[0, 1])
    ax.set_title(f"Truy vấn chậm hơn khi tập Pareto lớn hơn và cặp xa hơn (Spearman ρ = {rho:.2f})".replace(".", ","))
    ax.legend(fontsize=8)
    kh.ghi_chu(ax, f"{ten_mau}, lịch chính. ms đo khi chạy song song (E3), chỉ để thấy xu hướng; tốc độ báo cáo ở E7.")
    kh.luu(fig, "H7_20", co[["ma_truy_van", "tang", "so_pareto", "so_vong", "so_nhan", "ms"]])

    fig, truc = plt.subplots(1, 3, figsize=(12, 3.6), sharey=True)
    bins = np.arange(0.5, co["so_pareto"].max() + 1.5, 1)
    for ax, (t, mau) in zip(truc, TANG):
        g = co[co["tang"] == t]["so_pareto"]
        ax.hist(g, bins=bins, color=mau, alpha=0.8)
        ax.axvline(g.median(), color=kh.MAU_CHU, lw=1.2)
        ax.set_title(f"{t}: trung vị {g.median():.0f}, lớn nhất {g.max()}", fontsize=10)
        ax.set_xlabel("Số hành trình trong tập Pareto")
    truc[0].set_ylabel("Số truy vấn")
    fig.suptitle("Tập Pareto thường nhỏ (vài hành trình) nhưng có đuôi dài ở cặp xa", fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.04, f"{ten_mau}, lịch chính, truy vấn có hành trình. Vạch: trung vị.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_21", co[["ma_truy_van", "tang", "so_pareto"]])

    tom = []
    for ngay in NAM_LOAI_NGAY:
        dn = doc(ten_mau, ngay)
        dn = dn[dn["co_hanh_trinh"]]
        for t, _ in TANG:
            g = dn[dn["tang"] == t]["so_pareto"]
            tom.append({"loai_ngay": ngay, "tang": t, "n": len(g), "trung_vi": float(g.median()),
                        "p90": float(np.percentile(g, 90)), "lon_nhat": int(g.max())})
    tom = pd.DataFrame(tom)
    tep = OUTPUTS / "bang" / "AL3_kich_thuoc_pareto.csv"
    tom.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(tom, tep.with_suffix(".md"), "AL3. Kích thước tập Pareto theo tầng, đủ 5 lịch", f"{ten_mau}, truy vấn có hành trình.")
    ghi_so_lieu({"AL2_spearman_pareto_ms": round(rho, 3),
                 **{f"AL3_{r.loai_ngay}_{r.tang}_trung_vi": r.trung_vi for r in tom.itertuples()}})


if __name__ == "__main__":
    ve()
