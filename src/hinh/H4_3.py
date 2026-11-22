"""H4.3: số tuyến đang chạy theo giờ trong ngày, 5 đường cho 5 loại ngày.

Tuyến (route_id) đang chạy ở phút t nếu có ít nhất một chuyến của chính ngày đó đang trên đường (giờ chạy khỏi trạm đầu ≤ t ≤
giờ tới trạm cuối). Giải thích vì sao cửa sổ 21:00 có nhiều cặp không có hành trình.
Chạy: python -s -m src.hinh.H4_3
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.du_lieu.lich_ngay import DATA_PROCESSED, LICH_CHINH, NAM_LOAI_NGAY, LichChay
from src.hinh import kieu_hinh as kh
from src.tien_ich import ghi_so_lieu

PHUT = np.arange(0, 26 * 60 + 1, 5)


def so_tuyen_dang_chay(lich) -> np.ndarray:
    tuyen = {}
    for r in range(lich.so_tuyen):
        giu = lich.lech_ngay[r] == 0
        if not giu.any():
            continue
        rid = str(lich.tuyen_route_id[r])
        tuyen.setdefault(rid, []).append(np.column_stack([lich.gio_di[r][giu, 0], lich.gio_den[r][giu, -1]]) / 60)
    dem = np.zeros(len(PHUT), int)
    for k in tuyen.values():
        k = np.vstack(k)
        dem += ((k[:, [0]] <= PHUT[None, :]) & (k[:, [1]] >= PHUT[None, :])).any(axis=0)
    return dem


def ve() -> None:
    bang = pd.DataFrame({"phut": PHUT})
    for ngay in NAM_LOAI_NGAY:
        bang[ngay] = so_tuyen_dang_chay(LichChay.nap(DATA_PROCESSED / f"lich_chay_{ngay}.npz"))
    fig, ax = plt.subplots(figsize=(9, 4.5))
    for ngay in NAM_LOAI_NGAY:
        ax.plot(bang["phut"] / 60, bang[ngay], color=kh.NGAY_MAU[ngay], lw=2.2 if ngay == LICH_CHINH else 1.2,
                label=kh.NGAY_TEN[ngay])
    for c in (6.5, 9, 12, 17, 21):
        ax.axvspan(c - 0.5, c + 0.5, color=kh.MAU_LUOI, alpha=0.6, zorder=0)
    gio = lambda h: int(bang.loc[bang["phut"] == h * 60, LICH_CHINH].iloc[0])
    ax.set_xlim(3, 25)
    ax.set_xticks(range(4, 26, 2), [f"{h % 24:02d}:00" for h in range(4, 26, 2)])
    ax.set_xlabel("Giờ trong ngày (dải xám: 5 cửa sổ ± 30 phút của giao thức)")
    ax.set_ylabel("Số tuyến đang có xe chạy")
    ax.set_title(f"Sau 20:00 số tuyến chạy giảm nhanh: {gio(17)} tuyến lúc 17:00, {gio(21)} tuyến lúc 21:00, "
                 f"{gio(22)} tuyến lúc 22:00 ({LICH_CHINH})")
    ax.legend(fontsize=8, loc="lower center", ncol=5)
    kh.luu(fig, "H4_3", bang)
    ghi_so_lieu({f"H4_3_{n}_{h:02d}h": int(bang.loc[bang["phut"] == h * 60, n].iloc[0]) for n in NAM_LOAI_NGAY
                 for h in (6, 9, 12, 17, 21, 22)})


if __name__ == "__main__":
    ve()
