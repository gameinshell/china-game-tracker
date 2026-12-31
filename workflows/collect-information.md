# Workflow: Collect Information

Called by all `track-*` workflows and `generate-report.md`.

## Collection order: three waves, source-first, open query terms

Source-first avoids SEO aggregators dominating results, but locked query terms cause misses too (*Sumigiri* = *墨斩*, *Darkphobia* = *黑漆漆* were missed by Chinese official-name-only searches). Per-wave outlet lists, query expansion, and completion criteria are in `references/source-discovery.md`.

**Wave 1 · Direct source pickup** (do first, enumerate by category):
1. **Official sources**: company/game websites, newsrooms, official social accounts, Steam/console store pages, regulator notices, official financial reports; **key individuals' own accounts** (producer/director/voice actor/composer) must be searched proactively. S-grade (individual accounts A-grade); a single source suffices.
2. **Industry vertical media**: Youxiputao, ChuYou, Gcores, Youyan Society, indienova, GameLook, Jinghe, 17173, Gamersky editorial; overseas GamesIndustry.biz, Game Developer, Gematsu, IGN, etc. A-grade; a single source suffices.
- Run two retrieval lines together: ① `site:` scoping + exact date on known sources; ② unscoped broad probes using expanded name forms and action-word families to discover unplanned aliases, outlets, and domains. Snowball every new name back into the query set.

**Wave 2 · Cross-check** (for every Wave 1 candidate): trace the original publisher, assign `independence_group`, set verification status by grade.
3. **Industry figures and third-party data**: B-grade, **requires ≥2 cross-group independent sources** to state as fact; single source stays a lead.
4. **Social platforms and communities**: X, Reddit, Bilibili, Zhihu, Steam Community, TapTap — C-grade, **requires ≥2 cross-group independent sources**; single source stays a lead. For industry moves also read business/tech media (Cailianshe, Jiemian, 36Kr, NBD).

**Wave 3 · General-media sweep** (last): Chinese + English broad queries + mode-dimension paths + source-type paths, **filling only gaps left by waves 1–2**. New hits go back to wave 2 for verification, never directly into the body.

- **Cross-check discipline during collection**: never log a specific B/C-grade claim (organizer, date, amount, stake, classification) before finding an independent second source in parallel. Community-post details are especially error-prone; copying a single second-hand source has caused real errors. Unverified claims go to the lead area.

## Execution essentials

- **Three waves precede breadth**: direct sources → cross-check → general sweep. A broad search must not be the **only** starting move, but each wave carries one lightweight open-probe line for unplanned aliases and entities. Scanning the DB's existing `source` rows is never "collection complete". See `generate-report.md` step 0 for daily/weekly runs.
- **Never lock query terms (hard rule)**: for each object run `source-discovery.md` expansion — name forms (CN/EN/original/short/colloquial/producer/studio/publisher) × action-word families × unscoped probes; snowball new names. Chinese official name + fixed `site:` domains alone is incomplete.
- Web retrieval must cover Chinese and English. Use a **two-tier time window** for date-sensitive items: precise tier (last 1–2 days + exact date for daily; last 7 days for weekly), fallback tier (last 3–7 days) for delayed indexing and timezone offsets. Attribute by `event_date`, not search date. If the client has no time-filter parameter, express both tiers with exact-date and relative-date keywords.

- **Wave 3 paths, each queried independently** (only after waves 1–2): ① CN + EN dual path (official name + English name/aliases); ② mode-dimension paths — studio: hiring/funding/layoffs/new projects/publishing deals/personnel/operations; game: development/marketing/tests/Demo/launch/version updates/reception/sales/events/collabs/controversies; industry: new-game and new-studio registration (cross-cutting, all modes) plus **independent industry-move paths** (major-firm org changes/personnel, M&A and financing, quarterly financials, strategic shifts, using company name in CN + EN plus action words such as "腾讯 IEG 组织架构调整", "腾讯 财报 游戏收入", "Tencent IEG restructuring", and reading business/tech media rather than game verticals only — the 2026-12-15 Tencent IEG publishing-line reshuffle would be entirely missed by game-name-only search); also licences/policy, events/awards, market data, overseas publishing; ③ source-type paths (official notices, authoritative media, **key-person interviews**, native overseas media, review scores/awards, commercial data, community discussion). Cross-check important items in both languages. Official sources and key individuals' own accounts belong in wave 1, not left to chance in wave 3. Abstract theme labels are lenses, not query strings; queries land on concrete objects and action words.
- **Coverage breadth**: sweep every plausible category in the window, not just new games. Do not deliver two or three items because "no new game launched", and do not pad with unrelated news.
- Read original pages; verify figures and wording; never rely on search snippets.
- **Verify official English proper nouns at ingestion time (hard rule)**: whenever a new game, studio, or event is absent from `references/proper-nouns.md`, run the fixed verification sequence in `english-style.md` immediately (CN name + English, Steam store page, official domain/URL path, publisher newsroom, overseas media), write the verified name into the event description, and add it to the ledger. Only after steps 1–5 fail may you use pinyin plus a note. Do not defer this to report time, when context is thinnest.
- **Collect each platform separately, never merge**: create separate sources for Steam / PS Store / Xbox / Epic / official site with `platform` and `region`. **Checking one platform never justifies "not officially announced"** — PS Store often has a date while Steam is still TBD. Record conflicts side by side with capture time. See `references/platform-parity.md`.
- **Collect by account, not by platform**: classify the account first — game official (S), publisher official (S), core individual's own account (A, personal statement ≠ company line), employee (B), fan repost (C), lookalike (exclude). Cite which account and which platform; multiple posts by one account = one group. Deleted posts preserved only as screenshots are leads. See `references/social-accounts.md`.
- **Open official-account timelines, do not search for them (hard rule, added 2026-12-31)**: fetch each active tracker's registered official channels from `references/official-channels.md` and read in-window posts directly. For Weibo use the mirror `https://www.sina.cn/media/<uid>` (fetchable headless); `m.weibo.cn/u/<uid>` redirects to a visitor login wall and is not usable. Keyword search never sees these posts: on 2026-12-31 17:09 《湮灭之潮》's official Weibo posted a 2027 New Year wallpaper, no media relayed it, the daily run only queried `湮灭之潮 12月31日` and returned empty, and the briefing reported "no new events". Record `opened <channel> — latest post <date time>` per tracker in the execution summary; fill in any missing uid on the spot.
- **Proactively search key individuals' own accounts (hard rule, added 2026-12-15)**: for every active tracker, search registered producers, directors, voice actors, and music directors by name (e.g. *Tides of Annihilation*'s Kun Fu, Chen Qi, voice actor Angela Sant'Albano) using `"<name>" <game>`, plus platform names (Instagram/X/Weibo) and the current month. These posts break first, with media relaying later; game-name-only search misses them entirely. Multiple outlets relaying one personal post form one original group, count as one independent source, and must not be called "officially announced" without an official statement.
- **Step 1 at ingestion: verify actual occurrence date (hard rule)**. Before writing `event_date`, answer "on what day did this actually happen?" — never default to today. Use three anchors: source timestamps (notice signature, post timestamp, data snapshot), in-text time clues ("today/yesterday/last week/Month Day"; "recently" must be traced to a specific date), and event-type anchors (announcement = signature date, interview = publication date, launch = actual day, data = cutoff date, status statement = observation baseline). **Old events inside weekly digests and roundups take the event's date, not the digest's publication date.** Run `python scripts/db.py event audit-dates` after ingestion; `published_at` earlier than `event_date` is a strong signal of a too-late date. See `event-schema.md`.
- **Log status statements as `baseline`, not events (hard rule)**: "still unannounced / still unpriced / specs still TBD / dates still conflicting" are not new events. On first confirmation you may log `event_type=status`, `report_policy=baseline`, `importance=low`, then never repeat it and never include it in briefings. Create a `normal` event only on a genuine change (date set, price announced, test opened, specs revealed).
- **Check for a main event before logging an excerpt (hard rule)**: if an article is a secondary excerpt of an interview / stream / open letter, look for an existing main event with the same subject, type, `event_date` ±7 days, and same original source. If found, create `event_type=excerpt` with `origin_event_id`, `event_date` = excerpt date, `description` = new disclosures only; if nothing new, just add the outlet to the main event's sources. See `event-schema.md`.
- **Wide-search surface covers everything related to Chinese games, and every path cross-cuts for new games (hard rule, confirmed 2026-12-17)**: not restricted to the "Chinese new-game discovery" tracker; applies while tracking a specific game, studio, or industry theme. Cover new and live products, studios/companies, platforms/storefronts, publishing/investment, financials/market data, licences/policy, events/awards, personnel/org, key people/social, community/controversies. **At the end of every search path run new-game probes** ("新公布的国产游戏", "new Chinese game announced", "国产新作 首曝", "新游 上线 Steam", "游戏 版号 过审") and send absent Chinese games to the candidate flow below. *Fuya Soul* on 2026-12-17 was found while tracking *Phantom Blade Zero* / Tencent IEG.
- **Log new games as candidates first, then ask once about a dedicated tracker (hard rule, confirmed 2026-12-15, extended 2026-12-17)**: for any Chinese game found on **any** wide-search path that is absent from the DB or has no dedicated tracker, first log a candidate entity (`entity_type=game`, `verification_status=unverified`, linked source), then **at the end of the current reply** ask whether to create a dedicated tracker, with at most 4 choices. Use a structured question tool if available; otherwise list numbered choices in plain text.
  - Confirmed → create a `mode=game` tracker, link the entity and existing events, then follow game-tracker dimensions.
  - Declined → leave in the industry tracker; append `Dedicated tracker: user declined (YYYY-MM-DD)` to the entity description; **never ask about that game again**.
  - To check whether it was already asked: look for that marker in the entity description or an existing dedicated tracker.
- Keep for each record: title, source, original URL, publication time, key original figures, event occurrence date.
- Multiple reposts of one event merge into one record, using the earliest or most authoritative source; others act as corroboration under the same `independence_group`.

## Traceability

Every factual event must land on a `source` record:

```bash
python db.py source add --json '{
  "source_name": "...", "source_url": "...",
  "source_type": "official", "source_level": "S",
  "publication_date": "<ISO8601>", "independence_group": "grp_<original_report_id>"
}'
```

`independence_group` rules: `references/source-reliability.md`. Reposts of the same original report share a group.

## When nothing is found

No new findings is a normal outcome. State "no new material information found in this run"; never pad with old news or invent anything.
