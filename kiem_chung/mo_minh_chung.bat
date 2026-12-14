@echo off
rem Bam dup, go so slide, may tu mo tep minh chung cua slide do
chcp 65001 >nul
set "E=%USERPROFILE%\anaconda3\envs\bus_tphcm"
set "PATH=%E%;%E%\Library\mingw-w64\bin;%E%\Library\usr\bin;%E%\Library\bin;%E%\Scripts;%PATH%"
set "PYTHONUTF8=1"
set "PYTHONNOUSERSITE=1"
set "PYTHONDONTWRITEBYTECODE=1"
cd /d "%~dp0.."
title Mo minh chung theo slide
python kiem_chung\mo_minh_chung.py %*
if errorlevel 1 pause
