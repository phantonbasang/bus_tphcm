"""H7.16 (X2): phương án nào dễ lỡ nối: (a) tỷ lệ lỡ nối theo kịch bản σ, F, A, B, KTC 95%; (b) ECDF độ trễ so với kế hoạch
ở σ = 3 phút. Kịch bản hiệu chỉnh từ thực địa chờ E11 (ghi rõ trên hình). Đọc outputs/hinh/H7_16.csv,
outputs/thuc_nghiem/X2_tre_sigma3.parquet (src.danh_gia.x2_mo_phong). Chạy: python -s -m src.hinh.H7_16
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.danh_gia.e1_pareto import THU_MUC
from src.du_lieu.lich_ngay import LICH_CHINH
from src.hinh import kieu_hinh as kh
from src.hinh import mau_sac as ms
from src.tien_ich import OUTPUTS

KB = [("sigma_1", "σ = 1 phút"), ("sigma_3", "σ = 3 phút"), ("sigma_5", "σ = 5 phút"), ("cao_diem", "Cao điểm\n(σ = 3 × 1,5)")]
MAU = {"F": ms.F, "A": ms.A, "B": ms.B}


def ve() -> None:
    d = pd.read_csv(OUTPUTS / "hinh" / "H7_16.csv")
    d = d[d["loai_ngay"] == LICH_CHINH]
    tre = pd.read_parquet(THU_MUC / "X2_tre_sigma3.parquet")
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6))
    for j, pa in enumerate("FAB"):
        g = d[d["phuong_an"] == pa].set_index("kich_ban").loc[[k for k, _ in KB]]
        x = np.arange(len(KB)) + (j - 1) * 0.18
        a1.errorbar(x, g["p_lo_noi_tb_pt"], yerr=[g["p_lo_noi_tb_pt"] - g["ktc95_duoi_pt"], g["ktc95_tren_pt"] - g["p_lo_noi_tb_pt"]],
                    fmt="o", color=MAU[pa], capsize=3, label=pa)
    a1.set_xticks(range(len(KB)), [t for _, t in KB], fontsize=8)
    a1.set_ylabel("Tỷ lệ lỡ nối trung bình theo cặp (%)")
    a1.set_title("(a) Tỷ lệ lỡ nối theo kịch bản trễ", fontsize=10)
    a1.legend(fontsize=8)
    a1.grid(axis="x", visible=False)
    for pa in "FAB":
        x = np.sort(tre[tre["phuong_an"] == pa]["tre_giay"].dropna().to_numpy() / 60)
        a2.step(x, np.arange(1, len(x) + 1) / len(x), where="post", color=MAU[pa], lw=2, label=pa)
    a2.set_xlim(-5, 40)
    a2.axvline(0, color=kh.MAU_MO, lw=0.8)
    a2.set_xlabel("Độ trễ so với kế hoạch (phút)")
    a2.set_ylabel("Tỷ lệ ≤ x")
    a2.set_title("(b) Độ trễ ở σ = 3 phút (kịch bản hiệu chỉnh thực địa: chờ E11)", fontsize=10)
    a2.legend(fontsize=8)
    g3 = d[d["kich_ban"] == "sigma_3"].set_index("phuong_an")["p_lo_noi_tb_pt"]
    fig.suptitle(f"A ít lỡ nối nhất: ở σ = 3 phút {kh.so(float(g3['A']))}% so với {kh.so(float(g3['F']))}% của F và "
                 f"{kh.so(float(g3['B']))}% của B", fontweight="bold", x=0.01, ha="left")
    fig.text(0.01, -0.03, f"Mẫu mo_phong_tre ({int(d['n_cap'].iloc[0])} truy vấn S2), lịch chính, 200 lịch nhiễu mỗi kịch bản, số "
             "ngẫu nhiên chung cho F, A, B. Các σ là giả định; KTC bootstrap 95% theo cặp.", fontsize=8, color=kh.MAU_MO)
    fig.tight_layout()
    kh.luu(fig, "H7_16")


if __name__ == "__main__":
    ve()
