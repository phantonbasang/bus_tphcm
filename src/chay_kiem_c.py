"""Chạy bộ kiểm giai đoạn C đầy đủ (khoảng 40–60 phút), ghi log vào outputs/log/C_kiem_du_bo.txt.

1. pytest đủ bộ (17 phép kiểm + 3 phép kiểm phụ; lần 1 của Bảng 7.1).
2. Bảng 7.1 lần 2 (python -m src.dinh_tuyen.kiem_thuat_toan) và so với lần 1 (quy tắc 10).
Chạy: python -s -m src.chay_kiem_c
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import time

import pandas as pd

from src.tien_ich import GOC, OUTPUTS


def main() -> int:
    log = OUTPUTS / "log" / "C_kiem_du_bo.txt"
    py = [sys.executable, "-s", "-X", "utf8"]
    t0 = time.time()
    with open(log, "w", encoding="utf-8") as f:
        def ghi(s):
            f.write(s + "\n")
            f.flush()
            print(s, flush=True)

        ghi("== 1. pytest đủ bộ")
        p1 = subprocess.run(py + ["-m", "pytest", "-v"], cwd=GOC, stdout=f, stderr=subprocess.STDOUT)
        ghi(f"EXIT_PYTEST={p1.returncode} sau {time.time() - t0:.0f} s")
        lan1 = OUTPUTS / "log" / "C_phep_kiem_lan1.csv"
        shutil.copy(OUTPUTS / "bang" / "C_phep_kiem.csv", lan1)
        ghi("== 2. Bảng 7.1 lần 2")
        p2 = subprocess.run(py + ["-m", "src.dinh_tuyen.kiem_thuat_toan"], cwd=GOC, stdout=f, stderr=subprocess.STDOUT)
        ghi(f"EXIT_LAN2={p2.returncode}")
        giong = pd.read_csv(lan1).equals(pd.read_csv(OUTPUTS / "bang" / "C_phep_kiem.csv"))
        ghi(f"== 3. Bảng 7.1 hai lần giống hệt: {giong}")
        ghi(f"XONG sau {time.time() - t0:.0f} s")
    return 0 if (p1.returncode == 0 and p2.returncode == 0 and giong) else 1


if __name__ == "__main__":
    sys.exit(main())
