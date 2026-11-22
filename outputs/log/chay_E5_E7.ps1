# Chạy E5 (hai lần, quy tắc 10) rồi E7 (tuần tự, một tiến trình). Log ở outputs\log\.
$E = "C:\Users\HP\anaconda3\envs\bus_tphcm"
$env:PATH = "$E;$E\Library\bin;$E\Library\mingw-w64\bin;$E\Library\usr\bin;$E\Scripts;" + $env:PATH
$env:PYTHONNOUSERSITE = "1"
$env:PYTHONIOENCODING = "utf-8"
Set-Location "F:\bus_tphcm"
$L = "outputs\log\E5_E7_tien_do.txt"
"Bắt đầu: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File $L -Encoding utf8

& "$E\python.exe" -s -X utf8 -m src.danh_gia.e5_do_nhay *> outputs\log\E5.txt
"EXIT_E5=$LASTEXITCODE $(Get-Date -Format 'HH:mm:ss')" | Out-File $L -Append -Encoding utf8

& "$E\python.exe" -s -X utf8 -m src.danh_gia.e5_do_nhay --lan2 *> outputs\log\E5_lan2.txt
"EXIT_E5_lan2=$LASTEXITCODE $(Get-Date -Format 'HH:mm:ss')" | Out-File $L -Append -Encoding utf8

& "$E\python.exe" -s -X utf8 -m src.danh_gia.e7_toc_do *> outputs\log\E7.txt
"EXIT_E7=$LASTEXITCODE $(Get-Date -Format 'HH:mm:ss')" | Out-File $L -Append -Encoding utf8
"XONG $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" | Out-File $L -Append -Encoding utf8
