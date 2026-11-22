"""Trước E1 (đặc tả mục 3.6, 12.2): phép kiểm 17 và phép đo số vòng trên S1, chạy hai lần (quy tắc 10). Khoảng 2 giờ.

Lần 1: python -m src.dinh_tuyen.kiem_quay_dau S1; lần 2: hậu tố _lan2. So tập Pareto, số vòng, số lần hạn chế (C17) và
cột "Pareto hội tụ = giới hạn 30" (C12) giữa hai lần; thời gian đo (ms) không so.
Log: outputs/log/C17_S1_kiem.txt. Chạy: python -s -m src.chay_kiem_s1
"""
from __future__ import annotations

import subprocess
import sys
import time

import pandas as pd

from src.tien_ich import GOC, OUTPUTS


def main() -> int:
    log = OUTPUTS / "log" / "C17_S1_kiem.txt"
    py = [sys.executable, "-s", "-X", "utf8", "-m", "src.dinh_tuyen.kiem_quay_dau", "S1"]
    t0 = time.time()
    with open(log, "w", encoding="utf-8") as f:
        def ghi(s):
            f.write(s + "\n")
            f.flush()
            print(s, flush=True)

        ma = []
        for i, hau_to in enumerate(["", "_lan2"], 1):
            ghi(f"== Lần {i}")
            p = subprocess.run(py + ([hau_to] if hau_to else []), cwd=GOC, stdout=f, stderr=subprocess.STDOUT)
            ma.append(p.returncode)
            ghi(f"EXIT_LAN{i}={p.returncode} sau {time.time() - t0:.0f} s")
        cot = ["ngay", "ma_truy_van", "pareto_tat", "pareto_bat", "so_vong_tat", "so_vong_bat", "so_lan_han_che"]
        a, b = (pd.read_parquet(OUTPUTS / "log" / f"C17_ket_qua_S1{h}.parquet")[cot].sort_values(["ngay", "ma_truy_van"])
                .reset_index(drop=True) for h in ["", "_lan2"])
        c, d = (pd.read_parquet(OUTPUTS / "log" / f"C12_do_so_vong_S1{h}.parquet")[["ngay", "ma_truy_van", "giong_nhau"]] for h in ["", "_lan2"])
        giong = a.equals(b) and c.equals(d)
        ghi(f"== Hai lần giống hệt (Pareto, số vòng, hạn chế, hội tụ = 30): {giong}")
        ghi(f"XONG sau {time.time() - t0:.0f} s")
    return 0 if (all(m == 0 for m in ma) and giong) else 1


if __name__ == "__main__":
    sys.exit(main())
