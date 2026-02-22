# AI Sentinel Setup Script (PowerShell)
# Automates initial setup for local development on Windows

Write-Host "🛡️  AI Sentinel - Setup Script" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
Write-Host "✓ Found $pythonVersion" -ForegroundColor Green

# Create virtual environment
Write-Host ""
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
if (-Not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "✓ Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "✓ Virtual environment already exists" -ForegroundColor Green
}

# Activate virtual environment
Write-Host ""
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
& .\venv\Scripts\Activate.ps1

# Upgrade pip
Write-Host ""
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet
Write-Host "✓ pip upgraded" -ForegroundColor Green

# Install dependencies
Write-Host ""
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet
Write-Host "✓ Dependencies installed" -ForegroundColor Green

# Create .env file
Write-Host ""
if (-Not (Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "✓ .env file created" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  IMPORTANT: Edit .env and add your API keys:" -ForegroundColor Red
    Write-Host "   - OPENAI_API_KEY" -ForegroundColor Yellow
    Write-Host "   - API_KEY (create a secure random key)" -ForegroundColor Yellow
    Write-Host "   - API_SECRET_KEY (minimum 32 characters)" -ForegroundColor Yellow
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

# Create __init__.py files
Write-Host ""
Write-Host "Creating Python package structure..." -ForegroundColor Yellow
@(
    "app\__init__.py",
    "app\config\__init__.py",
    "app\filters\__init__.py",
    "app\gateway\__init__.py",
    "app\models\__init__.py",
    "app\services\__init__.py",
    "tests\__init__.py"
) | ForEach-Object {
    if (-Not (Test-Path $_)) {
        New-Item -ItemType File -Path $_ -Force | Out-Null
    }
}
Write-Host "✓ Package structure created" -ForegroundColor Green

Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Edit .env file with your API keys" -ForegroundColor White
Write-Host "2. Run: .\venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "3. Run: uvicorn app.main:app --reload" -ForegroundColor White
Write-Host "4. Visit: http://localhost:8000/docs" -ForegroundColor White
Write-Host ""
