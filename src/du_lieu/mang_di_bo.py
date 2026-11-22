"""A6. Mạng đường đi bộ dựng từ OpenStreetMap: quãng đi bộ giữa các trạm theo đường phố.

Logic chuyển từ bản cũ (F:\\Luan van new\\src\\timduong\\mang_di_bo.py và notebook 4b.mang_di_bo.ipynb),
bỏ đường dẫn cứng; phần thư viện (lớp MangDiBo) giữ nguyên cách tính.

Nguồn: data/raw/osm/vietnam-latest.osm.pbf (Geofabrik, © OpenStreetMap contributors, ODbL), đọc bằng pyosmium.
1. Chọn đường người đi bộ dùng được theo quy tắc mạng "walk" của OSMnx (Boeing 2017). Đồ thị vô hướng.
   Độ dài cạnh (m) tính trên phép chiếu phẳng toa_do_phang.
2. Bỏ thành phần liên thông dưới SO_NUT_TOI_THIEU nút.
3. Gắn trạm vào điểm gần nhất trên một cạnh (chia đôi cạnh tại chân), nối trạm với chân bằng cạnh dài bằng độ lệch.
4. Băng qua đường (giả định của mô hình): mỗi trạm nối thẳng với mọi nút trong BANG_QUA_DUONG_M mét. C = 0 tắt quy tắc.

Đầu ra: data/interim/osm_*.parquet (bảng đường đọc từ pbf), data/processed/mang_di_bo.npz,
data/processed/di_bo_giua_tram_duong_pho.parquet, outputs/bang/A6_*.{csv,md}.
Chạy: python -m src.du_lieu.mang_di_bo
"""
from __future__ import annotations

import heapq
import json
import os
import shutil
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

M_MOI_DO = 111320.0
VI_DO_GOC = 10.8
LOAI_BO = {"abandoned", "bus_guideway", "construction", "cycleway", "motorway", "motorway_link", "motorroad",
           "planned", "platform", "proposed", "raceway", "escape", "busway", "emergency_bay", "razed", "elevator"}
FOOT_CHO_PHEP = {"yes", "designated", "permissive", "official"}
SO_NUT_TOI_THIEU = 200
BANG_QUA_DUONG_M = 50.0
LAM_TRON = 6              # làm tròn mét tới 6 chữ số thập phân để bỏ sai số dấu phẩy động
BUOC_DIEM_PHU = 20.0      # mét: khoảng cách giữa các điểm phụ dùng để tìm cạnh gần nhất


def toa_do_phang(vi_do, kinh_do):
    """(vĩ độ, kinh độ) -> (x, y) mét theo phép chiếu phẳng quanh vĩ độ 10,8."""
    return (np.asarray(kinh_do, dtype=np.float64) * M_MOI_DO * np.cos(np.radians(VI_DO_GOC)),
            np.asarray(vi_do, dtype=np.float64) * M_MOI_DO)


def duong_cho_di_bo(the: dict) -> bool:
    """Thẻ của một way -> True nếu người đi bộ dùng được (quy tắc mạng 'walk' của OSMnx)."""
    loai = the.get("highway")
    if loai is None or loai in LOAI_BO or loai.startswith("motorway"):
        return False
    if the.get("area") == "yes" or the.get("foot") == "no" or the.get("service") == "private":
        return False
    if the.get("access") in ("private", "no") and the.get("foot") not in FOOT_CHO_PHEP:
        return False
    return True


def doc_duong_tu_pbf(tep_pbf, cac_khung):
    """Đọc các đường đi bộ có ít nhất một nút trong một trong các khung (vĩ độ min, kinh độ min, vĩ độ max, kinh độ max).

    Trả về (bảng nút: osm_id, vi_do, kinh_do; bảng cạnh: tu, toi; số way đã lấy). Chạy vài phút."""
    import osmium

    def trong_khung(vd, kd):
        return any(k[0] <= vd <= k[2] and k[1] <= kd <= k[3] for k in cac_khung)

    nguon, tep_tam, du_lieu = os.fspath(tep_pbf), None, None
    if not nguon.isascii():
        # libosmium trên Windows không mở được đường dẫn có dấu: chép sang thư mục tạm hoặc đọc vào bộ nhớ
        thu_muc_tam = tempfile.gettempdir()
        if thu_muc_tam.isascii():
            tep_tam = os.path.join(thu_muc_tam, f"timduong_osm_{os.getpid()}.osm.pbf")
            shutil.copyfile(nguon, tep_tam)
            nguon = tep_tam
        else:
            with open(nguon, "rb") as f:
                du_lieu = f.read()
            nguon = osmium.io.FileBuffer(du_lieu, "pbf")
    nut, dau, cuoi, so_way = {}, [], [], 0
    try:
        for way in osmium.FileProcessor(nguon, osmium.osm.NODE | osmium.osm.WAY).with_locations():
            if not way.is_way() or "highway" not in way.tags:
                continue
            if not duong_cho_di_bo({t.k: t.v for t in way.tags}):
                continue
            diem = [(n.ref, n.location.lat, n.location.lon) for n in way.nodes if n.location.valid()]
            if len(diem) < 2 or not any(trong_khung(vd, kd) for _, vd, kd in diem):
                continue
            so_way += 1
            for ma, vd, kd in diem:
                nut[ma] = (vd, kd)
            for (a, _, _), (b, _, _) in zip(diem[:-1], diem[1:]):
                if a != b:
                    dau.append(a)
                    cuoi.append(b)
    finally:
        del du_lieu
        if tep_tam is not None:
            try:
                os.remove(tep_tam)
            except OSError:
                pass
    bang_nut = pd.DataFrame([(k, v[0], v[1]) for k, v in nut.items()], columns=["osm_id", "vi_do", "kinh_do"])
    return bang_nut, pd.DataFrame({"tu": dau, "toi": cuoi}), so_way


@dataclass
class MangDiBo:
    """Mạng đi bộ đã gắn trạm: nút, cạnh (vô hướng, mét), nút của từng trạm."""
    vi_do: np.ndarray
    kinh_do: np.ndarray
    canh_u: np.ndarray
    canh_v: np.ndarray
    canh_met: np.ndarray
    canh_bang_qua: np.ndarray  # True nếu là cạnh băng qua đường thêm vào (không có trong OSM)
    ma_tram: np.ndarray
    nut_tram: np.ndarray       # nút của từng trạm (-1 nếu không gắn được)
    lech_tram: np.ndarray      # mét từ trạm tới điểm gắn trên đường
    bang_qua_m: np.ndarray     # mức băng qua đường đã dùng khi dựng

    @classmethod
    def dung(cls, bang_nut, bang_canh, bang_tram, bang_qua_m=BANG_QUA_DUONG_M, gioi_han_gan_m=300.0):
        """Dựng mạng. bang_tram: stop_id, stop_lat, stop_lon. Trạm cách mạng quá gioi_han_gan_m thì không gắn."""
        chi_so = pd.Series(np.arange(len(bang_nut)), index=bang_nut["osm_id"].to_numpy())
        u = chi_so.reindex(bang_canh["tu"].to_numpy()).to_numpy()
        v = chi_so.reindex(bang_canh["toi"].to_numpy()).to_numpy()
        vd, kd = bang_nut["vi_do"].to_numpy(), bang_nut["kinh_do"].to_numpy()
        u, v = np.minimum(u, v), np.maximum(u, v)
        x, y = toa_do_phang(vd, kd)
        canh = pd.DataFrame({"u": u, "v": v, "met": np.hypot(x[u] - x[v], y[u] - y[v])})
        canh = canh.groupby(["u", "v"], as_index=False)["met"].min()

        n = len(vd)
        so_tp, nhan = connected_components(coo_matrix((np.ones(len(canh)), (canh["u"], canh["v"])), shape=(n, n)),
                                           directed=False)
        giu = (np.bincount(nhan, minlength=so_tp)[nhan] >= SO_NUT_TOI_THIEU)[canh["u"].to_numpy()]
        canh = canh[giu].reset_index(drop=True)
        dung_nut = np.unique(np.concatenate([canh["u"], canh["v"]]))
        moi = np.full(n, -1, dtype=np.int64)
        moi[dung_nut] = np.arange(len(dung_nut))
        vd, kd = vd[dung_nut], kd[dung_nut]
        cu, cv, cm = moi[canh["u"].to_numpy()], moi[canh["v"].to_numpy()], canh["met"].to_numpy()
        nx, ny = toa_do_phang(vd, kd)

        ma_tram = np.asarray(bang_tram["stop_id"].astype(str).to_numpy(), dtype=str)
        tx, ty = toa_do_phang(bang_tram["stop_lat"].to_numpy(), bang_tram["stop_lon"].to_numpy())
        canh_gan, t_gan, lech = _canh_gan_nhat(nx, ny, cu, cv, cm, tx, ty)
        gan_duoc = lech <= gioi_han_gan_m
        so_nut_goc, so_gan = len(vd), int(gan_duoc.sum())
        nut_chan = np.full(len(ma_tram), -1, dtype=np.int64)
        nut_chan[gan_duoc] = so_nut_goc + np.arange(so_gan)
        nut_tram = np.full(len(ma_tram), -1, dtype=np.int64)
        nut_tram[gan_duoc] = so_nut_goc + so_gan + np.arange(so_gan)
        px = nx[cu[canh_gan]] + t_gan * (nx[cv[canh_gan]] - nx[cu[canh_gan]])
        py = ny[cu[canh_gan]] + t_gan * (ny[cv[canh_gan]] - ny[cu[canh_gan]])

        bi_chia = pd.DataFrame({"canh": canh_gan[gan_duoc], "t": t_gan[gan_duoc], "nut": nut_chan[gan_duoc]})
        cac_u, cac_v, cac_m = [], [], []
        bo = np.zeros(len(cu), dtype=bool)
        for e, nhom in bi_chia.groupby("canh"):
            nhom = nhom.sort_values("t")
            day_nut = np.concatenate([[cu[e]], nhom["nut"].to_numpy(), [cv[e]]])
            day_t = np.concatenate([[0.0], nhom["t"].to_numpy(), [1.0]])
            cac_u.append(day_nut[:-1])
            cac_v.append(day_nut[1:])
            cac_m.append(np.diff(day_t) * cm[e])
            bo[e] = True
        cac_u.append(nut_chan[gan_duoc])
        cac_v.append(nut_tram[gan_duoc])
        cac_m.append(lech[gan_duoc])
        all_x = np.concatenate([nx, px[gan_duoc], tx[gan_duoc]])
        all_y = np.concatenate([ny, py[gan_duoc], ty[gan_duoc]])

        bq_u, bq_v, bq_m = [np.zeros(0, np.int64)], [np.zeros(0, np.int64)], [np.zeros(0)]
        if bang_qua_m > 0:
            cay = cKDTree(np.column_stack([all_x, all_y]))
            nguon = nut_tram[gan_duoc]
            for s, ke in zip(nguon, cay.query_ball_point(np.column_stack([all_x[nguon], all_y[nguon]]), r=bang_qua_m)):
                ke = np.asarray([k for k in ke if k != s], dtype=np.int64)
                if len(ke):
                    bq_u.append(np.full(len(ke), s))
                    bq_v.append(ke)
                    bq_m.append(np.hypot(all_x[ke] - all_x[s], all_y[ke] - all_y[s]))
        bq_u, bq_v, bq_m = np.concatenate(bq_u), np.concatenate(bq_v), np.concatenate(bq_m)

        canh_u = np.concatenate([cu[~bo]] + cac_u + [bq_u])
        canh_v = np.concatenate([cv[~bo]] + cac_v + [bq_v])
        canh_met = np.concatenate([cm[~bo]] + cac_m + [bq_m])
        la_bq = np.concatenate([np.zeros(len(canh_u) - len(bq_u), dtype=bool), np.ones(len(bq_u), dtype=bool)])
        them_vd = all_y[so_nut_goc:] / M_MOI_DO
        them_kd = all_x[so_nut_goc:] / (M_MOI_DO * np.cos(np.radians(VI_DO_GOC)))
        return cls(vi_do=np.concatenate([vd, them_vd]), kinh_do=np.concatenate([kd, them_kd]),
                   canh_u=canh_u, canh_v=canh_v, canh_met=canh_met, canh_bang_qua=la_bq,
                   ma_tram=ma_tram, nut_tram=nut_tram, lech_tram=np.where(gan_duoc, lech, np.nan),
                   bang_qua_m=np.array(float(bang_qua_m)))

    def luu(self, tep):
        """Lưu mạng thành tệp npz nén."""
        np.savez_compressed(tep, **{k: getattr(self, k) for k in self.__dataclass_fields__})

    @classmethod
    def nap(cls, tep):
        """Nạp mạng từ tệp npz."""
        d = np.load(tep, allow_pickle=False)
        return cls(**{k: d[k] for k in cls.__dataclass_fields__})

    @property
    def so_nut(self):
        """Số nút của mạng."""
        return len(self.vi_do)

    def _chuan_bi(self):
        """Đồ thị thưa, tọa độ phẳng và cây tìm cạnh gần nhất (dựng một lần khi cần)."""
        if not hasattr(self, "_G"):
            w = self.canh_met
            self._G = _csr_nho_nhat(np.concatenate([self.canh_u, self.canh_v]),
                                    np.concatenate([self.canh_v, self.canh_u]), np.concatenate([w, w]), self.so_nut)
            self._x, self._y = toa_do_phang(self.vi_do, self.kinh_do)
            duong = ~self.canh_bang_qua
            self._cu, self._cv, self._cm = self.canh_u[duong], self.canh_v[duong], self.canh_met[duong]
            self._cay_canh = _cay_diem_phu(self._x, self._y, self._cu, self._cv, self._cm)
            self._cay_nut = cKDTree(np.column_stack([self._x, self._y]))
            self._tram_cua_nut = pd.Series(np.arange(len(self.nut_tram)), index=self.nut_tram)
        return self._G

    def bang_giua_tram(self, cap_tram_1, cap_tram_2, gioi_han_m=800.0, o_luoi_m=4000.0):
        """Quãng đi bộ theo đường phố cho các cặp trạm (mét; inf nếu không tới được trong gioi_han_m).

        Chia vùng thành ô o_luoi_m; mỗi ô chỉ dùng phần mạng trong ô nới thêm gioi_han_m về mọi phía
        (không làm sai kết quả vì đường dài ≤ gioi_han_m không ra khỏi vùng nới)."""
        G = self._chuan_bi()
        vi_tri = pd.Series(np.arange(len(self.ma_tram)), index=self.ma_tram)
        a = vi_tri.reindex(np.asarray(cap_tram_1, dtype=str)).to_numpy()
        b = vi_tri.reindex(np.asarray(cap_tram_2, dtype=str)).to_numpy()
        ket_qua = np.full(len(a), np.inf)
        nx, ny = self._x, self._y
        nut_a = self.nut_tram[a]
        bang = pd.DataFrame({"i": a, "ox": np.floor(nx[np.maximum(nut_a, 0)] / o_luoi_m).astype(np.int64),
                             "oy": np.floor(ny[np.maximum(nut_a, 0)] / o_luoi_m).astype(np.int64)})[nut_a >= 0]
        for (ox, oy), nhom in bang.groupby(["ox", "oy"]):
            nguon = np.unique(nhom["i"].to_numpy())
            trong = np.nonzero((nx >= ox * o_luoi_m - gioi_han_m) & (nx <= (ox + 1) * o_luoi_m + gioi_han_m)
                               & (ny >= oy * o_luoi_m - gioi_han_m) & (ny <= (oy + 1) * o_luoi_m + gioi_han_m))[0]
            moi = np.full(self.so_nut, -1, dtype=np.int64)
            moi[trong] = np.arange(len(trong))
            D = dijkstra(G[trong][:, trong], directed=False, indices=moi[self.nut_tram[nguon]], limit=gioi_han_m)
            for k, i in enumerate(nguon):
                dong = np.nonzero(a == i)[0]
                nb = self.nut_tram[b[dong]]
                cot = np.where(nb >= 0, moi[np.maximum(nb, 0)], -1)
                co = cot >= 0
                ket_qua[dong[co]] = D[k, cot[co]]
        ket_qua[ket_qua > gioi_han_m] = np.inf
        return np.round(ket_qua, LAM_TRON)

    def _nguon_cua_diem(self, px, py):
        """Các nút một điểm đi ra được, kèm số mét: hai đầu cạnh gần nhất và mọi nút trong mức băng qua đường."""
        e, t, lech = _canh_gan_nhat_mot(self._x, self._y, self._cu, self._cv, self._cm, self._cay_canh, px, py)
        L = float(self._cm[e])
        nut = [int(self._cu[e]), int(self._cv[e])]
        met = [lech + t * L, lech + (1 - t) * L]
        bq = float(self.bang_qua_m)
        if bq > 0:
            for k in self._cay_nut.query_ball_point([px, py], r=bq):
                nut.append(int(k))
                met.append(float(np.hypot(self._x[k] - px, self._y[k] - py)))
        return np.asarray(nut, dtype=np.int64), np.asarray(met), (e, t, lech)

    def _tu_diem_cuc_bo(self, px, py, gioi_han_m, truoc=False):
        """Dijkstra từ một điểm trên phần mạng trong vòng gioi_han_m quanh điểm."""
        G = self._chuan_bi()
        nguon, met_nguon, gan = self._nguon_cua_diem(px, py)
        trong = np.nonzero((np.abs(self._x - px) <= gioi_han_m) & (np.abs(self._y - py) <= gioi_han_m))[0]
        trong = np.union1d(trong, nguon)
        moi = np.full(self.so_nut, -1, dtype=np.int64)
        moi[trong] = np.arange(len(trong))
        con = G[trong][:, trong].tocoo()
        k = len(trong)
        hang = np.concatenate([con.row, np.full(len(nguon), k)])
        cot = np.concatenate([con.col, moi[nguon]])
        w = np.concatenate([con.data, met_nguon])
        G2 = _csr_nho_nhat(hang, cot, w, k + 1)
        if truoc:
            D, P = dijkstra(G2, directed=True, indices=k, limit=gioi_han_m, return_predecessors=True)
            return trong, D[:k], gan, P
        D = dijkstra(G2, directed=True, indices=k, limit=gioi_han_m)
        return trong, D[:k], gan

    def tu_diem(self, vi_do, kinh_do, gioi_han_m):
        """Quãng đi bộ theo đường phố từ một điểm bất kỳ tới mọi trạm trong gioi_han_m mét (gần trước xa sau)."""
        px, py = (float(v) for v in toa_do_phang(vi_do, kinh_do))
        trong, D, _ = self._tu_diem_cuc_bo(px, py, gioi_han_m)
        la_tram = self._tram_cua_nut.reindex(trong).to_numpy()
        co = ~np.isnan(la_tram) & np.isfinite(D)
        tram = la_tram[co].astype(np.int64)
        met = D[co]
        giu = met <= gioi_han_m
        tram, met = tram[giu], np.round(met[giu], LAM_TRON)
        thu_tu = np.lexsort((tram, met))
        return tram[thu_tu], met[thu_tu]

    def giua_hai_diem(self, vd1, kd1, vd2, kd2, gioi_han_m):
        """Quãng đi bộ theo đường phố giữa hai điểm bất kỳ (inf nếu quá gioi_han_m)."""
        self._chuan_bi()
        p1, q1 = (float(v) for v in toa_do_phang(vd1, kd1))
        p2, q2 = (float(v) for v in toa_do_phang(vd2, kd2))
        thang = float(np.hypot(p1 - p2, q1 - q2))
        if thang > gioi_han_m:
            return np.inf
        tot = thang if thang <= float(self.bang_qua_m) else np.inf
        trong, D, (e1, t1, l1) = self._tu_diem_cuc_bo(p1, q1, gioi_han_m)
        nguon2, met2, (e2, t2, l2) = self._nguon_cua_diem(p2, q2)
        if e1 == e2:
            tot = min(tot, l1 + abs(t1 - t2) * float(self._cm[e1]) + l2)
        vi_tri = pd.Series(np.arange(len(trong)), index=trong).reindex(nguon2).to_numpy()
        co = ~np.isnan(vi_tri)
        if co.any():
            tot = min(tot, float(np.min(D[vi_tri[co].astype(np.int64)] + met2[co])))
        return round(tot, LAM_TRON) if tot <= gioi_han_m else np.inf


def _csr_nho_nhat(hang, cot, w, n):
    """Ma trận thưa n x n; cặp (hàng, cột) lặp lại thì giữ trọng số nhỏ nhất."""
    thu_tu = np.lexsort((w, cot, hang))
    hang, cot, w = hang[thu_tu], cot[thu_tu], w[thu_tu]
    dau = np.ones(len(hang), dtype=bool)
    dau[1:] = (hang[1:] != hang[:-1]) | (cot[1:] != cot[:-1])
    return csr_matrix((w[dau], (hang[dau], cot[dau])), shape=(n, n))


def _cay_diem_phu(x, y, cu, cv, cm):
    """Điểm phụ rải dọc mỗi cạnh mỗi BUOC_DIEM_PHU mét, kèm số hiệu cạnh: để tìm nhanh cạnh gần một điểm."""
    so = np.maximum(1, np.ceil(cm / BUOC_DIEM_PHU).astype(np.int64))
    canh = np.repeat(np.arange(len(cm)), so)
    bat_dau = np.repeat(np.cumsum(so) - so, so)
    t = (np.arange(len(canh)) - bat_dau + 0.5) / np.repeat(so, so)
    px = x[cu[canh]] + t * (x[cv[canh]] - x[cu[canh]])
    py = y[cu[canh]] + t * (y[cv[canh]] - y[cu[canh]])
    return cKDTree(np.column_stack([px, py])), canh


def _chieu_len_canh(x, y, cu, cv, cm, e, px, py):
    """Chiếu điểm lên cạnh e: tỷ lệ t và khoảng cách."""
    ax, ay = x[cu[e]], y[cu[e]]
    dx, dy = x[cv[e]] - ax, y[cv[e]] - ay
    L2 = np.where(cm[e] > 0, dx * dx + dy * dy, 1.0)
    t = np.clip(((px - ax) * dx + (py - ay) * dy) / L2, 0.0, 1.0)
    return t, np.hypot(ax + t * dx - px, ay + t * dy - py)


def _canh_gan_nhat(x, y, cu, cv, cm, px, py, k=12):
    """Cạnh gần nhất cho nhiều điểm."""
    cay, canh = _cay_diem_phu(x, y, cu, cv, cm)
    _, idx = cay.query(np.column_stack([px, py]), k=k)
    ung_vien = canh[idx]
    t, d = _chieu_len_canh(x, y, cu, cv, cm, ung_vien, px[:, None], py[:, None])
    j = np.argmin(d, axis=1)
    hang = np.arange(len(px))
    return ung_vien[hang, j], t[hang, j], d[hang, j]


def _canh_gan_nhat_mot(x, y, cu, cv, cm, cay_va_canh, px, py, k=12):
    """Cạnh gần nhất cho một điểm."""
    cay, canh = cay_va_canh
    _, idx = cay.query([px, py], k=k)
    ung_vien = canh[np.atleast_1d(idx)]
    t, d = _chieu_len_canh(x, y, cu, cv, cm, ung_vien, px, py)
    j = int(np.argmin(d))
    return int(ung_vien[j]), float(t[j]), float(d[j])


# =====================================================================
# Phần chạy bước A6
# =====================================================================
from src.tien_ich import DATA_INTERIM, DATA_RAW, GOC, KIEM_NOI_BO, OUTPUTS, ghi_bang_bam, ghi_so_lieu  # noqa: E402

TEP_OSM = DATA_RAW / "osm" / "vietnam-latest.osm.pbf"
THU_MUC_GTFS = GOC / "data" / "gtfs"
DATA_PROCESSED = GOC / "data" / "processed"
TEP_MANG = DATA_PROCESSED / "mang_di_bo.npz"
TEP_DI_BO = DATA_PROCESSED / "di_bo_giua_tram_duong_pho.parquet"
LE_DO = 0.15            # độ (≈ 16 km) nới quanh vùng có trạm
BAN_KINH_LUU = 800.0    # m: lưu cặp trạm ≤ 800 m (500 m là bản chính, 800 m cho độ nhạy)
CAC_MUC_BANG_QUA = (0.0, 30.0)   # mức băng qua đường thử độ nhạy, ngoài mức chính 50 m
SAI_SO = 1e-5
KY_VONG = {"so_tram_gan_duoc": 5870, "lech_trung_vi_m": 6.4}   # Kế hoạch v5, III.1, A6
THU_MUC_CU = Path(r"F:\Luan van new\data\processed")           # chỉ đọc, để đối chiếu


def _bang_nhau(a, b):
    """Từng phần tử: cùng vô cực, hoặc lệch không quá SAI_SO."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    hh = np.isfinite(a) & np.isfinite(b)
    return (np.isinf(a) & np.isinf(b)) | (hh & (np.abs(np.where(hh, a, 0.0) - np.where(hh, b, 0.0)) <= SAI_SO))


def _dijkstra_rieng(ke, nguon, dich, tran):
    """Dijkstra viết riêng bằng heapq (không dùng scipy), để đối sánh."""
    tot, hang_doi = {nguon: 0.0}, [(0.0, nguon)]
    while hang_doi:
        d, u = heapq.heappop(hang_doi)
        if u == dich:
            return d
        if d > tot.get(u, np.inf) or d > tran:
            continue
        for v, w in ke.get(u, ()):
            if d + w < tot.get(v, np.inf):
                tot[v] = d + w
                heapq.heappush(hang_doi, (d + w, v))
    return np.inf


def _chon_deu(n: int, k: int) -> np.ndarray:
    """Chọn k chỉ số trải đều trong [0, n) (lấy mẫu hệ thống, không dùng hạt giống ngẫu nhiên)."""
    return np.unique(np.linspace(0, n - 1, min(k, n)).round().astype(int))


def doc_hoac_nap_osm(bang_tram: pd.DataFrame):
    """Đọc đường đi bộ từ pbf (lần đầu vài phút) hoặc nạp lại bảng đã lưu ở data/interim."""
    tep_nut, tep_canh, tep_tt = (DATA_INTERIM / "osm_nut_di_bo.parquet", DATA_INTERIM / "osm_canh_di_bo.parquet",
                                 DATA_INTERIM / "osm_thong_tin.json")
    if tep_nut.exists() and tep_canh.exists() and tep_tt.exists():
        return pd.read_parquet(tep_nut), pd.read_parquet(tep_canh), json.loads(tep_tt.read_text(encoding="utf-8")), False
    dl, cd = bang_tram[bang_tram["stop_lat"] > 9.5], bang_tram[bang_tram["stop_lat"] <= 9.5]
    khung = [(dl["stop_lat"].min() - LE_DO, dl["stop_lon"].min() - LE_DO, dl["stop_lat"].max() + LE_DO,
              dl["stop_lon"].max() + LE_DO)]
    if len(cd):
        khung.append((cd["stop_lat"].min() - 0.05, cd["stop_lon"].min() - 0.05, cd["stop_lat"].max() + 0.05,
                      cd["stop_lon"].max() + 0.05))
    t = time.perf_counter()
    nut, canh, so_way = doc_duong_tu_pbf(TEP_OSM, khung)
    nut.to_parquet(tep_nut, index=False)
    canh.to_parquet(tep_canh, index=False)
    tt = {"tep": TEP_OSM.name, "dung_luong_MB": round(TEP_OSM.stat().st_size / 2 ** 20, 1), "so_way": int(so_way),
          "cac_khung": [list(map(float, k)) for k in khung], "giay_doc": round(time.perf_counter() - t)}
    tep_tt.write_text(json.dumps(tt, ensure_ascii=False, indent=2), encoding="utf-8")
    ghi_bang_bam([tep_nut, tep_canh, tep_tt], ghi_chu="A6 doc pbf")
    return nut, canh, tt, True


def bang_cap_tram(bang_tram: pd.DataFrame) -> pd.DataFrame:
    """Mọi cặp trạm có đón khách cách nhau ≤ BAN_KINH_LUU m đường thẳng."""
    luot = pd.read_csv(THU_MUC_GTFS / "stop_times.txt", usecols=["stop_id", "pickup_type"], dtype={"stop_id": str})
    co_don = set(luot.loc[luot["pickup_type"] == 0, "stop_id"])
    tram = bang_tram[bang_tram["stop_id"].isin(co_don)].reset_index(drop=True)
    x, y = toa_do_phang(tram["stop_lat"], tram["stop_lon"])
    ma = tram["stop_id"].to_numpy()
    cap = []
    for dau in range(0, len(tram), 500):
        cuoi = min(dau + 500, len(tram))
        kc = np.hypot(x[dau:cuoi, None] - x[None, :], y[dau:cuoi, None] - y[None, :])
        hang, cot = np.nonzero(kc <= BAN_KINH_LUU)
        giu = (hang + dau) < cot
        cap.append(pd.DataFrame({"tram_1": ma[hang[giu] + dau], "tram_2": ma[cot[giu]],
                                 "khoang_cach_thang_m": kc[hang[giu], cot[giu]]}))
    return pd.concat(cap, ignore_index=True), tram


def kiem_mang(mang: MangDiBo, bd: pd.DataFrame, tram: pd.DataFrame) -> pd.DataFrame:
    """Sáu phép kiểm mạng đi bộ + kiểm bất đẳng thức tam giác (Brief A1). Mẫu chọn hệ thống, không ngẫu nhiên."""
    pho, thang = bd["khoang_cach_m"].to_numpy(), bd["khoang_cach_thang_m"].to_numpy()
    kq = []
    sai = sum(int((bd[c].to_numpy() < thang - SAI_SO).sum()) for c in ["khoang_cach_bq0_m", "khoang_cach_bq30_m",
                                                                          "khoang_cach_m"])
    kq.append(("Quãng đường phố ≥ đường thẳng (mọi cặp, ba mức C)", 3 * len(bd), sai))

    mx, my = toa_do_phang(mang.vi_do, mang.kinh_do)
    vt = pd.Series(np.arange(len(mang.ma_tram)), index=mang.ma_tram)
    sai, chon_cap = 0, _chon_deu(len(bd), 150)
    for i in chon_cap:
        cap = bd.iloc[int(i)]
        na, nb = mang.nut_tram[vt[cap["tram_1"]]], mang.nut_tram[vt[cap["tram_2"]]]
        trong = (np.abs(mx - mx[na]) <= BAN_KINH_LUU + 50) & (np.abs(my - my[na]) <= BAN_KINH_LUU + 50)
        c = trong[mang.canh_u] & trong[mang.canh_v]
        ke = {}
        for u, v, w in zip(mang.canh_u[c].tolist(), mang.canh_v[c].tolist(), mang.canh_met[c].tolist()):
            ke.setdefault(u, []).append((v, w))
            ke.setdefault(v, []).append((u, w))
        d = _dijkstra_rieng(ke, int(na), int(nb), BAN_KINH_LUU)
        d = d if d <= BAN_KINH_LUU else np.inf
        sai += int(not ((np.isinf(d) and np.isinf(cap["khoang_cach_m"])) or abs(d - cap["khoang_cach_m"]) <= SAI_SO))
    kq.append(("Bằng Dijkstra viết riêng (heapq, không dùng scipy)", len(chon_cap), sai))

    nguoc = mang.bang_giua_tram(bd["tram_2"], bd["tram_1"], BAN_KINH_LUU)
    kq.append(("Đối xứng hai chiều", len(bd), int((~_bang_nhau(nguoc, pho)).sum())))

    tra = {}
    for a, b, m in zip(bd["tram_1"], bd["tram_2"], pho):
        tra[(a, b)] = tra[(b, a)] = m
    theo_tram = {}
    for (a, b), m in tra.items():
        theo_tram.setdefault(a, []).append((b, m))
    so_ca = sai = 0
    for ma in tram["stop_id"].to_numpy()[_chon_deu(len(tram), 300)]:
        d = tram[tram["stop_id"] == ma].iloc[0]
        cac, met = mang.tu_diem(d["stop_lat"], d["stop_lon"], BAN_KINH_LUU)
        td = dict(zip(mang.ma_tram[cac], met))
        so_ca += 1
        sai += int(td.get(ma, -1.0) != 0.0)
        for b, m in theo_tram.get(ma, []):
            so_ca += 1
            sai += int(not ((np.isinf(m) and b not in td) or abs(td.get(b, np.inf) - m) <= SAI_SO))
    kq.append(("Điểm đặt tại trạm: 0 m tới chính trạm, bằng bảng tới trạm khác", so_ca, sai))

    sai = 0
    for o in (2000.0, 8000.0):
        sai += int((~_bang_nhau(mang.bang_giua_tram(bd["tram_1"], bd["tram_2"], BAN_KINH_LUU, o_luoi_m=o), pho)).sum())
    kq.append(("Cỡ ô lưới 2 km và 8 km cho cùng kết quả với 4 km", 2 * len(bd), sai))

    # Hai điểm bất kỳ: lệch cố định quanh trạm (lưới độ lệch xác định, không dùng hạt giống)
    lech1 = [(0.001, 0.0), (-0.0015, 0.001), (0.0, -0.002), (0.002, 0.0015)]
    lech2 = [(0.003, -0.001), (-0.002, -0.003), (0.0025, 0.002), (-0.001, 0.003), (0.0005, -0.0025)]
    sai, so = 0, 0
    for j, i in enumerate(_chon_deu(len(tram), 200)):
        g = tram.iloc[int(i)]
        p1 = (g["stop_lat"] + lech1[j % 4][0], g["stop_lon"] + lech1[j % 4][1])
        p2 = (p1[0] + lech2[j % 5][0], p1[1] + lech2[j % 5][1])
        d12, d21 = mang.giua_hai_diem(*p1, *p2, 1500.0), mang.giua_hai_diem(*p2, *p1, 1500.0)
        (x1, y1), (x2, y2) = toa_do_phang(*p1), toa_do_phang(*p2)
        dx = (np.isinf(d12) and np.isinf(d21)) or abs(d12 - d21) <= SAI_SO
        sai += int(not dx or (np.isfinite(d12) and d12 < float(np.hypot(x1 - x2, y1 - y2)) - SAI_SO))
        so += 1
    kq.append(("Hai điểm bất kỳ: đối xứng và ≥ đường thẳng", so, sai))

    # Brief A1: bất đẳng thức tam giác d(a,c) ≤ d(a,b) + d(b,c) trên bộ ba trạm có tổng ≤ 800 m
    huu_han = bd[np.isfinite(pho)]
    ke = {}
    for a, b, m in zip(huu_han["tram_1"], huu_han["tram_2"], huu_han["khoang_cach_m"]):
        ke.setdefault(a, []).append((b, m))
        ke.setdefault(b, []).append((a, m))
    bo_ba = []
    for b, ds in ke.items():
        for i in range(len(ds)):
            for j in range(i + 1, len(ds)):
                (a, dab), (c, dbc) = ds[i], ds[j]
                if dab + dbc <= BAN_KINH_LUU:
                    bo_ba.append((a, b, c, dab, dbc))
    bo_ba.sort()
    chon = [bo_ba[i] for i in _chon_deu(len(bo_ba), 1000)]
    sai = sum(int(tra.get((a, c), np.inf) > dab + dbc + 1.0) for a, b, c, dab, dbc in chon)   # sai số làm tròn ≤ 1 m
    kq.append(("Bất đẳng thức tam giác d(a,c) ≤ d(a,b)+d(b,c) (Brief A1)", len(chon), sai))

    bang = pd.DataFrame(kq, columns=["phep_kiem", "so_ca", "so_ca_sai"])
    bang["dat"] = bang["so_ca_sai"] == 0
    return bang


def doi_chieu_noi_bo(mang: MangDiBo, bd: pd.DataFrame) -> pd.DataFrame:
    """Kiểm code (quy tắc 11): so mạng và bảng đi bộ với dữ liệu cũ (chỉ đọc); chỉ ghi vào outputs/log/kiem_noi_bo."""
    dong = []
    tep = THU_MUC_CU / "mang_di_bo" / "mang_di_bo.npz"
    if tep.exists():
        cu = np.load(tep, allow_pickle=False)
        for k in mang.__dataclass_fields__:
            a, b = getattr(mang, k), cu[k]
            giong = a.shape == b.shape and (np.array_equal(a, b, equal_nan=a.dtype.kind == "f"))
            dong.append((f"mang_di_bo.npz: {k}", str(a.shape), str(b.shape), giong))
    tep = THU_MUC_CU / "di_bo_giua_tram_duong_pho.parquet"
    if tep.exists():
        cu = pd.read_parquet(tep)
        for c in bd.columns:
            giong = c in cu.columns and len(cu) == len(bd) and (
                bd[c].astype(str).equals(cu[c].astype(str)) if bd[c].dtype == object
                else bool(_bang_nhau(bd[c], cu[c]).all()) if bd[c].dtype.kind == "f" else bd[c].equals(cu[c]))
            dong.append((f"di_bo_giua_tram_duong_pho: {c}", str(len(bd)), str(len(cu)), giong))
    return pd.DataFrame(dong, columns=["muc", "kich_thuoc", "kich_thuoc_du_lieu_cu", "giong"])


def chay() -> bool:
    """Chạy A6: đọc OSM → dựng mạng (C = 50 m) → bảng đi bộ giữa trạm (C = 50, 0, 30) → kiểm → đối chiếu."""
    from src.du_lieu.lam_sach import _ghi_md

    bang_tram = pd.read_csv(THU_MUC_GTFS / "stops.txt", dtype={"stop_id": str})
    nut, canh, tt, moi_doc = doc_hoac_nap_osm(bang_tram)
    print("Đọc pbf:" if moi_doc else "Nạp lại bảng đường đã đọc:", tt)

    t = time.perf_counter()
    mang = MangDiBo.dung(nut, canh, bang_tram, bang_qua_m=BANG_QUA_DUONG_M)
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    mang.luu(TEP_MANG)
    print(f"Dựng mạng: {time.perf_counter() - t:.0f} giây")

    bd, tram = bang_cap_tram(bang_tram)
    bd["khoang_cach_m"] = mang.bang_giua_tram(bd["tram_1"], bd["tram_2"], BAN_KINH_LUU)
    for C in CAC_MUC_BANG_QUA:
        tam = MangDiBo.dung(nut, canh, bang_tram, bang_qua_m=C)
        bd[f"khoang_cach_bq{C:.0f}_m"] = tam.bang_giua_tram(bd["tram_1"], bd["tram_2"], BAN_KINH_LUU)
        del tam
    bd.to_parquet(TEP_DI_BO, index=False)
    ghi_bang_bam([TEP_MANG, TEP_DI_BO], ghi_chu="A6 mang_di_bo")
    print(f"Bảng đi bộ: {len(bd)} cặp, xong sau {time.perf_counter() - t:.0f} giây")

    duong = ~mang.canh_bang_qua
    lech = mang.lech_tram[np.isfinite(mang.lech_tram)]
    p50, p90, p99, pmax = np.percentile(lech, [50, 90, 99, 100])
    so_gan = int((mang.nut_tram >= 0).sum())
    tong_ket = pd.DataFrame([
        ("Tệp OSM", f"{tt['tep']} ({tt['dung_luong_MB']} MB)"), ("Số way đi bộ trong vùng", tt["so_way"]),
        ("Số nút (sau khi bỏ mẩu rời < 200 nút, kể cả nút trạm)", mang.so_nut),
        ("Số cạnh đường (kể cả cạnh nối trạm)", int(duong.sum())),
        ("Tổng chiều dài cạnh đường (km)", round(float(mang.canh_met[duong].sum() / 1000))),
        ("Số cạnh băng qua đường (C = 50 m)", int(mang.canh_bang_qua.sum())),
        ("Trạm gắn được vào mạng", f"{so_gan}/{len(mang.ma_tram)}"),
        ("Độ lệch chiếu trạm: trung vị / P90 / P99 / lớn nhất (m)", f"{p50:.1f} / {p90:.1f} / {p99:.1f} / {pmax:.1f}"),
        ("Trạm lệch > 100 m (cần kiểm tay)", int((lech > 100).sum())),
    ], columns=["chi_so", "gia_tri"])

    dong = [{"cach_tinh": "Đường thẳng", **{f"cap_le_{r}m": int((bd["khoang_cach_thang_m"] <= r).sum())
                                             for r in (300, 500, 800)}}]
    for C, cot in [(0, "khoang_cach_bq0_m"), (30, "khoang_cach_bq30_m"), (50, "khoang_cach_m")]:
        pho = bd[cot].to_numpy()
        co = np.isfinite(pho)
        hs = pho[co] / bd["khoang_cach_thang_m"].to_numpy()[co]
        dong.append({"cach_tinh": f"Đường phố, C = {C} m" + (" (chính)" if C == 50 else ""),
                     **{f"cap_le_{r}m": int((pho <= r).sum()) for r in (300, 500, 800)},
                     "he_so_duong_vong_trung_vi": round(float(np.median(hs)), 3),
                     "he_so_duong_vong_p90": round(float(np.quantile(hs, 0.9)), 3)})
    theo_muc = pd.DataFrame(dong)
    kiem = kiem_mang(mang, bd, tram)
    dc = doi_chieu_noi_bo(mang, bd)
    KIEM_NOI_BO.mkdir(parents=True, exist_ok=True)
    dc.to_csv(KIEM_NOI_BO / "A6_doi_chieu_du_lieu_cu.csv", index=False, encoding="utf-8")
    dk = pd.DataFrame([("Trạm gắn được", KY_VONG["so_tram_gan_duoc"], so_gan, so_gan == KY_VONG["so_tram_gan_duoc"]),
                       ("Độ lệch chiếu trung vị (m), làm tròn 0,1", KY_VONG["lech_trung_vi_m"], round(float(p50), 1),
                        round(float(p50), 1) == KY_VONG["lech_trung_vi_m"])],
                      columns=["chi_so", "ky_vong", "thuc_te", "dat"])

    b = OUTPUTS / "bang"
    for ten, df, td in [("A6_kiem_dieu_kien", dk, "A6. Điều kiện đạt"), ("A6_tong_ket", tong_ket, "A6. Tổng kết mạng đi bộ"),
                        ("A6_theo_muc_bang_qua", theo_muc, "A6. Đường thẳng và đường phố theo mức băng qua đường C"),
                        ("A6_kiem_mang_di_bo", kiem, "A6. Phép kiểm mạng đi bộ (mẫu chọn hệ thống)")]:
        df.to_csv(b / f"{ten}.csv", index=False, encoding="utf-8")
        _ghi_md(df, b / f"{ten}.md", td)
    co = np.isfinite(bd["khoang_cach_m"])
    ghi_so_lieu({"A6_so_tram_gan_duoc": so_gan, "A6_lech_chieu_trung_vi_m": round(float(p50), 2),
                 "A6_lech_chieu_p90_m": round(float(p90), 2), "A6_lech_chieu_p99_m": round(float(p99), 2),
                 "A6_lech_chieu_max_m": round(float(pmax), 2), "A6_so_nut_mang": int(mang.so_nut),
                 "A6_so_cap_tram_thang_le_800m": len(bd), "A6_so_cap_pho_le_800m": int(co.sum()),
                 "A6_so_cap_pho_le_500m": int((bd["khoang_cach_m"] <= 500).sum()),
                 "A6_he_so_duong_vong_trung_vi": float(theo_muc.iloc[3]["he_so_duong_vong_trung_vi"])})

    with pd.option_context("display.width", 220, "display.max_colwidth", 80):
        for ten, df in [("Điều kiện đạt", dk), ("Tổng kết", tong_ket), ("Theo mức băng qua đường", theo_muc),
                        ("Phép kiểm", kiem), ("Kiểm nội bộ (kiem_noi_bo)", dc)]:
            print(f"\n{ten}:\n", df.to_string(index=False))
    dat = bool(dk["dat"].all())
    print("\nA6:", "ĐẠT" if dat else "KHÔNG ĐẠT", f"| phép kiểm {int(kiem['dat'].sum())}/{len(kiem)} | "
          f"kiểm nội bộ {int(dc['giong'].sum())}/{len(dc)} mục")
    return dat


if __name__ == "__main__":
    sys.exit(0 if chay() else 1)
