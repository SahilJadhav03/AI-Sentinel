# AI Sentinel Desktop - Build Script (PowerShell)
# Builds executable using PyInstaller

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "AI Sentinel Desktop - Build Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if virtual environment exists
if (-Not (Test-Path "venv")) {
    Write-Host "ERROR: Virtual environment not found!" -ForegroundColor Red
    Write-Host "Please run setup.ps1 first." -ForegroundColor Yellow
    Read-Host "Press Enter to exit"
    exit 1
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Install desktop requirements
Write-Host ""
Write-Host "Installing desktop dependencies..." -ForegroundColor Yellow
pip install -q -r requirements.txt
pip install -q -r requirements-desktop.txt

# Run PyInstaller
Write-Host ""
Write-Host "Building executable with PyInstaller..." -ForegroundColor Yellow
pyinstaller AI_Sentinel.spec --clean

# Check if build succeeded
if (Test-Path "dist\AI_Sentinel.exe") {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "Build successful!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Executable: dist\AI_Sentinel.exe" -ForegroundColor White
    Write-Host ""
    Write-Host "To create installer:" -ForegroundColor Yellow
    Write-Host "1. Install Inno Setup from https://jrsoftware.org/isdl.php" -ForegroundColor White
    Write-Host "2. Run: iscc installer.iss" -ForegroundColor White
    Write-Host ""
    
    # Get file size
    $fileSize = (Get-Item "dist\AI_Sentinel.exe").Length / 1MB
    Write-Host "Executable size: $([math]::Round($fileSize, 2)) MB" -ForegroundColor Cyan
}
else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "Build FAILED!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "Check the console output above for errors." -ForegroundColor Yellow
    Write-Host ""
}

Write-Host ""
Read-Host "Press Enter to exit"
