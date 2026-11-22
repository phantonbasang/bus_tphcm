"""Mẫu phụ theo giao thức (giao_thuc_v2.json, mau.mau_phu và mau.cach_rut_mau_tu_S2).

- quan_the_tham_chieu (1.000.000 cặp, 20261201): tỷ lệ tầng N_h/N cho trọng số hậu phân tầng.
- toa_do (200, 20261202), vung_ven (160, 20261203), lien_tinh (200, 20261204): mẫu thẩm định E9, cách rút theo
  giao_thuc/phu_luc_01.json (vùng ven = trạm ở xã; liên tỉnh = trạm ngoài TP.HCM; tọa độ = điểm quanh trạm ≤ 500 m).
- Thứ tự rút các mẫu từ S2 (google_maps, doi_chieu_r5, mo_phong_tre, do_nhay, do_toc_do): ghi ngay sau khi sinh S2,
  lấy mẫu sau E3 bằng lay_mau_tu_S2 (các truy vấn có hành trình, theo thứ tự đã ghi, đến khi đủ cỡ).
Mọi mẫu dùng lịch thứ Tư. Chạy: python -s -m src.mau.mau_phu
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src.du_lieu.lich_ngay import DATA_PROCESSED, LichChay
from src.du_lieu.mang_di_bo import M_MOI_DO, VI_DO_GOC, toa_do_phang
from src.mau.sinh_mau import CUA_SO, TANG, THU_MUC_MAU, tram_hop_le
from src.tien_ich import ghi_bang_bam, ghi_so_lieu

TEN_TPHCM = "Thành phố Hồ Chí Minh"
# ten: (hạt giống, cỡ, cách chia)
MAU_TU_S2 = {"google_maps": (20261205, 30, "o"), "doi_chieu_r5": (20261206, 200, "khong"),
             "mo_phong_tre": (20261207, 300, "o"), "do_nhay": (20261210, 300, "tang"), "do_toc_do": (20261211, 260, "khong")}


def _gio(rng, k: int) -> tuple[str, int]:
    """Cửa sổ của cặp thứ k (k mod 5) và τ rút đều theo giây trong cửa sổ."""
    ten, bat_dau = CUA_SO[k % 5]
    return ten, bat_dau + int(rng.integers(0, 3600))


def _tang(d: float) -> str:
    return next(t for t, lo, hi in TANG if lo <= d < hi)


def quan_the_tham_chieu(lich: LichChay, co: int = 1_000_000, hat_giong: int = 20261201) -> pd.DataFrame:
    """Số cặp mỗi tầng trong mẫu tham chiếu. Mỗi lô: rút mảng trạm đi rồi mảng trạm đến (đều, có hoàn lại);
    giữ cặp khác trạm và cách ≥ 1 km theo thứ tự rút đến khi đủ `co` cặp."""
    d, so_rut = khoang_cach_quan_the(lich, co, hat_giong)
    dem = [int(((d >= lo) & (d < hi)).sum()) for _, lo, hi in TANG]
    df = pd.DataFrame({"tang": [t[0] for t in TANG], "N_h": dem})
    df["ty_le"] = df["N_h"] / len(d)
    df.attrs["so_lan_rut"] = so_rut
    return df


def khoang_cach_quan_the(lich: LichChay, co: int = 1_000_000, hat_giong: int = 20261201) -> tuple[np.ndarray, int]:
    """Khoảng cách đường chim bay (m) của `co` cặp trong mẫu tham chiếu và số lần rút (dùng chung cho tỷ lệ tầng và H4.8)."""
    rng = np.random.default_rng(hat_giong)
    di, den = tram_hop_le(lich)
    x, y = toa_do_phang(lich.vi_do, lich.kinh_do)
    giu, so_rut = [], 0
    con = co
    while con > 0:
        a = di[rng.integers(len(di), size=co)]
        b = den[rng.integers(len(den), size=co)]
        so_rut += co
        d = np.hypot(x[a] - x[b], y[a] - y[b])
        d = d[(a != b) & (d >= 1000)][:con]
        giu.append(d)
        con -= len(d)
    return np.concatenate(giu), so_rut


def _cap_tram(lich, ten, hat_giong, co, chon_dau) -> pd.DataFrame:
    """Rút cặp trạm cho mẫu vùng ven / liên tỉnh. chon_dau(k) -> (tập trạm đi, tập trạm đến) cho cặp thứ k."""
    rng = np.random.default_rng(hat_giong)
    x, y = toa_do_phang(lich.vi_do, lich.kinh_do)
    da_co, dong, so_rut = set(), [], 0
    while len(dong) < co:
        k = len(dong)
        tap_di, tap_den = chon_dau(k)
        a = int(tap_di[rng.integers(len(tap_di))])
        b = int(tap_den[rng.integers(len(tap_den))])
        so_rut += 1
        ma = (str(lich.ma_tram[a]), str(lich.ma_tram[b]))
        d = float(np.hypot(x[a] - x[b], y[a] - y[b]))
        if a == b or d < 1000 or ma in da_co:
            continue
        cs, tau = _gio(rng, k)
        da_co.add(ma)
        dong.append({"mau": ten, "ma_truy_van": f"{ten}_{k:04d}", "tram_di": a, "tram_den": b, "ma_tram_di": ma[0],
                     "ma_tram_den": ma[1], "khoang_cach_m": round(d, 1), "tang": _tang(d), "cua_so": cs, "gio_xuat_phat": tau,
                     "dau_dac_biet": "di" if k % 2 == 0 else "den"})
    df = pd.DataFrame(dong)
    df.attrs["so_lan_rut"] = so_rut
    return df


def don_vi_hanh_chinh(lich) -> pd.DataFrame:
    """Tỉnh, đơn vị cấp xã, loại cấp xã của mỗi trạm (theo chỉ số trạm của lịch), từ data/processed/tram_don_vi_hanh_chinh.csv."""
    dv = pd.read_csv(DATA_PROCESSED / "tram_don_vi_hanh_chinh.csv", dtype=str).set_index("ma_tram")
    return dv.loc[lich.ma_tram.astype(str)].reset_index()


def tram_vung_ven(lich) -> np.ndarray:
    """Mặt nạ trạm nằm trong một xã của TP.HCM (phụ lục 01)."""
    dv = don_vi_hanh_chinh(lich)
    return ((dv["tinh"] == TEN_TPHCM) & (dv["loai_cap_xa"] == "Xã")).to_numpy()


def tram_lien_tinh(lich) -> np.ndarray:
    """Mặt nạ trạm nằm ngoài địa giới TP.HCM (phụ lục 01)."""
    return (don_vi_hanh_chinh(lich)["tinh"] != TEN_TPHCM).to_numpy()


def vung_ven(lich, co=160, hat_giong=20261203) -> pd.DataFrame:
    """Cặp chẵn: trạm đi ở xã, trạm đến bất kỳ; cặp lẻ: ngược lại."""
    di, den = tram_hop_le(lich)
    ven = tram_vung_ven(lich)
    di_v, den_v = di[ven[di]], den[ven[den]]
    return _cap_tram(lich, "vung_ven", hat_giong, co, lambda k: (di_v, den) if k % 2 == 0 else (di, den_v))


def lien_tinh(lich, co=200, hat_giong=20261204) -> pd.DataFrame:
    """Cặp chẵn: trạm đi ngoài TP.HCM, trạm đến bất kỳ; cặp lẻ: ngược lại."""
    di, den = tram_hop_le(lich)
    lt = tram_lien_tinh(lich)
    di_l, den_l = di[lt[di]], den[lt[den]]
    return _cap_tram(lich, "lien_tinh", hat_giong, co, lambda k: (di_l, den) if k % 2 == 0 else (di, den_l))


def ve_kinh_vi_do(x, y):
    """Phép chiếu ngược của toa_do_phang: (x, y) mét -> (vĩ độ, kinh độ)."""
    return np.asarray(y) / M_MOI_DO, np.asarray(x) / (M_MOI_DO * np.cos(np.radians(VI_DO_GOC)))


def toa_do(lich, co=200, hat_giong=20261202, ban_kinh=500.0) -> pd.DataFrame:
    """Mỗi đầu: rút đều một trạm hợp lệ (trạm đi / trạm đến), rồi một điểm đều trong hình tròn bán kính 500 m quanh trạm
    (góc = 2π·U₁, bán kính = 500·√U₂); tọa độ làm tròn 6 chữ số; cặp < 1 km thì bỏ cả cặp."""
    rng = np.random.default_rng(hat_giong)
    di, den = tram_hop_le(lich)
    x, y = toa_do_phang(lich.vi_do, lich.kinh_do)
    so_rut = 0

    def diem(tap):
        s = int(tap[rng.integers(len(tap))])
        goc = 2 * np.pi * rng.random()
        r = ban_kinh * np.sqrt(rng.random())
        v, k = ve_kinh_vi_do(x[s] + r * np.cos(goc), y[s] + r * np.sin(goc))
        v, k = round(float(v), 6), round(float(k), 6)
        px, py = toa_do_phang(np.array([v]), np.array([k]))
        return s, v, k, float(px[0]), float(py[0]), float(np.hypot(px[0] - x[s], py[0] - y[s]))

    dong = []
    while len(dong) < co:
        so_rut += 1
        s1, v1, k1, x1, y1, d1 = diem(di)
        s2, v2, k2, x2, y2, d2 = diem(den)
        d = float(np.hypot(x1 - x2, y1 - y2))
        if d < 1000:
            continue
        k = len(dong)
        cs, tau = _gio(rng, k)
        dong.append({"mau": "toa_do", "ma_truy_van": f"toa_do_{k:04d}", "vi_do_di": v1, "kinh_do_di": k1, "vi_do_den": v2,
                     "kinh_do_den": k2, "khoang_cach_m": round(d, 1), "tram_goc_di": str(lich.ma_tram[s1]),
                     "cach_tram_goc_di_m": round(d1, 1), "tram_goc_den": str(lich.ma_tram[s2]),
                     "cach_tram_goc_den_m": round(d2, 1), "tang": _tang(d), "cua_so": cs, "gio_xuat_phat": tau})
    df = pd.DataFrame(dong)
    df.attrs["so_lan_rut"] = so_rut
    return df


def thu_tu_tu_S2(s2: pd.DataFrame) -> pd.DataFrame:
    """Thứ tự rút của các mẫu lấy từ S2 (ghi trước E3). Mỗi nhóm: truy vấn xếp theo ma_truy_van rồi hoán vị."""
    ten_tang, ten_cs = [t[0] for t in TANG], [c[0] for c in CUA_SO]
    dong = []
    for ten, (hat_giong, _, chia) in MAU_TU_S2.items():
        rng = np.random.default_rng(hat_giong)
        if chia == "o":
            nhom = [(f"{t}|{c}", s2[(s2.tang == t) & (s2.cua_so == c)]) for t in ten_tang for c in ten_cs]
        elif chia == "tang":
            nhom = [(t, s2[s2.tang == t]) for t in ten_tang]
        else:
            nhom = [("tat_ca", s2)]
        for ten_nhom, g in nhom:
            ma = g["ma_truy_van"].sort_values().to_numpy()
            for i, m in enumerate(ma[rng.permutation(len(ma))]):
                dong.append({"mau": ten, "nhom": ten_nhom, "thu_tu": i, "ma_truy_van": m})
    return pd.DataFrame(dong)


def lay_mau_tu_S2(ten: str, co_hanh_trinh: set) -> list[str]:
    """Sau E3: lấy theo thứ tự đã ghi các truy vấn có hành trình đến khi đủ cỡ (chia đều theo nhóm)."""
    _, co, _ = MAU_TU_S2[ten]
    tt = pd.read_csv(THU_MUC_MAU / "thu_tu_tu_S2.csv")
    tt = tt[tt["mau"] == ten]
    so_nhom = tt["nhom"].nunique()
    moi_nhom = co // so_nhom
    kq = []
    for _, g in tt.groupby("nhom", sort=False):
        chon = [m for m in g.sort_values("thu_tu")["ma_truy_van"] if m in co_hanh_trinh][:moi_nhom]
        if len(chon) < moi_nhom:
            raise ValueError(f"{ten}: nhóm {g['nhom'].iloc[0]} chỉ có {len(chon)} truy vấn có hành trình")
        kq += chon
    return kq


def chay() -> None:
    """Sinh quần thể tham chiếu, ba mẫu E9 và thứ tự rút các mẫu từ S2; ghi data/processed/mau và mã băm."""
    lich = LichChay.nap(DATA_PROCESSED / "lich_chay_T4.npz")
    THU_MUC_MAU.mkdir(parents=True, exist_ok=True)
    tep, so = [], {}
    qt = quan_the_tham_chieu(lich)
    t = THU_MUC_MAU / "quan_the_tham_chieu_tang.csv"
    qt.to_csv(t, index=False, encoding="utf-8")
    tep.append(t)
    so["D_quan_the_so_lan_rut"] = int(qt.attrs["so_lan_rut"])
    so |= {f"D_quan_the_ty_le_{r.tang}": round(float(r.ty_le), 6) for r in qt.itertuples()}
    print(qt.to_string(index=False))
    for ten, ham in [("toa_do", toa_do), ("vung_ven", vung_ven), ("lien_tinh", lien_tinh)]:
        df = ham(lich)
        t = THU_MUC_MAU / f"truy_van_phu_{ten}.csv"
        df.to_csv(t, index=False, encoding="utf-8")
        tep.append(t)
        so |= {f"D_{ten}_so_truy_van": len(df), f"D_{ten}_so_lan_rut": int(df.attrs["so_lan_rut"])}
        print(ten, len(df), "truy vấn,", df.attrs["so_lan_rut"], "lần rút;", df["tang"].value_counts().to_dict())
    s2 = pd.read_csv(THU_MUC_MAU / "truy_van_S2.csv")
    tt = thu_tu_tu_S2(s2)
    t = THU_MUC_MAU / "thu_tu_tu_S2.csv"
    tt.to_csv(t, index=False, encoding="utf-8")
    tep.append(t)
    print("Thứ tự rút từ S2:", tt.groupby("mau").size().to_dict())
    ghi_bang_bam(tep, ghi_chu="D1 mẫu phụ")
    ghi_so_lieu(so)


if __name__ == "__main__":
    chay()
