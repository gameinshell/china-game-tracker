# Workflow: Generate Report

Triggered by "generate a report", "check progress", "daily briefing", "weekly roundup", "update", or at the end of any `track-*` flow. Output is bilingual 中英对照 in every mode (English-primary `ZH:` blocks for English commands, Chinese-primary `EN:` blocks for Chinese commands); see `SKILL.md` and `references/output-preferences.md`.

## 1. Determine report type

| User expression | Type | Template |
|---|---|---|
| Progress of one tracker | Ad-hoc report | `studio-report.md` / `game-report.md` / `industry-report.md` by mode |
| Daily / all trackers | Daily briefing | `daily-briefing.md` |
| Weekly / this week's summary | Weekly report | `weekly-report.md` |
| Special investigation | Deep research | `workflows/deep-research.md` |

## 2. Step 0 — three-wave search before reading events (mandatory for daily/weekly)

**Never treat "read the DB + render" as a complete daily report, never start with a broad sweep alone, and never lock query terms.** Before reading any events, run real web searches for every active tracker following `references/source-discovery.md`. Do not pre-assume answers, do not read only registered sources, do not search only the official Chinese name.

- **Wave 1 · Direct source pickup**: enumerate official sources (website/newsroom/store page/official social accounts — fetch the registered mirror URL in `references/official-channels.md`; a keyword query is not a check — and key individuals' own accounts) and industry vertical media; use `site:` scoping + exact dates; **in parallel run unscoped broad probes** from the expansion table (CN/EN/original/short/producer/studio/publisher × action-word families) to surface unplanned aliases and outlets. A single S/A-grade source suffices. Generic "latest / December" queries that return only wishlist or spec sites do not count, and neither does official Chinese name + fixed `site:` alone.
- **Wave 2 · Cross-check**: for every Wave 1 candidate, trace the original publisher, assign `independence_group`, set verification status by grade. B/C-grade items need ≥2 cross-group independent sources for the body, otherwise stay in the lead area.
- **Wave 3 · General-media sweep**: CN + EN dual path (`游戏科学` + `Game Science`), all mode-dimension paths, and a loose time fallback; **fill only what waves 1–2 missed**; send new hits back to wave 2, and re-query newly discovered names in wave 1 using the expansion table.
  - **Mode-dimension paths, every category**: studio → hiring/funding/layoffs/new projects/publishing deals/personnel/operations; game → development/marketing/tests/Demo/launch/version updates/reception/sales/events/collabs/controversies; industry → financing/M&A, licences/policy, events/awards, market data, overseas publishing, plus independent company-name paths for org changes, personnel, and financials (Tencent IEG, earnings, etc. are only caught on these paths). The wide-search surface covers **everything related to Chinese games**, not just the current tracker's mode.
  - **Cross-cutting new-game discovery (hard rule, 2026-12-17)**: at the end of **every** search path of **every** tracker, run new-game probes ("新公布的国产游戏", "new Chinese game announced", "国产新作 首曝", "新游 上线 Steam", "游戏 版号 过审"), log absent Chinese games as candidates, and ask at the end of the reply. **Not limited to the "Chinese new-game discovery" tracker** (*Fuya Soul* on 2026-12-17 surfaced while tracking *Phantom Blade Zero* / Tencent IEG). Discovery governs registration only and cannot replace the other dimensions: in a window with no new reveal, the remaining dimensions carry the report's substance and timeliness; never compress it to two or three items. Abstract theme labels ("going global") are lenses, not query strings.
  - **Source-type paths, every category**: official notices, authoritative media, **key-person interviews**, native overseas media (GamesIndustry.biz, Game Developer), review scores/awards, commercial data, community discussion — avoids confirmation bias.
- **Coverage breadth over narrow selection**: collect all in-window developments for the object. If genuinely sparse, state "quiet window for this object" and do not pad with unrelated news.
- **Two-tier time window**: precise tier (1–2 days + exact date for daily; 7 days for weekly), fallback tier (3–7 days) for delayed indexing and timezone offsets. Attribute by `event_date`; out-of-window goes to backfill. Read original pages, not snippets.
- Feed new findings through `collect-information` → `verify-events` → `detect-changes` → `event add` / `source add`, then proceed to step 3.
- Only if all three waves return nothing, state "three-wave search executed, no new findings"; never fill with old DB events. Source-first governs order and weight, with cross-iteration between waves, not one-way gates. The execution summary must state what each wave queried, found, and which name forms were expanded.

## 3. Step 1 — load trackers and data

`tracker get --id <id>` → read mode, scope, `last_checked_at`.
**Only after step 2 ingestion**, run:

```bash
python scripts/db.py report-data --id <id> --window 24h
```

Default filter is **`event_date` (occurrence date)**, not `discovered_at`. Filtering by discovery date would turn today's backfilled old news into "past 24 hours". Every event carries `sources_expanded` (with `source_url`); build the timeline and clickable links exclusively from that field.

| Return group | Meaning | Use |
|---|---|---|
| `events` | `in_window=true`, no `reported_at` or `changed_since_report=true` | **Only source for the report body** |
| `already_reported` | In-window by `event_date` but watermarked, no material update since | **Never in body or highlights**; write "deduped N reported items" in the execution summary (sum `already_reported_count` across trackers) |
| `upcoming` | `event_date` in the future (events, scheduled tests, reveals) | "Upcoming" section, not as accomplished fact |
| `backfill` | Discovered in window but occurred outside it | "Backfill" with original date; never mix into today's headlines |

- **Status-change re-reporting**: `changed_since_report=true` means a material `revision` occurred after `reported_at`; it may return to the body labelled "previously reported, status update".
- **Window**: `--window 24h` (default) / `48h` / `7d` / `all`.
- **Basis**: `--basis event_date` (default) / `published_at` / `discovered_at` (audit only, surfaces old news).
- **Weekly reports do NOT deduplicate (hard rule, confirmed 2026-12-20)**: a weekly roundup means "pull everything from the whole week". Every event with `event_date` in the week goes into the body regardless of `reported_at`; appearing in a daily briefing is not a reason to exclude it. Pass `--include-reported` (`report-data --id <t> --window 7d --include-reported`) so `already_reported` becomes zero and events return to `events`. Daily/ad-hoc reports keep the default dedup and do **not** pass this flag. Use calendar-week boundaries (e.g. 12-14 to 12-20) and filter precisely by `event_date` after retrieval; do not take the rolling `window_start` verbatim (12-13 would leak out-of-window items). `backfill` (event date outside the window) still stays out of the document per user request.
- For multi-tracker dailies, iterate all active trackers with their own windows.
- **Trigger mode**: manual by default, no background daemon. Disclose this honestly; never imply automatic push.
- **Never assemble source URLs from memory**: take links only from `sources_expanded`.

## 4. Step 2 — filter and order

- **Occurrence date governs**: `events` → body timeline; `upcoming` → upcoming; `backfill` → backfill with original date.
- **A weekly digest is not a same-week event (hard rule, confirmed 2026-12-20 after the GuShen Intelligence financing correction)**: publication inside the window does not mean the underlying event happened this week. Before logging, trace two dates — for registry/announcements the **actual change date**, for media first-reports the **first reveal date** — and take the earliest verifiable date as `event_date` / `published_at`. Youxituoluo weekly digests even state "some items may have occurred before this week"; such items always go to `backfill`. **The body takes only `events` returned by `report-data`; never promote `backfill` into the body or use it as a same-week trend argument.** If a trend cites old news, state its date and label it backfill context, not a new in-window fact.
- **Unchanged status is not news**: `report_policy=baseline` items are excluded by `report-data` and counted in `excluded_baseline`. Never write them into the body or highlights; note once in the execution summary that a tracker had no change.
- **Ad-hoc report body in reverse chronological order** by `event_date`. Within the same day (or week for multi-week spans), order by importance `critical > high > medium > low`.
- **Top "key findings" scan layer** ordered by importance, drawn only from `events` (no `backfill`). Daily highlights are importance-first; weekly sections are reverse chronological within each section.
- Audience tuning (investors → funding/equity, developers → hiring/tech, publishers → market/distribution) affects importance ordering within the same time band only, never the time key, facts, or verification grade.

## 5. Step 3 — fill the template

Fill the matching template in `templates/`. Each item carries title, concise description in both languages (primary block + counterpart), `event_date`, verification status, importance, and **clickable source links**.

Source line format: `Sources: [Outlet](URL) · [Outlet 2](URL2)` (Chinese-primary mode: `来源：[来源名](URL) · ...`), listing every source from `sources_expanded` with none omitted. Place the source line immediately after each item so readers can verify the original. One shared source line per item is enough; the paired `ZH:` / `EN:` block does not repeat the URL. Keep analysis separate and worded as inference.

## 6. Step 4 — proper-noun and English accuracy check (mandatory in both language modes)

Before drafting English text (in both modes, before drafting at all), list **every proper noun** in the piece — titles, companies/studios, people, events, awards, vehicle/mechanic nicknames — and check `references/proper-nouns.md`:
- In the ledger → use it verbatim, no variant.
- Absent → verify live (storefront → publisher newsroom → official social → overseas authoritative media) and add the verified entry to the ledger.
- Still unverified after the fixed search sequence → pinyin in italics + `no official English title`.
- **Forbidden**: literal translation of Chinese titles, "close enough" names from memory, two spellings for one entity in one report.

Then run the seven-point checklist in `references/english-style.md`: official source for each English proper noun; no literal self-translation; standard industry terms (buy-to-play, gameplay footage, publication licence, speedrun, reception, loot-and-extract); numbers with attribution (official/estimate, single platform/all platforms, review sample size); consistent naming; no invented words; faithful correspondence with the facts.

**Bilingual interleaving in both modes (hard rule)**: every content block (description, analysis, overview, change comparison, trend, observation, lead, execution-summary line) is immediately followed by its counterpart block — `ZH:` after each English block in English-primary mode, `EN:` after each Chinese block in Chinese-primary mode. Keep headings and field labels in parallel "English / 中文" or "中文 / English" form. An Overview / Key Takeaways summary at the end supplements, never replaces, interleaving. English-only output requires an explicit `English only` / `纯英文` override. See `references/report-templates.md`.

## 7. Step 5 — delivery order (hard rule)

The delivery message contains **exactly two blocks**:

1. **Report body**: complete per template, bilingual interleaved in the command's primary language (English + `ZH:` or Chinese + `EN:`; English-only only on explicit override). **Facts only** — who, what, numbers, time, source links, with one short status tag where needed (`(single source)`, `(unverified)`, `(third-party estimate)`). Move commentary ("for scale only", "not citable as fact", "why the two figures differ", "what this suggests") to the execution summary. **Trackers with no new items do not appear as sections.**
2. **Execution summary at the end**, separated by `---` and explicitly labelled "Execution summary (reference only, not part of the report)" (Chinese-primary mode: "执行摘要（仅供参考，非报告正文）"). Include: explanations omitted from the body; which wide-search paths actually ran and what they hit; counts logged/verified/downgraded; **dedup count** (sum of `already_reported_count`, phrased "already reported in an earlier edition, deduped N"); trigger mode (manual); covered window; data gaps; and the candidate-game prompt. **Every line carries its counterpart block**: `ZH:` after each English line in English-primary mode, `EN:` after each Chinese line in Chinese-primary mode.

**Test**: if removing a sentence leaves the facts intact, it is commentary → execution summary. If removing it leaves the reader not knowing what happened, it is a fact → body.

**Never write into the delivery message**: process narration ("I will now read the file", "wave 1 hit", "now logging", "data looks right") or opening meta-commentary ("running a daily to test three rules"). Tool calls already display progress.

- **Candidate-game prompt at the end (hard rule, 2026-12-15, extended 2026-12-17)**: aggregate new Chinese games found across all trackers' wide searches, then after the execution summary ask whether to create dedicated trackers (up to 4 candidates per prompt). Use a structured question tool if available, otherwise numbered plain-text choices. On refusal, append `Dedicated tracker: user declined (YYYY-MM-DD)` to the entity description and never ask again.
- **Mark reported after delivery (hard rule, 2026-12-15)**: stamp the watermark on the events actually used in the body so the next edition does not repeat them:
  - `python scripts/db.py event mark-reported --all-in-window <tracker_id> --window 24h` for all body events of one tracker; or
  - `python scripts/db.py event mark-reported --ids event_001,event_002` for specific events.
  - **Never mark** `already_reported`, `upcoming`, or `backfill` events. `changed_since_report=true` events revert to normal once marked. The command writes `reported_at` directly without a revision, so it cannot trigger a false status-change re-report.
  - State in the execution summary that body events have been marked and will not repeat next edition.
- Plain Markdown in the reply, not wrapped in a code fence (unless the user asks for a source file). Manual trigger never implies automatic push.

## Deep research

For a special investigation: widen the time and source range; explicitly state methodology, data limitations, and confidence of conclusions; tailor structure to the question but never omit those three elements. Every conclusion must trace to a specific source; keep inference separate from fact.
