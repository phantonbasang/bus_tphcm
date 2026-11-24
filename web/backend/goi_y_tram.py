"""Gợi ý khi đang gõ: tìm trạm theo tên, địa chỉ hoặc mã trạm. Chạy hoàn toàn trên máy, không cần mạng.

Cách so khớp:
- Bỏ dấu và chữ hoa ở cả câu gõ lẫn dữ liệu ("Bến Thành" và "ben thanh" là một).
- "Cụm liền": các từ gõ đứng liền nhau đúng thứ tự trong dữ liệu; các từ trước phải trùng hẳn,
  từ cuối được phép chỉ là phần đầu (người dùng đang gõ dở: "dai hoc cong ng" khớp "Đại học Công nghệ").
- Xếp hạng (bậc cao đứng trước):
    6  mã trạm trùng hẳn ("Q1 049")
    5  tên trùng hẳn câu gõ
    4  cụm liền trong tên, từ cuối trùng hẳn (gõ "cho lon" thì "Bến xe buýt Chợ Lớn" đứng trước "Chợ Long Phước")
    3  cụm liền trong tên, từ cuối mới là phần đầu
    2  đủ các từ trong tên nhưng không liền nhau (chỉ dùng khi không có trạm nào từ bậc 3 trở lên,
       để gõ "ben thanh" không lẫn "Bến xe Văn Thánh", "Bệnh viện Bình Thạnh")
    1  cụm liền trong địa chỉ của trạm
  Cùng bậc: cụm ở đầu tên đứng trước, rồi trạm có nhiều tuyến hơn (thường là trạm lớn, dễ nhận ra).
"""
import re
import unicodedata

import numpy as np
import pandas as pd


def bo_dau(chuoi):
    """Chữ thường, bỏ dấu tiếng Việt, đổi đ thành d, chỉ giữ chữ và số."""
    chuoi = unicodedata.normalize("NFD", str(chuoi).lower().replace("đ", "d"))
    chuoi = "".join(k for k in chuoi if unicodedata.category(k) != "Mn")
    return " ".join(re.findall(r"[a-z0-9]+", chuoi))


def khop_dau_tu(cac_tu_go, cac_tu_du_lieu):
    """Mỗi từ gõ là phần đầu của ít nhất một từ trong dữ liệu (không cần liền nhau)."""
    return all(any(t.startswith(g) for t in cac_tu_du_lieu) for g in cac_tu_go)


def khop_cum_lien(cac_tu_go, cac_tu_du_lieu):
    """Tìm cụm liền. Trả về (có khớp, từ cuối trùng hẳn, cụm nằm ở đầu); không khớp thì (False, False, False)."""
    n = len(cac_tu_go)
    tot_nhat = (False, False, False)
    for i in range(len(cac_tu_du_lieu) - n + 1):
        if cac_tu_du_lieu[i:i + n - 1] == cac_tu_go[:-1] and cac_tu_du_lieu[i + n - 1].startswith(cac_tu_go[-1]):
            ung_vien = (True, cac_tu_du_lieu[i + n - 1] == cac_tu_go[-1], i == 0)
            tot_nhat = max(tot_nhat, ung_vien)
    return tot_nhat


class BoGoiYTram:
    def __init__(self, bang_tram, cac_lich, tuyen_theo_ma):
        """bang_tram: stops.txt (đọc dạng chuỗi). cac_lich: các LichChay để biết tuyến nào qua trạm."""
        so_tuyen = {}                                  # mã trạm -> tập số tuyến đi qua (gộp mọi loại ngày)
        for lich in cac_lich:
            for i, cap in enumerate(lich.tram_tuyen):
                if len(cap):
                    ma = str(lich.ma_tram[i])
                    for r in np.unique(cap[:, 0]):
                        route_id = str(lich.tuyen_route_id[r])
                        so_tuyen.setdefault(ma, set()).add(tuyen_theo_ma.get(route_id, {"so": route_id})["so"])
        self.cac_tram = []
        for r in bang_tram.itertuples():
            if r.stop_id not in so_tuyen:              # trạm không có tuyến nào chạy qua thì không gợi ý
                continue
            tuyen = sorted(so_tuyen[r.stop_id], key=lambda s: (len(s), s))
            self.cac_tram.append({
                "thong_tin": {"loai": "tram", "ma": r.stop_id, "ma_hien_thi": r.stop_code, "ten": r.stop_name,
                              "dia_chi": r.stop_desc, "vi_do": float(r.stop_lat), "kinh_do": float(r.stop_lon),
                              "cac_tuyen": tuyen, "ho_tro_khuyet_tat": r.wheelchair_boarding == "1"},
                "ten": bo_dau(r.stop_name),
                "ma": bo_dau(r.stop_code),
                "tu_ten": bo_dau(r.stop_name).split(),
                "tu_dia_chi": bo_dau(r.stop_desc).split(),
            })

    @classmethod
    def tu_dich_vu(cls, dich_vu, thu_muc_gtfs):
        """Dựng bộ gợi ý từ stops.txt và lịch chạy mà DichVuTimDuong đã nạp (không nạp lại lịch)."""
        bang_tram = pd.read_csv(thu_muc_gtfs / "stops.txt", dtype=str, keep_default_na=False)
        return cls(bang_tram, list(dich_vu.lich.values()), dich_vu.tuyen_theo_ma)

    def goi_y(self, cau_go, gioi_han=8):
        q = bo_dau(cau_go)
        if len(q) < 2:
            return []
        cac_tu = q.split()
        ket_qua = []
        for t in self.cac_tram:
            o_dau = False
            if t["ma"] == q:
                hang = 6
            elif t["ten"] == q:
                hang = 5
            else:
                khop, tron_tu, o_dau = khop_cum_lien(cac_tu, t["tu_ten"])
                if khop:
                    hang = 4 if tron_tu else 3
                elif khop_dau_tu(cac_tu, t["tu_ten"]):
                    hang = 2
                elif khop_cum_lien(cac_tu, t["tu_dia_chi"])[0]:
                    hang = 1
                else:
                    continue
            ket_qua.append((-hang, not o_dau, -len(t["thong_tin"]["cac_tuyen"]), t["ten"], t["thong_tin"]["ma_hien_thi"], t))
        ket_qua.sort(key=lambda x: x[:5])
        if ket_qua and -ket_qua[0][0] >= 3:            # đã có trạm khớp cả cụm thì bỏ các trạm chỉ khớp từ rời rạc (bậc 2)
            ket_qua = [x for x in ket_qua if -x[0] != 2]
        return [{**x[5]["thong_tin"], "hang": -x[0]} for x in ket_qua[:gioi_han]]