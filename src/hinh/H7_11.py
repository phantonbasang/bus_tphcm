"""H7.11 (E8): bản đồ nhiệt % cặp mà chi phí tổng quát cho kết quả đạt bậc đi bộ của B, theo (m, P).

Đọc outputs/hinh/H7_11.csv (lưới mịn 50 × 50, do src.danh_gia.x1_e8 ghi); xuất outputs/hinh/H7_11.png. Hai bảng con: không
chặn (chọn trên P), có chặn (chọn trên Ω). Đánh dấu OTP mặc định (m = 2, P = 10) và Madrid (m = 2, P = 15).
Chạy: python -s -m src.hinh.H7_11
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.hinh import kieu_hinh  # đặt kiểu hình chung; đổi ký hiệu trước khi lưu
from src.hinh import mau_sac as ms
from src.tien_ich import OUTPUTS


def ve() -> None:
    d = pd.read_csv(OUTPUTS / "hinh" / "H7_11.csv")
    fig, truc = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
    for ax, bt in zip(truc, ["không chặn", "có chặn"]):
        g = d[d["bien_the"] == bt].pivot(index="P_phut", columns="m", values="dat_bac_di_bo_B_pt")
        hm = ax.pcolormesh(g.columns, g.index, g.to_numpy(), cmap="viridis", vmin=0, vmax=100, shading="auto")
        ax.plot([2], [10], "o", ms=8, mfc="none", mec="white", mew=2)
        ax.annotate("OTP", (2, 10), (2.3, 4), color="white", fontsize=8)
        ax.plot([2], [15], "s", ms=8, mfc="none", mec=ms.A, mew=2)
        ax.annotate("Madrid", (2, 15), (2.3, 18), color=ms.A, fontsize=8)
        ax.set_title(f"Chi phí tổng quát, {bt}", fontsize=10)
        ax.set_xlabel("m (hệ số đi bộ)")
    truc[0].set_ylabel("P (phút mỗi lần chuyển)")
    fig.colorbar(hm, ax=truc, label="% cặp đạt bậc đi bộ của B")
    kieu_hinh.doi_ky_hieu(fig)
    fig.savefig(OUTPUTS / "hinh" / "H7_11.png", dpi=ms.DPI, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    ve()
