@echo off
chcp 65001 >nul
title YouTube Begeni Tahmini API
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py
if not defined PY where python >nul 2>nul && set PY=python
if not defined PY (
  echo  Python bulunamadi. https://www.python.org/downloads/ adresinden kurun.
  pause & exit /b 1
)
echo.
echo  [1/3] Gerekli paketler kontrol ediliyor (ilk seferde birkac dakika surebilir)...
%PY% -m pip install --disable-pip-version-check -q -r api\requirements.txt
if errorlevel 1 (
  echo  Paket kurulumu basarisiz oldu. Internet baglantinizi kontrol edin.
  pause & exit /b 1
)
echo  [2/3] Tarayicida test sayfasi aciliyor: http://127.0.0.1:8000/docs
start "" cmd /c "timeout /t 6 >nul & start http://127.0.0.1:8000/docs"
echo  [3/3] API calisiyor. Kapatmak icin bu pencereyi kapatin ya da Ctrl+C.
echo.
%PY% -m uvicorn api.main:app --host 127.0.0.1 --port 8000
pause
