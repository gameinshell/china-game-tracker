# Event Schema — Event Logging and Change Detection

## An event is the smallest unit of intelligence

News is not an event. A media article is a source; the underlying occurrence reported by many outlets is one event. The system deduplicates, verifies, grades, and detects changes around events so reports are not swamped by repeated coverage.

## Change types (`event_type`)

| Type | Example |
|---|---|
| `new` | New game reveal, new entity appears |
| `update` | Release-date change, version update |
| `expansion` | Studio hiring growth, new office |
| `partnership` | New publishing deal |
| `investment` | New investment event |
| `personnel` | Core staff change |
| `market` | Market performance shift |
| `risk` | Delay or cancellation |
| `closure` | Studio shutdown |
| `game_announcement` / `game_release` / `demo` / `event_showcase` | Game lifecycle subtypes |

## Deduplication (hard rule)

Repeated media coverage of one event must not create multiple events. Four dimensions:
1. Subject (`related_entities`)
2. Event type (`event_type`)
3. Occurrence date (`event_date`, day precision)
4. Content similarity (normalized `title`)

`db.py event add` computes `dedup_key` and blocks duplicates automatically:
- On `status=duplicate`, do not add a new event; use `tracker link-event` to link the existing event to the current tracker.
- Only use `--force` for a genuine fingerprint collision between distinct events (rare).
- Pre-check: `python db.py dedup-key --json '<json>'`.

Note: "trailer released" and "release date announced" for the same game are two events even on the same day; distinguish via `event_type` and `title`, do not lump both into `new`.

## Time discipline

Every event stores three separate timestamps:
- `event_date`: when the event occurred.
- `published_at`: when the source was published.
- `discovered_at`: when the agent found it (filled by `db.py`).

If media reported yesterday something that happened last month, `event_date` is last month and `published_at` is yesterday. Never substitute publication date for occurrence date.

### Step 1 at ingestion: verify actual occurrence date (hard rule, confirmed 2026-12-14)

**Before logging any event, answer "on what day did this actually happen?" and set `event_date` to that day. Never default to today.**

**Verification (use at least two of three anchors)**:
1. **Source timestamps**: article publication time, notice signature, social post timestamp, storefront snapshot.
2. **In-text time clues**: "today", "yesterday", "last week", "Month Day", "recently" — "recently" must be traced to a specific date or downgraded with "date to be verified".
3. **Event-type anchors**: see below.

| Event | `event_date` is |
|---|---|
| Official notice / statement / compensation plan | Signature or publication timestamp |
| Interview / feature | **Publication date**, not the date of a later paraphrase or repost |
| Game launch / sale / test opening | Actual day it went live or opened |
| Data estimate / chart | Data cutoff date (not capture date) |
| Status statement ("still unannounced", "still unpriced") | Observation baseline date, with "as of <date>" in the description |
| Event / showcase / release | Event start date; future events use their event date and land in `upcoming` |
| Media coverage of someone else's event | The day of the underlying event, not the coverage date |

**Five common mislabels to rule out**: ① media publication date instead of event date (weekly digests, roundups, "this week's events"); ② ingestion day; ③ paraphrase date instead of original publication date (ZOL/portal relaying *Global People*); ④ data capture date instead of cutoff date; ⑤ marking a future event date as today.

**Most effective automatic check: `published_at` earlier than `event_date`** — except for future events, this means `event_date` was set too late. Run `python db.py event audit-dates` to batch-check.

Real cases: event_042 *Swords of Legends* wishlist data had `published_at` 12-02 but `event_date` 12-13; event_045 *Global People* interview published 12-11 had `event_date` 12-14 (paraphrase date); event_052 *Sword and Fairy 4 Remake* gift-box notice on 12-11 was dated 12-14 (weekly-digest date). All the same error class.

### Media roundups do not confer a new date (hard rule, 2026-12-14)

**Old events appearing in weekly digests, "hot games" roundups, "this week's events", year-in-review, or trending collections keep their original occurrence date, never the roundup's publication date.**

- Method: when did this first happen? Take the earliest verifiable date among official notice, sale date, event opening, or first report.
- If one article mixes "old background + new development": **log the new development as its own event**, treat the old background as context or link the existing event, do not repeat or reuse the new date.
- A roundup published today does not mean the event happened today; such items belong in `backfill` with the original date, not today's body.
- Real case: the CNY 560 gift-box controversy for *Sword and Fairy 4 Remake* unfolded 12-05 to 12-11 (date announcement, sale, 12-07 FAQ, 12-11 extra compensation notice),intense media coverage on 12-13, and 12-14 was only a 17173 weekly digest and a NetEase roundup. Marking 12-14 as a new same-day event was a clear error.

### Three time questions before logging

1. On what day did this itself happen?
2. What day was the earliest report?
3. Is today's piece reporting a new development, or only summarizing old news?

If ③ is "only summarizing", either do not create a new event, or date it to the old day and place it in backfill.

## `report_policy`: status baselines stay out of briefings (hard rule, 2026-12-14)

**"Still unannounced", "still unpriced", "specs still TBD", "channel dates still conflicting" are not news — they are non-change.** Daily reports report change, not the status quo.

| Value | Meaning | In briefing? |
|---|---|---|
| `normal` (default) | Genuine change event | Yes |
| `baseline` | Current-state snapshot, no change | **No** — archived only; `report-data` excludes it and returns `excluded_baseline` |

- On first confirmation that an object is "unannounced / unpriced / undated", you may log one `report_policy=baseline`, `event_type=status`, `importance=low` record.
- **Never recreate it in later runs and never include it in a briefing.**
- **On a genuine change** (date set, price announced, test opened, specs revealed, channels aligned), create a new `normal` event. Keep the old baseline for comparison (`historical_comparison` may read "previously unannounced, now dated").
- Baselines do not enter highlights, risks, or any body section; one line in the execution summary suffices ("no change for tracker X in this window").

Test: **if we do not publish this today, what does the reader miss?** If nothing, it is a baseline, not an event.

Negative real case: *Swords of Legends* "release date still unannounced, no price, CPU/GPU/OS TBD, conflicting third-party dates" was marked `high` and put in daily highlights on 2026-12-13, then repeated verbatim on 12-14. Now `baseline` / `status` / `low` and removed. Positive case: "dated 2027-05-28, PC CNY 198" is a change (`normal`) and must be reported.

## One interview split into many: main event + derived excerpt (hard rule, 2026-12-14)

A long interview, showcase, or open letter is often split across outlets over days. Treating each piece as independent creates duplicate events and date confusion; logging only the first loses later disclosures. Use a **main event + derived excerpt** structure.

| Field | Main event | Derived excerpt |
|---|---|---|
| `event_id` | Original event | Own ID |
| `event_type` | Actual type (`interview` / `game_showcase` / `roadmap`, etc.) | **`excerpt`** |
| `event_date` | **Original publication/occurrence date** (e.g. interview 12-11) | **Excerpt publication date** (e.g. 12-14) |
| `origin_event_id` | Empty | **Points to main event** |
| `description` | Full key points of the interview | **New disclosures only (delta)**, no background repetition |
| `sources` | Original publisher (A/S) | Excerpt outlet; original source already on main event |

### Logging steps

1. On receiving a suspected excerpt, search for a main event with the same person/subject + same `event_type` + `event_date` within ±7 days + same original source.
2. Found → create an `excerpt` event with `origin_event_id`, `event_date` = excerpt date, `description` = new disclosures only. If nothing new, **do not create**; just add the outlet to the main event's sources.
3. Not found → this is the main event; grade by original publisher, `event_date` = original publication date.
4. Paraphrases with no new information (ZOL rewriting Tencent, portal reposts) do not become excerpts; they are corroboration sources on the main event.

### `report-data` aggregation

`report-data` folds excerpts into their main event:
- Excerpts do not occupy their own lines; they go into the main event's `excerpts` array (reverse chronological).
- When an excerpt lands in the window but the main event does not, **the main event is promoted into the body** with `promoted_by_excerpt: true` — the latest disclosure is visible while remaining attached to the original event.
- `excerpt_count` reports the folded count.

### Report presentation (critical)

Write the main event once (with its original source), then one "latest disclosure" line **naming the excerpt date and that it comes from the same interview**:

```
- Liang Qiwei's Global People interview (Dec 11): ... the two bosses were merged into one encounter. (Source: Global People)
  - Latest disclosure (Dec 14 excerpt, same interview): at a retrospective he listed dramatic acting as the weakest area, saying phantom enemies stood expressionless. (Source: Gamersky)
```

**Forbidden**: calling an excerpt "a media interview" (it is an excerpt); using the excerpt date as the interview date; creating two or more parallel main events for one interview.

Real case: Liang Qiwei's *Global People* interview (12-11) was split into "four-year remake / dual-boss merger" (ZOL, Youxia), "50-day delay" (Tencent), and "dramatic acting weakness / expressionless phantom" (Gamersky, 12-14). Correct handling: main event `event_045` (12-11, *Global People*), 12-14 as `event_055` (`excerpt`, `origin_event_id=event_045`), presented as "latest disclosure (Dec 14 excerpt, same interview)".

## Verification status (`verification_status`)

- `confirmed`: confirmed (directly supported by S-grade official source)
- `corroborated`: multi-source cross-check (must cross `independence_group`s)
- `unverified`: unverified
- `disputed`: sources conflict
- `rejected`: disproven

Never write `unverified` as `confirmed`. C-grade sources (social rumours / anonymous tips) may only be `unverified` leads, never body facts.

## Importance (`importance`)

| Level | Definition | Example |
|---|---|---|
| `critical` | Major industry shift | Studio closure, major acquisition |
| `high` | Important business change | New game reveal, formal launch, major financing |
| `medium` | Valuable progress | Demo update, key hiring, partnership |
| `low` | Routine information | Standard marketing, ordinary community discussion |

Grade by event impact, not page views. Audience preferences (investors → funding/equity, developers → hiring/tech, publishers → new games/market) affect ordering only, never objective facts or verification grade.

## Field discipline

- `sources`: at least one `source_id`; important events require multi-source cross-group verification.
- `description`: occurred facts only; label forecasts/plans explicitly ("officials said they plan to...").
- **Language of `title` and `description`**: match the user's command language (English command → English records; Chinese command → Chinese records, consistent with existing history). Do not rewrite existing historical records for language; translate facts accurately when rendering them in another language.
- `analysis`: impact analysis, kept separate from facts and worded as inference.
- `historical_comparison`: only additions and changes relative to the historical profile.

## Change-detection flow

Run the nine steps in `workflows/detect-changes.md` on every tracker run. "Real change" = a difference from the historical profile. Initial registration is a baseline, not a change. Repeated coverage is not a change. Corrections go into `revisions`, not new events.

## `db.py` commands

| Action | Command |
|---|---|
| Add event | `event add --json '<json>'` (auto-dedup) |
| List | `event list --where '{"importance":"high"}'` |
| Update/correct | `event update --id <id> --json '<partial>' --reason <reason>` |
| Link to tracker | `tracker link-event --id <tracker> --event <event>` |
| Unlink mistaken link | `tracker unlink-event --id <tracker> --event <event>` (removes link only, event stays) |
| Revisions | `revision list --table events --id <id>` |
