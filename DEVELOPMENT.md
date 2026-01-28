# MTG Arena Collection Exporter - Development Notes

## Project Overview

**Purpose**: Extract MTG Arena collection data and export it to text format compatible with deck building tools.

**Status**: Complete and functional as of 2026-01-27

**User**: Cass (echo user on Windows/WSL2)

## Architecture

### Components

1. **mtga-tracker-daemon** (C#, pre-built binary)
   - Location: `bin/mtga-tracker-daemon.exe`
   - Source: https://github.com/frcaton/mtga-tracker-daemon
   - Reads MTGA.exe process memory using UnitySpy library
   - Exposes HTTP API on `localhost:6842`
   - Must run on Windows (needs Windows process access)

2. **arena_exporter.py** (Python, tkinter GUI)
   - Main application entry point
   - Starts daemon automatically
   - Provides GUI for scanning and exporting
   - Handles all user interactions

3. **collection_parser.py** (Python module)
   - Communicates with daemon HTTP API
   - Endpoints used:
     - `GET /status` - Check daemon status
     - `GET /cards` - Get collection (returns `{cards: [{grpId, owned}]}`)
     - `GET /inventory` - Get gems/gold
   - Extracts wildcards from Arena log files (daemon doesn't provide them)
   - Handles both Windows and WSL environments

4. **card_database.py** (Python module)
   - Maps Arena grpIds to card names using Scryfall API
   - Endpoint: `https://api.scryfall.com/cards/arena/{grpId}`
   - Local caching in `data/card_cache.json`
   - Rate-limited at 0.1s per request (Scryfall guidelines)

### Data Flow

```
MTGA.exe Memory
    ↓
mtga-tracker-daemon (reads memory via UnitySpy)
    ↓
HTTP API (localhost:6842)
    ↓
collection_parser.py (fetches collection)
    ↓
card_database.py (grpId → card name via Scryfall)
    ↓
arena_exporter.py (formats and displays)
    ↓
Text Output (quantity name (set) number)
```

## Output Format

**Target Format** (compatible with mtg-collection-deckbuilder):
```
4 Lightning Bolt (2XM) 135
3 Counterspell (MH2) 267
1 Black Lotus (LEA) 232
```

**Format Spec**: `{quantity} {card_name} ({set_code}) {collector_number}`

- No headers or sections
- Simple flat list of all cards
- One card per line
- Sorted by grpId (arbitrary but consistent)

## Key Challenges Solved

### 1. Arena Collection Access

**Problem**: MTG Arena stopped logging collection data in logs after 2021 update.

**Solution**: Use mtga-tracker-daemon which reads game memory directly via UnitySpy.

### 2. WSL Networking

**Problem**: Daemon runs on Windows but Python was in WSL, networking issues.

**Solution**: Detect environment (`os.name == 'nt'`) and use appropriate daemon URL:
- Windows native: `http://localhost:6842`
- WSL: `http://{windows_host_ip}:6842` (from `/etc/resolv.conf`)

**Final Decision**: Run everything on Windows to avoid complexity.

### 3. Card ID Mapping

**Problem**: Arena uses internal grpIds (integers), need human-readable names.

**Solution**: Scryfall API provides Arena ID lookup endpoint. Cache locally for performance.

### 4. API Endpoint Discovery

**Problem**: Daemon documentation was unclear on endpoints.

**Research Finding**:
- `/collection` endpoint returns `{"error": "unsupported request"}`
- Correct endpoint is `/cards` which returns `{cards: [{grpId, owned}]}`
- `/inventory` only returns gems/gold, not wildcards

### 5. Wildcard Extraction

**Problem**: Daemon doesn't expose wildcard counts.

**Solution**: Parse Arena log file (`Player.log`) for wildcard data as fallback.

## File Cleanup History

**Removed** (2026-01-27):
- Old documentation: CHANGES.md, DAEMON_SETUP.md, GET_STARTED.md, INDEX.md, KNOWN_ISSUE.md, QUICKSTART.md, SESSION_CONTEXT.md, STEAM_SETUP.md, TECHNICAL_OVERVIEW.md, TESTING.md, TROUBLESHOOTING.md, USAGE_GUIDE.md, WINDOWS_SETUP.md, WORKFLOW.md, WSL_FIX.md
- Old WSL scripts: setup-wsl-bridge.bat, start-daemon.sh
- Unused features: web scraper, deck analyzer, decklist parser, meta deck fetching
- Sample decklists directory

**Kept**:
- arena_exporter.py (main GUI)
- start-daemon.bat (manual daemon starter)
- src/collection_parser.py (daemon client)
- src/card_database.py (Scryfall API)
- bin/ (daemon executable)
- data/ (generated cache files)

## Dependencies

**Python Packages** (requirements.txt):
```
requests       # HTTP client for daemon API and Scryfall
```

**System Requirements**:
- Python 3.7+
- Windows OS (for MTGA and daemon)
- MTG Arena installed

## Running from Source

```bash
# Install dependencies
pip install -r requirements.txt

# Launch Arena and open Collection tab

# Run GUI
python arena_exporter.py
```

## Future Improvements

### Potential Features
- **Meta Deck Finder** (Requested 2026-01-27):
  - Add "Meta Decks" tab/button to GUI
  - Scrape meta decks from Aetherhub/MTGGoldfish
  - Compare against user's collection
  - Show % completion and wildcard cost for each deck
  - Rank by buildability (closest to complete first)
  - Click deck to see missing cards
  - Note: Would reuse web_scraper.py and deck_analyzer.py code that was removed

- Export to CSV format
- Filter by set/rarity before export
- Compare collection against specific decklists
- Track collection changes over time

### Known Limitations
- Daemon requires Arena to be running
- First scan is slow (~2-3 min for 1500 cards)
- Some new/promo cards may not be in Scryfall yet
- Wildcards extracted from logs (not real-time)

## Daemon API Reference

**Base URL**: `http://localhost:6842`

### GET /status
```json
{
  "isRunning": true,
  "daemonVersion": "1.0.8.1",
  "updating": false,
  "processId": 12345
}
```

### GET /cards
```json
{
  "cards": [
    {"grpId": 75452, "owned": 4},
    {"grpId": 75453, "owned": 2}
  ],
  "elapsedTime": 1283
}
```

### GET /inventory
```json
{
  "gems": 260,
  "gold": 500,
  "elapsedTime": 42
}
```

## Scryfall API Reference

**Endpoint**: `GET https://api.scryfall.com/cards/arena/{grpId}`

**Response**:
```json
{
  "name": "Lightning Bolt",
  "set": "2xm",
  "set_name": "Double Masters",
  "collector_number": "135",
  "rarity": "uncommon",
  "colors": ["R"],
  "type_line": "Instant",
  "mana_cost": "{R}",
  "cmc": 1.0
}
```

**Rate Limit**: 10 requests/second (we use 0.1s/request to be safe)

## Testing Checklist

When making changes, verify:

- [ ] Daemon starts automatically
- [ ] Status updates correctly
- [ ] Collection scan completes without errors
- [ ] Card names resolve correctly
- [ ] Output format matches spec
- [ ] Copy to clipboard works
- [ ] Save to file works
- [ ] Cache persists between runs
- [ ] Subsequent scans are fast (use cache)
- [ ] GUI remains responsive during scan

## Common Issues & Fixes

### Daemon won't start
- Arena must be running first
- Check `bin/mtga-tracker-daemon.exe` exists
- Try running manually from command line

### "Connection refused" errors
- Daemon may not be running
- Check Windows Firewall settings
- Verify Arena process is active

### Zero cards found
- Open Arena Collection tab
- Browse cards for 10+ seconds
- Arena loads collection into memory lazily

### Missing card names
- Check internet connection (Scryfall API)
- Some cards may not be in Scryfall yet
- Cache may be corrupted (delete `data/card_cache.json`)

## Development Environment

**Original Development**:
- User: echo@Echo-PC-01
- OS: Windows with WSL2 (Ubuntu)
- Python: 3.12.3
- Arena: Windows version (via Steam)

**Final Runtime**:
- All components run on Windows
- No WSL dependencies
- Python GUI + C# daemon

## License & Credits

**Project License**: Personal use

**Dependencies**:
- mtga-tracker-daemon (MIT License)
- UnitySpy (MIT License)
- Scryfall API (Free, no authentication)

**Repository**: https://github.com/frcaton/mtga-tracker-daemon
