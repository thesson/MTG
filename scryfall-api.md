# Using the Scryfall API to Look Up MTG Cards

[Scryfall](https://scryfall.com) provides a free, public REST API for
querying Magic: The Gathering card data — rules text, prices, images, sets,
legality, and more. This document covers the basics of calling the API to
look up cards.

## Base URL

```
https://api.scryfall.com
```

All requests are plain HTTPS `GET` requests and responses are JSON.

## Rate Limits & Etiquette

- Scryfall asks for **50–100ms between requests** (roughly 10 req/sec max).
  Add a small delay between calls in loops/scripts.
- Include a descriptive `User-Agent` and `Accept: application/json` header.
- Cache results locally when possible instead of re-fetching the same card.
- No API key is required.

```bash
curl -H "User-Agent: MyMtgApp/1.0" -H "Accept: application/json" \
  "https://api.scryfall.com/cards/named?exact=Black+Lotus"
```

## Core Endpoints

### 1. Fuzzy / Exact Name Lookup

Get a single card by name.

```
GET /cards/named?fuzzy={name}
GET /cards/named?exact={name}
```

- `fuzzy` tolerates typos and partial names (e.g. `"jace, the mind"` still
  resolves).
- `exact` requires the precise card name.

**Example:**

```bash
curl "https://api.scryfall.com/cards/named?fuzzy=lightning+bolt"
```

### 2. Card Search (Scryfall Search Syntax)

Search using Scryfall's query language — the same syntax used on the
website's search bar.

```
GET /cards/search?q={query}
```

**Example — all red instants that cost 1 mana:**

```bash
curl "https://api.scryfall.com/cards/search?q=c%3Ared+t%3Ainstant+cmc%3D1"
```

Useful search operators:

| Operator | Meaning | Example |
|---|---|---|
| `c:` or `color:` | Card color | `c:red` |
| `t:` or `type:` | Type line | `t:creature` |
| `cmc:` | Converted mana cost / mana value | `cmc=3` |
| `pow:` / `tou:` | Power / toughness | `pow>=4` |
| `set:` | Set code | `set:mh3` |
| `r:` or `rarity:` | Rarity | `r:mythic` |
| `f:` or `format:` | Legal format | `f:modern` |
| `o:` or `oracle:` | Oracle text search | `o:"draw a card"` |
| `is:` | Special attributes | `is:commander` |

Search results are paginated (175 cards per page); the response includes
`has_more` and `next_page` fields when more results exist.

### 3. Get Card by Set + Collector Number

```
GET /cards/{set_code}/{collector_number}
```

**Example:**

```bash
curl "https://api.scryfall.com/cards/mh3/150"
```

### 4. Get Card by Scryfall ID

```
GET /cards/{id}
```

Useful once you've stored a card's UUID from a previous lookup.

### 5. Random Card

```
GET /cards/random
```

Optionally accepts a search query (`?q=`) to randomize within a filtered
set.

### 6. Autocomplete

```
GET /cards/autocomplete?q={partial_name}
```

Returns up to 20 matching card name strings — handy for search-as-you-type
UI.

## Example Response (abbreviated)

```json
{
  "object": "card",
  "id": "e3285e6b-3e79-4d7c-bf96-d920f973b122",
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

Key fields to know:

- `image_uris` — direct links to card art at several resolutions
  (`small`, `normal`, `large`, `png`, `art_crop`, `border_crop`). Double-faced
  cards store these per-face under `card_faces[]` instead.
- `prices` — USD/EUR market prices (regular, foil, etched) and TIX.
- `legalities` — legal/not_legal/banned/restricted per format.
- `oracle_id` — stable ID shared across all printings of the same card
  (use this to track "the card" rather than one specific printing).

## Fetching a Card Image Directly

Scryfall also serves images directly:

```
GET https://api.scryfall.com/cards/named?exact={name}&format=image
```

This redirects straight to the card's normal-size image — convenient for
embedding in a webpage or Discord bot without parsing JSON first.

## Bulk Data

For downloading the entire card database at once (e.g. for offline search
or analysis), use the bulk data endpoint instead of looping over thousands
of individual requests:

```
GET /bulk-data
```

This returns download links for datasets like `oracle_cards`,
`default_cards`, `all_cards`, and `rulings`, updated daily.

## Example: Python Script

```python
import requests
import time

HEADERS = {
    "User-Agent": "MyMtgApp/1.0",
    "Accept": "application/json",
}

def get_card(name):
    resp = requests.get(
        "https://api.scryfall.com/cards/named",
        params={"fuzzy": name},
        headers=HEADERS,
    )
    resp.raise_for_status()
    time.sleep(0.1)  # be polite to the rate limit
    return resp.json()

card = get_card("Sol Ring")
print(card["name"], card["mana_cost"], card["oracle_text"])
```

## Example: JavaScript (fetch)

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

## Error Handling

Failed requests return an `object: "error"` payload with a `details`
message, e.g.:

```json
{
  "object": "error",
  "code": "not_found",
  "status": 404,
  "details": "No cards found matching “aslkdjaslkdj”"
}
```

Always check the HTTP status code before assuming the response is a card
object.

## Further Reading

- Full API reference: https://scryfall.com/docs/api
- Search syntax reference: https://scryfall.com/docs/syntax
- Bulk data: https://scryfall.com/docs/api/bulk-data
