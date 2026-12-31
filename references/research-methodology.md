# Research Methodology — Collection and Analysis Rules

## General principle

Collect around entities and themes, not generic keywords. Before anything enters the system, pass three gates: identify entity → grade source → judge whether it is a new event.

## Search execution

- Web retrieval must cover both Chinese and English sources. Read original pages; never rely on snippets.
- **Three waves, source-first (hard rule, confirmed 2026-12-15)**: direct source pickup → cross-check → general-media sweep, with cross-iteration and **never-locked query terms**. See `source-discovery.md`. Source-first prevents SEO spec sites from crowding out same-day news (2026-12-15 voice-actor news for *Tides of Annihilation* was entirely missed by "latest December" queries); locked terms cause the opposite miss (*Sumigiri* / *墨斩*, *Darkphobia* / *黑漆漆*, Tencent IEG restructuring were missed by official-Chinese-name-only or game-name-only searches). Guard against both.
  1. **Wave 1 · Direct source pickup**: enumerate official sources (website/newsroom/store page/official social/key individuals' own accounts) and vertical media; `site:` pinning + exact dates; **in parallel run unscoped broad probes** from the expansion table for unplanned aliases and sources. S/A single source allowed.
  2. **Wave 2 · Cross-check**: trace original publisher, assign `independence_group`, grade status; snowball new terms and re-query. B/C requires ≥2 cross-group independent sources for the body, otherwise leads.
  3. **Wave 3 · General-media sweep**: CN + EN broad queries, all dimensions, loose time fallback; **fill only gaps**, send new hits back to wave 2, and re-query new names in wave 1.
- **Wide search reaches beyond registered sources**: in no wave is "scan the DB's source list" completion. A confirmation-only scan over known entities/sources systematically misses interviews, awards, review scores, commercial data, and native overseas coverage. Registered sources supplement; they do not replace discovery.
- **Three dimension paths live inside wave 3**: ① CN + EN dual path (search each entity in both languages, cross-check important events); ② mode-dimension path — studio: hiring/funding/investment/layoffs/projects/publishing/personnel; game: notices/Steam/Demo/release date/updates/reviews/sales/events; industry: industry moves (org/personnel, M&A/financing, financials, strategy) **parallel to** new-game discovery, then expand from discovered games into financing/publishing/events/market data; ③ source-type path — official notices, authoritative media, **key-person interviews**, native overseas media (GamesIndustry.biz, Game Developer), review scores/awards, commercial data platforms, community discussion. Official sources and key individuals' accounts still belong in wave 1, not to chance in wave 3.
- **Themes are lenses, not queries (hard rule)**: abstract labels ("Chinese indie games going global", "rise of Chinese AAA") have poor precision and high noise. Use the theme to filter scope; query concrete, hittable objects and actions (new game titles, studio names, publisher names, "新作公布/上线 Steam/发售/拿奖/融资"). And never search only one name form per object — expand via `source-discovery.md` (CN/EN/original/short/producer/studio/publisher + action-word families).
- **Every wide search cross-cuts for new games (hard rule, confirmed 2026-12-17)**: the surface covers **everything related to Chinese games** (new and live products, studios/companies, platforms/storefronts, publishing/investment, financials/market, licences/policy, events/awards, personnel/org, key people/social, community/controversies), not just one tracker. **At the end of every search path run new-game probes** ("新公布的国产游戏", "new Chinese game announced", "国产新作 首曝", "新游 上线 Steam", "游戏 版号 过审"), log absent Chinese games as candidates, and ask once. *Fuya Soul* on 2026-12-17 surfaced in a *Phantom Blade Zero* / Tencent IEG search.
- **No size limit on Chinese new-game discovery (hard rule, registration only, all modes)**: indie, mid-size, and AAA titles share one priority; never downgrade by budget or skip because "not indie". An indie-themed tracker still registers AAA debuts and vice versa. The test is "is this a newly surfaced Chinese game?" **This governs registration order, not report length.**
- **Two-tier time window** for date-sensitive items: precise tier (1–2 days + exact date for daily; 7 days for weekly), fallback tier (3–7 days) for delayed indexing, timezone offsets, and weekend backfills. Attribute by `event_date`; out-of-window goes to backfill, never today's headlines. Do not keep only one tier. If the client has no time-filter parameter, express both tiers with exact-date and relative-date keywords.
- Read original pages to verify figures and wording; keep original URLs as traceability evidence; when no new items are found, write "wide search executed, no new findings" and never pad with old DB events.

## Query construction by mode

**Studio tracking**: company name + aliases, + hiring / funding / investment / layoffs / projects / publishing deals; both CN and EN ("游戏科学" and "Game Science"). **Cross-cutting close**: run new-game probes over the results.

**Game tracking**: game name + aliases, + official notice / Steam / Demo / release date / updates / reviews / sales. **Cross-cutting close**: run new-game probes; other new titles appear here too (*Fuya Soul*, 2026-12-17).

**Industry tracking**: two parallel main lines — **new-game/new-studio discovery** and **industry moves**; missing either is a systematic miss. Theme labels are filters only, not queries.

1. **Line 1: new-game discovery (no size limit)**: CN — `国产新游戏 公布 2026`, `国产新作 首曝 实机`, `国产 3A 新作 公布`, `国产独立游戏 新作 发售`, `国产游戏 版号 过审`, `新游 上线 Steam`; EN — `new Chinese game announced 2026`, `Chinese AAA game reveal`, `Chinese indie game released`, `upcoming Chinese game Steam`. Carry action, platform, time, and language to surface concrete titles and developers.
2. **Line 2: industry moves (hard rule, separate path)**: major-firm org/personnel, M&A/financing, financials and market data, strategic shifts are load-bearing industry content, **not an optional supplement**. Query company name (CN + EN) + concrete action words:
   - Org/personnel: `腾讯 IEG 组织架构调整`, `腾讯互娱 发行线 人事任免`, `网易 游戏 事业部 调整`, `Tencent IEG restructuring`, `NetEase games studio reorganization`
   - Financing/M&A: `腾讯 投资 游戏 工作室`, `腾讯 收购 游戏公司 股权`, `Tencent game investment acquisition`
   - Financials/market: `腾讯 财报 游戏收入`, `网易 季度财报 游戏`, `中国游戏市场 收入 报告`, `Tencent game revenue quarterly`
   - Strategy: `腾讯游戏 战略 发布`, `网易游戏 海外发行`, `游戏公司 AI 研发投入`
   - Rotate through Tencent, NetEase, miHoYo, ByteDance, Kuro, Perfect World, 37Games and other key firms.
3. **New studio/team discovery**: `新成立的中国游戏工作室`, `new Chinese game studio founded`.
4. **Expand from concrete objects**: once you have a title/studio name, search its financing, publishing deals, events/awards, and market performance.
5. **Theme as filter only**: labels like "going global" decide scope inclusion, never query strings.

**Industry moves cannot be found by game names + lifecycle words (hard rule)**: org changes and personnel moves rarely appear in game-specific coverage; they surface in business/tech media and corporate filings. 2026-12-15 Tencent IEG publishing-line reshuffle (V3→A3, V7 removed, K3 focused on DNF, Yang Ming and Feng Sheng reassigned) matched no new-game query.

## Coverage breadth: report as much as the window holds

New-game discovery is the registration entry priority, not the report's main content. A daily/weekly/ad-hoc report covers **all** in-window changes for the tracked object:

- Walk every category: reveal, development progress, marketing materials, tests/Demo, launch/store release, version updates, reviews/reception, sales/market data, partnerships/collabs, live ops, financing/M&A, policy/licences, events/awards, personnel, community/UGC, controversies/risks. Include what exists, skip what does not.
- **Do not thin out because "no new game launched"**: reveals are not daily, so making them the report's body makes coverage intermittent. Other dimensions carry a daily report.
- **Breadth without padding**: if the window is genuinely quiet, say "quiet window for this object"; no unrelated industry news, no fabricated volume.
- **Separate object scope from industry context**: changes to tracked objects form the main body; changes at peer projects go into an "industry context / comparison" section, never blended into the main body.

## Separation of fact and analysis (all outputs)

- **Fact**: occurred, source-backed. State subject, action, time, source.
- **Analysis**: inference from facts. Use wording like "suggests", "may indicate", "worth watching", and give the basis.
- **Speculation / lead**: unverified. Mark `unverified`, place in the "unverified leads" area, never in the body fact section.

Let sources and hard numbers speak; attach a source to every number and a basis to every judgment.

## Analysis checklists

- **Studio**: recent changes, new projects, core-team shifts, financing/investment, expansion/contraction, publisher/investor relationships, future watch items.
- **Game**: lifecycle stage, recent development activity, publishing-plan changes, Steam page and reception shifts, major media coverage, new partnerships, comparison with peer titles. Give sales/wishlist/revenue figures only with reliable sources, distinguishing actuals from estimates (SteamDB, storefront, and third-party estimators have different natures).
- **Industry**: eight steps — define theme → set initial observation objects → collect news/reports → proactively discover new entities → identify industry events → compare with history → analyze connections → summarize trends and risks. Output: overall moves, major participants, new entrants, financing, market changes, key policies, noteworthy trends, hypotheses to verify. Never declare a trend from a few articles; require multiple independent events and state evidence strength.

## Deep research

For special investigations (a studio's business history, a game's overseas performance, a firm's investment strategy, a segment's publishing ecosystem), widen the time and source range and explicitly state methodology, data limitations, and conclusion confidence.

## Technical boundaries (state honestly)

- The skill does not sense time passing; it works only when triggered. Continuous operation depends on Layer 3 scheduling.
- Without a configured scheduler, trigger is manual only; never claim background monitoring.
- SQLite is the single source of truth; reports are rendered snapshots.
- Supported cadences: `daily`, `weekly`, `monthly`, `major-event`, `manual`. Whether anything runs automatically depends on a genuinely configured external scheduler.
- When data is unavailable, report the gap rather than inventing it.
