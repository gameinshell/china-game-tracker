# Example: Game Tracking

> Illustrative example only. Event descriptions, numbers, and dates are placeholders for format demonstration, not real data.

## User request

`"Track Phantom Blade Zero."`

## Routing result

- Official name: *Phantom Blade Zero* (verified in `references/proper-nouns.md`; Chinese: 影之刃零)
- Mode: `game`
- Primary entity: *Phantom Blade Zero* (game); related: S-Game (studio, developer)
- Scope: development progress, marketing, showcases, demos, release, Steam, market performance, live operations
- Output language: bilingual, English-primary (English command) — each English block followed by a `ZH:` Chinese block; no Chinese glosses inside the English block

## Registration

```
entity add --json '{"entity_type":"game","canonical_name":"Phantom Blade Zero","aliases":["影之刃零"],"verification_status":"verified"}'
→ entity_002
entity add --json '{"entity_type":"studio","canonical_name":"S-Game","aliases":["灵游坊"],"verification_status":"verified"}'
→ entity_003
rel add --from entity_003 --to entity_002 --relation develops --evidence <source_id>
tracker add --json '{"name":"Phantom Blade Zero","mode":"game",...}'
→ tracker_002
```

## Report after one check (excerpt)

**Subject**: *Phantom Blade Zero* · `tracker_002`
**Lifecycle stage**: Pre-launch marketing
**Period**: 2026-12-07 — 2026-12-13

### Key Findings
- Release window announced (high · corroborated)
- Demo received an update (medium · confirmed)

### Events

**Release Window Announced (high · corroborated)**
- Event date: 2026-12-09
- Discovered: 2026-12-09
- Stage: Pre-launch marketing → Release info
- Description: {facts cross-checked against the official announcement and authoritative outlets}
- Sources: Official announcement (S) + authoritative outlet (A), across different `independence_group`s
- Analysis: The release schedule enters its final stretch; market attention will shift to pre-orders and early-player feedback. (Inference)

**Demo Update (medium · confirmed)**
- Event date: 2026-12-12
- Description: {demo update details}
- Source: Official Steam store page (S)

### Steam and Market Data
- Wishlists: {estimate plus third-party platform source, or "no reliable data available"}
- Sales: Not applicable, not yet released

### Changes vs. History
- Release plan: {previous state} → release window announced this cycle

### Execution Summary
Corroborated release-window news and a Steam demo update drove this cycle. Two independent source groups support the release window; the demo update rests on the official store page alone. No unverified single-source claims entered the fact section.

> For a Chinese command such as `更新` or `看看影之刃零最近的变化`, the primary language flips to Chinese: each Chinese paragraph is followed by an `EN:` English paragraph. Both modes are bilingual interleaved, including the execution summary. See `references/output-preferences.md`.
