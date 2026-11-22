"""X4: mô hình giải thích A ≠ B (giao thức, thuc_nghiem.X4; định nghĩa biến theo phụ lục 01; khám phá).

Biến phụ thuộc: A ≠ B (0/1). Biến độc lập:
- log khoảng cách đường chim bay (km);
- cửa sổ giờ (phân loại, gốc 12:00);
- số tuyến trong 500 m của trạm đi: số route_id khác nhau có ít nhất một trạm cho lên cách trạm đi ≤ 500 m theo đường phố
  (kể cả chính trạm đi); tương tự cho trạm đến với trạm cho xuống;
- trung vị giãn cách tại trạm đi (phút): khoảng cách giữa hai giờ đi liên tiếp của cùng route pattern tại trạm đi, gộp mọi
  pattern cho lên tại trạm, chỉ giờ đi trong 06:00–22:00; trạm có < 2 giờ đi trong khung: thiếu, bỏ truy vấn và báo;
- trạm đi ở xã (1) hay phường (0), theo tram_don_vi_hanh_chinh.csv;
- log T* (phút).
Hồi quy logistic (statsmodels), sai số chuẩn theo cụm trạm đi. Khớp trên S1 (lịch thứ Tư), đánh giá trên S2: AUC, đường
hiệu chuẩn 10 nhóm (theo thập phân vị xác suất dự báo). Báo OR và KTC 95%. Bốn lịch còn lại: đánh giá cùng mô hình trên S2
của từng lịch với biến tính trên lịch đó (khám phá).
Chạy: python -s -m src.danh_gia.x4_hoi_quy
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.metrics import roc_auc_score

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC, _lich, ten_tep as ten_tep_e1
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import GOC, OUTPUTS, ghi_so_lieu

BAN_KINH = 500.0
KHUNG = (6 * 3600, 22 * 3600)
CONG_THUC = ("a_khac_b ~ log_kc_km + C(cua_so, Treatment('12:00')) + so_tuyen_di + so_tuyen_den + gian_cach_phut + o_xa "
             "+ log_t_sao")
TEN_BIEN = {"log_kc_km": "log khoảng cách (km)", "so_tuyen_di": "Số tuyến trong 500 m trạm đi (mỗi tuyến)",
            "so_tuyen_den": "Số tuyến trong 500 m trạm đến (mỗi tuyến)", "gian_cach_phut": "Giãn cách tại trạm đi (mỗi phút)",
            "o_xa": "Trạm đi ở xã (so với phường)", "log_t_sao": "log T* (phút)"}


def bien_tram(lich) -> tuple[list, list, dict]:
    """Tập route_id cho lên, cho xuống tại từng trạm; giãn cách trung vị (giây) tại từng trạm."""
    len_, xuong = [set() for _ in range(lich.so_tram)], [set() for _ in range(lich.so_tram)]
    khoang = {}
    for r in range(lich.so_tuyen):
        rid = str(lich.tuyen_route_id[r])
        giu = lich.lech_ngay[r] == 0
        for v, s in enumerate(lich.tuyen_tram[r]):
            s = int(s)
            if lich.tuyen_len[r][v]:
                len_[s].add(rid)
                g = np.sort(lich.gio_di[r][giu, v])
                g = g[(g >= KHUNG[0]) & (g <= KHUNG[1])]
                if len(g) >= 2:
                    khoang.setdefault(s, []).append(np.diff(g))
            if lich.tuyen_xuong[r][v]:
                xuong[s].add(rid)
    gian = {s: float(np.median(np.concatenate(v))) for s, v in khoang.items()}
    return len_, xuong, gian


def so_tuyen_quanh(lich, tram: int, tap: list) -> int:
    gan = {int(tram)} | {int(t) for t, m in zip(lich.di_bo_tram[tram], lich.di_bo_met[tram]) if m <= BAN_KINH}
    return len(set().union(*(tap[t] for t in gan)))


def bang_bien(ten_mau: str, ngay: str) -> pd.DataFrame:
    dn, _ = e3_fab.doc_dinh_nghia()
    if ten_mau == "S1":
        pa = pd.read_parquet(THU_MUC / ten_tep_e1("pareto", "S1", ngay))
        tv = pd.read_parquet(THU_MUC / ten_tep_e1("truy_van", "S1", ngay))
        fab, _ = e3_fab.chon_fab(pa, tv, dn)
    else:
        fab = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", ten_mau, ngay))
    lich, _ = _lich(ngay)
    len_, xuong, gian = bien_tram(lich)
    mau = pd.read_csv(THU_MUC_MAU / f"truy_van_{ten_mau}.csv", dtype={"ma_tram_di": str}).set_index("ma_truy_van")
    dv = pd.read_csv(GOC / "data" / "processed" / "tram_don_vi_hanh_chinh.csv", dtype={"ma_tram": str}).set_index("ma_tram")
    m = mau.loc[fab["ma_truy_van"]]
    d = pd.DataFrame({"ma_truy_van": fab["ma_truy_van"].to_numpy(), "a_khac_b": (~fab["a_trung_b"]).astype(int).to_numpy(),
                      "cua_so": m["cua_so"].to_numpy(), "tram_di": m["tram_di"].to_numpy(int),
                      "log_kc_km": np.log(m["khoang_cach_m"].to_numpy() / 1000),
                      "log_t_sao": np.log(fab["T_sao"].to_numpy() / 60),
                      "o_xa": (dv.reindex(m["ma_tram_di"])["loai_cap_xa"] == "Xã").astype(int).to_numpy()})
    d["so_tuyen_di"] = [so_tuyen_quanh(lich, t, len_) for t in d["tram_di"]]
    d["so_tuyen_den"] = [so_tuyen_quanh(lich, t, xuong) for t in m["tram_den"].to_numpy(int)]
    d["gian_cach_phut"] = [gian.get(int(t), np.nan) / 60 for t in d["tram_di"]]
    return d


def hieu_chuan(y: np.ndarray, p: np.ndarray) -> pd.DataFrame:
    nhom = pd.qcut(pd.Series(p).rank(method="first"), 10, labels=False)
    return pd.DataFrame({"nhom": range(10), "du_bao_tb": pd.Series(p).groupby(nhom).mean().to_numpy(),
                         "thuc_te_ty_le": pd.Series(y).groupby(nhom).mean().to_numpy(),
                         "n": pd.Series(y).groupby(nhom).size().to_numpy()})


def chay() -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    b = OUTPUTS / "bang"
    s1 = bang_bien("S1", LICH_CHINH)
    thieu1 = int(s1["gian_cach_phut"].isna().sum())
    s1 = s1.dropna()
    mh = smf.logit(CONG_THUC, data=s1).fit(disp=0, cov_type="cluster", cov_kwds={"groups": s1["tram_di"]})
    ci = mh.conf_int()
    hs = pd.DataFrame({"bien": mh.params.index, "he_so": mh.params.to_numpy(), "OR": np.exp(mh.params.to_numpy()),
                       "OR_duoi_95": np.exp(ci[0].to_numpy()), "OR_tren_95": np.exp(ci[1].to_numpy()), "p": mh.pvalues.to_numpy()})
    hs = hs[hs["bien"] != "Intercept"].copy()
    hs["ten"] = hs["bien"].map(lambda s: TEN_BIEN.get(s, s.replace("C(cua_so, Treatment('12:00'))[T.", "Cửa sổ ").replace("]", "")
                                                       + " (so với 12:00)"))
    auc_s1 = float(roc_auc_score(s1["a_khac_b"], mh.predict(s1)))
    danh_gia = []
    hc_chinh = None
    for ngay in NAM_LOAI_NGAY:
        s2 = bang_bien("S2", ngay)
        thieu = int(s2["gian_cach_phut"].isna().sum())
        s2 = s2.dropna()
        p = mh.predict(s2).to_numpy()
        hc = hieu_chuan(s2["a_khac_b"].to_numpy(), p)
        if ngay == LICH_CHINH:
            hc_chinh = hc
        danh_gia.append({"loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá",
                         "n_S2": len(s2), "bo_vi_thieu_gian_cach": thieu, "AUC_S2": roc_auc_score(s2["a_khac_b"], p),
                         "sai_lech_hieu_chuan_tb": float((hc["du_bao_tb"] - hc["thuc_te_ty_le"]).abs().mean())})
    dg = pd.DataFrame(danh_gia)
    hien = hs.drop(columns="bien").round({"he_so": 3, "OR": 3, "OR_duoi_95": 3, "OR_tren_95": 3})
    hien["p"] = hs["p"].map(lambda v: float(f"{v:.3g}"))
    hien = hien[["ten", "he_so", "OR", "OR_duoi_95", "OR_tren_95", "p"]]
    hien.to_csv(b / "X4_hoi_quy.csv", index=False, encoding="utf-8")
    hien.to_csv(OUTPUTS / "hinh" / "H7_15.csv", index=False, encoding="utf-8")
    _ghi_md(hien, b / "X4_hoi_quy.md", "X4. Hồi quy logistic: đặc điểm nào làm A khác B",
            f"Khớp trên S1, lịch {LICH_CHINH}: n = {len(s1)} truy vấn có hành trình (bỏ {thieu1} vì trạm đi thiếu giãn cách). Sai số chuẩn "
            f"theo cụm trạm đi; KTC 95%. Pseudo R² (McFadden) = {mh.prsquared:.3f}; AUC trên S1 = {auc_s1:.3f}. Phân tích khám phá.")
    dg_h = dg.round(3)
    dg_h.to_csv(b / "X4_danh_gia.csv", index=False, encoding="utf-8")
    _ghi_md(dg_h, b / "X4_danh_gia.md", "X4. Đánh giá mô hình trên S2 (AUC, hiệu chuẩn)",
            "Mô hình khớp trên S1 (lịch chính), áp lên S2 từng lịch với biến tính trên lịch đó. sai_lech_hieu_chuan_tb: trung bình "
            "|xác suất dự báo − tỷ lệ thực tế| trên 10 nhóm thập phân vị.")
    hc_chinh.to_csv(OUTPUTS / "hinh" / "H7_15_hieu_chuan.csv", index=False, encoding="utf-8")
    ghi_so_lieu({"X4_n_S1": len(s1), "X4_bo_S1": thieu1, "X4_auc_S1": round(auc_s1, 4), "X4_pseudo_r2": round(float(mh.prsquared), 4),
                 **{f"X4_{r.loai_ngay}_AUC_S2": round(float(r.AUC_S2), 4) for r in dg.itertuples()},
                 **{f"X4_OR_{r.bien}": round(float(r.OR), 4) for r in hs.itertuples()}})
    with pd.option_context("display.width", 200, "display.max_colwidth", 50):
        print(hien.to_string(index=False)); print(dg_h.to_string(index=False)); print(hc_chinh.round(3).to_string(index=False))
    return True


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
