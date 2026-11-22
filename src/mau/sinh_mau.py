"""Sinh mẫu truy vấn theo đặc tả giao thức bản 2 (mục 1, 3.2, 3.3, 3.6).

- Quần thể (mục 1): trạm đi có đón khách, trạm đến có trả khách, cách nhau ≥ 1 km đường chim bay, không thuộc Côn Đảo.
  Đón/trả xét trên lịch thứ Tư (lịch của kết quả chính).
- Phân tầng (mục 3.2): < 5 km, 5–15 km, > 15 km. Trong mỗi tầng: rút ngẫu nhiên đều có hoàn lại trạm đi rồi trạm đến
  bằng numpy.random.default_rng(hạt_giống), loại cặp không thỏa quần thể, không thuộc tầng, trùng cặp đã có hoặc thuộc
  tập loại trừ; rút đến khi đủ. Các tầng rút lần lượt theo thứ tự trên với cùng một bộ sinh số.
- Cửa sổ giờ (mục 3.3): cặp thứ k được nhận trong tầng thuộc cửa sổ k mod 5 (chia đều); τ rút đều theo giây
  trong cửa sổ, ngay sau khi cặp được nhận.
- Khoảng cách đường chim bay tính trên phép chiếu phẳng toa_do_phang (như mạng đi bộ A6).
- Tách mẫu (giao thức mau.khong_trung): S1 loại cặp của M0; S2 loại cặp của M0 và S1 (cặp có thứ tự, bỏ qua giờ).
Chạy: python -m src.mau.sinh_mau M0 | S1 | S2
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from src.du_lieu.lich_ngay import DATA_PROCESSED, LichChay
from src.du_lieu.mang_di_bo import toa_do_phang
from src.tien_ich import ghi_bang_bam, ghi_so_lieu

THU_MUC_MAU = DATA_PROCESSED / "mau"
CUA_SO = [("06:30", 6 * 3600), ("09:00", 8 * 3600 + 1800), ("12:00", 11 * 3600 + 1800),
          ("17:00", 16 * 3600 + 1800), ("21:00", 20 * 3600 + 1800)]     # tên, giây bắt đầu; mỗi cửa sổ 3.600 s
TANG = [("<5km", 1000.0, 5000.0), ("5-15km", 5000.0, 15000.0), (">15km", 15000.0, float("inf"))]
# Mẫu theo đặc tả: hạt giống và cỡ mỗi tầng
CAC_MAU = {"M0": (20261212, [67, 67, 66]), "S1": (20261121, [400, 400, 400]), "S2": (20261122, [400, 400, 400])}


def tram_hop_le(lich: LichChay):
    """Chỉ số trạm đi hợp lệ (có đón khách) và trạm đến hợp lệ (có trả khách), ngoài Côn Đảo."""
    co_len = np.zeros(lich.so_tram, bool)
    co_xuong = np.zeros(lich.so_tram, bool)
    for t, l, x in zip(lich.tuyen_tram, lich.tuyen_len, lich.tuyen_xuong):
        co_len[t[l]] = True
        co_xuong[t[x]] = True
    dat_lien = lich.vi_do > 9.5
    return np.nonzero(co_len & dat_lien)[0], np.nonzero(co_xuong & dat_lien)[0]


def sinh_mau(lich: LichChay, ten: str, hat_giong: int, so_moi_tang: list[int], loai_tru: set | None = None) -> pd.DataFrame:
    """Sinh một mẫu theo đặc tả. loai_tru: tập cặp (mã trạm đi, mã trạm đến) không được rút."""
    rng = np.random.default_rng(hat_giong)
    di, den = tram_hop_le(lich)
    x, y = toa_do_phang(lich.vi_do, lich.kinh_do)
    loai_tru = set(loai_tru or ())
    da_co: set = set()
    dong = []
    so_lan_rut = so_loai_tru = 0
    for (ten_tang, lo, hi), can in zip(TANG, so_moi_tang):
        k = 0
        while k < can:
            a = int(di[rng.integers(len(di))])
            b = int(den[rng.integers(len(den))])
            so_lan_rut += 1
            ma = (str(lich.ma_tram[a]), str(lich.ma_tram[b]))
            d = float(np.hypot(x[a] - x[b], y[a] - y[b]))
            if a == b or d < 1000 or not (lo <= d < hi) or ma in da_co:
                continue
            if ma in loai_tru:
                so_loai_tru += 1
                continue
            ten_cs, bat_dau = CUA_SO[k % 5]
            tau = bat_dau + int(rng.integers(0, 3600))
            da_co.add(ma)
            dong.append({"mau": ten, "ma_truy_van": f"{ten}_{len(dong):04d}", "tram_di": a, "tram_den": b,
                         "ma_tram_di": ma[0], "ma_tram_den": ma[1], "khoang_cach_m": round(d, 1), "tang": ten_tang,
                         "cua_so": ten_cs, "gio_xuat_phat": tau})
            k += 1
    df = pd.DataFrame(dong)
    df.attrs["so_lan_rut"] = so_lan_rut
    df.attrs["so_loai_tru"] = so_loai_tru
    return df


def cap_cua(*cac_ten: str) -> set:
    """Tập cặp (mã trạm đi, mã trạm đến) của các mẫu đã sinh."""
    cap = set()
    for ten in cac_ten:
        df = pd.read_csv(THU_MUC_MAU / f"truy_van_{ten}.csv", dtype={"ma_tram_di": str, "ma_tram_den": str})
        cap |= set(zip(df["ma_tram_di"], df["ma_tram_den"]))
    return cap


# Mẫu phải loại cặp của các mẫu sinh trước (giao thức: mau.khong_trung)
LOAI_TRU = {"M0": (), "S1": ("M0",), "S2": ("M0", "S1")}


def chay(ten: str = "M0") -> pd.DataFrame:
    """Sinh mẫu `ten` theo CAC_MAU, ghi data/processed/mau/truy_van_<ten>.csv và mã băm."""
    hat_giong, so_moi_tang = CAC_MAU[ten]
    lich = LichChay.nap(DATA_PROCESSED / "lich_chay_T4.npz")
    df = sinh_mau(lich, ten, hat_giong, so_moi_tang, cap_cua(*LOAI_TRU[ten]))
    THU_MUC_MAU.mkdir(parents=True, exist_ok=True)
    tep = THU_MUC_MAU / f"truy_van_{ten}.csv"
    df.to_csv(tep, index=False, encoding="utf-8")
    ghi_bang_bam([tep], ghi_chu=f"mẫu {ten}, hạt giống {hat_giong}")
    ghi_so_lieu({f"D_{ten}_so_truy_van": len(df), f"D_{ten}_so_lan_rut": int(df.attrs["so_lan_rut"]),
                 f"D_{ten}_so_lan_rut_trung_mau_truoc": int(df.attrs["so_loai_tru"])})
    print(df.groupby(["tang", "cua_so"]).size().unstack().to_string())
    print("Số truy vấn:", len(df), "| số lần rút:", df.attrs["so_lan_rut"],
          "| bị loại vì trùng", LOAI_TRU[ten] or "-", ":", df.attrs["so_loai_tru"], "| tệp:", tep)
    return df


if __name__ == "__main__":
    chay(sys.argv[1] if len(sys.argv) > 1 else "M0")
