"""H7.15 (X4): đặc điểm nào làm A khác B: forest plot OR + KTC 95% (thang log, vạch OR = 1); bảng con hiệu chuẩn trên S2 và
AUC. Đọc outputs/hinh/H7_15.csv, H7_15_hieu_chuan.csv, outputs/bang/X4_danh_gia.csv (src.danh_gia.x4_hoi_quy).
Chạy: python -s -m src.hinh.H7_15
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.du_lieu.lich_ngay import LICH_CHINH
from src.hinh import kieu_hinh as kh
from src.tien_ich import OUTPUTS


def ve() -> None:
    d = pd.read_csv(OUTPUTS / "hinh" / "H7_15.csv")
    hc = pd.read_csv(OUTPUTS / "hinh" / "H7_15_hieu_chuan.csv")
    auc = pd.read_csv(OUTPUTS / "bang" / "X4_danh_gia.csv").set_index("loai_ngay").loc[LICH_CHINH, "AUC_S2"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [2.2, 1]})
    y = list(range(len(d)))[::-1]
    for yi, r in zip(y, d.itertuples()):
        co_y_nghia = r.OR_duoi_95 > 1 or r.OR_tren_95 < 1
        a1.errorbar(r.OR, yi, xerr=[[r.OR - r.OR_duoi_95], [r.OR_tren_95 - r.OR]], fmt="o",
                    color=kh.MAU_CHU if co_y_nghia else kh.MAU_MO, capsize=3)
    a1.axvline(1, color="#D55E00", ls="--", lw=1)
    a1.set_xscale("log")
    from matplotlib.ticker import FixedLocator, NullFormatter
    a1.xaxis.set_major_locator(FixedLocator([0.5, 0.7, 1, 1.5, 2, 3]))
    a1.xaxis.set_major_formatter(lambda v, _: f"{v:g}".replace(".", ","))
    a1.xaxis.set_minor_formatter(NullFormatter())
    a1.set_yticks(y, d["ten"], fontsize=8)
    a1.set_xlabel("OR (thang log); KTC 95%, sai số chuẩn theo cụm trạm đi")
    a1.set_title("Tỷ số chênh của A ≠ B (khớp trên S1)", fontsize=10)
    a1.grid(axis="y", visible=False)
    a2.plot([0.4, 1], [0.4, 1], color=kh.MAU_MO, ls="--", lw=1)
    a2.plot(hc["du_bao_tb"], hc["thuc_te_ty_le"], "o-", color=kh.MAU_CHU)
    a2.set_xlabel("Xác suất dự báo (trung bình nhóm)")
    a2.set_ylabel("Tỷ lệ A ≠ B thực tế")
    a2.set_title(f"Hiệu chuẩn trên S2 (10 nhóm); AUC = {auc:.3f}".replace(".", ","), fontsize=10)
    fig.suptitle("Nhiều tuyến quanh trạm đi, trạm đến thì A dễ khác B; trạm đi ở xã thì ít hơn; mô hình phân biệt yếu",
                 fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.03, "Điểm đậm: KTC 95% không chứa 1. Mô hình khớp trên S1, đánh giá trên S2 (lịch chính). Phân tích khám phá.",
             fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_15")


if __name__ == "__main__":
    ve()
