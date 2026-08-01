# Scryfall API Reference

Full endpoint list and examples. See the repo's top-level `scryfall-api.md`
for the original write-up this was adapted from.

## Base URL

```
https://api.scryfall.com
```

## Endpoints

| Endpoint | Purpose |
|---|---|
| `GET /cards/named?fuzzy={name}` | Best-guess match on a card name (tolerates typos/partial names) |
| `GET /cards/named?exact={name}` | Exact name match |
| `GET /cards/search?q={query}` | Full search using Scryfall query syntax (see `search-syntax.md`) |
| `GET /cards/{set_code}/{collector_number}` | Specific printing by set + collector number |
| `GET /cards/{id}` | Lookup by Scryfall UUID |
| `GET /cards/random` | Random card (optionally scoped with `?q=`) |
| `GET /cards/autocomplete?q={partial}` | Up to 20 candidate card names |
| `GET /bulk-data` | Links to full daily-updated datasets |

### Image shortcut

Redirects straight to a card image — good for embedding without parsing
JSON:

```
GET https://api.scryfall.com/cards/named?exact={name}&format=image
```

## Example card response (abbreviated)

```json
{
  "object": "card",
  "id": "e3285e6b-3e79-4d7c-bf96-d920f973b122",
  "oracle_id": "4457ed35-7c10-48c8-9776-456485fdf138",
  "name": "Lightning Bolt",
  "mana_cost": "{R}",
  "cmc": 1,
  "type_line": "Instant",
  "oracle_text": "Lightning Bolt deals 3 damage to any target.",
  "colors": ["R"],
  "set": "clb",
  "set_name": "Commander Legends: Battle for Baldur's Gate",
  "rarity": "common",
  "image_uris": {
    "small": "https://cards.scryfall.io/small/front/...jpg",
    "normal": "https://cards.scryfall.io/normal/front/...jpg",
    "large": "https://cards.scryfall.io/large/front/...jpg"
  },
  "prices": {
    "usd": "0.25",
    "usd_foil": "1.10",
    "eur": "0.20"
  },
  "legalities": {
    "standard": "not_legal",
    "modern": "legal",
    "commander": "legal"
  }
}
```

## Error response

```json
{
  "object": "error",
  "code": "not_found",
  "status": 404,
  "details": "No cards found matching “aslkdjaslkdj”"
}
```

Always check `object`/HTTP status before treating a response as card
data.

## Bulk data

For anything that needs to scan the whole card pool rather than a handful
of named cards, fetch a bulk dataset instead of paging through
`/cards/search`:

```bash
curl -sS "https://api.scryfall.com/bulk-data"
```

This returns download URLs for datasets like `oracle_cards` (one entry
per unique card), `default_cards` (one per printing), `all_cards`
(includes art variations), and `rulings`. Datasets refresh daily.

## Multi-call script examples

Useful when checking a whole decklist or batch of names — space calls out
instead of firing them all at once.

### Python

```python
import requests
import time

HEADERS = {
    "User-Agent": "MTG-Skill/1.0",
    "Accept": "application/json",
}

def get_card(name):
    resp = requests.get(
        "https://api.scryfall.com/cards/named",
        params={"fuzzy": name},
        headers=HEADERS,
    )
    resp.raise_for_status()
    time.sleep(0.1)  # stay well under the rate limit
    return resp.json()

def check_legality(names, format_name):
    results = {}
    for name in names:
        card = get_card(name)
        results[card["name"]] = card["legalities"].get(format_name, "unknown")
    return results

print(check_legality(["Sol Ring", "Mana Crypt", "Lightning Bolt"], "commander"))
```

### JavaScript

```javascript
async function getCard(name) {
  const res = await fetch(
    `https://api.scryfall.com/cards/named?fuzzy=${encodeURIComponent(name)}`,
    { headers: { Accept: "application/json" } }
  );
  if (!res.ok) throw new Error(`Scryfall error: ${res.status}`);
  return res.json();
}

getCard("Sol Ring").then((card) => console.log(card.name, card.oracle_text));
```

## Further reading

- Full API reference: https://scryfall.com/docs/api
- Search syntax reference: https://scryfall.com/docs/syntax
- Bulk data: https://scryfall.com/docs/api/bulk-data
