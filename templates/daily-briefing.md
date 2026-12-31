# Daily Briefing

**Date**: {YYYY-MM-DD}
**Trackers covered**: {active tracker list}

> Language (hard rule): bilingual 中英对照 in every mode. English command → English-primary, each English block followed by a `ZH:` Chinese block, headings as "English / 中文". Chinese command → Chinese-primary, each Chinese block followed by an `EN:` English block, headings as "中文 / English". Only an explicit `English only` / `纯英文` override removes Chinese blocks (`references/output-preferences.md`).
> This briefing covers changes to tracked objects, not whole-industry news. Independent of `china-game-daily`. Wide search first, then log, then retrieve — never just scan registered sources.
> **Coverage breadth first**: sweep all dimensions in the window (reveals, development, marketing, tests, launches, updates, reception, sales, partnerships, live ops, financing, licences/policy, events/awards, personnel, community, controversies). Do not compress to two or three items because "no new game launched".
> **Body = facts only**: who, what, numbers, time, clickable source links; one short status tag where needed (`(third-party estimate)`, `(single source)`, `(per Steam page)`). Commentary goes to the closing execution summary. Omit sections for trackers with no new items.

## Top Stories

{2–5 critical/high items, one line + source each}
- {one-line English highlight} ([Source](URL))

## Updates by Tracker

### {Tracker name} ({mode})
- [{importance} · {verification status}] {English event} ({event_date}, {source_level}-level source)
  - ZH: {中文对照，同一事实与数字} ([来源](URL))
  - Sources: [Outlet](URL) · [Outlet 2](URL2) — all `sources_expanded`, none omitted
- Change: {previous → current} / ZH: {中文对照}

{Repeat per tracker; group by dimension when there are many items}

## Major Changes

{Substantive state changes: delays, closures, acquisitions; with status tags and sources}

## Upcoming

{From `report-data` `upcoming` — dates in the future; phrase as scheduled, never as accomplished fact. Omit section if empty}
- {X is scheduled for {date}}

## Platform & Region Differences

{Only when official channels conflict; name platform and capture time, never merge into "one official line". Omit section if none}

## Risks to Watch

{Delay, layoff, cancellation signals with verification status}

## Unverified Leads

{Single-source or C-grade items only, explicitly labelled; never body facts}

## Late Additions (Backfill)

{From `report-data` `backfill`, with original `event_date`, labelled as backfill not today's news. Omit section if empty}
- {Item} (originally dated {YYYY-MM-DD}, logged late)

## Data Gaps

{State unavailable data or sources honestly; do not invent}

---

## Execution summary (reference only, not part of the report)

- **Window**: past 24 hours ({window_start} — {now}), filtered by `event_date` via `report-data --window 24h`
- **Trigger**: Manual (user-initiated, no background monitoring configured)
- **Caveats**: {everything deliberately excluded from the body — why figures conflict, why an estimate is discounted, why a statement is only a signal, why a tracker was quiet, why platform dates differ}
- **Search coverage**: {three waves actually run, routes queried, hits/misses, name forms expanded}
- **Dedup**: {N already-reported events removed via `reported_at` watermark; sum of `already_reported_count`}
- **Verification & ingestion**: {N new events, M cross-group corroborated, K downgraded to leads; name trackers with no news; corrections in revisions}
- **Watermark**: {body events marked reported; they will not repeat in the next edition}
- **Data gaps**: {if not listed above}

> Every execution-summary line is followed by its counterpart block: `ZH:` after English lines (English-primary) or `EN:` after Chinese lines (Chinese-primary).
