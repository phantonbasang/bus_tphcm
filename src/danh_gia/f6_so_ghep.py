"""F6 (Bảng 7.5; H7.7, H7.8): so ghép F, A, B trên T, K, W (mô tả, không thuộc giả thuyết tầng 1, 2).

Trên các truy vấn có hành trình của S2. Ba cặp so (A − F, B − F, B − A) × ba tiêu chí (T phút, K, W mét) = 9 phép so:
kiểm định Wilcoxon dấu hạng hai phía (bỏ cặp chênh 0 và báo số lượng), hệ số rank-biserial ghép cặp
r = (R⁺ − R⁻)/(R⁺ + R⁻) (Kerby 2014), trung vị chênh lệch; p hiệu chỉnh Holm trên 9 phép so. Lịch chính T4; bốn lịch còn lại
cùng bảng (khám phá).
Chạy: python -s -m src.danh_gia.f6_so_ghep S2
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy import stats

from src.danh_gia.f1_kiem_dinh import doc_fab, holm
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import OUTPUTS, ghi_so_lieu

CAP = [("A", "F"), ("B", "F"), ("B", "A")]
TIEU_CHI = [("T", "phút", 1 / 60), ("K", "lần chuyển", 1.0), ("W", "m", 1.0)]


def rank_biserial(d: np.ndarray) -> float:
    """r ghép cặp = (R⁺ − R⁻)/(R⁺ + R⁻) trên các chênh lệch khác 0."""
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = stats.rankdata(np.abs(d))
    return float((r[d > 0].sum() - r[d < 0].sum()) / r.sum())


def so_ghep(fab: pd.DataFrame) -> pd.DataFrame:
    dong = []
    for x, y in CAP:
        for tc, dv, he in TIEU_CHI:
            d = (fab[f"{tc}_{x}"] - fab[f"{tc}_{y}"]).to_numpy(dtype=float) * he
            khac0 = d[d != 0]
            p = float(stats.wilcoxon(khac0).pvalue) if len(khac0) else 1.0
            dong.append({"so_sanh": f"{x} − {y}", "tieu_chi": tc, "don_vi": dv, "n": len(d), "so_cap_bang_0": int((d == 0).sum()),
                         "trung_vi_chenh": float(np.median(d)), "trung_binh_chenh": float(d.mean()),
                         "ty_le_duong_pt": 100 * float((d > 0).mean()), "ty_le_am_pt": 100 * float((d < 0).mean()),
                         "rank_biserial_r": rank_biserial(d), "p_goc": p})
    b = pd.DataFrame(dong)
    b["p_holm"] = holm(b["p_goc"].tolist())
    return b


def chay(ten_mau: str = "S2") -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    from src.danh_gia.f1_kiem_dinh import _dinh_dang_p
    tat_ca = []
    for ngay in NAM_LOAI_NGAY:
        b = so_ghep(doc_fab(ten_mau, ngay)).assign(loai_ngay=ngay)
        tat_ca.append(b)
    tat_ca = pd.concat(tat_ca, ignore_index=True)
    chinh = tat_ca[tat_ca["loai_ngay"] == LICH_CHINH].drop(columns="loai_ngay")
    hien = chinh.copy()
    for c in ["trung_vi_chenh", "trung_binh_chenh", "ty_le_duong_pt", "ty_le_am_pt"]:
        hien[c] = hien[c].round(1)
    hien["rank_biserial_r"] = hien["rank_biserial_r"].round(3)
    hien["p_goc"] = hien["p_goc"].map(_dinh_dang_p)
    hien["p_holm"] = hien["p_holm"].map(_dinh_dang_p)
    b = OUTPUTS / "bang"
    hien.to_csv(b / "F6_so_ghep.csv", index=False, encoding="utf-8")
    _ghi_md(hien, b / "F6_so_ghep.md", "Bảng 7.5. So ghép F, A, B trên T, K, W",
            f"{ten_mau}, lịch {LICH_CHINH}, n = {int(chinh['n'].iloc[0])} truy vấn có hành trình. Wilcoxon dấu hạng hai phía (bỏ cặp "
            "chênh 0, số lượng ở cột so_cap_bang_0), rank-biserial ghép cặp r ∈ [−1, 1] (dương: phương án trước lớn hơn), p hiệu "
            "chỉnh Holm trên 9 phép so. Mô tả, không thuộc giả thuyết tầng 1, 2.")
    tn = tat_ca[["loai_ngay", "so_sanh", "tieu_chi", "trung_vi_chenh", "rank_biserial_r"]].copy()
    tn["trung_vi_chenh"] = tn["trung_vi_chenh"].round(1)
    tn["rank_biserial_r"] = tn["rank_biserial_r"].round(3)
    tn.to_csv(b / "F6_theo_ngay.csv", index=False, encoding="utf-8")
    _ghi_md(tn, b / "F6_theo_ngay.md", "So ghép F, A, B theo ngày (phân tích khám phá)", f"{ten_mau}, đủ 5 lịch.")
    ghi_so_lieu({f"F6_{r.so_sanh.replace(' − ', '_tru_')}_{r.tieu_chi}_{c}": round(float(getattr(r, c)), 3)
                 for r in chinh.itertuples() for c in ["trung_vi_chenh", "rank_biserial_r", "p_holm"]})
    print(hien.to_string(index=False))
    return True


if __name__ == "__main__":
    sys.exit(0 if chay(sys.argv[1] if len(sys.argv) > 1 else "S2") else 1)
