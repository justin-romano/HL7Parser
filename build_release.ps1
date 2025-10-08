# Build script for HL7 Parser executable
Write-Host "Building HL7 Parser executable..." -ForegroundColor Green

# Clean previous builds
if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist"
}
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
}

# Build the executable
pyinstaller hl7_parser.spec

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nBuild successful!" -ForegroundColor Green
    Write-Host "Executable location: dist\HL7Parser.exe" -ForegroundColor Cyan
    
    # Create a release folder
    if (!(Test-Path "release")) {
        New-Item -ItemType Directory -Path "release" | Out-Null
    }
    
    # Copy executable to release folder
    Copy-Item "dist\HL7Parser.exe" "release\" -Force
    
    # Copy sample files
    Copy-Item "sample_*.hl7" "release\" -Force -ErrorAction SilentlyContinue
    
    # Create README for release
    @"
HL7 Message Parser & Tree Viewer v1.0
=====================================

A Windows desktop application for parsing and analyzing HL7 messages.

To run:
-------
Simply double-click HL7Parser.exe

Features:
---------
- Parse HL7 messages with detailed tree visualization
- Field metadata with descriptive names
- Accurate position tracking and highlighting
- Click tree nodes to highlight corresponding text
- Validation with error highlighting
- Load/Save HL7 files
- Sample messages included

Author: Justin Romaine - Titanium Solutions
"@ | Out-File "release\README.txt" -Encoding UTF8
    
    Write-Host "`nRelease package created in 'release' folder" -ForegroundColor Green
} else {
    Write-Host "`nBuild failed!" -ForegroundColor Red
}
