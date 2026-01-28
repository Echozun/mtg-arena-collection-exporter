# GitHub Repository Setup Guide

## Step 1: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `mtg-arena-collection-exporter`
3. Description: `Export your MTG Arena collection to text format - Simple GUI tool with no installation required`
4. Public repository (so friends can download)
5. **DON'T** initialize with README (we have our own)
6. Click "Create repository"

## Step 2: Initialize Git Repository

**From your project folder:**

```bash
cd ~/personal-assistant/mtg-deck-builder

# Initialize git
git init

# Create .gitignore
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
.venv/
venv/
*.egg-info/

# Data files
data/collection.json
data/card_cache.json
data/debug_*.txt

# Builds
dist/
build/
*.spec
MTG_Arena_Exporter_Portable/
*.zip
*.7z
*.tar.gz

# OS
.DS_Store
Thumbs.db

# Backups
*backup*
EOF

# Add all files
git add .

# First commit
git commit -m "Initial commit: MTG Arena Collection Exporter"

# Connect to GitHub (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/mtg-arena-collection-exporter.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Build the Portable Package

**On Windows:**

```powershell
cd \\wsl$\Ubuntu\home\echo\personal-assistant\mtg-deck-builder
powershell -ExecutionPolicy Bypass -File build_portable_windows.ps1
```

This creates: `MTG_Arena_Exporter_Portable.zip`

## Step 4: Create GitHub Release

### Option A: Web Interface (Easier)

1. Go to your repo: `https://github.com/YOUR_USERNAME/mtg-arena-collection-exporter`
2. Click "Releases" → "Create a new release"
3. Tag version: `v1.0.0`
4. Release title: `MTG Arena Collection Exporter v1.0.0`
5. Description:

```markdown
# MTG Arena Collection Exporter v1.0.0

Export your MTG Arena collection to text format with a simple GUI.

## Features
✨ No installation required - portable package
🎨 Dark mode by default
📋 Copy to clipboard or save to file
⚡ Smart caching for fast subsequent scans
🎯 Filters out tokens/cosmetics automatically

## Quick Start
1. Download `MTG_Arena_Exporter_Portable.zip` below
2. Extract anywhere
3. Make sure MTG Arena is running
4. Double-click `LAUNCH.bat`
5. Click "Scan Collection"

## System Requirements
- Windows 10 or later (64-bit)
- MTG Arena installed
- ~100MB disk space

## Note About Antivirus
Some antivirus software may flag the included daemon (mtga-tracker-daemon.exe) as suspicious. This is a **false positive**. The daemon is an open-source tool used by thousands of Arena players to read game memory safely.

- Source: https://github.com/frcaton/mtga-tracker-daemon
- License: MIT (open source)
- Safe: Read-only memory access

You may need to add an exception in your antivirus or click "Keep file" when downloading.

## What's Included
- Portable Python runtime (no installation needed)
- MTG Arena Collection Exporter GUI
- mtga-tracker-daemon (memory reader)
- Full documentation

## Support
See README.md and QUICKSTART.md in the package for full documentation and troubleshooting.
```

6. Attach file: Upload `MTG_Arena_Exporter_Portable.zip`
7. Click "Publish release"

### Option B: Command Line (Using GitHub CLI)

```bash
# Install GitHub CLI first: https://cli.github.com/

# Create release
gh release create v1.0.0 \
  MTG_Arena_Exporter_Portable.zip \
  --title "MTG Arena Collection Exporter v1.0.0" \
  --notes "See description above"
```

## Step 5: Share with Friends

Send them the direct link:
```
https://github.com/YOUR_USERNAME/mtg-arena-collection-exporter/releases/download/v1.0.0/MTG_Arena_Exporter_Portable.zip
```

Or just send:
```
https://github.com/YOUR_USERNAME/mtg-arena-collection-exporter/releases/latest
```

## Benefits of GitHub Releases

✅ **Trusted source** - GitHub is whitelisted by most antivirus
✅ **Version control** - Easy to update and track versions
✅ **Public & free** - No file size limits for releases
✅ **Professional** - Looks legitimate and well-maintained
✅ **Download stats** - See how many people downloaded
✅ **Easy updates** - Just create new releases for updates

## Optional: Add Badges to README

Add these to the top of your README.md:

```markdown
[![Release](https://img.shields.io/github/v/release/YOUR_USERNAME/mtg-arena-collection-exporter)](https://github.com/YOUR_USERNAME/mtg-arena-collection-exporter/releases/latest)
[![Downloads](https://img.shields.io/github/downloads/YOUR_USERNAME/mtg-arena-collection-exporter/total)](https://github.com/YOUR_USERNAME/mtg-arena-collection-exporter/releases)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
```

## Future Updates

When you make changes:

```bash
# Make your changes
git add .
git commit -m "Description of changes"
git push

# Build new portable package
powershell -ExecutionPolicy Bypass -File build_portable_windows.ps1

# Create new release (bump version)
# Upload new zip as v1.0.1, v1.1.0, etc.
```

## Need Help?

- GitHub Docs: https://docs.github.com/en/repositories/releasing-projects-on-github
- GitHub CLI: https://cli.github.com/
