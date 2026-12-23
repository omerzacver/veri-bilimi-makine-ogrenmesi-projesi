@echo off
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0uygulama\kisayol_olustur.ps1"
timeout /t 3 >nul
