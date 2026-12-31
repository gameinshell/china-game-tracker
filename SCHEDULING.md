# Scheduling — Trigger Modes and External Schedulers

## Three-layer architecture

China Game Tracker has three layers: AI Skill (understanding and analysis), SQLite data layer (persistence), and execution/scheduling layer (deciding when to run). The scheduler only decides **when**; the Skill still performs all analysis.

## Recommended mode: manual trigger + 24-hour lookback (current configuration)

**Confirmed primary path: no background automation. The user triggers a run manually, and each run looks back 24 hours.**

Trigger phrases: `update`, `run the daily`, `what's new in the last 24 hours`, `更新`, `跑日报`. The agent executes:

1. For every active tracker, run a **wide search first** (hard rule, not optional): do not read the DB first, do not assume known sources or events. Follow the CN + EN, mode-dimension, and source-type paths in `references/research-methodology.md` and `workflows/collect-information.md`, with a 48-hour fallback to absorb timezone and indexing delays.
2. Run the track workflow on collected results: entity identification → verification (B/C requires ≥2 cross-group sources) → change detection → `event add` / `source add`.
3. Run `python scripts/db.py report-data --id <tracker> --window 24h`. Default filter is `event_date` (occurrence date); **do not use `--basis discovered_at`**, which turns backfilled old news into today's headlines.
4. Render the daily briefing (`templates/daily-briefing.md`) in the language dictated by the command.
5. Mark reported body events via `python scripts/db.py event mark-reported --all-in-window <tracker> --window 24h` (or `--ids ...`) and update check time via `python scripts/scheduler.py mark-checked --id <tracker>`.
6. No new findings is a normal outcome: state "wide search executed, no new findings". Never pad with old news. **Reading the DB without searching does not count as a daily run.**

This mode does not claim background monitoring. Reports state "manual trigger, no background monitoring configured".

## Enabling scheduled execution

The Skill itself never runs in the background. An external scheduler must invoke an AI client with the automation prompt.

### 1. Generate the plan

```bash
python scripts/scheduler.py plan --frequency daily
```

Output includes `rrule`, `cron`, `automation_prompt`, `claude_code_command`, and `codex_command`.

### 2. Frequencies

| Frequency | RRULE | Cron | Meaning |
|---|---|---|---|
| `daily` | `FREQ=DAILY;BYHOUR=9;BYMINUTE=0` | `0 9 * * *` | Daily at 09:00 |
| `weekly` | `FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0` | `0 9 * * 1` | Mondays at 09:00 |
| `monthly` | `FREQ=MONTHLY;BYMONTHDAY=1;BYHOUR=9;BYMINUTE=0` | `0 9 1 * *` | 1st of month |
| `major-event` | — | — | Event-driven, not time-driven |
| `manual` | — | — | Manual trigger only |

### 3. Configure by client

- **WorkBuddy**: create a recurring automation with the `rrule` and `automation_prompt` from `scheduler.py plan`.
- **Claude Code**: use `/loop` in an interactive session, or schedule `claude -p "<automation_prompt>"` with cron / Windows Task Scheduler.
- **Codex CLI**: schedule `codex exec "<automation_prompt>"` with cron / Windows Task Scheduler.
- **Other clients**: any scheduler that can invoke the client with a prompt works.

Set `CHINA_GAME_TRACKER_DATA_DIR` in the scheduler's environment so it uses the same database as interactive runs.

### 4. What each scheduled run does

1. `python scripts/scheduler.py due` → active trackers due by frequency + `last_checked_at`.
2. For each due tracker, run its `track-*` workflow (wide search → verification → change detection) and report.
3. `python scripts/scheduler.py mark-checked --id <tracker>` → update `last_checked_at`.
4. If nothing is due, say so briefly and do not fabricate updates.

## Due-date rules

- Only `status=active` trackers participate; `paused` and `deleted` are skipped.
- Never-checked trackers are due immediately.
- `daily` / `weekly` / `monthly` use `last_checked_at + interval` (UTC).
- `major-event` and `manual` are never due by time.

## Important boundaries

- `scheduler.py` only evaluates due dates and prints configuration suggestions; it never daemonizes.
- Nothing runs in the background until you actually create an external scheduled task.
- Explain the active configuration to the user; when none exists, say "manual trigger".
- Do not put judgment calls (new-game candidate confirmation, deep research, scope expansion) into unattended scheduled runs.
- **Single writer**: SQLite allows one writer at a time. Run updates from one client at a time so `reported_at` watermarks and the Steam snapshot stay consistent.
