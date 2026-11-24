# Tải bản đồ nền khu vực TP.HCM để web chạy được khi KHÔNG có Internet.
# Chỉ cần chạy MỘT lần, lúc đang có mạng. Kết quả nằm trong public\ban_do\ (khoảng 100–300 MB).
# Chạy: npm run ban-do-offline (trong thư mục web\frontend)
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Set-Location -Path $PSScriptRoot

# Vùng lấy bản đồ: toàn mạng xe buýt (TP.HCM, Bình Dương, Bà Rịa - Vũng Tàu cũ, Long An, Đồng Nai, Tây Ninh, Tiền Giang)
$VUNG = '105.9,10.2,107.7,11.7'      # kinh độ nhỏ, vĩ độ nhỏ, kinh độ lớn, vĩ độ lớn
$MUC_PHONG_TO = 15                   # mức chi tiết lớn nhất; lớn hơn nữa bản đồ tự phóng từ mức 15

New-Item -ItemType Directory -Force -Path 'public\ban_do', 'tools' | Out-Null

Write-Host '1/4  Kiểm tra các gói npm (pmtiles, @protomaps/basemaps, @fontsource/be-vietnam-pro)...'
if (-not (Test-Path 'node_modules\pmtiles') -or -not (Test-Path 'node_modules\@protomaps\basemaps') -or -not (Test-Path 'node_modules\@fontsource\be-vietnam-pro')) {
    npm install
    if ($LASTEXITCODE -ne 0) { throw 'npm install bị lỗi.' }
}

Write-Host '2/4  Tải công cụ pmtiles (go-pmtiles) từ GitHub...'
$exe = Get-ChildItem -Path 'tools' -Recurse -Filter 'pmtiles.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $exe) {
    $ban = Invoke-RestMethod -UseBasicParsing -Uri 'https://api.github.com/repos/protomaps/go-pmtiles/releases/latest' -Headers @{ 'User-Agent' = 'tai-ban-do' }
    $goi = $ban.assets | Where-Object { $_.name -like '*Windows_x86_64.zip' } | Select-Object -First 1
    if (-not $goi) { throw 'Không tìm thấy bản go-pmtiles cho Windows trên GitHub.' }
    Invoke-WebRequest -UseBasicParsing -Uri $goi.browser_download_url -OutFile 'tools\pmtiles.zip'
    Expand-Archive -Force -Path 'tools\pmtiles.zip' -DestinationPath 'tools\pmtiles'
    $exe = Get-ChildItem -Path 'tools' -Recurse -Filter 'pmtiles.exe' | Select-Object -First 1
}
Write-Host "     -> $($exe.FullName)"

Write-Host '3/4  Cắt bản đồ nền vùng TP.HCM từ bản dựng mới nhất của Protomaps (vài phút)...'
$nguon = $null
try {
    $ds = Invoke-RestMethod -UseBasicParsing -Uri 'https://build-metadata.protomaps.dev/builds.json'
    $moi = $ds | Sort-Object key | Select-Object -Last 1
    if ($moi.key) { $nguon = "https://build.protomaps.com/$($moi.key)" }
} catch { }
if (-not $nguon) {
    for ($i = 0; $i -lt 21 -and -not $nguon; $i++) {
        $ngay = (Get-Date).AddDays(-$i).ToString('yyyyMMdd')
        try {
            Invoke-WebRequest -UseBasicParsing -Method Head -Uri "https://build.protomaps.com/$ngay.pmtiles" | Out-Null
            $nguon = "https://build.protomaps.com/$ngay.pmtiles"
        } catch { }
    }
}
if (-not $nguon) { throw 'Không tìm được bản dựng bản đồ của Protomaps. Kiểm tra Internet rồi chạy lại.' }
Write-Host "     nguồn: $nguon"
& $exe.FullName extract $nguon 'public\ban_do\tphcm.pmtiles' "--bbox=$VUNG" "--maxzoom=$MUC_PHONG_TO"
if ($LASTEXITCODE -ne 0) { throw 'pmtiles extract bị lỗi.' }

Write-Host '4/4  Tải phông chữ và biểu tượng của bản đồ...'
node scripts\tai_tai_nguyen_ban_do.mjs
if ($LASTEXITCODE -ne 0) { throw 'Tải phông chữ / biểu tượng bị lỗi.' }

$co = (Get-Item 'public\ban_do\tphcm.pmtiles').Length / 1MB
Write-Host ('XONG. Bản đồ nền: {0:N0} MB. Tắt và chạy lại "npm run dev" để web dùng bản đồ trên máy.' -f $co)
