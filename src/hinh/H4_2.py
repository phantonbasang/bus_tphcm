"""H4.2: giãn cách chuyến theo tuyến và khung giờ, đủ 5 loại ngày.

Giãn cách của một tuyến (route_id, hướng) trong một khung giờ = trung vị khoảng cách giữa các lượt xuất bến liên tiếp (giờ
xe chạy khỏi trạm đầu của route pattern) có giờ xuất bến trong mốc ± 60 phút; cần ít nhất 2 lượt. Năm mốc là năm cửa sổ
giờ của giao thức (06:30, 09:00, 12:00, 17:00, 21:00). Chỉ chuyến của chính ngày đó (bỏ chuyến hôm trước, hôm sau).
Chạy: python -s -m src.hinh.H4_2
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.du_lieu.lich_ngay import DATA_PROCESSED, LICH_CHINH, NAM_LOAI_NGAY, LichChay
from src.hinh import kieu_hinh as kh
from src.tien_ich import ghi_so_lieu

MOC = {"06:30": 6.5 * 3600, "09:00": 9 * 3600, "12:00": 12 * 3600, "17:00": 17 * 3600, "21:00": 21 * 3600}
NUA = 3600


def xuat_ben(lich) -> pd.DataFrame:
    """Mỗi lượt xuất bến: (route_id, hướng, giờ xuất bến) của chuyến trong ngày."""
    ra = []
    for r in range(lich.so_tuyen):
        giu = lich.lech_ngay[r] == 0
        ra.append(pd.DataFrame({"route_id": str(lich.tuyen_route_id[r]), "huong": int(lich.tuyen_huong[r]),
                                "gio": lich.gio_di[r][giu, 0].astype(np.int64)}))
    return pd.concat(ra, ignore_index=True)


def gian_cach(lich) -> pd.DataFrame:
    xb = xuat_ben(lich)
    ra = []
    for (rid, h), g in xb.groupby(["route_id", "huong"]):
        t = np.sort(g["gio"].to_numpy())
        for ten, c in MOC.items():
            x = t[(t >= c - NUA) & (t <= c + NUA)]
            if len(x) >= 2:
                ra.append({"route_id": rid, "huong": h, "khung_gio": ten, "gian_cach_phut": float(np.median(np.diff(x))) / 60})
    return pd.DataFrame(ra)


def ve() -> None:
    bang = []
    for ngay in NAM_LOAI_NGAY:
        lich = LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz")
        bang.append(gian_cach(lich).assign(loai_ngay=ngay))
    bang = pd.concat(bang, ignore_index=True)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    w = 0.15
    for j, ngay in enumerate(NAM_LOAI_NGAY):
        du = [bang[(bang["loai_ngay"] == ngay) & (bang["khung_gio"] == k)]["gian_cach_phut"].to_numpy() for k in MOC]
        vt = np.arange(len(MOC)) + (j - 2) * w
        bp = ax.boxplot(du, positions=vt, widths=w * 0.85, patch_artist=True, showfliers=False, manage_ticks=False)
        for p in bp["boxes"]:
            p.set(facecolor=kh.NGAY_MAU[ngay], alpha=0.35, edgecolor=kh.NGAY_MAU[ngay])
        for k in ("medians", "whiskers", "caps"):
            for l in bp[k]:
                l.set(color=kh.NGAY_MAU[ngay])
        ax.plot([], [], color=kh.NGAY_MAU[ngay], lw=6, alpha=0.5, label=kh.NGAY_TEN[ngay])
    t4 = bang[bang["loai_ngay"] == LICH_CHINH]
    ax.set_xticks(range(len(MOC)), [f"{k}\n({t4[t4['khung_gio'] == k]['route_id'].nunique()} tuyến, {LICH_CHINH})" for k in MOC])
    ax.set_yscale("log")
    from matplotlib.ticker import FixedLocator, NullFormatter
    ax.yaxis.set_major_locator(FixedLocator([4, 5, 10, 15, 20, 30, 40, 60]))
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:g}")
    ax.yaxis.set_minor_formatter(NullFormatter())
    ax.set_ylabel("Giãn cách chuyến (phút, thang log)")
    tv = t4.groupby("khung_gio")["gian_cach_phut"].median()
    ax.set_title("Xe dày nhất giờ cao điểm, thưa hơn giữa ngày và buổi tối; 5 loại ngày gần như như nhau\n"
                 f"Giãn cách trung vị ({LICH_CHINH}): " + "; ".join(f"{k}: {kh.so(float(tv[k]))} phút" for k in MOC))
    ax.legend(fontsize=8, ncol=5, loc="upper left")
    kh.ghi_chu(ax, "Hộp: tuyến × hướng có ≥ 2 lượt xuất bến trong mốc ± 60 phút; không vẽ điểm ngoại lai.")
    tom = bang.groupby(["loai_ngay", "khung_gio"])["gian_cach_phut"].agg(["size", "median"]).reset_index()
    kh.luu(fig, "H4_2", bang)
    ghi_so_lieu({f"H4_2_{r.loai_ngay}_{r.khung_gio.replace(':', '')}_trung_vi_phut": round(float(r.median), 1)
                 for r in tom.itertuples()})


if __name__ == "__main__":
    ve()
