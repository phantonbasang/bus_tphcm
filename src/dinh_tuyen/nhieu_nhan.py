"""Dijkstra nhiều nhãn: thước đo độc lập cho tập Pareto ba tiêu chí (giờ đến, số chuyến xe, quãng đi bộ) (phép kiểm 3).

Mỗi nhãn là (giờ, số chuyến, mét đi bộ) tại một trạm, kèm cách tới (0 = bằng xe hoặc xuất phát, 1 = bằng đi bộ; chỉ đi bộ
tiếp từ cách tới 0, nên không có hai chặng đi bộ liền nhau). Nhãn lấy ra khỏi hàng đợi theo giờ tăng dần, nên khi một nhãn
được lấy ra, mọi nhãn có thể trội nó đã được xét. Khi lên xe, xem mọi chuyến còn kịp (không dựa vào FIFO) và lấy giờ đến
nhỏ nhất ở từng trạm phía sau. Giải mô hình gốc, không xét quy tắc quay đầu: vì quy tắc không làm đổi tập Pareto
(phép kiểm 17), tập giá trị của McRAPTOR (bật quy tắc) phải bằng tập của hàm này.
W được so ở độ phân giải do_phan_giai_w mét (mục 4 đặc tả: 1 m), như McRAPTOR.
"""
from __future__ import annotations

import heapq

import numpy as np

from src.dinh_tuyen.mo_hinh import ThamSo, giay_di_bo


def _bi_troi(tui, gio, k, kw):
    """Có nhãn (g, k, kw) trong túi không tệ hơn ở cả ba tiêu chí."""
    return any(g <= gio and k2 <= k and w2 <= kw for g, k2, w2 in tui)


def pareto_ba_tieu_chi(lich, tram_di: int, tram_den: int, gio_xuat_phat: int, ts: ThamSo,
                       so_chuyen_toi_da: int = 30, do_phan_giai_w: float = 1.0) -> list[tuple[int, int, float]]:
    """Tập giá trị Pareto (T giây, số chuyến xe, W mét làm tròn theo độ phân giải) từ tram_di tới tram_den."""
    def kw(met):
        return int(round(met / do_phan_giai_w))

    dem = ts.dem_len_xe
    da_xet = {0: {}, 1: {}}     # cách tới -> trạm -> danh sách (giờ, k, kw) đã xét
    tui_dich = []
    thu_tu = 0
    hang_doi = [(gio_xuat_phat, 0, 0.0, 0, tram_di, 0)]
    while hang_doi:
        gio, k, met, _, tram, cach = heapq.heappop(hang_doi)
        w = kw(met)
        tui = da_xet[cach].setdefault(tram, [])
        # nhãn tới bằng xe cũng tính như đã có mặt ở trạm khi xét nhãn tới bằng đi bộ (xe trội đi bộ cùng giá trị)
        if _bi_troi(tui, gio, k, w) or (cach == 1 and _bi_troi(da_xet[0].get(tram, ()), gio, k, w)) \
                or _bi_troi(tui_dich, gio, k, w):
            continue
        tui.append((gio, k, w))
        if tram == tram_den:
            if k > 0 or cach == 1:
                tui_dich.append((gio, k, w))
            continue
        if cach == 0:
            tt = lich.di_bo_met[tram] <= ts.ban_kinh_di_bo
            for ke, m, s in zip(lich.di_bo_tram[tram][tt].tolist(), lich.di_bo_met[tram][tt].tolist(),
                                giay_di_bo(lich.di_bo_met[tram][tt], ts).tolist()):
                thu_tu += 1
                heapq.heappush(hang_doi, (gio + s, k, met + m, thu_tu, ke, 1))
        if k == so_chuyen_toi_da:
            continue
        for r, v in lich.tram_tuyen[tram].tolist():
            cac_tram = lich.tuyen_tram[r]
            if v == len(cac_tram) - 1 or not lich.tuyen_len[r][v]:
                continue
            kip = np.nonzero(lich.gio_di[r][:, v] >= gio + dem)[0]
            if len(kip) == 0:
                continue
            gio_tot = lich.gio_den[r][kip, v + 1:].min(axis=0).tolist()
            for ke, g2, xuong in zip(cac_tram[v + 1:].tolist(), gio_tot, lich.tuyen_xuong[r][v + 1:].tolist()):
                if xuong:
                    thu_tu += 1
                    heapq.heappush(hang_doi, (int(g2), k + 1, met, thu_tu, ke, 0))
    kq = {(g - gio_xuat_phat, k, w * do_phan_giai_w) for g, k, w in tui_dich}
    return sorted(x for x in kq if not any(y != x and y[0] <= x[0] and y[1] <= x[1] and y[2] <= x[2] for y in kq))
