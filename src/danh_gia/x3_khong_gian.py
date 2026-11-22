"""X3: không gian (giao thức, thuc_nghiem.X3; khám phá): ở đâu A khác B, B bớt đi bộ nhiều.

S1 + S2 gộp, lịch thứ Tư (giao thức); bốn lịch còn lại: cùng phép tính, chỉ báo Moran's I (khám phá). Mỗi truy vấn có hành
trình gắn vào ô lục giác H3 độ phân giải 7 theo tọa độ trạm đi. Ô có < 10 truy vấn: loại khỏi thống kê (tô xám trên H7.14).
Hai đại lượng mỗi ô: tỷ lệ A ≠ B; trung vị W_A − W_B (trên cặp A ≠ B của ô; ô không có cặp A ≠ B thì bỏ khỏi đại lượng này).
Moran's I: láng giềng chung cạnh (6 ô kề của H3), trọng số chuẩn hóa hàng, 999 hoán vị (esda). Hạt giống hoán vị 20261209
(hạt giống lấy mẫu lại của giao thức; giao thức không ghi hạt giống riêng cho hoán vị); báo kèm p theo xấp xỉ chuẩn.
Chạy: python -s -m src.danh_gia.x3_khong_gian
"""
from __future__ import annotations

import sys

import h3
import numpy as np
import pandas as pd

from src.danh_gia import e3_fab
from src.danh_gia.e1_pareto import THU_MUC, _lich, ten_tep as ten_tep_e1
from src.du_lieu.lich_ngay import LICH_CHINH, NAM_LOAI_NGAY
from src.mau.sinh_mau import THU_MUC_MAU
from src.tien_ich import OUTPUTS, ghi_so_lieu

DO_PHAN_GIAI = 7
O_IT = 10
SO_HOAN_VI = 999
HAT_GIONG = 20261209


def fab_gop(ngay: str) -> pd.DataFrame:
    """F, A, B của S1 (tính lại từ E1 bằng định nghĩa chốt) và S2 (E3/E4) trên một lịch, kèm trạm đi."""
    dn, _ = e3_fab.doc_dinh_nghia()
    pa = pd.read_parquet(THU_MUC / ten_tep_e1("pareto", "S1", ngay))
    tv = pd.read_parquet(THU_MUC / ten_tep_e1("truy_van", "S1", ngay))
    s1, loi = e3_fab.chon_fab(pa, tv, dn)
    assert loi == 0
    s2 = pd.read_parquet(THU_MUC / e3_fab.ten_tep("FAB", "S2", ngay))
    tram = pd.concat([pd.read_csv(THU_MUC_MAU / f"truy_van_{m}.csv") for m in ("S1", "S2")]).set_index("ma_truy_van")
    d = pd.concat([s1.assign(mau="S1"), s2.assign(mau="S2")], ignore_index=True)
    d["tram_di"] = d["ma_truy_van"].map(tram["tram_di"]).astype(int)
    return d


def gan_o(d: pd.DataFrame, lich) -> pd.DataFrame:
    d = d.copy()
    d["o_h3"] = [h3.latlng_to_cell(float(lich.vi_do[t]), float(lich.kinh_do[t]), DO_PHAN_GIAI) for t in d["tram_di"]]
    return d


def theo_o(d: pd.DataFrame) -> pd.DataFrame:
    g = d.groupby("o_h3")
    o = pd.DataFrame({"n": g.size(), "a_khac_b_pt": 100 * g["a_trung_b"].apply(lambda s: (~s).mean())})
    o["trung_vi_W_A_tru_W_B"] = d[~d["a_trung_b"]].groupby("o_h3")["chenh_W_A_B"].median()
    o["du_n"] = o["n"] >= O_IT
    return o.reset_index()


def moran(o: pd.DataFrame, cot: str) -> dict:
    from esda.moran import Moran
    from libpysal.weights import W
    o = o[o["du_n"] & o[cot].notna()].reset_index(drop=True)
    bo = set(o["o_h3"])
    lang_gieng = {c: [x for x in h3.grid_ring(c, 1) if x in bo] for c in o["o_h3"]}
    co_lg = [c for c, v in lang_gieng.items() if v]
    o = o[o["o_h3"].isin(co_lg)].reset_index(drop=True)
    lang_gieng = {c: [x for x in lang_gieng[c] if x in set(co_lg)] for c in o["o_h3"]}
    w = W(lang_gieng, silence_warnings=True)
    w.transform = "r"
    np.random.seed(HAT_GIONG)
    m = Moran(o.set_index("o_h3").loc[w.id_order, cot].to_numpy(float), w, permutations=SO_HOAN_VI)
    return {"dai_luong": cot, "so_o_tinh_moran": len(o), "moran_I": float(m.I), "ky_vong_I": float(m.EI), "p_hoan_vi": float(m.p_sim),
            "z": float(m.z_norm), "p_chuan": float(m.p_norm)}


def chay() -> bool:
    from src.du_lieu.lam_sach import _ghi_md
    b = OUTPUTS / "bang"
    dong = []
    for ngay in NAM_LOAI_NGAY:
        lich, _ = _lich(ngay)
        d = gan_o(fab_gop(ngay), lich)
        o = theo_o(d)
        for cot in ["a_khac_b_pt", "trung_vi_W_A_tru_W_B"]:
            dong.append({"loai_ngay": ngay, "vai_tro": "chính (giao thức)" if ngay == LICH_CHINH else "khám phá",
                         "so_truy_van": len(d), "so_o_tong": len(o), "so_o_du_n": int(o["du_n"].sum()),
                         "truy_van_trong_o_du_n": int(o.loc[o["du_n"], "n"].sum()), **moran(o, cot)})
        if ngay == LICH_CHINH:
            o["ranh_gioi"] = o["o_h3"].map(lambda c: ";".join(f"{a:.6f},{b_:.6f}" for a, b_ in h3.cell_to_boundary(c)))
            o.to_csv(OUTPUTS / "hinh" / "H7_14.csv", index=False, encoding="utf-8")
            tom = o[o["du_n"]][["a_khac_b_pt", "trung_vi_W_A_tru_W_B"]].describe().round(1)
    m = pd.DataFrame(dong)
    hien = m.round({"moran_I": 3, "ky_vong_I": 4, "z": 2}).assign(p_hoan_vi=m["p_hoan_vi"].round(3), p_chuan=m["p_chuan"].map(lambda v: float(f"{v:.3g}")))
    tep = b / "X3_moran.csv"
    hien.to_csv(tep, index=False, encoding="utf-8")
    _ghi_md(hien, tep.with_suffix(".md"), "X3. Tự tương quan không gian (Moran's I) theo ô lục giác H3",
            f"S1 + S2 gộp, truy vấn có hành trình, gắn ô H3 độ phân giải {DO_PHAN_GIAI} theo trạm đi; chỉ ô có ≥ {O_IT} truy vấn và có "
            f"ít nhất một láng giềng chung cạnh. Trọng số chuẩn hóa hàng; {SO_HOAN_VI} hoán vị, hạt giống {HAT_GIONG}; p_chuan: xấp xỉ "
            "chuẩn. Lịch chính theo giao thức; bốn lịch còn lại là khám phá. Phân tích khám phá, không kết luận.")
    tom.to_csv(b / "X3_theo_o_mo_ta.csv", encoding="utf-8")
    _ghi_md(tom.reset_index(), b / "X3_theo_o_mo_ta.md", "X3. Phân bố hai đại lượng theo ô (lịch chính, ô ≥ 10 truy vấn)",
            "a_khac_b_pt: % A ≠ B trong ô; trung_vi_W_A_tru_W_B: mét.")
    ghi_so_lieu({f"X3_{r.loai_ngay}_{r.dai_luong}_{c}": round(float(getattr(r, c)), 4) for r in m.itertuples()
                 for c in ["moran_I", "p_hoan_vi", "p_chuan", "so_o_tinh_moran"]})
    print(hien.to_string(index=False)); print(tom)
    return True


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
