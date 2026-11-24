"""Tra cứu tuyến, trạm và thông tin phụ cho front-end. Chạy trên máy, không cần mạng.

Dùng lại lịch chạy 5 loại ngày mà DichVuDinhTuyen đã nạp (không nạp lại stop_times.txt), cộng shapes.txt để vẽ đường theo phố.
- danh_sach_tuyen(): mọi tuyến có chạy, kèm màu, giá vé, số chuyến và giờ chạy của lịch thứ Tư (lịch chính của nghiên cứu).
- chi_tiet_tuyen(): mỗi chiều một khối gồm dãy trạm, đường vẽ, giờ xuất bến, giãn cách.
- thong_tin_tram(): tuyến đi qua trạm và các chuyến kế tiếp theo lịch (không phải thời gian thực).
- tram_gan(), ten_diem_gan(): trạm quanh một tọa độ; tên gọi cho điểm người dùng bấm trên bản đồ.
- bo_sung_ket_qua(): thêm vào kết quả /api/tim đường vẽ theo phố và tần suất của từng chặng xe; lộ trình cùng nghiệm
  dựng từ tuyến chung của nghiên cứu (src.danh_gia.tuyen_chung, phụ lục 02).

Giãn cách: lấy các khoảng cách giữa hai chuyến liền nhau trong 06:00–20:00, ghi từ phân vị 10 đến phân vị 90
(bỏ vài khoảng lẻ lúc đổi ca), làm tròn phút. Đây là số theo lịch GTFS, không phải số đo thực tế.
"""
from collections import Counter

import copy

import numpy as np
import pandas as pd

from src.danh_gia.tuyen_chung import cac_chang_xe, chi_muc, tuyen_chung_mot_chang
from src.du_lieu.mang_di_bo import toa_do_phang
from web.backend.dich_vu_dinh_tuyen import NGAY_THEO_LOAI, doc_gio, doi_gio, doc_tuyen_ho_tro

TOI_DA_CUNG_NGHIEM = 4     # mỗi nhóm phương án hiện tối đa 4 lộ trình cùng nghiệm
# Tiện ích của web (không thuộc định nghĩa F, A, B):
CHO_THUA_PHUT = 30         # chặng xe "thưa chuyến": lỡ chuyến này phải chờ chuyến sau cùng tuyến từ 30 phút (hoặc là chuyến cuối)
TOI_DA_LUA_CHON_KHAC = 3   # mỗi nhóm hiện tối đa 3 lộ trình cùng quãng đi bộ, cùng số chuyến nhưng đến muộn hơn

GIO_BAT_DAU_GIAN_CACH = 6 * 3600
GIO_KET_THUC_GIAN_CACH = 20 * 3600


def giay_tu_gio(hhmm):
    """'HH:MM' -> giây, nhận cả giờ quá 24 như GTFS ('24:10')."""
    gio, phut = hhmm.split(":")
    return int(gio) * 3600 + int(phut) * 60


def chuyen_som_nhat(lich, route_id: str, s: int, d: int, t_san_sang: int, dem: int):
    """Chuyến sớm nhất của tuyến route_id (mọi route pattern của tuyến) đi từ trạm s tới trạm d, lên được khi có mặt tại s
    lúc t_san_sang (giờ chạy ≥ t_san_sang + đệm lên xe). Cùng cách chọn với src.danh_gia.tuyen_chung.tuyen_chung_mot_chang."""
    tot = None
    for r2, i in chi_muc(lich)[s]:
        if str(lich.tuyen_route_id[r2]) != route_id:
            continue
        tram = lich.tuyen_tram[r2]
        j = next((j for j in range(i + 1, len(tram)) if tram[j] == d and lich.tuyen_xuong[r2][j]), None)
        if j is None:
            continue
        di = lich.gio_di[r2][:, i]
        kip = np.nonzero(di >= t_san_sang + dem)[0]
        if len(kip) == 0:
            continue
        k = kip[np.lexsort((lich.gio_den[r2][kip, j], di[kip]))[0]]
        ung = (int(di[k]), int(lich.gio_den[r2][k, j]), int(r2), int(k), int(i), int(j))
        if tot is None or ung < tot:
            tot = ung
    if tot is None:
        return None
    return {"gio_len": tot[0], "gio_xuong": tot[1], "tuyen": tot[2], "chuyen": tot[3], "vi_tri_len": tot[4], "vi_tri_xuong": tot[5]}


def khoa_so_tuyen(so):
    """Xếp số tuyến tự nhiên: 01, 03, 18, 61-1, 150, 156D…"""
    dau = ""
    for k in so:
        if k.isdigit():
            dau += k
        else:
            break
    return (int(dau) if dau else 10 ** 6, so)


TIEN_TO_LIEN_TINH = ("60-", "61-", "62-", "63-", "70-", "72-")


def loai_tuyen(so, gia_ve):
    """Loại tuyến suy từ số hiệu và giá vé (GTFS không có trường này):
    số hiệu 60-x, 61-x, 62-x, 63-x, 70-x, 72-x là tuyến liên tỉnh; còn lại là tuyến nội thành."""
    if so.startswith(TIEN_TO_LIEN_TINH) or so in ("172",):
        return "Liên tỉnh"
    return "Nội thành · miễn vé" if gia_ve == 0 else "Nội thành · có thu vé"


def do_dai_m(toa_do):
    """Chiều dài (mét) của một đường [[kinh độ, vĩ độ], ...]."""
    if len(toa_do) < 2:
        return 0.0
    a = np.asarray(toa_do, dtype=float)
    x, y = toa_do_phang(a[:, 1], a[:, 0])
    return float(np.hypot(np.diff(x), np.diff(y)).sum())


def gian_cach(cac_gio):
    """cac_gio: giây xuất bến đã xếp tăng. Trả về {"tu", "den"} phút hoặc None nếu quá ít chuyến."""
    g = np.asarray([x for x in cac_gio if GIO_BAT_DAU_GIAN_CACH <= x <= GIO_KET_THUC_GIAN_CACH], dtype=float)
    if len(g) < 3:
        return None
    khoang = np.diff(g) / 60
    khoang = khoang[khoang > 0]
    if len(khoang) == 0:
        return None
    tu, den = (int(round(x)) for x in np.percentile(khoang, [10, 90]))
    return {"tu": max(1, tu), "den": max(1, den)}


class ThongTinMang:
    def __init__(self, dich_vu, thu_muc_gtfs, bo_dia_diem=None):
        self.dv = dich_vu
        self.lich = dich_vu.lich
        tram = pd.read_csv(thu_muc_gtfs / "stops.txt", dtype=str, keep_default_na=False)
        # ho_tro_khuyet_tat: wheelchair_boarding = 1 (eBMS ghi trạm "Có" hỗ trợ người khuyết tật). Dữ liệu chỉ có ở cấp trạm,
        # không có ở cấp tuyến hay cấp xe (eBMS và trips.txt không cho biết xe có sàn thấp, cầu dẫn hay không).
        self.tram = {r.stop_id: {"ma": r.stop_id, "ma_hien_thi": r.stop_code, "ten": r.stop_name, "dia_chi": r.stop_desc,
                                 "vi_do": float(r.stop_lat), "kinh_do": float(r.stop_lon),
                                 "ho_tro_khuyet_tat": r.wheelchair_boarding == "1"} for r in tram.itertuples()}
        tuyen = pd.read_csv(thu_muc_gtfs / "routes.txt", dtype=str, keep_default_na=False)
        # Tuyến có xe hỗ trợ người khuyết tật: từ tệp ghi tay data\raw\tuyen_ho_tro_khuyet_tat.csv (không có trong eBMS/GTFS)
        so_ho_tro, self.nguon_tuyen_ho_tro = doc_tuyen_ho_tro(thu_muc_gtfs.parent / "raw" / "tuyen_ho_tro_khuyet_tat.csv")
        self.tuyen = {r.route_id: {"route_id": r.route_id, "so": r.route_short_name, "ten": r.route_long_name,
                                   "xe_ho_tro_khuyet_tat": r.route_short_name in so_ho_tro,
                                   "don_vi": r.route_desc.replace("Đơn vị vận hành:", "").strip(),
                                   "mau": "#" + r.route_color, "mau_chu": "#" + r.route_text_color,
                                   "gia_ve": int(dich_vu.gia_theo_tuyen.get(r.route_id, 0))}
                      for r in tuyen.itertuples()}
        chuyen = pd.read_csv(thu_muc_gtfs / "trips.txt", dtype=str, keep_default_na=False)
        self.huong_chuyen = dict(zip(chuyen["trip_id"], chuyen["direction_id"]))
        self.ten_huong = dict(zip(chuyen["trip_id"], chuyen["trip_headsign"]))
        self.hinh_chuyen = dict(zip(chuyen["trip_id"], chuyen["shape_id"]))

        # Đường vẽ: shape_id -> mảng (n, 2) [kinh độ, vĩ độ] và quãng đường tích lũy (mét)
        hinh = pd.read_csv(thu_muc_gtfs / "shapes.txt", dtype={"shape_id": str})
        hinh = hinh.sort_values(["shape_id", "shape_pt_sequence"], kind="stable")
        self.hinh = {}
        for ma, nhom in hinh.groupby("shape_id", sort=False):
            self.hinh[ma] = (nhom[["shape_pt_lon", "shape_pt_lat"]].to_numpy(), nhom["shape_dist_traveled"].to_numpy())

        # Theo từng loại ngày: route_id -> hướng -> các tuyến r (nghĩa RAPTOR); mã trạm -> chỉ số trạm
        self.r_theo_tuyen, self.chi_so_tram = {}, {}
        for loai, lich in self.lich.items():
            bang = {}
            for r, (route_id, huong) in enumerate(zip(lich.tuyen_route_id, lich.tuyen_huong)):
                bang.setdefault(str(route_id), {}).setdefault(int(huong), []).append(r)
            self.r_theo_tuyen[loai] = bang
            self.chi_so_tram[loai] = {str(m): i for i, m in enumerate(lich.ma_tram)}

        # Trạm có tuyến chạy qua (để tìm trạm gần) và các số tuyến qua mỗi trạm
        so_qua_tram = {}
        for lich in self.lich.values():
            for i, cap in enumerate(lich.tram_tuyen):
                for r in np.unique(cap[:, 0]) if len(cap) else []:
                    so_qua_tram.setdefault(str(lich.ma_tram[i]), set()).add(str(lich.tuyen_route_id[r]))
        self.tuyen_qua_tram = {ma: sorted(ds, key=lambda x: khoa_so_tuyen(self.tuyen.get(x, {"so": x})["so"]))
                               for ma, ds in so_qua_tram.items()}
        self.ma_tram_co_tuyen = np.array([m for m in self.tuyen_qua_tram if m in self.tram])
        self.x_tram, self.y_tram = toa_do_phang([self.tram[m]["vi_do"] for m in self.ma_tram_co_tuyen],
                                                [self.tram[m]["kinh_do"] for m in self.ma_tram_co_tuyen])

        # Địa điểm OSM để đặt tên điểm bấm trên bản đồ: nhóm "nơi chốn" (trường, chợ, bệnh viện…) và nhóm tên đường
        self.dia_diem, self.duong_pho = self._bang_toa_do([]), self._bang_toa_do([])
        if bo_dia_diem is not None:
            loai = lambda d: d["thong_tin"].get("loai_osm", "")
            noi_chon = [d["thong_tin"] for d in bo_dia_diem.dong if d.get("diem", 1) >= 2 and not loai(d).startswith("highway")]
            duong = [d["thong_tin"] for d in bo_dia_diem.dong if loai(d).startswith("highway")]
            self.dia_diem, self.duong_pho = self._bang_toa_do(noi_chon), self._bang_toa_do(duong)

        self._ds_tuyen = None

    # ---------- tiện ích ----------
    @staticmethod
    def _bang_toa_do(ds):
        x, y = toa_do_phang([d["vi_do"] for d in ds], [d["kinh_do"] for d in ds])
        return {"ds": ds, "x": np.asarray(x), "y": np.asarray(y)}

    @staticmethod
    def _gan_nhat(bang, x, y):
        if not bang["ds"]:
            return None, None
        kc = np.hypot(bang["x"] - x, bang["y"] - y)
        j = int(np.argmin(kc))
        return bang["ds"][j], float(kc[j])

    def _the_tuyen(self, route_id):
        t = self.tuyen.get(route_id, {"route_id": route_id, "so": route_id, "ten": "", "don_vi": "",
                                      "mau": "#888888", "mau_chu": "#FFFFFF", "gia_ve": 0, "xe_ho_tro_khuyet_tat": False})
        return {k: t[k] for k in ("route_id", "so", "ten", "mau", "mau_chu", "xe_ho_tro_khuyet_tat")}

    def _chuyen_cua_chieu(self, loai, route_id, huong):
        """Mọi chuyến của một chiều trong ngày: list (giờ xuất bến, r, c), chỉ chuyến của chính ngày đó."""
        lich = self.lich[loai]
        ds = []
        for r in self.r_theo_tuyen[loai].get(route_id, {}).get(huong, []):
            lech = lich.lech_ngay[r]
            gio = lich.gio_di[r][:, 0]
            ds += [(int(gio[c]), r, c) for c in range(len(gio)) if lech[c] == 0]
        return sorted(ds)

    def _duong_tu_hinh(self, shape_id, cac_diem):
        """Cắt đường vẽ của shape theo dãy điểm (kinh độ, vĩ độ) đi qua. Không khớp thì trả về None."""
        if shape_id not in self.hinh:
            return None
        toa_do, _ = self.hinh[shape_id]
        hx, hy = toa_do_phang(toa_do[:, 1], toa_do[:, 0])
        vi_tri, truoc = [], 0
        for kd, vd in cac_diem:
            x, y = toa_do_phang(vd, kd)
            kc = np.hypot(hx[truoc:] - x, hy[truoc:] - y) + 0.5 * np.arange(len(hx) - truoc)   # ưu tiên điểm gần phía trước
            j = int(np.argmin(kc))
            if np.hypot(hx[truoc + j] - x, hy[truoc + j] - y) > 300:          # trạm cách đường vẽ quá xa: không tin shape
                return None
            truoc += j
            vi_tri.append(truoc)
        if vi_tri[-1] <= vi_tri[0]:
            return None
        duong = toa_do[vi_tri[0]:vi_tri[-1] + 1].tolist()
        return [list(cac_diem[0])] + duong + [list(cac_diem[-1])]

    # ---------- danh sách tuyến ----------
    def danh_sach_tuyen(self):
        if self._ds_tuyen is None:
            ds = []
            for route_id in set().union(*(b.keys() for b in self.r_theo_tuyen.values())):
                the = self.tuyen.get(route_id)
                if the is None:
                    continue
                gio = [g for h in (0, 1) for g, _, _ in self._chuyen_cua_chieu("T4", route_id, h)]
                ds.append({**self._the_tuyen(route_id), "don_vi": the["don_vi"], "gia_ve": the["gia_ve"],
                           "loai_tuyen": loai_tuyen(the["so"], the["gia_ve"]),
                           "so_chuyen_T4": len(gio),
                           "loai_ngay_chay": [x for x in self.lich if route_id in self.r_theo_tuyen[x]],
                           "gio_dau": doi_gio(min(gio)) if gio else None, "gio_cuoi": doi_gio(max(gio)) if gio else None})
            self._ds_tuyen = sorted(ds, key=lambda t: khoa_so_tuyen(t["so"]))
        return self._ds_tuyen

    # ---------- chi tiết một tuyến ----------
    def chi_tiet_tuyen(self, route_id, loai_ngay):
        if route_id not in self.tuyen:
            raise KeyError(route_id)
        lich = self.lich[loai_ngay]
        cac_chieu = []
        for huong in sorted(self.r_theo_tuyen[loai_ngay].get(route_id, {})):
            ds = self._chuyen_cua_chieu(loai_ngay, route_id, huong)
            if not ds:
                continue
            dem = Counter(r for _, r, _ in ds)
            r_chinh = max(dem, key=lambda r: (dem[r], len(lich.tuyen_tram[r])))   # dãy trạm có nhiều chuyến nhất
            chuyen_mau = [str(lich.ma_chuyen[r][c]) for _, r, c in ds]
            ten_huong = Counter(self.ten_huong.get(t, "") for t in chuyen_mau).most_common(1)[0][0]
            cac_tram = [self.tram.get(str(lich.ma_tram[i]), {"ma": str(lich.ma_tram[i]), "ten": str(lich.ma_tram[i]),
                                                             "ma_hien_thi": "", "vi_do": float(lich.vi_do[i]),
                                                             "kinh_do": float(lich.kinh_do[i]), "ho_tro_khuyet_tat": False})
                        for i in lich.tuyen_tram[r_chinh]]
            cac_tram = [{k: t[k] for k in ("ma", "ma_hien_thi", "ten", "vi_do", "kinh_do", "ho_tro_khuyet_tat")} for t in cac_tram]
            trip_chinh = next(str(lich.ma_chuyen[r][c]) for _, r, c in ds if r == r_chinh)
            shape_id = self.hinh_chuyen.get(trip_chinh)
            duong, cu_ly = None, None
            if shape_id in self.hinh:
                duong = self.hinh[shape_id][0].tolist()
                cu_ly = round(float(self.hinh[shape_id][1].max()) / 1000, 1)
            gio = [g for g, _, _ in ds]
            # thời gian một chuyến: từ lúc rời trạm đầu tới lúc đến trạm cuối, lấy trung vị các chuyến trong ngày
            phut_chuyen = [(lich.gio_den[r][c, -1] - lich.gio_di[r][c, 0]) / 60 for _, r, c in ds]
            cac_chieu.append({
                "huong": huong, "ten_huong": ten_huong, "so_chuyen": len(ds),
                "diem_khoi_hanh": cac_tram[0]["ten"], "diem_ket_thuc": cac_tram[-1]["ten"],
                "phut_hanh_trinh": int(round(float(np.median(phut_chuyen)))),
                "gio_dau": doi_gio(gio[0]), "gio_cuoi": doi_gio(gio[-1]), "gian_cach": gian_cach(gio),
                "cac_gio": [doi_gio(g) for g in gio], "cac_tram": cac_tram,
                "so_tram_ho_tro": sum(t["ho_tro_khuyet_tat"] for t in cac_tram),
                "duong": duong or [[t["kinh_do"], t["vi_do"]] for t in cac_tram], "cu_ly_km": cu_ly,
            })
        the = self.tuyen[route_id]
        return {**self._the_tuyen(route_id), "don_vi": the["don_vi"], "gia_ve": the["gia_ve"],
                "loai_tuyen": loai_tuyen(the["so"], the["gia_ve"]), "loai_ngay": loai_ngay, "ngay_lich": NGAY_THEO_LOAI[loai_ngay], "cac_chieu": cac_chieu,
                "nguon_tuyen_ho_tro": self.nguon_tuyen_ho_tro}

    # ---------- một trạm ----------
    def thong_tin_tram(self, ma, gio, loai_ngay, so_chuyen=10):
        if ma not in self.tram:
            raise KeyError(ma)
        lich = self.lich[loai_ngay]
        t = doc_gio(gio)
        i = self.chi_so_tram[loai_ngay].get(ma)
        ke_tiep, theo_tuyen = [], {}
        if i is not None and len(lich.tram_tuyen[i]):
            for r, v in lich.tram_tuyen[i]:
                if v == len(lich.tuyen_tram[r]) - 1 or not lich.tuyen_len[r][v]:      # trạm cuối hoặc không cho lên
                    continue
                route_id = str(lich.tuyen_route_id[r])
                gio_di = lich.gio_di[r][:, v]
                for c in np.nonzero(gio_di >= t)[0]:
                    trip = str(lich.ma_chuyen[r][c])
                    ke_tiep.append((int(gio_di[c]), route_id, self.ten_huong.get(trip, "")))
        ke_tiep.sort()
        for g, route_id, huong in ke_tiep:                 # chuyến gần nhất của mỗi tuyến + hướng
            theo_tuyen.setdefault((route_id, huong), g)
        cac_tuyen = [{**self._the_tuyen(rid), "huong": huong, "chuyen_ke": doi_gio(g)}
                     for (rid, huong), g in sorted(theo_tuyen.items(), key=lambda x: x[1])]
        # tuyến đi qua nhưng không còn chuyến nào sau giờ này
        con = {rid for rid, _ in theo_tuyen}
        cac_tuyen += [{**self._the_tuyen(rid), "huong": "", "chuyen_ke": None}
                      for rid in self.tuyen_qua_tram.get(ma, []) if rid not in con]
        return {"tram": self.tram[ma], "gio": gio, "loai_ngay": loai_ngay, "ngay_lich": NGAY_THEO_LOAI[loai_ngay],
                "cac_tuyen": cac_tuyen,
                "chuyen_ke_tiep": [{"gio": doi_gio(g), "sau_phut": (g - t) // 60, **self._the_tuyen(rid), "huong": huong}
                                   for g, rid, huong in ke_tiep[:so_chuyen]]}

    # ---------- quanh một tọa độ ----------
    def tram_gan(self, vi_do, kinh_do, ban_kinh=500, gioi_han=8):
        x, y = toa_do_phang(vi_do, kinh_do)
        kc = np.hypot(self.x_tram - x, self.y_tram - y)
        thu_tu = [j for j in np.argsort(kc)[:gioi_han] if kc[j] <= ban_kinh]
        return [{**self.tram[str(self.ma_tram_co_tuyen[j])], "khoang_cach_m": int(round(kc[j])),
                 "cac_tuyen": [self._the_tuyen(r) for r in self.tuyen_qua_tram[str(self.ma_tram_co_tuyen[j])]]}
                for j in thu_tu]

    def ten_diem_gan(self, vi_do, kinh_do):
        """Tên cho điểm bấm trên bản đồ: nơi chốn OSM trong 60 m; không có thì trạm trong 200 m; rồi tên đường trong 80 m."""
        x, y = toa_do_phang(vi_do, kinh_do)
        dd, kc = self._gan_nhat(self.dia_diem, x, y)
        if dd is not None and kc <= 60:
            return {"ten": dd["ten"], "nguon": "dia_diem", "khoang_cach_m": int(round(kc))}
        kc_tram = np.hypot(self.x_tram - x, self.y_tram - y)
        j = int(np.argmin(kc_tram))
        if kc_tram[j] <= 200:
            t = self.tram[str(self.ma_tram_co_tuyen[j])]
            return {"ten": f"Gần trạm {t['ten']} ({t['ma_hien_thi']})", "nguon": "tram", "khoang_cach_m": int(round(kc_tram[j]))}
        duong, kc = self._gan_nhat(self.duong_pho, x, y)
        if duong is not None and kc <= 80:
            return {"ten": f"Đường {duong['ten']}", "nguon": "duong", "khoang_cach_m": int(round(kc))}
        return {"ten": None, "nguon": None, "khoang_cach_m": None}

    # ---------- thêm vào kết quả tìm đường ----------
    def bo_sung_ket_qua(self, kq):
        """Mỗi chặng xe thêm: duong (vẽ theo phố, nếu khớp shape), km, tan_suat {tu, den} quanh giờ lên, chuyen_sau.
        Mỗi phương án thêm km_xe (tổng quãng đi xe) và km_di_bo."""
        if kq.get("trang_thai") != "co_hanh_trinh":
            return kq
        loai = kq["dau_vao"]["loai_ngay"]
        da_lam = set()
        for pa in kq["phuong_an"].values():
            if id(pa) not in da_lam:                       # F, A, B trùng nhau dùng chung một đối tượng
                da_lam.add(id(pa))
                self._bo_sung_mot(loai, pa)
        self.them_cung_nghiem(kq)
        self.them_lua_chon_khac(kq)
        self.them_neu_lo_chuyen(kq)
        return kq

    def _bo_sung_mot(self, loai, pa):
        """Một phương án: đường vẽ, số km, tần suất, chuyến sau của từng chặng xe; km_xe, km_di_bo."""
        lich = self.lich[loai]
        km_xe = 0.0
        for ch in pa["cac_chang"]:
            if ch["loai"] != "xe":
                continue
            diem = [(t["kinh_do"], t["vi_do"]) for t in ch["cac_tram"]]
            ch["duong"] = self._duong_tu_hinh(self.hinh_chuyen.get(ch["trip_id"]), diem) or [list(p) for p in diem]
            ch["km"] = round(do_dai_m(ch["duong"]) / 1000, 2)
            km_xe += ch["km"]
            # tần suất: mọi chuyến cùng tuyến, cùng hướng dừng ở trạm lên, trong 1 giờ trước và sau giờ lên
            huong = self.huong_chuyen.get(ch["trip_id"])
            i = self.chi_so_tram[loai].get(ch["cac_tram"][0].get("ma", ""))
            ch["tan_suat"], ch["chuyen_sau"] = None, None
            if huong is None or i is None:
                continue
            t_len = giay_tu_gio(ch["gio_len"])
            cac_gio = set()
            for r in self.r_theo_tuyen[loai].get(ch["route_id"], {}).get(int(huong), []):
                for v in np.nonzero(lich.tuyen_tram[r] == i)[0]:
                    cac_gio |= {int(g) for g in lich.gio_di[r][:, v]}
            cac_gio = sorted(cac_gio)
            gan = [g for g in cac_gio if abs(g - t_len) <= 3600]
            khoang = [round((b - a) / 60) for a, b in zip(gan, gan[1:]) if b > a]
            if khoang:
                ch["tan_suat"] = {"tu": max(1, min(khoang)), "den": max(khoang)}
            sau = [g for g in cac_gio if g >= t_len + 60]          # giờ lên chỉ ghi tới phút: bỏ chính chuyến đang đi
            if sau:
                ch["chuyen_sau"] = doi_gio(sau[0])
            # tuyến thưa chuyến: lỡ chuyến này phải chờ lâu (giờ theo lịch cố định, xe thực tế có thể sớm hoặc muộn)
            ch["cho_neu_lo_phut"] = round((sau[0] - t_len) / 60) if sau else None
            ch["thua_chuyen"] = not sau or ch["cho_neu_lo_phut"] >= CHO_THUA_PHUT
        pa["km_xe"] = round(km_xe, 1)
        pa["km_di_bo"] = round(pa["di_bo_m"] / 1000, 2)

    # ---------- lộ trình cùng nghiệm từ tuyến chung (phụ lục 02 của giao thức) ----------
    def them_cung_nghiem(self, kq):
        """Với mỗi nhóm phương án, mỗi chặng xe: các tuyến chung (src.danh_gia.tuyen_chung.tuyen_chung_mot_chang) có chuyến
        "giữ hành trình" (tới trạm xuống kịp chặng xe kế; ở chặng xe cuối thì tới đúng giờ như chặng chính) dựng thành một lộ
        trình thay chặng đó. Cùng trạm lên, trạm xuống, cùng số chuyến, cùng quãng đi bộ, cùng giờ đến: T, K, W không đổi,
        F, A, B không đổi. Ví dụ 148 › 103 và 07 › 103: ra trạm, xe nào tới trước thì lên xe đó.
        Kết quả: kq["bien_the"] = {"F": ["F1", "F2"], ...}, các lộ trình thêm nằm trong kq["phuong_an"]."""
        lich, toa, g = kq["_lich"], kq["_toa_do"], kq["_gio"]
        dem = self.dv.ts.dem_len_xe
        bien_the = {}
        for nhom in kq["nhom_trung"]:
            goc_ma = nhom[0]
            goc = kq["phuong_an"][goc_ma]
            raw = goc["_goc_chang"]
            xe = cac_chang_xe(raw, g, dem)
            ds, da_co = [], set()
            for n, x in enumerate(xe):
                c = x["c"]
                r = int(c["tuyen"])
                s, d = int(lich.tuyen_tram[r][c["vi_tri_len"]]), int(lich.tuyen_tram[r][c["vi_tri_xuong"]])
                ke_ben = {str(lich.tuyen_route_id[y["c"]["tuyen"]]) for m, y in enumerate(xe) if abs(m - n) == 1}
                cuoi = n == len(xe) - 1
                for t in tuyen_chung_mot_chang(lich, r, s, d, x["t_san_sang"], dem):
                    giu = t["gio_xuong"] == c["gio_xuong"] if cuoi else t["gio_xuong"] <= x["moc"]
                    if not giu or t["route_id"] in ke_ben or t["route_id"] in da_co or len(ds) >= TOI_DA_CUNG_NGHIEM:
                        continue
                    moi = copy.deepcopy({k: v for k, v in goc.items() if k != "_goc_chang"})
                    moi["cac_chang"][x["k"]] = self.dv.chang_json(lich, {"loai": "xe", **{k: t[k] for k in (
                        "tuyen", "chuyen", "vi_tri_len", "vi_tri_xuong", "gio_len", "gio_xuong")}}, toa)
                    xe_moi = [y for y in moi["cac_chang"] if y["loai"] == "xe"]
                    moi["cac_tuyen"] = [y["so_tuyen"] for y in xe_moi]
                    moi["gia_ve"] = int(sum(y["gia_ve"] for y in xe_moi))
                    moi["la_bien_the_cua"] = goc_ma
                    raw_moi = list(raw)
                    raw_moi[x["k"]] = {"loai": "xe", **{k: t[k] for k in (
                        "tuyen", "chuyen", "vi_tri_len", "vi_tri_xuong", "gio_len", "gio_xuong")}}
                    moi["_goc_chang"] = raw_moi
                    self._bo_sung_mot(kq["dau_vao"]["loai_ngay"], moi)
                    ma = f"{goc_ma}{len(ds) + 1}"
                    kq["phuong_an"][ma] = moi
                    ds.append(ma)
                    da_co.add(t["route_id"])
            if ds:
                bien_the[goc_ma] = ds
        kq["bien_the"] = bien_the
        return kq

    # ---------- lộ trình cùng quãng đi bộ, cùng số chuyến, đến muộn hơn (tiện ích của web) ----------
    def _noi_lai(self, lich, raw, k, t_moi, dem):
        """Thay chặng xe thứ k của hành trình raw (dạng chặng của src) bằng chuyến t_moi; các chặng sau giữ nguyên trạm và tuyến:
        chặng đi bộ dời giờ (giữ thời gian đi), chặng xe lấy chuyến sớm nhất cùng tuyến kịp lên. Trả về (chặng, giờ tới) hoặc None."""
        moi = list(raw[:k])
        moi.append({"loai": "xe", **{x: t_moi[x] for x in ("tuyen", "chuyen", "vi_tri_len", "vi_tri_xuong", "gio_len", "gio_xuong")}})
        gio = t_moi["gio_xuong"]
        for c in raw[k + 1:]:
            if c["loai"] == "xe":
                r = int(c["tuyen"])
                s, d = int(lich.tuyen_tram[r][c["vi_tri_len"]]), int(lich.tuyen_tram[r][c["vi_tri_xuong"]])
                t = chuyen_som_nhat(lich, str(lich.tuyen_route_id[r]), s, d, gio, dem)
                if t is None:
                    return None
                moi.append({"loai": "xe", **t})
                gio = t["gio_xuong"]
            else:
                dai = int(c["gio_ket_thuc"] - c["gio_bat_dau"])
                moi.append({**c, "gio_bat_dau": gio, "gio_ket_thuc": gio + dai})
                gio += dai
        return moi, gio

    def them_lua_chon_khac(self, kq):
        """Với mỗi nhóm phương án: thay một chặng xe bằng tuyến chung (cùng trạm lên, trạm xuống) mà chuyến của nó tới muộn hơn
        mốc giữ hành trình, rồi đi tiếp các chặng sau bằng chuyến kế của đúng các tuyến cũ. Cùng quãng đi bộ W, cùng số chuyến,
        đến muộn hơn; chỉ giữ lộ trình còn trong vùng đủ nhanh Ω (giờ tới ≤ giờ muộn nhất của Ω). Ví dụ F là 148 › 103 thì thêm
        07 › 103 (tới muộn hơn vài phút) để người dùng ra trạm thấy xe nào tới trước thì đi, không phải đợi riêng một tuyến.
        Kết quả: kq["lua_chon_khac"] = {"F": ["F_K1", ...]}; mỗi lộ trình thêm có cham_hon_giay, la_lua_chon_cua."""
        lich, toa, g = kq["_lich"], kq["_toa_do"], kq["_gio"]
        dem = self.dv.ts.dem_len_xe
        t_sao = kq["thuat_toan"]["T_sao_giay"]
        han = g + t_sao + max(self.dv.dn.noi * t_sao, self.dv.dn.san_giay)
        loai = kq["dau_vao"]["loai_ngay"]
        da_hien = {tuple(c["route_id"] for c in pa["cac_chang"] if c["loai"] == "xe") for pa in kq["phuong_an"].values()}
        ket_qua = {}
        for nhom in kq["nhom_trung"]:
            goc_ma = nhom[0]
            goc = kq["phuong_an"][goc_ma]
            raw = goc["_goc_chang"]
            ung = []
            for n, x in enumerate(cac_chang_xe(raw, g, dem)):
                c = x["c"]
                r = int(c["tuyen"])
                s, d = int(lich.tuyen_tram[r][c["vi_tri_len"]]), int(lich.tuyen_tram[r][c["vi_tri_xuong"]])
                for t in tuyen_chung_mot_chang(lich, r, s, d, x["t_san_sang"], dem):
                    if t["gio_xuong"] <= x["moc"]:          # giữ hành trình: đã là lộ trình cùng nghiệm (them_cung_nghiem)
                        continue
                    noi = self._noi_lai(lich, raw, x["k"], t, dem)
                    if noi is None or noi[1] > han:
                        continue
                    ung.append((noi[1], n, t["route_id"], noi[0]))
            ung.sort(key=lambda u: (u[0], u[1], u[2]))
            ds = []
            for gio_toi, _, _, chang in ung:
                if len(ds) >= TOI_DA_LUA_CHON_KHAC:
                    break
                xe = [c for c in chang if c["loai"] == "xe"]
                chuoi = tuple(str(lich.tuyen_route_id[int(c["tuyen"])]) for c in xe)
                if chuoi in da_hien:
                    continue
                da_hien.add(chuoi)
                T = int(gio_toi - g)
                # Dạng hiển thị: chặng đi bộ chép từ lộ trình gốc (cùng trạm, cùng mét; chỉ dời giờ), chặng xe dựng lại.
                # Không tính lại mét đi bộ vì cạnh đi bộ của điểm đi, điểm đến (trạm ảo) đã được gỡ sau khi tìm xong.
                pa = copy.deepcopy({k: v for k, v in goc.items() if k not in ("_goc_chang", "la_bien_the_cua")})
                for i, c in enumerate(chang):
                    if c["loai"] == "xe":
                        pa["cac_chang"][i] = self.dv.chang_json(lich, c, toa)
                    else:
                        pa["cac_chang"][i].update({"gio_bat_dau": doi_gio(c["gio_bat_dau"]), "gio_ket_thuc": doi_gio(c["gio_ket_thuc"])})
                xe_moi = [c for c in pa["cac_chang"] if c["loai"] == "xe"]
                pa["_goc_chang"] = chang
                pa.update({"phut": round(T / 60, 1), "giay": T, "gio_den": doi_gio(g + T),
                           "cac_tuyen": [c["so_tuyen"] for c in xe_moi], "gia_ve": int(sum(c["gia_ve"] for c in xe_moi)),
                           "la_lua_chon_cua": goc_ma, "loai_lua_chon": "cung_di_bo", "cham_hon_giay": int(T - goc["giay"])})
                self._bo_sung_mot(loai, pa)
                ma = f"{goc_ma}_K{len(ds) + 1}"
                kq["phuong_an"][ma] = pa
                ds.append(ma)
            if ds:
                ket_qua[goc_ma] = ds
        kq["lua_chon_khac"] = ket_qua
        return kq

    # ---------- nếu lỡ chuyến thì tới lúc mấy giờ (tiện ích của web) ----------
    def them_neu_lo_chuyen(self, kq):
        """Mỗi chặng xe của mọi lộ trình: nếu lỡ chuyến này (xe đã chạy khi ra tới trạm) thì đi chuyến kế của cùng tuyến, các
        chặng sau đi chuyến kế của đúng các tuyến cũ (như _noi_lai). Ghi vào chặng hiển thị:
        cham_them_neu_lo_giay = giờ tới mới − giờ tới theo lịch (None: không còn chuyến nào để đi tiếp trong ngày).
        Chỉ dựa trên lịch kế hoạch; giúp so độ an toàn của tuyến dày chuyến và tuyến thưa chuyến."""
        lich = kq["_lich"]
        dem = self.dv.ts.dem_len_xe
        da_lam = set()
        for pa in kq["phuong_an"].values():
            raw = pa.get("_goc_chang")
            if raw is None or id(pa) in da_lam:
                continue
            da_lam.add(id(pa))
            cuoi = raw[-1]
            toi = int(cuoi["gio_xuong"] if cuoi["loai"] == "xe" else cuoi["gio_ket_thuc"])
            for k, c in enumerate(raw):
                if c["loai"] != "xe" or k >= len(pa["cac_chang"]) or pa["cac_chang"][k]["loai"] != "xe":
                    continue
                r = int(c["tuyen"])
                s_, d_ = int(lich.tuyen_tram[r][c["vi_tri_len"]]), int(lich.tuyen_tram[r][c["vi_tri_xuong"]])
                # chuyến rời trạm lên muộn hơn chuyến đã lỡ: giờ chạy ≥ giờ lên cũ + 1 giây
                t = chuyen_som_nhat(lich, str(lich.tuyen_route_id[r]), s_, d_, int(c["gio_len"]) + 1 - dem, dem)
                noi = self._noi_lai(lich, raw, k, t, dem) if t is not None else None
                pa["cac_chang"][k]["cham_them_neu_lo_giay"] = int(noi[1] - toi) if noi is not None else None
        return kq
