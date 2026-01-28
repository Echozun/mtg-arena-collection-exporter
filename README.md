# MTG Arena Collection Exporter

A simple Windows GUI tool to export your MTG Arena collection to text format.

## Features

- **One-Click Export**: Automatically starts the daemon and scans your collection
- **Text Format**: Exports in standard format compatible with deck builders
- **Copy to Clipboard**: Quick copy for pasting into other tools
- **Save to File**: Export to `.txt` file for archiving or importing
- **Card Name Lookup**: Converts Arena's internal IDs to readable card names
- **Local Caching**: Card data is cached locally for instant subsequent scans

## Quick Start

### Requirements

- Windows (MTG Arena only runs on Windows)
- Python 3.7+ (for running the exporter)
- MTG Arena installed and running

### Installation

1. Ensure Python is installed: `python --version`
2. Install dependencies: `pip install -r requirements.txt`
3. Launch MTG Arena and log in
4. Open your Collection tab in Arena (browse through some cards)

### Running the Exporter

**Double-click to run:**
```
arena_exporter.py
```

**Or from command line:**
```bash
python arena_exporter.py
```

### Using the GUI

1. **Start**: The application automatically starts the daemon
2. **Wait**: Status will show "✓ Daemon started successfully"
3. **Scan**: Click "Scan Collection" button
4. **Wait**: First scan fetches card names (takes 2-3 minutes)
5. **Export**: Click "Copy to Clipboard" or "Save to File"

## Output Format

The exported collection uses this format (compatible with deck builders):

```
4 Lightning Bolt (2XM) 135
3 Counterspell (MH2) 267
1 Black Lotus (LEA) 232
```

Format: `<quantity> <card name> (<set code>) <collector number>`

## How It Works

```
[MTG Arena] → [mtga-tracker-daemon] → [Python Exporter] → [Text Output]
  (Memory)       (C# Memory Reader)      (Card Lookup)      (Copy/Save)
```

1. **Daemon**: Reads Arena's memory to extract collection data (grpIds)
2. **Exporter**: Fetches card names from Scryfall API using grpIds
3. **Cache**: Stores card data locally for fast subsequent scans
4. **Output**: Formats as text in standard deck builder format

## Files Structure

```
mtg-deck-builder/
├── arena_exporter.py          # Main GUI application
├── start-daemon.bat            # Manual daemon starter (optional)
├── requirements.txt            # Python dependencies
├── bin/                        # mtga-tracker-daemon executable
│   └── mtga-tracker-daemon.exe
├── src/                        # Python modules
│   ├── collection_parser.py   # Daemon API client
│   └── card_database.py       # Scryfall API + caching
└── data/                       # Generated data
    ├── collection.json         # Raw collection data
    └── card_cache.json         # Cached card names
```

## Troubleshooting

### "Daemon failed to start"
- Make sure MTG Arena is running
- Try launching Arena as Administrator
- Check Windows Firewall isn't blocking the daemon

### "ERROR: Scan failed"
1. Open Arena's Collection tab
2. Browse through cards for 10-15 seconds
3. Try scanning again

### "Found 0 cards"
- Arena needs to load collection into memory first
- Go to Collection tab and view cards
- Wait a few seconds, then scan

### First scan is slow
- Normal! Fetching 1000+ card names takes 2-3 minutes
- Subsequent scans are instant (uses cache)
- You can continue using Arena while scanning

### Card names show as "Unknown"
- Some Arena IDs aren't in Scryfall's database yet
- Usually for very new cards or special promo versions
- They'll update when Scryfall adds them

## Technical Details

### Memory Reading
- Uses **mtga-tracker-daemon** (https://github.com/frcaton/mtga-tracker-daemon)
- Built with **UnitySpy** library (https://github.com/hackf5/unityspy)
- Reads Unity/Mono runtime memory structures
- Completely safe, read-only operation

### Card Database
- Uses **Scryfall API** (https://scryfall.com/docs/api)
- Respectful rate limiting (0.1s per request)
- Permanent local caching
- Arena ID → Card name mapping

### Privacy
- Everything runs locally
- No data sent to external servers (except Scryfall for card names)
- Collection stays on your machine

## Credits

- **mtga-tracker-daemon**: https://github.com/frcaton/mtga-tracker-daemon (MIT)
- **UnitySpy**: https://github.com/hackf5/unityspy (MIT)
- **Scryfall API**: https://scryfall.com (free API)

## License

This tool is for personal use. Respects MTG Arena's ToS by using read-only memory access.

## Support

If you encounter issues:
1. Make sure Arena is running and collection is loaded
2. Try restarting both Arena and the exporter
3. Check that Python dependencies are installed
4. Run daemon manually: `start-daemon.bat` to see error messages
