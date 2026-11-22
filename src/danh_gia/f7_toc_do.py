"""F7 (H7.2, H7.3; Bảng 7.11, 7.12): phân tích tốc độ từ E7 (outputs/thuc_nghiem/E7_toc_do.parquet).

- Bảng tốc độ 11 thuật toán (lịch chính): P50, P90, P99, trung bình, % dưới 300 ms, % dưới 1 s, số nhãn trung vị, độ đúng
  (F, A, B trùng bản đầy đủ của E3; RAPTOR, Dijkstra nhiều lớp: T* trùng; chi phí tổng quát: không áp dụng).
- Friedman trên ms (khối = truy vấn), Kendall W = χ² / (N(k − 1)); hậu kiểm Wilcoxon dấu hạng từng cặp, Holm; thứ hạng
  trung bình cho biểu đồ chênh lệch tới hạn (Demšar 2006; nhóm không khác biệt theo Wilcoxon + Holm, Benavoli 2016).
- Bảng 7.12 loại bỏ thành phần: bản ứng dụng và các bản tắt lần lượt cận dưới, giới hạn Ω (hai giai đoạn), quy tắc quay đầu,
  tắt cả: ms trung vị, số lần chậm hơn bản ứng dụng (trung vị tỷ số theo truy vấn), số nhãn, F, A, B có đổi không.
- Hàm ứng dụng trên đủ 5 lịch (lịch chính + 4 lịch khám phá).
Chạy: python -s -m src.danh_gia.f7_toc_do
"""
from __future__ import annotations

import json
import sys
from itertools import combinations

import numpy as np
import pandas as pd
from scipy import stats

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC
from src.danh_gia.e7_toc_do import THUAT_TOAN
from src.danh_gia.f1_kiem_dinh import holm
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.tien_ich import OUTPUTS, ghi_so_lieu

TEN = {ma: ten for ma, ten, _, _ in THUAT_TOAN}
NHOM_11 = [ma for ma, _, _, nhom in THUAT_TOAN if nhom == "11"]
LOAI_BO = [("ung_dung", "Đủ thành phần (bản ứng dụng)"), ("mcraptor_gioi_han", "Tắt cận dưới"),
           ("day_du_can_duoi", "Tắt giới hạn Ω (hai giai đoạn)"), ("ung_dung_tat_quay_dau", "Tắt quy tắc quay đầu"),
           ("mcraptor_day_du", "Tắt cả ba (McRAPTOR đầy đủ)")]


def doc() -> pd.DataFrame:
    return pd.read_parquet(THU_MUC / "E7_toc_do.parquet")


def do_dung(d: pd.DataFrame) -> pd.Series:
    """Mỗi dòng: kết quả trùng bản đầy đủ (E3/E4) không; NaN nếu thuật toán không cho ra F, A, B hay T*."""
    ra = pd.Series(np.nan, index=d.index)
    for ngay, g in d.groupby("ngay"):
        ref = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", "S2", ngay)).set_index("ma_truy_van")
        r = ref.reindex(g["ma_truy_van"])
        co_fab = g["T_A"].notna() if "T_A" in g else pd.Series(False, index=g.index)
        khop_fab = np.ones(len(g), bool)
        for x in "FAB":
            for c in "TKW":
                khop_fab &= (g[f"{c}_{x}"].to_numpy() == r[f"{c}_{x}"].to_numpy())
        chi_f = g["T_F"].notna() & ~co_fab
        ra.loc[g.index[co_fab.to_numpy()]] = khop_fab[co_fab.to_numpy()].astype(float)
        ra.loc[g.index[chi_f.to_numpy()]] = (g.loc[chi_f, "T_F"].to_numpy() == r.loc[chi_f.to_numpy(), "T_F"].to_numpy()).astype(float)
    return ra


def bang_toc_do(d: pd.DataFrame) -> pd.DataFrame:
    dong = []
    for ma, g in d.groupby("thuat_toan", sort=False):
        ms = g["ms"].to_numpy()
        dung = g["dung"].dropna()
        dong.append({"thuat_toan": ma, "ten": TEN[ma], "n": len(g), "p50_ms": np.median(ms), "p90_ms": np.percentile(ms, 90),
                     "p99_ms": np.percentile(ms, 99), "trung_binh_ms": ms.mean(), "duoi_300ms_pt": 100 * (ms < 300).mean(),
                     "duoi_1s_pt": 100 * (ms < 1000).mean(),
                     "so_nhan_trung_vi": float(g["so_nhan"].median()) if "so_nhan" in g and g["so_nhan"].notna().any() else np.nan,
                     "dung_pt": 100 * float(dung.mean()) if len(dung) else np.nan})
    return pd.DataFrame(dong)


def friedman(d: pd.DataFrame) -> tuple[dict, pd.DataFrame, pd.Series]:
    x = d[d["thuat_toan"].isin(NHOM_11)].pivot(index="ma_truy_van", columns="thuat_toan", values="ms")[NHOM_11].dropna()
    n, k = x.shape
    fr = stats.friedmanchisquare(*[x[c].to_numpy() for c in NHOM_11])
    w = float(fr.statistic / (n * (k - 1)))
    hang = x.rank(axis=1).mean().sort_values()
    cap = []
    for a, b in combinations(NHOM_11, 2):
        cap.append({"a": a, "b": b, "p": float(stats.wilcoxon(x[a], x[b]).pvalue),
                    "trung_vi_ty_so_a_tren_b": float(np.median(x[a] / x[b]))})
    cap = pd.DataFrame(cap)
    cap["p_holm"] = holm(cap["p"].tolist())
    return {"n": n, "k": k, "chi2": float(fr.statistic), "p": float(fr.pvalue), "kendall_w": w}, cap, hang


def loai_bo(d: pd.DataFrame) -> pd.DataFrame:
    x = d[d["ngay"] == LICH_CHINH].set_index(["ma_truy_van", "thuat_toan"])
    goc = x.xs("ung_dung", level="thuat_toan")
    dong = []
    for ma, ten in LOAI_BO:
        g = x.xs(ma, level="thuat_toan").reindex(goc.index)
        doi = sum(((g[f"{c}_{p}"] != goc[f"{c}_{p}"]) for p in "FAB" for c in "TKW")) > 0
        dong.append({"bien_the": ten, "thuat_toan": ma, "p50_ms": float(g["ms"].median()),
                     "cham_hon_ban_ung_dung_lan": float(np.median(g["ms"] / goc["ms"])),
                     "so_nhan_trung_vi": float(g["so_nhan"].median()), "F_A_B_doi_so_truy_van": int(doi.sum())})
    return pd.DataFrame(dong)


def chay() -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    b = OUTPUTS / "bang"
    d = doc()
    d["dung"] = do_dung(d)
    chinh = d[d["ngay"] == LICH_CHINH]
    td = bang_toc_do(chinh)
    td_11 = td[td["thuat_toan"].isin(NHOM_11)].sort_values("p50_ms").round(1)
    may = json.loads((OUTPUTS / "log" / "E7_may.json").read_text(encoding="utf-8"))
    ghi = (f"Mẫu do_toc_do (260 truy vấn S2), lịch {LICH_CHINH}; mỗi truy vấn 3 lần, lấy trung vị; một lần khởi động không tính; "
           f"tuần tự, một tiến trình. Máy: {may['he_dieu_hanh']}, CPU {may['cpu']}, {may['so_nhan_logic']} luồng, RAM "
           f"{may.get('ram_gb', '?')} GB, Python {may['python']}. dung_pt: % truy vấn có F, A, B (hoặc T* với RAPTOR, Dijkstra "
           "nhiều lớp) trùng bản đầy đủ E3; chi phí tổng quát chỉ cho một hành trình nên không áp dụng.")
    td_11.to_csv(b / "F7_toc_do.csv", index=False, encoding="utf-8")
    _ghi_md(td_11, b / "F7_toc_do.md", "Bảng 7.11. Tốc độ 11 thuật toán", ghi)

    fr, cap, hang = friedman(chinh)
    cap_h = cap.assign(p=cap["p"].map(lambda v: float(f"{v:.3g}")), p_holm=cap["p_holm"].map(lambda v: float(f"{v:.3g}")),
                       trung_vi_ty_so_a_tren_b=cap["trung_vi_ty_so_a_tren_b"].round(3))
    cap_h.to_csv(b / "F7_hau_kiem.csv", index=False, encoding="utf-8")
    _ghi_md(cap_h, b / "F7_hau_kiem.md", "F7. Hậu kiểm Wilcoxon từng cặp (Holm)",
            f"Friedman: χ² = {fr['chi2']:.1f}, p = {fr['p']:.3g}, N = {fr['n']}, k = {fr['k']}; Kendall W = {fr['kendall_w']:.3f}.")
    hang.rename("hang_trung_binh").reset_index().to_csv(OUTPUTS / "hinh" / "H7_3.csv", index=False, encoding="utf-8")
    cap.to_csv(OUTPUTS / "hinh" / "H7_3_cap.csv", index=False, encoding="utf-8")

    lb = loai_bo(d).round(2)
    lb.to_csv(b / "F7_loai_bo.csv", index=False, encoding="utf-8")
    _ghi_md(lb, b / "F7_loai_bo.md", "Bảng 7.12. Loại bỏ thành phần: mỗi thành phần đóng góp bao nhiêu",
            f"Lịch {LICH_CHINH}, 260 truy vấn. cham_hon_ban_ung_dung_lan: trung vị theo truy vấn của tỷ số ms biến thể / ms bản ứng "
            "dụng. F_A_B_doi_so_truy_van: số truy vấn có F, A hoặc B khác bản ứng dụng (phải bằng 0: các thành phần chỉ tăng tốc, "
            "không đổi kết quả).")

    ud = d[d["thuat_toan"] == "ung_dung"]
    dong = []
    for ngay in NAM_LOAI_NGAY:
        g = ud[ud["ngay"] == ngay]
        ms = g["ms"].to_numpy()
        dong.append({"loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá", "n": len(g),
                     "p50_ms": np.median(ms), "p90_ms": np.percentile(ms, 90), "p99_ms": np.percentile(ms, 99),
                     "duoi_300ms_pt": 100 * (ms < 300).mean(), "duoi_1s_pt": 100 * (ms < 1000).mean(),
                     "dung_pt": 100 * float(g["dung"].mean())})
    nd = pd.DataFrame(dong).round(1)
    nd.to_csv(b / "F7_ung_dung_5_lich.csv", index=False, encoding="utf-8")
    _ghi_md(nd, b / "F7_ung_dung_5_lich.md", "Tốc độ hàm ứng dụng trên đủ 5 lịch",
            "260 truy vấn do_toc_do; cùng cách đo như Bảng 7.11. Bốn lịch ngoài lịch chính là khám phá.")
    d[d["thuat_toan"].isin(NHOM_11) & (d["ngay"] == LICH_CHINH)][["ma_truy_van", "tang", "thuat_toan", "ms"]].to_csv(
        OUTPUTS / "hinh" / "H7_2.csv", index=False, encoding="utf-8")

    ghi_so_lieu({"F7_friedman_chi2": round(fr["chi2"], 2), "F7_friedman_p": fr["p"], "F7_kendall_w": round(fr["kendall_w"], 4),
                 **{f"F7_{r.thuat_toan}_{c}": round(float(getattr(r, c)), 2) for r in td.itertuples()
                    for c in ["p50_ms", "p90_ms", "p99_ms", "duoi_300ms_pt", "duoi_1s_pt", "dung_pt"]
                    if pd.notna(getattr(r, c))},
                 **{f"F7_loai_bo_{r.thuat_toan}_{c}": float(getattr(r, c)) for r in lb.itertuples()
                    for c in ["p50_ms", "cham_hon_ban_ung_dung_lan", "F_A_B_doi_so_truy_van"]},
                 **{f"F7_ung_dung_{r.loai_ngay}_{c}": float(getattr(r, c)) for r in nd.itertuples()
                    for c in ["p50_ms", "duoi_300ms_pt", "dung_pt"]}})
    with pd.option_context("display.width", 250, "display.max_colwidth", 45):
        print(td_11.drop(columns="ten").to_string(index=False)); print(fr); print(hang.round(2).to_string())
        print(lb.to_string(index=False)); print(nd.to_string(index=False))
    return int(lb["F_A_B_doi_so_truy_van"].sum()) == 0


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
