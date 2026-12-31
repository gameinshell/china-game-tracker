# Report Rules

Concrete layout templates live in `templates/`. This file states the hard rules shared by every report. **Output is bilingual in every mode** (中英对照, default hard rule): English command → English-primary, each English block followed by a `ZH:` Chinese block; Chinese command → Chinese-primary, each Chinese block followed by an `EN:` English block. Only an explicit `English only` / `纯英文` override removes Chinese blocks. See `SKILL.md` "Language policy" and `references/output-preferences.md`.

## Universal rules

1. **Every event is immediately followed by clickable source links**, never just source names or IDs. Links come from `report-data`'s `sources_expanded`: `Sources: [Outlet](URL) · [Outlet 2](URL2)` (Chinese-primary mode: `来源：[来源名](URL) · ...`). List all sources, omit none.
2. **Body = facts only; commentary goes to the execution summary (confirmed 2026-12-14)**: each item = subject + action + figures/time + source links. Use one short status tag where needed (`(third-party estimate)`, `(single source)`, `(unverified)`, `(per Steam page)`). **Analysis, inference, reasons for metric discrepancies, adoption advice, and risk commentary never enter the body** — "for scale only", "not citable as fact", "the gap is striking", "this suggests" all move to the closing execution summary.
3. **Coverage breadth first**: collect all in-window developments for the object; new games are one category, not the body. Do not compress a daily to two or three items because "no new game launched". "No new findings" is allowed only after walking every category, without repeating old news or padding with unrelated industry items.
4. **Unchanged status is not news (hard rule, 2026-12-14)**: "still unannounced", "still unpriced", "specs still TBD", "channel dates still conflicting" are non-changes. Archive with `report_policy=baseline`; never put in the briefing body; note once in the execution summary. Test: what would the reader miss if we did not publish this today? If nothing, omit it. Only genuine changes (date set, price announced, test opened, specs revealed) become `normal` events.
5. **One main event per interview + latest disclosure (hard rule, 2026-12-14)**: when an interview is split across outlets, `report-data` folds excerpts into the main event's `excerpts`. Write **main entry (original source) → "latest disclosure (excerpt on X date, same interview)" line (excerpt outlet)**. When promoted via `promoted_by_excerpt`, keep the original date and original source; never date the interview by the excerpt or call an excerpt "a media interview". See `event-schema.md`.
6. **Source-grade admission**: S/A single source may enter the body; **B/C requires ≥2 cross-group independent sources (`corroborated`)**, otherwise stay in the "unverified leads" area labelled "not cross-checked". Make the source grade evident per item.
7. **The database is the only source of links**: run `python scripts/db.py report-data --id <tracker_id>` and take `source_url` from `sources_expanded`. Never assemble URLs from memory, never cite unlogged sources.
8. **Wide search before retrieval (mandatory for daily/weekly)**: run real web searches per `research-methodology.md`, verify and log discoveries, then call `report-data`. Reading the DB alone is not a complete report.

## `report-data`

`db.py report-data --id <tracker_id> --window 24h` emits report-ready data, **filtered by `event_date` (occurrence date) by default**. Filtering by `discovered_at` (ingestion date) would present a game released in October or reviewed last week as today's news simply because it was logged today.

| Return group | Meaning | Use |
|---|---|---|
| `events` (`in_window: true`) | Occurred in window, not watermarked or status-changed | **Only source for the body**; `sources` expanded to `sources_expanded` with `source_id / source_name / source_url / source_level / independence_group` |
| `already_reported` | In window by `event_date`, watermarked, no material update | Execution summary only ("deduped N") |
| `upcoming` | `event_date` in the future | "Upcoming" section, not as accomplished fact |
| `backfill` | Discovered in window, occurred outside it | "Backfill" with original event date |

`--basis`: `event_date` (default) / `published_at` / `discovered_at` (audit only, surfaces old news). `--window`: `24h` / `48h` / `7d` / `all`. Weekly reports add `--include-reported` (see `workflows/generate-report.md`).

## Bilingual interleaving format (all modes)

- Every content block (event description, analysis, industry overview, change comparison, trend, watch item, unverified lead, execution-summary line) is immediately followed by its counterpart in the other language: `EN: {English}` after a Chinese block (Chinese-primary), or `ZH: {中文}` after an English block (English-primary). A block without its counterpart is non-compliant in either mode. An Overview / Key Takeaways summary at the end supplements but never replaces interleaving.
- Format: `EN: {translation}` / `ZH: {对照}` on a new line after a paragraph; nested `- EN: ...` / `- ZH: ...` for list items; `描述：{中文}\n  EN: {English}` or `Description: {English}\n  ZH: {中文}` inside field blocks. Keep headings and field labels in parallel form matching the primary language: "中文 / English" or "English / 中文". Source links may be shared by both blocks (one clickable source line per item is enough); never duplicate links with different URLs.
- **Entity names** use official English names (first mention may pair CN + EN, e.g. "游戏科学（Game Science）"), canonical name thereafter. In the English-primary mode the English block uses official English names without Chinese parenthetical glosses, and the `ZH:` block uses the established Chinese name (from the database or primary source). Proper-noun hard rules: `english-style.md` — official English names only, pinyin plus `no official English title` when unverified after the fixed search steps, never literal translation (*Lucky Hour* for *吉时已到* is wrong; the official title of *穿越火线：潜伏* is simply *Crossfire*).
- English style: clean, no Chinese parenthetical glosses, no over-rhetoric, faithful to the Chinese block with no added facts, figures, or judgments. Use terminology from `english-style.md`; numbers carry attribution (official/estimate, single platform/all platforms). `ZH:` style: faithful to the English block, same facts and attribution, natural Chinese game-industry wording, no added commentary.
- Do not translate URLs, link syntax, dates, numbers, IDs, or grade tags (`critical`/`high` etc.). Use official names for source outlets; Chinese outlet names may appear in the `ZH:` block.
- `ZH:` blocks may use Chinese proper nouns directly (e.g. 《影之刃零》, 网易) and do not need to follow the English proper-noun ledger.

## Document delivery: conversation by default; two files only on explicit request

- **No files by default (2026-12-15)**: write briefings and reports directly in the conversation. Do not create `.md` files and do not invoke any file-preview/presentation tool.
- **Only on explicit request** ("generate a document", "export an md", "save to file"), produce **two files** with identical facts and sources:

1. **Bilingual interleaved version** (e.g. `daily-briefing-2026-12-14.md`): follow the bilingual rules above, in the primary language of the command.
2. **English-only roundup version** (add `-en`, e.g. `daily-briefing-2026-12-14-en.md`): produced only when the user asks for the pure-English export; follow the format below, **zero Chinese, no Chinese glosses**.

### English-only roundup format

**H1 title**: "Domain + two or three highlights", joined by a colon.

```markdown
# China's game industry daily: Silver Palace goes live worldwide, Sword Sage: Awakening details its combat loop
```

**Items**: open with a **bold lead sentence** (subject + action + key figure), followed by a fact paragraph ending with numbered citations `[n][m]`. Blank line between items; no subheadings.

```markdown
**Silver Palace launches worldwide with more than 35 million pre-registrations.** Happy Elements' Unreal Engine 5 open-world detective action RPG went live on December 14 on PC, PlayStation 5, Android and iOS. ... [1][2]
```

**References**: after `---`, write `**References**`, then `n. Outlet, Month/Day, Title — <URL>`.

```markdown
---

**References**

1. Beijing News, 12/14, Silver Palace global launch on December 14 — <https://www.bjnews.com.cn/detail/1797235812129209.html>
```

**Writing rules**:
- Bold lead must carry information, not "more news today".
- **When a proper noun itself contains a colon, do not write "Name: Subtitle + verb"** (e.g. ~~**Sword Sage: Awakening details...**~~) — the colon reads as a clause break and breaks parallelism. Use an appositive: `**Sword Sage: Awakening, a Chinese folklore action RPG, details ...**`, or lead with the main title `**Sword Sage ...**` and give the full name in the paragraph.
- **No bare pipe `|` in body (2026-12-14 real failure)**: `Xbox Series X|S` makes Markdown render the whole paragraph as a two-column table, with citations pushed to the right column. Write `Xbox Series X/S`; change `A|B`, `1|2` likewise to slash or spaced form. **Pipes are allowed only in genuine tables.**
- Numbers match the original attribution: label estimates "third-party estimate", official figures "official".
- Avoid chaining em dashes; use commas, semicolons, parentheses.
- Official English proper nouns only (`proper-nouns.md`); no Chinese in the text.
- One paragraph per topic; different topics get separate paragraphs with their own bold lead.
- No closing summary paragraph; the format ends on the last fact.
- **Scan the finished file for `|`** and for platform strings like `X|S`, `PS5|Xbox`.

## Delivery order: body and execution summary separated (hard rule)

The delivery message contains **exactly two blocks**:

1. **Report body**: full intelligence content, in bilingual interleaved form in the primary language of the command — key findings, tracker updates, major changes, risks, unverified leads, and data gaps. Readers follow it without execution details interrupting.
2. **Closing execution summary**, separated by `---`, titled "Execution summary (reference only, not part of the report)" (Chinese-primary mode: "执行摘要（仅供参考，非报告正文）"). Holds search paths actually run and hits, logged/verified/downgraded counts, dedup count, trigger mode (manual, not background), covered window, and data gaps. **Every line carries its counterpart block** (`ZH:` after English lines in English-primary mode; `EN:` after Chinese lines in Chinese-primary mode).

**Never in the delivery message**: process narration ("I will now read the file", "wave 1 hit a lot", "now logging", "data looks right") or opening meta-commentary ("running a daily to test three rules"). Tool calls already show progress.

**Body vs execution summary boundary (tightened 2026-12-14)**:
- **Body = facts only**: who, what, numbers, time, source links, with one short tag; no explanation of why.
- **Execution summary = commentary**: reasons for metric differences, why a figure is discounted, adoption advice, cross-check process, retrieval coverage, logged counts, window, trigger mode.
- **Test**: remove the sentence — do the facts still stand? If yes, it is commentary → summary. If the reader would not know what happened, it is a fact → body.
- **Trackers with no new items do not occupy body space**; one line in the execution summary suffices.
- A caution about how to read a number is commentary → summary; only an event that is itself a risk (delay, cancellation, layoffs) enters the body risk section.

## Four report types

### Ad-hoc tracker report
Triggered by "report / check progress on one tracker". Contents: target, new events, change comparison, verification status, next watch items. See `templates/studio-report.md`, `game-report.md`, `industry-report.md`.

### Daily briefing
Aggregates the day's new items across all active trackers. Structure: key findings (critical/high first) → per-tracker updates → unverified leads → summary. See `templates/daily-briefing.md`. Independent of `china-game-daily`; focused on changes to tracked objects, not whole-industry news.

### Weekly report
Structure per the "Section order" rule below. See `templates/weekly-report.md`.

### Deep research
Special investigation; must state methodology, data limitations, and conclusion confidence. See `workflows/deep-research.md`.

## Ordering rules

### Ad-hoc tracker reports (studio / game / industry)
- **Time is the primary key**: body events in reverse `event_date` order, newest first.
- **Importance is the secondary key**: within the same time band (same day; group by week if span >1 week), order `critical > high > medium > low`. Mark with 🔴🟠🟡 so lower-ranked items are not missed.
- **Independent summary layer**: top "key findings" ordered by importance, complementing rather than replacing the timeline.
- **Every item carries its `event_date`**: readers can judge chronology without relying on order.
- **Audience preference tunes only the secondary key**: investors → funding, developers → tech/projects, publishers → market. Never change the time key, facts, or verification grade.

### Daily and weekly reports
- Daily: retrieve by window, then order "key findings" by importance (scanning report).
- Weekly: use the section order below, reverse chronological within each section.
- **Weekly/summary section order (hard rule, 2026-12-27)**:
  1. Priority trackers / 重点跟踪 — objects with dedicated trackers (e.g. *Phantom Blade Zero*, *Burn Nor Blaze*, *ANANTA*, *Varsapura*), subsections in tracker order.
  2. New game information / 新游信息 — naming, dating, reveals, launches/betas and versions, tests and live ops, studio roadmap disclosures; reverse chronological.
  3. Investment and key industry moves / 投资以及重要动态 — financing, personnel and org changes, market data, controversies and risks, events and community activities; reverse chronological.
  4. AI and industry technology / AI 内容 — AI tools, AI platform data, AI workshops, AI-driven capital moves; **always last**.
  - Both the bilingual document and the English-only roundup follow this order; the English roundup uses no subheadings, only paragraph order.

## Fact-labelling examples

```
[High · Confirmed] Game Science reveals Black Myth: Zhong Kui trailer (2026-12-01, official announcement, S-grade)
  Analysis: the studio returns to single-player buy-to-play after Black Myth: Wukong, extending the series. (Inference)
[Medium · Unverified] Rumoured layoffs at a studio (social platform, C-grade, unverified, lead only)
[Low · Not cross-checked] Community claim of a DLC name (single C-grade community source, unverified, not cross-checked, lead only)
```

This makes facts, inference, and leads immediately distinguishable. Every single-source B/C lead must carry "not cross-checked".
