# Quick Start Guide

## 1. Launch MTG Arena
- Start MTG Arena on Windows
- Log in to your account
- Open the **Collection** tab
- Browse through cards for 10-15 seconds

## 2. Run the Exporter

**Double-click:** `LAUNCH.bat`

Or manually:
```bash
python arena_exporter.py
```

## 3. Use the Application

1. Wait for status: **"✓ Daemon started successfully"**
2. Click **"Scan Collection"** button
3. Wait 2-3 minutes (first scan only - fetches card names)
4. Click **"Copy to Clipboard"** or **"Save to File"**

## 4. Done!

Your collection is now in text format:
```
4 Lightning Bolt (2XM) 135
3 Counterspell (MH2) 267
1 Black Lotus (LEA) 232
```

## Troubleshooting

**Daemon won't start?**
- Make sure Arena is running first
- Try restarting Arena

**Zero cards found?**
- Go to Collection tab in Arena
- Browse cards for 10+ seconds
- Try scanning again

**First scan is slow?**
- Normal! Fetching 1500+ card names takes time
- Subsequent scans are instant (uses cache)

## Files Created

- `data/collection.json` - Raw collection data
- `data/card_cache.json` - Cached card names
- `arena_collection.txt` - Your exported file (if saved)

## Need Help?

See **README.md** for full documentation or **DEVELOPMENT.md** for technical details.
