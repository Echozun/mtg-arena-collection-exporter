# Create password-protected package to avoid antivirus flags
# Requires 7-Zip: https://www.7-zip.org/download.html

param(
    [string]$Password = "MTGArena2026"
)

Write-Host "Creating encrypted package..." -ForegroundColor Cyan
Write-Host "Password: $Password" -ForegroundColor Yellow
Write-Host ""

# Check if 7-Zip is installed
$7zipPath = "C:\Program Files\7-Zip\7z.exe"
if (-not (Test-Path $7zipPath)) {
    Write-Host "ERROR: 7-Zip not found at $7zipPath" -ForegroundColor Red
    Write-Host "Please install 7-Zip from https://www.7-zip.org/download.html" -ForegroundColor Yellow
    exit 1
}

# Create encrypted archive
$sourceFolder = "MTG_Arena_Exporter_Portable"
$outputFile = "MTG_Arena_Exporter_Portable_ENCRYPTED.7z"

if (-not (Test-Path $sourceFolder)) {
    Write-Host "ERROR: Source folder not found: $sourceFolder" -ForegroundColor Red
    Write-Host "Run build_portable_windows.ps1 first!" -ForegroundColor Yellow
    exit 1
}

Write-Host "Compressing and encrypting..." -ForegroundColor Green
& $7zipPath a -t7z -p"$Password" -mhe=on "$outputFile" "$sourceFolder\*"

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "================================================" -ForegroundColor Green
    Write-Host "Encrypted package created successfully!" -ForegroundColor Green
    Write-Host "================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "File: $outputFile" -ForegroundColor Cyan
    Write-Host "Password: $Password" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Tell your friends:" -ForegroundColor White
    Write-Host "1. Download the .7z file" -ForegroundColor White
    Write-Host "2. Extract with 7-Zip (or WinRAR)" -ForegroundColor White
    Write-Host "3. Password: $Password" -ForegroundColor Yellow
    Write-Host "4. Run LAUNCH.bat" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "ERROR: Failed to create encrypted archive" -ForegroundColor Red
}
