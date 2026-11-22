"""H4.4: các loại ngày khác thứ Tư ở tuyến nào: bảng nhiệt số chuyến lệch so với thứ Tư.

Số chuyến của chính ngày theo route_id (cùng hàm của A7: lich_ngay.chuyen_theo_tuyen). Hàng: tuyến có số chuyến khác thứ Tư ở
ít nhất một loại ngày; cột: 5 loại ngày; màu: số chuyến của ngày − số chuyến thứ Tư. Bảng số: A7_so_voi_thu_tu.
Chạy: python -s -m src.hinh.H4_4
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.du_lieu.lich_ngay import CAC_NGAY, LICH_CHINH, NAM_LOAI_NGAY, chuyen_theo_tuyen, doc_gtfs
from src.hinh import kieu_hinh as kh
from src.tien_ich import GOC


def ve() -> None:
    gtfs = doc_gtfs()
    ten = pd.read_csv(GOC / "data" / "gtfs" / "routes.txt", dtype=str).set_index("route_id")["route_short_name"]
    so = pd.DataFrame({n: chuyen_theo_tuyen(gtfs, CAC_NGAY[n]) for n in NAM_LOAI_NGAY}).fillna(0).astype(int)
    lech = so.sub(so[LICH_CHINH], axis=0)
    lech = lech[(lech != 0).any(axis=1)]
    lech = lech.loc[lech.abs().sum(axis=1).sort_values(ascending=False, kind="mergesort").index]
    lim = int(lech.abs().to_numpy().max())
    fig, ax = plt.subplots(figsize=(6, 0.28 * len(lech) + 1.6))
    hm = ax.imshow(lech.to_numpy(), cmap="RdBu_r", vmin=-lim, vmax=lim, aspect="auto")
    for i in range(lech.shape[0]):
        for j in range(lech.shape[1]):
            v = int(lech.iat[i, j])
            nghi_ca_ngay = v != 0 and so.loc[lech.index[i], NAM_LOAI_NGAY[j]] == 0
            if v:
                ax.text(j, i, f"{v:+d}" + (" (nghỉ)" if nghi_ca_ngay else ""), ha="center", va="center", fontsize=7,
                        color="white" if abs(v) > lim * 0.6 else kh.MAU_CHU)
    ax.set_xticks(range(len(NAM_LOAI_NGAY)), [kh.NGAY_TEN[n] for n in NAM_LOAI_NGAY], fontsize=8)
    ax.set_yticks(range(len(lech)), [f"Tuyến {ten.get(r, r)}" for r in lech.index], fontsize=7)
    ax.grid(False)
    nghi = {n: int(((so[LICH_CHINH] > 0) & (so[n] == 0)).sum()) for n in NAM_LOAI_NGAY}
    ten_ngay = {n: kh.NGAY_TEN[n].replace(" (chính)", "") for n in NAM_LOAI_NGAY}
    nghi_txt = ", ".join(f"{nghi[n]} tuyến nghỉ {ten_ngay[n]}" for n in NAM_LOAI_NGAY if nghi[n])
    ax.set_title(f"Cuối tuần khác thứ Tư nhiều nhất: {len(lech)} tuyến có số chuyến lệch,
"
                 f"{nghi_txt} (ô ghi \"nghỉ\")", fontsize=10)
    fig.colorbar(hm, ax=ax, label="Số chuyến lệch so với thứ Tư", shrink=0.6)
    du = lech.reset_index().rename(columns={"index": "route_id"})
    du.insert(1, "so_hieu", [ten.get(r, r) for r in lech.index])
    kh.luu(fig, "H4_4", du)


if __name__ == "__main__":
    ve()
