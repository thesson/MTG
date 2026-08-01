---
name: scryfall
description: 'Look up live Magic: The Gathering card data (rules text, mana cost, prices, legality, images, rulings, sets) via the free Scryfall API. Use this skill whenever an MTG conversation touches a specific card, a card search ("all red instants under 2 mana", "green creatures with power 4+"), deck/format legality ("is Sol Ring legal in Commander?"), current prices, rulings, or anything where guessing from memory risks being wrong or outdated — card texts, prices, bannings, and set legality change over time, so prefer a live lookup over recalled knowledge whenever the API is reachable. Also use it for deckbuilding help, card image lookups, and bulk/set exploration.'
---

# Scryfall MTG Card Lookup

Scryfall (`https://api.scryfall.com`) is a free, no-auth-required REST API
with authoritative, current Magic: The Gathering data. Prefer calling it
over answering from memory any time correctness matters — card rulings
change, prices move daily, and legality changes with every ban
announcement.

## Quick rules

- No API key needed.
- Send a real `User-Agent` and `Accept: application/json` header.
- Keep ~50-100ms between calls when making several requests in a row
  (roughly 10 req/sec ceiling) — don't hammer it in a tight loop.
- Prefer `curl` via Bash for one-off lookups. It's simpler and faster than
  writing a script for a single card.
- If a lookup 404s, don't guess a name — try `/cards/autocomplete` or
  loosen the query before answering the user.

## Common tasks

### Look up one card by name

Use `fuzzy` unless you're certain of exact spelling (fuzzy tolerates typos
and partial names):

```bash
curl -sS -H "User-Agent: MTG-Skill/1.0" -H "Accept: application/json" \
  "https://api.scryfall.com/cards/named?fuzzy=lightning+bolt"
```

Pull out just what's relevant to the question — don't dump the whole JSON
blob on the user. For a rules question, quote `oracle_text`. For a price
question, quote `prices`. For "what does this card look like", surface the
`image_uris.normal` (or `.large`) link.

### Search for cards matching criteria

Use `/cards/search` with Scryfall's query syntax — this is the tool for
"find all X" requests:

```bash
curl -sS -H "User-Agent: MTG-Skill/1.0" -H "Accept: application/json" \
  "https://api.scryfall.com/cards/search?q=c%3Ared+t%3Ainstant+cmc%3D1"
```

See `references/search-syntax.md` for the operator reference (`c:`, `t:`,
`cmc:`, `pow:`/`tou:`, `set:`, `r:`, `f:`, `o:`, `is:`, etc.) — check it
whenever building a non-trivial query rather than guessing operator names.
Results are paginated at 175/page; check `has_more`/`next_page` if the
user needs more than that.

### Check format/deck legality

A single card lookup's `legalities` object already answers "is X legal in
Y" — no separate endpoint needed:

```bash
curl -sS -H "User-Agent: MTG-Skill/1.0" -H "Accept: application/json" \
  "https://api.scryfall.com/cards/named?exact=Sol+Ring" | \
  python3 -c "import json,sys; print(json.load(sys.stdin)['legalities'])"
```

For a whole decklist, look up each unique card name and check legality —
batch the calls with a short sleep between them rather than firing them
all at once (see `references/api-reference.md` for a scriptable example).

### Look up by set + collector number

Useful when the user references a specific printing (e.g. "MH3 #150"):

```bash
curl -sS -H "User-Agent: MTG-Skill/1.0" -H "Accept: application/json" \
  "https://api.scryfall.com/cards/mh3/150"
```

### Random card / autocomplete

```bash
curl -sS "https://api.scryfall.com/cards/random"
curl -sS "https://api.scryfall.com/cards/autocomplete?q=jace"
```

Autocomplete is handy when a card name is ambiguous or misremembered —
returns up to 20 candidate names to disambiguate before doing a full
lookup.

### Bulk / whole-database needs

If the user wants something that requires scanning the *entire* card
pool (e.g. "every card ever printed with exactly this text", building a
local database), don't loop `/cards/search` across thousands of pages.
Use the bulk data endpoint instead — see `references/api-reference.md`
for details on `/bulk-data` and the available datasets (`oracle_cards`,
`default_cards`, `all_cards`, `rulings`).

## Reading the response

Key fields worth knowing (full example in `references/api-reference.md`):

- `oracle_text` — current rules text (use this over recalled text).
- `mana_cost`, `cmc`, `type_line`, `colors` — core card facts.
- `prices` — `usd`, `usd_foil`, `usd_etched`, `eur`, `tix`. Note these can
  be `null` for cards with no current market listing.
- `legalities` — per-format `legal` / `not_legal` / `banned` /
  `restricted`.
- `image_uris` — `small`/`normal`/`large`/`png`/`art_crop`/`border_crop`.
  **Double-faced cards** store these per-face under `card_faces[]`
  instead of top-level `image_uris` — check for that array before
  assuming a single-faced layout.
- `oracle_id` — stable across all printings of a card; use it (not `id`)
  when the user cares about "the card" rather than one specific printing.

## Errors

A failed request returns `"object": "error"` with a `details` message and
a real HTTP status (404 for not-found, etc.). Check the status/object
before treating a response as card data, and surface the `details`
message to the user rather than a generic "couldn't find it."

## Reference

- `references/api-reference.md` — full endpoint list, example JSON
  response, and sample Python/JS snippets for multi-call workflows.
- `references/search-syntax.md` — Scryfall search operator cheat sheet.
