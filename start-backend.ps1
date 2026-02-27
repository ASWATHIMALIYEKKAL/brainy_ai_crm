# Start BrainyWorks - Backend Dev Server
Write-Host "Starting BrainyWorks Backend..." -ForegroundColor Cyan

# Change to backend directory
cd backend

# Create .env if it doesn't exist
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
    } else {
        New-Item -Path ".env" -ItemType File
    }
}

# Create virtual environment if it doesn't exist
function Get-PreferredPythonCommand {
    # Prefer Python 3.12 (wheels available for common deps on Windows)
    try {
        $py312 = (py -3.12 -c "import sys; print(sys.executable)" 2>$null)
        if ($LASTEXITCODE -eq 0 -and $py312) {
            return "py -3.12"
        }
    } catch {}

    # Fallback to default python on PATH
    return "python"
}

function Test-VenvPythonVersion {
    param(
        [string]$PythonExe
    )

    try {
        $ver = & $PythonExe -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
        if ($LASTEXITCODE -ne 0 -or -not $ver) { return $false }
        # Accept 3.12 or 3.11 (if present)
        return ($ver -eq "3.12" -or $ver -eq "3.11")
    } catch {
        return $false
    }
}

$pythonCmd = Get-PreferredPythonCommand

# Create (or recreate) virtual environment
if (Test-Path ".venv\Scripts\python.exe") {
    $venvPython = Join-Path (Get-Location) ".venv\Scripts\python.exe"
    if (-not (Test-VenvPythonVersion -PythonExe $venvPython)) {
        Write-Host "Existing .venv uses an incompatible Python. Recreating with Python 3.12..." -ForegroundColor Yellow
        Remove-Item -Recurse -Force ".venv"
    }
}

if (-not (Test-Path ".venv")) {
    Write-Host "Creating virtual environment (using $pythonCmd)..." -ForegroundColor Yellow
    Invoke-Expression "$pythonCmd -m venv .venv"
}

# Activate virtual environment
# Using the full path to avoid any confusion
$activateScript = Join-Path (Get-Location) ".venv\Scripts\Activate.ps1"
if (Test-Path $activateScript) {
    & $activateScript
} else {
    Write-Host "Error: Could not find activation script at $activateScript" -ForegroundColor Red
    exit 1
}

# Install requirements
Write-Host "Checking dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt

# Run the app
Write-Host "Backend starting at http://localhost:8000" -ForegroundColor Green
uvicorn main:app --reload --host 0.0.0.0 --port 8000
