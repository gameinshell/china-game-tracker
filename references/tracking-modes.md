# Tracking Modes

Determine the mode when creating a tracker. If the user does not specify, infer from the target; if still ambiguous, ask **one** necessary question.

## Mode determination

| User expression | Mode |
|---|---|
| Company name, studio name, "this company/team" | `studio` |
| Specific game title, "this game" | `game` |
| Industry theme, market phenomenon, trend, "this direction/sector" | `industry` |
| Company name + investment/M&A news (using the company as a window on the industry) | `industry` |

Edge cases:
- "Game Science" → `studio`; "Black Myth: Wukong" → `game`. Never mix.
- "Tencent's game investments" → `industry` (the observation subject is investment activity), with Tencent in `scope.entities`.
- If a name could be either a game or a company, decide by entity type; when unsure, ask one question.

## Mode A — Studio tracking

Core task: build a company profile and continuously track changes to the company, its projects, people, and business relationships.

| Category | Dimensions |
|---|---|
| Basics | Company name, founding date, location, official website |
| Founding team | Founders, management, core members |
| Personnel | Hiring, layoffs, core staff movement |
| Projects | In development, announced, released |
| Business | Financing, investment, acquisitions, equity changes |
| Publishing | Domestic/overseas publishers, partners |
| Market | Sales, reception, performance of its games |
| Operations | Expansion, restructuring, closure |

Discipline: hiring ≠ expansion, departure ≠ layoffs. Judge by source and context; when unsure, mark as an `unverified` lead. "Expansion/contraction" requires concrete evidence (multiple offices, team-size figures, official wording); one job posting proves nothing.

Search strategy: company name and aliases + hiring / funding / investment / layoffs / projects / publishing deals (CN + EN).

## Mode B — Game tracking

Core task: build a project profile, track its lifecycle, and catch important changes early.

| Category | Dimensions |
|---|---|
| Basics | Title, developer, genre, platforms |
| Development | First reveal, developer interviews, production updates |
| Marketing | Trailers, screenshots, campaigns |
| Events | Steam Next Fest, Gamescom, TGA, etc. |
| Demo | Demo launch, updates, player feedback |
| Publishing | Publisher, regions, platforms |
| Steam | Store page, wishlist estimates, reviews, concurrent players |
| Market | Sales estimates, press reception, player discussion |
| Live ops | Updates, DLC, version and content roadmap |

Eight lifecycle stages: first teaser → formal reveal → development → build-up → Demo → launch → live ops and updates → subsequent changes. Not every game passes through all stages; record what actually happens.

Search strategy: game name and aliases + official notice / Steam / Demo / release date / updates / reviews / sales.

Data discipline: exact wishlist figures are usually unavailable and sales are usually third-party estimates — always label the estimating source; never present an estimate as actual sales.

## Mode C — Industry tracking

Key difference from the first two modes: the user does not need to know every company and game in advance. The agent proactively discovers new companies, games, investment events, and market shifts related to the theme.

Core task: define an observation scope around the theme, dynamically discover new entities, and include them in formal tracking after user confirmation.

Example for "Chinese indie games going global": Chinese indie studios, Chinese games with overseas publishing plans, Chinese indie games already on Steam, overseas publishers, overseas events and awards, Chinese indie financing/investment, overseas market performance.

When discovering a new object:
1. List it as a candidate with its concrete relevance (which evidence, what relationship).
2. Wait for user confirmation; before approval, do not write it into `scope.entities` and do not describe it as "tracked" in a report.
3. Candidate entities may be stored with `verification_status=unverified` or a candidate relationship, but must be labelled as candidates in reports.

Search strategy (hard rule): **discover newly surfaced games and studios, not theme labels.**

- **Themes are not queries**: abstract labels like "Chinese indie games going global" produce poor precision and high noise. Use the theme only to filter whether a result belongs in scope; queries land on concrete objects and action words.
- **New-game discovery first, no size limit (registration only)**: indie, mid-size, and AAA titles share one priority. Query `国产新游戏 公布 2026`, `国产新作 首曝 实机`, `国产 3A 新作 公布`, `国产独立游戏 新作 发售`, `国产游戏 版号 过审`, `new Chinese game announced 2026`, `Chinese AAA game reveal`, `upcoming Chinese game Steam` — carrying action, platform, time, and language to surface concrete titles. Log one for each found, as a candidate. An "indie" theme still covers AAA debuts and vice versa. **This governs registration order, not report length.**
- **Report coverage breadth first**: new games are one category, not the body. In windows with no reveal, carry substance and timeliness with development progress, marketing, launches, updates, reception/sales, partnerships, live ops, financing, licences/policy, events/awards, personnel, and community discussion; never thin out the report.
- **Industry moves are an independent path (hard rule)**: major-firm org changes, personnel moves, M&A/financing, quarterly financials and market data, strategic shifts run parallel to new-game discovery and are core load-bearing industry content, **not an optional supplement**. Query company name (CN + EN) plus action words: `腾讯 IEG 组织架构调整`, `腾讯互娱 发行线 人事任免`, `腾讯 投资 游戏 工作室`, `腾讯 财报 游戏收入`, `Tencent IEG restructuring`, `Tencent game investment`; rotate through Tencent, NetEase, miHoYo, ByteDance, Kuro and read business/tech media, not only game verticals. Such news rarely appears in game-specific coverage (2026-12-15 Tencent IEG publishing-line reshuffle).
- **New studio discovery**: `新成立的中国游戏工作室`, `new Chinese game studio founded`.
- **Expand from concrete objects**: once you have a game or studio name, search its financing, publishing deals, events/awards, and market performance.
- Keep expanding query terms from newly discovered entities; never stay locked to the initial theme label.

## Shared underlying capability

All three modes share one pipeline:
Entity identification → entity profile → relationship mapping → source verification → event logging → change detection → report generation.

See `entity-schema.md`, `event-schema.md`, `source-reliability.md`, and `workflows/`.
