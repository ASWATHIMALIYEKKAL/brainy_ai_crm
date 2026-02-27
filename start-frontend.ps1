# Start BrainyWorks – Frontend Dev Server
# Run this from the project root on Windows
Write-Host "Starting BrainyWorks Frontend..." -ForegroundColor Cyan

Set-Location -Path "frontend"

# Install node modules if needed
if (-Not (Test-Path "node_modules")) {
    Write-Host "Installing npm packages..." -ForegroundColor Yellow
    npm install
}

Write-Host "`nFrontend running at http://localhost:5173" -ForegroundColor Green
Write-Host "API calls proxied to http://localhost:8000`n" -ForegroundColor Blue
npm run dev
