# Source Reliability — Verification Rules

## Source grades

| Grade | Sources | Usage |
|---|---|---|
| `S` | Official announcements, regulators, formal corporate disclosures | Single source can confirm the corresponding fact |
| `A` | **Specialist game verticals** (first-hand editorial), original interviews, overseas specialist game media | Single source allowed, high credibility |
| `B` | **General portal game channels, tech/business media, reposts**, reliable industry figures, third-party data | **Cross-check required**: ≥2 cross-group independent sources for body facts; single source = lead only |
| `C` | Social-media rumours, forums, anonymous tips, **aggregators and wikis** | **Cross-check required**: ≥2 cross-group independent sources for body facts; single source = lead only |

**Media prior (user-confirmed): specialist game verticals > general portal game channels > tech/business media > aggregators and wikis.** This is a default prior, not an absolute verdict — judge **who wrote it**, not **where it was hosted**.

**Non-A cross-check hard rule (confirmed 2026-12-13):**
- S/A single source may serve directly as a factual basis.
- **B/C requires ≥2 sources from distinct `independence_group`s to enter the body as fact.**
- B/C single source, or multiple sources sharing one `independence_group`, is always `unverified` and stays in the "unverified leads" area.
- Cross-checking does not upgrade the grade: three C sources agreeing reach at most `corroborated`, never `confirmed`; still label the grade and "community multi-source corroboration".
- Specific B/C claims (organizer, date, amount, equity percentage, classification) must be checked individually; never copy details from a single second-hand source.

Grade ≠ absolute truth. An official announcement proves "the company said this", not that forecasts in it (sales targets, launch expectations) came true.

## S-grade list (may confirm facts directly)

**Core test: the publisher is the subject of the information AND this is the original publication channel.** Both conditions required.

| Category | Examples |
|---|---|
| Corporate official | Game website, publisher/developer product page, newsroom, official blog, corporate announcement |
| Regulator/approval | NPPA publication-licence notices, culture/cyberspace approvals, corporate registry, **trademark registrations** (hard evidence for official English names, e.g. "烛龙 LUCKY DAY") |
| Capital-market disclosure | Listed-company financial reports, HKEX/SZSE filings, prospectuses |
| Official storefront | Steam / PS Store / Xbox / Epic / Nintendo eShop — **merchant self-reported fields only** (release date, price, languages, specs, rating) |
| Official social | Original posts on verified accounts: X, Bilibili, Weibo, YouTube |
| Official events | Official rules pages, official streams, official award lists (e.g. TGA site) |

### Not S-grade (common misclassifications)

| Content | Correct grade | Reason |
|---|---|---|
| Media reviews, previews (IGN, Gamersky, Youxia) | `A` | Third-party evaluation; IGN publishes an IGN review |
| Score aggregators (Metacritic, OpenCritic) | `B` / `data_platform` | Aggregate third-party scores |
| Third-party data (SteamDB, GameStats, IndieSpade, SteamSpy) | `B` / `data_platform` | Estimated models, not official figures |
| Reposts, mirrors, aggregation pages | `B` | Not the original channel; trace back |
| Store user reviews, wishlist estimates | `C` | User-generated or third-party estimates |
| Media paraphrase of "officials said" | `A` | Second-hand; find the original notice |

### Three questions before assigning S

1. **Is the publisher the information subject itself?** If no, max `A` (IGN reviews, Gamersky reviews).
2. **Is this the original publication channel?** Reposts/aggregators/mirrors → no, downgrade to `B` and trace back.
3. **Is this a fact or a forecast?** An official notice proves "they said it", not "the forecast will happen".

### Official social special case

Original posts by verified accounts count as S. If accessible only via an aggregator/mirror, **credibility is unchanged but link traceability drops**: note "accessed via X aggregator, original post not directly verified" and trace back when possible.

## Outlet classification and media weight (confirmed 2026-12-14)

**Game verticals > general portal game channels > tech/business media > aggregators and wikis** is a prior; final judgment follows **who wrote the piece**.

### A-grade: specialist game verticals (default first-hand editorial)

China: Youyan Society (游研社), Youxiputao (游戏葡萄), GameLook, Youxituoluo (游戏陀螺), Jinghe (竞核), ChuYou (触乐), Gcores (机核), indienova, VGtime, 17173, Gamersky editorial (游民星空采编稿), GameRes, Youxi Chaguan (游戏茶馆).
Overseas: GamesIndustry.biz, Game Developer, Gematsu, Eurogamer, IGN, PC Gamer, VGC, 4Gamer, Famitsu, Automaton, PocketGamer.biz.

Rationale: dedicated game editorial staff, sustained domain coverage, accurate proper nouns and context, low repost rate.

### B-grade: general portals / tech and business media

Tencent News, Sina (including Sina Finance), NetEase (including NetEase号), Sohu, ZOL, IT Home, Kuai Ke Ji, Cailianshe games desk, Jiemian, NBD, 3DM, Youxia, TMTPost, 36Kr.

Rationale: many **reposts, rewrites, sensational headlines**, high error rate on proper nouns and figures. Real cases: ZOL turned "addressed at a celebration dinner" into "first spoke about" in the headline; 3DM English treated the IP name The Outcast as a game title; portals relayed community posts without attribution.

**Upgrade to A (meet one, state the basis)**: ① original interview/exclusive (not a repost); ② full quotation of an official notice, financial report, or regulatory document; ③ bylined reporter with a sustained track record in this domain.

### C-grade: aggregators and wikis

Baidu Baike, Moegirl, generic wikis, news aggregators, search snippets, AI-generated summary sites. **Leads only, never factual evidence** — their English names, dates, and platform info are especially unreliable (Baidu Baike English wrote *Silver City* for official *Silver Palace*).

### Repost rules (critical)

**Repost grade = original grade minus one.** Reposts change headlines, drop qualifiers, swap images, and add ledes — a high-error step.

| Situation | Grade |
|---|---|
| Tencent News reposting Youxiputao (original A) | `B` |
| Tencent News reposting an official press release (original S) | `B` (host processed it) |
| Verbatim full repost, labelled "full repost", headline unchanged | May keep original grade, note "full repost of X" |
| Portal rewriting vertical-media content | `C` (original wording no longer traceable) |
| Portal original interview | `A` |
| Tencent News rain / Penguin号 / NetEase号 UGC hosts | **Ungraded until traced**; grade by original, group aggregations together; downgrade to C only if untraceable |

**Self-media is not automatically untrustworthy — the traceback action is what matters (hard rule, 2026-12-15)**. Tencent News rain (`news.qq.com/rain/a/...`), Penguin号, NetEase号 are distribution channels signed "XX field creator"; the host is not the newsroom. **Do not dismiss because of the "self-media" label, and do not assume authority from a portal domain** — trace to the source.

**Standard traceback steps (mandatory for every UGC/repost piece)**:
1. Search distinctive sentences from the body (proper nouns, figures, quotes, unusual details) to locate the **first reveal** and the **most original source** (party's account, official notice, first-hand editorial).
2. Found the original → grade by the original (S/A/B by its nature), cite "per <original> (via <aggregator>)", place the aggregation in the original's `independence_group`, do not double-count.
3. **Only if no original can be located → downgrade to C, lead area only**, and state "first reveal / original source not located".
4. Write the traceback result in the source `description` and event `analysis` so the judgment is auditable.

Real case: event_034's Tencent News rain UGC piece (source_060) was word-for-word identical to Gamersky's original (source_107); after tracing it was grouped as a Gamersky repost, not an independent source, but still usable as corroboration.

**Always cite the original**: "per Youxiputao (via Tencent News)", never "per Tencent News".

**Run an original-source search before downgrading (fixed step)**: on encountering a portal/repost, search `"<headline keywords>" 原创`, `"<event>" 游戏葡萄/触乐/游民/机核`, `<official account> 公告`. If found, use the original as the primary source at its grade and keep the repost as corroboration; downgrade only when genuinely untraceable. Real case: ZOL's "Liang Qiwei interview" was actually a *Global People* interview (source_014, A-grade); adding the original moved the event from `unverified` back to `confirmed`. **Downgrading is not the end; finding the original is.**

**Counter-example — cross-checkable event wrongly stuck at unverified (2026-12-15, event_034)**: Didi × VITURE × *Phantom Blade Zero* easter-egg car was logged with one B-grade Tencent News repost and left `unverified`. After the user questioned it, a second search found 6 cross-group independent sources (36Kr hands-on, Jiemian reporter with own photos, NBD byline, Global Times reporter, Gamersky original); status rose to `corroborated`. **Lesson: `unverified` on B/C is a to-do, not a verdict — run original-source and independent-media searches first.** The same case also surfaced a date conflict (12-08 launch in first-hand sources vs 12-18~31 tour in Gamersky/Tencent); both were recorded side by side without adjudication.

### Judgment order (run for every source)

1. Find the original: where was this first published?
2. Original is a game vertical → `A`; portal repost → `B`; portal rewrite → `C`.
3. No original, only an aggregator → `C`, lead only.
4. Multiple versions of one event → **prefer the vertical-media version**; portal versions corroborate or supplement.

### Social media and communities

X, Reddit, Steam Community, Bilibili, Zhihu, LinkedIn: primarily lead discovery, not automatic factual evidence. Grade by account, not platform — official verified (S), core individual's own account (A, personal ≠ company), employee (B), fan repost (C), lookalike (exclude). Cite account + platform; multiple posts by one account = one source. See `social-accounts.md`.

## Six priority principles

1. Prefer the original source.
2. Prefer official and first-hand material.
3. Find an independent second source for important events.
4. Cross-check Chinese and English sources.
5. Label unconfirmed information explicitly.
6. Never count many sites reposting one article as multiple independent sources.

## Independent-source determination (critical)

Multi-source verification must cross `independence_group`. Multiple reposts of one original report share a group and count as one source.

- Log with `source add --json '{"independence_group":"grp_xxx", ...}'`.
- **Group by original publisher, not by hosting platform (hard rule, 2026-12-15)**: `xxx` should identify the original author (outlet / party / official account), **never the repost host** (`grp_tencent`, `grp_ithome` named after platforms are wrong — they collapse different originals into one group). Reposts join the original's group; a roundup and the original piece it cites have different original publishers and **must be separated**.
- Original + reposts → same group; two outlets' own interviews → different groups.
- Check with `python db.py source check-independence --ids source_001,source_002`.

**Regrouping case (2026-12-15 full-DB reorder)**: source_006 "Youxiputao reposting Zhang Yu's submission" was `grp_tencent` (platform) → corrected to `grp_youxiputao_zhangyu`; source_007 "Liang Qiwei open letter via NetEase" was `grp_ithome` → merged with source_002 into `grp_sgame_official`; source_096 "Sohu roundup" was `grp_gamespark_yuangongjian` → separated into `grp_sohu`. **Method: read the body to find who wrote/published it — submitting author, interviewee, original outlet — not which domain hosts it.** Update `source_name` to include the original publisher.

**Aggregator identification checklist (2026-12-15 full-DB scan of 106 sources found 11 misgroupings, ~10%)**: for URLs `news.qq.com/rain/a/...`, `new.qq.com/rain/a/...`, `so.html5.qq.com/...` (QQ search aggregation), **never use `grp_tencent` / `grp_qq_xxx`**. Read the byline in the page to assign the original: Zhejiang News official account, ChuYou official, Gcores (author Ding Dan), 17173 official, Southern Metropolis Daily (reporter Shi Li), Youyan Society official, Youcha/Youxiputao, indienova, self-media creator acting as original, etc. **Vendor press releases** (boilerplate "About XX Company", all official voice) go to `grp_press_release_<issuer>` and are not independent editorial sources. When the outlet itself is the platform (NetEase, Gamersky, 17173, Sina, Sohu, IT Home, Bilibili, Gcores, ChuYou, Youyan Society, indienova), using the platform name as the group is correct.

**Distinguish two "same outlet, multiple pieces" cases**: independent editorial on **different events** → different groups (can cross-check); original and repost of **one report** → same group. Do not merge or split mechanically by outlet name; look at whether it is the same editorial unit. Multiple groups for one outlet during a full-DB scan are usually false positives — verify before touching.

Only cross-group independent sources can raise `unverified` → `corroborated`.

**Scope by grade**: for B/C, cross-group is a **required condition**, not a bonus; failing it stops at `unverified` in leads. Same-group reposts always count as 1. Run `python db.py source check-independence --ids <ids>` and confirm `independent_sources >= 2` before writing B/C into the body.

## Required source fields per event

`source_url`, `source_name`, `source_type`, `publication_date`, `event_date`, `retrieved_at`, `source_level`, `verification_status`.

Events link to sources through `events.sources` (array of `source_id`); sources link back via `sources.supports_events`. Both are managed by `db.py` — never write a link only in a report without logging the source.

## Data availability limits (never exceed)

- Some sites may be inaccessible.
- Social platforms may restrict automated access.
- Some commercial databases require paid subscriptions.
- Exact Steam wishlist counts are usually unavailable.
- Sales figures may be third-party estimates.
- Job-board data may be stale or duplicated.
- Public information cannot guarantee coverage of every industry event.

Report gaps honestly when data is unavailable; never generate fictional data to fill blanks.
