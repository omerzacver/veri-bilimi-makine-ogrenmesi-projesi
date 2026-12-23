@echo off
chcp 65001 >nul
title YouTube Begeni Tahmini - API Testi
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
set PY=
where py >nul 2>nul && set PY=py
if not defined PY where python >nul 2>nul && set PY=python
echo  Paketler kontrol ediliyor...
%PY% -m pip install --disable-pip-version-check -q --no-warn-script-location -r api\requirements.txt > api\api_test_kurulum.txt 2>&1
netstat -ano | findstr "127.0.0.1:8000" | findstr "LISTENING" >nul
if errorlevel 1 (
  echo  API arka planda baslatiliyor...
  start "YouTube Begeni Tahmini API" /min cmd /c "%PY% -m uvicorn api.main:app --host 127.0.0.1 --port 8000 > api\api_sunucu_log.txt 2>&1"
) else (
  echo  API zaten calisiyor.
)
echo  API'nin acilmasi bekleniyor ve test ediliyor...
echo.
%PY% api\api_test.py > api\api_test_cikti.txt 2>&1
type api\api_test_cikti.txt
echo.
echo  Sonuclar api\api_test_sonucu.txt dosyasina yazildi.
echo  Test sayfasi: http://127.0.0.1:8000/docs
start http://127.0.0.1:8000/docs
pause
