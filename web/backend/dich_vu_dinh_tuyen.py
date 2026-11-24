"""Lớp dịch vụ định tuyến của back-end: nạp dữ liệu nghiên cứu một lần, gọi lõi định tuyến trong src\\, đổi kết quả
sang dạng JSON mà front-end dùng.

Lớp này KHÔNG tìm đường. Mọi kết quả F, A, B đến từ các hàm đã kiểm định của phần nghiên cứu:
- src.dinh_tuyen.phuong_an.tim_phuong_an: hàm ứng dụng (E6: trùng McRAPTOR đầy đủ trên toàn S2, đủ 5 lịch);
- src.dinh_tuyen.diem_toi_diem.TimTuToaDo: truy vấn theo tọa độ, hai trạm ảo nối với trạm thật bằng mạng đi bộ OSM (E9);
- src.dinh_tuyen.dai_dien.dai_dien: hành trình đại diện theo quy tắc hòa của giao thức (như E3, E4).
Định nghĩa F, A, B đọc từ giao_thuc/dinh_nghia_chot.json qua src.danh_gia.e3_fab.doc_dinh_nghia (kiểm mã băm với nhật ký
chốt). Tham số mô hình (đi bộ 1,33 m/s, tối đa 500 m giữa hai chuyến, đệm 120 s) là ThamSo() của giao thức: front-end
không đổi được, để kết quả trên web đúng là kết quả đã kiểm định.
Lịch theo loại ngày: T2, T4 (thứ Ba, Tư, Năm), T6, T7, CN.

Hai chế độ:
- "tram": cả hai đầu là trạm (người dùng chọn trạm trong gợi ý) → tim_phuong_an trên lịch, đúng như S2.
- "toa_do": có đầu là tọa độ → TimTuToaDo (đầu là trạm thì dùng tọa độ của trạm), đúng như mẫu tọa độ E9.
Điểm không có trạm nào trong 500 m đi bộ: không có hành trình theo mô hình; trả kèm trạm gần nhất để người dùng chọn.
"""
from __future__ import annotations

import copy
import functools
import sys
import threading
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse.csgraph import dijkstra

GOC = Path(__file__).resolve().parents[2]
if str(GOC) not in sys.path:
    sys.path.insert(0, str(GOC))

from src.danh_gia.e3_fab import TEP_DINH_NGHIA, doc_dinh_nghia  # noqa: E402
from src.dinh_tuyen.can_duoi import can_duoi_toi_dich  # noqa: E402
from src.dinh_tuyen.dai_dien import dai_dien  # noqa: E402
from src.dinh_tuyen.diem_toi_diem import TimTuToaDo  # noqa: E402
from src.dinh_tuyen.mcraptor import mcraptor  # noqa: E402
from src.dinh_tuyen.mo_hinh import BangKhoangCach, ThamSo, kiem_hanh_trinh, tinh_tieu_chi  # noqa: E402
from src.dinh_tuyen.phuong_an import tim_phuong_an  # noqa: E402
from src.du_lieu.lich_ngay import NAM_LOAI_NGAY, LichChay  # noqa: E402
from src.du_lieu.mang_di_bo import TEP_MANG, MangDiBo, _csr_nho_nhat, toa_do_phang  # noqa: E402
from src.tien_ich import sha256_tep  # noqa: E402

THU_MUC_GTFS = GOC / "data" / "gtfs"
THU_MUC_XU_LY = GOC / "data" / "processed"
NGAY_DU_LIEU = "2026-10-09"
# Ngày đại diện của mỗi loại lịch (A7). Thứ Ba, thứ Năm dùng chung lịch thứ Tư.
NGAY_THEO_LOAI = {"T2": "2026-10-12", "T4": "2026-10-14", "T6": "2026-10-16", "T7": "2026-10-17", "CN": "2026-10-18"}
TEN_LOAI_NGAY = {"T2": "Thứ Hai", "T4": "Thứ Ba, Tư, Năm", "T6": "Thứ Sáu", "T7": "Thứ Bảy", "CN": "Chủ nhật"}
TEN_PHUONG_AN = {"F": "Nhanh nhất", "A": "Ít chuyển tuyến", "B": "Ít đi bộ"}
TIM_TRAM_GAN_NHAT_M = 3000.0
# Đoạn xa trạm (điểm không có trạm trong 500 m đi bộ). Phần này NGOÀI mô hình đã kiểm định, chỉ để gợi ý cho người dùng:
# web tìm lộ trình xe buýt từ (hoặc tới) trạm gần nhất, đoạn từ điểm tới trạm gợi ý đi xe ôm, xe máy, taxi.
# Thời gian đoạn này là ước lượng theo các giả định dưới đây, không lấy từ dữ liệu.
TOC_DO_XE_OM_KMH = 20.0      # tốc độ trung bình xe máy trong đô thị (giả định)
PHUT_DON_XE = 5              # thời gian gọi và chờ xe (giả định)
KHONG_CHAY = 10**7           # giờ gán cho chuyến của tuyến bị tránh (tranh_tuyen): không bao giờ đi được
HE_SO_DUONG_VONG = 1.3       # khi chỉ có khoảng cách đường thẳng (điểm cách trạm trên 3 km): quãng đường ≈ 1,3 × đường thẳng


def doi_gio(giay) -> str:
    """Giây tính từ 0 giờ → 'HH:MM' (quá 24 giờ vẫn ghi 24:10, 25:05… như GTFS)."""
    giay = int(giay)
    return f"{giay // 3600:02d}:{giay % 3600 // 60:02d}"


def doc_gio(chuoi: str) -> int:
    """'HH:MM' hoặc 'HH:MM:SS' → giây từ 0 giờ."""
    phan = [int(x) for x in chuoi.strip().split(":")]
    gio, phut, giay = (phan + [0])[:3]
    if not (0 <= gio < 24 and 0 <= phut < 60 and 0 <= giay < 60):
        raise ValueError(f"Giờ không hợp lệ: {chuoi}. Ghi theo dạng giờ:phút từ 00:00 đến 23:59.")
    return gio * 3600 + phut * 60 + giay


def doc_tuyen_ho_tro(tep=GOC / "data" / "raw" / "tuyen_ho_tro_khuyet_tat.csv"):
    """Tuyến có xe hỗ trợ người khuyết tật (tệp ghi tay, không có trong eBMS/GTFS). Không có tệp: không đánh dấu tuyến nào."""
    if not Path(tep).exists():
        return set(), ""
    bang = pd.read_csv(tep, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    nguon = "; ".join(sorted({f"{n} ({d})" for n, d in zip(bang["nguon"], bang["ngay_ghi_nhan"])}))
    return {s.strip() for s in bang["route_short_name"] if s.strip()}, nguon


class DichVuDinhTuyen:
    """Nạp lịch chạy 5 loại ngày, mạng đi bộ, định nghĩa đã khóa; mọi truy vấn đi qua một khóa (TimTuToaDo sửa lịch tạm)."""

    def __init__(self, ghi=print):
        t0 = time.perf_counter()
        self.ts = ThamSo()
        self.dn, self.nd_dinh_nghia = doc_dinh_nghia()
        self.ma_dinh_nghia = self.nd_dinh_nghia["dinh_nghia"]["ma"]
        self.bam_dinh_nghia = sha256_tep(TEP_DINH_NGHIA)
        ghi("Nạp GTFS (tên trạm, tuyến, giá vé)...")
        tram = pd.read_csv(THU_MUC_GTFS / "stops.txt", dtype=str, keep_default_na=False)
        self.tram_theo_ma = {r.stop_id: {"ten": r.stop_name, "ma_hien_thi": r.stop_code,
                                         "ho_tro_khuyet_tat": r.wheelchair_boarding == "1"} for r in tram.itertuples()}
        tuyen = pd.read_csv(THU_MUC_GTFS / "routes.txt", dtype=str, keep_default_na=False)
        so_ho_tro, self.nguon_tuyen_ho_tro = doc_tuyen_ho_tro()
        self.tuyen_theo_ma = {r.route_id: {"so": r.route_short_name, "ten": r.route_long_name,
                                           "mau": "#" + r.route_color, "mau_chu": "#" + r.route_text_color,
                                           "xe_ho_tro_khuyet_tat": r.route_short_name in so_ho_tro}
                              for r in tuyen.itertuples()}
        chuyen = pd.read_csv(THU_MUC_GTFS / "trips.txt", dtype=str, keep_default_na=False)
        self.huong_theo_chuyen = dict(zip(chuyen["trip_id"], chuyen["trip_headsign"]))
        gia = pd.read_csv(THU_MUC_GTFS / "fare_attributes.txt", dtype={"fare_id": str})
        luat = pd.read_csv(THU_MUC_GTFS / "fare_rules.txt", dtype=str)
        gia_theo_ve = dict(zip(gia["fare_id"], gia["price"].astype(int)))
        self.gia_theo_tuyen = {r: gia_theo_ve[v] for r, v in zip(luat["route_id"], luat["fare_id"])}

        ghi("Nạp lịch chạy 5 loại ngày...")
        self.lich, self.kc, self.chi_so = {}, {}, {}
        for loai in NAM_LOAI_NGAY:
            lich = LichChay.nap(THU_MUC_XU_LY / f"lich_chay_{loai}.npz")
            self.lich[loai] = lich
            self.kc[loai] = BangKhoangCach(lich)
            self.chi_so[loai] = {str(m): i for i, m in enumerate(lich.ma_tram)}
        ghi("Nạp mạng đi bộ OSM (khoảng 10 giây)...")
        self.mang = MangDiBo.nap(TEP_MANG)
        self.mang._chuan_bi()
        self.bo_tim = {loai: TimTuToaDo(self.lich[loai], self.mang) for loai in NAM_LOAI_NGAY}
        self.khoa = threading.Lock()
        self.giay_nap = time.perf_counter() - t0

    # ------------------------------------------------------------------ đổi sang dạng hiển thị
    def _diem(self, lich, p: int, toa_do: dict) -> dict:
        """Một điểm trong hành trình: điểm người dùng chọn (diem_di, diem_den) hoặc trạm thật."""
        if p in toa_do:
            loai, vd, kd = toa_do[p]
            return {"loai": loai, "ten": "Điểm đi" if loai == "diem_di" else "Điểm đến", "vi_do": vd, "kinh_do": kd}
        ma = str(lich.ma_tram[p])
        t = self.tram_theo_ma.get(ma, {"ten": ma, "ma_hien_thi": ma, "ho_tro_khuyet_tat": False})
        return {"loai": "tram", "ma": ma, "ten": t["ten"], "ma_hien_thi": t["ma_hien_thi"],
                "ho_tro_khuyet_tat": t["ho_tro_khuyet_tat"], "vi_do": float(lich.vi_do[p]), "kinh_do": float(lich.kinh_do[p])}

    @functools.lru_cache(maxsize=20000)
    def duong_pho(self, vd1, kd1, vd2, kd2, met: float) -> tuple:
        """Các điểm trung gian ((kinh độ, vĩ độ), ...) của đường đi bộ theo mạng đường phố OSM, chỉ để vẽ.
        Số mét hiển thị lấy từ kết quả thuật toán. Nối điểm vào mạng như MangDiBo (_nguon_cua_diem); đồ thị con chỉ gồm các
        nút trong vòng tròn giới hạn (tra bằng cây KD của mạng) để nhanh."""
        m = self.mang
        try:
            p1, q1 = (float(v) for v in toa_do_phang(vd1, kd1))
            p2, q2 = (float(v) for v in toa_do_phang(vd2, kd2))
            gioi_han = max(200.0, met * 1.2 + 80.0)
            G = m._chuan_bi()
            nguon, met_nguon, _ = m._nguon_cua_diem(p1, q1)
            trong = np.union1d(np.asarray(m._cay_nut.query_ball_point([p1, q1], r=gioi_han), dtype=np.int64), nguon)
            moi = pd.Series(np.arange(len(trong)), index=trong)
            con = G[trong][:, trong].tocoo()
            k = len(trong)
            G2 = _csr_nho_nhat(np.concatenate([con.row, np.full(len(nguon), k)]),
                               np.concatenate([con.col, moi.reindex(nguon).to_numpy()]),
                               np.concatenate([con.data, met_nguon]), k + 1)
            D, P = dijkstra(G2, directed=True, indices=k, limit=gioi_han, return_predecessors=True)
            nguon2, met2, _ = m._nguon_cua_diem(p2, q2)
            vt = moi.reindex(nguon2).to_numpy()
            co = ~np.isnan(vt)
            if not co.any():
                return ()
            vt = vt[co].astype(np.int64)
            tong = D[vt] + met2[co]
            j = int(np.argmin(tong))
            if not np.isfinite(tong[j]):
                return ()
            nut, chuoi = int(vt[j]), []
            while 0 <= nut < k and len(chuoi) < 100000:
                chuoi.append(int(trong[nut]))
                nut = int(P[nut])
            chuoi.reverse()
            return tuple((round(float(m.kinh_do[n]), 6), round(float(m.vi_do[n]), 6)) for n in chuoi)
        except Exception:      # đường vẽ chỉ để minh họa: lỗi thì vẽ thẳng
            return ()

    def _met(self, lich, tu: int, den: int) -> float:
        vt = np.flatnonzero(lich.di_bo_tram[tu] == den)
        return float(lich.di_bo_met[tu][vt[0]])

    def chang_json(self, lich, ch: dict, toa_do: dict) -> dict:
        """Một chặng (dạng của src: chỉ số trạm, tuyến, giây) → dạng hiển thị."""
        if ch["loai"] == "bo":
            a, b = self._diem(lich, ch["tu"], toa_do), self._diem(lich, ch["den"], toa_do)
            met = self._met(lich, ch["tu"], ch["den"])
            return {"loai": "di_bo", "tu": a, "den": b, "met": round(met, 1),
                    "qua": [list(p) for p in self.duong_pho(a["vi_do"], a["kinh_do"], b["vi_do"], b["kinh_do"], met)],
                    "doan_dai": False, "gio_bat_dau": doi_gio(ch["gio_bat_dau"]), "gio_ket_thuc": doi_gio(ch["gio_ket_thuc"]),
                    "giay": int(ch["gio_ket_thuc"] - ch["gio_bat_dau"])}
        r, c, v, w = ch["tuyen"], ch["chuyen"], ch["vi_tri_len"], ch["vi_tri_xuong"]
        route_id, trip_id = str(lich.tuyen_route_id[r]), str(lich.ma_chuyen[r][c])
        t = self.tuyen_theo_ma.get(route_id, {"so": route_id, "ten": "", "mau": "#888888", "mau_chu": "#FFFFFF",
                                              "xe_ho_tro_khuyet_tat": False})
        return {"loai": "xe", "route_id": route_id, "so_tuyen": t["so"], "ten_tuyen": t["ten"], "mau": t["mau"],
                "mau_chu": t["mau_chu"], "trip_id": trip_id, "xe_ho_tro_khuyet_tat": t["xe_ho_tro_khuyet_tat"],
                "huong": self.huong_theo_chuyen.get(trip_id, ""), "gio_len": doi_gio(ch["gio_len"]),
                "gio_xuong": doi_gio(ch["gio_xuong"]), "so_tram_di_qua": int(w - v),
                "cac_tram": [self._diem(lich, int(p), toa_do) for p in lich.tuyen_tram[r][v:w + 1]],
                "gia_ve": int(self.gia_theo_tuyen.get(route_id, 0)),
                "_goc": {"tuyen": int(r), "chuyen": int(c), "vi_tri_len": int(v), "vi_tri_xuong": int(w),
                         "gio_len": int(ch["gio_len"]), "gio_xuong": int(ch["gio_xuong"])}}

    def phuong_an_json(self, lich, kq_x: dict, cac_chang: list, g: int, toa_do: dict) -> dict:
        chang = [self.chang_json(lich, c, toa_do) for c in cac_chang]
        xe = [c for c in chang if c["loai"] == "xe"]
        T, S, W = int(kq_x["T"]), int(kq_x["S"]), float(kq_x["W"])
        return {"phut": round(T / 60, 1), "giay": T, "so_chuyen": S, "di_bo_m": round(W, 1), "gio_di": doi_gio(g),
                "gio_den": doi_gio(g + T), "cac_tuyen": [c["so_tuyen"] for c in xe],
                "gia_ve": int(sum(c["gia_ve"] for c in xe)), "cac_chang": chang}

    # ------------------------------------------------------------------ tìm đường
    def _dai_dien(self, lich, kc, a, b, g, kq) -> tuple[dict, dict]:
        """Hành trình đại diện của F, A, B theo quy tắc hòa (dai_dien); vượt ngân sách thì giữ hành trình McRAPTOR."""
        cd = can_duoi_toi_dich(lich, b, self.ts)
        chang, nguon, nho = {}, {}, {}
        for x in "FAB":
            gt = (int(kq[x]["T"]), int(kq[x]["S"]), int(round(kq[x]["W"])))
            if gt not in nho:
                dd = dai_dien(lich, kc, a, b, g, gt[0], gt[1], gt[2], self.ts, cd)
                nho[gt] = (dd, "quy_tac_hoa") if dd is not None else (kq[x]["cac_chang"], "mcraptor_vuot_ngan_sach")
            chang[x], nguon[x] = nho[gt]
        return chang, nguon

    def tram_gan_nhat(self, vd: float, kd: float, loai: str, so: int = 3) -> list[dict]:
        """Trạm gần nhất theo đường phố (tối đa 3 km; xa hơn thì theo đường thẳng), cho điểm không có trạm trong 500 m."""
        lich = self.lich[loai]
        tram, met = self.mang.tu_diem(vd, kd, TIM_TRAM_GAN_NHAT_M)
        theo_pho = len(tram) > 0
        if theo_pho:
            vi_tri = self.bo_tim[loai]._lich_cua_mang[tram]
            giu = ~np.isnan(vi_tri)
            ds = list(zip(vi_tri[giu].astype(int)[:so], np.asarray(met)[giu][:so]))
        else:
            x, y = toa_do_phang(lich.vi_do, lich.kinh_do)
            px, py = (float(v) for v in toa_do_phang(vd, kd))
            d = np.hypot(x - px, y - py)
            ds = [(int(i), float(d[i])) for i in np.argsort(d)[:so]]
        ra = []
        for p, m in ds:
            ma = str(lich.ma_tram[p])
            t = self.tram_theo_ma.get(ma, {"ten": ma, "ma_hien_thi": ma})
            ra.append({"ma": ma, "ten_tram": t["ten"], "ma_hien_thi": t["ma_hien_thi"], "vi_do": float(lich.vi_do[p]),
                       "kinh_do": float(lich.kinh_do[p]), "met": int(round(m)), "theo_duong_pho": theo_pho,
                       "phut_di_bo": int(np.ceil(m / self.ts.toc_do_di_bo / 60))})
        return ra

    def tim(self, vi_do_di, kinh_do_di, vi_do_den, kinh_do_den, gio="07:00", loai_ngay="T4",
            ma_tram_di=None, ma_tram_den=None, day_du=False, xa_tram=True, gio_giay=None, tranh_tuyen=None) -> dict:
        """API /api/tim. Trả về cùng dạng front-end dùng (phuong_an, nhom_trung, mo_rong, thuat_toan...).
        Có đầu không có trạm trong 500 m: trang_thai_mo_hinh = "khong_co_tram_gan" (đúng như mô hình); nếu xa_tram thì
        tìm thêm lộ trình qua trạm gần nhất (_tim_xa_tram). gio_giay: giờ tính bằng giây (dùng nội bộ, có thể quá 24 giờ).
        tranh_tuyen: danh sách route_id không được đi (lộ trình dự phòng tránh tuyến thưa chuyến; chỉ là tiện ích của web,
        F, A, B của truy vấn thường không bị ảnh hưởng)."""
        if loai_ngay not in self.lich:
            raise ValueError(f"Loại ngày phải là một trong {', '.join(NAM_LOAI_NGAY)}.")
        bat_dau = time.perf_counter()
        g = doc_gio(gio) if gio_giay is None else int(gio_giay)
        lich = self.lich[loai_ngay]
        for ma, ten in ((ma_tram_di, "điểm đi"), (ma_tram_den, "điểm đến")):
            if ma is not None and str(ma) not in self.chi_so[loai_ngay]:
                raise ValueError(f"Không có trạm mã {ma} ({ten}). Chọn trạm trong danh sách gợi ý.")
        if ma_tram_di is not None:
            p = self.chi_so[loai_ngay][str(ma_tram_di)]
            vi_do_di, kinh_do_di = float(lich.vi_do[p]), float(lich.kinh_do[p])
        if ma_tram_den is not None:
            p = self.chi_so[loai_ngay][str(ma_tram_den)]
            vi_do_den, kinh_do_den = float(lich.vi_do[p]), float(lich.kinh_do[p])
        toa_di, toa_den = (float(vi_do_di), float(kinh_do_di)), (float(vi_do_den), float(kinh_do_den))
        x1, y1 = toa_do_phang(*toa_di)
        x2, y2 = toa_do_phang(*toa_den)
        tra_ve = {"dau_vao": {"vi_do_di": toa_di[0], "kinh_do_di": toa_di[1], "vi_do_den": toa_den[0], "kinh_do_den": toa_den[1],
                              "gio": gio, "loai_ngay": loai_ngay, "ten_loai_ngay": TEN_LOAI_NGAY[loai_ngay],
                              "ngay_lich": NGAY_THEO_LOAI[loai_ngay], "ma_tram_di": ma_tram_di, "ma_tram_den": ma_tram_den,
                              "ban_kinh": int(self.ts.ban_kinh_di_bo), "noi_ti_le": self.dn.noi},
                  "met_duong_thang": round(float(np.hypot(x1 - x2, y1 - y2)), 1),
                  "dinh_nghia": {"ma": self.ma_dinh_nghia, "sha256": self.bam_dinh_nghia, "ngay_du_lieu": NGAY_DU_LIEU}}
        with self.khoa:
            if ma_tram_di is not None and ma_tram_den is not None:
                a, b = self.chi_so[loai_ngay][str(ma_tram_di)], self.chi_so[loai_ngay][str(ma_tram_den)]
                if a == b:
                    raise ValueError("Điểm đến trùng điểm đi. Chọn một điểm đến khác.")
                tra_ve.update({"che_do": "tram", "so_tram_gan_diem_di": 1, "so_tram_gan_diem_den": 1,
                               "met_di_bo_hai_diem": None})
                self._tim_trong_lich(tra_ve, lich, self.kc[loai_ngay], a, b, g, {}, day_du, tranh_tuyen)
            else:
                bo_tim = self.bo_tim[loai_ngay]
                try:
                    n_di, n_den, thang = bo_tim.dat_hai_diem(*toa_di, *toa_den, self.ts)
                    tra_ve.update({"che_do": "toa_do", "so_tram_gan_diem_di": n_di, "so_tram_gan_diem_den": n_den,
                                   "met_di_bo_hai_diem": round(thang, 1) if np.isfinite(thang) else None})
                    if thang > self.ts.ban_kinh_di_bo and (n_di == 0 or n_den == 0):
                        tra_ve["trang_thai"] = "khong_co_tram_gan"
                        tra_ve["mo_rong"] = {
                            "ket_qua": "ngoai_ban_kinh", "ban_kinh": int(self.ts.ban_kinh_di_bo),
                            "diem_di": self.tram_gan_nhat(*toa_di, loai_ngay) if n_di == 0 else None,
                            "diem_den": self.tram_gan_nhat(*toa_den, loai_ngay) if n_den == 0 else None}
                    else:
                        toa = {bo_tim.diem_di: ("diem_di", *toa_di), bo_tim.diem_den: ("diem_den", *toa_den)}
                        self._tim_trong_lich(tra_ve, bo_tim.lich, bo_tim.kc, bo_tim.diem_di, bo_tim.diem_den, g, toa, day_du,
                                             tranh_tuyen)
                finally:
                    bo_tim._tra_lai(self.ts)
        if tra_ve.get("trang_thai") == "khong_co_tram_gan" and xa_tram:
            tra_ve = self._tim_xa_tram(tra_ve, g, loai_ngay, toa_di, toa_den, ma_tram_di, ma_tram_den, day_du, tranh_tuyen)
        if tranh_tuyen:
            tra_ve["dau_vao"]["tranh_tuyen"] = sorted({str(x) for x in tranh_tuyen})
        tra_ve["ms_xu_ly"] = round((time.perf_counter() - bat_dau) * 1000, 1)
        return tra_ve

    # ------------------------------------------------------------------ đoạn xa trạm (ngoài mô hình, chỉ gợi ý)
    @staticmethod
    def uoc_luong_xe_om(tram: dict) -> dict:
        """Đoạn từ điểm tới trạm bằng xe ôm, xe máy: quãng đường và thời gian ước lượng (xem các giả định ở đầu tệp)."""
        met = tram["met"] if tram["theo_duong_pho"] else tram["met"] * HE_SO_DUONG_VONG
        phut = int(np.ceil(met / (TOC_DO_XE_OM_KMH * 1000 / 60))) + PHUT_DON_XE
        return {"met": int(round(met)), "theo_duong_pho": bool(tram["theo_duong_pho"]), "giay": phut * 60, "phut": phut,
                "phut_di_bo": int(tram["phut_di_bo"] if tram["theo_duong_pho"] else np.ceil(met / 1.33 / 60))}

    def _tim_xa_tram(self, tra_ve, g, loai_ngay, toa_di, toa_den, ma_tram_di, ma_tram_den, day_du, tranh_tuyen=None) -> dict:
        """Điểm không có trạm trong 500 m: thay điểm đó bằng một trong 3 trạm gần nhất (gần trước), tìm F, A, B bằng đúng thuật
        toán đã kiểm định cho phần xe buýt; nếu điểm đi xa trạm thì giờ lên ở trạm = giờ đi + thời gian xe ôm ước lượng.
        Trả về kết quả có lộ trình (mo_rong.ket_qua = "doan_xa_tram"), hoặc tra_ve cũ nếu không trạm nào có lộ trình."""
        mr = tra_ve["mo_rong"]
        cap = [(a, b) for a in (mr["diem_di"] or [None]) for b in (mr["diem_den"] or [None])]
        cap.sort(key=lambda p: sum(t["met"] for t in p if t))
        for a, b in cap:
            xo_di = self.uoc_luong_xe_om(a) if a else None
            xo_den = self.uoc_luong_xe_om(b) if b else None
            try:
                kq = self.tim(a["vi_do"] if a else toa_di[0], a["kinh_do"] if a else toa_di[1],
                              b["vi_do"] if b else toa_den[0], b["kinh_do"] if b else toa_den[1],
                              loai_ngay=loai_ngay, ma_tram_di=a["ma"] if a else ma_tram_di,
                              ma_tram_den=b["ma"] if b else ma_tram_den, day_du=day_du, xa_tram=False, tranh_tuyen=tranh_tuyen,
                              gio_giay=g + (xo_di["giay"] if xo_di else 0))
            except ValueError:          # trạm gần nhất của hai đầu trùng nhau
                continue
            if kq.get("trang_thai") != "co_hanh_trinh":
                continue
            kq.update({"dau_vao": tra_ve["dau_vao"], "met_duong_thang": tra_ve["met_duong_thang"],
                       "trang_thai_mo_hinh": "khong_co_tram_gan", "che_do": "xa_tram",
                       "so_tram_gan_diem_di": tra_ve["so_tram_gan_diem_di"],
                       "so_tram_gan_diem_den": tra_ve["so_tram_gan_diem_den"],
                       "met_di_bo_hai_diem": tra_ve["met_di_bo_hai_diem"]})
            kq["mo_rong"] = {**mr, "ket_qua": "doan_xa_tram",
                             "xe_om_di": {**xo_di, "tram": a} if a else None,
                             "xe_om_den": {**xo_den, "tram": b} if b else None,
                             "gia_dinh": {"toc_do_kmh": TOC_DO_XE_OM_KMH, "phut_don_xe": PHUT_DON_XE,
                                          "he_so_duong_vong": HE_SO_DUONG_VONG}}
            return kq
        return tra_ve

    def gan_doan_xa_tram(self, kq: dict) -> dict:
        """Sau khi bổ sung thông tin tuyến: thêm chặng "xe_om" ở đầu và/hoặc cuối mọi lộ trình, tính lại giờ đi, giờ đến, tổng
        thời gian (T của phần xe buýt không đổi; giay, phut của lộ trình = cả hành trình kể cả đoạn xe ôm ước lượng)."""
        mr = kq.get("mo_rong") or {}
        if mr.get("ket_qua") != "doan_xa_tram" or kq.get("trang_thai") != "co_hanh_trinh":
            return kq
        dv = kq["dau_vao"]
        g0 = doc_gio(dv["gio"])
        diem_di = {"loai": "diem_di", "ten": "Điểm đi", "vi_do": dv["vi_do_di"], "kinh_do": dv["kinh_do_di"]}
        diem_den = {"loai": "diem_den", "ten": "Điểm đến", "vi_do": dv["vi_do_den"], "kinh_do": dv["kinh_do_den"]}

        def tram(t):
            return {"loai": "tram", "ma": t["ma"], "ten": t["ten_tram"], "ma_hien_thi": t["ma_hien_thi"],
                    "vi_do": t["vi_do"], "kinh_do": t["kinh_do"]}

        def chang(x, tu, den, bat_dau):
            return {"loai": "xe_om", "tu": tu, "den": den, "met": x["met"], "theo_duong_pho": x["theo_duong_pho"],
                    "giay": x["giay"], "phut_di_bo": x["phut_di_bo"], "gio_bat_dau": doi_gio(bat_dau),
                    "gio_ket_thuc": doi_gio(bat_dau + x["giay"])}

        da_lam = set()
        for pa in kq["phuong_an"].values():
            if id(pa) in da_lam:
                continue
            da_lam.add(id(pa))
            xe_buyt = pa["giay"]
            g_buyt = g0 + (mr["xe_om_di"]["giay"] if mr["xe_om_di"] else 0)     # giờ phần xe buýt bắt đầu (đã dùng khi tìm)
            ds = pa["cac_chang"]        # bỏ chặng đi bộ 0 m nối điểm (đã thay bằng trạm) với trạm
            if mr["xe_om_di"] and ds and ds[0]["loai"] == "di_bo" and ds[0]["met"] < 1:
                ds.pop(0)
            if mr["xe_om_den"] and ds and ds[-1]["loai"] == "di_bo" and ds[-1]["met"] < 1:
                ds.pop()
            if mr["xe_om_di"]:
                pa["cac_chang"].insert(0,chang(mr["xe_om_di"], diem_di, tram(mr["xe_om_di"]["tram"]), g0))
            if mr["xe_om_den"]:
                pa["cac_chang"].append(chang(mr["xe_om_den"], tram(mr["xe_om_den"]["tram"]), diem_den, g_buyt + xe_buyt))
            tong = g_buyt + xe_buyt + (mr["xe_om_den"]["giay"] if mr["xe_om_den"] else 0) - g0
            pa.update({"giay_xe_buyt": xe_buyt, "giay": tong, "phut": round(tong / 60, 1), "gio_di": doi_gio(g0),
                       "gio_den": doi_gio(g0 + tong),
                       "km_xe_om": round(sum(x["met"] for x in (mr["xe_om_di"], mr["xe_om_den"]) if x) / 1000, 1)})
        return kq

    @staticmethod
    def lich_tranh_tuyen(lich, tranh_tuyen):
        """Bản sao nông của lịch, mọi chuyến của các route_id trong tranh_tuyen gán giờ KHONG_CHAY (không lên được).
        Mảng của các tuyến khác dùng chung với lịch gốc; chỉ số trạm, tuyến, chuyến giữ nguyên."""
        L = copy.copy(lich)
        L.gio_den, L.gio_di = list(lich.gio_den), list(lich.gio_di)
        for r in np.nonzero(np.isin(np.asarray(lich.tuyen_route_id).astype(str), sorted(tranh_tuyen)))[0]:
            L.gio_den[r] = np.full_like(lich.gio_den[r], KHONG_CHAY)
            L.gio_di[r] = np.full_like(lich.gio_di[r], KHONG_CHAY)
        return L

    def _tim_trong_lich(self, tra_ve, lich, kc, a, b, g, toa_do, day_du, tranh_tuyen=None):
        """Gọi hàm ứng dụng của src rồi đổi kết quả sang dạng hiển thị (lịch có thể đang mang hai trạm ảo)."""
        lich_goc = lich
        if tranh_tuyen:
            lich = self.lich_tranh_tuyen(lich, {str(x) for x in tranh_tuyen})
        kq = tim_phuong_an(lich, a, b, g, self.ts, self.dn, kc=kc)
        if kq is None:
            tra_ve["trang_thai"] = "khong_co_hanh_trinh"
            return
        chang, nguon = self._dai_dien(lich, kc, a, b, g, kq)
        tu_kiem = True
        for x in "FAB":     # tự kiểm: hành trình hiển thị có đúng (T, số chuyến, W) và hợp lệ theo mô hình
            t2, s2, w2 = tinh_tieu_chi(lich, chang[x], g)
            tu_kiem &= (t2, s2, int(round(w2))) == (int(kq[x]["T"]), int(kq[x]["S"]), int(round(kq[x]["W"])))
            tu_kiem &= not kiem_hanh_trinh(lich, chang[x], a, g, b, g + int(kq[x]["T"]), self.ts)
        # Gộp phương án trùng nhau: cùng (T, số chuyến, W) và cùng dãy chặng
        dau_van = {x: (int(kq[x]["T"]), int(kq[x]["S"]), int(round(kq[x]["W"])), repr(chang[x])) for x in "FAB"}
        nhom = []
        for x in "FAB":
            for n in nhom:
                if dau_van[n[0]] == dau_van[x]:
                    n.append(x)
                    break
            else:
                nhom.append([x])
        phuong_an = {}
        for n in nhom:
            pa = self.phuong_an_json(lich, kq[n[0]], chang[n[0]], g, toa_do)
            pa["_goc_chang"] = chang[n[0]]
            for x in n:
                phuong_an[x] = pa
        t_sao = int(kq["F"]["T"])
        tra_ve.update({
            "trang_thai": "co_hanh_trinh", "phuong_an": phuong_an, "nhom_trung": nhom, "ten_phuong_an": TEN_PHUONG_AN,
            "thuat_toan": {"T_sao_giay": t_sao,
                           "gio_muon_nhat": doi_gio(g + t_sao + max(self.dn.noi * t_sao, self.dn.san_giay)),
                           "ms_thuat_toan": round(kq["so_lieu"]["giay_tong"] * 1000, 1),
                           "ms_raptor": round(kq["so_lieu"]["giay_raptor"] * 1000, 1),
                           "so_nhan": int(kq["so_lieu"]["so_nhan"]), "so_lan_tim": int(kq["so_lieu"]["so_lan_tim"]),
                           "nguon_hanh_trinh": nguon, "tu_kiem_dat": bool(tu_kiem)},
            "_lich": lich_goc, "_toa_do": toa_do, "_gio": g})
        if day_du:      # tập Pareto đầy đủ (McRAPTOR không giới hạn), chỉ khi front-end hỏi
            tap = mcraptor(lich, a, b, g, self.ts, kc=kc).pareto()
            tra_ve["thuat_toan"]["tap_pareto"] = sorted(
                ({"phut": round(t / 60, 1), "so_chuyen": int(s), "di_bo_m": round(float(w), 1)} for t, s, w, _ in tap),
                key=lambda d: (d["phut"], d["so_chuyen"], d["di_bo_m"]))
