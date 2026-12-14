@echo off
rem Bam dup de mo cua so kiem chung so lieu (dung moi truong bus_tphcm, dung thu muc du an)
chcp 65001 >nul
set "E=%USERPROFILE%\anaconda3\envs\bus_tphcm"
set "PATH=%E%;%E%\Library\mingw-w64\bin;%E%\Library\usr\bin;%E%\Library\bin;%E%\Scripts;%PATH%"
set "PYTHONUTF8=1"
set "PYTHONNOUSERSITE=1"
set "PYTHONDONTWRITEBYTECODE=1"
cd /d "%~dp0.."
title Kiem chung so lieu
echo.
echo   Tinh lai cac so chinh :  python kiem_chung\kiem_so_lieu.py
echo   Chay mot truy van     :  python kiem_chung\kiem_so_lieu.py S2_0161
echo   Boc ngau nhien        :  python kiem_chung\kiem_so_lieu.py ngau_nhien 3
echo   Kiem dinh trong src   :  python -m src.danh_gia.f1_kiem_dinh S2
echo   Phep kiem thuat toan  :  python -m pytest -q tests\test_c_thuat_toan.py -m "not cham"
echo.
cmd /k
