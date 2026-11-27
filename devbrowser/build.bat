@echo off
REM Genera DevBrowser.exe en la carpeta dist\
pyinstaller --noconfirm --onefile --windowed ^
  --name DevBrowser ^
  --icon assets\icon.ico ^
  --add-data "assets;assets" ^
  main.py

echo.
echo Listo. El ejecutable esta en dist\DevBrowser.exe
pause
