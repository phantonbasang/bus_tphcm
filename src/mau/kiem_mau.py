"""D1 (sinh mọi mẫu) và D2 (kiểm mẫu) theo giao thức (giao_thuc_v2.json, mục mau).

D2 ghi outputs/bang/D_kiem_mau.{csv,md} (bảng kiểm Đạt/Không đạt) và outputs/bang/D_mau_tong_ket.{csv,md}
(số truy vấn theo tầng × cửa sổ). Chạy: python -s -m src.mau.kiem_mau  (sinh lại mẫu rồi kiểm)
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from src.du_lieu.lich_ngay import DATA_PROCESSED, LichChay
from src.du_lieu.mang_di_bo import toa_do_phang
from src.mau import mau_phu, sinh_mau
from src.mau.sinh_mau import CUA_SO, TANG, THU_MUC_MAU, tram_hop_le
from src.tien_ich import OUTPUTS, ghi_so_lieu


def sinh_tat_ca() -> None:
    """D1: sinh M0 (không đổi), S1, S2 rồi các mẫu phụ, theo đúng thứ tự (S2 loại cặp của M0, S1)."""
    for ten in ["M0", "S1", "S2"]:
        sinh_mau.chay(ten)
    mau_phu.chay()


def _doc(ten: str) -> pd.DataFrame:
    return pd.read_csv(THU_MUC_MAU / ten, dtype={"ma_tram_di": str, "ma_tram_den": str})


def kiem() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Bảng kiểm D2 và bảng tổng kết mẫu."""
    lich = LichChay.nap(DATA_PROCESSED / "lich_chay_T4.npz")
    di, den = tram_hop_le(lich)
    x, y = toa_do_phang(lich.vi_do, lich.kinh_do)
    ten_tang, ten_cs = [t[0] for t in TANG], [c[0] for c in CUA_SO]
    bat_dau = dict(CUA_SO)
    dong = []

    def them(mau, ten, kq, dat):
        dong.append({"mau": mau, "phep_kiem": ten, "ket_qua": str(kq), "dat": bool(dat)})

    def kiem_chung(ten, df, tram=True):
        """Các điều kiện quần thể chung cho mẫu có cặp trạm."""
        them(ten, "Không trùng cặp (mã trạm đi, mã trạm đến) trong mẫu", int(df.duplicated(["ma_tram_di", "ma_tram_den"]).sum()),
             not df.duplicated(["ma_tram_di", "ma_tram_den"]).any())
        a, b = df["tram_di"].to_numpy(), df["tram_den"].to_numpy()
        d = np.hypot(x[a] - x[b], y[a] - y[b])
        them(ten, "Mã trạm khớp chỉ số trạm của lịch thứ Tư",
             "khớp" if (lich.ma_tram[a].astype(str) == df["ma_tram_di"]).all() and (lich.ma_tram[b].astype(str) == df["ma_tram_den"]).all() else "lệch",
             (lich.ma_tram[a].astype(str) == df["ma_tram_di"]).all() and (lich.ma_tram[b].astype(str) == df["ma_tram_den"]).all())
        them(ten, "Trạm đi có đón khách, trạm đến có trả khách, ngoài Côn Đảo",
             f"{int((~np.isin(a, di)).sum())} trạm đi, {int((~np.isin(b, den)).sum())} trạm đến sai",
             np.isin(a, di).all() and np.isin(b, den).all())
        them(ten, "Hai trạm cách ≥ 1 km (min, m)", round(float(d.min()), 1), d.min() >= 1000)
        tang_lai = [next(t for t, lo, hi in TANG if lo <= v < hi) for v in d]
        them(ten, "Tầng khớp khoảng cách tính lại", int((np.array(tang_lai) != df["tang"].to_numpy()).sum()),
             (np.array(tang_lai) == df["tang"].to_numpy()).all())
        lech = df["gio_xuat_phat"] - df["cua_so"].map(bat_dau)
        them(ten, "τ trong cửa sổ [đầu, đầu + 3600)", f"{int(lech.min())}–{int(lech.max())} s", lech.between(0, 3599).all())

    # S1, S2, M0
    mau = {t: _doc(f"truy_van_{t}.csv") for t in ["M0", "S1", "S2"]}
    for ten, df in mau.items():
        co = sinh_mau.CAC_MAU[ten][1]
        them(ten, "Cỡ mẫu", len(df), len(df) == sum(co))
        dem_tang = df["tang"].value_counts().reindex(ten_tang).fillna(0).astype(int).tolist()
        them(ten, "Số truy vấn mỗi tầng", dem_tang, dem_tang == co)
        o = df.groupby(["tang", "cua_so"]).size()
        if ten != "M0":
            them(ten, "80 truy vấn mỗi cửa sổ mỗi tầng", f"{o.min()}–{o.max()}, {len(o)} ô", len(o) == 15 and (o == 80).all())
        else:
            them(ten, "Cửa sổ chia đều trong tầng (lệch ≤ 1)",
                 f"{o.min()}–{o.max()}", all(g.max() - g.min() <= 1 for _, g in o.groupby(level=0)))
        kiem_chung(ten, df)
    cap = {t: set(zip(df["ma_tram_di"], df["ma_tram_den"])) for t, df in mau.items()}
    for p, q in [("S1", "S2"), ("M0", "S1"), ("M0", "S2")]:
        them(f"{p}, {q}", f"Không trùng cặp giữa {p} và {q}", len(cap[p] & cap[q]), not (cap[p] & cap[q]))

    # Mẫu phụ E9
    for ten, co, moi_cs in [("vung_ven", 160, 32), ("lien_tinh", 200, 40)]:
        df = _doc(f"truy_van_phu_{ten}.csv")
        them(ten, "Cỡ mẫu", len(df), len(df) == co)
        cs = df["cua_so"].value_counts()
        them(ten, f"{moi_cs} truy vấn mỗi cửa sổ", f"{cs.min()}–{cs.max()}", len(cs) == 5 and (cs == moi_cs).all())
        kiem_chung(ten, df)
        dac_biet = mau_phu.tram_vung_ven(lich) if ten == "vung_ven" else mau_phu.tram_lien_tinh(lich)
        tram_db = np.where(df["dau_dac_biet"] == "di", df["tram_di"], df["tram_den"])
        chan = (np.arange(len(df)) % 2 == 0) == (df["dau_dac_biet"] == "di").to_numpy()
        nhom = "trạm ở xã của TP.HCM" if ten == "vung_ven" else "trạm ngoài TP.HCM"
        them(ten, f"Đầu được chỉ định là {nhom} (chẵn: trạm đi, lẻ: trạm đến; phụ lục 01)", f"{int(dac_biet[tram_db].sum())}/{len(df)}",
             dac_biet[tram_db].all() and chan.all())
    df = _doc("truy_van_phu_toa_do.csv")
    them("toa_do", "Cỡ mẫu", len(df), len(df) == 200)
    cs = df["cua_so"].value_counts()
    them("toa_do", "40 truy vấn mỗi cửa sổ", f"{cs.min()}–{cs.max()}", len(cs) == 5 and (cs == 40).all())
    ma_idx = {str(m): i for i, m in enumerate(lich.ma_tram)}
    for d, tap in [("di", di), ("den", den)]:
        goc = df[f"tram_goc_{d}"].astype(str).map(ma_idx).to_numpy()
        px, py = toa_do_phang(df[f"vi_do_{d}"], df[f"kinh_do_{d}"])
        xa = float(np.hypot(px - x[goc], py - y[goc]).max())
        them("toa_do", f"Điểm {d} cách trạm gốc ≤ 500 m (lớn nhất, m; làm tròn tọa độ lệch < 0,2 m)", round(xa, 1), xa <= 500.2)
        them("toa_do", f"Trạm gốc {d} là trạm hợp lệ", int((~np.isin(goc, tap)).sum()), np.isin(goc, tap).all())
    x1, y1 = toa_do_phang(df["vi_do_di"], df["kinh_do_di"])
    x2, y2 = toa_do_phang(df["vi_do_den"], df["kinh_do_den"])
    them("toa_do", "Hai điểm cách ≥ 1 km (min, m)", round(float(np.hypot(x1 - x2, y1 - y2).min()), 1), np.hypot(x1 - x2, y1 - y2).min() >= 1000)
    lech = df["gio_xuat_phat"] - df["cua_so"].map(bat_dau)
    them("toa_do", "τ trong cửa sổ", f"{int(lech.min())}–{int(lech.max())} s", lech.between(0, 3599).all())

    # Quần thể tham chiếu và thứ tự rút từ S2
    qt = pd.read_csv(THU_MUC_MAU / "quan_the_tham_chieu_tang.csv")
    them("quan_the_tham_chieu", "Tổng N_h = 1.000.000", int(qt["N_h"].sum()), qt["N_h"].sum() == 1_000_000)
    tt = pd.read_csv(THU_MUC_MAU / "thu_tu_tu_S2.csv")
    for ten, (_, co, chia) in mau_phu.MAU_TU_S2.items():
        g = tt[tt["mau"] == ten]
        so_nhom = {"o": 15, "tang": 3, "khong": 1}[chia]
        dung = set(g["ma_truy_van"]) == set(mau["S2"]["ma_truy_van"]) and len(g) == 1200 and g["nhom"].nunique() == so_nhom
        them(ten, f"Thứ tự rút phủ đủ 1.200 truy vấn S2, {so_nhom} nhóm; cỡ cần {co}", f"{len(g)} dòng, {g['nhom'].nunique()} nhóm", dung)

    # Tổng kết
    tk = pd.concat([df.groupby(["tang", "cua_so"]).size().rename(t) for t, df in mau.items()], axis=1).reset_index()
    tk["tang"] = pd.Categorical(tk["tang"], ten_tang, ordered=True)
    tk = tk.sort_values(["tang", "cua_so"]).reset_index(drop=True)
    return pd.DataFrame(dong), tk


def chay(sinh_lai: bool = True) -> bool:
    """D1 (nếu sinh_lai) rồi D2; ghi bảng, in kết quả. True nếu mọi phép kiểm đạt."""
    from src.du_lieu.lam_sach import _ghi_md
    if sinh_lai:
        sinh_tat_ca()
    bang, tk = kiem()
    for df, ten, tieu_de in [(bang, "D_kiem_mau", "D2. Kiểm mẫu"), (tk, "D_mau_tong_ket", "D1. Số truy vấn theo tầng và cửa sổ giờ")]:
        tep = OUTPUTS / "bang" / f"{ten}.csv"
        df.to_csv(tep, index=False, encoding="utf-8")
        _ghi_md(df, tep.with_suffix(".md"), tieu_de, "Nguồn: data/processed/mau; quy tắc theo giao_thuc/giao_thuc_v2.json")
    ghi_so_lieu({"D2_so_phep_kiem": len(bang), "D2_so_phep_kiem_dat": int(bang["dat"].sum())})
    print(bang.to_string(index=False))
    print("D2:", "ĐẠT" if bang["dat"].all() else "KHÔNG ĐẠT", f"({int(bang['dat'].sum())}/{len(bang)})")
    return bool(bang["dat"].all())


if __name__ == "__main__":
    sys.exit(0 if chay("--khong-sinh" not in sys.argv) else 1)
