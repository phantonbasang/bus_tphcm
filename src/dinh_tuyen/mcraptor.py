"""McRAPTOR ba tiêu chí (T, K, W): giờ đến, số chuyến xe, quãng đi bộ.

Chuyển từ bản cũ (F:\\Luan van new\\src\\timduong\\mcraptor.py). Khác bản cũ:
- Bỏ quy tắc quay đầu cũ (Sửa đổi 03, 04), thay bằng quy tắc U-turn mở rộng (giao thức v2, mục 12.4; quay_dau.py).
- Số vòng (mục 12.2): mặc định chạy đến khi hội tụ (vòng không còn nhãn mới); chạm chốt an toàn 30 vòng thì báo lỗi.
  Truyền so_vong_toi_da = số nguyên để chạy như bản cũ (dừng ở vòng đó, không báo lỗi).
- Bỏ tùy chọn làm tròn quãng đi bộ khi so nhãn (bản gần đúng): tập Pareto dùng W chính xác (Brief A3).

Mỗi trạm giữ "túi" nhãn (giờ, quãng đi bộ) không trội nhau; số chuyến là số vòng. Cắt tỉa không làm mất hành trình Pareto:
nhãn bị một nhãn khác ở trạm (đến không muộn hơn, đi bộ không nhiều hơn) trội thì bỏ; nhãn bị một hành trình đã tới đích
trội thì bỏ. Mỗi nhãn mang thêm chặng xe cuối (r, c, v_len, i) và quãng đi bộ từ trạm xuống tới trạm hiện tại,
chỉ để xét quy tắc quay đầu; thông tin này không tham gia so trội ở trạm (lý do: mục 12.4, Mệnh đề 3, trội có tính bắc cầu).
Trong túi của tuyến, phần tử có hạn chế "chỉ xuống tại vị trí x" chỉ trội phần tử cùng hạn chế; phần tử không hạn chế
trội cả hai loại.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from src.dinh_tuyen.mo_hinh import SO_VONG_CHOT_AN_TOAN, BangKhoangCach, ThamSo, giay_di_bo
from src.dinh_tuyen.quay_dau import BO, CHI_XUONG_TAI_Q, xet_quay_dau


def bi_troi(tui, gio, met):
    """Có nhãn trong túi không tệ hơn (gio, met)."""
    return any(g <= gio and m <= met for g, m in tui)


def them_vao_tui(tui, gio, met):
    """Thêm nhãn và bỏ các nhãn bị nó trội (người gọi đã kiểm nhãn mới không bị trội)."""
    tui[:] = [(g, m) for g, m in tui if not (gio <= g and met <= m)]
    tui.append((gio, met))


@dataclass
class KetQuaMcRaptor:
    """Kết quả một truy vấn."""
    tram_di: int
    tram_den: int
    gio_xuat_phat: int
    nhan_dich: list      # (giờ đến, số chuyến, mét đi bộ, mã nhãn)
    cha: list            # cha[mã nhãn] = (chặng, mã nhãn trước) hoặc None
    so_vong: int
    so_lan_xet_tuyen: int
    so_nhan: int
    so_lan_bo_quay_dau: int
    so_lan_han_che_quay_dau: int

    def pareto(self):
        """Tập Pareto tại trạm đến: (T giây, K, W mét, mã nhãn), xếp theo K rồi T."""
        return sorted(((g - self.gio_xuat_phat, k, m, i) for g, k, m, i in self.nhan_dich), key=lambda x: (x[1], x[0]))

    def gia_tri(self, do_phan_giai_w: float = 1.0) -> set:
        """Tập giá trị (T, số chuyến, W làm tròn theo độ phân giải, mét) của tập Pareto, để so giữa các lần chạy."""
        return {(t, k, round(w / do_phan_giai_w) * do_phan_giai_w) for t, k, w, _ in self.pareto()}

    def hanh_trinh(self, ma_nhan):
        """Dãy chặng của hành trình ứng với một nhãn ở trạm đến."""
        cac_chang = []
        while self.cha[ma_nhan] is not None:
            chang, ma_nhan = self.cha[ma_nhan]
            cac_chang.append(chang)
        return cac_chang[::-1]


def mcraptor(lich, tram_di: int, tram_den: int, gio_xuat_phat: int, ts: ThamSo, so_vong_toi_da=None,
             gio_muon_nhat=None, kc: BangKhoangCach | None = None, do_phan_giai_w: float | None = 1.0,
             can_duoi=None) -> KetQuaMcRaptor:
    """Tập Pareto (giờ đến, số chuyến, quãng đi bộ) từ tram_di tới tram_den, xuất phát lúc gio_xuat_phat.

    do_phan_giai_w: W được so ở độ phân giải này khi xét trội (mục 4 đặc tả: 1 m); None = so số thực đầy đủ.
    Quãng đi bộ của lịch đã là mét nguyên (A7, nhat_ky_thay_doi.md 21/11/2026) nên W là số nguyên và phép so ở 1 m là
    chính xác; không làm tròn theo bậc 100 m (Brief A3).
    gio_muon_nhat: bỏ nhãn tới muộn hơn mốc này (bản giới hạn của hàm ứng dụng).
    can_duoi: số giây ít nhất từ từng trạm tới đích (can_duoi.py); nhãn cộng cận dưới mà quá mốc hoặc bị đích trội thì bỏ.
    """
    kh = (lambda m: m) if do_phan_giai_w is None else (lambda m: int(round(m / do_phan_giai_w)))
    cd = [0] * lich.so_tram if can_duoi is None else can_duoi
    dem = ts.dem_len_xe
    muon_nhat = float("inf") if gio_muon_nhat is None else gio_muon_nhat
    gioi_han = SO_VONG_CHOT_AN_TOAN if so_vong_toi_da is None else so_vong_toi_da
    if kc is None and ts.quay_dau != "tat":
        kc = BangKhoangCach(lich)
    ke_bo = {}

    def tram_ke(p):
        if p not in ke_bo:
            tt = lich.di_bo_met[p] <= ts.ban_kinh_di_bo
            met = lich.di_bo_met[p][tt]
            ke_bo[p] = list(zip(lich.di_bo_tram[p][tt].tolist(), met.tolist(), giay_di_bo(met, ts).tolist()))
        return ke_bo[p]

    tui_xe = {tram_di: [(gio_xuat_phat, kh(0.0))]}
    tui_moi = {tram_di: [(gio_xuat_phat, kh(0.0))]}
    tui_dich = []
    cha = [None]
    nhan_dich = []
    # nhãn: (giờ, mét, mã nhãn, chặng xe cuối (r, c, v_len, i) hoặc None, mét đi bộ từ trạm xuống tới trạm hiện tại)
    moi_xe = {tram_di: [(gio_xuat_phat, 0.0, 0, None, 0.0)]}
    so_lan_xet_tuyen = so_bo = so_han_che = 0
    k = 0
    while True:
        for gio, met, ma, _, _ in moi_xe.get(tram_den, []):
            if k > 0:
                nhan_dich.append((gio, k, met, ma))
        moi_bo = {}
        for p, cac_nhan in moi_xe.items():
            for q, met_bo, giay_bo in tram_ke(p):
                tui_q = tui_moi.setdefault(q, [])
                for gio, met, ma, xe, _ in cac_nhan:
                    gio2, met2 = gio + giay_bo, met + met_bo
                    som = gio2 + cd[q]
                    if som > muon_nhat or bi_troi(tui_q, gio2, kh(met2)) or bi_troi(tui_dich, som, kh(met2)):
                        continue
                    them_vao_tui(tui_q, gio2, kh(met2))
                    cha.append(({"loai": "bo", "tu": p, "den": q, "gio_bat_dau": gio, "gio_ket_thuc": gio2}, ma))
                    moi_bo.setdefault(q, []).append((gio2, met2, len(cha) - 1, xe, met_bo))
        for p in list(moi_bo):
            con = set(tui_moi[p])
            moi_bo[p] = [nh for nh in moi_bo[p] if (nh[0], kh(nh[1])) in con]
        for gio, met, ma, _, _ in moi_bo.get(tram_den, []):
            nhan_dich.append((gio, k, met, ma))
            if not bi_troi(tui_dich, gio, kh(met)):
                them_vao_tui(tui_dich, gio, kh(met))
        for gio, met, ma, _, _ in moi_xe.get(tram_den, []):
            if k > 0 and not bi_troi(tui_dich, gio, kh(met)):
                them_vao_tui(tui_dich, gio, kh(met))

        len_xe = {}
        for nguon in (moi_xe, moi_bo):
            for p, cac_nhan in nguon.items():
                con_lai = [nh for nh in cac_nhan if not bi_troi(tui_dich, nh[0] + cd[p], kh(nh[1]))]
                if con_lai and p != tram_den:
                    len_xe.setdefault(p, []).extend(con_lai)
        if not len_xe:
            break
        if k == gioi_han:
            if so_vong_toi_da is None:
                raise RuntimeError(f"McRAPTOR chạm chốt an toàn {SO_VONG_CHOT_AN_TOAN} vòng: lỗi code (giao thức v2, 12.2)")
            break

        vi_tri_dau = {}
        for p in len_xe:
            for r, v in lich.tram_tuyen[p].tolist():
                if v < vi_tri_dau.get(r, 1 << 30):
                    vi_tri_dau[r] = v
        k += 1
        moi_xe = {}
        for r, v_dau in vi_tri_dau.items():
            cac_tram = lich.tuyen_tram[r].tolist()
            bang_di, bang_den = lich.gio_di[r], lich.gio_den[r]
            so_chuyen = bang_di.shape[0]
            duoc_len, duoc_xuong = lich.tuyen_len[r], lich.tuyen_xuong[r]
            tui_tuyen = []      # (chuyến, mét, mã nhãn lúc lên, vị trí lên, hạn chế: None hoặc vị trí duy nhất được xuống)
            so_lan_xet_tuyen += 1
            for v in range(v_dau, len(cac_tram)):
                p = cac_tram[v]
                if tui_tuyen and duoc_xuong[v]:
                    for c, met, ma_len, v_len, han in tui_tuyen:
                        if han is not None and han != v:
                            continue
                        gio = int(bang_den[c, v])
                        tui_p = tui_xe.setdefault(p, [])
                        som = gio + cd[p]
                        if som > muon_nhat or bi_troi(tui_p, gio, kh(met)) or bi_troi(tui_dich, som, kh(met)):
                            continue
                        them_vao_tui(tui_p, gio, kh(met))
                        tui_chung = tui_moi.setdefault(p, [])
                        if not bi_troi(tui_chung, gio, kh(met)):
                            them_vao_tui(tui_chung, gio, kh(met))
                        cha.append(({"loai": "xe", "tuyen": r, "chuyen": c, "vi_tri_len": v_len, "vi_tri_xuong": v,
                                     "gio_len": int(bang_di[c, v_len]), "gio_xuong": gio}, ma_len))
                        moi_xe.setdefault(p, []).append((gio, met, len(cha) - 1, (r, c, v_len, v), 0.0))
                if p in len_xe and duoc_len[v] and v < len(cac_tram) - 1:
                    cot_di = bang_di[:, v]
                    for gio, met, ma, xe, d_ij in len_xe[p]:
                        c = int(np.searchsorted(cot_di, gio + dem, side="left"))
                        if c == so_chuyen:
                            continue
                        han = None
                        kq = xet_quay_dau(lich, ts, kc, xe, d_ij, r, v, c)
                        if kq == BO:
                            so_bo += 1
                            continue
                        if kq == CHI_XUONG_TAI_Q:
                            so_han_che += 1
                            han = v + 1
                        if any(c2 <= c and kh(m2) <= kh(met) and (h2 is None or h2 == han) for c2, m2, _, _, h2 in tui_tuyen):
                            continue
                        tui_tuyen = [x for x in tui_tuyen
                                     if not (c <= x[0] and kh(met) <= kh(x[1]) and (han is None or x[4] == han))]
                        tui_tuyen.append((c, met, ma, v, han))
        for p in list(moi_xe):
            con = set(tui_xe[p])
            moi_xe[p] = [nh for nh in moi_xe[p] if (nh[0], kh(nh[1])) in con]

    giu = []
    for gio, sc, met, ma in nhan_dich:
        w = kh(met)
        if not any((g2 <= gio and k2 <= sc and kh(m2) <= w) and (g2, k2, kh(m2)) != (gio, sc, w)
                   for g2, k2, m2, _ in nhan_dich):
            if not any((x[0], x[1], kh(x[2])) == (gio, sc, w) for x in giu):
                giu.append((gio, sc, met, ma))
    return KetQuaMcRaptor(tram_di, tram_den, gio_xuat_phat, giu, cha, k, so_lan_xet_tuyen, len(cha), so_bo, so_han_che)
