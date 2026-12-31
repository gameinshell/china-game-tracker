# China Game Tracker

**English** | [简体中文](README.zh-CN.md)

A portable Agent Skill for tracking Chinese game studios, games, and industry developments with a verifiable, cumulative SQLite intelligence database. Works with **WorkBuddy, Claude Code, Codex CLI**, and other clients following the Agent Skills specification. English and Chinese commands are both supported.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Independent of `china-game-daily` (whole-industry daily news digest). Never call or merge the two.

## Structure

```
china-game-tracker/
├── SKILL.md                  Entry point: routing, language policy, reading order, capability boundary
├── SCHEDULING.md             External scheduling and cron/RRULE setup
├── README.md                 English README (this file)
├── README.zh-CN.md           Chinese README
├── LICENSE                   MIT License
├── CONTRIBUTING.md           How to report bugs and propose changes
├── SECURITY.md               How to report a security issue
├── CHANGELOG.md              Version history
├── references/     (16)      Hard rules, output contract, vocabulary, proper-noun ledger, official-channel ledger, domain rules
├── workflows/      (11)      Create / manage / discover / track / collect / verify / report / research
├── schemas/        (4)       JSON Schema: tracker / entity / event / source
├── templates/      (6)       Report templates
├── examples/       (3)       End-to-end examples (English)
├── scripts/        (5)       db.py, scheduler.py, steam_scan.py, install.py, check_skill.py
├── .github/                  CI self-check and issue templates
└── data/                     SQLite database and Steam snapshots (shared via env var; excluded from git)
    └── tracker.db            Single source of truth
```

## Install to multiple clients

One source directory is synced to each client's skills folder by file copy (some clients skip symlinks). Target `data/` folders are never modified.

```bash
python scripts/install.py --check                  # show targets and sync status
python scripts/install.py --target all             # install to WorkBuddy, Claude Code, Codex CLI
python scripts/install.py --target claude,codex    # install to selected clients only
python scripts/install.py --dry-run                # list files that would change
python scripts/install.py --data-dir ~/game-intel-data   # print env setup commands
```

Default target paths:

| Client | Path | Invocation |
|---|---|---|
| WorkBuddy | `~/.workbuddy/skills/china-game-tracker` | Automatic by `description` |
| Claude Code | `~/.claude/skills/china-game-tracker` | `/china-game-tracker` or automatic |
| Codex CLI | `~/.codex/skills/china-game-tracker` | `$china-game-tracker` or `/skills` |

Project-level installs also work: place the same directory under `.claude/skills/` or `.codex/skills/` (or `.agents/skills/`) in a repository.

## Share one database across clients

Set `CHINA_GAME_TRACKER_DATA_DIR` in every client's environment so `db.py`, `scheduler.py`, and `steam_scan.py` all use the same folder. Otherwise `reported_at` watermarks, `last_checked_at`, and the Steam snapshot will fork between clients.

```bash
# bash / zsh
export CHINA_GAME_TRACKER_DATA_DIR="$HOME/game-intel-data"
# Windows PowerShell
$env:CHINA_GAME_TRACKER_DATA_DIR = "$HOME\game-intel-data"
# Windows persistent (user level)
setx CHINA_GAME_TRACKER_DATA_DIR "%USERPROFILE%\game-intel-data"
```

SQLite allows one writer at a time. Run updates from one client at a time.

## Quick start

The skill is triggered by natural language. Examples:

- `track Game Science` → create a studio tracker
- `check on Phantom Blade Zero` → game tracker + change detection
- `list trackers` → tracker list
- `update` / `daily briefing` → three-wave broad search across all active trackers, verification and ingestion, then a deduplicated briefing
- `weekly roundup` → full natural-week report (`--include-reported`)
- `check for new Chinese games` → entity and Steam candidate discovery

English tracker names resolve to existing Chinese trackers through `references/command-vocabulary.md` and `db.py entity find --name`. Search queries are **always Chinese + English** regardless of output language, because most primary Chinese industry sources publish in Chinese.

## Language behavior

Bilingual 中英对照 is the default in every mode, including English-primary. The command language decides which block comes first and which language new DB records use.

| Command language | Report body | Execution summary | New DB records |
|---|---|---|---|
| English (`update`, `weekly roundup`, `track Phantom Blade Zero`) | English-primary: each English block followed by a `ZH:` Chinese block | English + `ZH:` per line | English `title` / `description` |
| Chinese (`更新`, `出周报`, `追踪影之刃零`) | Chinese-primary: each Chinese block followed by an `EN:` English block | Chinese + `EN:` per line | Chinese `title` / `description` |
| Explicit override (`English only`, `纯英文`, `中文 only`, `bilingual`, `中英对照`) | Follow the override (`English only` removes Chinese blocks) | Follow the override | Follow the command language |

English proper nouns must match `references/proper-nouns.md`. Never translate a Chinese title literally into English. The `ZH:` block carries a faithful Chinese rendering of the same facts and numbers, not commentary.

By default, reports are delivered in the conversation only and no file is written. When the user explicitly asks to export, produce two files: a paragraph-by-paragraph bilingual version (`<name>-<date>.md`, English-primary `ZH:` or Chinese-primary `EN:` per the command language) and an English-only roundup (`<name>-<date>-en.md`). Markdown body text must not contain bare `|` characters (write `Xbox Series X/S`, not `Xbox Series X|S`).

## Data layer quick reference

```
python scripts/db.py init                                   # initialize (idempotent)
python scripts/db.py tracker add --json '<json>'            # create tracker
python scripts/db.py tracker list                           # list trackers
python scripts/db.py entity find --name <name>              # entity dedup lookup
python scripts/db.py source add --json '<json>'             # add source (platform / region included)
python scripts/db.py source check-independence --ids <ids>  # source independence check
python scripts/db.py event add --json '<json>'              # add event (auto-dedup)
python scripts/db.py event update --id <id> --json '<partial>' --reason <reason>
python scripts/db.py event audit-dates                      # audit event_date attribution
python scripts/db.py event mark-reported --ids <ids>        # advance daily watermark
python scripts/db.py tracker link-entity --id <tracker> --entity <entity>
python scripts/db.py report-data --id <tracker_id> --window 24h
python scripts/db.py stats                                  # database statistics
python scripts/db.py export --out <path>                    # export backup
```

Full CLI documentation is in the docstring at the top of `scripts/db.py`. All data operations go through `db.py`; reports never write back to the database. `steam_scan.py` writes only candidate and snapshot JSON files, never the DB.

## Scheduling

Manual triggering is the default; nothing runs in the background. To schedule updates, see `SCHEDULING.md`:

```
python scripts/scheduler.py plan --frequency weekly
python scripts/scheduler.py due
python scripts/scheduler.py mark-checked --id <tracker>
```

Only an actual external automation or cron job makes runs recurring. Never claim background monitoring is active when none is configured.

## Self-check

```bash
python scripts/check_skill.py
```

Validates frontmatter, English trigger words, internal relative paths, schema JSON, Python compilation, absence of platform-bound tool names, and a `db.py stats` smoke test.

## Design principles

- The SQLite database is the single source of truth; reports are rendered snapshots.
- `event_date`, `published_at`, `discovered_at`, and `reported_at` are separate fields. Event-date attribution governs reporting windows; `reported_at` is the daily dedup watermark; weekly reports use `--include-reported`.
- Three-wave search: official and vertical-media first, cross-check second, broad media gap-fill third. S/A sources may stand alone; B/C sources require at least two independent `independence_group`s. Self-media claims must be traced back to the original disclosure.
- Revisions (`revisions`), dedup keys (`dedup_key`), and source groups (`independence_group`) are persisted rather than kept in conversation memory.
- Never fabricate news. If the client has no web access, state that explicitly in the execution summary.

## Data in this repository

The repository ships **rules, templates, workflows, and scripts only**. The `data/` directory is git-ignored except for a `.gitkeep` placeholder, so your `tracker.db`, Steam snapshots, and whitelists stay on your own machine. Back it up with `python scripts/db.py export --out <path>`.

## Contributing

Issues and pull requests are welcome. See `CONTRIBUTING.md` for the ground rules (single data layer, no platform-bound tool names, bilingual output contract, proper-noun verification) and the local checks. Run `python scripts/check_skill.py` before opening a PR; CI runs the same check on Python 3.10, 3.11, and 3.12.

Security issues: see `SECURITY.md` for private reporting.

## Disclaimer

- This project is an independent research and note-taking tool. It is **not investment advice**, and nothing in its output is a recommendation to buy, sell, or hold any security or asset.
- Facts, figures, dates, and links come from public sources cited at the time of writing. They may become outdated, may be revised later, or may be company-reported figures that are not independently audited. Verify against the original source before relying on any item.
- Game titles, company names, and trademarks mentioned in examples or output belong to their respective owners. References are for identification and commentary only; no affiliation or endorsement is implied.
- Output produced by an AI client running this skill can contain mistakes. Review the cited sources before publishing, republishing, or acting on it.
- The software is provided "as is", without warranty of any kind; see `LICENSE`.

## License

Released under the **MIT License**. See `LICENSE` for the full text.
