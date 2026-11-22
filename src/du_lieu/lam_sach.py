"""A2. Làm sạch và gắn nhãn 12 loại vấn đề dữ liệu eBMS.

Nguyên tắc: không xóa dòng nào; dữ liệu có vấn đề chỉ được gắn nhãn bằng cột.
Việc giữ hay bỏ quyết định ở bước xuất GTFS (A4), để mọi quyết định loại bỏ truy vết được.
Logic chuyển từ notebook cũ 2.clean.ipynb (F:\\Luan van new), bỏ đường dẫn cứng.

Đầu vào: data/interim/*.parquet (A1). Đầu ra: data/interim/sach/*.parquet,
outputs/bang/B_van_de_du_lieu.{csv,md}, outputs/bang/A2_kiem_toan_ven.{csv,md}.
Chạy: python -m src.du_lieu.lam_sach
"""
from __future__ import annotations

import re
import sys

import numpy as np
import pandas as pd

from src.tien_ich import DATA_INTERIM, GOC, KIEM_NOI_BO, OUTPUTS, ghi_bang_bam, ghi_so_lieu

THU_MUC_SACH = DATA_INTERIM / "sach"
NGAY_TAI = pd.Timestamp("2026-10-09")
CAC_THU = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]
COT_THU = [t.lower() for t in CAC_THU]
KHOA_CHIEU = ["route_id", "route_var_id"]
KHOA_LICH = ["route_id", "timetable_id"]
TRANG_THAI_KHONG_DON_TRA = ["Đã hủy", "Tạm ngưng khai thác"]
# Khung tọa độ hợp lệ (gồm cả Côn Đảo) và khoảng tốc độ kế hoạch hợp lý
KHUNG_LAT, KHUNG_LNG = (8.5, 11.7), (106.0, 107.7)
TOC_DO_HOP_LY_KMH = (8, 60)

# 134 số hiệu miễn vé theo Nghị quyết 09/2026/NQ-HĐND (01/07–31/12/2026)
SO_HIEU_MIEN_VE = """
1 3 4 6 7 8 9 10 13 14 15 16 18 19 20 22 23 24 25 27 28 29 30 31 32 33 34 36 38 39
41 43 44 45 46 47 48 50 52 53 55 56 57 58 59 61 62 64 65 67 68 69 70 71 72 73 74 75 76 77
78 79 81 84 85 86 87 88 89 90 91 93 94 99 100 101 102 103 104 107 109 110 122 126 127 128
139 140 141 145 146 148 150 151 152 153 154 155 156 157 158 159 160 161 162 163 164 165
166 167 168 169 170 171 173 D4
61-2 61-3 61-4 61-8 61-9 61-37 61-38 61-39 61-51 61-52 61-53 61-55 61-67 61-68 61-70 61-73 61-77
72-4
""".split()
NGAY_MIEN_VE_TU, NGAY_MIEN_VE_DEN = pd.Timestamp("2026-07-01"), pd.Timestamp("2026-12-31")
NGUON_MIEN_VE = "Nghị quyết 09/2026/NQ-HĐND"
# Tuyến tăng cường dùng xe của tuyến gốc nên hưởng chính sách vé của tuyến gốc
TUYEN_TANG_CUONG = {"08_TC": "08"}
NGAY_TANG_CUONG_TU = pd.Timestamp("2026-09-10")
NGUON_MIEN_VE_TANG_CUONG = ("Hưởng theo tuyến 08 (xe tuyến 08 điều động tăng cường từ 10/9/2026; "
                            "chưa có văn bản ghi đích danh)")

# Kiểm code (quy tắc 11): số lượng 12 loại tính từ dữ liệu cũ, theo đúng thứ tự; chỉ dùng trong outputs/log/kiem_noi_bo
SO_LUONG_BAN_CU = [2, 6, 17, 6, 6, 184, 2, 2, 2, 136, 32778, 141]


# ---------- Hàm làm sạch giá trị ----------

def _thieu(v) -> bool:
    """True nếu v là giá trị thiếu (None, NaN, NA)."""
    return v is None or (not isinstance(v, (list, dict, str)) and pd.isna(v))


def lam_sach_chuoi(v):
    """Bỏ ký tự lạ '¿', mã HTML và khoảng trắng thừa; trả về None nếu rỗng."""
    if _thieu(v):
        return None
    s = str(v).replace("¿", " ")
    s = re.sub(r"<br\s*/?>|&nbsp;?", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s or None


def tach_khoang_so(v) -> tuple[float, float]:
    """Tách chuỗi dạng '8 - 20' hoặc '40' thành (nhỏ nhất, lớn nhất)."""
    so = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", "" if _thieu(v) else str(v))]
    return (min(so), max(so)) if so else (np.nan, np.nan)


def tach_khoang_gio(v) -> tuple[str | None, str | None]:
    """Tách chuỗi dạng '05:00 - 22:00' thành (giờ bắt đầu, giờ kết thúc)."""
    gio = re.findall(r"\d{1,2}:\d{2}", "" if _thieu(v) else str(v))
    return (gio[0].zfill(5), gio[1].zfill(5)) if len(gio) == 2 else (None, None)


def xep_nhom_tuyen(so_hieu: str, loai_tuyen: str | None) -> str:
    """Xếp tuyến vào nhóm theo số hiệu và loại tuyến."""
    if so_hieu.startswith("MRT"):
        return "metro"
    if so_hieu.startswith("SWB"):
        return "duong_song"
    if so_hieu.startswith("HS-"):
        return "hoc_sinh"
    if "Du lịch" in (loai_tuyen or ""):
        return "du_lich"
    if so_hieu.endswith("_TC"):
        return "tang_cuong"
    return "pho_thong"


def khoang_cach_met(lat1, lng1, lat2, lng2):
    """Khoảng cách đường chim bay (m), công thức haversine."""
    lat1, lng1, lat2, lng2 = map(np.radians, [lat1, lng1, lat2, lng2])
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lng2 - lng1) / 2) ** 2
    return 2 * 6371000 * np.arcsin(np.sqrt(a))


def doi_ra_phut(cot: pd.Series) -> pd.Series:
    """Đổi cột giờ 'HH:MM' thành số phút từ nửa đêm."""
    tach = cot.astype(str).str.split(":", expand=True)
    return pd.to_numeric(tach[0], errors="coerce") * 60 + pd.to_numeric(tach[1], errors="coerce")


def chuan_so_hieu(so_hieu: str) -> str:
    """Đưa số hiệu eBMS về dạng ghi trong nghị quyết (bỏ 0 đầu; 156D, 156V thành 156)."""
    rut_gon = so_hieu.lstrip("0") or "0"
    khop = re.fullmatch(r"(1[5-6]\d)[DV]", rut_gon)
    return khop.group(1) if khop else rut_gon


def tach_gia_ve(chuoi):
    """Tách chuỗi giá vé eBMS thành danh sách (loại vé, giá đồng)."""
    if not isinstance(chuoi, str):
        return []
    return [(loai, int(re.sub(r"[.,]", "", gia)))
            for loai, gia in re.findall(r"-\s*([^:]+?)\s*:\s*([\d.,]+)\s*VNĐ", chuoi)]


# ---------- Dựng các bảng sạch ----------

def _doc(ten: str) -> list[dict]:
    """Đọc bảng A1 thành danh sách bản ghi."""
    return pd.read_parquet(DATA_INTERIM / f"{ten}.parquet").to_dict("records")


def dung_tuyen() -> pd.DataFrame:
    """Bảng tuyến sạch, có nhóm tuyến và trợ giá."""
    dong = []
    for m in _doc("tuyen"):
        so_hieu = str(m["RouteNo"]).strip()
        loai = lam_sach_chuoi(m.get("Type"))
        gc, tg, hd = tach_khoang_so(m.get("Headway")), tach_khoang_so(m.get("TimeOfTrip")), \
            tach_khoang_gio(m.get("OperationTime"))
        dong.append({
            "route_id": int(m["RouteId"]), "so_hieu": so_hieu, "ten_tuyen": lam_sach_chuoi(m.get("RouteName")),
            "nhom_tuyen": xep_nhom_tuyen(so_hieu, loai), "loai_tuyen": loai,
            "co_tro_gia": "Có trợ giá" in (loai or ""), "cu_ly_m": m.get("Distance"),
            "so_chuyen_ngay": tach_khoang_so(m.get("TotalTrip"))[0],
            "gian_cach_min_phut": gc[0], "gian_cach_max_phut": gc[1],
            "thoi_gian_chuyen_min_phut": tg[0], "thoi_gian_chuyen_max_phut": tg[1],
            "gio_bat_dau": hd[0], "gio_ket_thuc": hd[1], "so_ghe": tach_khoang_so(m.get("NumOfSeats"))[0],
            "don_vi_van_hanh": lam_sach_chuoi(m.get("Orgs")), "mau": lam_sach_chuoi(m.get("Color")),
            "ten_luot_di": lam_sach_chuoi(m.get("OutBoundName")), "ten_luot_ve": lam_sach_chuoi(m.get("InBoundName")),
            "mo_ta_luot_di": lam_sach_chuoi(m.get("OutBoundDescription")),
            "mo_ta_luot_ve": lam_sach_chuoi(m.get("InBoundDescription")),
            "gia_ve_niem_yet_goc": lam_sach_chuoi(m.get("Tickets")),
        })
    df = pd.DataFrame(dong).sort_values("route_id").reset_index(drop=True)
    df["so_chuyen_ngay"] = df["so_chuyen_ngay"].astype("Int64")
    df["so_ghe"] = df["so_ghe"].astype("Int64")
    return df


def dung_chieu() -> pd.DataFrame:
    """Bảng chiều sạch: hướng, tuyến vòng, tốc độ kế hoạch."""
    dong = []
    for m in _doc("chieu"):
        dau, cuoi = lam_sach_chuoi(m.get("StartStop")), lam_sach_chuoi(m.get("EndStop"))
        dong.append({
            "route_id": int(m["RouteId"]), "route_var_id": int(m["RouteVarId"]),
            "ten_chieu": lam_sach_chuoi(m.get("RouteVarName")), "ten_ngan": lam_sach_chuoi(m.get("RouteVarShortName")),
            "la_luot_di": bool(m.get("Outbound")), "direction_id": 0 if m.get("Outbound") else 1,
            "tram_dau": dau, "tram_cuoi": cuoi, "la_tuyen_vong": dau is not None and dau == cuoi,
            "cu_ly_m": m.get("Distance"), "thoi_gian_chay_phut": m.get("RunningTime"),
        })
    df = pd.DataFrame(dong).sort_values(KHOA_CHIEU).reset_index(drop=True)
    du = (df["cu_ly_m"] > 0) & (df["thoi_gian_chay_phut"] > 0)
    df["toc_do_ke_hoach_kmh"] = np.where(du, df["cu_ly_m"] / 1000 / (df["thoi_gian_chay_phut"] / 60), np.nan)
    return df


def dung_tram() -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Bảng trạm (mỗi trạm một dòng) và trạm theo chiều; kèm số trạm có thông tin khác nhau giữa các chiều."""
    dong = []
    for m in _doc("tram_chieu"):
        tt, loai = lam_sach_chuoi(m.get("Status")), lam_sach_chuoi(m.get("StopType"))
        dong.append({
            "route_id": int(m["RouteId"]), "route_var_id": int(m["RouteVarId"]), "thu_tu": int(m["thu_tu"]),
            "stop_id": int(m["StopId"]), "ma_tram": lam_sach_chuoi(m.get("Code")),
            "ten_tram": lam_sach_chuoi(m.get("Name")), "loai_tram": loai, "la_ga_metro": "Metro" in (loai or ""),
            "tinh_trang": tt, "dang_khai_thac": tt == "Đang khai thác", "khu_vuc": lam_sach_chuoi(m.get("Zone")),
            "phuong": lam_sach_chuoi(m.get("Ward")), "so_nha": lam_sach_chuoi(m.get("AddressNo")),
            "duong": lam_sach_chuoi(m.get("Street")),
            "ho_tro_khuyet_tat": lam_sach_chuoi(m.get("SupportDisability")) == "Có",
            "lat": m.get("Lat"), "lng": m.get("Lng"),
        })
    day_du = pd.DataFrame(dong)
    cot_tram = [c for c in day_du.columns if c not in ("route_id", "route_var_id", "thu_tu")]
    khac_nhau = int((day_du[cot_tram].drop_duplicates().groupby("stop_id").size() > 1).sum())
    tram = day_du[cot_tram].drop_duplicates("stop_id").sort_values("stop_id").reset_index(drop=True)
    tram["toa_do_hop_le"] = tram["lat"].between(*KHUNG_LAT) & tram["lng"].between(*KHUNG_LNG)
    return tram, day_du[["route_id", "route_var_id", "thu_tu", "stop_id"]].copy(), khac_nhau


def dung_lich() -> pd.DataFrame:
    """Bảng lịch: thứ áp dụng, hiệu lực vào ngày tải, lịch bị thay thế, lịch dùng cho ngày tải."""
    dong = []
    for m in _doc("lich"):
        thu = [t.strip() for t in str(m.get("ApplyDates") or "").split(",") if t.strip()]
        tg, gc, hd = tach_khoang_so(m.get("RunningTime")), tach_khoang_so(m.get("Headway")), \
            tach_khoang_gio(m.get("OperationTime"))
        d = {
            "route_id": int(m["RouteId"]), "route_var_id": int(m["RouteVarId"]), "timetable_id": int(m["TimeTableId"]),
            "ten_ngan": lam_sach_chuoi(m.get("RouteVarShortName")),
            "ngay_bat_dau": pd.to_datetime(m.get("StartDate") or None, format="%d/%m/%Y", errors="coerce"),
            "ngay_ket_thuc": pd.to_datetime(m.get("EndDate") or None, format="%d/%m/%Y", errors="coerce"),
            "cac_thu_ap_dung": ", ".join(thu), "so_chuyen": m.get("TotalTrip"),
            "thoi_gian_chay_min_phut": tg[0], "thoi_gian_chay_max_phut": tg[1],
            "gian_cach_min_phut": gc[0], "gian_cach_max_phut": gc[1], "gio_bat_dau": hd[0], "gio_ket_thuc": hd[1],
            "ap_dung_ngay_tai": bool(m.get("IsCurrent")),
        }
        for t in CAC_THU:
            d[t.lower()] = t in thu
        dong.append(d)
    df = pd.DataFrame(dong).sort_values(KHOA_LICH).reset_index(drop=True)
    df["ma_kieu_ngay"] = df[COT_THU].astype(int).astype(str).agg("".join, axis=1)
    df["chua_hieu_luc"] = df["ngay_bat_dau"] > NGAY_TAI
    df["con_hieu_luc"] = (df["ngay_bat_dau"] <= NGAY_TAI) & (df["ngay_ket_thuc"].isna() | (df["ngay_ket_thuc"] >= NGAY_TAI))
    # Trong các lịch còn hiệu lực của cùng chiều, cùng kiểu ngày: lịch bắt đầu muộn nhất thay thế lịch trước nó
    ch = df["con_hieu_luc"]
    moi_nhat = df[ch].groupby(["route_id", "route_var_id", "ma_kieu_ngay"])["ngay_bat_dau"].transform("max")
    df["bi_thay_the"] = False
    df.loc[ch, "bi_thay_the"] = df.loc[ch, "ngay_bat_dau"] < moi_nhat
    df["dung_ngay_tai"] = ch & ~df["bi_thay_the"]
    return df


def dung_chuyen(lich: pd.DataFrame) -> pd.DataFrame:
    """Bảng chuyến: phút xuất/về bến, qua nửa đêm, gắn chiều và nhãn lịch."""
    df = pd.DataFrame([{"route_id": int(m["RouteId"]), "timetable_id": int(m["TimeTableId"]), "trip_id": int(m["TripId"]),
                        "gio_xuat_ben": m.get("StartTime"), "gio_ve_ben": m.get("EndTime")} for m in _doc("chuyen")])
    df["phut_xuat_ben"] = doi_ra_phut(df["gio_xuat_ben"])
    ve = doi_ra_phut(df["gio_ve_ben"])
    df["qua_nua_dem"] = ve < df["phut_xuat_ben"]
    df["phut_ve_ben"] = ve + np.where(df["qua_nua_dem"], 1440, 0)
    df["thoi_gian_chay_phut"] = df["phut_ve_ben"] - df["phut_xuat_ben"]
    df = df.merge(lich[KHOA_LICH + ["route_var_id", "dung_ngay_tai"]], on=KHOA_LICH, how="left", validate="many_to_one")
    return df.sort_values(KHOA_LICH + ["phut_xuat_ben"]).reset_index(drop=True)


def dung_duong_di() -> pd.DataFrame:
    """Bảng điểm đường đi: khoảng cách từ điểm trước, quãng đường cộng dồn, điểm trùng."""
    df = pd.read_parquet(DATA_INTERIM / "duong_di.parquet").rename(columns={
        "RouteId": "route_id", "RouteVarId": "route_var_id", "thu_tu": "thu_tu_diem", "Lat": "lat", "Lng": "lng"})
    df = df.sort_values(KHOA_CHIEU + ["thu_tu_diem"]).reset_index(drop=True)
    nhom = df.groupby(KHOA_CHIEU)
    df["cach_diem_truoc_m"] = khoang_cach_met(nhom["lat"].shift(1), nhom["lng"].shift(1), df["lat"], df["lng"])
    df["cach_diem_truoc_m"] = df["cach_diem_truoc_m"].fillna(0)
    df["quang_duong_m"] = df.groupby(KHOA_CHIEU)["cach_diem_truoc_m"].cumsum()
    df["trung_diem_truoc"] = (df["thu_tu_diem"] > 1) & (df["cach_diem_truoc_m"] == 0)
    df["toa_do_hop_le"] = df["lat"].between(*KHUNG_LAT) & df["lng"].between(*KHUNG_LNG)
    return df


def dung_gia_ve(tuyen: pd.DataFrame) -> pd.DataFrame:
    """Bảng giá vé: giá niêm yết eBMS và giá áp dụng sau chính sách miễn vé."""
    dong = []
    for t in tuyen.itertuples():
        gia = tach_gia_ve(t.gia_ve_niem_yet_goc)
        luot = [g for loai, g in gia if "lượt" in loai and "HSSV" not in loai]
        hssv = [g for loai, g in gia if "HSSV" in loai]
        tap = [g for loai, g in gia if "tập" in loai]
        theo_nq = chuan_so_hieu(t.so_hieu) in SO_HIEU_MIEN_VE
        goc = TUYEN_TANG_CUONG.get(t.so_hieu)
        theo_goc = goc is not None and chuan_so_hieu(goc) in SO_HIEU_MIEN_VE
        mien = theo_nq or theo_goc
        dong.append({
            "route_id": t.route_id, "so_hieu": t.so_hieu, "nhom_tuyen": t.nhom_tuyen, "co_tro_gia": t.co_tro_gia,
            "so_muc_gia_luot": len(luot), "gia_niem_yet_min": min(luot) if luot else np.nan,
            "gia_niem_yet_max": max(luot) if luot else np.nan, "gia_hssv": min(hssv) if hssv else np.nan,
            "gia_ve_tap": min(tap) if tap else np.nan, "mien_ve": mien,
            "gia_ap_dung_min": 0 if mien else (min(luot) if luot else np.nan),
            "gia_ap_dung_max": 0 if mien else (max(luot) if luot else np.nan),
            "mien_ve_tu": NGAY_MIEN_VE_TU if theo_nq else (NGAY_TANG_CUONG_TU if theo_goc else pd.NaT),
            "mien_ve_den": NGAY_MIEN_VE_DEN if mien else pd.NaT,
            "nguon_mien_ve": NGUON_MIEN_VE if theo_nq else (NGUON_MIEN_VE_TANG_CUONG if theo_goc else None),
        })
    return pd.DataFrame(dong)


def gan_nhan_chieu(chieu: pd.DataFrame, tram_tc: pd.DataFrame, chuyen: pd.DataFrame) -> pd.DataFrame:
    """Gắn nhãn cho chiều: số trạm, số chuyến dùng, tốc độ hợp lý, hướng trùng, sẵn sàng nội suy."""
    so_tram = tram_tc.groupby(KHOA_CHIEU).size().rename("so_tram")
    so_chuyen = chuyen[chuyen["dung_ngay_tai"]].groupby(KHOA_CHIEU).size().rename("so_chuyen_dung")
    df = chieu.merge(so_tram, on=KHOA_CHIEU, how="left").merge(so_chuyen, on=KHOA_CHIEU, how="left")
    df["so_chuyen_dung"] = df["so_chuyen_dung"].fillna(0).astype(int)
    df["co_chuyen"] = df["so_chuyen_dung"] > 0
    df["chi_co_hai_tram"] = df["so_tram"] <= 2
    toc_do = df["cu_ly_m"] / 1000 / (df["thoi_gian_chay_phut"] / 60)
    df["thoi_gian_chay_hop_ly"] = toc_do.between(*TOC_DO_HOP_LY_KMH)
    so_huong = df.groupby("route_id")["direction_id"].transform("nunique")
    so_chieu = df.groupby("route_id")["direction_id"].transform("size")
    df["huong_trung_trong_tuyen"] = (so_chieu > 1) & (so_huong == 1)
    df["san_sang_noi_suy"] = df["co_chuyen"] & ~df["chi_co_hai_tram"] & df["thoi_gian_chay_hop_ly"]
    return df


def gan_quy_tac_don_tra(tram_tc: pd.DataFrame, tram: pd.DataFrame, chieu: pd.DataFrame):
    """Trạm đã hủy/tạm ngưng không đón trả khách, trừ khi là trạm đầu hoặc cuối của chiều."""
    ds = tram_tc.merge(tram[["stop_id", "tinh_trang"]], on="stop_id", how="left")
    tt = ds.groupby(KHOA_CHIEU)["thu_tu"]
    ds["la_dau_cuoi"] = (ds["thu_tu"] == tt.transform("min")) | (ds["thu_tu"] == tt.transform("max"))
    ds["dung_trong_gtfs"] = ~ds["tinh_trang"].isin(TRANG_THAI_KHONG_DON_TRA) | ds["la_dau_cuoi"]
    chieu_co_chuyen = chieu.loc[chieu["co_chuyen"], KHOA_CHIEU]
    tram = tram.copy()
    tram["co_chuyen_di_qua"] = tram["stop_id"].isin(set(tram_tc.merge(chieu_co_chuyen, on=KHOA_CHIEU)["stop_id"]))
    return ds.drop(columns=["tinh_trang"]), tram


# ---------- Kiểm toàn vẹn và sổ vấn đề ----------

def _tap(bang: pd.DataFrame, cot: list[str]) -> set:
    """Tập bộ giá trị khác nhau của một nhóm cột."""
    return set(map(tuple, bang[cot].drop_duplicates().values.tolist()))


def kiem_toan_ven(b: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Phép kiểm khóa và tham chiếu giữa các bảng, kiểm khóa chính, đồng bộ danh sách miễn vé."""
    tu, ch, tr, tc, li, cu, dd, gv = (b[k] for k in
                                      ["tuyen", "chieu", "tram", "tram_theo_chieu", "lich", "chuyen", "duong_di", "gia_ve"])
    kiem = [
        ("Chiều nào cũng thuộc một tuyến có thật", set(ch["route_id"]) <= set(tu["route_id"])),
        ("Tuyến nào cũng có ít nhất một chiều", set(tu["route_id"]) <= set(ch["route_id"])),
        ("Danh sách trạm nào cũng thuộc một chiều có thật", _tap(tc, KHOA_CHIEU) <= _tap(ch, KHOA_CHIEU)),
        ("Chiều nào cũng có danh sách trạm", _tap(ch, KHOA_CHIEU) <= _tap(tc, KHOA_CHIEU)),
        ("Trạm trên chiều nào cũng có trong bảng trạm", set(tc["stop_id"]) <= set(tr["stop_id"])),
        ("Trạm nào cũng được ít nhất một chiều dùng", set(tr["stop_id"]) <= set(tc["stop_id"])),
        ("Lịch nào cũng thuộc một chiều có thật", _tap(li, KHOA_CHIEU) <= _tap(ch, KHOA_CHIEU)),
        ("Chuyến nào cũng thuộc một lịch có thật", _tap(cu, KHOA_LICH) <= _tap(li, KHOA_LICH)),
        ("Đường đi nào cũng thuộc một chiều có thật", _tap(dd, KHOA_CHIEU) <= _tap(ch, KHOA_CHIEU)),
        ("Chiều nào cũng có đường đi", _tap(ch, KHOA_CHIEU) <= _tap(dd, KHOA_CHIEU)),
        ("Bảng giá có đúng một dòng cho mỗi tuyến",
         bool(gv["route_id"].is_unique) and set(gv["route_id"]) == set(tu["route_id"])),
        ("Tuyến miễn vé nào cũng có giá áp dụng bằng 0", bool((gv.loc[gv["mien_ve"], "gia_ap_dung_max"] == 0).all())),
        ("Không chiều nào có hai lịch dùng cho cùng một thứ",
         not bool((li[li["dung_ngay_tai"]].groupby(KHOA_CHIEU)[COT_THU].sum() > 1).any().any())),
        # Kiểm khóa chính và đồng bộ danh sách miễn vé
        ("Khóa chính không trùng ở mọi bảng", bool(
            tu["route_id"].is_unique and not ch.duplicated(KHOA_CHIEU).any() and tr["stop_id"].is_unique
            and not tc.duplicated(KHOA_CHIEU + ["thu_tu"]).any() and not li.duplicated(KHOA_LICH).any()
            and not cu.duplicated(KHOA_LICH + ["trip_id"]).any()
            and not dd.duplicated(KHOA_CHIEU + ["thu_tu_diem"]).any())),
        ("Đủ 134 số hiệu miễn vé, khớp eBMS",
         len(set(SO_HIEU_MIEN_VE)) == 134
         and set(gv.loc[gv["nguon_mien_ve"] == NGUON_MIEN_VE, "so_hieu"].map(chuan_so_hieu)) == set(SO_HIEU_MIEN_VE)),
    ]
    return pd.DataFrame(kiem, columns=["phep_kiem", "dat"])


def lap_so_van_de(b: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Sổ 12 loại vấn đề dữ liệu: số lượng, cách xử lý dự kiến."""
    tu, ch, tr, li, cu, dd, gv = (b[k] for k in ["tuyen", "chieu", "tram", "lich", "chuyen", "duong_di", "gia_ve"])
    lich_rong = ~li[KHOA_LICH].apply(tuple, axis=1).isin(_tap(cu, KHOA_LICH))
    so = pd.DataFrame([
        ("Tuyến", "Không phải xe buýt đường bộ (metro, đường sông)",
         int(tu["nhom_tuyen"].isin(["metro", "duong_song"]).sum()), "Không đưa vào GTFS"),
        ("Chiều", "Không có chuyến nào theo lịch đang dùng", int((~ch["co_chuyen"]).sum()), "Không sinh chuyến trong GTFS"),
        ("Chiều", "Chỉ có hai trạm đầu cuối", int(ch["chi_co_hai_tram"].sum()), "Không cần nội suy"),
        ("Chiều", "Thời gian chạy thiếu hoặc cho tốc độ ngoài 8 đến 60 km/h", int((~ch["thoi_gian_chay_hop_ly"]).sum()),
         "Dùng giờ của từng chuyến, soi riêng"),
        ("Chiều", "Hai chiều của một tuyến ghi cùng một hướng", int(ch["huong_trung_trong_tuyen"].sum()),
         "Gán lại hướng khi xuất GTFS"),
        ("Trạm", "Không ở trạng thái đang khai thác", int((~tr["dang_khai_thac"]).sum()),
         "Giữ, trạm đã hủy hoặc tạm ngưng thì không đón trả khách"),
        ("Lịch", "Bị lịch mới hơn thay thế", int(li["bi_thay_the"].sum()), "Không xuất"),
        ("Lịch", "Chưa có hiệu lực vào ngày tải", int(li["chua_hieu_luc"].sum()), "Xuất kèm ngày bắt đầu"),
        ("Lịch", "Không có chuyến nào", int(lich_rong.sum()), "Không sinh chuyến"),
        ("Chuyến", "Thuộc lịch không dùng cho ngày tải", int((~cu["dung_ngay_tai"]).sum()), "Lọc theo nhãn của lịch"),
        ("Đường đi", "Điểm trùng với điểm liền trước", int(dd["trung_diem_truoc"].sum()), "Bỏ khi xuất GTFS"),
        ("Giá vé", "Tuyến miễn vé mà eBMS còn ghi giá lớn hơn 0",
         int((gv["mien_ve"] & (gv["gia_niem_yet_max"] > 0)).sum()), "Dùng cột giá áp dụng"),
    ], columns=["bang", "van_de", "so_luong", "cach_xu_ly_du_kien"])
    so.insert(0, "ma", [f"V{i:02d}" for i in range(1, len(so) + 1)])
    return so


def doi_chieu_noi_bo(so: pd.DataFrame) -> pd.DataFrame:
    """Kiểm code (quy tắc 11): so số lượng 12 loại với dữ liệu cũ; chỉ ghi vào outputs/log/kiem_noi_bo."""
    dc = so[["ma", "bang", "van_de", "so_luong"]].copy()
    dc["so_luong_du_lieu_cu"] = SO_LUONG_BAN_CU
    dc["khop"] = dc["so_luong"] == dc["so_luong_du_lieu_cu"]
    return dc


def _ghi_md(df: pd.DataFrame, tep, tieu_de: str, ghi_chu: str = "") -> None:
    """Ghi bảng ra Markdown đơn giản."""
    dong = [f"# {tieu_de}", ""] + ([ghi_chu, ""] if ghi_chu else [])
    dong += ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    dong += ["| " + " | ".join(str(v) for v in r) + " |" for r in df.itertuples(index=False)]
    tep.write_text("\n".join(dong) + "\n", encoding="utf-8")


def chay() -> bool:
    """Dựng bảng sạch, gắn nhãn, kiểm toàn vẹn, lập sổ vấn đề. True nếu đạt điều kiện A2."""
    tuyen, chieu = dung_tuyen(), dung_chieu()
    tram, tram_tc, tram_khac_nhau = dung_tram()
    lich = dung_lich()
    chuyen = dung_chuyen(lich)
    duong_di = dung_duong_di()
    gia_ve = dung_gia_ve(tuyen)
    chieu = gan_nhan_chieu(chieu, tram_tc, chuyen)
    tram_tc, tram = gan_quy_tac_don_tra(tram_tc, tram, chieu)
    b = {"tuyen": tuyen, "chieu": chieu, "tram": tram, "tram_theo_chieu": tram_tc, "lich": lich,
         "chuyen": chuyen, "duong_di": duong_di, "gia_ve": gia_ve}

    THU_MUC_SACH.mkdir(parents=True, exist_ok=True)
    tep_ra = []
    for ten, df in b.items():
        tep = THU_MUC_SACH / f"{ten}.parquet"
        df.to_parquet(tep, index=False)
        tep_ra.append(tep)
    ghi_bang_bam(tep_ra, ghi_chu="A2 lam_sach")

    kiem = kiem_toan_ven(b)
    so = lap_so_van_de(b)
    thu_muc_bang = OUTPUTS / "bang"
    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    so.to_csv(thu_muc_bang / "B_van_de_du_lieu.csv", index=False, encoding="utf-8")
    _ghi_md(so, thu_muc_bang / "B_van_de_du_lieu.md", "Sổ vấn đề dữ liệu eBMS (A2)",
            "Không xóa dòng nào; chỉ gắn nhãn. Việc giữ hay bỏ quyết định ở bước xuất GTFS (A4).")
    dc = doi_chieu_noi_bo(so)
    KIEM_NOI_BO.mkdir(parents=True, exist_ok=True)
    dc.to_csv(KIEM_NOI_BO / "A2_doi_chieu_du_lieu_cu.csv", index=False, encoding="utf-8")
    kiem.to_csv(thu_muc_bang / "A2_kiem_toan_ven.csv", index=False, encoding="utf-8")
    _ghi_md(kiem, thu_muc_bang / "A2_kiem_toan_ven.md", "Kiểm toàn vẹn giữa các bảng (A2)")
    ghi_so_lieu({f"A2_{r.ma}_so_luong": int(r.so_luong) for r in so.itertuples()}
                | {"A2_so_chieu_san_sang_noi_suy": int(chieu["san_sang_noi_suy"].sum()),
                   "A2_so_chuyen_dung_ngay_tai": int(chuyen["dung_ngay_tai"].sum()),
                   "A2_so_tram_co_thong_tin_khac_nhau_giua_chieu": tram_khac_nhau})

    with pd.option_context("display.width", 200, "display.max_colwidth", 60):
        print(so[["ma", "bang", "van_de", "so_luong"]].to_string(index=False))
        print("\nKiểm toàn vẹn:")
        print(kiem.to_string(index=False))
    print("\nTrạm có thông tin khác nhau giữa các chiều:", tram_khac_nhau)
    print("Chiều sẵn sàng nội suy:", int(chieu["san_sang_noi_suy"].sum()), "trên", len(chieu))
    print("Chuyến dùng cho ngày tải:", int(chuyen["dung_ngay_tai"].sum()), "trên", len(chuyen))
    print("Parquet:", ", ".join(p.relative_to(GOC).as_posix() for p in tep_ra))

    du_12 = len(so) == 12
    dat = du_12 and bool(dc["khop"].all()) and bool(kiem["dat"].all())
    print("\nA2:", "ĐẠT" if dat else "KHÔNG ĐẠT",
          f"(đủ 12 loại: {du_12}; kiểm nội bộ: {int(dc['khop'].sum())}/12; "
          f"toàn vẹn: {int(kiem['dat'].sum())}/{len(kiem)})")
    return dat


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
