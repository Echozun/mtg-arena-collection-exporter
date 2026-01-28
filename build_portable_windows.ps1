# MTG Arena Collection Exporter - Portable Package Builder
# Run this on Windows with: powershell -ExecutionPolicy Bypass -File build_portable_windows.ps1

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "MTG Arena Exporter - Portable Package Builder" -ForegroundColor Cyan
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

$distFolder = "MTG_Arena_Exporter_Portable"
$pythonVersion = "3.10.11"
$pythonUrl = "https://www.python.org/ftp/python/$pythonVersion/python-$pythonVersion-embed-amd64.zip"
$getpipUrl = "https://bootstrap.pypa.io/get-pip.py"

# Clean previous build
if (Test-Path $distFolder) {
    Write-Host "Cleaning previous build..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force $distFolder
}

Write-Host "Creating distribution folder..." -ForegroundColor Green
New-Item -ItemType Directory -Path $distFolder | Out-Null
New-Item -ItemType Directory -Path "$distFolder\data" | Out-Null

# Download Python embeddable
Write-Host "Downloading Python embeddable..." -ForegroundColor Green
$pythonZip = "$env:TEMP\python-embed.zip"
Invoke-WebRequest -Uri $pythonUrl -OutFile $pythonZip

Write-Host "Extracting Python..." -ForegroundColor Green
Expand-Archive -Path $pythonZip -DestinationPath "$distFolder\python" -Force
Remove-Item $pythonZip

# Enable pip in embeddable Python
$pthFile = Get-ChildItem "$distFolder\python\*._pth" | Select-Object -First 1
if ($pthFile) {
    $content = Get-Content $pthFile.FullName
    $content = $content -replace "#import site", "import site"
    $content | Set-Content $pthFile.FullName
}

# Download and install pip
Write-Host "Installing pip..." -ForegroundColor Green
Invoke-WebRequest -Uri $getpipUrl -OutFile "$distFolder\python\get-pip.py"
& "$distFolder\python\python.exe" "$distFolder\python\get-pip.py" --no-warn-script-location

# Install requests
Write-Host "Installing dependencies..." -ForegroundColor Green
& "$distFolder\python\python.exe" -m pip install --target="$distFolder\python\Lib\site-packages" requests --no-warn-script-location

# Copy application files
Write-Host "Copying application files..." -ForegroundColor Green
Copy-Item "arena_exporter.py" "$distFolder\"
Copy-Item -Recurse "src" "$distFolder\"
Copy-Item -Recurse "bin" "$distFolder\"

# Copy documentation
Copy-Item "README.md" "$distFolder\"
Copy-Item "QUICKSTART.md" "$distFolder\"

# Create launcher
$launcherContent = @"
@echo off
REM MTG Arena Collection Exporter - Portable Edition
echo.
echo ================================================
echo MTG Arena Collection Exporter
echo ================================================
echo.
echo Starting application...
echo.

REM Get script directory
set SCRIPT_DIR=%~dp0

REM Check if Arena is running
tasklist /FI "IMAGENAME eq MTGA.exe" 2>NUL | find /I /N "MTGA.exe">NUL
if "%ERRORLEVEL%"=="1" (
    echo WARNING: MTG Arena is not running!
    echo Please start Arena first, then run this again.
    echo.
    pause
    exit /b 1
)

REM Launch the application
"%SCRIPT_DIR%python\python.exe" "%SCRIPT_DIR%arena_exporter.py"

if errorlevel 1 (
    echo.
    echo Application closed with errors.
    pause
)
"@
Set-Content -Path "$distFolder\LAUNCH.bat" -Value $launcherContent

# Create README for users
$userReadme = @"
# MTG Arena Collection Exporter - Portable Edition

## Quick Start

1. Make sure MTG Arena is running
2. Open your Collection tab in Arena (browse some cards)
3. Double-click LAUNCH.bat
4. Wait for the GUI to open
5. Click Scan Collection button
6. Click Copy to Clipboard or Save to File

## What's In This Package

- LAUNCH.bat - Double-click this to start
- python/ - Portable Python (no installation needed)
- arena_exporter.py - Main application
- src/ - Application modules
- bin/ - mtga-tracker-daemon (reads Arena memory)
- data/ - Cache and output files (created on first run)

## No Installation Required!

This package is completely portable:
- No Python installation needed
- No admin rights needed
- Just extract and run!

## First Run

The first time you scan, it will:
1. Start the daemon automatically
2. Fetch card names from Scryfall API (takes 2-3 minutes)
3. Cache card data locally for future scans

Subsequent scans are instant!

## Features

- Dark mode by default (toggle with button)
- Real-time progress bar
- Shows total cards and skipped tokens/cosmetics
- Export to text file or copy to clipboard
- Format: quantity name (SET) number

## Troubleshooting

### Daemon wont start
- Make sure Arena is running FIRST
- Try running Arena as Administrator
- Check Windows Firewall settings

### No cards found
- Open Arena Collection tab
- Browse through cards for 10-15 seconds
- Arena loads collection lazily
- Try scanning again

### Antivirus warning
- Some antivirus may flag the daemon
- Its safe - its an open-source tool
- You may need to add an exception

## Privacy & Safety

- Everything runs on your computer
- No data sent anywhere (except Scryfall for card names)
- The daemon only reads memory (read-only, safe)
- Open source: https://github.com/frcaton/mtga-tracker-daemon

## System Requirements

- Windows 10 or later (64-bit)
- MTG Arena installed
- ~100MB disk space
- Internet connection (for card name lookups)

## Support

For issues or questions, see README.md and QUICKSTART.md

## Version

Portable Edition - Built $(Get-Date -Format 'yyyy-MM-dd')
Python $pythonVersion embeddable
"@
Set-Content -Path "$distFolder\README.txt" -Value $userReadme

# Create zip file
Write-Host "Creating zip file..." -ForegroundColor Green
$zipFile = "MTG_Arena_Exporter_Portable.zip"
if (Test-Path $zipFile) {
    Remove-Item $zipFile
}
Compress-Archive -Path "$distFolder\*" -DestinationPath $zipFile

Write-Host ""
Write-Host "================================================" -ForegroundColor Green
Write-Host "Portable package created successfully!" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Distribution folder: $distFolder" -ForegroundColor Cyan
Write-Host "Zip file: $zipFile" -ForegroundColor Cyan
Write-Host ""
Write-Host "Package contents:" -ForegroundColor Yellow
Write-Host "  - LAUNCH.bat (double-click to run)"
Write-Host "  - python/ (portable Python)"
Write-Host "  - arena_exporter.py and src/"
Write-Host "  - bin/ (daemon)"
Write-Host "  - Documentation files"
Write-Host ""
Write-Host "Share the ZIP file with friends!" -ForegroundColor Green
Write-Host "They extract and double-click LAUNCH.bat" -ForegroundColor Green
Write-Host ""
