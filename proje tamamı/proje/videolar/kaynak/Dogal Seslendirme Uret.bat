@echo off
chcp 65001 >nul
title Dogal seslendirme uretiliyor
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py
if not defined PY set PY=python
echo  edge-tts kuruluyor...
%PY% -m pip install --disable-pip-version-check -q --no-warn-script-location edge-tts > ses_dogal_kurulum.txt 2>&1
echo  Sesler uretiliyor (internet gerekir)...
%PY% ses_uret_dogal.py
echo  Bitti. Bu pencereyi kapatabilirsiniz.
timeout /t 5 >nul
