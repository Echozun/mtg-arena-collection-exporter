"""
Card Database Module

Maps MTG Arena grpIds to actual card names using Scryfall's API.
Caches results locally to avoid repeated API calls.
"""

import json
import requests
from pathlib import Path
from typing import Dict, Optional
import time


class CardDatabase:
    """Manages card ID to name mapping using Scryfall API."""

    def __init__(self, cache_path: Path = None):
        """
        Initialize card database with local cache.

        Args:
            cache_path: Path to cache file. Defaults to data/card_cache.json
        """
        if cache_path is None:
            cache_path = Path(__file__).parent.parent / "data" / "card_cache.json"

        self.cache_path = cache_path
        self.cache = self._load_cache()

        # Known ranges for non-card items (tokens, cosmetics, etc)
        # These are Arena-internal IDs that Scryfall doesn't track
        self.skip_ranges = [
            (82000, 85000),   # Old tokens/cosmetics
            (93000, 94000),   # Tokens
            (95800, 99000),   # Recent tokens/cosmetics/alchemy
        ]

    def _load_cache(self) -> Dict[str, Dict]:
        """Load card data from cache file."""
        if self.cache_path.exists():
            try:
                with open(self.cache_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}

    def _save_cache(self):
        """Save card data to cache file."""
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.cache_path, 'w', encoding='utf-8') as f:
            json.dump(self.cache, f, indent=2)

    def get_card_info(self, grp_id: str) -> Optional[Dict]:
        """
        Get card information for a grpId.

        Args:
            grp_id: MTG Arena grpId as string

        Returns:
            Dictionary with card info: {name, set, rarity, colors, type}
            or None if not found
        """
        # Check cache first
        if grp_id in self.cache:
            return self.cache[grp_id]

        # Fetch from Scryfall
        try:
            # Scryfall's Arena ID endpoint
            url = f"https://api.scryfall.com/cards/arena/{grp_id}"
            response = requests.get(url, timeout=5)

            if response.status_code == 200:
                card_data = response.json()

                # Extract relevant info
                card_info = {
                    'name': card_data.get('name'),
                    'set': card_data.get('set', '').upper(),
                    'set_name': card_data.get('set_name', ''),
                    'collector_number': card_data.get('collector_number'),
                    'rarity': card_data.get('rarity', '').capitalize(),
                    'colors': card_data.get('colors', []),
                    'type_line': card_data.get('type_line', ''),
                    'mana_cost': card_data.get('mana_cost', ''),
                    'cmc': card_data.get('cmc', 0),
                }

                # Cache it
                self.cache[grp_id] = card_info
                self._save_cache()

                # Rate limit: be nice to Scryfall (max 10 req/sec)
                time.sleep(0.1)

                return card_info
            else:
                return None

        except Exception as e:
            return None

    def is_likely_token_or_cosmetic(self, grp_id: str) -> bool:
        """
        Check if grpId is likely a token, cosmetic, or non-card item.

        Args:
            grp_id: MTG Arena grpId as string

        Returns:
            True if likely not a real card
        """
        try:
            id_num = int(grp_id)
            for start, end in self.skip_ranges:
                if start <= id_num < end:
                    return True
        except:
            pass
        return False

    def get_card_info_with_fallback(self, grp_id: str, log_errors: bool = False, skip_tokens: bool = True) -> Optional[Dict]:
        """
        Get card info with fallback to alternative APIs.

        Args:
            grp_id: MTG Arena grpId as string
            log_errors: Whether to print error details
            skip_tokens: If True, skip likely tokens/cosmetics

        Returns:
            Card info dict or None, or "SKIP" string if it's a token/cosmetic
        """
        # Skip tokens and cosmetics
        if skip_tokens and self.is_likely_token_or_cosmetic(grp_id):
            return "SKIP"

        # Check cache first
        if grp_id in self.cache:
            cached = self.cache[grp_id]
            # If it's marked as unknown, return None (not the cached unknown data)
            if cached.get('set') == 'UNK':
                return None
            return cached

        # Try Scryfall first with detailed error checking
        try:
            url = f"https://api.scryfall.com/cards/arena/{grp_id}"
            response = requests.get(url, timeout=5)

            if response.status_code == 200:
                card_data = response.json()
                card_info = {
                    'name': card_data.get('name'),
                    'set': card_data.get('set', '').upper(),
                    'set_name': card_data.get('set_name', ''),
                    'collector_number': card_data.get('collector_number'),
                    'rarity': card_data.get('rarity', '').capitalize(),
                    'colors': card_data.get('colors', []),
                    'type_line': card_data.get('type_line', ''),
                    'mana_cost': card_data.get('mana_cost', ''),
                    'cmc': card_data.get('cmc', 0),
                }
                self.cache[grp_id] = card_info
                self._save_cache()
                time.sleep(0.1)  # Rate limit
                return card_info
            elif response.status_code == 404:
                if log_errors:
                    print(f"grpId {grp_id}: Not found in Scryfall (404)")
            else:
                if log_errors:
                    print(f"grpId {grp_id}: HTTP {response.status_code}")

        except Exception as e:
            if log_errors:
                print(f"grpId {grp_id}: Error - {e}")

        # Mark as unknown in cache to avoid repeated lookups
        unknown_info = {
            'name': f'Unknown Card',
            'set': 'UNK',
            'collector_number': grp_id,
            'rarity': 'Unknown'
        }
        self.cache[grp_id] = unknown_info
        self._save_cache()

        return None

    def get_card_name(self, grp_id: str) -> str:
        """
        Get just the card name for a grpId.

        Args:
            grp_id: MTG Arena grpId as string

        Returns:
            Card name or "Unknown Card (grpId)" if not found
        """
        info = self.get_card_info(grp_id)
        if info and 'name' in info:
            return info['name']
        return f"Unknown Card ({grp_id})"

    def bulk_fetch_cards(self, grp_ids: list) -> Dict[str, Dict]:
        """
        Fetch multiple cards efficiently.

        Args:
            grp_ids: List of grpIds to fetch

        Returns:
            Dictionary mapping grpId to card info
        """
        results = {}
        unfetched = [gid for gid in grp_ids if gid not in self.cache]

        print(f"Fetching card data for {len(unfetched)} cards from Scryfall...")
        print(f"({len(grp_ids) - len(unfetched)} already cached)")

        for i, grp_id in enumerate(unfetched):
            if i > 0 and i % 50 == 0:
                print(f"  Fetched {i}/{len(unfetched)} cards...")

            info = self.get_card_info(grp_id)
            if info:
                results[grp_id] = info

        # Add cached results
        for grp_id in grp_ids:
            if grp_id in self.cache:
                results[grp_id] = self.cache[grp_id]

        print(f"✓ Card data fetched: {len(results)}/{len(grp_ids)} cards found")

        return results


def format_collection_readable(collection_data: Dict, card_db: CardDatabase = None) -> str:
    """
    Format collection data as human-readable text.

    Args:
        collection_data: Collection dict with 'cards' and 'wildcards'
        card_db: CardDatabase instance (creates new one if None)

    Returns:
        Formatted string with card names and quantities
    """
    if card_db is None:
        card_db = CardDatabase()

    cards = collection_data.get('cards', {})
    wildcards = collection_data.get('wildcards', {})

    lines = []
    lines.append("=" * 60)
    lines.append("YOUR MTG ARENA COLLECTION")
    lines.append("=" * 60)
    lines.append("")

    # Wildcards summary
    lines.append("WILDCARDS:")
    for rarity, count in wildcards.items():
        lines.append(f"  {rarity}: {count}")
    lines.append("")

    # Fetch all card names
    grp_ids = list(cards.keys())
    card_info_map = card_db.bulk_fetch_cards(grp_ids)

    # Group by rarity
    by_rarity = {'Mythic': [], 'Rare': [], 'Uncommon': [], 'Common': []}

    for grp_id, quantity in cards.items():
        card_info = card_info_map.get(grp_id)
        if card_info:
            rarity = card_info.get('rarity', 'Common')
            name = card_info.get('name', f'Unknown ({grp_id})')
            set_code = card_info.get('set', '???')
            by_rarity[rarity].append((name, set_code, quantity))

    # Output by rarity
    for rarity in ['Mythic', 'Rare', 'Uncommon', 'Common']:
        if by_rarity[rarity]:
            lines.append(f"\n{rarity.upper()} ({len(by_rarity[rarity])} unique cards):")
            lines.append("-" * 60)

            # Sort by name
            for name, set_code, qty in sorted(by_rarity[rarity]):
                lines.append(f"  {qty}x {name} ({set_code})")

    lines.append("")
    lines.append("=" * 60)
    lines.append(f"TOTAL: {len(cards)} unique cards")
    lines.append("=" * 60)

    return "\n".join(lines)
