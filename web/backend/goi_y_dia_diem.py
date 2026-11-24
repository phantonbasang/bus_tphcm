"""Gợi ý địa điểm và địa chỉ tìm ngay trên máy, từ bảng OpenStreetMap đã tải sẵn (trich_dia_diem.py). Không cần mạng.

Cách so khớp giống gợi ý trạm (goi_y.py): bỏ dấu, "cụm liền", từ cuối được phép gõ dở.
Thêm bước chuẩn hóa cách viết tắt quen dùng, áp cho cả dữ liệu lẫn câu gõ: "TP.HCM", "TPHCM", "Thành phố Hồ Chí Minh"
cùng thành "tp hcm"; "ĐH" thành "đại học", "BV" thành "bệnh viện", "BX" thành "bến xe", "CV" thành "công viên".
Tìm trên hai trường: tên địa điểm, và "số nhà + tên đường" (để gõ "12 nguyen van bao" ra địa chỉ có số nhà đó).
Để nhanh với hàng trăm nghìn dòng: dựng chỉ mục từ -> các dòng chứa từ đó, chỉ chấm điểm các dòng ứng viên.

Xếp hạng (bậc cao đứng trước):
    5  tên trùng hẳn câu gõ
    4  cụm liền trong tên (từ cuối trùng hẳn) hoặc "số nhà + đường" bắt đầu bằng câu gõ,
       hoặc địa điểm lớn (điểm quan trọng >= 4) có đủ các từ đúng thứ tự, xen từ khác, từ cuối trùng hẳn
    3  cụm liền trong tên, từ cuối mới là phần đầu; hoặc địa điểm lớn như trên nhưng từ cuối mới gõ dở
    2  đủ các từ trong tên nhưng không liền nhau (chỉ dùng khi không có kết quả từ bậc 3 trở lên)
Cùng bậc: loại địa điểm quan trọng hơn đứng trước (trường đại học, bệnh viện, chợ, bến xe…), rồi cụm ở đầu tên, rồi tên ngắn hơn.
"""
import bisect
from collections import defaultdict

import pandas as pd

from web.backend.goi_y_tram import bo_dau, khop_cum_lien, khop_dau_tu

VIET_TAT = [(" thanh pho ho chi minh ", " tp hcm "), (" tp ho chi minh ", " tp hcm "), (" tphcm ", " tp hcm "),
            (" dh ", " dai hoc "), (" bv ", " benh vien "), (" bx ", " ben xe "), (" cv ", " cong vien ")]


def chuan_hoa(chuoi):
    """Bỏ dấu rồi đưa các cách viết tắt về một dạng chung."""
    s = f" {bo_dau(chuoi)} "
    for cu, moi in VIET_TAT:
        while cu in s:
            s = s.replace(cu, moi)
    return s.strip()


MUC_QUAN_TRONG = {   # loại địa điểm -> điểm ưu tiên khi cùng bậc khớp
    "amenity:university": 5, "amenity:college": 4, "amenity:hospital": 5, "amenity:marketplace": 4,
    "amenity:bus_station": 4, "public_transport:station": 4, "aeroway:aerodrome": 5, "railway:station": 4,
    "shop:mall": 4, "shop:supermarket": 3,
    "tourism:attraction": 4, "tourism:museum": 4, "leisure:park": 3, "leisure:stadium": 4, "historic:monument": 3,
    "amenity:place_of_worship": 3, "amenity:school": 3, "amenity:clinic": 3, "amenity:townhall": 3, "place:suburb": 3,
    "place:quarter": 3, "place:neighbourhood": 2, "tourism:hotel": 2,
}


def khop_dung_thu_tu(cac_tu_go, cac_tu_du_lieu):
    """Các từ gõ xuất hiện đúng thứ tự trong tên, cho phép xen từ khác (vd "san bay tan son nhat" trong
    "san bay quoc te tan son nhat"). Trả về (có khớp, từ cuối trùng hẳn). Từ cuối được phép gõ dở."""
    j = 0
    for i, g in enumerate(cac_tu_go):
        cuoi = i == len(cac_tu_go) - 1
        while j < len(cac_tu_du_lieu) and not (cac_tu_du_lieu[j].startswith(g) if cuoi else cac_tu_du_lieu[j] == g):
            j += 1
        if j == len(cac_tu_du_lieu):
            return False, False
        if cuoi:
            return True, cac_tu_du_lieu[j] == g
        j += 1
    return False, False


def diem_quan_trong(loai):
    if loai in MUC_QUAN_TRONG:
        return MUC_QUAN_TRONG[loai]
    nhom = loai.split(":")[0]
    return {"highway": 2, "building": 1, "dia_chi": 1}.get(nhom, 1)


class BoGoiYDiaDiem:
    def __init__(self, tep_csv):
        bang = pd.read_csv(tep_csv, dtype=str, keep_default_na=False)
        self.dong = []
        chi_muc = defaultdict(set)                  # từ (đã bỏ dấu) -> chỉ số các dòng có từ đó trong tên hoặc số nhà + đường
        for r in bang.itertuples():
            if r.loai == "highway:bus_stop":            # phòng khi bảng có trạm xe buýt: trạm đã có trong GTFS
                continue
            so_nha_duong = f"{r.so_nha} {r.duong}".strip()
            mo_ta = ", ".join(x for x in dict.fromkeys(
                [so_nha_duong if so_nha_duong and so_nha_duong != r.ten else "", r.phuong, r.quan]) if x)
            muc = {"thong_tin": {"loai": "dia_chi", "ten": r.ten, "mo_ta": mo_ta, "vi_do": float(r.vi_do),
                                 "kinh_do": float(r.kinh_do), "loai_osm": r.loai, "nguon": "osm_tren_may"},
                   "ten": chuan_hoa(r.ten), "tu_ten": chuan_hoa(r.ten).split(),
                   "tu_so_nha_duong": chuan_hoa(so_nha_duong).split() if r.so_nha and r.duong else [],
                   "diem": diem_quan_trong(r.loai)}
            i = len(self.dong)
            self.dong.append(muc)
            for t in set(muc["tu_ten"]) | set(muc["tu_so_nha_duong"]):
                chi_muc[t].add(i)
        self.tu_vung = sorted(chi_muc)              # để tìm các từ có cùng phần đầu bằng bisect
        self.chi_muc = chi_muc

    def _ung_vien(self, cac_tu):
        """Các dòng có đủ mọi từ đã gõ (từ cuối: mọi từ trong từ điển bắt đầu bằng nó)."""
        tap = None
        for t in sorted(cac_tu[:-1], key=lambda t: len(self.chi_muc.get(t, ()))):   # từ hiếm trước để tập nhỏ nhanh
            tap = set(self.chi_muc.get(t, ())) if tap is None else tap & self.chi_muc.get(t, set())
            if not tap:
                return set()
        cuoi = cac_tu[-1]
        trai = bisect.bisect_left(self.tu_vung, cuoi)
        phai = bisect.bisect_left(self.tu_vung, cuoi + "\uffff")
        if tap is None:                             # chỉ gõ một từ: hợp các từ có cùng phần đầu
            tap = set()
            for t in self.tu_vung[trai:phai]:
                tap |= self.chi_muc[t]
            return tap
        return {i for i in tap                       # đã có các từ trước: chỉ cần kiểm từ cuối trên vài dòng còn lại
                if any(w.startswith(cuoi) for w in self.dong[i]["tu_ten"] + self.dong[i]["tu_so_nha_duong"])}

    def goi_y(self, cau_go, gioi_han=5):
        q = chuan_hoa(cau_go)
        if len(q) < 3:
            return []
        cac_tu = q.split()
        ket_qua = []
        for i in self._ung_vien(cac_tu):
            d = self.dong[i]
            o_dau = False
            if d["ten"] == q:
                hang = 5
            else:
                khop, tron_tu, o_dau = khop_cum_lien(cac_tu, d["tu_ten"])
                khop_dc, tron_dc, dau_dc = khop_cum_lien(cac_tu, d["tu_so_nha_duong"]) if d["tu_so_nha_duong"] else (False,) * 3
                if (khop and tron_tu) or (khop_dc and dau_dc):
                    hang = 4
                    o_dau = o_dau or dau_dc
                elif khop or khop_dc:
                    hang = 3
                elif d["diem"] >= 4 and (thu_tu := khop_dung_thu_tu(cac_tu, d["tu_ten"]))[0]:
                    # địa điểm lớn (trường, bệnh viện, sân bay, bến xe...) có đủ từ đúng thứ tự nhưng xen từ khác: coi ngang
                    # cụm liền, vì tên chính thức hay chèn "quốc tế", "đa khoa"... mà người dùng không gõ.
                    # Địa điểm nhỏ thì không nâng (tránh quán có tên dài lộn xộn chen lên), vẫn xuống bậc 2 như cũ.
                    hang = 4 if thu_tu[1] else 3
                elif khop_dau_tu(cac_tu, d["tu_ten"]):
                    hang = 2
                else:
                    continue
            ket_qua.append((-hang, -d["diem"], not o_dau, len(d["ten"]), i))
        ket_qua.sort()
        if ket_qua and -ket_qua[0][0] >= 3:
            ket_qua = [x for x in ket_qua if -x[0] != 2]
        # Bỏ trùng: cùng tên và gần nhau (ô khoảng 200 m) thì chỉ giữ một
        da_co, tra_ve = set(), []
        for x in ket_qua:
            tt = self.dong[x[4]]["thong_tin"]
            khoa = (self.dong[x[4]]["ten"], round(tt["vi_do"] / 0.002), round(tt["kinh_do"] / 0.002))
            if khoa in da_co:
                continue
            da_co.add(khoa)
            tra_ve.append({**tt, "hang": -x[0]})
            if len(tra_ve) == gioi_han:
                break
        return tra_ve