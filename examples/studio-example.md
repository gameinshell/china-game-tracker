# Example: Studio Tracking

> Illustrative example only. Event descriptions, numbers, and dates are placeholders for format demonstration, not real data.

## User request

`"Track Game Science."`

## Routing result

- Official name: Game Science (verified in `references/proper-nouns.md`; Chinese: 游戏科学)
- Mode: `studio`
- Primary entity: Game Science
- Scope: projects, personnel, funding, publishing, business developments
- Output language: bilingual, English-primary (English command) — each English block followed by a `ZH:` Chinese block; no Chinese glosses inside the English block

## Registration

```
entity add --json '{"entity_type":"studio","canonical_name":"Game Science","aliases":["游戏科学","游戏科学工作室"],"description":"Chinese game developer","verification_status":"verified"}'
→ entity_001

tracker add --json '{"name":"Game Science","mode":"studio","description":"Track projects, personnel, funding, publishing, operations","scope":{"entities":["entity_001"],"topics":["projects","personnel","funding","publishing","operations"],"include":[],"exclude":[]},"monitoring":{"frequency":"weekly","priority":"high"}}'
→ tracker_001

tracker link-entity --id tracker_001 --entity entity_001
```

## Report after one check (excerpt)

**Subject**: Game Science · `tracker_001`
**Period**: 2026-12-07 — 2026-12-13

### Key Findings
- Announced a new project (high · confirmed)
- An unverified team-size rumor surfaced (low · unverified, lead only)

### Events

**New Project Announced (high · confirmed)**
- Event date: 2026-12-10
- Discovered: 2026-12-11
- Description: {factual description drawn from the official announcement}
- Source: Official announcement (S, {url})
- Analysis: Following its previous title, the company continues to invest in premium single-player games, extending its lineup into a series. (Inference)

**Unverified Team-Size Rumor (low · unverified)**
- Source: Social platform (C)
- Note: Single source with no independent corroboration; retained as a lead only, excluded from the fact section.

### Changes vs. History
- Project lineup: {previous list} → one newly announced project

### What to Watch
- Whether the new project gets a release window and platform announcement

### Execution Summary
One official announcement produced the only confirmed event of the cycle. The team-size rumor failed the independent-corroboration threshold for C-level sources and was kept out of the fact section.

> For a Chinese command, the primary language flips to Chinese and output follows the paragraph-by-paragraph Chinese + `EN:` contract in `references/output-preferences.md`.
