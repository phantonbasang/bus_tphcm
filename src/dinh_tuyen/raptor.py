"""RAPTOR: giờ đến sớm nhất theo từng số chuyến xe (Delling, Pajor & Werneck 2015).

Sau vòng k, tau[k][p] là giờ đến sớm nhất tại trạm p khi đi tối đa k chuyến xe. Dãy tau[1][p], tau[2][p], ... cho tập
Pareto theo (giờ đến, số chuyến xe). Cùng mô hình với các thuật toán khác (mo_hinh.py): đệm lên xe, không đi bộ hai chặng
liền nhau. Quét một tuyến dựa vào FIFO của route pattern (đã bảo đảm ở A7). RAPTOR giải mô hình gốc, không xét quy tắc
quay đầu; vì quy tắc quay đầu không làm đổi tập Pareto (phép kiểm 17), kết quả của RAPTOR vẫn là T* đúng.
Chuyển từ bản cũ, giữ nguyên cách tính.
"""
from dataclasses import dataclass

import numpy as np

from src.dinh_tuyen.mo_hinh import SO_VONG_CHOT_AN_TOAN, VO_CUC, giay_di_bo

_BO_NHO_CANH = {}


def canh_di_bo(lich, tham_so):
    """Mọi cạnh đi bộ trong bán kính cho phép, dạng ba mảng (từ, tới, số giây). Tính một lần cho mỗi bộ tham số."""
    khoa = (id(lich), tham_so.ban_kinh_di_bo, tham_so.toc_do_di_bo)
    # Giữ cả đối tượng lịch và kiểm đúng đối tượng: id của một lịch đã giải phóng có thể được cấp lại cho lịch khác
    if khoa not in _BO_NHO_CANH or _BO_NHO_CANH[khoa][0] is not lich:
        tu = np.repeat(np.arange(lich.so_tram), [len(t) for t in lich.di_bo_tram])
        toi = np.concatenate(lich.di_bo_tram)
        met = np.concatenate(lich.di_bo_met)
        giu = met <= tham_so.ban_kinh_di_bo
        _BO_NHO_CANH[khoa] = (lich, tu[giu], toi[giu].astype(np.int64), giay_di_bo(met[giu], tham_so))
    return _BO_NHO_CANH[khoa][1:]


@dataclass
class KetQuaRaptor:
    lich: object
    tram_di: int
    gio_xuat_phat: int
    dem_len_xe: int
    tau: list          # tau[k][p]: giờ đến sớm nhất tại p với tối đa k chuyến xe
    den_xe: list       # den_xe[k][p]: giờ xuống xe tại p ở vòng k (VO_CUC nếu vòng k không cải thiện)
    cha_xe: list       # cha_xe[k][p] = (tuyến, chuyến, vị trí xuống) của lần xuống xe đó
    cha_bo: list       # cha_bo[k][p]: trạm bắt đầu chặng đi bộ tới p ở vòng k (-1 nếu không có)
    so_lan_xet_tuyen: int

    @property
    def so_vong(self):
        return len(self.tau) - 1

    @property
    def gio_den(self):
        """Giờ đến sớm nhất tại từng trạm, không giới hạn số chuyến."""
        return self.tau[-1]

    def pareto(self, tram_den):
        """Các cặp (số chuyến xe, giờ đến) không bị trội tại tram_den, xếp theo số chuyến tăng dần."""
        cap = []
        for k in range(len(self.tau)):
            if self.tau[k][tram_den] < (self.tau[k - 1][tram_den] if k else VO_CUC):
                cap.append((k, int(self.tau[k][tram_den])))
        return cap

    def xuong_xe(self, tram):
        """Các cặp (số chuyến xe, giờ xuống xe) tại một trạm: mỗi vòng mà việc xuống xe ở đó sớm hơn mọi vòng trước."""
        return [(k, int(self.den_xe[k][tram])) for k in range(1, len(self.den_xe)) if self.den_xe[k][tram] < VO_CUC]

    def hanh_trinh(self, tram_den, so_chuyen=None, ket_thuc_bang_xe=False):
        """Dãy chặng của hành trình đến sớm nhất tới tram_den với tối đa so_chuyen chuyến xe.

        Nếu ket_thuc_bang_xe thì lấy hành trình xuống xe tại tram_den đúng ở vòng so_chuyen (xem xuong_xe).
        """
        k = self.so_vong if so_chuyen is None else min(so_chuyen, self.so_vong)
        if (self.den_xe[k][tram_den] if ket_thuc_bang_xe else self.tau[k][tram_den]) == VO_CUC:
            return None
        lich, tram, cac_chang = self.lich, tram_den, []
        dang_o_lan_xuong_xe = ket_thuc_bang_xe
        while True:
            if not dang_o_lan_xuong_xe:
                while k > 0 and self.tau[k - 1][tram] == self.tau[k][tram]:   # lùi về vòng thật sự tạo ra giờ đến này
                    k -= 1
                if k == 0 and tram == self.tram_di:
                    break
                if self.den_xe[k][tram] != self.tau[k][tram]:   # tới bằng đi bộ
                    tu = int(self.cha_bo[k][tram])
                    cac_chang.append({"loai": "bo", "tu": tu, "den": tram,
                                      "gio_bat_dau": int(self.den_xe[k][tu]), "gio_ket_thuc": int(self.tau[k][tram])})
                    tram = tu
                    if k == 0:
                        break
            dang_o_lan_xuong_xe = False
            r, c, w = (int(x) for x in self.cha_xe[k][tram])
            san_sang = self.tau[k - 1][lich.tuyen_tram[r][:w]] + self.dem_len_xe
            v = int(np.nonzero(lich.tuyen_len[r][:w] & (lich.gio_di[r][c, :w] >= san_sang))[0][0])
            cac_chang.append({"loai": "xe", "tuyen": r, "chuyen": c, "vi_tri_len": v, "vi_tri_xuong": w,
                              "gio_len": int(lich.gio_di[r][c, v]), "gio_xuong": int(lich.gio_den[r][c, w])})
            tram, k = int(lich.tuyen_tram[r][v]), k - 1
        return cac_chang[::-1]


def raptor(lich, tram_di, gio_xuat_phat, tham_so, tram_den=None, so_vong_toi_da=None, di_bo_tu_tram_di=True):
    """Chạy RAPTOR từ tram_di lúc gio_xuat_phat. Nếu cho tram_den thì cắt bớt các nhánh không thể tốt hơn.

    so_vong_toi_da=None: chạy đến khi hội tụ (mục 12.2), chạm chốt an toàn 30 vòng thì báo lỗi.
    di_bo_tu_tram_di=False: không cho đi bộ từ trạm xuất phát sang trạm khác trước khi lên xe
    (dùng khi chặng đi bộ ra trạm đã được tính ở bên ngoài).
    """
    gioi_han = SO_VONG_CHOT_AN_TOAN if so_vong_toi_da is None else so_vong_toi_da
    so_tram = lich.so_tram
    canh_tu, canh_toi, canh_giay = canh_di_bo(lich, tham_so)
    dem = tham_so.dem_len_xe

    tot_nhat = np.full(so_tram, VO_CUC, dtype=np.int64)      # giờ đến sớm nhất, mọi vòng
    tot_nhat_xe = np.full(so_tram, VO_CUC, dtype=np.int64)   # giờ xuống xe sớm nhất, mọi vòng
    den_xe_k = np.full(so_tram, VO_CUC, dtype=np.int64)
    den_xe_k[tram_di] = gio_xuat_phat   # trạm xuất phát được coi như vừa xuống xe: được đi bộ tiếp
    tot_nhat[tram_di] = tot_nhat_xe[tram_di] = gio_xuat_phat
    cha_xe_k = np.full((so_tram, 3), -1, dtype=np.int64)
    tau, den_xe, cha_xe, cha_bo = [], [], [], []
    so_lan_xet_tuyen = 0

    for k in range(gioi_han + 1):
        tau_k = tau[-1].copy() if tau else np.full(so_tram, VO_CUC, dtype=np.int64)
        moi_xe = np.nonzero(den_xe_k < VO_CUC)[0]
        tau_k[moi_xe] = np.minimum(tau_k[moi_xe], den_xe_k[moi_xe])

        # Đi bộ từ các trạm vừa xuống xe ở vòng này
        cha_bo_k = np.full(so_tram, -1, dtype=np.int64)
        chon = den_xe_k[canh_tu] < VO_CUC
        if chon.any() and (k > 0 or di_bo_tu_tram_di):
            tu, toi = canh_tu[chon], canh_toi[chon]
            gio_toi = den_xe_k[tu] + canh_giay[chon]
            den_bo = np.full(so_tram, VO_CUC, dtype=np.int64)
            np.minimum.at(den_bo, toi, gio_toi)
            tot_hon = den_bo < tau_k
            if tram_den is not None:
                tot_hon &= den_bo < tau_k[tram_den]
            dung_canh = tot_hon[toi] & (gio_toi == den_bo[toi])
            cha_bo_k[toi[dung_canh]] = tu[dung_canh]
            tau_k[tot_hon] = den_bo[tot_hon]

        duoc_cai_thien = tau_k < tot_nhat if k else tau_k < VO_CUC
        tot_nhat = np.minimum(tot_nhat, tau_k)
        tau.append(tau_k); den_xe.append(den_xe_k); cha_xe.append(cha_xe_k); cha_bo.append(cha_bo_k)
        cac_tram_danh_dau = np.nonzero(duoc_cai_thien)[0]
        if len(cac_tram_danh_dau) == 0:
            break
        if k == gioi_han:
            if so_vong_toi_da is None:
                raise RuntimeError(f"RAPTOR chạm chốt an toàn {SO_VONG_CHOT_AN_TOAN} vòng: lỗi code (giao thức v2, 12.2)")
            break

        # Vòng k+1: quét các tuyến đi qua ít nhất một trạm vừa được cải thiện
        den_xe_k = np.full(so_tram, VO_CUC, dtype=np.int64)
        cha_xe_k = np.full((so_tram, 3), -1, dtype=np.int64)
        cac_tuyen = np.unique(np.concatenate([lich.tram_tuyen[p][:, 0] for p in cac_tram_danh_dau.tolist()]))
        can_tren = VO_CUC if tram_den is None else tot_nhat[tram_den]
        for r in cac_tuyen.tolist():
            cac_tram = lich.tuyen_tram[r]
            bang_di = lich.gio_di[r]
            so_chuyen = bang_di.shape[0]
            san_sang = tau_k[cac_tram]
            len_duoc = lich.tuyen_len[r] & (san_sang < VO_CUC)
            if not len_duoc[:-1].any():
                continue
            so_lan_xet_tuyen += 1
            # Chuyến sớm nhất lên được tại từng vị trí: số chuyến đã chạy trước lúc khách sẵn sàng
            som_nhat = (bang_di < (san_sang + dem)[None, :]).sum(axis=0)
            som_nhat[~len_duoc] = so_chuyen
            dang_di = np.minimum.accumulate(som_nhat)[:-1]   # chuyến đang ngồi khi tới vị trí kế tiếp
            co_xe = np.nonzero(dang_di < so_chuyen)[0]
            if len(co_xe) == 0:
                continue
            vi_tri = co_xe + 1
            chuyen = dang_di[co_xe]
            gio_xuong = lich.gio_den[r][chuyen, vi_tri].astype(np.int64)
            tram_xuong = cac_tram[vi_tri]
            giu = lich.tuyen_xuong[r][vi_tri] & (gio_xuong < tot_nhat_xe[tram_xuong]) & (gio_xuong < can_tren)
            for p, g, c, w in zip(tram_xuong[giu].tolist(), gio_xuong[giu].tolist(), chuyen[giu].tolist(), vi_tri[giu].tolist()):
                if g < den_xe_k[p]:
                    den_xe_k[p] = g
                    cha_xe_k[p] = (r, c, w)
        tot_nhat_xe = np.minimum(tot_nhat_xe, den_xe_k)

    return KetQuaRaptor(lich, tram_di, gio_xuat_phat, dem, tau, den_xe, cha_xe, cha_bo, so_lan_xet_tuyen)
