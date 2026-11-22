"""Hàm ứng dụng: tìm F, A, B cho một truy vấn trong phạm vi vừa đủ (phép kiểm 4 so với chọn trên tập Pareto đầy đủ).

Bước 1: RAPTOR cho T* và số chuyến ít nhất tới đích trong giới hạn giờ của Ω (chính xác: RAPTOR giải mô hình gốc và quy
tắc quay đầu không làm đổi tập Pareto, phép kiểm 17).
Bước 2: McRAPTOR chỉ tìm hành trình tới không muộn hơn T* + max(nới·T*, sàn) và đi không quá max(k_A + c, k_F) chuyến,
có cắt tỉa bằng cận dưới. Sau đó kiểm lại các điều kiện đủ (giờ đủ cho Ω, số chuyến đủ cho A + c và F); thiếu thì nới
đúng giới hạn đó rồi tìm lại. Vì giới hạn cuối phủ đúng điều kiện của việc chọn, kết quả giống chọn trên tập Pareto đầy đủ.
D1 hoặc c = None: tìm tập Pareto đầy đủ.
"""
from __future__ import annotations

import time

import numpy as np

from src.dinh_tuyen.can_duoi import can_duoi_toi_dich
from src.dinh_tuyen.chon import DinhNghia, chon_phuong_an
from src.dinh_tuyen.mcraptor import mcraptor
from src.dinh_tuyen.mo_hinh import VO_CUC, BangKhoangCach, ThamSo
from src.dinh_tuyen.raptor import raptor


def _mang(tap):
    """Tách tập Pareto [(T, S, W, mã)] thành ba mảng."""
    return (np.array([x[0] for x in tap]), np.array([x[1] for x in tap]), np.array([x[2] for x in tap], float))


def tim_phuong_an(lich, tram_di: int, tram_den: int, gio_xuat_phat: int, ts: ThamSo, dn: DinhNghia,
                  kc: BangKhoangCach | None = None, dung_can_duoi: bool = True,
                  do_phan_giai_w: float = 1.0) -> dict | None:
    """F, A, B (mỗi cái có T, S = số chuyến xe, W, cac_chang) và số liệu chạy; None nếu không có hành trình.

    do_phan_giai_w: độ phân giải so W trong McRAPTOR (1 m: chính xác; 100 m: bản gần đúng chỉ dùng để so tốc độ ở E7)."""
    t0 = time.perf_counter()
    rp = raptor(lich, tram_di, gio_xuat_phat, ts, tram_den=tram_den)
    so_lieu = {"giay_raptor": time.perf_counter() - t0, "so_lan_tim": 0, "so_nhan": 0}
    if rp.gio_den[tram_den] == VO_CUC:
        return None
    if dn.la_d1 or dn.c is None:
        gio_muon, so_vong = None, None
    else:
        t_sao = int(rp.gio_den[tram_den]) - gio_xuat_phat
        gio_muon = gio_xuat_phat + t_sao + max(dn.noi * t_sao, dn.san_giay)
        k_a = next(k for k in range(rp.so_vong + 1) if rp.tau[k][tram_den] <= gio_muon)
        k_f = next(k for k in range(rp.so_vong + 1) if rp.tau[k][tram_den] == rp.gio_den[tram_den])
        so_vong = max(k_a + dn.c, k_f)
    can = can_duoi_toi_dich(lich, tram_den, ts) if dung_can_duoi else None
    while True:
        so_lieu["so_lan_tim"] += 1
        kq = mcraptor(lich, tram_di, tram_den, gio_xuat_phat, ts, so_vong_toi_da=so_vong, gio_muon_nhat=gio_muon,
                      kc=kc, can_duoi=can, do_phan_giai_w=do_phan_giai_w)
        so_lieu["so_nhan"] += kq.so_nhan
        tap = kq.pareto()
        if not tap:
            return None
        T, S, W = _mang(tap)
        c = chon_phuong_an(T, S, W, dn)
        if gio_muon is None:
            break
        t_sao = int(T[c["F"]])
        du_gio = gio_muon >= gio_xuat_phat + t_sao + max(dn.noi * t_sao, dn.san_giay)
        du_vong = so_vong >= max(int(S[c["A"]]) + dn.c, int(S[c["F"]]))
        if du_gio and du_vong:
            break
        gio_muon = max(gio_muon, gio_xuat_phat + t_sao + max(dn.noi * t_sao, dn.san_giay))
        so_vong = max(so_vong, int(S[c["A"]]) + dn.c, int(S[c["F"]]))
    so_lieu["giay_tong"] = time.perf_counter() - t0
    kq_ra = {ten: {"T": int(T[i]), "S": int(S[i]), "W": float(W[i]), "cac_chang": kq.hanh_trinh(tap[i][3])}
             for ten, i in c.items()}
    kq_ra["so_lieu"] = so_lieu
    return kq_ra
