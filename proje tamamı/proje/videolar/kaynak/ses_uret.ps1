# Seslendirme üretici: seslendirme.txt -> ses\<id>.wav (Windows'un Türkçe sesiyle)
$ErrorActionPreference = "Continue"
$kok = $PSScriptRoot
$cikti = Join-Path $kok "ses"
New-Item -ItemType Directory -Force -Path $cikti | Out-Null
$log = Join-Path $kok "ses_log.txt"
"Basladi: $(Get-Date)" | Out-File -Encoding utf8 $log
$satirlar = Get-Content -Encoding UTF8 (Join-Path $kok "seslendirme.txt") | Where-Object { $_ -match "\|" }

$kullanildi = $false
# 1) Yeni nesil (OneCore) Türkçe ses
try {
    Add-Type -AssemblyName System.Runtime.WindowsRuntime
    [Windows.Media.SpeechSynthesis.SpeechSynthesizer, Windows.Media.SpeechSynthesis, ContentType = WindowsRuntime] | Out-Null
    [Windows.Storage.Streams.DataReader, Windows.Storage.Streams, ContentType = WindowsRuntime] | Out-Null
    $asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
        $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
    function Bekle($islem, $tur) { $t = $asTask.MakeGenericMethod($tur).Invoke($null, @($islem)); $t.Wait(-1) | Out-Null; $t.Result }
    $tum = [Windows.Media.SpeechSynthesis.SpeechSynthesizer]::AllVoices
    foreach ($v in $tum) { "ONECORE|$($v.DisplayName)|$($v.Language)|$($v.Gender)" | Out-File -Append -Encoding utf8 $log }
    $tr = $tum | Where-Object { $_.Language -eq 'tr-TR' } | Select-Object -First 1
    if ($tr) {
        $sentez = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
        $sentez.Voice = $tr
        foreach ($s in $satirlar) {
            $id, $metin = $s.Split("|", 2)
            $akis = Bekle ($sentez.SynthesizeTextToStreamAsync($metin)) ([Windows.Media.SpeechSynthesis.SpeechSynthesisStream])
            $okuyucu = New-Object Windows.Storage.Streams.DataReader($akis.GetInputStreamAt(0))
            Bekle ($okuyucu.LoadAsync([uint32]$akis.Size)) ([uint32]) | Out-Null
            $bayt = New-Object byte[] ([int]$akis.Size)
            $okuyucu.ReadBytes($bayt)
            [IO.File]::WriteAllBytes((Join-Path $cikti "$id.wav"), $bayt)
        }
        "KULLANILAN|ONECORE|$($tr.DisplayName)" | Out-File -Append -Encoding utf8 $log
        $kullanildi = $true
    }
} catch { "ONECORE_HATA|$($_.Exception.Message)" | Out-File -Append -Encoding utf8 $log }

# 2) Klasik (SAPI) ses
if (-not $kullanildi) {
    try {
        Add-Type -AssemblyName System.Speech
        $sapi = New-Object System.Speech.Synthesis.SpeechSynthesizer
        foreach ($v in $sapi.GetInstalledVoices()) { "SAPI|$($v.VoiceInfo.Name)|$($v.VoiceInfo.Culture)" | Out-File -Append -Encoding utf8 $log }
        $tr = $sapi.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -eq 'tr-TR' } | Select-Object -First 1
        if ($tr) { $sapi.SelectVoice($tr.VoiceInfo.Name) }
        foreach ($s in $satirlar) {
            $id, $metin = $s.Split("|", 2)
            $sapi.SetOutputToWaveFile((Join-Path $cikti "$id.wav"))
            $sapi.Speak($metin)
        }
        $sapi.SetOutputToNull()
        "KULLANILAN|SAPI|$($sapi.Voice.Name)" | Out-File -Append -Encoding utf8 $log
    } catch { "SAPI_HATA|$($_.Exception.Message)" | Out-File -Append -Encoding utf8 $log }
}
"Bitti: $(Get-Date)" | Out-File -Append -Encoding utf8 $log
