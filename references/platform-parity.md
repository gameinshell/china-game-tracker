# Platform Parity — Handling Cross-Platform Official Differences

The same game or company can give different, even conflicting, information across official channels. This is normal, not a data-quality defect: storefronts update at different paces, regional publishing strategies differ, localization progresses differently. Handling it badly produces reports that say "officials said A, and officials also said B".

## Typical difference types (all real)

| Type | Manifestation | Example |
|---|---|---|
| Title | Different official names by market | *Sword & Fairy: The Twin Blades* in Western publishing vs Chinese-channel title |
| Release date | One platform dated, another TBD | Steam TBD, PS Store dated |
| Platform list | Store page lists only its own platform | Steam lists PC only, official site lists PC + PS5 + Xbox + Switch |
| Language support | Different language counts per store | Steam 11 languages, Epic 5 |
| Pricing | Regional pricing | CNY 198 in mainland China, USD 29.99 in the US |
| Rating / licence | Regional access differs | Domestic publication licence approved, overseas rating pending |
| Content | Regional version differences | Censorship edits, localization additions |
| Copy | Different descriptions | Official site says "buy-to-play", store page just says "paid" |

## Core principles

### 1. Attribute every fact to its platform; never merge into "officials said"

Write "per the Steam store page", "per PS Store", "per the publisher's website", "per IGN". **Never** write a blanket "officials announced" without naming the channel.

### 2. Platform authority hierarchy (for conflicts, never replaces attribution)

- **L1 Publisher press release / official product page**: positioning, platforms, release window.
- **L2 Platform storefronts** (Steam / PS Store / Xbox / Epic / Nintendo eShop): availability, pricing, languages, specs.
- **L3 Official social accounts** (X / Bilibili / Weibo / YouTube): fastest, but prone to slips and later corrections.
- **L4 Media paraphrase**: lead only, not an authoritative statement.

Prefer the higher tier on conflict; **same-tier conflicts are presented side by side, not adjudicated.**

### 3. Present conflicts side by side with capture time

Store pages change and platforms update on different schedules, so a conflict is often just "captured at different moments":

> Release info differs by platform: Steam still lists TBD (captured 2026-12-13); PS Store shows 2027-05-28 (captured 2026-12-13).

Do not write "officially confirmed for May 28" — that uses one platform to negate another.

### 4. The difference itself is intelligence

Platform and regional differences reflect publishing strategy: pricing → regional purchasing-power strategy; licence/rating → market access progress; content → censorship or localization stance; language support → overseas readiness; platform list → console exclusivity or timed exclusivity. Add a "Platform & Region Differences" section in reports **only when a real difference exists**.

### 5. Record titles by market, do not merge

One ledger entry may hold several official names with market labels: Western publishing name (use for English readers), Chinese-channel official name, Japanese/Korean names. **Never** treat the most common one as the sole official name.

### 6. Capture time must be traceable

`sources.retrieved_at` holds capture time; `sources.platform` and `sources.region` hold channel and region. When citing platform data, write "as of <date>" because store pages change at any time.

## Data-layer usage

| Field | Values |
|---|---|
| `platform` | `steam` / `psn` / `xbox` / `epic` / `eshop` / `official_web` / `social` / `media` / `data_platform` |
| `region` | `cn` / `global` / `na` / `eu` / `jp` / `hk_mo_tw` (Hong Kong, China / Macao, China / Taiwan, China) |

```bash
python scripts/db.py source add --json '{
  "source_name":"Steam store page · Swords of Legends",
  "source_url":"https://store.steampowered.com/app/4729320",
  "source_type":"official","source_level":"S",
  "platform":"steam","region":"global"
}'
```

A game's Steam page and PS Store page require **two separate `source` records**, each with its own `platform`, because they are two independently changing statements.

## Report wording

After "per-tracker updates" and before "risks", add only if applicable:

```markdown
## Platform & Region Differences / 平台与区域差异

- Release info: Steam still lists TBD, PS Store shows May 28, 2027 (both as of Dec 13, 2026).
  - 中文：发售信息存在平台差异：Steam 页仍标 TBD，PS Store 显示 2027-05-28（均截至 2026-12-13）。
```

If there is no difference, omit the whole section; do not write "no differences" as a placeholder.

## Prohibitions

- Merging different platforms into "one unified official line"
- Using one platform's date to negate another's
- Ignoring region when stating price (write "CNY 198 in mainland China", not "priced at CNY 198")
- Asserting "not officially announced" after checking only one platform (PS Store having a date while Steam does not is the most common case)
- Treating media paraphrase (L4) as a platform's official statement
