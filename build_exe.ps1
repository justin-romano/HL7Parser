# Build script for creating Windows executable
# This will create a standalone .exe file in the 'dist' folder

Write-Host "Building HL7 Parser Windows Executable..." -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Write-Host ""

# Clean previous builds
if (Test-Path "build") {
    Write-Host "Cleaning old build directory..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "build"
}

if (Test-Path "dist") {
    Write-Host "Cleaning old dist directory..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "dist"
}

Write-Host ""
Write-Host "Building executable with PyInstaller..." -ForegroundColor Cyan

# Build using PyInstaller
C:/Python310/python.exe -m PyInstaller --clean --noconfirm HL7Parser.spec

Write-Host ""
if (Test-Path "dist\HL7Parser.exe") {
    Write-Host "==========================================" -ForegroundColor Green
    Write-Host "Build completed successfully!" -ForegroundColor Green
    Write-Host "==========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Executable location: dist\HL7Parser.exe" -ForegroundColor Cyan
    Write-Host ""
    
    # Get file size
    $fileSize = (Get-Item "dist\HL7Parser.exe").Length / 1MB
    Write-Host ("File size: {0:N2} MB" -f $fileSize) -ForegroundColor Cyan
    Write-Host ""
    Write-Host "You can now run: .\dist\HL7Parser.exe" -ForegroundColor Yellow
} else {
    Write-Host "Build failed! Check the output above for errors." -ForegroundColor Red
}
