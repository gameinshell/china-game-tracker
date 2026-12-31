# Weekly Industry Report

**Week**: {YYYY-MM-DD — YYYY-MM-DD} (calendar-week boundaries; filter by `event_date`)
**Trackers covered**: {active tracker list}

> Language (hard rule): bilingual 中英对照 in every mode. English command → English-primary with a `ZH:` block after each English block; Chinese command → Chinese-primary with an `EN:` block after each Chinese block. Only an explicit `English only` / `纯英文` override removes Chinese blocks.
> **Weekly retrieval**: pass `--include-reported` to `report-data --window 7d`; every event with `event_date` inside the week enters the body regardless of `reported_at`. `backfill` stays out of the document.
> **Section order (hard rule)**: 1 Priority trackers → 2 New game information → 3 Investment and key industry moves → 4 AI content (always last). Omit empty sections.

## 1. Priority Trackers

{Objects with dedicated trackers (e.g. *Phantom Blade Zero*, *Burn Nor Blaze*, *ANANTA*, *Varsapura*), subsections in tracker order, reverse chronological within each}
- [{importance} · {verification status}] {English event} ({event_date}) — {fact paragraph} ([Source](URL))
  - ZH: {中文对照} ([来源](URL))

## 2. New Game Information

{Naming, dating, reveals, launches/betas and versions, tests and live ops, studio roadmap disclosures; reverse chronological}
- {Event + sources}

## 3. Investment and Key Industry Moves

{Financing, personnel and org changes, market data, controversies and risks, events and community activities; reverse chronological}
- {Event + sources}

## 4. AI Content

{AI tools, AI platform data, AI workshops, AI-driven capital moves — always last; reverse chronological}
- {Event + sources}

## Unverified Leads

{Single-source or C-grade items with grade and `unverified` label}

---

## Execution summary (reference only, not part of the report)

- **Window**: {start} — {end} (calendar week, by `event_date`; `--include-reported` applied; backfill excluded)
- **Trigger**: {manual / scheduled}
- **Search coverage**: {three-wave routes actually run and results}
- **Verification & ingestion**: {N new, M cross-group corroborated, K downgraded to leads; corrections in revisions}
- **Data gaps**: {state unavailable data or sources}
