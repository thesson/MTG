#!/usr/bin/env python3
"""Look up Magic: The Gathering cards via the Scryfall API.

Standalone script — run it anywhere with normal outbound internet access
(it does not depend on any sandbox-specific setup). See scryfall-api.md
and .claude/skills/scryfall/ for the API reference this wraps.

Examples:
    python3 scripts/scryfall_lookup.py --name "Lightning Bolt"
    python3 scripts/scryfall_lookup.py --search "c:red t:instant cmc<=1"
    python3 scripts/scryfall_lookup.py --name "Sol Ring" --legality commander
"""

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API_BASE = "https://api.scryfall.com"
HEADERS = {
    "User-Agent": "MTG-Skill-Script/1.0",
    "Accept": "application/json",
}
RATE_LIMIT_SECONDS = 0.1


def _get(path, params=None):
    url = f"{API_BASE}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as e:
        data = json.load(e)
        print(f"Scryfall error {e.code}: {data.get('details', data)}", file=sys.stderr)
        sys.exit(1)
    finally:
        time.sleep(RATE_LIMIT_SECONDS)
    return data


def get_card_by_name(name, fuzzy=True):
    key = "fuzzy" if fuzzy else "exact"
    return _get("/cards/named", {key: name})


def search_cards(query):
    return _get("/cards/search", {"q": query})


def print_card_summary(card):
    print(f"{card['name']}  {card.get('mana_cost', '')}  ({card.get('type_line', '')})")
    if card.get("oracle_text"):
        print(f"  {card['oracle_text']}")
    prices = card.get("prices", {})
    if prices.get("usd"):
        print(f"  USD: ${prices['usd']}" + (f"  (foil: ${prices['usd_foil']})" if prices.get("usd_foil") else ""))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", help="Card name to look up (fuzzy match by default)")
    parser.add_argument("--exact", action="store_true", help="Require an exact name match with --name")
    parser.add_argument("--search", help="Scryfall search query, e.g. 'c:red t:instant cmc<=1'")
    parser.add_argument("--legality", help="With --name, print legality for this format (e.g. commander, modern)")
    parser.add_argument("--limit", type=int, default=10, help="Max results to print for --search (default 10)")
    args = parser.parse_args()

    if not args.name and not args.search:
        # Default demo lookup so the script has sensible output with no args
        # (handy for a one-click CI smoke test).
        args.name = "Black Lotus"

    if args.name:
        card = get_card_by_name(args.name, fuzzy=not args.exact)
        print_card_summary(card)
        if args.legality:
            status = card.get("legalities", {}).get(args.legality, "unknown")
            print(f"  Legal in {args.legality}: {status}")

    if args.search:
        result = search_cards(args.search)
        total = result.get("total_cards", 0)
        print(f"\n{total} card(s) matched \"{args.search}\" (showing up to {args.limit}):")
        for card in result.get("data", [])[: args.limit]:
            print_card_summary(card)
            print()


if __name__ == "__main__":
    main()
