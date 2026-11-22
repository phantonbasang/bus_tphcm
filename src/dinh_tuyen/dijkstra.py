"""Dijkstra phụ thuộc thời gian: thuật toán tham chiếu cho RAPTOR (phép kiểm 1).

Viết để dễ kiểm chứng, không để chạy nhanh: khi xét một tuyến tại một trạm, xem mọi chuyến còn kịp lên và lấy giờ đến nhỏ
nhất ở từng trạm phía sau, nên không dựa vào FIFO. Mỗi trạm có hai trạng thái: 0 = tới bằng xe (hoặc trạm xuất phát),
1 = tới bằng đi bộ; chỉ đi bộ tiếp từ trạng thái 0, nên không có hai chặng đi bộ liền nhau (Brief A1).
Giải mô hình gốc (không xét quy tắc quay đầu). Chuyển từ bản cũ, giữ nguyên cách tính.
"""
import heapq
from dataclasses import dataclass

import numpy as np

from src.dinh_tuyen.mo_hinh import VO_CUC, giay_di_bo


@dataclass
class KetQuaDijkstra:
    tram_di: int
    gio_xuat_phat: int
    nhan: np.ndarray    # nhan[trạm, trạng thái]: giờ đến sớm nhất
    cha: dict           # (trạm, trạng thái) -> chặng dẫn tới đó
    so_lan_xet_tuyen: int

    @property
    def gio_den(self):
        """Giờ đến sớm nhất tại từng trạm (VO_CUC nếu không tới được)."""
        return self.nhan.min(axis=1)

    def hanh_trinh(self, tram_den):
        """Dãy chặng của một hành trình đến sớm nhất tới tram_den (None nếu không tới được)."""
        if self.gio_den[tram_den] == VO_CUC:
            return None
        trang_thai = (tram_den, int(self.nhan[tram_den].argmin()))
        cac_chang = []
        while trang_thai in self.cha:
            chang, trang_thai = self.cha[trang_thai]
            cac_chang.append(chang)
        return cac_chang[::-1]


def den_som_nhat(lich, tram_di, gio_xuat_phat, tham_so, tram_den=None):
    """Giờ đến sớm nhất từ tram_di (xuất phát lúc gio_xuat_phat) tới mọi trạm.

    Nếu cho tram_den thì dừng ngay khi giờ đến tại trạm đó đã chắc chắn.
    """
    nhan = np.full((lich.so_tram, 2), VO_CUC, dtype=np.int64)
    nhan[tram_di, 0] = gio_xuat_phat
    cha = {}
    hang_doi = [(gio_xuat_phat, tram_di, 0)]
    da_xet_len_xe = np.full(lich.so_tram, VO_CUC, dtype=np.int64)   # giờ nhỏ nhất đã dùng để xét lên xe tại trạm
    so_lan_xet_tuyen = 0

    while hang_doi:
        gio, tram, trang_thai = heapq.heappop(hang_doi)
        if gio > nhan[tram, trang_thai]:
            continue
        if tram_den is not None and gio >= nhan[tram_den].min():
            break

        # Đi bộ sang trạm gần đó (chỉ khi vừa xuống xe hoặc đang ở trạm xuất phát)
        if trang_thai == 0:
            trong_tam = lich.di_bo_met[tram] <= tham_so.ban_kinh_di_bo
            cac_tram = lich.di_bo_tram[tram][trong_tam]
            gio_toi = gio + giay_di_bo(lich.di_bo_met[tram][trong_tam], tham_so)
            for ke, gio_ke in zip(cac_tram.tolist(), gio_toi.tolist()):
                if gio_ke < nhan[ke, 1]:
                    nhan[ke, 1] = gio_ke
                    cha[(ke, 1)] = ({"loai": "bo", "tu": tram, "den": ke, "gio_bat_dau": gio, "gio_ket_thuc": gio_ke}, (tram, 0))
                    heapq.heappush(hang_doi, (gio_ke, ke, 1))

        # Lên xe: chỉ cần xét một lần cho giờ sớm nhất có mặt tại trạm
        if gio >= da_xet_len_xe[tram]:
            continue
        da_xet_len_xe[tram] = gio
        for r, v in lich.tram_tuyen[tram].tolist():
            cac_tram = lich.tuyen_tram[r]
            if v == len(cac_tram) - 1 or not lich.tuyen_len[r][v]:
                continue
            kip = np.nonzero(lich.gio_di[r][:, v] >= gio + tham_so.dem_len_xe)[0]
            if len(kip) == 0:
                continue
            so_lan_xet_tuyen += 1
            den = lich.gio_den[r][kip, v + 1:]
            chuyen_tot = den.argmin(axis=0)
            gio_tot = den[chuyen_tot, np.arange(den.shape[1])]
            tram_sau = cac_tram[v + 1:]
            tot_hon = np.nonzero((gio_tot < nhan[tram_sau, 0]) & lich.tuyen_xuong[r][v + 1:])[0]
            for k in tot_hon.tolist():
                ke, gio_ke = int(tram_sau[k]), int(gio_tot[k])
                if gio_ke < nhan[ke, 0]:   # một tuyến có thể qua cùng một trạm hai lần
                    c = int(kip[chuyen_tot[k]])
                    nhan[ke, 0] = gio_ke
                    cha[(ke, 0)] = ({"loai": "xe", "tuyen": r, "chuyen": c, "vi_tri_len": v, "vi_tri_xuong": v + 1 + k,
                                     "gio_len": int(lich.gio_di[r][c, v]), "gio_xuong": gio_ke}, (tram, trang_thai))
                    heapq.heappush(hang_doi, (gio_ke, ke, 0))

    return KetQuaDijkstra(tram_di, gio_xuat_phat, nhan, cha, so_lan_xet_tuyen)


def den_som_nhat_theo_so_chuyen(lich, tram_di, gio_xuat_phat, tham_so, so_chuyen_toi_da):
    """Dijkstra nhiều lớp: giờ đến sớm nhất tại mọi trạm khi đi tối đa k chuyến xe, với k = 0..so_chuyen_toi_da.

    Trạng thái là (trạm, số chuyến đã đi, cách tới). Dùng làm mốc độc lập để kiểm tập Pareto của RAPTOR.
    Trả về mảng cỡ (so_chuyen_toi_da + 1, số trạm).
    """
    so_lop = so_chuyen_toi_da + 1
    nhan = np.full((lich.so_tram, so_lop, 2), VO_CUC, dtype=np.int64)
    nhan[tram_di, 0, 0] = gio_xuat_phat
    hang_doi = [(gio_xuat_phat, tram_di, 0, 0)]
    da_xet_len_xe = np.full((lich.so_tram, so_lop), VO_CUC, dtype=np.int64)

    while hang_doi:
        gio, tram, k, trang_thai = heapq.heappop(hang_doi)
        if gio > nhan[tram, k, trang_thai]:
            continue

        if trang_thai == 0:
            trong_tam = lich.di_bo_met[tram] <= tham_so.ban_kinh_di_bo
            cac_tram = lich.di_bo_tram[tram][trong_tam]
            gio_toi = gio + giay_di_bo(lich.di_bo_met[tram][trong_tam], tham_so)
            for ke, gio_ke in zip(cac_tram.tolist(), gio_toi.tolist()):
                if gio_ke < nhan[ke, :k + 1].min():   # chưa có cách nào tới sớm hơn với không nhiều chuyến hơn
                    nhan[ke, k, 1] = gio_ke
                    heapq.heappush(hang_doi, (gio_ke, ke, k, 1))

        if k == so_chuyen_toi_da or gio >= da_xet_len_xe[tram, :k + 1].min():
            continue
        da_xet_len_xe[tram, k] = gio
        for r, v in lich.tram_tuyen[tram].tolist():
            cac_tram = lich.tuyen_tram[r]
            if v == len(cac_tram) - 1 or not lich.tuyen_len[r][v]:
                continue
            kip = np.nonzero(lich.gio_di[r][:, v] >= gio + tham_so.dem_len_xe)[0]
            if len(kip) == 0:
                continue
            gio_tot = lich.gio_den[r][kip, v + 1:].min(axis=0)
            tram_sau = cac_tram[v + 1:]
            tot_hon = np.nonzero((gio_tot < nhan[tram_sau, :k + 2, 0].min(axis=1)) & lich.tuyen_xuong[r][v + 1:])[0]
            for j in tot_hon.tolist():
                ke, gio_ke = int(tram_sau[j]), int(gio_tot[j])
                if gio_ke < nhan[ke, :k + 2, 0].min():
                    nhan[ke, k + 1, 0] = gio_ke
                    heapq.heappush(hang_doi, (gio_ke, ke, k + 1, 0))

    return np.minimum.accumulate(nhan.min(axis=2), axis=1).T
