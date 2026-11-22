"""A3b và FIFO: hai phép kiểm lịch trình trên bộ GTFS (đọc data/gtfs, không sửa).

- A3b (Kế hoạch v5, IX, D1): thời gian chạy hết tuyến có khác nhau giữa các chuyến trong ngày không.
  Nếu không khác thì giờ cao điểm (06:30, 17:00) bị tính lạc quan; ghi là hạn chế.
- FIFO (Brief thuật toán, A6): trong mỗi route pattern (cùng tuyến, cùng dãy trạm), chuyến xuất phát trước
  thì tới mọi trạm không muộn hơn chuyến xuất phát sau. Pattern vi phạm được tách thành pattern con thỏa FIFO
  (hàm tach_fifo, dùng ở giai đoạn C).
Chạy trên đủ 5 loại ngày (T2, T4, T6, T7, CN; ngày cụ thể theo src.du_lieu.lich_ngay.CAC_NGAY); mọi bảng có cột loai_ngay.
Chạy: python -m src.du_lieu.kiem_lich_trinh
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from src.tien_ich import GOC, OUTPUTS, ghi_so_lieu

THU_MUC_GTFS = GOC / "data" / "gtfs"
# Năm cửa sổ giờ xuất phát ±30 phút (CLAUDE.md, mục giao thức)
CUA_SO = {"06:30": (360, 420), "09:00": (510, 570), "12:00": (690, 750), "17:00": (990, 1050), "21:00": (1230, 1290)}


def doc_giay(gio: pd.Series) -> np.ndarray:
    """Đổi 'GG:PP:SS' (giờ có thể > 24) thành số giây."""
    t = gio.str.split(":", expand=True).astype(int)
    return (t[0] * 3600 + t[1] * 60 + t[2]).to_numpy()


def chuyen_trong_ngay(ngay: pd.Timestamp) -> pd.DataFrame:
    """Các chuyến GTFS chạy trong ngày đã cho (theo calendar.txt)."""
    cal = pd.read_csv(THU_MUC_GTFS / "calendar.txt", dtype={"start_date": str, "end_date": str})
    thu = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"][ngay.day_of_week]
    s = ngay.strftime("%Y%m%d")
    dv = set(cal.loc[(cal[thu] == 1) & (cal["start_date"] <= s) & (cal["end_date"] >= s), "service_id"])
    trips = pd.read_csv(THU_MUC_GTFS / "trips.txt", dtype=str)
    return trips[trips["service_id"].isin(dv)]


def doc_stop_times(trip_ids: set[str]) -> pd.DataFrame:
    """stop_times của các chuyến đã chọn, kèm giây đến, sắp theo chuyến và thứ tự trạm."""
    st = pd.read_csv(THU_MUC_GTFS / "stop_times.txt", dtype={"trip_id": str, "stop_id": str, "arrival_time": str})
    st = st[st["trip_id"].isin(trip_ids)].copy()
    st["giay"] = doc_giay(st["arrival_time"])
    return st.sort_values(["trip_id", "stop_sequence"]).reset_index(drop=True)


# ---------------- A3b ----------------

def thoi_gian_chay_theo_gio(trips: pd.DataFrame, st: pd.DataFrame, ngay: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """Thời gian chạy hết tuyến của từng chuyến, so với chuyến nhanh nhất cùng chiều (cùng shape)."""
    dc = st.groupby("trip_id").agg(xuat=("giay", "first"), ve=("giay", "last")).reset_index()
    c = dc.merge(trips[["trip_id", "route_id", "shape_id"]], on="trip_id")
    c["phut_chay"] = (c["ve"] - c["xuat"]) / 60
    c["gio_xuat"] = (c["xuat"] // 3600) % 24
    c["phut_xuat"] = c["xuat"] / 60
    nhom = c.groupby("shape_id")["phut_chay"]
    c["ti_le_so_nhanh_nhat"] = c["phut_chay"] / nhom.transform("min")
    theo_chieu = c.groupby("shape_id").agg(so_chuyen=("trip_id", "size"), so_muc_thoi_gian=("phut_chay", "nunique"),
                                           min_phut=("phut_chay", "min"), max_phut=("phut_chay", "max")).reset_index()
    theo_chieu["co_thay_doi"] = theo_chieu["so_muc_thoi_gian"] > 1
    theo_gio = c.groupby("gio_xuat").agg(so_chuyen=("trip_id", "size"),
                                         ti_le_trung_binh=("ti_le_so_nhanh_nhat", "mean"),
                                         ti_le_trung_vi=("ti_le_so_nhanh_nhat", "median"),
                                         phan_tram_chuyen_cham_hon=("ti_le_so_nhanh_nhat", lambda x: (x > 1).mean() * 100)
                                         ).reset_index()
    dong = []
    for ten, (a, b) in CUA_SO.items():
        x = c[(c["phut_xuat"] >= a) & (c["phut_xuat"] < b)]["ti_le_so_nhanh_nhat"]
        dong.append({"cua_so": ten, "so_chuyen": len(x), "ti_le_trung_binh": x.mean(), "ti_le_trung_vi": x.median(),
                     "phan_tram_chuyen_cham_hon_nhanh_nhat": (x > 1).mean() * 100, "ti_le_lon_nhat": x.max()})
    cs = pd.DataFrame(dong)
    tong = pd.DataFrame([
        ("Ngày", ngay.date().isoformat()),
        ("Số chuyến chạy trong ngày", len(c)),
        ("Số chiều (shape) có chuyến", len(theo_chieu)),
        ("Chiều mọi chuyến cùng thời gian chạy", int((~theo_chieu["co_thay_doi"]).sum())),
        ("Chiều có thời gian chạy thay đổi giữa các chuyến", int(theo_chieu["co_thay_doi"].sum())),
        ("Chuyến chậm hơn chuyến nhanh nhất cùng chiều (%)", round(float((c["ti_le_so_nhanh_nhat"] > 1).mean() * 100), 2)),
        ("Tỷ lệ thời gian chạy / nhanh nhất: trung bình toàn ngày", round(float(c["ti_le_so_nhanh_nhat"].mean()), 4)),
    ], columns=["chi_so", "gia_tri"])
    return {"tong": tong, "theo_cua_so": cs.round(4), "theo_gio": theo_gio.round(4), "theo_chieu": theo_chieu}


# ---------------- FIFO ----------------

def tach_pattern(trips: pd.DataFrame, st: pd.DataFrame) -> dict[tuple, np.ndarray]:
    """Gom chuyến theo route pattern (tuyến + dãy trạm). Trả về {pattern: ma trận giây (chuyến × trạm)} kèm mã chuyến."""
    day_tram = st.groupby("trip_id")["stop_id"].agg(tuple)
    t = trips.set_index("trip_id").loc[day_tram.index, "route_id"]
    nhom: dict[tuple, list[str]] = {}
    for tid, rid, ds in zip(day_tram.index, t.to_numpy(), day_tram.to_numpy()):
        nhom.setdefault((rid, ds), []).append(tid)
    giay = st.groupby("trip_id")["giay"].agg(lambda x: x.to_numpy())
    kq = {}
    for k, tids in nhom.items():
        M = np.vstack([giay[t_] for t_ in tids])
        thu_tu = np.lexsort(M.T[::-1])            # sắp theo giờ ở trạm đầu, rồi các trạm sau
        kq[k] = (np.asarray(tids)[thu_tu], M[thu_tu])
    return kq


def vi_pham_fifo(M: np.ndarray) -> int:
    """Số cặp chuyến liền nhau (đã sắp theo giờ xuất phát) mà chuyến sau tới một trạm nào đó sớm hơn chuyến trước."""
    if len(M) < 2:
        return 0
    return int((np.diff(M, axis=0) < 0).any(axis=1).sum())


def tach_fifo(M: np.ndarray) -> list[list[int]]:
    """Tách các chuyến (đã sắp theo giờ xuất phát) thành ít nhóm con thỏa FIFO bằng cách xếp tham lam."""
    nhom: list[list[int]] = []
    for i in range(len(M)):
        for g in nhom:
            if (M[i] >= M[g[-1]]).all():
                g.append(i)
                break
        else:
            nhom.append([i])
    return nhom


def kiem_fifo(trips: pd.DataFrame, st: pd.DataFrame, ngay: pd.Timestamp) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Kiểm FIFO trên mọi pattern; trả về (bảng tổng, danh sách pattern vi phạm)."""
    p = tach_pattern(trips, st)
    dong = []
    so_sau_tach = 0
    for (rid, ds), (tids, M) in p.items():
        v = vi_pham_fifo(M)
        con = tach_fifo(M) if v else [list(range(len(M)))]
        so_sau_tach += len(con)
        if v:
            dong.append({"route_id": rid, "so_tram": len(ds), "so_chuyen": len(M), "so_cap_vuot": v,
                         "so_pattern_con": len(con)})
    vp = pd.DataFrame(dong, columns=["route_id", "so_tram", "so_chuyen", "so_cap_vuot", "so_pattern_con"])
    tong = pd.DataFrame([
        ("Ngày", ngay.date().isoformat()),
        ("Số route pattern", len(p)),
        ("Số pattern vi phạm FIFO", len(vp)),
        ("Số cặp chuyến liền nhau vượt nhau", int(vp["so_cap_vuot"].sum()) if len(vp) else 0),
        ("Số pattern sau khi tách", so_sau_tach),
    ], columns=["chi_so", "gia_tri"])
    return tong, vp


def chay() -> bool:
    """Chạy A3b và FIFO trên 5 loại ngày, ghi bảng ra outputs/bang (cột loai_ngay). Phép đo, không có ngưỡng đạt."""
    from src.du_lieu.lam_sach import _ghi_md
    from src.du_lieu.lich_ngay import CAC_NGAY, NAM_LOAI_NGAY

    gom = {k: [] for k in ["tong", "theo_cua_so", "theo_gio", "theo_chieu", "fifo", "vp"]}
    so = {}
    for ten in NAM_LOAI_NGAY:
        ngay = pd.Timestamp(CAC_NGAY[ten])
        trips = chuyen_trong_ngay(ngay)
        st = doc_stop_times(set(trips["trip_id"]))
        a3b = thoi_gian_chay_theo_gio(trips, st, ngay)
        tong_fifo, vp = kiem_fifo(trips, st, ngay)
        for k, df in [("tong", a3b["tong"]), ("theo_cua_so", a3b["theo_cua_so"]), ("theo_gio", a3b["theo_gio"]),
                      ("theo_chieu", a3b["theo_chieu"]), ("fifo", tong_fifo), ("vp", vp)]:
            gom[k].append(df.assign(loai_ngay=ten)[["loai_ngay", *df.columns]])
        t = dict(zip(a3b["tong"]["chi_so"], a3b["tong"]["gia_tri"]))
        f = dict(zip(tong_fifo["chi_so"], tong_fifo["gia_tri"]))
        cs = a3b["theo_cua_so"].set_index("cua_so")
        so |= {
            f"A3b_{ten}_so_chieu_thoi_gian_thay_doi": int(t["Chiều có thời gian chạy thay đổi giữa các chuyến"]),
            f"A3b_{ten}_so_chieu": int(t["Số chiều (shape) có chuyến"]),
            **{f"A3b_{ten}_ti_le_tb_cua_so_{c.replace(':', '')}": float(cs.loc[c, "ti_le_trung_binh"]) for c in CUA_SO},
            f"FIFO_{ten}_so_pattern": int(f["Số route pattern"]), f"FIFO_{ten}_so_pattern_vi_pham": int(f["Số pattern vi phạm FIFO"]),
            f"FIFO_{ten}_so_cap_vuot": int(f["Số cặp chuyến liền nhau vượt nhau"]),
            f"FIFO_{ten}_so_pattern_sau_tach": int(f["Số pattern sau khi tách"]),
        }
    bang = {k: pd.concat(v, ignore_index=True) for k, v in gom.items()}
    b = OUTPUTS / "bang"
    for ten, k, td in [("A3b_tong_ket", "tong", "A3b. Thời gian chạy hết tuyến có đổi theo giờ không (5 loại ngày)"),
                       ("A3b_theo_cua_so", "theo_cua_so", "A3b. Tỷ lệ thời gian chạy / chuyến nhanh nhất, theo cửa sổ giờ (5 loại ngày)"),
                       ("A3b_theo_gio", "theo_gio", "A3b. Tỷ lệ thời gian chạy / chuyến nhanh nhất, theo giờ xuất bến (5 loại ngày)"),
                       ("FIFO_tong_ket", "fifo", "FIFO. Chuyến cùng route pattern không vượt nhau (Brief A6), 5 loại ngày"),
                       ("FIFO_pattern_vi_pham", "vp", "FIFO. Các pattern vi phạm (5 loại ngày)")]:
        bang[k].to_csv(b / f"{ten}.csv", index=False, encoding="utf-8")
        _ghi_md(bang[k], b / f"{ten}.md", td)
    bang["theo_chieu"].to_csv(b / "A3b_theo_chieu.csv", index=False, encoding="utf-8")
    ghi_so_lieu(so)
    with pd.option_context("display.width", 200):
        print("A3b:\n", bang["tong"].to_string(index=False))
        print("\nTheo cửa sổ giờ:\n", bang["theo_cua_so"].to_string(index=False))
        print("\nFIFO:\n", bang["fifo"].to_string(index=False))
        if len(bang["vp"]):
            print("\nPattern vi phạm:\n", bang["vp"].to_string(index=False))
    return True


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
