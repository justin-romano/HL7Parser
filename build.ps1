# Build script for HL7 Parser executable
# This script builds a standalone Windows executable using PyInstaller

Write-Host "Building HL7 Parser executable..." -ForegroundColor Green
Write-Host ""

# Check if PyInstaller is installed
try {
    & C:/Python310/python.exe -m PyInstaller --version
} catch {
    Write-Host "PyInstaller not found. Installing..." -ForegroundColor Yellow
    & C:/Python310/python.exe -m pip install pyinstaller
}

Write-Host ""
Write-Host "Building executable with PyInstaller..." -ForegroundColor Green

# Build the executable
& C:/Python310/python.exe -m PyInstaller HL7Parser.spec --clean

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "Build successful!" -ForegroundColor Green
    Write-Host "Executable location: dist\HL7Parser.exe" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "You can now run the application by double-clicking:" -ForegroundColor Yellow
    Write-Host "  dist\HL7Parser.exe" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "Build failed!" -ForegroundColor Red
    exit 1
}
