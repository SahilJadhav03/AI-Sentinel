@echo off
REM AI Sentinel Desktop - Build Script
REM Builds executable using PyInstaller

echo ========================================
echo AI Sentinel Desktop - Build Script
echo ========================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo ERROR: Virtual environment not found!
    echo Please run setup.ps1 first.
    pause
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install desktop requirements
echo.
echo Installing desktop dependencies...
pip install -r requirements.txt
pip install -r requirements-desktop.txt

REM Run PyInstaller
echo.
echo Building executable with PyInstaller...
pyinstaller AI_Sentinel.spec --clean

REM Check if build succeeded
if exist "dist\AI_Sentinel.exe" (
    echo.
    echo ========================================
    echo Build successful!
    echo ========================================
    echo.
    echo Executable: dist\AI_Sentinel.exe
    echo.
    echo To create installer, install Inno Setup and run:
    echo   iscc installer.iss
    echo.
) else (
    echo.
    echo ========================================
    echo Build FAILED!
    echo ========================================
    echo Check the console output above for errors.
    echo.
)

pause
