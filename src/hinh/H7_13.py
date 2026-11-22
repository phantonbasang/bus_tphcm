"""H7.13: kết luận có giữ khi đổi tham số: forest plot K1, K2, K4 qua 13 cấu hình (E5), lịch chính; hàng gốc in đậm;
vạch ngưỡng. Đọc outputs/hinh/H7_13.csv (src.danh_gia.e5_do_nhay). Chạy: python -s -m src.hinh.H7_13
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.du_lieu.lich_ngay import LICH_CHINH
from src.hinh import kieu_hinh as kh
from src.tien_ich import OUTPUTS


def ve() -> None:
    d = pd.read_csv(OUTPUTS / "hinh" / "H7_13.csv")
    d = d[d["loai_ngay"] == LICH_CHINH].sort_values("cau_hinh").reset_index(drop=True)
    fig, truc = plt.subplots(1, 3, figsize=(12, 5.2), sharey=True)
    y = list(range(len(d)))[::-1]
    for ax, (c, lo, hi, ten, nguong) in zip(truc, [("k1_pt", "k1_duoi", "k1_tren", "K1: % A ≠ B", 50),
                                                   ("k2_m", "k2_duoi", "k2_tren", "K2: trung vị W_A − W_B (m)", 200),
                                                   ("k4_pt", "k4_duoi", "k4_tren", "K4: % vi phạm", 5)]):
        for yi, r in zip(y, d.itertuples()):
            goc = r.cau_hinh == 0
            ax.errorbar(getattr(r, c), yi, xerr=[[getattr(r, c) - getattr(r, lo)], [getattr(r, hi) - getattr(r, c)]],
                        fmt="s" if goc else "o", color=kh.MAU_CHU if goc else kh.MAU_MO, ms=7 if goc else 5, capsize=3)
        ax.axvline(nguong, color="#D55E00", ls="--", lw=1)
        ax.set_title(ten, fontsize=10)
        ax.grid(axis="y", visible=False)
    truc[0].set_yticks(y, [f"{r.cau_hinh}. {r.mo_ta}" for r in d.itertuples()], fontsize=8)
    for lbl in truc[0].get_yticklabels():
        if lbl.get_text().startswith("0."):
            lbl.set_fontweight("bold")
    fig.suptitle(f"Đổi tham số: K1 luôn trên 50% (thấp nhất {kh.so(float(d['k1_pt'].min()))}%); K2 nhạy nhất với bán kính đi bộ",
                 fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.03, "Mẫu do_nhay (300 truy vấn S2, mỗi tầng 100), lịch chính. Thanh: KTC 95%; vạch đứt: ngưỡng của giả "
             "thuyết. Hàng 0 (đậm): cấu hình gốc. Phân tích khám phá.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_13")


if __name__ == "__main__":
    ve()
