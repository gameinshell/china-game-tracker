# Source Discovery — Outlet Lists and Wave 1

Provides enumerable entry points for **Wave 1 (direct source pickup)** in `collect-information.md` and `generate-report.md`. The principle is **pull down from the source**, not guess upward from a broad sweep.

## Why source-first (hard rule, confirmed 2026-12-15)

Starting with broad queries fills the first page with SEO spec/wishlist sites: on 2026-12-15, "湮灭之潮 Tides of Annihilation 最新 12月" returned six wishlist/laptop-recommendation pages and missed Gamersky's 15:13 news entirely. Source-first avoids this structurally — **enumerate official sources and vertical media and check their updates directly, then cross-check, and only then sweep broadly for gaps.**

Three waves, source-first with cross-iteration, query terms never locked:

| Wave | Action | Source grade | Single source OK? |
|---|---|---|---|
| 1 · Direct source pickup | Enumerate official sources + industry verticals, check in-window updates; run unscoped broad probes in parallel for unplanned outlets and aliases | S / A | Yes for S and A |
| 2 · Cross-check | Trace original publisher, find a second cross-group source, set verification status; snowball new terms | Any | B/C requires ≥2 cross-group independent sources |
| 3 · General-media sweep | CN + EN broad queries, all dimensions, loose time fallback, filling only gaps | Mostly B / C | New hits return to wave 2 |

## Wave 1 outlet lists

### 1. Official sources (S-grade, check first, single source allowed)

By target type:
- **Game website / newsroom**: site notices, devlogs, press releases. Take the domain from the entity's `official_url`; verify live rather than guessing from pinyin.
- **Platform store pages**: check Steam / PS Store / Xbox / Epic / Nintendo eShop independently (`platform-parity.md`). Steam's News/Updates tab is often the earliest first-party post.
- **Steam storefront scan (fixed Wave 1 entry, added 2026-12-25)**: at the start of each "update", run `python scripts/steam_scan.py` to produce a candidate list — union of four seed paths (new and trending, release-date descending, top sellers, coming soon) + local `steam_snapshot.json` diff → "newly visible store page today" and "coming_soon flipped to released". The script writes only snapshot and candidate JSON, never `tracker.db`. SteamDB forbids automated scraping — manual spot checks only, never in the pipeline. **First run builds a baseline; never report the initial batch as today's news.** Without a full appid list, "new page" means "visible today", not "created today". See `workflows/discover-entities.md`.
- **Official social accounts — fetch the timeline, don't search**: verified accounts only (Weibo / X / Bilibili / YouTube). Open each active tracker's registered URL in `official-channels.md` — for Weibo `https://www.sina.cn/media/<uid>` works headless, while `m.weibo.cn/u/<uid>` redirects to a login wall. Record `opened <channel> — latest post <time>` per tracker; a keyword query is not a check (2026-12-31: 《湮灭之潮》's official New Year wallpaper post was missed exactly this way). See `social-accounts.md`.
- **Key individuals' own accounts**: producer, director, voice actor, music director (A-grade; personal statement ≠ company line). This was the exact 2026-12-15 miss — the news broke on a voice actor's Instagram before media relayed it. Build the list from `proper-nouns.md` and entity relationships.
- **Regulator and capital disclosures**: publication-licence notices, listed-company financial reports, exchange filings, corporate registry and trademark records (industry/studio tracking).

### 2. Industry vertical media (A-grade, first-hand editorial, single source allowed)

**China**: Youxiputao (游戏葡萄), ChuYou (触乐), Gcores (机核), Youyan Society (游研社), indienova, GameLook, Youxituoluo (游戏陀螺), Jinghe (竞核), 17173, Gamersky editorial (游民星空采编稿), Youxi Chaguan (游戏茶馆), GameRes, VGtime.

**Overseas**: GamesIndustry.biz, Game Developer, Gematsu, Eurogamer, IGN, PC Gamer, VGC, 4Gamer, Famitsu, Automaton, PocketGamer.biz.

**Business/tech media mandatory for industry moves** (B-grade, cross-check): Cailianshe (财联社), Jiemian (界面新闻), NBD (每日经济新闻), 36Kr (36氪), TMTPost (钛媒体), Yicai (第一财经). Org, personnel, and earnings news often appears only in these outlets and company announcements, never in game verticals.

### 3. General media (Wave 3 only, B/C-grade, gap-filling)

Portal game channels, tech media, aggregators, social relays, community forums. **Not Wave 1 entry points** — they fill what waves 1–2 missed and must return to wave 2 for original-source tracing and cross-group verification before entering the body. Grading rules: `source-reliability.md`.

## Query expansion (a method, not a fixed list; hard rule)

**Combine five techniques: `site:` pinning + unscoped broad probes + multiple name forms + action-word families + two-tier time windows.** Templates illustrate technique; **never copy them as a fixed vocabulary** — locked vocabularies miss aliases, translations, original-language names, industry moves, and same-day articles (*Sumigiri* / *墨斩*, *Darkphobia* / *黑漆漆*, Tencent IEG restructuring are documented cases).

### 1. One name, many forms

List every searchable form and query each; **never search only the official Chinese name**:
- **Names**: official CN / official EN / alias / short form / original-language name (JP, KR, EN) / former name or development codename.
- **Makers**: studio, developer, publisher (both CN and EN).
- **People**: producer, director, voice actor, music director by name (CN and EN).
- **Platforms/channels**: Steam / PS Store / Xbox / Epic / Weibo / X / Instagram — separate queries.
- **Colloquial names and mechanics**: community shorthand, mechanic nicknames, parent IP series name.
- **Unknown objects / cross-cutting probe at the end of every wide search (2026-12-17, all modes)**: use broad probes to surface Chinese games absent from the DB — `国产新游戏 首曝`, `国产新作 公布`, `new Chinese game announced`, `Chinese indie game released`, `Steam 新品 国产`, `PS 榜单 国产`, `游戏 版号 过审`; then expand the discovered name using the table above, log as candidate, and ask. The wide-search surface itself covers all Chinese-game dimensions (games, studios, platforms, publishing/investment, financials/market, licences/policy, events/awards, personnel/org, key people/social, community/controversies); new-game probing is a cross-cutting close, not the sole purpose.
- **Business moves require a separate independent probe path (added 2026-12-20 after the missed Tencent 8% stake in *Huangtian Nitu*)**: "game name + action word" cannot cover investment. Query **investor/acquirer + action + percentage or entity**, independent of already-hit objects: `腾讯 持股 8% 游戏`, `腾讯 投资 游戏公司 持股`, `获腾讯投资 国产单机`, `工商变更 股东 游戏公司`, `游戏工作室 融资 持股比例`, `Tencent stake game studio`, `acquires stake Chinese game studio`. Percentage figures and registry terms ("工商变更", "投资人变更") never appear in game-name coverage. Back in wave 2, trace the registry filing; if unavailable, mark `unverified` and state whether the current registry shareholder list matches the report (2026-12-20 *Huangtian Nitu* had a reported 8% stake absent from the registry platform).
- **Overnight publication fallback**: original vertical-media pieces first published after 20:00 local time still fall in the next day's 24-hour window; include them in the next run even if a daily already ran the previous evening.

### 2. Action-word families (pick as needed, never copy verbatim)

- **Announce**: 公布 / 首曝 / 公开 / 官宣 / 宣布 / 揭晓 / 亮相 / 放出 / 释出 / 发布 / 预告 / 曝光 / announce / reveal / unveil
- **Launch**: 上线 / 开测 / 测试 / 发售 / 上市 / 登陆 / 上架 / 推出 / 定档 / launch / release / Steam
- **Business**: 融资 / 收购 / 投资 / 裁员 / 调整 / 换帅 / 财报 / 合作 / 联动 / acquire / investment / revenue / restructuring
- **Reception**: 评分 / 评价 / 口碑 / 获奖 / 销量 / 愿望单 / review / award / sales

### 3. Query templates (illustrative, not fixed terms)

```
# Official source pinning (only after domain is confirmed)
site:<official_domain> <any name form>
site:<official_domain> <name> <action word> <exact date>
<name> site:store.steampowered.com/news

# Vertical media pinning (only after domain is confirmed)
site:<vertical_domain> <name>
site:<vertical_domain> <name> <action word>

# Unscoped broad probe (mandatory once per object; finds unplanned aliases/outlets/domains)
<name> <alias> <action word> <exact date>
"<person name>" <name> OR Instagram OR X OR 微博 <current month>

# Loose time fallback (delayed indexing / timezone offsets; attribute by event_date)
<name> <action word> <last 7 days>
```

**Domain discipline**: use `site:` only for **confirmed** domains. Verify a vertical outlet's domain on first use; when unsure, query "outlet full name + object" without `site:` rather than guessing. Known entry examples: Youxiputao `youxiputao.com`, Gamersky `gamersky.com`, Gematsu `gematsu.com`, IT Home `ithome.com`. Discover new domains through unscoped probes; do not stay locked to this list.

### 4. Two-tier time window (never only one tier)

- **Precise tier**: exact date (`2026年12月15日` / `today`) + 1–2 day filter when the client supports it; catches same-day news.
- **Fallback tier**: last 3–7 days / 3–7 day filter when supported; catches delayed indexing, timezone offsets, weekend backfills. Attribute by `event_date`; out-of-window goes to `backfill`, never today's headlines. If the client has no time-filter parameter, express both tiers with exact-date and relative-date keywords.

### 5. Snowball iteration (hard rule)

For every hit, extract newly appearing aliases, producers, platforms, partners, and media domains, add them to the expansion table, and search again. **The vocabulary grows; it is not written at departure.** After finding a new name, re-query it in wave 1 using the expansion table instead of writing it straight into a report — this is the main path to discovering objects like *Darkphobia* and *SUMIGIRI* that the official Chinese name cannot surface.

## Wave completion criteria

- **Wave 1 complete**: official sources and vertical media checked by category, **and expansion covered multiple name forms, action-word families, unscoped probes, and both time tiers**, with a written record of which sources updated and which did not. Official Chinese name + `site:` pinning alone is incomplete.
- **Wave 2 complete**: every candidate traced to its original publisher, `independence_group` assigned, status graded; snowballed terms re-queried. S/A single source may be confirmed; B/C needs ≥2 cross-group independent sources for the body, otherwise stays in leads.
- **Wave 3 complete**: broad queries (CN + EN, all dimensions, loose fallback) covered gaps; every new hit returned to wave 2.
- **Cross-iteration**: source-first is order and weight, not a one-way gate. New names found in wave 3 must return to wave 1 for expansion-based re-query.

## Common failure modes (self-check)

| Failure | Consequence | Correct practice |
|---|---|---|
| Broad sweep first, no source anchoring | SEO sites crowd out same-day news | Direct source pickup by category first |
| Locked to official CN name / fixed domains / fixed date | Systematic misses on aliases, translations, original names, industry moves, same-day articles | Multiple name forms + action families + unscoped probes + two time tiers |
| Only vague time words ("latest", "December") | Static reference pages | Exact date + precise tier, plus 3–7 day fallback |
| Official account "checked" by keyword search | Weibo-only posts (wallpapers, greetings, notices) never surface; a quiet window reported wrongly | Fetch each registered mirror URL from `official-channels.md`; record latest post time |
| Date-locked query (`<name> December 31`) as the only query | Search engines match almost nothing; silent zero results | Use `<name>` plus a time filter, or action words; never a bare date suffix |
| `site:` on a guessed domain | Empty results misread as "no updates" | Confirm domain first; omit `site:` when unsure |
| General-media hit straight into body | Aggregator counted as an independent source | Return to wave 2, trace original and cross-group |
| "No new findings" before Wave 1 is complete | A miss reported as a quiet window | Walk the full outlet list and expansion table before concluding |
| New name not re-queried | Alias object only mentioned by general media | Snowball terms and return to wave 1 |
