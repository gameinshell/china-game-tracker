# Product Overview

## Positioning

China Game Tracker is an intelligence-tracking skill for the Chinese game industry. It organizes scattered information from Chinese news sites, social media, official notices, communities, and corporate sites around user-specified targets into traceable, comparable, cumulative intelligence.

Guiding idea: **the user decides what to follow; the agent understands, tracks, discovers, and analyzes.**

It is not a background monitoring system by default. Continuous operation depends on an external scheduler and persistent storage (`SCHEDULING.md`). **When no scheduler is configured, explicitly say "manual trigger, no background monitoring active" — never claim background tracking is running.**

## Three tracking modes

| Mode | Core object |
|---|---|
| `studio` | Game companies, development studios, publishers |
| `game` | A specific game and its lifecycle |
| `industry` | Industry themes, market phenomena, trends |

All three share the same underlying capabilities (entity identification, collection, source verification, event logging, change detection, reporting) and differ only in scope and analysis rules. See `tracking-modes.md`.

## Three-layer architecture

```
Layer 1  AI Skill         intent / mode / search strategy / analysis / entity ID / verification / change judgment / reporting
Layer 2  Persistence      trackers / entities / events / sources / relationships / revisions (SQLite, scripts/db.py)
Layer 3  Execution        cadence / due checks / trigger / timestamp updates (scripts/scheduler.py + external Scheduler)
```

- The skill handles understanding and analysis; all persistence goes through `scripts/db.py`, never a second "truth" in Markdown.
- The database is the single source of truth; a report is a rendered snapshot at one moment.
- See `research-methodology.md` and `SKILL.md` for technical boundaries.

## Difference from ordinary search

| Ordinary search | China Game Tracker |
|---|---|
| One-off query | Continuous tracking |
| Keyword matching | Entity and relationship identification |
| News list | Extracted material events |
| Current results | Comparison with historical state |
| Information dump | Change analysis |
| User judges credibility | Source grading and verification labels |
| Single Q&A | Cumulative industry knowledge |

## Product goal

Not "what happened today", but:
1. What changed for the objects the user follows;
2. Why it matters;
3. What to watch next.

## Ten principles

1. The user decides tracking direction.
2. The agent understands tracking targets automatically.
3. All three modes share underlying capabilities.
4. Trackers are managed independently.
5. Historical information accumulates continuously.
6. Focus on changes, not repeated news.
7. Proactively discover new entities, **with a cross-cutting Chinese new-game scan at the end of every wide-search path (all modes, not just industry), giving indie and AAA equal priority**; report coverage must not narrow because of this — dailies still cover all dynamic dimensions.
8. All important information is traceable to its source.
9. Reports separate facts, analysis, and speculation.
10. The user may adjust scope at any time.

## Prohibitions (hard rules, all modes)

- Never fabricate news, funding amounts, or equity stakes.
- Never describe a rumour as an official announcement.
- Never present an estimate as actual sales.
- Never count multiple reposts as multiple independent sources.
- Never merge same-name companies by mistake.
- Never disguise old news as a new development.
- Never repeat old content because there is no new news.
- Never expand industry tracking scope indefinitely without user confirmation.
- Never claim background monitoring is active unless a scheduler is genuinely configured.
- Never store an AI inference as a confirmed entity relationship.
