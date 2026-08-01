# Scryfall Search Syntax Cheat Sheet

Used with `GET /cards/search?q={query}`. Operators combine with spaces
(implicit AND). Full spec: https://scryfall.com/docs/syntax

| Operator | Meaning | Example |
|---|---|---|
| `c:` / `color:` | Card color | `c:red`, `c:uw` (both), `c>=2` (multicolor) |
| `id:` / `identity:` | Color identity (for Commander) | `id:bant` |
| `t:` / `type:` | Type line | `t:creature`, `t:legendary t:creature` |
| `cmc:` | Converted mana cost / mana value | `cmc=3`, `cmc<=2`, `cmc>=6` |
| `pow:` / `tou:` | Power / toughness | `pow>=4 tou<=2` |
| `set:` / `s:` | Set code | `set:mh3` |
| `r:` / `rarity:` | Rarity | `r:mythic`, `r>=rare` |
| `f:` / `format:` | Legal in format | `f:modern`, `f:commander` |
| `o:` / `oracle:` | Oracle text search | `o:"draw a card"` |
| `is:` | Special attributes | `is:commander`, `is:reprint`, `is:foil` |
| `m:` / `mana:` | Exact mana cost | `m:{2}{U}{U}` |
| `year:` | Release year | `year>=2020` |
| `a:` / `artist:` | Illustrator | `a:"rebecca guay"` |
| `-` (prefix) | Negate any operator | `-t:land` |
| `OR` | Explicit OR (default is AND) | `t:goblin OR t:elf` |
| `()`  | Group clauses | `(t:instant OR t:sorcery) c:r` |

## Comparison operators

Numeric fields (`cmc`, `pow`, `tou`, `year`, rarity) accept
`=`, `!=`, `<`, `<=`, `>`, `>=`.

## Common combos

```
c:red t:instant cmc<=1                # cheap red instants
t:creature pow>=5 f:standard          # big standard creatures
o:"draw a card" t:artifact             # card-draw artifacts
id:bant t:legendary is:commander      # legal Bant commanders
-t:land f:pauper                       # non-land pauper-legal cards
```

Quote multi-word oracle text searches (`o:"enters the battlefield"`), and
URL-encode the whole query string when calling via curl (`+` for spaces,
`%22` for quotes, etc. — or just wrap in single quotes and let curl handle
simple cases).
