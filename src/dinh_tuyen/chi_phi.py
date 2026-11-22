"""Chi phí tổng quát (phương pháp đối chứng kiểu OpenTripPlanner, đặc tả mục 7.3).

C(j) = T + (m − 1) · W / v + P · K, hệ số chờ cố định bằng 1 (m: hệ số đi bộ, P: phạt mỗi lần chuyển, giây).
Ở đây dùng số chuyến xe S thay cho K = S − 1: C lệch một hằng số P, không đổi phương án tối ưu.
Mệnh đề 4: khi hệ số chờ = 1, C tăng theo cả T, K, W nên min C luôn nằm trong tập Pareto; chọn từ P là chính xác.
- chon_chi_phi_nho_nhat: chọn trên tập Pareto (có hoặc không chặn Ω).
- tim_chi_phi_nho_nhat: Dijkstra nhãn (giờ, chi phí phụ) viết độc lập, làm thước đo cho phép kiểm 11.
"""
from __future__ import annotations

import heapq

import numpy as np

from src.dinh_tuyen.mo_hinh import ThamSo, giay_di_bo


def chi_phi(T, S, W, m: float, p_giay: float, v: float) -> np.ndarray:
    """C = T + (m − 1)·W/v + P·S (S = số chuyến xe)."""
    return np.asarray(T, float) + (m - 1) * np.asarray(W, float) / v + p_giay * np.asarray(S, float)


def chon_chi_phi_nho_nhat(T, S, W, m: float, p_giay: float, v: float, trong=None) -> int:
    """Chỉ số có C nhỏ nhất (bằng nhau thì lexmin theo T, S, W); trong = mặt nạ tập xét (None: cả P)."""
    T, S, W = np.asarray(T), np.asarray(S), np.asarray(W, float)
    trong = np.ones(len(T), bool) if trong is None else trong
    c = np.round(chi_phi(T, S, W, m, p_giay, v), 9)
    chi_so = np.nonzero(trong)[0]
    return int(chi_so[np.lexsort((W[chi_so], S[chi_so], T[chi_so], c[chi_so]))[0]])


def tim_chi_phi_nho_nhat(lich, tram_di: int, tram_den: int, gio_xuat_phat: int, ts: ThamSo, m: float,
                         p_giay: float) -> float | None:
    """Chi phí tổng quát nhỏ nhất bằng tìm kiếm nhãn trên đồ thị thời gian (độc lập với McRAPTOR).

    Nhãn tại (trạm, cách tới): (giờ, phụ) với phụ = (m − 1)·mét/v + P·số chuyến; chi phí = giờ − τ + phụ.
    Nhãn 1 trội nhãn 2 khi giờ1 ≤ giờ2 và phụ1 ≤ phụ2 (chờ tốn 1 đơn vị mỗi giây, nên tới sớm không bao giờ thiệt).
    Lấy nhãn theo chi phí tăng dần; nhãn đích đầu tiên là chi phí nhỏ nhất (chi phí không giảm dọc mọi cạnh).
    Xét mọi chuyến còn kịp khi lên xe (không dựa vào FIFO). Không đi bộ hai chặng liền nhau.
    """
    if m < 1:
        raise ValueError("m phải ≥ 1")
    v, dem = ts.toc_do_di_bo, ts.dem_len_xe
    da_xet = {0: {}, 1: {}}
    hang_doi = [(0.0, gio_xuat_phat, 0.0, 0, tram_di, 0)]
    thu_tu = 0

    def troi(cach, tram, gio, phu):
        return any(g <= gio and u <= phu + 1e-9 for g, u in da_xet[cach].get(tram, ()))

    while hang_doi:
        cp, gio, phu, _, tram, cach = heapq.heappop(hang_doi)
        if troi(cach, tram, gio, phu) or (cach == 1 and troi(0, tram, gio, phu)):
            continue
        da_xet[cach].setdefault(tram, []).append((gio, phu))
        if tram == tram_den and (cach == 1 or phu > 0 or gio != gio_xuat_phat):
            return cp
        if cach == 0:
            tt = lich.di_bo_met[tram] <= ts.ban_kinh_di_bo
            for ke, met, s in zip(lich.di_bo_tram[tram][tt].tolist(), lich.di_bo_met[tram][tt].tolist(),
                                  giay_di_bo(lich.di_bo_met[tram][tt], ts).tolist()):
                phu2 = phu + (m - 1) * met / v
                thu_tu += 1
                heapq.heappush(hang_doi, (gio + s - gio_xuat_phat + phu2, gio + s, phu2, thu_tu, ke, 1))
        for r, vt in lich.tram_tuyen[tram].tolist():
            cac_tram = lich.tuyen_tram[r]
            if vt == len(cac_tram) - 1 or not lich.tuyen_len[r][vt]:
                continue
            kip = np.nonzero(lich.gio_di[r][:, vt] >= gio + dem)[0]
            if len(kip) == 0:
                continue
            phu2 = phu + p_giay
            gio_tot = lich.gio_den[r][kip, vt + 1:].min(axis=0).tolist()
            for ke, g2, xuong in zip(cac_tram[vt + 1:].tolist(), gio_tot, lich.tuyen_xuong[r][vt + 1:].tolist()):
                if xuong:
                    thu_tu += 1
                    heapq.heappush(hang_doi, (g2 - gio_xuat_phat + phu2, int(g2), phu2, thu_tu, ke, 0))
    return None
