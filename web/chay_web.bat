@echo off
chcp 65001 >nul
rem Chay web tim lo trinh xe buyt TP.HCM.
rem Back-end FastAPI phuc vu API va front-end da build web\frontend\dist o http://127.0.0.1:8000
rem Dung:  web\chay_web.bat             che do thuong, chi may nay mo duoc
rem        web\chay_web.bat lan         cho dien thoai, may khac cung mang Wi-Fi mo duoc: http://IP-may-nay:8000
rem        web\chay_web.bat dev         che do phat trien: them Vite o http://localhost:5173, tu tai lai khi sua ma
rem        web\chay_web.bat khong_mo    khong tu mo trinh duyet
rem Co the ghep: web\chay_web.bat lan khong_mo
rem Chay duoc tu bat ky thu muc nao: tep tu chuyen ve thu muc goc du an.

cd /d "%~dp0.."

set "CHE_DO_DEV="
set "KHONG_MO="
set "DIA_CHI=127.0.0.1"
for %%A in (%*) do (
  if /i "%%~A"=="dev" set "CHE_DO_DEV=1"
  if /i "%%~A"=="khong_mo" set "KHONG_MO=1"
  if /i "%%~A"=="lan" set "DIA_CHI=0.0.0.0"
)

rem Bat moi truong conda bus_tphcm: thu lenh conda, roi cac cho cai Anaconda, Miniconda hay gap
call conda activate bus_tphcm 2>nul
if not errorlevel 1 goto da_bat_moi_truong
for %%D in ("%USERPROFILE%\anaconda3" "%USERPROFILE%\miniconda3" "%LOCALAPPDATA%\anaconda3" "%LOCALAPPDATA%\miniconda3" "%ProgramData%\anaconda3" "%ProgramData%\miniconda3") do if exist "%%~D\Scripts\activate.bat" (call "%%~D\Scripts\activate.bat" bus_tphcm & goto da_bat_moi_truong)
:da_bat_moi_truong
python -c "import fastapi, uvicorn" 2>nul
if errorlevel 1 goto thieu_thu_vien

if exist "web\backend\du_lieu\dia_diem_osm_tphcm.csv" goto da_co_dia_diem
echo Chưa có bảng địa điểm: trích từ tệp OSM đã lưu, khoảng 1-2 phút...
python -s -m web.backend.trich_dia_diem
:da_co_dia_diem

if defined CHE_DO_DEV goto dev
if exist "web\frontend\dist\index.html" goto chay
echo Chưa có web\frontend\dist: cài gói và build front-end, lần đầu mất vài phút, cần Internet và Node.js...
pushd web\frontend
if not exist node_modules call npm install
call npm run build
popd
:chay
set "TRANG=http://127.0.0.1:8000"
goto mo

:dev
if exist "web\frontend\node_modules" goto da_co_node_modules
pushd web\frontend
call npm install
popd
:da_co_node_modules
start "Front-end Vite" cmd /k "cd /d web\frontend && npm run dev"
set "TRANG=http://localhost:5173"

:mo
echo Đang nạp dữ liệu, khoảng 20-30 giây. Trình duyệt tự mở khi xong. Tắt: bấm Ctrl+C trong cửa sổ này.
if not "%DIA_CHI%"=="0.0.0.0" goto bo_qua_lan
echo.
echo CHẾ ĐỘ MẠNG LAN: điện thoại, máy khác cùng mạng Wi-Fi mở http://IP-của-máy-này:8000
echo Các địa chỉ IP của máy này:
ipconfig | findstr /c:"IPv4"
echo Nếu Windows hỏi tường lửa: cho phép trên mạng riêng - Private network.
echo.
:bo_qua_lan
if defined KHONG_MO goto chay_back_end
start "" /min powershell -NoProfile -Command "while (-not (try { (Invoke-WebRequest http://127.0.0.1:8000/api/suc_khoe -UseBasicParsing -TimeoutSec 2).StatusCode -eq 200 } catch { $false })) { Start-Sleep 1 }; Start-Process $env:TRANG"
:chay_back_end
python -s -m uvicorn web.backend.api:app --host %DIA_CHI% --port 8000
goto het

:thieu_thu_vien
echo Không bật được môi trường conda bus_tphcm, hoặc môi trường thiếu fastapi, uvicorn.
echo Xem mục "Chạy lần đầu trên máy khác" trong web\README.md: bước 3 tạo môi trường, bước 4 cài thư viện cho back-end.
pause

:het
