# YouTube Beğeni Tahmini — masaüstüne kısayol oluşturur
$uygulama = $PSScriptRoot
$py = (Get-Command pyw.exe -ErrorAction SilentlyContinue).Source
if (-not $py) { $py = (Get-Command pythonw.exe -ErrorAction SilentlyContinue).Source }
if (-not $py) {
    Write-Host "Python bulunamadi. https://www.python.org/downloads/ adresinden kurun."
    exit 1
}
$masaustu = [Environment]::GetFolderPath("Desktop")
$ws = New-Object -ComObject WScript.Shell
$k = $ws.CreateShortcut((Join-Path $masaustu "YouTube Beğeni Tahmini.lnk"))
$k.TargetPath = $py
$k.Arguments = '"' + (Join-Path $uygulama "youtube_begeni_tahmin.pyw") + '"'
$k.WorkingDirectory = $uygulama
$k.IconLocation = (Join-Path $uygulama "ikon.ico") + ",0"
$k.Description = "YouTube Beğeni Tahmini — Ömer Yasin Ekici"
$k.Save()
Write-Host "Kisayol masaustune eklendi: YouTube Beğeni Tahmini"
