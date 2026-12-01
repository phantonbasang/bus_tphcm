"""H7.6: ba giả thuyết tầng 1 (K1, K2, K4): ước lượng điểm, cận một phía 98,33% và ngưỡng.

Đọc outputs/bang/F1_kiem_dinh_tang_1.csv (do src.danh_gia.f1_kiem_dinh ghi); xuất outputs/hinh/H7_6.png (300 dpi) và
outputs/hinh/H7_6.csv (dữ liệu vẽ). Chạy: python -s -m src.hinh.H7_6
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.hinh import kieu_hinh  # đặt kiểu hình chung; đổi ký hiệu trước khi lưu
from src.hinh import mau_sac as ms
from src.tien_ich import OUTPUTS, ghi_bang_bam


def ve() -> None:
    k = pd.read_csv(OUTPUTS / "bang" / "F1_kiem_dinh_tang_1.csv")
    du_lieu = k[["gia_thuyet", "uoc_luong", "can_9833", "loai_can", "nguong", "don_vi", "ket_luan", "n"]]
    thu_muc = OUTPUTS / "hinh"
    thu_muc.mkdir(parents=True, exist_ok=True)
    du_lieu.to_csv(thu_muc / "H7_6.csv", index=False, encoding="utf-8")

    fig, truc = plt.subplots(1, 3, figsize=(10, 3.2))
    for ax, r in zip(truc, du_lieu.itertuples()):
        lo, hi = (r.can_9833, r.uoc_luong) if r.loai_can == "dưới" else (r.uoc_luong, r.can_9833)
        ax.plot([lo, hi], [0, 0], color=ms.XAM, lw=3, solid_capstyle="butt")
        ax.plot([r.can_9833], [0], marker="|", ms=18, mew=2, color=ms.XAM)
        ax.plot([r.uoc_luong], [0], "o", color="black", ms=7)
        ax.axvline(r.nguong, color=ms.DO, ls="--", lw=1.5)
        mui = "→" if r.loai_can == "dưới" else "←"
        ax.set_title(f"{r.gia_thuyet}: {r.ket_luan}", fontsize=11)
        ax.set_yticks([])
        ax.set_xlabel(f"{r.don_vi}  (cận {r.loai_can} 98,33% {mui}; ngưỡng nét đứt)", fontsize=8)
        xs = [lo, hi, r.nguong]
        rong = max(xs) - min(xs) or 1
        ax.set_xlim(min(xs) - 0.3 * rong, max(xs) + 0.3 * rong)
        ax.text(r.uoc_luong, 0.02, f"{r.uoc_luong:.1f}" if r.don_vi == "%" else f"{r.uoc_luong:.0f}", ha="center",
                va="bottom", fontsize=8, transform=ax.get_xaxis_transform())
    fig.suptitle(f"Kiểm định tầng 1 trên S2, lịch chính (n = {int(du_lieu.iloc[0].n)} truy vấn)", fontsize=11)
    fig.tight_layout()
    kieu_hinh.doi_ky_hieu(fig)
    fig.savefig(thu_muc / "H7_6.png", dpi=ms.DPI)
    plt.close(fig)
    ghi_bang_bam([thu_muc / "H7_6.csv"], ghi_chu="H7.6 dữ liệu vẽ")


if __name__ == "__main__":
    ve()
