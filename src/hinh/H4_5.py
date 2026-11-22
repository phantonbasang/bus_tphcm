"""H4.5: vì sao đo đi bộ theo đường phố: quãng đường phố so với đường thẳng giữa các cặp trạm.

Dữ liệu: data/processed/di_bo_giua_tram_duong_pho.parquet (A6; cặp trạm cách nhau ≤ 800 m đường thẳng). Bên trái: tán xạ mật
độ (hexbin) đường thẳng – đường phố, đường y = x; bên phải: histogram hệ số đường vòng = đường phố / đường thẳng.
Cặp không có đường phố trong giới hạn (inf) báo số lượng, không vẽ.
Chạy: python -s -m src.hinh.H4_5
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.hinh import kieu_hinh as kh
from src.tien_ich import GOC, ghi_so_lieu


def ve() -> None:
    d = pd.read_parquet(GOC / "data" / "processed" / "di_bo_giua_tram_duong_pho.parquet")
    co = d[np.isfinite(d["khoang_cach_m"]) & (d["khoang_cach_thang_m"] > 0)].copy()
    co["he_so_duong_vong"] = co["khoang_cach_m"] / co["khoang_cach_thang_m"]
    tv, p90 = float(co["he_so_duong_vong"].median()), float(co["he_so_duong_vong"].quantile(0.9))
    tren_500 = int(((co["khoang_cach_thang_m"] <= 500) & (co["khoang_cach_m"] > 500)).sum())
    trong_500 = int((co["khoang_cach_thang_m"] <= 500).sum())
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.6))
    hb = a1.hexbin(co["khoang_cach_thang_m"], co["khoang_cach_m"].clip(upper=2000), gridsize=60, bins="log", cmap="Blues",
                   mincnt=1)
    a1.plot([0, 800], [0, 800], color=kh.MAU_CHU, lw=1, ls="--", label="y = x")
    a1.axhline(500, color=kh.MAU_MO, lw=0.8, ls=":")
    a1.axvline(500, color=kh.MAU_MO, lw=0.8, ls=":")
    a1.set_xlabel("Đường thẳng (m)")
    a1.set_ylabel("Đường phố OSM (m, cắt ở 2.000)")
    a1.set_title("Đường phố luôn dài hơn đường thẳng", fontsize=10)
    a1.legend(fontsize=8, loc="upper left")
    fig.colorbar(hb, ax=a1, label="Số cặp (thang log)")
    a2.hist(co["he_so_duong_vong"].clip(upper=4), bins=np.linspace(1, 4, 61), color=kh.MAU_CHINH, alpha=0.75)
    hai = lambda v: f"{v:.2f}".replace(".", ",")
    a2.axvline(tv, color=kh.MAU_CHU, lw=1.2, label=f"trung vị {hai(tv)}")
    a2.axvline(p90, color=ms_do(), lw=1.2, ls="--", label=f"P90 {hai(p90)}")
    a2.set_xlabel("Hệ số đường vòng = đường phố / đường thẳng (cắt ở 4)")
    a2.set_ylabel("Số cặp trạm")
    a2.set_title(f"Trung vị {hai(tv)}: đi bộ thật dài hơn đường thẳng khoảng {round(100 * (tv - 1))}%", fontsize=10)
    a2.legend(fontsize=8)
    fig.suptitle(f"{kh.so(tren_500)}/{kh.so(trong_500)} cặp trạm trong 500 m đường thẳng lại quá 500 m khi đi theo đường phố",
                 fontweight="bold", x=0.01, ha="left")
    fig.tight_layout()
    fig.text(0.01, -0.02, f"{kh.so(len(co))} cặp trạm có đường phố; {kh.so(len(d) - len(co))} cặp không có đường phố trong giới hạn lưu (không vẽ). Dữ liệu A6.", fontsize=8, color=kh.MAU_MO)
    kh.luu(fig, "H4_5", co[["tram_1", "tram_2", "khoang_cach_thang_m", "khoang_cach_m", "he_so_duong_vong"]])
    ghi_so_lieu({"H4_5_he_so_duong_vong_trung_vi": round(tv, 3), "H4_5_he_so_duong_vong_p90": round(p90, 3),
                 "H4_5_so_cap": len(co), "H4_5_cap_trong_500_thang_qua_500_pho": tren_500, "H4_5_cap_trong_500_thang": trong_500})


def ms_do():
    from src.hinh import mau_sac
    return mau_sac.DO


if __name__ == "__main__":
    ve()
