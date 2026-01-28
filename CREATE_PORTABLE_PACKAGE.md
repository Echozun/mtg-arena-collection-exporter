# Creating Portable Windows Package

Since you want a no-install package for your friends, here are two options:

## Option 1: PyInstaller (Recommended - Single EXE)

**Run this on Windows:**

```powershell
# Install PyInstaller
pip install pyinstaller

# Build standalone executable
python build_portable.py
```

This creates a `MTG_Arena_Exporter_Portable` folder with everything needed.

**Result:** One `.exe` file + daemon + docs. No Python required.

---

## Option 2: Python Embeddable (Manual - Smaller Download)

### Step 1: Download Python Embeddable

1. Go to: https://www.python.org/downloads/windows/
2. Download: **Windows embeddable package (64-bit)** for Python 3.10+
3. Extract to: `MTG_Arena_Exporter_Portable/python/`

### Step 2: Create Distribution Folder

```
MTG_Arena_Exporter_Portable/
├── LAUNCH.bat
├── python/              (Python embeddable)
├── arena_exporter.py
├── src/
├── bin/                 (daemon)
├── data/
├── README.txt
└── QUICKSTART.md
```

### Step 3: Install Dependencies

```powershell
cd MTG_Arena_Exporter_Portable
python\python.exe -m pip install --target=python\Lib\site-packages requests
```

### Step 4: Update LAUNCH.bat

```batch
@echo off
set PYTHON_DIR=%~dp0python
"%PYTHON_DIR%\python.exe" "%~dp0arena_exporter.py"
pause
```

### Step 5: Zip and Distribute

Zip the entire `MTG_Arena_Exporter_Portable` folder.

**Result:** ~50MB zip file, fully portable, no Python install needed.

---

## Option 3: Quick Script (I'll create it for you)

I can create a PowerShell script that downloads Python embeddable and creates the portable package automatically.

**Which option do you want me to set up?**

1. **PyInstaller** - Single EXE (easiest for users, ~40MB)
2. **Embeddable Python** - Manual setup (smaller, more control)
3. **Auto Script** - I create a script that builds it automatically

Let me know and I'll complete the packaging!
