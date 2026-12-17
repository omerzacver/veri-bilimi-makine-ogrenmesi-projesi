@echo off
chcp 65001 >nul
cd /d "%~dp0uygulama"
where pyw >nul 2>nul && (start "" pyw "youtube_begeni_tahmin.pyw" & exit /b)
where pythonw >nul 2>nul && (start "" pythonw "youtube_begeni_tahmin.pyw" & exit /b)
echo.
echo  Python bulunamadi.
echo  Uygulamanin calismasi icin Python gerekiyor:
echo  https://www.python.org/downloads/  adresinden indirip kurun
echo  (kurulumda "Add python.exe to PATH" kutusunu isaretleyin).
echo.
pause
