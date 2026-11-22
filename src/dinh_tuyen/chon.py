"""Chọn ba phương án F, A, B từ tập Pareto theo định nghĩa của đặc tả giao thức bản 2 (mục 5.1, 5.2, 12.3).

Ký hiệu trên tập Pareto P: T (giây), K (số lần chuyển = số chuyến xe − 1), W (mét).
- T* = min T trên P. Ω = {j ∈ P : T(j) ≤ T* + max(nới · T*, sàn)}.
- F = lexmin(T, K, W) trên P;  A = lexmin(K, T, W) trên Ω.
- Tập ứng viên của B: U = {j ∈ Ω : K(j) ≤ K(A) + c} (c = None: không giới hạn).
- B0 = lexmin(⌊W/h⌋, T, K, W);  B1 = lexmin(⌊W/h⌋, K, T, W);
  B2: W_min = min W trên U; trong {j ∈ U : W ≤ W_min + h}: lexmin(K, T, W).
- h = None ("không làm tròn"): dùng W chính xác tới mét, tức h = 1 m.
- D1 (định nghĩa thuần túy): A = lexmin(K, T, W) trên P, B = lexmin(W, K, T) trên P.
Hàm nhận K là số chuyến xe hoặc số lần chuyển đều được: lệch một hằng số không đổi thứ tự từ điển.
P đã bỏ trùng giá trị (T, K, W) nên không có hai phần tử bằng nhau trên cả ba tiêu chí; quy tắc "mã tuyến nhỏ hơn"
khi bằng nhau áp ở bước lấy hành trình đại diện, không ở bước chọn giá trị.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class DinhNghia:
    """Một định nghĩa trong lưới (mục 5.2). noi = None là D1 (định nghĩa thuần túy, không có Ω, c, h)."""
    noi: float | None = 0.25
    san_giay: int = 900
    h: float | None = 100.0
    c: int | None = 2
    phan_xu: str = "B1"

    def __post_init__(self):
        if self.phan_xu not in ("B0", "B1", "B2"):
            raise ValueError("phan_xu phải là B0, B1 hoặc B2")

    @property
    def la_d1(self) -> bool:
        """True nếu là định nghĩa thuần túy D1."""
        return self.noi is None


D1 = DinhNghia(noi=None, h=None, c=None, phan_xu="B1")


def lexmin(cac_cot: list, trong: np.ndarray) -> int:
    """Chỉ số nhỏ nhất theo thứ tự từ điển của các cột (cột đầu quan trọng nhất), chỉ xét phần tử có trong[i] = True."""
    chi_so = np.nonzero(trong)[0]
    if len(chi_so) == 0:
        return -1
    thu_tu = np.lexsort(tuple(np.asarray(c)[chi_so] for c in reversed(cac_cot)))
    return int(chi_so[thu_tu[0]])


def omega(T: np.ndarray, dn: DinhNghia) -> np.ndarray:
    """Mặt nạ của tập Ω (toàn P nếu D1)."""
    T = np.asarray(T)
    if dn.la_d1:
        return np.ones(len(T), bool)
    t_sao = T.min()
    return T <= t_sao + max(dn.noi * t_sao, dn.san_giay)


def chon_phuong_an(T, K, W, dn: DinhNghia) -> dict[str, int]:
    """Chỉ số của F, A, B trong các mảng T, K, W (cùng độ dài, là tập Pareto)."""
    T, K, W = np.asarray(T), np.asarray(K), np.asarray(W, dtype=np.float64)
    tat_ca = np.ones(len(T), bool)
    f = lexmin([T, K, W], tat_ca)
    if dn.la_d1:
        return {"F": f, "A": lexmin([K, T, W], tat_ca), "B": lexmin([W, K, T], tat_ca)}
    om = omega(T, dn)
    a = lexmin([K, T, W], om)
    u = om if dn.c is None else om & (K <= K[a] + dn.c)
    h = 1.0 if dn.h is None else float(dn.h)
    bac = np.floor(W / h)
    if dn.phan_xu == "B0":
        b = lexmin([bac, T, K, W], u)
    elif dn.phan_xu == "B1":
        b = lexmin([bac, K, T, W], u)
    else:
        w_min = W[u].min()
        b = lexmin([K, T, W], u & (W <= w_min + h))
    return {"F": f, "A": a, "B": b}
