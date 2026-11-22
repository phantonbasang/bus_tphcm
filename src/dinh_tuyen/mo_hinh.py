"""Mô hình hành trình dùng chung (giao thức v2, mục 4): tham số, giờ đi bộ, khoảng cách giữa trạm.

Quy ước:
- Giờ là số giây tính từ 0 giờ của ngày đang xét.
- Hành trình là dãy chặng xen kẽ đi xe, đi bộ; không có hai chặng đi bộ liền nhau.
- Lên xe tại một trạm: phải có mặt trước giờ xe chạy ít nhất `dem_len_xe` giây.
- Chặng đi bộ giữa hai trạm: d ≤ `ban_kinh_di_bo` mét theo đường phố (Brief A1, Mệnh đề 1).
- Quy tắc quay đầu, tham số `quay_dau` (quyết định 20/11/2026, giao_thuc/nhat_ky_thay_doi.md):
  "mo_rong_an_toan"  : MẶC ĐỊNH. Quy tắc U-turn mở rộng sáu điều kiện (bốn điều kiện mục 12.4, cộng trạm p cho xuống
                       trên t, trạm q cho lên trên u); khi đủ điều kiện vẫn cho xuống tại q, chỉ cấm xuống sau q;
  "tat"              : không xét (mô hình gốc, dùng cho phép kiểm 17 và độ nhạy E5 cấu hình 12);
  "mo_rong"          : chỉ bốn điều kiện mục 12.4; giữ để tái tạo phép kiểm cài đặt, không dùng cho thực nghiệm.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

CAC_CHE_DO_QUAY_DAU = ("tat", "mo_rong", "mo_rong_an_toan")
SO_VONG_CHOT_AN_TOAN = 30   # giao thức v2, mục 12.2


@dataclass(frozen=True)
class ThamSo:
    """Tham số của mô hình hành trình (giá trị gốc theo giao thức v2, mục 4)."""
    toc_do_di_bo: float = 1.33     # m/s
    ban_kinh_di_bo: float = 500.0  # m, một chặng đi bộ giữa hai chuyến
    dem_len_xe: int = 120          # s
    quay_dau: str = "mo_rong_an_toan"   # chốt 20/11/2026 (nhat_ky_thay_doi.md)

    def __post_init__(self):
        if self.quay_dau not in CAC_CHE_DO_QUAY_DAU:
            raise ValueError(f"quay_dau phải thuộc {CAC_CHE_DO_QUAY_DAU}")


def giay_di_bo(met, tham_so: ThamSo):
    """Số giây đi bộ một quãng (làm tròn lên), như bản cũ."""
    return np.ceil(np.asarray(met, dtype=np.float64) / tham_so.toc_do_di_bo).astype(np.int64)


class BangKhoangCach:
    """Tra nhanh quãng đi bộ đường phố d(a, b) giữa hai trạm (chỉ số trạm của lịch); inf nếu > bán kính đã lưu."""

    def __init__(self, lich):
        self._ke = [dict(zip(t.tolist(), m.tolist())) for t, m in zip(lich.di_bo_tram, lich.di_bo_met)]

    def d(self, a: int, b: int) -> float:
        """d(a, a) = 0; còn lại tra bảng đi bộ của lịch."""
        if a == b:
            return 0.0
        return self._ke[a].get(b, float("inf"))


VO_CUC = np.iinfo(np.int32).max


def met_di_bo(lich, a: int, b: int) -> float:
    """Quãng đi bộ giữa hai trạm theo bảng đi bộ của lịch (inf nếu không có trong bảng)."""
    vi_tri = np.nonzero(lich.di_bo_tram[a] == b)[0]
    return float(lich.di_bo_met[a][vi_tri[0]]) if len(vi_tri) else float("inf")


def tinh_tieu_chi(lich, cac_chang: list, gio_xuat_phat: int) -> tuple[int, int, float]:
    """Tính lại (T, số chuyến xe, W) của một hành trình chỉ từ danh sách chặng (Brief A2), độc lập với thuật toán.

    T = giờ tới − giờ xuất phát (gồm chờ ở trạm đầu); số chuyến xe = số chặng xe (K của đặc tả = số chuyến − 1);
    W = tổng mét đi bộ theo bảng đi bộ đường phố.
    """
    gio = gio_xuat_phat
    so_xe, w = 0, 0.0
    for c in cac_chang:
        if c["loai"] == "xe":
            so_xe += 1
            gio = c["gio_xuong"]
        else:
            w += met_di_bo(lich, c["tu"], c["den"])
            gio = c["gio_ket_thuc"]
    return int(gio - gio_xuat_phat), so_xe, w


def kiem_hanh_trinh(lich, cac_chang: list, tram_di: int, gio_xuat_phat: int, tram_den: int, gio_den: int,
                    ts: ThamSo) -> list[str]:
    """Kiểm một hành trình có đi được theo lịch không (phép kiểm 5). Trả về danh sách lỗi (rỗng là hợp lệ).

    Chỉ đối chiếu từng chặng với lịch chạy, không dùng kết quả trung gian của thuật toán nào.
    """
    loi = []
    tram, gio, vua_di_bo = tram_di, gio_xuat_phat, False
    for so, c in enumerate(cac_chang):
        if c["loai"] == "xe":
            r, ch, v, w = c["tuyen"], c["chuyen"], c["vi_tri_len"], c["vi_tri_xuong"]
            if lich.tuyen_tram[r][v] != tram:
                loi.append(f"chặng {so}: trạm lên không phải trạm đang đứng")
            if not v < w:
                loi.append(f"chặng {so}: xuống trước khi lên")
            if not lich.tuyen_len[r][v]:
                loi.append(f"chặng {so}: trạm không cho lên xe")
            if not lich.tuyen_xuong[r][w]:
                loi.append(f"chặng {so}: trạm không cho xuống xe")
            if lich.gio_di[r][ch, v] != c["gio_len"] or lich.gio_den[r][ch, w] != c["gio_xuong"]:
                loi.append(f"chặng {so}: giờ không khớp lịch chạy")
            if c["gio_len"] < gio + ts.dem_len_xe:
                loi.append(f"chặng {so}: không kịp lên xe (thiếu đệm)")
            tram, gio, vua_di_bo = int(lich.tuyen_tram[r][w]), int(c["gio_xuong"]), False
        else:
            if vua_di_bo:
                loi.append(f"chặng {so}: hai chặng đi bộ liền nhau")
            if c["tu"] != tram:
                loi.append(f"chặng {so}: điểm bắt đầu đi bộ không phải trạm đang đứng")
            met = met_di_bo(lich, tram, c["den"])
            if met > ts.ban_kinh_di_bo:
                loi.append(f"chặng {so}: không có đường đi bộ trong bán kính")
            elif c["gio_bat_dau"] != gio or c["gio_ket_thuc"] != gio + int(giay_di_bo(met, ts)):
                loi.append(f"chặng {so}: giờ đi bộ không khớp")
            tram, gio, vua_di_bo = int(c["den"]), int(c["gio_ket_thuc"]), True
    if tram != tram_den:
        loi.append("hành trình không kết thúc ở trạm đến")
    if gio != gio_den:
        loi.append("giờ kết thúc khác giờ đến thuật toán báo")
    return loi
