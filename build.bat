@echo off
setlocal
cd /d "%~dp0"
py -3.12 -m PyInstaller --version >nul 2>&1
if errorlevel 1 (
    echo Python 3.12 and PyInstaller are required. Install PyInstaller with:
    echo py -3.12 -m pip install pyinstaller
    exit /b 1
)
py -3.12 -m PyInstaller --noconfirm --onefile --console --name "Tishina-Guard" --add-data "report.html;." "tishina_guard.py"
if errorlevel 1 exit /b 1
echo Built dist\Tishina-Guard.exe
