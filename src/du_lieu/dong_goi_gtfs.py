"""A4. Đóng gói GTFS từ các bảng đã làm sạch (A2) và giờ đến trạm (A3).

Logic chuyển từ notebook cũ 4.gtfs.ipynb (F:\\Luan van new), bỏ đường dẫn cứng, bỏ phần vẽ hình.
Đầu vào: data/interim/sach/*.parquet, data/processed/{diem_dung,gio_den_tram,chieu_pham_vi}.parquet.
Đầu ra: data/gtfs/*.txt, data/gtfs_tphcm.zip, outputs/bang/A4_*.{csv,md}.
Chạy: python -m src.du_lieu.dong_goi_gtfs
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

from src.du_lieu.lam_sach import COT_THU, KHOA_CHIEU, KHOA_LICH, _ghi_md
from src.du_lieu.noi_suy import DATA_PROCESSED, M_MOI_DO, NHOM_GIU, VI_DO_GOC
from src.tien_ich import DATA_INTERIM, GOC, KIEM_NOI_BO, OUTPUTS, ghi_bang_bam, ghi_so_lieu

THU_MUC_SACH = DATA_INTERIM / "sach"
THU_MUC_GTFS = GOC / "data" / "gtfs"
TEP_ZIP = GOC / "data" / "gtfs_tphcm.zip"
# Kiểm code (quy tắc 11): dữ liệu cũ, chỉ đọc (quy tắc 1); kết quả chỉ ghi vào outputs/log/kiem_noi_bo
THU_MUC_GTFS_CU = Path(r"F:\Luan van new\data\gtfs")

MA_DON_VI = "TTQLGTCC"
NGAY_DAU_BO_DU_LIEU = pd.Timestamp("2026-10-10")   # ngày dựng bộ dữ liệu (sau ngày tải 09/10)
NGAY_CUOI_BO_DU_LIEU = pd.Timestamp("2026-12-31")  # hết năm 2026, cũng là hết đợt miễn vé
TEN_THU_GTFS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
NGUOI_DUNG = "Luận văn tốt nghiệp: hệ thống trợ lý tìm kiếm và đề xuất lộ trình xe buýt TP.HCM"
DIA_CHI_NGUON = "https://ebms.vn"

# Điều kiện đạt A4 (Kế hoạch v5, III.1)
KY_VONG = {"so_tuyen": 166, "so_tram": 5870, "so_chuyen": 20366}


def ghi_tep(bang: pd.DataFrame, ten: str) -> None:
    """Ghi một bảng thành tệp GTFS (UTF-8, phân cách dấu phẩy, xuống dòng LF)."""
    bang.to_csv(THU_MUC_GTFS / ten, index=False, encoding="utf-8", lineterminator="\n")


def mau_chu(ma: str) -> str:
    """Chữ đen hoặc trắng sao cho đọc được trên màu nền của tuyến."""
    if len(ma) != 6:
        return ""
    r, g, b = (int(ma[i:i + 2], 16) for i in (0, 2, 4))
    return "000000" if 0.299 * r + 0.587 * g + 0.114 * b > 150 else "FFFFFF"


def tao_agency_routes(tuyen: pd.DataFrame):
    """agency.txt (một đơn vị quản lý) và routes.txt (tuyến trong phạm vi, route_type 3 = xe buýt)."""
    agency = pd.DataFrame([{"agency_id": MA_DON_VI,
                            "agency_name": "Trung tâm Quản lý giao thông công cộng Thành phố Hồ Chí Minh",
                            "agency_url": "https://buyttphcm.com.vn", "agency_timezone": "Asia/Ho_Chi_Minh",
                            "agency_lang": "vi"}])
    t = tuyen[tuyen["nhom_tuyen"].isin(NHOM_GIU)].copy()
    don_vi = (t["don_vi_van_hanh"].fillna("").astype(str)
              .str.replace(r",?\s*ĐT:\s*[0-9 ().]+", "; ", regex=True)
              .str.replace(r"\s+", " ", regex=True).str.strip("; "))
    mau = t["mau"].fillna("").astype(str).str.strip().str.lstrip("#").str.upper()
    mau = mau.where(mau.str.fullmatch(r"[0-9A-F]{6}"), "")
    routes = pd.DataFrame({
        "route_id": t["route_id"].to_numpy(), "agency_id": MA_DON_VI,
        "route_short_name": t["so_hieu"].to_numpy(), "route_long_name": t["ten_tuyen"].to_numpy(),
        "route_desc": np.where(don_vi != "", "Đơn vị vận hành: " + don_vi, ""), "route_type": 3,
        "route_color": mau.to_numpy(), "route_text_color": mau.map(mau_chu).to_numpy(),
    })
    return agency, routes


def _dia_chi(d) -> str:
    """Ghép số nhà, đường, phường, khu vực thành một dòng địa chỉ."""
    return ", ".join(str(d[c]).strip() for c in ["so_nha", "duong", "phuong", "khu_vuc"]
                     if pd.notna(d[c]) and str(d[c]).strip())


def tao_stops(tram: pd.DataFrame, gio_den: pd.DataFrame) -> pd.DataFrame:
    """stops.txt: mọi trạm có mặt trong lịch trình của các chuyến xuất GTFS."""
    t = tram[tram["stop_id"].isin(set(gio_den["stop_id"]))].copy()
    return pd.DataFrame({
        "stop_id": t["stop_id"].to_numpy(), "stop_code": t["ma_tram"].fillna("").to_numpy(),
        "stop_name": t["ten_tram"].to_numpy(), "stop_desc": t.apply(_dia_chi, axis=1).to_numpy(),
        "stop_lat": t["lat"].round(6).to_numpy(), "stop_lon": t["lng"].round(6).to_numpy(),
        "wheelchair_boarding": np.where(t["ho_tro_khuyet_tat"], 1, 0),
    }), t


def tao_calendar(lich: pd.DataFrame, gio_den: pd.DataFrame):
    """calendar.txt: mỗi lịch eBMS là một dịch vụ; bỏ lịch hết hạn trước ngày đầu bộ dữ liệu."""
    chuyen = gio_den[["ma_chuyen", "route_id", "route_var_id", "timetable_id"]].drop_duplicates("ma_chuyen")
    lg = lich.merge(chuyen[KHOA_LICH].drop_duplicates(), on=KHOA_LICH, how="inner").copy()
    lich_bo = lg[~(lg["ngay_ket_thuc"].isna() | (lg["ngay_ket_thuc"] >= NGAY_DAU_BO_DU_LIEU))]
    lg = lg.drop(lich_bo.index)
    chuyen_bo = chuyen.merge(lich_bo[KHOA_LICH], on=KHOA_LICH, how="inner")
    chuyen = chuyen.merge(lg[KHOA_LICH], on=KHOA_LICH, how="inner")
    lg["service_id"] = lg["route_id"].astype(str) + "_" + lg["timetable_id"].astype(str)
    lg["ngay_dau"] = lg["ngay_bat_dau"].fillna(NGAY_DAU_BO_DU_LIEU).clip(lower=NGAY_DAU_BO_DU_LIEU)
    lg["ngay_cuoi"] = lg["ngay_ket_thuc"].fillna(NGAY_CUOI_BO_DU_LIEU).clip(upper=NGAY_CUOI_BO_DU_LIEU)
    cal = pd.DataFrame({"service_id": lg["service_id"].to_numpy()})
    for c, ten in zip(COT_THU, TEN_THU_GTFS):
        cal[ten] = lg[c].astype(int).to_numpy()
    cal["start_date"] = lg["ngay_dau"].dt.strftime("%Y%m%d").to_numpy()
    cal["end_date"] = lg["ngay_cuoi"].dt.strftime("%Y%m%d").to_numpy()
    return cal, lg, chuyen, lich_bo, chuyen_bo


def tao_trips(chieu: pd.DataFrame, chuyen: pd.DataFrame):
    """trips.txt: mỗi chuyến một dòng; tuyến có hai chiều cùng hướng thì gán lại hướng 0/1."""
    c = chieu.copy()
    thu_tu = c.groupby("route_id")["route_var_id"].rank(method="first").astype(int) - 1
    so_huong = c.groupby("route_id")["direction_id"].transform("nunique")
    so_chieu = c.groupby("route_id")["direction_id"].transform("size")
    gan_lai = (so_chieu > 1) & (so_huong == 1)
    c["huong_gtfs"] = np.where(gan_lai, thu_tu, c["direction_id"])
    c["bien_hieu"] = c["tram_cuoi"].fillna(c["ten_chieu"])
    c["shape_id"] = c["route_id"].astype(str) + "_" + c["route_var_id"].astype(str)
    g = chuyen.merge(c[KHOA_CHIEU + ["huong_gtfs", "bien_hieu", "shape_id"]], on=KHOA_CHIEU, how="left",
                     validate="many_to_one")
    trips = pd.DataFrame({
        "route_id": g["route_id"].to_numpy(),
        "service_id": (g["route_id"].astype(str) + "_" + g["timetable_id"].astype(str)).to_numpy(),
        "trip_id": g["ma_chuyen"].to_numpy(), "trip_headsign": g["bien_hieu"].to_numpy(),
        "direction_id": g["huong_gtfs"].astype(int).to_numpy(), "shape_id": g["shape_id"].to_numpy(),
    })
    return trips, int(gan_lai.sum()), c


def _tang_ngat(cot: pd.Series) -> pd.Series:
    """Quãng đường tăng ngặt theo thứ tự trạm: trùng trạm trước thì cộng 0,1 m."""
    v = cot.to_numpy().copy()
    for i in range(1, len(v)):
        if v[i] <= v[i - 1]:
            v[i] = round(v[i - 1] + 0.1, 1)
    return pd.Series(v, index=cot.index)


def tao_stop_times(diem_dung: pd.DataFrame, gio_den: pd.DataFrame, trips: pd.DataFrame):
    """stop_times.txt: giờ đến từng trạm; trạm không đón trả có pickup/drop_off = 1; timepoint ở đầu, cuối."""
    dd = diem_dung.sort_values(KHOA_CHIEU + ["thu_tu_gtfs"]).copy()
    dd["qd_tron"] = dd["quang_duong_m"].round(1)
    dd["qd_gtfs"] = dd.groupby(KHOA_CHIEU)["qd_tron"].transform(_tang_ngat)
    dd["so_diem_dung"] = dd.groupby(KHOA_CHIEU)["thu_tu_gtfs"].transform("max")
    so_nhich = int((dd["qd_gtfs"] != dd["qd_tron"]).sum())
    g = gio_den[gio_den["ma_chuyen"].isin(set(trips["trip_id"]))].merge(
        dd[KHOA_CHIEU + ["thu_tu_gtfs", "qd_gtfs", "so_diem_dung"]], on=KHOA_CHIEU + ["thu_tu_gtfs"],
        how="left", validate="many_to_one").sort_values(["ma_chuyen", "thu_tu_gtfs"])
    khong = (~g["cho_len_xuong"]).astype(int).to_numpy()
    st = pd.DataFrame({
        "trip_id": g["ma_chuyen"].to_numpy(), "arrival_time": g["gio_den"].to_numpy(),
        "departure_time": g["gio_den"].to_numpy(), "stop_id": g["stop_id"].to_numpy(),
        "stop_sequence": g["thu_tu_gtfs"].to_numpy(), "pickup_type": khong, "drop_off_type": khong,
        "shape_dist_traveled": g["qd_gtfs"].to_numpy(),
        "timepoint": ((g["thu_tu_gtfs"] == 1) | (g["thu_tu_gtfs"] == g["so_diem_dung"])).astype(int).to_numpy(),
    })
    return st, so_nhich


def tao_shapes(duong_di: pd.DataFrame, trips: pd.DataFrame) -> pd.DataFrame:
    """shapes.txt: đường đi của từng chiều có chuyến, đã bỏ điểm trùng; quãng đường tính như bước chiếu trạm."""
    d = duong_di[~duong_di["trung_diem_truoc"]].copy()
    d["shape_id"] = d["route_id"].astype(str) + "_" + d["route_var_id"].astype(str)
    d = d[d["shape_id"].isin(set(trips["shape_id"]))].sort_values(["shape_id", "thu_tu_diem"])
    d["x_m"] = d["lng"] * M_MOI_DO * np.cos(np.radians(VI_DO_GOC))
    d["y_m"] = d["lat"] * M_MOI_DO
    n = d.groupby("shape_id")
    buoc = np.hypot(d["x_m"] - n["x_m"].shift(1), d["y_m"] - n["y_m"].shift(1)).fillna(0)
    d["qd"] = buoc.groupby(d["shape_id"]).cumsum().round(1)
    return pd.DataFrame({
        "shape_id": d["shape_id"].to_numpy(), "shape_pt_lat": d["lat"].round(6).to_numpy(),
        "shape_pt_lon": d["lng"].round(6).to_numpy(), "shape_pt_sequence": (n.cumcount() + 1).to_numpy(),
        "shape_dist_traveled": d["qd"].to_numpy(),
    })


def tao_gia_ve(gia_ve: pd.DataFrame, trips: pd.DataFrame):
    """fare_attributes.txt, fare_rules.txt: giá áp dụng (miễn vé = 0; thu tiền lấy mức cao nhất của tuyến)."""
    g = gia_ve[gia_ve["route_id"].isin(set(trips["route_id"]))].copy()
    g["gia_gtfs"] = np.where(g["mien_ve"], 0, g["gia_ap_dung_max"])
    thieu_gia = int(g["gia_gtfs"].isna().sum())
    g["gia_gtfs"] = g["gia_gtfs"].fillna(-1).astype(int)
    g["fare_id"] = "GIA_" + g["gia_gtfs"].astype(str)
    fa = g[["fare_id", "gia_gtfs"]].drop_duplicates().sort_values("gia_gtfs").rename(columns={"gia_gtfs": "price"})
    fa["currency_type"], fa["payment_method"], fa["transfers"], fa["agency_id"] = "VND", 0, 0, MA_DON_VI
    return fa, g[["fare_id", "route_id"]].sort_values(["fare_id", "route_id"]), g, thieu_gia


def kiem(f: dict[str, pd.DataFrame], lg: pd.DataFrame, tram_gtfs: pd.DataFrame) -> pd.DataFrame:
    """Kiểm tham chiếu giữa các tệp GTFS và các ràng buộc về lịch, đường đi, giá vé."""
    r, s, c, t, st, sh, fa, fr = (f[k] for k in ["routes", "stops", "calendar", "trips", "stop_times", "shapes",
                                                 "fare_attributes", "fare_rules"])
    chong = False
    for ngay in sorted(set(lg["ngay_dau"]) | set(lg["ngay_cuoi"])):
        chay = lg[(lg["ngay_dau"] <= ngay) & (lg["ngay_cuoi"] >= ngay)]
        chong |= bool((chay.groupby(KHOA_CHIEU)[COT_THU].sum() > 1).any().any())
    do_dai = sh.groupby("shape_id")["shape_dist_traveled"].max()
    xa = st.merge(t[["trip_id", "shape_id"]], on="trip_id").groupby("shape_id")["shape_dist_traveled"].max()
    vuot = float((xa - do_dai.reindex(xa.index)).max())
    tang = st.groupby("trip_id")["shape_dist_traveled"].diff().dropna()
    return pd.DataFrame([
        ("Khóa chính duy nhất (route_id, stop_id, service_id, trip_id, (trip_id, stop_sequence))",
         bool(r["route_id"].is_unique and s["stop_id"].is_unique and c["service_id"].is_unique
              and t["trip_id"].is_unique and not st.duplicated(["trip_id", "stop_sequence"]).any())),
        ("trips.route_id ⊆ routes; service_id = calendar", set(t["route_id"]) <= set(r["route_id"])
         and set(t["service_id"]) == set(c["service_id"])),
        ("stop_times.trip_id = trips; stop_id ⊆ stops", set(st["trip_id"]) == set(t["trip_id"])
         and set(st["stop_id"]) <= set(s["stop_id"])),
        ("trips.shape_id = shapes", set(t["shape_id"]) == set(sh["shape_id"])),
        ("fare_rules phủ mọi tuyến; fare_id ⊆ fare_attributes", set(fr["route_id"]) == set(r["route_id"])
         and set(fr["fare_id"]) <= set(fa["fare_id"])),
        ("Trạm trong GTFS có tọa độ hợp lệ", bool(tram_gtfs["toa_do_hop_le"].all())),
        ("Không lịch nào đã bị thay thế; không ngày nào hai lịch chồng nhau", not lg["bi_thay_the"].any() and not chong),
        ("Ngày bắt đầu ≤ ngày kết thúc ở mọi lịch", bool((lg["ngay_dau"] <= lg["ngay_cuoi"]).all())),
        ("shape_dist_traveled tăng ngặt dọc chuyến", bool((tang > 0).all())),
        ("Trạm xa nhất không vượt độ dài đường đi", vuot <= 0.05),
        ("Mọi tuyến đều có chuyến", set(r["route_id"]) == set(t["route_id"])),
    ], columns=["phep_kiem", "dat"])


def doi_chieu_noi_bo() -> pd.DataFrame:
    """Kiểm code (quy tắc 11): so từng tệp GTFS với dữ liệu cũ (chỉ đọc); chỉ ghi vào outputs/log/kiem_noi_bo."""
    cu = THU_MUC_GTFS_CU
    dong = []
    for tep in sorted(THU_MUC_GTFS.glob("*.txt")):
        a = pd.read_csv(tep, dtype=str, keep_default_na=False)
        b = pd.read_csv(cu / tep.name, dtype=str, keep_default_na=False) if (cu / tep.name).exists() else None
        giong = b is not None and list(a.columns) == list(b.columns) and a.equals(b)
        dong.append((tep.name, len(a), None if b is None else len(b), giong))
    return pd.DataFrame(dong, columns=["tep", "so_dong", "so_dong_du_lieu_cu", "noi_dung_giong_het"])


def chay() -> bool:
    """Chạy A4: dựng 10 tệp GTFS, kiểm, nén zip, kiểm nội bộ. True nếu đạt điều kiện A4."""
    b = {k: pd.read_parquet(THU_MUC_SACH / f"{k}.parquet") for k in ["tuyen", "tram", "lich", "duong_di", "gia_ve"]}
    diem_dung = pd.read_parquet(DATA_PROCESSED / "diem_dung.parquet")
    gio_den = pd.read_parquet(DATA_PROCESSED / "gio_den_tram.parquet")
    chieu = pd.read_parquet(DATA_PROCESSED / "chieu_pham_vi.parquet")

    agency, routes = tao_agency_routes(b["tuyen"])
    cal, lg, chuyen, lich_bo, chuyen_bo = tao_calendar(b["lich"], gio_den)
    trips, so_gan_lai, _ = tao_trips(chieu, chuyen)
    gio_den_xuat = gio_den[gio_den["ma_chuyen"].isin(set(trips["trip_id"]))]
    stops, tram_gtfs = tao_stops(b["tram"], gio_den_xuat)
    st, so_nhich = tao_stop_times(diem_dung, gio_den, trips)
    shapes = tao_shapes(b["duong_di"], trips)
    fa, fr, gia, thieu_gia = tao_gia_ve(b["gia_ve"], trips)
    feed = pd.DataFrame([{"feed_publisher_name": NGUOI_DUNG, "feed_publisher_url": DIA_CHI_NGUON, "feed_lang": "vi",
                          "feed_start_date": NGAY_DAU_BO_DU_LIEU.strftime("%Y%m%d"),
                          "feed_end_date": NGAY_CUOI_BO_DU_LIEU.strftime("%Y%m%d"),
                          "feed_version": "ebms-2026-10-09", "feed_contact_url": DIA_CHI_NGUON}])
    f = {"agency": agency, "routes": routes, "stops": stops, "calendar": cal, "trips": trips, "stop_times": st,
         "shapes": shapes, "fare_attributes": fa, "fare_rules": fr, "feed_info": feed}

    THU_MUC_GTFS.mkdir(parents=True, exist_ok=True)
    for ten, bang in f.items():
        ghi_tep(bang, f"{ten}.txt")
    cac_tep = sorted(THU_MUC_GTFS.glob("*.txt"))
    with zipfile.ZipFile(TEP_ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for tep in cac_tep:
            z.write(tep, tep.name)
    ghi_bang_bam(cac_tep + [TEP_ZIP], ghi_chu="A4 dong_goi_gtfs")

    bk = kiem(f, lg, tram_gtfs)
    bk.loc[len(bk)] = ("Tuyến thu tiền nào cũng có giá", thieu_gia == 0)
    so = {"so_tuyen": len(routes), "so_tram": len(stops), "so_chuyen": len(trips)}
    dk = pd.DataFrame([(k, KY_VONG[k], v, v == KY_VONG[k]) for k, v in so.items()],
                      columns=["chi_so", "ky_vong", "thuc_te", "dat"])
    tk = pd.DataFrame([(t.name, len(f[t.stem]), round(t.stat().st_size / 1024 / 1024, 2)) for t in cac_tep],
                      columns=["tep", "so_dong", "dung_luong_MB"])
    dc = doi_chieu_noi_bo()
    KIEM_NOI_BO.mkdir(parents=True, exist_ok=True)
    dc.to_csv(KIEM_NOI_BO / "A4_doi_chieu_du_lieu_cu.csv", index=False, encoding="utf-8")

    bang = OUTPUTS / "bang"
    for ten, df, td in [("A4_kiem_so_luong", dk, "A4. Kiểm số lượng GTFS"),
                        ("A4_kiem_tham_chieu", bk, "A4. Kiểm tham chiếu giữa các tệp GTFS"),
                        ("A4_tong_ket_gtfs", tk, "A4. Tổng kết các tệp GTFS")]:
        df.to_csv(bang / f"{ten}.csv", index=False, encoding="utf-8")
        _ghi_md(df, bang / f"{ten}.md", td)
    lich_bo[KHOA_CHIEU + ["timetable_id", "ngay_bat_dau", "ngay_ket_thuc"]].assign(
        so_chuyen_bo=lich_bo.merge(chuyen_bo.groupby(KHOA_LICH).size().rename("n").reset_index(), on=KHOA_LICH)["n"]
        .to_numpy()).to_csv(bang / "A4_lich_het_han_bi_bo.csv", index=False, encoding="utf-8")

    ghi_so_lieu({f"A4_{k}": v for k, v in so.items()} | {
        "A4_so_dich_vu": len(cal), "A4_so_dong_stop_times": len(st), "A4_so_shape": int(shapes["shape_id"].nunique()),
        "A4_so_diem_shape": len(shapes), "A4_so_chuyen_bo_lich_het_han": len(chuyen_bo),
        "A4_so_tram_chi_di_qua": int(len(stops) - st.loc[st["pickup_type"] == 0, "stop_id"].nunique()),
        "A4_so_tuyen_mien_ve": int(gia["mien_ve"].sum()), "A4_so_tuyen_thu_tien": int((~gia["mien_ve"]).sum()),
    })

    with pd.option_context("display.width", 200, "display.max_colwidth", 90):
        print("Điều kiện đạt:\n", dk.to_string(index=False))
        print("\nLịch hết hạn trước", NGAY_DAU_BO_DU_LIEU.date(), "bị bỏ:", len(lich_bo), "lịch,", len(chuyen_bo), "chuyến")
        print("Chiều gán lại hướng:", so_gan_lai, "| lượt dừng phải nhích quãng đường:", so_nhich)
        print("\nKiểm tham chiếu:\n", bk.to_string(index=False))
        print("\nTổng kết:\n", tk.to_string(index=False))
        print("\nKiểm nội bộ (kiem_noi_bo):\n", dc.to_string(index=False))
        print("\nTệp nén:", TEP_ZIP.relative_to(GOC).as_posix(), f"({TEP_ZIP.stat().st_size / 1024 / 1024:.1f} MB)")
    dat = bool(dk["dat"].all())
    print("\nA4:", "ĐẠT" if dat else "KHÔNG ĐẠT",
          f"| kiểm tham chiếu {int(bk['dat'].sum())}/{len(bk)} | kiểm nội bộ {int(dc['noi_dung_giong_het'].sum())}/{len(dc)} tệp")
    return dat


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
