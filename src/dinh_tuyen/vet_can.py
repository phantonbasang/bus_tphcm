"""Liệt kê vét cạn mọi hành trình trên mạng nhỏ (đáp án chắc chắn đúng cho phép kiểm 16).

Không dùng ý tưởng nào của McRAPTOR hay Dijkstra (không so trội, không dựa vào FIFO): từ trạng thái (trạm, giờ, số chuyến,
mét đi bộ, vừa đi bộ hay chưa) thử mọi bước hợp lệ của mô hình:
- đi bộ tới mọi trạm trong bán kính (nếu chưa vừa đi bộ);
- lên mọi chuyến còn kịp (có mặt trước giờ chạy ít nhất đệm giây) ở mọi tuyến qua trạm cho lên, xuống ở mọi vị trí sau
  cho xuống.
Chỉ gộp các trạng thái giống hệt nhau (cùng tương lai nên không làm mất hành trình). Dừng khi tới đích hoặc đủ số chuyến tối đa.
Tập Pareto được lọc ở cuối từ mọi giá trị (T, số chuyến, W) đã gặp ở đích.
"""
from __future__ import annotations

from src.dinh_tuyen.mo_hinh import ThamSo, giay_di_bo


def loc_pareto(gia_tri) -> list:
    """Bỏ giá trị bị trội và trùng."""
    s = set(gia_tri)
    return sorted(x for x in s if not any(y != x and y[0] <= x[0] and y[1] <= x[1] and y[2] <= x[2] for y in s))


def lam_tron_pareto(gia_tri, do_phan_giai_w: float = 1.0) -> list:
    """Làm tròn W theo độ phân giải rồi lọc Pareto (để so với thuật toán so W ở độ phân giải đó)."""
    return loc_pareto((t, k, round(w / do_phan_giai_w) * do_phan_giai_w) for t, k, w in gia_tri)


def vet_can(lich, tram_di: int, tram_den: int, gio_xuat_phat: int, ts: ThamSo, so_chuyen_toi_da: int = 4) -> list:
    """Tập giá trị Pareto (T, số chuyến, W chính xác) của mọi hành trình có tối đa so_chuyen_toi_da chuyến xe."""
    da_gap = set()
    tai_dich = []
    ngan_xep = [(tram_di, gio_xuat_phat, 0, 0.0, False, False)]   # (trạm, giờ, số chuyến, mét, vừa đi bộ, đã đi chặng nào)
    while ngan_xep:
        tram, gio, k, met, vua_bo, da_di = ngan_xep.pop()
        khoa = (tram, gio, k, round(met, 6), vua_bo)
        if khoa in da_gap:
            continue
        da_gap.add(khoa)
        if tram == tram_den and da_di:
            tai_dich.append((gio - gio_xuat_phat, k, met))
            continue
        if not vua_bo:
            for ke, m in zip(lich.di_bo_tram[tram].tolist(), lich.di_bo_met[tram].tolist()):
                if m <= ts.ban_kinh_di_bo:
                    ngan_xep.append((ke, gio + int(giay_di_bo(m, ts)), k, met + m, True, True))
        if k == so_chuyen_toi_da:
            continue
        for r, v in lich.tram_tuyen[tram].tolist():
            ds = lich.tuyen_tram[r]
            if v == len(ds) - 1 or not lich.tuyen_len[r][v]:
                continue
            for c in range(lich.gio_di[r].shape[0]):
                if lich.gio_di[r][c, v] < gio + ts.dem_len_xe:
                    continue
                for w in range(v + 1, len(ds)):
                    if lich.tuyen_xuong[r][w]:
                        ngan_xep.append((int(ds[w]), int(lich.gio_den[r][c, w]), k + 1, met, False, True))
    return loc_pareto(tai_dich)
