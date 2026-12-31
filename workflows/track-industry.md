# Workflow: Track Industry (industry-theme tracking)

Triggered when running a `mode=industry` tracker, e.g. "what's new this week in Chinese indie games going global?" / "看看中国独立游戏出海这周有什么新动向".

## Prerequisites

Read the tracker's topics and scope. Confirm `mode=industry`.

## Flow

### 1. Read the history
Read past events and logged entities to establish known participants and market landscape.

### 2. Collect new information
**Wide search first, registered sources second**, three paths in parallel per `references/research-methodology.md`: ① CN + EN dual path; ② dimension path — **new Chinese games/works are the primary registration target, no size limit** (indie, mid-size, AAA share one priority; e.g. "国产新游戏 公布 2026", "国产 3A 新作 首曝", "国产独立游戏 新作 发售", "new Chinese game announced 2026", "新成立的中国游戏工作室"), while the same round also covers development progress, marketing, launch, updates, reception, sales, financing, publishing deals, events/awards, licences/policy, personnel, and community discussion — **new games come first for registration, not as the only query**; ③ source-type path (official / authoritative media, key-person interviews, native overseas media, review scores/awards, commercial data, community discussion).

- **Themes are not queries (hard rule)**: labels such as "Chinese indie games going global" are filtering lenses only, never literal search strings. Queries land on concrete objects and action words, aiming at new games/studios. Expand terms from discovered entities; do not stay locked to the initial label.
- **New-game discovery first, no size limit (hard rule, registration only)**: a theme called "indie games" still registers AAA debuts, and a "AAA" theme still registers quality indie debuts. The test is "is this a newly surfaced Chinese game?", not its budget. **This cross-cutting obligation applies to all modes (confirmed 2026-12-17)**: `track-game` and `track-studio` also run new-game probes at the end and log/ask about other new titles encountered.
- **Coverage breadth (hard rule, report only)**: a report does not thin out because "no new game launched this window". Cover every in-window category relevant to the theme — new games, development, marketing, launch, updates, reception, sales, partnerships, live ops, financing, policy, events, personnel, community — breadth over narrow selection; if genuinely sparse, say so and do not pad. Registration priority governs who gets logged first; coverage breadth governs report length. Keep the two layers separate.

### 3. Proactively discover new entities (core of this mode)
Go to `discover-entities.md`: extract relevant unlogged entities, explain relevance, log candidate profiles, and list them for user confirmation. Do not include them in formal scope before approval.

### 4. Identify industry events
- Log financing/M&A, policy and regulation, market data, overseas publishing, events and awards as events.
- **Trace occurrence dates (hard rule)**: for financing, registry changes, and policy announcements, never use the weekly digest's publication date as `event_date`. Trace the actual registry/announcement change date and the media first-reveal date; digest paraphrases always go to `backfill` (2026-12-20 lesson: GuShen Intelligence's financing change dated 11-02/12-03 and first revealed 12-07 was wrongly placed in the 12-14~20 weekly body).
- Log investor–studio relationships via `rel`, `confirmed` only with a source.
- Trend claims require multiple independent events; do not declare a trend from a handful of articles.

### 5. Log
`source add` → `event add` (dedup) → entity discovery → `rel add` → `tracker link-event` → update `last_checked_at`.

### 6. Report
Go to `generate-report.md` with the industry template, in the language dictated by `references/output-preferences.md`.

## Analysis checklist (report should answer)

Overall industry moves, major participants, new entrants, financing and investment, market shifts, key policies, noteworthy trends, hypotheses needing verification. State evidence strength for trends; list uncertain items as "unverified hypotheses".
