#!/usr/bin/env python3
"""
Build a portable Windows distribution of MTG Arena Collection Exporter.
Run this on Windows with: python build_portable.py
"""

import subprocess
import sys
import shutil
from pathlib import Path

def main():
    print("=" * 60)
    print("MTG Arena Collection Exporter - Portable Build Script")
    print("=" * 60)
    print()

    # Check if PyInstaller is installed
    try:
        import PyInstaller
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    # Build the executable
    print("\nBuilding standalone executable...")

    build_cmd = [
        "pyinstaller",
        "--name=MTG_Arena_Exporter",
        "--onefile",
        "--windowed",
        "--icon=NONE",
        "--add-data=src;src",
        "--hidden-import=tkinter",
        "--hidden-import=requests",
        "arena_exporter.py"
    ]

    subprocess.check_call(build_cmd)

    # Create distribution folder
    dist_folder = Path("MTG_Arena_Exporter_Portable")
    if dist_folder.exists():
        shutil.rmtree(dist_folder)
    dist_folder.mkdir()

    print("\nCreating portable distribution...")

    # Copy executable
    exe_path = Path("dist") / "MTG_Arena_Exporter.exe"
    if exe_path.exists():
        shutil.copy(exe_path, dist_folder / "MTG_Arena_Exporter.exe")
    else:
        print("ERROR: Executable not found!")
        return

    # Copy daemon
    shutil.copytree("bin", dist_folder / "bin")

    # Copy documentation
    shutil.copy("README.md", dist_folder / "README.md")
    shutil.copy("QUICKSTART.md", dist_folder / "QUICKSTART.md")

    # Create simple launcher
    launcher_content = """@echo off
REM MTG Arena Collection Exporter Launcher
echo Starting MTG Arena Collection Exporter...
echo.
echo Make sure MTG Arena is running!
echo.
MTG_Arena_Exporter.exe
"""
    (dist_folder / "LAUNCH.bat").write_text(launcher_content)

    # Create data folder
    (dist_folder / "data").mkdir()

    # Create README for distribution
    dist_readme = """# MTG Arena Collection Exporter - Portable Edition

## Quick Start

1. Make sure MTG Arena is running
2. Open your Collection tab in Arena
3. Double-click LAUNCH.bat
4. Click "Scan Collection"
5. Click "Copy to Clipboard" or "Save to File"

## What's Included

- MTG_Arena_Exporter.exe - The main application
- bin/ - mtga-tracker-daemon (reads Arena memory)
- data/ - Cache and output files
- LAUNCH.bat - Easy launcher

## Requirements

- Windows 10 or later
- MTG Arena installed and running
- No Python installation needed!

## Troubleshooting

If the daemon fails to start:
1. Make sure Arena is running first
2. Try running Arena as Administrator
3. Check Windows Firewall isn't blocking the daemon

If no cards are found:
1. Go to Collection tab in Arena
2. Browse through cards for 10-15 seconds
3. Try scanning again

## More Info

See README.md and QUICKSTART.md for full documentation.

## Privacy

Everything runs locally on your computer. No data is sent to external servers except:
- Scryfall API (to get card names from Arena IDs)

Your collection data stays on your machine.
"""
    (dist_folder / "README.txt").write_text(dist_readme)

    print(f"\n✓ Portable distribution created in: {dist_folder}/")
    print("\nContents:")
    print("  - MTG_Arena_Exporter.exe")
    print("  - LAUNCH.bat")
    print("  - bin/ (daemon)")
    print("  - data/ (cache folder)")
    print("  - Documentation files")
    print()
    print("To distribute, zip the entire folder and send to friends!")
    print()

if __name__ == "__main__":
    main()
