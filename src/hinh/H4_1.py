"""H4.1: mạng lưới xe buýt trong GTFS: đường đi (shapes) của tuyến tô theo nhóm, trạm là chấm nhỏ.

Nhóm tuyến theo địa giới hành chính của các trạm tuyến dừng (data/processed/tram_don_vi_hanh_chinh.csv, cùng cách định
nghĩa vùng ven, liên tỉnh ở phụ lục 01): liên tỉnh = có trạm ngoài TP.HCM; ra vùng ven = có trạm ở xã (không có trạm ngoài
TP.HCM); nội đô = mọi trạm ở phường; Côn Đảo = tuyến chỉ chạy trong đặc khu (không vẽ). Trạm tuyến dừng lấy từ
stop_times.txt (mọi ngày trong GTFS).
Chạy: python -s -m src.hinh.H4_1
"""
from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from src.hinh import kieu_hinh as kh
from src.tien_ich import GOC, ghi_so_lieu

GTFS = GOC / "data" / "gtfs"
NHOM = [("Nội đô (mọi trạm ở phường)", "#0072B2", 0.9), ("Ra vùng ven (có trạm ở xã)", "#009E73", 1.1),
        ("Liên tỉnh (có trạm ngoài TP.HCM)", "#D55E00", 1.3)]


def nhom_tuyen() -> pd.DataFrame:
    """Nhóm của từng route_id theo địa giới các trạm tuyến dừng."""
    kieu = {"trip_id": str, "route_id": str, "stop_id": str, "shape_id": str}
    trips = pd.read_csv(GTFS / "trips.txt", dtype=kieu)
    st = pd.read_csv(GTFS / "stop_times.txt", dtype=kieu, usecols=["trip_id", "stop_id"])
    dv = pd.read_csv(GOC / "data" / "processed" / "tram_don_vi_hanh_chinh.csv", dtype={"ma_tram": str})
    tram_tuyen = st.merge(trips[["trip_id", "route_id"]], on="trip_id")[["route_id", "stop_id"]].drop_duplicates()
    tram_tuyen = tram_tuyen.merge(dv, left_on="stop_id", right_on="ma_tram", how="left")
    ra = []
    for r, g in tram_tuyen.groupby("route_id"):
        if (g["tinh"] != "Thành phố Hồ Chí Minh").any():
            n = NHOM[2][0]
        elif (g["loai_cap_xa"] == "Đặc khu").all():
            n = "Côn Đảo (không vẽ)"
        elif (g["loai_cap_xa"] == "Xã").any():
            n = NHOM[1][0]
        else:
            n = NHOM[0][0]
        ra.append({"route_id": r, "nhom": n, "so_tram": len(g)})
    return pd.DataFrame(ra)


def ve() -> None:
    kieu = {"route_id": str, "shape_id": str}
    trips = pd.read_csv(GTFS / "trips.txt", dtype=kieu)
    shapes = pd.read_csv(GTFS / "shapes.txt", dtype={"shape_id": str}).sort_values(["shape_id", "shape_pt_sequence"])
    stops = pd.read_csv(GTFS / "stops.txt", dtype={"stop_id": str})
    nt = nhom_tuyen()
    hinh_tuyen = trips[["route_id", "shape_id"]].drop_duplicates().merge(nt, on="route_id")
    fig, ax = plt.subplots(figsize=(8, 7.5))
    dl = stops[stops["stop_lat"] > kh.VI_DO_CON_DAO]
    ax.scatter(dl["stop_lon"], dl["stop_lat"], s=1.2, color=kh.MAU_MO, alpha=0.5, linewidths=0, zorder=1)
    nhan = []
    for ten, mau, rong in NHOM:
        cac = hinh_tuyen[hinh_tuyen["nhom"] == ten]
        for sid in cac["shape_id"].unique():
            s = shapes[shapes["shape_id"] == sid]
            if s["shape_pt_lat"].min() <= kh.VI_DO_CON_DAO:
                continue
            ax.plot(s["shape_pt_lon"], s["shape_pt_lat"], color=mau, lw=rong * 0.6, alpha=0.55, zorder=2)
        nhan.append(plt.Line2D([], [], color=mau, lw=2, label=f"{ten}: {cac['route_id'].nunique()} tuyến"))
    kh.truc_ban_do(ax)
    so_tuyen = int(nt[nt["nhom"] != "Côn Đảo (không vẽ)"]["route_id"].nunique())
    ax.set_title(f"Mạng lưới {so_tuyen} tuyến xe buýt: dày ở nội đô, tỏa ra vùng ven và tỉnh lân cận")
    ax.legend(handles=nhan, fontsize=8, loc="upper right", frameon=True)
    cd = int((nt["nhom"] == "Côn Đảo (không vẽ)").sum())
    kh.ghi_chu(ax, f"Chấm xám: {kh.so(len(dl))} trạm. Không vẽ {len(stops) - len(dl)} trạm và {cd} tuyến ở Côn Đảo. "
                   "Nét đậm là đoạn nhiều tuyến chạy chung.")
    bang = nt.groupby("nhom").agg(so_tuyen=("route_id", "nunique")).reset_index()
    kh.luu(fig, "H4_1", bang)
    ghi_so_lieu({f"H4_1_so_tuyen_{i}": int(bang.set_index("nhom").loc[t, "so_tuyen"]) if t in set(bang["nhom"]) else 0
                 for i, (t, _, _) in enumerate(NHOM)} | {"H4_1_so_tuyen_con_dao": cd})


if __name__ == "__main__":
    ve()
