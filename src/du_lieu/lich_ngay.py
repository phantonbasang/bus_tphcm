"""A7. Lịch chạy của 5 loại ngày ở dạng mảng số cho thuật toán tìm đường.

Logic chuyển từ bản cũ (F:\\Luan van new\\src\\timduong\\lich.py), bỏ đường dẫn cứng. Cấu trúc LichChay dùng chung
cho mọi thuật toán (Dijkstra, RAPTOR, McRAPTOR).
- Tuyến theo nghĩa RAPTOR = route pattern: nhóm chuyến cùng (route_id, chiều, dãy trạm, quyền lên, quyền xuống),
  rồi tách thành các nhóm con không vượt nhau (FIFO, Brief A6) bằng tach_nhom_khong_vuot.
- Lấy cả chuyến hôm trước còn chạy sau 24 giờ và chuyến hôm sau xuất bến trước 04:00.
- Bảng đi bộ giữa trạm: lưu ≤ 800 m theo đường phố (bán kính 500 m của mô hình áp khi tìm đường).

Năm loại ngày (tuần sau ngày tải): T2 12/10, T4 14/10 (chính), T6 16/10, T7 17/10, CN 18/10/2026.
T3, T5 cùng lịch với T4 (kiểm trong bước này).
Đầu ra: data/processed/lich_chay_{T2,T4,T6,T7,CN}.npz, outputs/bang/A7_*.{csv,md}.
Chạy: python -m src.du_lieu.lich_ngay
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from src.tien_ich import GOC, KIEM_NOI_BO, OUTPUTS, ghi_bang_bam, ghi_so_lieu

GIAY_MOT_NGAY = 86400
TEN_THU = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
THU_MUC_GTFS = GOC / "data" / "gtfs"
DATA_PROCESSED = GOC / "data" / "processed"
TEP_DI_BO = DATA_PROCESSED / "di_bo_giua_tram_duong_pho.parquet"
CAC_NGAY = {"T2": "2026-10-12", "T3": "2026-10-13", "T4": "2026-10-14", "T5": "2026-10-15", "T6": "2026-10-16",
            "T7": "2026-10-17", "CN": "2026-10-18"}
NAM_LOAI_NGAY = ["T2", "T4", "T6", "T7", "CN"]
LICH_CHINH = "T4"   # giao thức: kết quả chính (K1, K2, K4) trên lịch thứ Tư; cũng là lịch đại diện khi kiểm theo phần khác biệt
BAN_KINH_LUU_M = 800
# Brief giao thức thực nghiệm, mục 2: lệch so với thứ Tư (số tuyến, số tuyến nghỉ, số chuyến)
KY_VONG_LECH = {"T2": (3, 0, 41), "T6": (2, 0, 21), "T7": (15, 5, 76), "CN": (18, 9, 89)}
THU_MUC_CU = Path(r"F:\Luan van new\data\processed")   # kiểm code (quy tắc 11), chỉ đọc


def doi_gio_ra_giay(cot_gio: pd.Series) -> np.ndarray:
    """Đổi cột giờ 'HH:MM:SS' (có thể quá 24 giờ) ra số giây."""
    tach = cot_gio.str.split(":", expand=True).astype(np.int64)
    return (tach[0] * 3600 + tach[1] * 60 + tach[2]).to_numpy()


def doc_gtfs(thu_muc_gtfs=THU_MUC_GTFS) -> dict:
    """Đọc các tệp GTFS cần cho việc tìm đường."""
    thu_muc_gtfs = Path(thu_muc_gtfs)
    kieu = {"trip_id": str, "service_id": str, "route_id": str, "stop_id": str}
    g = {"stops": pd.read_csv(thu_muc_gtfs / "stops.txt", dtype=kieu),
         "routes": pd.read_csv(thu_muc_gtfs / "routes.txt", dtype={**kieu, "route_short_name": str}),
         "trips": pd.read_csv(thu_muc_gtfs / "trips.txt", dtype=kieu),
         "calendar": pd.read_csv(thu_muc_gtfs / "calendar.txt", dtype=str),
         "stop_times": pd.read_csv(thu_muc_gtfs / "stop_times.txt",
                                   dtype={**kieu, "arrival_time": str, "departure_time": str})}
    tep = thu_muc_gtfs / "calendar_dates.txt"
    g["calendar_dates"] = pd.read_csv(tep, dtype=str) if tep.exists() else None
    st = g["stop_times"]
    st["gio_den"] = doi_gio_ra_giay(st["arrival_time"])
    st["gio_di"] = doi_gio_ra_giay(st["departure_time"])
    g["stop_times"] = st.sort_values(["trip_id", "stop_sequence"], kind="stable").reset_index(drop=True)
    return g


def lich_chay_trong_ngay(gtfs: dict, ngay) -> set[str]:
    """Tập service_id có hiệu lực trong ngày."""
    ngay = pd.Timestamp(ngay)
    s = ngay.strftime("%Y%m%d")
    cal = gtfs["calendar"]
    chay = (cal["start_date"] <= s) & (cal["end_date"] >= s) & (cal[TEN_THU[ngay.day_of_week]] == "1")
    tap = set(cal.loc[chay, "service_id"])
    nl = gtfs["calendar_dates"]
    if nl is not None:
        h = nl[nl["date"] == s]
        tap |= set(h.loc[h["exception_type"] == "1", "service_id"])
        tap -= set(h.loc[h["exception_type"] == "2", "service_id"])
    return tap


def tach_nhom_khong_vuot(gio_den: np.ndarray, gio_di: np.ndarray) -> np.ndarray:
    """Chia chuyến của một dãy trạm (đã xếp theo giờ xuất bến) thành các nhóm không vượt nhau; trả số nhóm mỗi chuyến."""
    nhom = np.zeros(len(gio_den), dtype=np.int32)
    cuoi: list[int] = []
    for c in range(len(gio_den)):
        for n, truoc in enumerate(cuoi):
            if (gio_den[c] >= gio_den[truoc]).all() and (gio_di[c] >= gio_di[truoc]).all():
                nhom[c] = n
                cuoi[n] = c
                break
        else:
            nhom[c] = len(cuoi)
            cuoi.append(c)
    return nhom


@dataclass
class LichChay:
    """Lịch chạy của một ngày ở dạng mảng số (xem docstring đầu tệp)."""
    ngay: str
    ma_tram: np.ndarray
    vi_do: np.ndarray
    kinh_do: np.ndarray
    tuyen_route_id: np.ndarray
    tuyen_huong: np.ndarray
    tuyen_tram: list
    tuyen_len: list
    tuyen_xuong: list
    gio_den: list
    gio_di: list
    ma_chuyen: list
    lech_ngay: list        # -1 chuyến của hôm trước, 0 hôm nay, 1 hôm sau
    tram_tuyen: list
    di_bo_tram: list
    di_bo_met: list

    @property
    def so_tram(self):
        """Số trạm."""
        return len(self.ma_tram)

    @property
    def so_tuyen(self):
        """Số tuyến theo nghĩa RAPTOR (route pattern sau khi tách FIFO)."""
        return len(self.tuyen_tram)

    @property
    def so_chuyen(self):
        """Số chuyến (kể cả chuyến của hôm trước, hôm sau)."""
        return int(sum(len(m) for m in self.ma_chuyen))

    @property
    def so_luot_dung(self):
        """Số lượt dừng."""
        return int(sum(b.size for b in self.gio_den))

    def luu(self, tep):
        """Lưu ra .npz (mảng theo tuyến nối thành mảng phẳng kèm kích thước)."""
        stt = np.array([len(t) for t in self.tuyen_tram], dtype=np.int64)
        sct = np.array([len(m) for m in self.ma_chuyen], dtype=np.int64)
        np.savez_compressed(
            tep, ngay=np.array(self.ngay), ma_tram=self.ma_tram.astype(str), vi_do=self.vi_do, kinh_do=self.kinh_do,
            tuyen_route_id=self.tuyen_route_id.astype(str), tuyen_huong=self.tuyen_huong,
            so_tram_tuyen=stt, so_chuyen_tuyen=sct,
            tuyen_tram=np.concatenate(self.tuyen_tram), tuyen_len=np.concatenate(self.tuyen_len),
            tuyen_xuong=np.concatenate(self.tuyen_xuong),
            gio_den=np.concatenate([b.ravel() for b in self.gio_den]),
            gio_di=np.concatenate([b.ravel() for b in self.gio_di]),
            ma_chuyen=np.concatenate(self.ma_chuyen).astype(str), lech_ngay=np.concatenate(self.lech_ngay),
            so_tuyen_qua_tram=np.array([len(t) for t in self.tram_tuyen], dtype=np.int64),
            tram_tuyen=np.concatenate(self.tram_tuyen),
            so_di_bo=np.array([len(t) for t in self.di_bo_tram], dtype=np.int64),
            di_bo_tram=np.concatenate(self.di_bo_tram), di_bo_met=np.concatenate(self.di_bo_met))

    @classmethod
    def nap(cls, tep):
        """Nạp lịch chạy đã lưu."""
        d = np.load(tep)
        ct, cc = np.cumsum(d["so_tram_tuyen"])[:-1], np.cumsum(d["so_chuyen_tuyen"])[:-1]
        cg = np.cumsum(d["so_tram_tuyen"] * d["so_chuyen_tuyen"])[:-1]
        kc = list(zip(d["so_chuyen_tuyen"], d["so_tram_tuyen"]))
        return cls(ngay=str(d["ngay"]), ma_tram=d["ma_tram"], vi_do=d["vi_do"], kinh_do=d["kinh_do"],
                   tuyen_route_id=d["tuyen_route_id"], tuyen_huong=d["tuyen_huong"],
                   tuyen_tram=np.split(d["tuyen_tram"], ct), tuyen_len=np.split(d["tuyen_len"], ct),
                   tuyen_xuong=np.split(d["tuyen_xuong"], ct),
                   gio_den=[b.reshape(k) for b, k in zip(np.split(d["gio_den"], cg), kc)],
                   gio_di=[b.reshape(k) for b, k in zip(np.split(d["gio_di"], cg), kc)],
                   ma_chuyen=np.split(d["ma_chuyen"], cc), lech_ngay=np.split(d["lech_ngay"], cc),
                   tram_tuyen=np.split(d["tram_tuyen"], np.cumsum(d["so_tuyen_qua_tram"])[:-1]),
                   di_bo_tram=np.split(d["di_bo_tram"], np.cumsum(d["so_di_bo"])[:-1]),
                   di_bo_met=np.split(d["di_bo_met"], np.cumsum(d["so_di_bo"])[:-1]))


def chon_chuyen_trong_cua_so(gtfs: dict, ngay, gio_ngay_sau: int) -> pd.DataFrame:
    """Chuyến cần xét cho một ngày: của ngày đó, của hôm trước còn chạy sau 24 giờ, của hôm sau xuất bến trước gio_ngay_sau."""
    ngay = pd.Timestamp(ngay)
    st = gtfs["stop_times"]
    xb = st.groupby("trip_id", sort=False)["gio_di"].first()
    vb = st.groupby("trip_id", sort=False)["gio_den"].last()
    phan = []
    for lech in (-1, 0, 1):
        dv = lich_chay_trong_ngay(gtfs, ngay + pd.Timedelta(days=lech))
        c = gtfs["trips"].loc[gtfs["trips"]["service_id"].isin(dv), ["trip_id", "route_id", "direction_id"]].copy()
        if lech == -1:
            c = c[c["trip_id"].map(vb) > GIAY_MOT_NGAY]
        elif lech == 1:
            c = c[c["trip_id"].map(xb) < gio_ngay_sau]
        c["lech_ngay"] = lech
        phan.append(c)
    return pd.concat(phan, ignore_index=True)


def dung_lich(gtfs: dict, ngay, df_di_bo: pd.DataFrame, ban_kinh_di_bo=BAN_KINH_LUU_M, gio_ngay_sau=4 * 3600) -> LichChay:
    """Dựng lịch chạy của một ngày. df_di_bo: tram_1, tram_2, khoang_cach_m (mỗi cặp một dòng)."""
    tram = gtfs["stops"].sort_values("stop_id").reset_index(drop=True)
    ma_tram = tram["stop_id"].to_numpy()
    cs = pd.Series(np.arange(len(tram)), index=ma_tram)
    chuyen = chon_chuyen_trong_cua_so(gtfs, ngay, gio_ngay_sau)
    st = gtfs["stop_times"]
    st = st[st["trip_id"].isin(set(chuyen["trip_id"]))]
    vt = st.groupby("trip_id", sort=False).indices
    ctr = cs.reindex(st["stop_id"]).to_numpy()
    cden, cdi = st["gio_den"].to_numpy(), st["gio_di"].to_numpy()
    clen, cxuong = (st["pickup_type"] == 0).to_numpy(), (st["drop_off_type"] == 0).to_numpy()

    day = {}
    for ma, rid, huong, lech in zip(chuyen["trip_id"], chuyen["route_id"], chuyen["direction_id"], chuyen["lech_ngay"]):
        d = vt[ma]
        k = (rid, int(huong), ctr[d].tobytes(), clen[d].tobytes(), cxuong[d].tobytes())
        day.setdefault(k, []).append((ma, lech, d))

    ds = {t: [] for t in ["route_id", "huong", "tram", "len", "xuong", "den", "di", "ma", "lech"]}
    for k in sorted(day, key=lambda k: (k[0], k[1], k[2])):
        cc = day[k]
        d0 = cc[0][2]
        den = np.stack([cden[d] + lech * GIAY_MOT_NGAY for _, lech, d in cc]).astype(np.int32)
        di = np.stack([cdi[d] + lech * GIAY_MOT_NGAY for _, lech, d in cc]).astype(np.int32)
        ma = np.array([c[0] for c in cc])
        lech = np.array([c[1] for c in cc], dtype=np.int8)
        tt = np.lexsort((ma, den[:, -1], di[:, 0]))
        den, di, ma, lech = den[tt], di[tt], ma[tt], lech[tt]
        nhom = tach_nhom_khong_vuot(den, di)
        for n in range(nhom.max() + 1):
            ch = nhom == n
            ds["route_id"].append(k[0]); ds["huong"].append(k[1])
            ds["tram"].append(ctr[d0].astype(np.int32)); ds["len"].append(clen[d0]); ds["xuong"].append(cxuong[d0])
            ds["den"].append(den[ch]); ds["di"].append(di[ch]); ds["ma"].append(ma[ch]); ds["lech"].append(lech[ch])

    tcl = np.concatenate([np.full(len(t), r, dtype=np.int32) for r, t in enumerate(ds["tram"])])
    vcl = np.concatenate([np.arange(len(t), dtype=np.int32) for t in ds["tram"]])
    trl = np.concatenate(ds["tram"])
    xep = np.lexsort((vcl, tcl, trl))
    cap = np.column_stack([tcl[xep], vcl[xep]])
    tram_tuyen = np.split(cap, np.cumsum(np.bincount(trl, minlength=len(tram)))[:-1])

    # Quãng đi bộ làm tròn đến mét nguyên trước khi lọc theo bán kính (Định nghĩa 4: W so ở độ phân giải 1 m).
    # W của hành trình là tổng các đoạn đã làm tròn, nên mọi phép cộng và so trội là phép tính số nguyên, chính xác.
    met_nguyen = np.rint(df_di_bo["khoang_cach_m"].to_numpy(dtype=np.float64))
    gan = df_di_bo[met_nguyen <= ban_kinh_di_bo]
    a = cs.reindex(gan["tram_1"].astype(str)).to_numpy()
    b = cs.reindex(gan["tram_2"].astype(str)).to_numpy()
    if np.isnan(a).any() or np.isnan(b).any():
        raise ValueError("Bảng đi bộ có trạm không nằm trong stops.txt")
    a, b = a.astype(np.int64), b.astype(np.int64)
    met = met_nguyen[met_nguyen <= ban_kinh_di_bo].astype(np.float32)
    tu, toi, met = np.concatenate([a, b]), np.concatenate([b, a]), np.concatenate([met, met])
    xep = np.lexsort((met, tu))
    cat = np.cumsum(np.bincount(tu, minlength=len(tram)))[:-1]
    return LichChay(ngay=pd.Timestamp(ngay).strftime("%Y-%m-%d"), ma_tram=ma_tram,
                    vi_do=tram["stop_lat"].to_numpy(), kinh_do=tram["stop_lon"].to_numpy(),
                    tuyen_route_id=np.array(ds["route_id"]), tuyen_huong=np.array(ds["huong"], dtype=np.int8),
                    tuyen_tram=ds["tram"], tuyen_len=ds["len"], tuyen_xuong=ds["xuong"],
                    gio_den=ds["den"], gio_di=ds["di"], ma_chuyen=ds["ma"], lech_ngay=ds["lech"],
                    tram_tuyen=tram_tuyen, di_bo_tram=np.split(toi[xep].astype(np.int32), cat),
                    di_bo_met=np.split(met[xep], cat))


def kiem_tra(lich: LichChay, gtfs: dict, gio_ngay_sau=4 * 3600) -> pd.DataFrame:
    """Sáu phép kiểm cấu trúc lịch chạy."""
    dong = []

    def ghi(ten, kq, dat):
        dong.append({"phep_kiem": ten, "ket_qua": kq, "dat": bool(dat)})

    md = chon_chuyen_trong_cua_so(gtfs, lich.ngay, gio_ngay_sau)
    ghi("Số chuyến trong cấu trúc bằng số chuyến chọn từ GTFS", f"{lich.so_chuyen} / {len(md)}", lich.so_chuyen == len(md))
    bang = []
    for r in range(lich.so_tuyen):
        nc, nt = lich.gio_den[r].shape
        bang.append(pd.DataFrame({
            "trip_id": np.repeat(lich.ma_chuyen[r], nt), "thu_tu": np.tile(np.arange(nt), nc),
            "stop_id": np.tile(lich.ma_tram[lich.tuyen_tram[r]], nc),
            "gio_den": (lich.gio_den[r] - lich.lech_ngay[r][:, None].astype(np.int32) * GIAY_MOT_NGAY).ravel(),
            "gio_di": (lich.gio_di[r] - lich.lech_ngay[r][:, None].astype(np.int32) * GIAY_MOT_NGAY).ravel(),
            "len": np.tile(lich.tuyen_len[r], nc), "xuong": np.tile(lich.tuyen_xuong[r], nc)}))
    dl = pd.concat(bang, ignore_index=True).drop_duplicates().sort_values(["trip_id", "thu_tu"], kind="stable") \
        .reset_index(drop=True)
    goc = gtfs["stop_times"][gtfs["stop_times"]["trip_id"].isin(set(md["trip_id"]))].copy()
    goc["thu_tu"] = goc.groupby("trip_id").cumcount()
    goc = goc.sort_values(["trip_id", "thu_tu"], kind="stable").reset_index(drop=True)
    khop = len(goc) == len(dl) and all([
        (goc["trip_id"].to_numpy() == dl["trip_id"].to_numpy()).all(),
        (goc["stop_id"].to_numpy() == dl["stop_id"].to_numpy()).all(),
        (goc["gio_den"].to_numpy() == dl["gio_den"].to_numpy()).all(),
        (goc["gio_di"].to_numpy() == dl["gio_di"].to_numpy()).all(),
        ((goc["pickup_type"] == 0).to_numpy() == dl["len"].to_numpy()).all(),
        ((goc["drop_off_type"] == 0).to_numpy() == dl["xuong"].to_numpy()).all()])
    ghi("Dựng lại stop_times từ cấu trúc, khớp từng dòng với GTFS", f"{len(dl)} / {len(goc)} dòng", khop)
    sai = sum(int((np.diff(b, axis=1) < 0).any(axis=1).sum()) for b in lich.gio_den)
    sai += sum(int((d < a).any(axis=1).sum()) for a, d in zip(lich.gio_den, lich.gio_di))
    ghi("Giờ không giảm dọc mỗi chuyến, giờ đi không trước giờ đến", f"{sai} chuyến vi phạm", sai == 0)
    sai = sum(int((np.diff(b, axis=0) < 0).any()) for b in lich.gio_den) + \
        sum(int((np.diff(b, axis=0) < 0).any()) for b in lich.gio_di)
    ghi("Trong mỗi tuyến (route pattern), các chuyến không vượt nhau (FIFO)", f"{sai} tuyến vi phạm", sai == 0)
    sai = sum(int(lich.tuyen_tram[r][v] != i) for i, c in enumerate(lich.tram_tuyen) for r, v in c)
    tong = sum(len(c) for c in lich.tram_tuyen)
    ghi("Bảng trạm → tuyến trỏ đúng trạm, đủ mọi lượt", f"{tong} lượt, {sai} sai",
        sai == 0 and tong == sum(len(t) for t in lich.tuyen_tram))
    cdb = {(i, int(j)): float(m) for i in range(lich.so_tram) for j, m in zip(lich.di_bo_tram[i], lich.di_bo_met[i])}
    sai = sum(1 for (i, j), m in cdb.items() if cdb.get((j, i)) != m)
    ghi("Bảng đi bộ đối xứng hai chiều", f"{len(cdb)} cạnh có hướng, {sai} sai", sai == 0)
    return pd.DataFrame(dong)


def chuyen_theo_tuyen(gtfs: dict, ngay) -> pd.Series:
    """Số chuyến của chính ngày đó (không tính chuyến hôm trước, hôm sau) theo route_id."""
    dv = lich_chay_trong_ngay(gtfs, ngay)
    return gtfs["trips"][gtfs["trips"]["service_id"].isin(dv)].groupby("route_id").size()


def so_voi_thu_tu(gtfs: dict) -> pd.DataFrame:
    """So từng loại ngày với thứ Tư: số tuyến lệch, số tuyến nghỉ, số chuyến lệch (hai cách đếm)."""
    t4 = chuyen_theo_tuyen(gtfs, CAC_NGAY["T4"])
    dv4 = lich_chay_trong_ngay(gtfs, CAC_NGAY["T4"])
    tr = gtfs["trips"]
    ma4 = set(tr.loc[tr["service_id"].isin(dv4), "trip_id"])
    dong = []
    for ten in ["T2", "T3", "T5", "T6", "T7", "CN"]:
        x = chuyen_theo_tuyen(gtfs, CAC_NGAY[ten])
        tat_ca = t4.index.union(x.index)
        a, b = t4.reindex(tat_ca, fill_value=0), x.reindex(tat_ca, fill_value=0)
        lech = a != b
        dv = lich_chay_trong_ngay(gtfs, CAC_NGAY[ten])
        ma = set(tr.loc[tr["service_id"].isin(dv), "trip_id"])
        ma_khac = ma ^ ma4
        tuyen_khac_ma = set(tr.loc[tr["trip_id"].isin(ma_khac), "route_id"])
        dong.append({"loai_ngay": ten, "ngay": CAC_NGAY[ten], "so_chuyen": int(b.sum()), "so_tuyen_chay": int((b > 0).sum()),
                     "so_tuyen_lech_so_chuyen": int(lech.sum()), "so_tuyen_nghi": int(((a > 0) & (b == 0)).sum()),
                     "so_chuyen_lech_tong_tri_tuyet_doi": int((a - b).abs().sum()),
                     "so_tuyen_khac_tap_chuyen": len(tuyen_khac_ma), "so_chuyen_khac_tap_chuyen": len(ma_khac)})
    df = pd.DataFrame(dong)
    df.loc[len(df)] = {"loai_ngay": "T4", "ngay": CAC_NGAY["T4"], "so_chuyen": int(t4.sum()),
                       "so_tuyen_chay": int((t4 > 0).sum()), **{c: 0 for c in df.columns[4:]}}
    return df


def doi_chieu_noi_bo(lich: LichChay) -> pd.DataFrame:
    """Kiểm code (quy tắc 11): so lịch thứ Tư với dữ liệu cũ (chỉ đọc); chỉ ghi vào outputs/log/kiem_noi_bo."""
    tep = THU_MUC_CU / "lich_chay_2026-10-14.npz"
    if not tep.exists():
        return pd.DataFrame(columns=["muc", "giong"])
    cu = LichChay.nap(tep)
    dong = [("ma_tram", np.array_equal(cu.ma_tram.astype(str), lich.ma_tram.astype(str))),
            ("so_tuyen", cu.so_tuyen == lich.so_tuyen), ("so_chuyen", cu.so_chuyen == lich.so_chuyen)]
    for k in ["tuyen_tram", "tuyen_len", "tuyen_xuong", "gio_den", "gio_di", "lech_ngay", "di_bo_tram", "di_bo_met"]:
        a, b = getattr(lich, k), getattr(cu, k)
        dong.append((k, len(a) == len(b) and all(np.array_equal(x, y) for x, y in zip(a, b))))
    dong.append(("ma_chuyen", len(lich.ma_chuyen) == len(cu.ma_chuyen) and all(
        np.array_equal(x.astype(str), y.astype(str)) for x, y in zip(lich.ma_chuyen, cu.ma_chuyen))))
    return pd.DataFrame(dong, columns=["muc", "giong"])


def chay() -> bool:
    """Dựng 5 lịch, kiểm cấu trúc, so với thứ Tư, kiểm nội bộ. True nếu đạt điều kiện A7."""
    from src.du_lieu.lam_sach import _ghi_md

    gtfs = doc_gtfs()
    di_bo = pd.read_parquet(TEP_DI_BO)[["tram_1", "tram_2", "khoang_cach_m"]]
    tep_ra, kiem, cau_truc = [], [], []
    lich_t4 = None
    for ten in NAM_LOAI_NGAY:
        l = dung_lich(gtfs, CAC_NGAY[ten], di_bo)
        tep = DATA_PROCESSED / f"lich_chay_{ten}.npz"
        l.luu(tep)
        tep_ra.append(tep)
        k = kiem_tra(l, gtfs)
        k.insert(0, "loai_ngay", ten)
        kiem.append(k)
        cau_truc.append({"loai_ngay": ten, "ngay": l.ngay, "so_tuyen_raptor": l.so_tuyen, "so_chuyen_ke_ca_lien_ngay": l.so_chuyen,
                         "so_luot_dung": l.so_luot_dung, "so_canh_di_bo_co_huong": int(sum(len(t) for t in l.di_bo_tram))})
        if ten == "T4":
            lich_t4 = l
    ghi_bang_bam(tep_ra, ghi_chu="A7 lich_ngay")
    kiem = pd.concat(kiem, ignore_index=True)
    cau_truc = pd.DataFrame(cau_truc)
    lech = so_voi_thu_tu(gtfs)
    dc = doi_chieu_noi_bo(lich_t4)
    KIEM_NOI_BO.mkdir(parents=True, exist_ok=True)
    dc.to_csv(KIEM_NOI_BO / "A7_doi_chieu_du_lieu_cu.csv", index=False, encoding="utf-8")

    dk = []
    for ten, (st, sn, sc) in KY_VONG_LECH.items():
        r = lech.set_index("loai_ngay").loc[ten]
        dk.append((ten, f"{st} tuyến ({sn} nghỉ), {sc} chuyến",
                   f"{r['so_tuyen_lech_so_chuyen']} tuyến ({r['so_tuyen_nghi']} nghỉ), {r['so_chuyen_lech_tong_tri_tuyet_doi']} chuyến",
                   bool(r["so_tuyen_lech_so_chuyen"] == st and r["so_tuyen_nghi"] == sn
                        and r["so_chuyen_lech_tong_tri_tuyet_doi"] == sc)))
    for ten in ["T3", "T5"]:
        r = lech.set_index("loai_ngay").loc[ten]
        dk.append((ten, "giống thứ Tư", f"{r['so_tuyen_khac_tap_chuyen']} tuyến, {r['so_chuyen_khac_tap_chuyen']} chuyến khác",
                   bool(r["so_chuyen_khac_tap_chuyen"] == 0)))
    dk = pd.DataFrame(dk, columns=["loai_ngay", "ky_vong", "thuc_te", "dat"])

    b = OUTPUTS / "bang"
    for ten, df, td in [("A7_kiem_dieu_kien", dk, "A7. Lệch so với thứ Tư (Brief giao thức, mục 2)"),
                        ("A7_so_voi_thu_tu", lech, "A7. So từng loại ngày với thứ Tư"),
                        ("A7_cau_truc_lich", cau_truc, "A7. Kích thước cấu trúc lịch chạy"),
                        ("A7_kiem_cau_truc", kiem, "A7. Sáu phép kiểm cấu trúc lịch chạy")]:
        df.to_csv(b / f"{ten}.csv", index=False, encoding="utf-8")
        _ghi_md(df, b / f"{ten}.md", td)
    lv = lech.set_index("loai_ngay")
    ghi_so_lieu({f"A7_{t}_{c}": int(lv.loc[t, c]) for t in ["T2", "T6", "T7", "CN"]
                 for c in ["so_tuyen_lech_so_chuyen", "so_tuyen_nghi", "so_chuyen_lech_tong_tri_tuyet_doi", "so_chuyen"]}
                | {"A7_T4_so_chuyen": int(lv.loc["T4", "so_chuyen"]),
                   "A7_T4_so_tuyen_raptor": int(cau_truc.set_index("loai_ngay").loc["T4", "so_tuyen_raptor"])})

    with pd.option_context("display.width", 230):
        for ten, df in [("Điều kiện đạt", dk), ("So với thứ Tư", lech), ("Cấu trúc", cau_truc),
                        ("Kiểm cấu trúc (lỗi)", kiem[~kiem["dat"]]), ("Kiểm nội bộ (kiem_noi_bo)", dc)]:
            print(f"\n{ten}:\n", df.to_string(index=False))
    print("\nKiểm cấu trúc:", int(kiem["dat"].sum()), "/", len(kiem))
    dat = bool(dk["dat"].all() and kiem["dat"].all())
    print("A7:", "ĐẠT" if dat else "KHÔNG ĐẠT")
    return dat


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
