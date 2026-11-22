"""H4.6: ba cách nội suy giờ đến trạm giữa khác nhau bao nhiêu: ECDF độ lệch của cách A, B so với cách C (phút).

Cùng cách tính của A3 (noi_suy.so_sanh_cach): lệch = |tỷ lệ_x − tỷ lệ_C| × thời gian chạy trung vị của chiều. Kiểm: trung vị
trùng bảng A3_so_sanh_noi_suy. Đường dọc tại 1 và 3 phút.
Chạy: python -s -m src.hinh.H4_6
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.du_lieu.lam_sach import KHOA_CHIEU
from src.du_lieu.noi_suy import DATA_PROCESSED, THU_MUC_SACH, chon_pham_vi
from src.hinh import kieu_hinh as kh
from src.tien_ich import OUTPUTS, ghi_so_lieu

CACH = [("A (chia đều theo số trạm)", "ti_le_a", "#D55E00"), ("B (đường chim bay cộng dồn)", "ti_le_b", "#56B4E9")]


def lech() -> pd.DataFrame:
    b = {k: pd.read_parquet(THU_MUC_SACH / f"{k}.parquet") for k in ["tuyen", "chieu", "tram_theo_chieu", "lich", "chuyen"]}
    _, _, chuyen, _ = chon_pham_vi(b)
    dd = pd.read_parquet(DATA_PROCESSED / "diem_dung.parquet")
    tg = chuyen.groupby(KHOA_CHIEU)["thoi_gian_chay_phut"].median().rename("tg_trung_vi")
    s = dd.merge(tg, on=KHOA_CHIEU, how="inner")
    return pd.DataFrame({ten: ((s[cot] - s["ti_le_c"]) * s["tg_trung_vi"]).abs().to_numpy() for ten, cot, _ in CACH})


def ve() -> None:
    l = lech()
    a3 = pd.read_csv(OUTPUTS / "bang" / "A3_so_sanh_noi_suy.csv")
    for (ten, _, _), r in zip(CACH, a3.itertuples()):
        assert round(float(l[ten].median()), 2) == round(float(r.trung_vi_phut), 2), "Lệch với bảng A3"
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for ten, _, mau in CACH:
        x = np.sort(l[ten].to_numpy())
        ax.step(x, np.arange(1, len(x) + 1) / len(x), where="post", color=mau, lw=2,
                label=f"{ten}: trung vị {kh.so(float(np.median(x)))} phút")
    for v in (1, 3):
        ax.axvline(v, color=kh.MAU_MO, ls="--", lw=1)
    ax.set_xscale("symlog", linthresh=1)
    ax.set_xlim(0, 150)
    ax.set_xticks([0, 1, 2, 3, 5, 10, 30, 100], ["0", "1", "2", "3", "5", "10", "30", "100"])
    ax.set_xlabel("Lệch giờ đến trạm giữa so với cách C (phút, thang log từ 1)")
    ax.set_ylabel("Tỷ lệ lượt dừng có lệch ≤ x")
    a3p = {t: 100 * float((l[t] > 3).mean()) for t, _, _ in CACH}
    ax.set_title(f"Chia đều theo số trạm lệch nhiều: {kh.so(a3p[CACH[0][0]])}% lượt dừng lệch > 3 phút so với "
                 f"{kh.so(a3p[CACH[1][0]])}% của đường chim bay")
    ax.legend(fontsize=8, loc="center right")
    kh.ghi_chu(ax, f"n = {kh.so(len(l))} lượt dừng. Cách C (dọc đường đi của chiều) là cách dùng chính.")
    kh.luu(fig, "H4_6", l)
    ghi_so_lieu({"H4_6_A_lech_tren_3_phut_pt": round(a3p[CACH[0][0]], 1), "H4_6_B_lech_tren_3_phut_pt": round(a3p[CACH[1][0]], 1)})


if __name__ == "__main__":
    ve()
