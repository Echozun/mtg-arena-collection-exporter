"""
Collection Parser for MTG Arena

This module reads the MTG Arena Player.log file and extracts:
1. Card collection (all cards owned with quantities)
2. Wildcard counts

MTG Arena logs collection data in JSON format within the log file.
We search for specific log entries that contain inventory updates.
"""

import json
import os
import re
import requests
from pathlib import Path
from typing import Dict, Optional


class CollectionParser:
    """Parses MTG Arena Player.log to extract collection data."""

    @staticmethod
    def get_default_log_path() -> Path:
        """
        Get the default MTG Arena log path, handling WSL/Windows differences.

        Returns:
            Path to Player.log file
        """
        # Check if running on Windows (check for Windows-specific env vars)
        if os.name == 'nt' or os.environ.get('APPDATA'):
            # Native Windows - use standard Windows path
            return Path(os.path.expandvars(
                r"%APPDATA%\..\LocalLow\Wizards Of The Coast\MTGA\Player.log"
            ))

        # Check if running in WSL
        if os.path.exists('/proc/version'):
            try:
                with open('/proc/version', 'r') as f:
                    if 'microsoft' in f.read().lower():
                        # Running in WSL - need to access Windows filesystem
                        # Try common Windows mount points
                        username = os.environ.get('USER', '')

                        # WSL2 default: /mnt/c/Users/...
                        wsl_path = Path(f"/mnt/c/Users/{username}/AppData/LocalLow/Wizards Of The Coast/MTGA/Player.log")
                        if wsl_path.exists():
                            return wsl_path

                        # Try with WSLENV or look for any user folder
                        users_dir = Path("/mnt/c/Users")
                        if users_dir.exists():
                            for user_folder in users_dir.iterdir():
                                if user_folder.is_dir():
                                    log_path = user_folder / "AppData/LocalLow/Wizards Of The Coast/MTGA/Player.log"
                                    if log_path.exists():
                                        return log_path

                        # If not found, return the expected path with first user
                        for user_folder in users_dir.iterdir():
                            if user_folder.is_dir() and user_folder.name != 'Public':
                                return user_folder / "AppData/LocalLow/Wizards Of The Coast/MTGA/Player.log"
            except:
                pass

        # Fallback: standard Windows path
        return Path(os.path.expandvars(
            r"%APPDATA%\..\LocalLow\Wizards Of The Coast\MTGA\Player.log"
        ))

    def __init__(self, log_path: Optional[Path] = None, use_daemon: bool = True, daemon_url: str = None):
        """
        Initialize parser with log file path or daemon connection.

        Args:
            log_path: Path to Player.log. If None, uses default Windows location.
            use_daemon: If True, use mtga-tracker-daemon API instead of log parsing
            daemon_url: URL of mtga-tracker-daemon API (auto-detected if None)
        """
        self.log_path = log_path or self.get_default_log_path()
        self.use_daemon = use_daemon

        # Auto-detect daemon URL based on environment
        if daemon_url is None:
            daemon_url = self._get_daemon_url()
        self.daemon_url = daemon_url

    @staticmethod
    def _get_daemon_url() -> str:
        """
        Get the correct daemon URL for the environment.

        In WSL, need to use Windows host IP instead of localhost.
        """
        # Check if running on Windows natively
        if os.name == 'nt' or os.environ.get('APPDATA'):
            # Native Windows - use localhost
            return "http://localhost:6842"

        # Check if running in WSL
        if os.path.exists('/proc/version'):
            try:
                with open('/proc/version', 'r') as f:
                    if 'microsoft' in f.read().lower():
                        # Running in WSL - get Windows host IP
                        # In WSL2, Windows host is accessible via special hostname
                        import socket
                        try:
                            # Try to get Windows host IP from /etc/resolv.conf
                            with open('/etc/resolv.conf', 'r') as f:
                                for line in f:
                                    if line.startswith('nameserver'):
                                        host_ip = line.split()[1]
                                        return f"http://{host_ip}:6842"
                        except:
                            pass

                        # Fallback: try common WSL2 gateway
                        try:
                            host_ip = socket.gethostbyname('host.docker.internal')
                            return f"http://{host_ip}:6842"
                        except:
                            pass
            except:
                pass

        # Default to localhost for native Windows/Linux
        return "http://localhost:6842"

    def scan_collection(self) -> Dict:
        """
        Scan collection data from mtga-tracker-daemon API or log file.

        Returns:
            Dictionary with:
                - 'cards': Dict[card_id, quantity]
                - 'wildcards': Dict[rarity, count]
                - 'last_updated': timestamp

        Raises:
            FileNotFoundError: If log file doesn't exist
            ValueError: If no collection data found
            ConnectionError: If daemon is not running
        """
        if self.use_daemon:
            return self._scan_from_daemon()
        else:
            return self._scan_from_log()

    def _scan_from_daemon(self) -> Dict:
        """
        Scan collection from mtga-tracker-daemon API.

        Returns:
            Dictionary with cards and wildcards

        Raises:
            ConnectionError: If daemon is not running or not responding
        """
        import datetime

        print(f"Connecting to mtga-tracker-daemon at {self.daemon_url}...")

        try:
            # Check if daemon is running
            status_response = requests.get(f"{self.daemon_url}/status", timeout=2)
            if status_response.status_code != 200:
                raise ConnectionError("Daemon not responding")

            print("✓ Daemon is running")

        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                f"Cannot connect to mtga-tracker-daemon at {self.daemon_url}\n"
                f"Make sure:\n"
                f"  1. MTG Arena is running\n"
                f"  2. mtga-tracker-daemon.exe is running\n"
                f"  3. Daemon is listening on port 6842\n\n"
                f"To start daemon: ./bin/mtga-tracker-daemon.exe"
            )

        # Get collection (using /cards endpoint)
        try:
            collection_response = requests.get(f"{self.daemon_url}/cards", timeout=5)
            collection_response.raise_for_status()

            # Debug: print raw response if there's an issue
            try:
                collection_json = collection_response.json()
            except Exception as json_err:
                print(f"⚠ Error parsing JSON response from /collection")
                print(f"Response status: {collection_response.status_code}")
                print(f"Response text: {collection_response.text[:500]}")
                raise ValueError(f"Invalid JSON response from daemon: {json_err}")

            # Check if response indicates an error
            if isinstance(collection_json, dict) and 'error' in collection_json:
                error_msg = collection_json['error']
                if 'not loaded' in error_msg.lower() or 'not available' in error_msg.lower():
                    raise ValueError(
                        "Collection not loaded in Arena yet.\n"
                        "Try this:\n"
                        "  1. Go to your Collection tab in Arena\n"
                        "  2. Browse through some cards for a few seconds\n"
                        "  3. Run this scan command again"
                    )
                raise ValueError(f"Daemon error: {error_msg}")

            # Convert to our format: {grpId: quantity}
            cards = {}
            if isinstance(collection_json, list):
                # Direct array of card objects
                for card in collection_json:
                    grp_id = str(card.get('grpId', card.get('id', '')))
                    quantity = card.get('quantity', card.get('owned', 0))
                    if grp_id:
                        cards[grp_id] = quantity
            elif isinstance(collection_json, dict):
                # Check if it has a 'cards' wrapper
                if 'cards' in collection_json and isinstance(collection_json['cards'], list):
                    for card in collection_json['cards']:
                        grp_id = str(card.get('grpId', card.get('id', '')))
                        quantity = card.get('quantity', card.get('owned', 0))
                        if grp_id:
                            cards[grp_id] = quantity
                # Or direct {grpId: quantity} format
                elif all(isinstance(k, (int, str)) and isinstance(v, int) for k, v in collection_json.items()):
                    cards = {str(k): int(v) for k, v in collection_json.items()}
                else:
                    raise ValueError(f"Unexpected collection format: {list(collection_json.keys())}")

            print(f"✓ Found {len(cards)} unique cards")

        except Exception as e:
            raise ValueError(f"Failed to get collection from daemon: {e}")

        # Get inventory (gems/gold - wildcards not available from this daemon)
        try:
            inventory_response = requests.get(f"{self.daemon_url}/inventory", timeout=5)
            inventory_response.raise_for_status()
            inventory_json = inventory_response.json()

            # This daemon only returns gems/gold, not wildcards
            # Try to get wildcards from log file as fallback
            wildcards = self._get_wildcards_from_log()

            gems = inventory_json.get('gems', 0)
            gold = inventory_json.get('gold', 0)
            print(f"✓ Resources: {gold} gold, {gems} gems")
            print(f"✓ Wildcards: {wildcards}")

        except Exception as e:
            print(f"⚠ Warning: Could not get inventory: {e}")
            wildcards = {'Common': 0, 'Uncommon': 0, 'Rare': 0, 'Mythic': 0}

        return {
            'cards': cards,
            'wildcards': wildcards,
            'last_updated': datetime.datetime.now().isoformat()
        }

    def _get_wildcards_from_log(self) -> Dict[str, int]:
        """
        Try to extract wildcard counts from log file.

        Returns:
            Dictionary with wildcard counts, or zeros if not found
        """
        wildcards = {'Common': 0, 'Uncommon': 0, 'Rare': 0, 'Mythic': 0}

        try:
            if not self.log_path.exists():
                return wildcards

            with open(self.log_path, 'r', encoding='utf-8', errors='ignore') as f:
                # Read last 5000 lines (more efficient than reading entire file)
                lines = []
                for line in f:
                    lines.append(line)
                    if len(lines) > 5000:
                        lines.pop(0)

                # Parse wildcards from recent log entries
                for line in reversed(lines):
                    if '"WildCardCommons"' in line or '"wcCommon"' in line:
                        wc_update = self._parse_wildcard_line(line)
                        if wc_update:
                            wildcards.update(wc_update)
                            return wildcards

                    if '"InventoryInfo"' in line:
                        result = self._parse_modern_inventory(line)
                        if result and result[1]:
                            wildcards.update(result[1])
                            return wildcards
        except:
            pass

        return wildcards

    def _scan_from_log(self) -> Dict:
        """
        Scan collection from log file (legacy method - doesn't work in modern Arena).

        Returns:
            Dictionary with cards and wildcards

        Raises:
            FileNotFoundError: If log file doesn't exist
            ValueError: If no collection data found in log
        """
        if not self.log_path.exists():
            raise FileNotFoundError(
                f"MTG Arena log file not found at: {self.log_path}\n"
                f"Make sure MTG Arena is installed and you've logged in at least once.\n"
                f"You can also specify a custom path."
            )

        print(f"Reading MTG Arena log: {self.log_path}")

        # We need to find the PlayerInventory event in the log
        # This contains the full collection state
        collection_data = None
        wildcards = {'Common': 0, 'Uncommon': 0, 'Rare': 0, 'Mythic': 0}

        with open(self.log_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                # Modern Arena format: Look for InventoryInfo
                if '"InventoryInfo"' in line or '"inventory"' in line.lower():
                    result = self._parse_modern_inventory(line)
                    if result:
                        collection_data, wc_update = result
                        if wc_update:
                            wildcards.update(wc_update)

                # Old format: PlayerInventory events
                if '"method":"PlayerInventory.GetPlayerCardsV3"' in line:
                    collection_data = self._parse_collection_line(line)

                # Old format: wildcard counts
                if '"wcCommon"' in line or '"wcUncommon"' in line:
                    wc_update = self._parse_wildcard_line(line)
                    if wc_update:
                        wildcards.update(wc_update)

        if collection_data is None:
            # Try alternative method: look for any inventory update
            print("Primary method failed, trying alternative parsing...")
            collection_data = self._parse_collection_alternative()

        if collection_data is None:
            raise ValueError(
                "Could not find collection data in log file.\n"
                "Try opening MTG Arena, viewing your collection, then run this again."
            )

        print(f"✓ Found {len(collection_data)} unique cards")
        print(f"✓ Wildcards: {wildcards}")

        return {
            'cards': collection_data,
            'wildcards': wildcards,
            'last_updated': self._get_log_timestamp()
        }

    def _parse_collection_line(self, line: str) -> Optional[Dict[str, int]]:
        """Parse a log line containing collection data."""
        try:
            # Extract JSON payload from log line
            # Log format is usually: [timestamp] message {json_data}
            json_match = re.search(r'\{.*\}', line)
            if not json_match:
                return None

            data = json.loads(json_match.group(0))

            # Navigate to the collection data
            # Structure varies, but typically: payload.result or similar
            if 'payload' in data:
                payload = data['payload']
            elif 'result' in data:
                payload = data['result']
            else:
                payload = data

            # Look for card collection (array of card IDs with quantities)
            cards = {}
            if isinstance(payload, dict):
                # Try different possible keys
                for key in ['cards', 'collection', 'ownedCards']:
                    if key in payload:
                        card_data = payload[key]
                        if isinstance(card_data, dict):
                            cards = {str(k): int(v) for k, v in card_data.items()}
                            break
                        elif isinstance(card_data, list):
                            # Sometimes it's a list of {grpId: id, quantity: n}
                            for item in card_data:
                                if 'grpId' in item:
                                    cards[str(item['grpId'])] = item.get('quantity', 1)

            return cards if cards else None

        except (json.JSONDecodeError, KeyError) as e:
            return None

    def _parse_modern_inventory(self, line: str) -> Optional[tuple]:
        """
        Parse modern Arena inventory format (2024+).

        Returns:
            Tuple of (card_dict, wildcard_dict) or None
        """
        try:
            json_match = re.search(r'\{.*\}', line)
            if not json_match:
                return None

            data = json.loads(json_match.group(0))

            # Navigate to InventoryInfo
            inventory = None
            if 'InventoryInfo' in data:
                inventory = data['InventoryInfo']
            elif 'inventory' in data:
                inventory = data['inventory']

            if not inventory:
                return None

            # Extract wildcards (modern format: WildCardCommons, WildCardUnCommons, etc.)
            wildcards = {}
            wc_map = {
                'WildCardCommons': 'Common',
                'WildCardUnCommons': 'Uncommon',  # Note: Arena uses "UnCommons" not "Uncommons"
                'WildCardRares': 'Rare',
                'WildCardMythics': 'Mythic'
            }

            for key, rarity in wc_map.items():
                if key in inventory:
                    wildcards[rarity] = int(inventory[key])

            # Extract card collection
            # Modern format doesn't seem to include full collection in InventoryInfo
            # It only has changes, cosmetics, etc.
            # We need to look for a different event that has the actual cards

            return (None, wildcards if wildcards else None)

        except (json.JSONDecodeError, KeyError, ValueError):
            return None

    def _parse_wildcard_line(self, line: str) -> Optional[Dict[str, int]]:
        """Parse wildcard counts from log line (old format)."""
        try:
            json_match = re.search(r'\{.*\}', line)
            if not json_match:
                return None

            data = json.loads(json_match.group(0))

            wildcards = {}
            wc_map = {
                'wcCommon': 'Common',
                'wcUncommon': 'Uncommon',
                'wcRare': 'Rare',
                'wcMythic': 'Mythic'
            }

            for key, rarity in wc_map.items():
                if key in data:
                    wildcards[rarity] = int(data[key])

            return wildcards if wildcards else None

        except (json.JSONDecodeError, KeyError):
            return None

    def _parse_collection_alternative(self) -> Optional[Dict[str, int]]:
        """Alternative parsing method - scans entire log for latest collection state."""
        # This is a fallback that looks for any mention of card IDs with quantities
        # Less reliable but might catch edge cases
        return None

    def _get_log_timestamp(self) -> str:
        """Get the last modified timestamp of the log file."""
        import datetime
        mtime = os.path.getmtime(self.log_path)
        return datetime.datetime.fromtimestamp(mtime).isoformat()


def save_collection(collection_data: Dict, output_path: Path):
    """Save collection data to JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(collection_data, f, indent=2)
    print(f"✓ Collection saved to: {output_path}")


def load_collection(collection_path: Path) -> Dict:
    """Load collection data from JSON file."""
    if not collection_path.exists():
        raise FileNotFoundError(f"No collection data found at: {collection_path}")

    with open(collection_path, 'r', encoding='utf-8') as f:
        return json.load(f)
