"""Chặn việc cố định một lịch trong phép kiểm và phân tích (yêu cầu: mọi kiểm tra, phân tích xét đủ 5 lịch T2, T4, T6, T7, CN).

Quét mã của các phép kiểm, phân tích và tệp pytest: không được có chuỗi tên một loại ngày cố định ("T2", "T4", "T6", "T7",
"CN") hay tên tệp lịch cố định (lich_chay_T4...). Ngoại lệ duy nhất: dòng có chữ "giao thức" (giao thức đã chốt quy định
thứ Tư, ví dụ tập trạm đón/trả khi rút mẫu). Phép kiểm dùng NAM_LOAI_NGAY để lặp qua 5 lịch.
"""
import re

import pytest

from src.du_lieu.lich_ngay import NAM_LOAI_NGAY
from src.tien_ich import GOC

TEP_KIEM = [
    "src/dinh_tuyen/kiem_thuat_toan.py",
    "src/dinh_tuyen/kiem_quay_dau.py",
    "src/du_lieu/kiem_lich_trinh.py",
    "src/chay_kiem_c.py",
    "src/chay_kiem_s1.py",
    "src/chay_kiem_lai_toan_bo.py",
    "src/danh_gia/e1_pareto.py",
    "src/danh_gia/e2_luoi.py",
    "src/danh_gia/e3_fab.py",
    "src/danh_gia/tuyen_chung.py",
    "src/danh_gia/f1_kiem_dinh.py",
    "src/danh_gia/e6_ham_ung_dung.py",
    "src/danh_gia/f3_s1_s2.py",
    "src/danh_gia/x1_e8.py",
    "src/danh_gia/al4_ca_dien_hinh.py",
    "src/danh_gia/f4_trong_so.py",
    "src/danh_gia/f5_theo_ngay.py",
    "src/danh_gia/f6_so_ghep.py",
    "src/danh_gia/e9_tham_dinh.py",
    "src/danh_gia/e5_do_nhay.py",
    "src/danh_gia/e7_toc_do.py",
    "src/danh_gia/f7_toc_do.py",
    "src/danh_gia/x3_khong_gian.py",
    "src/danh_gia/x4_hoi_quy.py",
    "src/danh_gia/x2_mo_phong.py",
    "src/tao_notebook.py",
    *sorted(p.relative_to(GOC).as_posix() for p in (GOC / "tests").glob("test_*.py") if p.name != "test_du_5_lich.py"),
    *sorted(p.relative_to(GOC).as_posix() for p in (GOC / "src" / "hinh").glob("*.py")),
]
MAU = re.compile(r"""["'](T2|T3|T4|T5|T6|T7|CN)["']|lich_chay_(T2|T4|T6|T7|CN)""")


def test_nam_loai_ngay():
    assert NAM_LOAI_NGAY == ["T2", "T4", "T6", "T7", "CN"]


@pytest.mark.parametrize("tep", TEP_KIEM)
def test_khong_co_dinh_mot_lich(tep):
    vi_pham = [f"{tep}:{i}: {dong.strip()}" for i, dong in enumerate((GOC / tep).read_text(encoding="utf-8").splitlines(), 1)
               if MAU.search(dong) and "giao thức" not in dong]
    assert not vi_pham, "Cố định một lịch:\n" + "\n".join(vi_pham)
