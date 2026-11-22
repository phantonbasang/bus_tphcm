"""F5 (H7.12; kèm H7.19): kết quả có giữ qua các ngày, các khung giờ không. Phân tích khám phá (tầng 3 của giao thức):
chỉ báo ước lượng, KTC 95% và các phép kiểm như số mô tả, không kết luận.

Theo ngày, trên các truy vấn S2 có hành trình ở cả 5 lịch (khối đầy đủ):
- Cochran's Q cho chỉ báo A ≠ B và chỉ báo vi phạm K4; hậu kiểm McNemar chính xác từng ngày so với lịch chính, Holm.
- Friedman cho W_A − W_B; hậu kiểm Wilcoxon dấu hạng từng ngày so với lịch chính (bỏ cặp chênh 0), Holm.
Theo khung giờ (lịch chính): K1, K2, K4 và KTC 95% (Clopper–Pearson; trung vị: thống kê thứ tự) cho từng cửa sổ.
Chạy: python -s -m src.danh_gia.f5_theo_ngay S2
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.contingency_tables import cochrans_q, mcnemar

from src.danh_gia.f1_kiem_dinh import _dinh_dang_p, can_duoi_trung_vi, cp_duoi, cp_tren, doc_fab, holm
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import OUTPUTS, ghi_so_lieu


def khoi_day_du(ten_mau: str) -> pd.DataFrame:
    """Bảng dài (ngày × truy vấn) chỉ gồm truy vấn có hành trình ở cả 5 lịch."""
    d = pd.concat([doc_fab(ten_mau, n).assign(loai_ngay=n) for n in NAM_LOAI_NGAY], ignore_index=True)
    d["a_khac_b"] = ~d["a_trung_b"]
    dem = d.groupby("ma_truy_van")["loai_ngay"].nunique()
    return d[d["ma_truy_van"].isin(dem[dem == len(NAM_LOAI_NGAY)].index)]


def uoc_luong_nhom(g: pd.DataFrame) -> dict:
    n, k1, k4 = len(g), int((~g["a_trung_b"]).sum()), int(g["co_k4"].sum())
    c = g.loc[~g["a_trung_b"], "chenh_W_A_B"].to_numpy()
    return {"n": n, "k1_pt": 100 * k1 / n, "k1_duoi": 100 * cp_duoi(k1, n, 0.025), "k1_tren": 100 * cp_tren(k1, n, 0.025),
            "k2_m": float(np.median(c)) if len(c) else np.nan,
            "k2_duoi": can_duoi_trung_vi(c, 0.025) if len(c) else np.nan,
            "k2_tren": -can_duoi_trung_vi(-c, 0.025) if len(c) else np.nan,
            "k4_pt": 100 * k4 / n, "k4_duoi": 100 * cp_duoi(k4, n, 0.025), "k4_tren": 100 * cp_tren(k4, n, 0.025)}


def kiem_theo_ngay(d: pd.DataFrame) -> pd.DataFrame:
    """Cochran's Q, Friedman và hậu kiểm so với lịch chính."""
    rong = {c: d.pivot(index="ma_truy_van", columns="loai_ngay", values=c)[NAM_LOAI_NGAY]
            for c in ["a_khac_b", "co_k4", "chenh_W_A_B"]}
    dong = []
    for c, ten in [("a_khac_b", "A ≠ B"), ("co_k4", "vi phạm K4")]:
        x = rong[c].astype(int)
        q = cochrans_q(x.to_numpy())
        dong.append({"chi_so": ten, "phep_kiem": "Cochran's Q (5 ngày)", "thong_ke": float(q.statistic), "p": float(q.pvalue),
                     "ngay": "tất cả"})
        ph = []
        for n in NAM_LOAI_NGAY:
            if n == LICH_CHINH:
                continue
            bang = pd.crosstab(x[LICH_CHINH], x[n]).reindex(index=[0, 1], columns=[0, 1], fill_value=0)
            ph.append((n, float(mcnemar(bang.to_numpy(), exact=True).pvalue), int(bang.iat[0, 1] + bang.iat[1, 0])))
        for (n, p, lech), pho in zip(ph, holm([p for _, p, _ in ph])):
            dong.append({"chi_so": ten, "phep_kiem": f"McNemar chính xác so với {LICH_CHINH} (Holm)", "thong_ke": lech,
                         "p": pho, "ngay": n})
    w = rong["chenh_W_A_B"].to_numpy(dtype=float)
    fr = stats.friedmanchisquare(*w.T)
    dong.append({"chi_so": "W_A − W_B", "phep_kiem": "Friedman (5 ngày)", "thong_ke": float(fr.statistic), "p": float(fr.pvalue),
                 "ngay": "tất cả"})
    ph = []
    for j, n in enumerate(NAM_LOAI_NGAY):
        if n == LICH_CHINH:
            continue
        dd = w[:, j] - w[:, NAM_LOAI_NGAY.index(LICH_CHINH)]
        dd = dd[dd != 0]
        ph.append((n, float(stats.wilcoxon(dd).pvalue) if len(dd) else 1.0, len(dd)))
    for (n, p, so), pho in zip(ph, holm([p for _, p, _ in ph])):
        dong.append({"chi_so": "W_A − W_B", "phep_kiem": f"Wilcoxon so với {LICH_CHINH} (Holm)", "thong_ke": so, "p": pho,
                     "ngay": n})
    return pd.DataFrame(dong)


def chay(ten_mau: str = "S2") -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    b = OUTPUTS / "bang"
    d = khoi_day_du(ten_mau)
    so_khoi = d["ma_truy_van"].nunique()
    uoc = pd.DataFrame([{"loai_ngay": n, **uoc_luong_nhom(g)} for n, g in d.groupby("loai_ngay", sort=False)])
    kd = kiem_theo_ngay(d)
    hien = kd.assign(thong_ke=kd["thong_ke"].round(2), p=kd["p"].map(_dinh_dang_p))
    hien.to_csv(b / "F5_theo_ngay.csv", index=False, encoding="utf-8")
    _ghi_md(hien, b / "F5_theo_ngay.md", "F5. Kết quả theo 5 loại ngày (phân tích khám phá)",
            f"{ten_mau}, {so_khoi} truy vấn có hành trình ở cả 5 lịch (khối đầy đủ). Phân tích khám phá: số mô tả, không kết luận. "
            "McNemar: thong_ke là số truy vấn đổi trạng thái giữa hai ngày; Wilcoxon: số cặp chênh khác 0.")
    uoc.round(2).to_csv(OUTPUTS / "hinh" / "H7_12.csv", index=False, encoding="utf-8")
    fab = doc_fab(ten_mau, LICH_CHINH)
    cs = pd.DataFrame([{"cua_so": w, **uoc_luong_nhom(g)} for w, g in fab.groupby("cua_so", sort=True)])
    cs.round(2).to_csv(OUTPUTS / "hinh" / "H7_19.csv", index=False, encoding="utf-8")
    csh = cs.round(1)
    csh.to_csv(b / "F5_theo_khung_gio.csv", index=False, encoding="utf-8")
    _ghi_md(csh, b / "F5_theo_khung_gio.md", "K1, K2, K4 theo khung giờ (phân tích khám phá)",
            f"{ten_mau}, lịch {LICH_CHINH}; KTC 95% hai phía (Clopper–Pearson; trung vị: thống kê thứ tự).")
    ghi_so_lieu({"F5_so_khoi_day_du": int(so_khoi),
                 **{f"F5_{r.chi_so.replace(' ', '_')}_{r.phep_kiem.split()[0]}_{r.ngay}_p": round(float(r.p), 6)
                    for r in kd.itertuples()},
                 **{f"F5_khung_{r.cua_so.replace(':', '')}_{c}": round(float(getattr(r, c)), 2) for r in cs.itertuples()
                    for c in ["n", "k1_pt", "k2_m", "k4_pt"]}})
    print(hien.to_string(index=False)); print(uoc.round(1).to_string(index=False)); print(csh.to_string(index=False))
    return True


if __name__ == "__main__":
    sys.exit(0 if chay(sys.argv[1] if len(sys.argv) > 1 else "S2") else 1)
