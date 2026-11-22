"""Tìm F, A, B giữa hai điểm bất kỳ cho bằng tọa độ (cửa tới cửa) (phép kiểm 7).

Thêm hai trạm ảo (điểm đi, điểm đến) vào lịch chạy, không có tuyến nào qua, chỉ nối bằng đi bộ theo đường phố (mạng OSM,
A6) với các trạm thật trong bán kính đi bộ, rồi gọi đúng hàm tim_phuong_an. Mô hình giữ nguyên: đi bộ ra trạm rồi phải
lên xe, xuống xe rồi đi bộ tới điểm đến, không đi bộ hai chặng liền nhau; W là tổng đi bộ cửa tới cửa.
Mỗi đối tượng TimTuToaDo phục vụ một truy vấn tại một thời điểm (sửa hai trạm ảo rồi trả lại). Chuyển từ bản cũ.
"""
from __future__ import annotations

import dataclasses

import numpy as np
import pandas as pd

from src.dinh_tuyen import can_duoi as md_can_duoi
from src.dinh_tuyen import raptor as md_raptor
from src.dinh_tuyen.chon import DinhNghia
from src.dinh_tuyen.mo_hinh import BangKhoangCach, ThamSo
from src.dinh_tuyen.phuong_an import tim_phuong_an


class TimTuToaDo:
    """Truy vấn theo tọa độ trên một lịch chạy, dùng mạng đi bộ OSM (MangDiBo)."""

    def __init__(self, lich, mang):
        self.lich_goc, self.mang = lich, mang
        self.diem_di, self.diem_den = lich.so_tram, lich.so_tram + 1
        vi_tri = pd.Series(np.arange(lich.so_tram), index=np.asarray(lich.ma_tram).astype(str))
        self._lich_cua_mang = vi_tri.reindex(np.asarray(mang.ma_tram).astype(str)).to_numpy()
        rong_t = np.zeros(0, dtype=lich.di_bo_tram[0].dtype)
        rong_m = np.zeros(0, dtype=lich.di_bo_met[0].dtype)
        rong_tt = np.zeros((0, 2), dtype=lich.tram_tuyen[0].dtype)
        self.lich = dataclasses.replace(
            lich, ma_tram=np.concatenate([lich.ma_tram.astype(str), ["DIEM_DI", "DIEM_DEN"]]),
            vi_do=np.concatenate([lich.vi_do, [np.nan, np.nan]]), kinh_do=np.concatenate([lich.kinh_do, [np.nan, np.nan]]),
            tram_tuyen=list(lich.tram_tuyen) + [rong_tt, rong_tt],
            di_bo_tram=list(lich.di_bo_tram) + [rong_t, rong_t], di_bo_met=list(lich.di_bo_met) + [rong_m, rong_m])
        self.kc = BangKhoangCach(lich)     # quy tắc quay đầu chỉ tra khoảng cách giữa trạm thật
        self._da_sua: list[int] = []

    def tram_trong_ban_kinh(self, vi_do, kinh_do, ban_kinh):
        """Trạm thật đi bộ tới được trong ban_kinh mét theo đường phố: (chỉ số trạm của lịch, mét nguyên).
        Quãng đi bộ làm tròn đến mét nguyên rồi mới lọc theo bán kính, như bảng đi bộ giữa trạm (A7)."""
        tram, met = self.mang.tu_diem(vi_do, kinh_do, ban_kinh + 0.5)
        tram = self._lich_cua_mang[tram]
        met = np.rint(np.asarray(met, dtype=np.float64))
        giu = ~np.isnan(tram) & (met <= ban_kinh)
        return tram[giu].astype(np.int64), met[giu]

    def _tra_lai(self, ts: ThamSo):
        """Gỡ mọi cạnh đi bộ tới hai trạm ảo và xóa bộ nhớ đệm phụ thuộc lịch."""
        lich = self.lich
        for p in self._da_sua:
            lich.di_bo_tram[p], lich.di_bo_met[p] = self.lich_goc.di_bo_tram[p], self.lich_goc.di_bo_met[p]
        self._da_sua = []
        for p in (self.diem_di, self.diem_den):
            lich.di_bo_tram[p], lich.di_bo_met[p] = lich.di_bo_tram[p][:0], lich.di_bo_met[p][:0]
        khoa = (id(lich), ts.ban_kinh_di_bo, ts.toc_do_di_bo)
        md_raptor._BO_NHO_CANH.pop(khoa, None)
        md_can_duoi._BO_NHO_DO_THI.pop(khoa, None)

    def dat_hai_diem(self, vd1, kd1, vd2, kd2, ts: ThamSo):
        """Nối hai trạm ảo với trạm thật trong bán kính. Trả về (số trạm gần điểm đi, số trạm gần điểm đến, mét đi thẳng)."""
        self._tra_lai(ts)
        lich = self.lich
        kt, km = lich.di_bo_tram[0].dtype, lich.di_bo_met[0].dtype
        t_di, m_di = self.tram_trong_ban_kinh(vd1, kd1, ts.ban_kinh_di_bo)
        t_den, m_den = self.tram_trong_ban_kinh(vd2, kd2, ts.ban_kinh_di_bo)
        thang = float(np.rint(self.mang.giua_hai_diem(vd1, kd1, vd2, kd2, ts.ban_kinh_di_bo + 0.5)))
        ke, met = t_di.astype(kt), m_di.astype(km)
        if thang <= ts.ban_kinh_di_bo:
            ke, met = np.append(ke, np.array([self.diem_den], kt)), np.append(met, np.array([thang], km))
        lich.di_bo_tram[self.diem_di], lich.di_bo_met[self.diem_di] = ke, met
        for p, m in zip(t_den.tolist(), m_den.astype(km).tolist()):
            lich.di_bo_tram[p] = np.append(self.lich_goc.di_bo_tram[p], np.array([self.diem_den], kt))
            lich.di_bo_met[p] = np.append(self.lich_goc.di_bo_met[p], np.array([m], km))
        self._da_sua = t_den.tolist()
        khoa = (id(lich), ts.ban_kinh_di_bo, ts.toc_do_di_bo)
        md_raptor._BO_NHO_CANH.pop(khoa, None)
        md_can_duoi._BO_NHO_DO_THI.pop(khoa, None)
        return len(t_di), len(t_den), thang

    def tim(self, vd1, kd1, vd2, kd2, gio_xuat_phat: int, ts: ThamSo, dn: DinhNghia) -> dict:
        """F, A, B từ điểm đi tới điểm đến; dict có khóa trang_thai ('co_hanh_trinh' hoặc lý do không có)."""
        try:
            n_di, n_den, thang = self.dat_hai_diem(vd1, kd1, vd2, kd2, ts)
            chung = {"so_tram_gan_diem_di": n_di, "so_tram_gan_diem_den": n_den, "met_di_bo_hai_diem": thang}
            if thang > ts.ban_kinh_di_bo and (n_di == 0 or n_den == 0):
                return {"trang_thai": "khong_co_tram_gan", **chung}
            kq = tim_phuong_an(self.lich, self.diem_di, self.diem_den, gio_xuat_phat, ts, dn, kc=self.kc)
            if kq is None:
                return {"trang_thai": "khong_co_hanh_trinh", **chung}
            return {"trang_thai": "co_hanh_trinh", **chung, **kq}
        finally:
            self._tra_lai(ts)
