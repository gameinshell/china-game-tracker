# Changelog

All notable changes to this project are recorded here.

## [Unreleased]

### Added

- `README.zh-CN.md`: full Simplified Chinese README.
- Language switcher at the top of `README.md` and `README.zh-CN.md`.
- `scripts/install.py`: `README.zh-CN.md` is now copied to target clients together with the English README.
- `references/official-channels.md`: per-tracker ledger of official channel URLs (Weibo mirror `https://www.sina.cn/media/<uid>` works without login) so Wave 1 opens account timelines instead of searching for them.

### Changed

- `workflows/collect-information.md`, `references/source-discovery.md`, `references/hard-rules.md`, `workflows/generate-report.md`: hard rule to fetch official-account timelines directly in every update and log in-window official posts even without media coverage; date-locked keyword queries are no longer an acceptable substitute.

## [0.1.0] — 2026-12-31

### Added

- Portable Agent Skill entry point (`SKILL.md`) with English/Chinese command routing and bilingual output policy.
- `scripts/db.py`: single SQLite data layer (trackers, entities, sources, events, relationships, revisions) with report-data retrieval, event-date auditing, deduplication watermarks, and export.
- `scripts/steam_scan.py`: Steam storefront candidate scanner that writes candidate/snapshot JSON only and never modifies the database.
- `scripts/scheduler.py`: due-date helper and external scheduling plan output (cron / RRULE templates).
- `scripts/install.py`: sync the skill directory into WorkBuddy, Claude Code, and Codex CLI skill folders by file copy.
- `scripts/check_skill.py`: self-check for frontmatter, triggers, relative paths, JSON schemes, Python syntax, platform-binding leftovers, and a database smoke test.
- Three-wave collection methodology, source grading and traceback rules, proper-noun ledger, and English terminology style guide in `references/`.
- Eleven workflows, six report templates, three end-to-end examples, and four JSON schemas.
- Shared data directory override via `CHINA_GAME_TRACKER_DATA_DIR` across all scripts.
- Bilingual 中英对照 reports in both English-primary and Chinese-primary modes.
