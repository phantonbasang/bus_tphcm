"""Hành trình đại diện của một giá trị Pareto theo quy tắc hòa của giao thức (giao_thuc_v2.json, mo_hinh.khi_bang_nhau).

Quy tắc: trong các hành trình bằng nhau trên cả (T, K, W), giữ hành trình có dãy mã tuyến (route_id của các chặng xe,
theo thứ tự đi) nhỏ hơn theo thứ tự từ điển (so chuỗi ký tự). McRAPTOR chỉ trả một hành trình cho mỗi giá trị (hành trình
tìm thấy trước) và bỏ các nhãn bị trội ở trạm giữa đường, trong khi nhiều hành trình hòa đi qua chính các nhãn đó
(ví dụ đi tuyến khác tới trạm chuyển muộn hơn nhưng vẫn kịp cùng chuyến kế). Vì vậy tìm riêng ở đây, không sửa McRAPTOR.

Cách tìm: tìm theo chiều sâu mọi hành trình của mô hình (như vet_can.py: đi bộ tới trạm trong bán kính, không hai chặng
đi bộ liền nhau, lên mọi chuyến còn kịp với đệm, xuống ở mọi vị trí cho xuống; áp quy tắc quay đầu như McRAPTOR) có đúng
số chuyến, tới đích đúng giờ g + T và đúng W mét. Ở mỗi bước, các chặng xe kế tiếp (kể cả qua một chặng đi bộ) được thử
theo mã tuyến tăng dần, nên hành trình đầu tiên tìm được có dãy mã tuyến nhỏ nhất. Cùng dãy mã tuyến thì theo giờ lên sớm
hơn, rồi vị trí xuống, rồi trạm đi bộ (tất định). Cắt tỉa không làm mất hành trình: giờ + cận dưới tới đích > g + T, đi
bộ > W, số chuyến > K + 1; nhớ các trạng thái đã thử mà thất bại.
Có ngân sách số nút; vượt thì trả None và người gọi giữ hành trình của McRAPTOR (đếm và báo số ca).
"""
from __future__ import annotations

import numpy as np

from src.dinh_tuyen.mo_hinh import BangKhoangCach, ThamSo, giay_di_bo
from src.dinh_tuyen.quay_dau import BO, CHI_XUONG_TAI_Q, xet_quay_dau

NGAN_SACH_NUT = 200_000


class VuotNganSach(Exception):
    pass


def _canh_di_bo(lich, ts: ThamSo):
    """Các cạnh đi bộ (x → z, giây) trong bán kính; dùng chung bộ nhớ đệm của raptor.canh_di_bo."""
    from src.dinh_tuyen.raptor import canh_di_bo
    tu, toi, giay = canh_di_bo(lich, ts)
    return tu.astype(np.int64), toi, np.asarray(giay, dtype=np.int64)


def moc_muon_nhat(lich, tram_den: int, han_chot: int, so_chuyen: int, ts: ThamSo):
    """Tìm ngược từ đích: giờ muộn nhất có mặt tại mỗi trạm mà còn tới đích trước han_chot với ≤ j chuyến nữa.

    Trả về (B, P, A), mỗi cái là danh sách theo j = 0..so_chuyen của mảng theo trạm:
    B[j][x] = muộn nhất có mặt tại x rồi lên xe ngay tại x (chặng trước là đi bộ, không đi bộ tiếp được);
    P[j][x] = muộn nhất có mặt tại x khi còn được đi bộ một chặng (vừa xuống xe hoặc ở trạm đi);
    A[j][x] = muộn nhất xuống xe tại x khi còn j chuyến nữa (= P[j][x]).
    Bỏ qua quy tắc quay đầu và giới hạn W nên chỉ nới rộng (cận đúng chiều để cắt tỉa không mất hành trình).
    """
    am = np.int64(-(1 << 40))
    n = lich.so_tram
    dem = ts.dem_len_xe
    tu, toi, giay = _canh_di_bo(lich, ts)

    def qua_di_bo(B):
        """P[x] = max(B[x], max_z B[z] − giây(x, z))."""
        P = B.copy()
        np.maximum.at(P, tu, B[toi] - giay)
        return P

    B0 = np.full(n, am)
    B0[tram_den] = han_chot           # "có mặt tại đích" coi như đã tới (không lên xe nữa)
    P0 = qua_di_bo(B0)
    B, P = [B0], [P0]
    for j in range(1, so_chuyen + 1):
        A = P[j - 1]
        Bj = B[j - 1].copy()
        for r in range(lich.so_tuyen):
            ds = lich.tuyen_tram[r]
            den = lich.gio_den[r]
            xuong_duoc = den <= A[ds][None, :]
            xuong_duoc &= lich.tuyen_xuong[r][None, :]
            # có vị trí xuống w > v: OR dồn từ cuối, lệch một vị trí
            sau = np.zeros_like(xuong_duoc)
            sau[:, :-1] = np.logical_or.accumulate(xuong_duoc[:, ::-1], axis=1)[:, ::-1][:, 1:]
            sau &= lich.tuyen_len[r][None, :]
            if not sau.any():
                continue
            gia = np.where(sau, lich.gio_di[r] - dem, am).max(axis=0)
            np.maximum.at(Bj, ds, gia)
        B.append(Bj)
        P.append(qua_di_bo(Bj))
    return B, P


def khoa_tuyen(lich, cac_chang: list) -> tuple:
    """Dãy mã tuyến (route_id) của các chặng xe theo thứ tự đi."""
    return tuple(str(lich.tuyen_route_id[c["tuyen"]]) for c in cac_chang if c["loai"] == "xe")


def dai_dien(lich, kc: BangKhoangCach, tram_di: int, tram_den: int, gio_xuat_phat: int, T: int, so_chuyen: int, W: int,
             ts: ThamSo, can_duoi, ngan_sach: int = NGAN_SACH_NUT) -> list | None:
    """Hành trình có dãy mã tuyến nhỏ nhất trong các hành trình có đúng (T, số chuyến, W); None nếu vượt ngân sách."""
    han_chot = gio_xuat_phat + T
    dem = ts.dem_len_xe
    cd = can_duoi
    B, P = moc_muon_nhat(lich, tram_den, han_chot, so_chuyen, ts)
    ke_bo = {}
    that_bai = set()
    dem_nut = [0]

    def tram_ke(p):
        if p not in ke_bo:
            tt = lich.di_bo_met[p] <= ts.ban_kinh_di_bo
            met = lich.di_bo_met[p][tt]
            ke_bo[p] = list(zip(lich.di_bo_tram[p][tt].tolist(), [int(x) for x in met.tolist()],
                                giay_di_bo(met, ts).tolist()))
        return ke_bo[p]

    def ket_thuc(p, t, m, vua_bo):
        """Hết chuyến: tới đích đúng giờ, đúng W (tại chỗ, hoặc đi bộ một chặng nếu chưa vừa đi bộ)."""
        if p == tram_den:
            return [] if (t == han_chot and m == W) else None
        if vua_bo:
            return None
        for q, met, giay in tram_ke(p):
            if q == tram_den and t + giay == han_chot and m + met == W:
                return [{"loai": "bo", "tu": p, "den": q, "gio_bat_dau": t, "gio_ket_thuc": t + giay}]
        return None

    def ung_vien(p, t, n, m, xe, d_ij, bo_truoc):
        """Các chặng xe có thể lên tại p (đang có mặt lúc t): (mã tuyến, giờ lên, vị trí xuống, ..., chặng)."""
        ra = []
        con_lai = so_chuyen - n - 1
        for r, v in lich.tram_tuyen[p].tolist():
            ds = lich.tuyen_tram[r]
            if v >= len(ds) - 1 or not lich.tuyen_len[r][v]:
                continue
            cot_di, bang_den = lich.gio_di[r][:, v], lich.gio_den[r]
            R = str(lich.tuyen_route_id[r])
            for c in range(int(np.searchsorted(cot_di, t + dem, side="left")), len(cot_di)):
                han = None
                kq = xet_quay_dau(lich, ts, kc, xe, d_ij, r, v, c)
                if kq == BO:
                    continue
                if kq == CHI_XUONG_TAI_Q:
                    han = v + 1
                co_w = False
                for w in range(v + 1, len(ds)):
                    if han is not None and w != han:
                        continue
                    if not lich.tuyen_xuong[r][w]:
                        continue
                    toi, s_w = int(bang_den[c, w]), int(ds[w])
                    if toi + cd[s_w] > han_chot or toi > P[con_lai][s_w]:
                        continue
                    co_w = True
                    if con_lai == 0 and s_w != tram_den and toi + _giay_toi_dich(s_w) > han_chot:
                        continue
                    ra.append((R, int(cot_di[c]), w, bo_truoc[0] if bo_truoc else -1,
                               {"loai": "xe", "tuyen": int(r), "chuyen": int(c), "vi_tri_len": int(v), "vi_tri_xuong": int(w),
                                "gio_len": int(cot_di[c]), "gio_xuong": toi}, bo_truoc, s_w))
                if not co_w and han is None:
                    break          # FIFO: chuyến sau tới mọi vị trí muộn hơn
        return ra

    def _giay_toi_dich(s):
        if s == tram_den:
            return 0
        for q, _, giay in tram_ke(s):
            if q == tram_den:
                return giay
        return 1 << 40

    def tim(p, t, n, m, xe, d_ij, vua_bo):
        """Phần còn lại của hành trình từ trạng thái (p, t, n chuyến, m mét); None nếu không có."""
        dem_nut[0] += 1
        if dem_nut[0] > ngan_sach:
            raise VuotNganSach
        if n == so_chuyen:
            return ket_thuc(p, t, m, vua_bo)
        con = so_chuyen - n
        if p == tram_den or t + cd[p] > han_chot or m > W or t > (B[con][p] if vua_bo else P[con][p]):
            return None
        khoa = (p, t, n, m, xe, d_ij, vua_bo)
        if khoa in that_bai:
            return None
        cac = ung_vien(p, t, n, m, xe, d_ij, None)
        if not vua_bo:
            for q, met, giay in tram_ke(p):
                if q != tram_den and m + met <= W and t + giay + cd[q] <= han_chot and t + giay <= B[so_chuyen - n][q]:
                    bo = (q, {"loai": "bo", "tu": p, "den": q, "gio_bat_dau": t, "gio_ket_thuc": t + giay}, met)
                    cac += ung_vien(q, t + giay, n, m + met, xe, met if xe is not None else 0.0, bo)
        cac.sort(key=lambda x: (x[0], x[1], x[2], x[3]))
        for R, _, w, _, chang, bo_truoc, s_w in cac:
            m2 = m + (bo_truoc[2] if bo_truoc else 0)
            sau = tim(s_w, chang["gio_xuong"], n + 1, m2, (chang["tuyen"], chang["chuyen"], chang["vi_tri_len"], w), 0.0, False)
            if sau is not None:
                return ([bo_truoc[1]] if bo_truoc else []) + [chang] + sau
        that_bai.add(khoa)
        return None

    try:
        if so_chuyen == 0:
            return ket_thuc(tram_di, gio_xuat_phat, 0, False)
        return tim(tram_di, gio_xuat_phat, 0, 0, None, 0.0, False)
    except VuotNganSach:
        return None
