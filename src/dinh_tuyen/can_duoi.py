"""Cận dưới của thời gian còn lại tới trạm đích (dùng cho hàm ứng dụng, cắt tỉa không làm mất hành trình).

Bỏ qua thời gian chờ và đệm lên xe: giữa hai trạm liền nhau của một tuyến lấy thời gian chạy ngắn nhất trong ngày, đi bộ lấy
đúng thời gian đi bộ. Đường ngắn nhất trên đồ thị này không dài hơn hành trình thật. Chuyển từ bản cũ, giữ nguyên cách tính.
"""
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

from src.dinh_tuyen.raptor import canh_di_bo

_BO_NHO_DO_THI = {}


def do_thi_nguoc(lich, tham_so):
    """Đồ thị tĩnh đã đảo chiều (để tìm từ đích ngược về mọi trạm). Dựng một lần cho mỗi bộ tham số."""
    khoa = (id(lich), tham_so.ban_kinh_di_bo, tham_so.toc_do_di_bo)
    # Giữ cả đối tượng lịch và kiểm đúng đối tượng: id của một lịch đã giải phóng có thể được cấp lại cho lịch khác
    if khoa not in _BO_NHO_DO_THI or _BO_NHO_DO_THI[khoa][0] is not lich:
        tu, toi, giay = [], [], []
        for r in range(lich.so_tuyen):
            cac_tram = lich.tuyen_tram[r]
            if len(cac_tram) < 2:
                continue
            ngan_nhat = (lich.gio_den[r][:, 1:] - lich.gio_di[r][:, :-1]).min(axis=0)
            tu.append(cac_tram[:-1]); toi.append(cac_tram[1:]); giay.append(ngan_nhat)
        canh_tu, canh_toi, canh_giay = canh_di_bo(lich, tham_so)
        tu = np.concatenate(tu + [canh_tu]).astype(np.int64)
        toi = np.concatenate(toi + [canh_toi]).astype(np.int64)
        giay = np.concatenate(giay + [canh_giay]).astype(np.float64)
        # Giữ cạnh ngắn nhất cho mỗi cặp trạm; cộng một lượng rất nhỏ để cạnh 0 giây không bị coi là không có cạnh
        thu_tu = np.lexsort((giay, toi, tu))
        tu, toi, giay = tu[thu_tu], toi[thu_tu], giay[thu_tu]
        dau_nhom = np.r_[True, (tu[1:] != tu[:-1]) | (toi[1:] != toi[:-1])]
        tu, toi, giay = tu[dau_nhom], toi[dau_nhom], giay[dau_nhom]
        _BO_NHO_DO_THI[khoa] = (lich, csr_matrix((giay + 1e-6, (toi, tu)), shape=(lich.so_tram, lich.so_tram)))
    return _BO_NHO_DO_THI[khoa][1]


def can_duoi_toi_dich(lich, tram_den, tham_so):
    """Danh sách số giây ít nhất từ từng trạm tới tram_den (vô cùng nếu không tới được)."""
    khoang = dijkstra(do_thi_nguoc(lich, tham_so), directed=True, indices=tram_den)
    return np.floor(khoang).tolist()
