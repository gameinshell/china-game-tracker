---
name: china-game-tracker
description: Track Chinese game studios, games, and industry developments with a verifiable, cumulative SQLite intelligence database. Use when the user says "track X", "create/update a tracker", "update", "daily briefing", "weekly roundup", "what changed", "deep dive", "check new Chinese games", or in Chinese "追踪/更新/日报/周报/深度研究". Supports English and Chinese commands.
---

# China Game Tracker

A long-term, verifiable intelligence system for the Chinese game industry. The user decides what to follow; the agent discovers, verifies, deduplicates, and reports changes. State lives in a single SQLite database, not in conversation memory.

Independent of `china-game-daily` (whole-industry daily news digest). Never call or merge the two.

## Quick start

- Claude Code: `/china-game-tracker` or let the description trigger automatically.
- Codex CLI: `$china-game-tracker` or `/skills`.
- WorkBuddy: triggered by description.
- Both English and Chinese commands work: `update`, `track Phantom Blade Zero`, `weekly roundup`, `更新`, `帮我追踪游戏科学`.

Run all commands from the skill root directory:

```bash
python scripts/db.py stats
python scripts/db.py tracker list
python scripts/steam_scan.py
python scripts/db.py report-data --id tracker_001 --window 24h
```

## Language policy (hard rule)

**Bilingual Chinese/English presentation is the default in every mode, including English-primary.** The command language decides which block comes first, and the language of new database records. English-primary output without Chinese blocks is non-compliant unless the user explicitly asks for `English only` / `纯英文`.

| User command | Report body | Execution summary | New DB records |
|---|---|---|---|
| English (`update`, `weekly roundup`, ...) | Bilingual, English-primary: every English block followed by a `ZH:` Chinese block | English + `ZH:` per line | English `title` / `description` |
| Chinese (`更新`, `出周报`, ...) | Bilingual, Chinese-primary: every Chinese block followed by an `EN:` English block | Chinese + `EN:` per line | Chinese `title` / `description` |
| Explicit override (`English only`, `纯英文`, `中文 only`, `bilingual`, `中英对照`) | Follow the override; a "bilingual" override keeps the command's primary language first | Follow the override | Follow the command language |

- Default = 中英对照, always. Writing only English for an English command violates this rule; every content block (items, descriptions, summaries, execution summary) needs its counterpart block.
- Headings and field labels use parallel labels matching the primary language: `Top Stories / 要闻` (English-primary) or `要闻 / Top Stories` (Chinese-primary).
- Search queries are **always Chinese + English** regardless of output language; most primary Chinese industry sources publish in Chinese.
- Proper nouns must match `references/proper-nouns.md`. Never translate a Chinese title literally into English. If no official English name exists after running the verification steps in `english-style.md`, use pinyin in italics plus `no official English title`.
- Source publication names and direct quotations may stay in their original language inside citations. When an official English publication name exists, use it.
- Existing database records are not rewritten for language. When rendering an older Chinese record in an English report, render the facts in accurate English using the proper-noun ledger; do not machine-translate names.

## Intent routing

| Intent | Example commands | Workflow |
|---|---|---|
| Create a tracker | `track <game/company>`, `create a tracker for X`, `追踪 X` | `workflows/create-tracker.md` |
| Manage trackers | `list trackers`, `pause X`, `resume X`, `expand scope`, `查看/暂停/恢复` | `workflows/manage-tracker.md` |
| Studio / game / industry run | `check on X`, `run the X tracker`, `执行工作室/游戏/产业追踪` | `workflows/track-studio.md`, `track-game.md`, `track-industry.md` |
| Update / daily / weekly report | `update`, `daily briefing`, `weekly roundup`, `更新`, `出日报/周报` | `workflows/generate-report.md` |
| Deep research | `deep dive on X`, `research X's history`, `深度研究 X` | `workflows/deep-research.md` |
| Entity & new-game discovery | `check for new Chinese games`, `Steam scan`, `发现新游` | `workflows/discover-entities.md` |
| Information collection | Called by the workflows above | `workflows/collect-information.md` |
| Source verification | Called by the workflows above | `workflows/verify-events.md` |
| Change detection | Called by the workflows above | `workflows/detect-changes.md` |

See `references/command-vocabulary.md` for the complete EN/中文 phrase map. Load workflows on demand; do not read all of them at once.

## Mandatory reading order

1. **Before any collection, verification, or reporting run**, read `references/hard-rules.md`. It holds the non-negotiable rules (single SQLite source of truth, event-date attribution, watermark deduplication, three-wave search, source grading and traceback, Steam direct scan, candidate-game prompt).
2. **Before drafting any report**, read `references/output-preferences.md` and `references/report-templates.md`.
3. **Before writing English proper nouns**, check `references/proper-nouns.md`, then `references/english-style.md`.

## Tool capability boundary

No platform-specific tool names are hardwired. Use whatever the current AI client provides for: web search and page fetch, file reading, shell execution, and asking the user questions.

- Web retrieval must cover both Chinese and English sources and must read original pages, not snippets. If the client has no time-filter parameter, substitute exact-date keywords plus a 3–7 day fallback window.
- If the client lacks web access, say so explicitly in the execution summary and do not invent news.
- To ask about candidate games, put up to 4 choices at the end of the current reply. Use a structured question tool if available; otherwise list numbered choices in plain text. Never repeat a declined candidate.

## Data location and concurrency

`CHINA_GAME_TRACKER_DATA_DIR` overrides the default `<skill_dir>/data` directory for `db.py`, `scheduler.py`, and `steam_scan.py`. Point every installed client at the same directory so `reported_at` watermarks, `last_checked_at`, and the Steam snapshot stay shared.

SQLite allows one writer at a time. Run updates from one client at a time. Never claim background monitoring is running unless an external scheduler is actually configured (`SCHEDULING.md`).

## Resources

- **Core rules**: `hard-rules.md`, `output-preferences.md`, `command-vocabulary.md`, `english-style.md`, `proper-nouns.md`
- **Domain rules**: `product-overview.md`, `tracking-modes.md`, `entity-schema.md`, `event-schema.md`, `source-reliability.md`, `source-discovery.md`, `research-methodology.md`, `platform-parity.md`, `social-accounts.md`, `report-templates.md`
- **Workflows** (11): `create-tracker.md`, `manage-tracker.md`, `track-studio.md`, `track-game.md`, `track-industry.md`, `collect-information.md`, `verify-events.md`, `detect-changes.md`, `generate-report.md`, `deep-research.md`, `discover-entities.md`
- **Schemas** (4): `schemas/tracker.json`, `entity.json`, `event.json`, `source.json`
- **Templates** (6): `templates/tracker-summary.md`, `studio-report.md`, `game-report.md`, `industry-report.md`, `daily-briefing.md`, `weekly-report.md`
- **Examples** (3): `examples/studio-example.md`, `game-example.md`, `industry-example.md`
- **Scripts**: `db.py` (only data layer), `scheduler.py` (due-date helper), `steam_scan.py` (candidate scanner, never writes DB), `install.py` (multi-client install), `check_skill.py` (self-check)
- **Scheduling**: `SCHEDULING.md`
