"""Chạy lại mọi phép kiểm thuật toán, đủ 5 lịch, kiểm theo phần khác biệt (khoảng 3–3,5 giờ).
Log: outputs/log/kiem_lai_toan_bo.txt. Chạy: python -s -m src.chay_kiem_lai_toan_bo

1. Xóa lô tạm của phép kiểm 17 (lô đã có sẽ bị bỏ qua khi chạy lại, nên phải xóa để tính trên dữ liệu mới).
2. pytest bản nhanh (pytest -m "not cham"; mọi tệp, đủ 5 lịch).
3. Phép kiểm 17 + phép đếm + đo số vòng trên M0 (lần 1), phép kiểm 17 trên M0 lần 2 (quy tắc 10), so hai lần.
4. Như bước 3 trên S1. Kết quả phép kiểm 17 trên S1 cho biết truy vấn nào có tập Pareto khác lịch đại diện ở mỗi lịch.
5. Bảng 7.1 một lần qua pytest (test_du_bo_bang_7_1); không chạy lần 2 (ngoại lệ quy tắc 10, xem nhat_ky_thay_doi.md).
   Bảng 7.1 kiểm theo phần khác biệt (src.dinh_tuyen.kiem_thuat_toan.viec_bang_7_1). Các phép kiểm chậm khác của pytest
   (test_17_du, test_07_toa_do, test_10_tai_lap) không chạy riêng vì nội dung đã nằm trong bước 3–5.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import time

import pandas as pd

from src.tien_ich import GOC, OUTPUTS

COT_17 = ["ngay", "ma_truy_van", "pareto_tat", "pareto_bat", "so_vong_tat", "so_vong_bat", "so_lan_han_che"]


def _bang_17(ten: str) -> pd.DataFrame:
    return pd.read_parquet(OUTPUTS / "log" / f"C17_ket_qua_{ten}.parquet")[COT_17].sort_values(
        ["ngay", "ma_truy_van"]).reset_index(drop=True)


def main() -> int:
    log = OUTPUTS / "log" / "kiem_lai_toan_bo.txt"
    py = [sys.executable, "-s", "-X", "utf8", "-m"]
    t0 = time.time()
    ma = {}
    with open(log, "w", encoding="utf-8") as f:
        def ghi(s):
            f.write(s + "\n")
            f.flush()
            print(s, flush=True)

        def chay(ten, lenh):
            ghi(f"== {ten}: python -m {' '.join(lenh)}")
            p = subprocess.run(py + lenh, cwd=GOC, stdout=f, stderr=subprocess.STDOUT)
            ma[ten] = p.returncode
            ghi(f"EXIT_{ten}={p.returncode} sau {time.time() - t0:.0f} s")

        for d in sorted((OUTPUTS / "log").glob("C17_lo_*")):
            shutil.rmtree(d)
            ghi(f"Đã xóa lô tạm {d.name}")
        chay("pytest_nhanh", ["pytest", "-m", "not cham", "-q"])
        for mau in ["M0", "S1"]:
            chay(f"17_{mau}_lan1", ["src.dinh_tuyen.kiem_quay_dau", mau])
            chay(f"17_{mau}_lan2", ["src.dinh_tuyen.kiem_quay_dau", mau, "_lan2"])
            giong = _bang_17(mau).equals(_bang_17(f"{mau}_lan2"))
            ma[f"17_{mau}_giong"] = 0 if giong else 1
            ghi(f"== Phép kiểm 17 trên {mau}, hai lần giống hệt: {giong}")
        # Bảng 7.1 chạy một lần (ngoại lệ của quy tắc 10, quyết định 21/11/2026, nhat_ky_thay_doi.md): tính tất định
        # đã kiểm trực tiếp bằng phép kiểm 10 (trong Bảng 7.1) và phép kiểm 17 lần 2 ở trên.
        chay("bang_7_1", ["pytest", "-v", "tests/test_c_thuat_toan.py::test_du_bo_bang_7_1"])
        ghi(f"TỔNG KẾT (0 = đạt): {ma}")
        ghi(f"XONG sau {time.time() - t0:.0f} s")
    return 0 if all(v == 0 for v in ma.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
