# YouTube Begeni Tahmini - tek tikla kurulum
# 1) Python'u bulur (yoksa winget ile kurar)  2) Projeyi masaustune kopyalar
# 3) Gerekli paketleri kurar  4) Masaustune uygulama kisayolu koyar  5) Uygulamayi acar
$ErrorActionPreference = "Continue"
$Host.UI.RawUI.WindowTitle = "YouTube Begeni Tahmini - Kurulum"
$kaynak = Split-Path -Parent $PSScriptRoot          # zip'ten cikan "proje" klasoru
$masaustu = [Environment]::GetFolderPath("Desktop")
$hedef = Join-Path $masaustu "YouTube Begeni Tahmini Projesi"

function Baslik($n, $metin) { Write-Host ""; Write-Host " [$n/5] $metin" -ForegroundColor Cyan }
function PathYenile {
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
}
function PythonBul {
    foreach ($ad in @("py", "python")) {
        $k = Get-Command $ad -ErrorAction SilentlyContinue
        if ($k -and $k.Source -notlike "*WindowsApps*") {
            $s = & $ad -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
            if ($s -and [version]$s -ge [version]"3.10") { return $ad }
        }
    }
    return $null
}

Write-Host ""
Write-Host " ==============================================" -ForegroundColor Yellow
Write-Host "   YouTube Begeni Tahmini - Kurulum" -ForegroundColor Yellow
Write-Host "   Omer Yasin Ekici - 363425022" -ForegroundColor Yellow
Write-Host " ==============================================" -ForegroundColor Yellow

# 1) Python
Baslik 1 "Python kontrol ediliyor..."
$py = PythonBul
if (-not $py) {
    Write-Host "   Python bulunamadi, otomatik kuruluyor (winget)..." -ForegroundColor Yellow
    if (Get-Command winget -ErrorAction SilentlyContinue) {
        winget install -e --id Python.Python.3.12 --scope user --silent --accept-package-agreements --accept-source-agreements
        PathYenile
        $py = PythonBul
    }
}
if (-not $py) {
    Write-Host ""
    Write-Host "   Python otomatik kurulamadi." -ForegroundColor Red
    Write-Host "   Acilan sayfadan Python'u indirip kurun; kurulumda" -ForegroundColor Red
    Write-Host "   'Add python.exe to PATH' kutusunu isaretleyin, sonra KURULUM'u tekrar calistirin." -ForegroundColor Red
    Start-Process "https://www.python.org/downloads/"
    Read-Host "   Kapatmak icin Enter"
    exit 1
}
Write-Host ("   Tamam: " + (& $py --version)) -ForegroundColor Green

# 2) Kopyalama
Baslik 2 "Proje masaustune kopyalaniyor..."
New-Item -ItemType Directory -Force -Path $hedef | Out-Null
robocopy "$kaynak" "$hedef" /E /NFL /NDL /NJH /NJS /NP /XD kurulum | Out-Null
if ($LASTEXITCODE -ge 8) { Write-Host "   Kopyalama hatasi (kod $LASTEXITCODE)." -ForegroundColor Red; Read-Host "   Enter"; exit 1 }
Write-Host "   Tamam: $hedef" -ForegroundColor Green

# 3) Paketler (notebook'lar ve API icin; uygulama bunlarsiz da calisir)
Baslik 3 "Paketler kuruluyor (ilk seferde birkac dakika surebilir)..."
& $py -m pip install --disable-pip-version-check -q --no-warn-script-location -r (Join-Path $hedef "requirements.txt")
if ($LASTEXITCODE -eq 0) { Write-Host "   Tamam." -ForegroundColor Green }
else { Write-Host "   Bazi paketler kurulamadi (internet?). Masaustu uygulamasi yine de calisir." -ForegroundColor Yellow }

# 4) Kisayol
Baslik 4 "Masaustune kisayol ekleniyor..."
& powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $hedef "uygulama\kisayol_olustur.ps1")

# 5) Ac
Baslik 5 "Uygulama aciliyor..."
Start-Process explorer.exe $hedef
Start-Process -FilePath (Join-Path $hedef "YouTube Begeni Tahmini.bat") -WorkingDirectory $hedef -WindowStyle Hidden
Write-Host ""
Write-Host " Kurulum bitti!" -ForegroundColor Green
Write-Host "  - Masaustu: 'YouTube Begeni Tahmini Projesi' klasoru"
Write-Host "  - Masaustu: 'YouTube Begeni Tahmini' kisayolu (uygulama)"
Write-Host "  - API icin klasordeki 'API Baslat.bat'"
Write-Host ""
Read-Host " Kapatmak icin Enter"
