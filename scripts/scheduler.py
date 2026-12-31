#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""China Game Tracker — Layer 3 scheduling helper.

This script does NOT run in the background by itself. It only:
  1. decides which active trackers are DUE for a check (by frequency + last_checked_at);
  2. emits a machine-readable list of due tasks for the Agent / external Scheduler to execute;
  3. emits a ready-to-paste automation prompt (RRULE suggestion) for configuration.

Real recurring execution requires an external Scheduler (WorkBuddy automation, cron,
etc.) to call the Agent on a schedule. Until that is configured, the Skill is
manual-trigger only. Never claim background monitoring is active.

Usage
-----
  python scheduler.py due                         # list active trackers that are due now
  python scheduler.py due --now 2026-12-13T03:00:00+00:00
  python scheduler.py all                         # list all active trackers with next-due estimate
  python scheduler.py mark-checked --id tracker_001
  python scheduler.py plan --frequency weekly     # print RRULE suggestion + automation prompt
  python scheduler.py frequencies                 # list supported frequencies
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("CHINA_GAME_TRACKER_DATA_DIR", str(SKILL_DIR / "data"))).expanduser()
DEFAULT_DB = str(DATA_DIR / "tracker.db")

# frequency -> minimum interval between checks
INTERVALS: dict[str, timedelta | None] = {
    "daily": timedelta(days=1),
    "weekly": timedelta(days=7),
    "monthly": timedelta(days=30),
    "major-event": None,   # event-driven; never becomes "due" by time alone
    "manual": None,        # only runs when the user triggers it
}

RRULE_SUGGESTIONS: dict[str, str] = {
    "daily": "FREQ=DAILY;BYHOUR=9;BYMINUTE=0",
    "weekly": "FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=0",
    "monthly": "FREQ=MONTHLY;BYMONTHDAY=1;BYHOUR=9;BYMINUTE=0",
}

CRON_SUGGESTIONS: dict[str, str] = {
    "daily": "0 9 * * *",
    "weekly": "0 9 * * 1",
    "monthly": "0 9 1 * *",
}


def parse_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def load_trackers(db_path: str) -> list[dict]:
    """Read trackers via db.py to keep SQLite access in one place."""
    import subprocess

    proc = subprocess.run(
        [sys.executable, str(SKILL_DIR / "scripts" / "db.py"),
         "--db", db_path, "tracker", "list", "--limit", "1000"],
        capture_output=True, text=True, encoding="utf-8",
    )
    if proc.returncode != 0:
        emit(ok=False, error=f"db.py failed: {proc.stdout} {proc.stderr}")
        sys.exit(1)
    data = json.loads(proc.stdout)
    return data.get("trackers", [])


def emit(**kwargs) -> None:
    print(json.dumps(kwargs, ensure_ascii=False, indent=2))


def is_due(tracker: dict, now: datetime) -> tuple[bool, str]:
    if tracker.get("status") != "active":
        return False, "not active"
    monitoring = tracker.get("monitoring") or {}
    freq = monitoring.get("frequency", "manual")
    interval = INTERVALS.get(freq)
    if interval is None:
        return False, f"frequency '{freq}' is not time-driven"
    last = parse_dt(tracker.get("last_checked_at"))
    if last is None:
        return True, "never checked"
    if now - last >= interval:
        return True, f"due ({freq}, last checked {last.isoformat()})"
    return False, f"not yet due (next { (last + interval).isoformat() })"


def main() -> None:
    p = argparse.ArgumentParser(description="China Game Tracker scheduling helper")
    p.add_argument("action", choices=["due", "all", "mark-checked", "plan", "frequencies"])
    p.add_argument("--db", default=DEFAULT_DB)
    p.add_argument("--id", help="tracker id for mark-checked")
    p.add_argument("--now", help="ISO8601 timestamp to evaluate as 'now' (UTC if no offset)")
    p.add_argument("--frequency", choices=list(INTERVALS.keys()))
    args = p.parse_args()

    if args.action == "frequencies":
        emit(ok=True, frequencies={
            k: ("time-driven, every " + str(v) if v else "not time-driven (manual/event)")
            for k, v in INTERVALS.items()
        })
        return

    if args.action == "plan":
        freq = args.frequency or "weekly"
        prompt = (
            "Load the china-game-tracker skill. Run scheduler.py due to find active trackers "
            "that are due, then for each due tracker execute its track workflow "
            "(collect information, verify sources, detect changes) and generate a report. "
            "Update last_checked_at via scheduler.py mark-checked. If no tracker is due, "
            "say so briefly and do not fabricate updates. Keep all trackers in one client "
            "at a time: they share a single SQLite database."
        )
        emit(
            ok=True,
            frequency=freq,
            rrule=RRULE_SUGGESTIONS.get(freq),
            cron=CRON_SUGGESTIONS.get(freq),
            data_dir=str(DATA_DIR),
            note=("No time-driven schedule for this frequency; it runs only on manual trigger."
                  if freq not in RRULE_SUGGESTIONS else
                  "Configure a recurring automation with the RRULE/cron above to enable real scheduled runs. "
                  "Set CHINA_GAME_TRACKER_DATA_DIR in the scheduler environment so all clients share one database."),
            automation_prompt=prompt,
            claude_code_command=f'claude -p "{prompt}"',
            codex_command=f'codex exec "{prompt}"',
            boundary=("This plan only describes how to configure an external Scheduler. "
                      "Nothing is running in the background until you actually create the automation."),
        )
        return

    if args.action in ("due", "all"):
        now = parse_dt(args.now) or datetime.now(timezone.utc)
        trackers = load_trackers(args.db)
        results = []
        for t in trackers:
            due, reason = is_due(t, now)
            if args.action == "due" and not due:
                continue
            results.append({
                "tracker_id": t.get("tracker_id"),
                "name": t.get("name"),
                "mode": t.get("mode"),
                "frequency": (t.get("monitoring") or {}).get("frequency"),
                "due": due,
                "reason": reason,
            })
        emit(ok=True, action=args.action, evaluated_at=now.isoformat(),
             count=len(results), trackers=results,
             reminder="Time-driven checks only happen when an external Scheduler triggers this. Manual-trigger mode by default.")
        return

    if args.action == "mark-checked":
        if not args.id:
            emit(ok=False, error="mark-checked requires --id")
            sys.exit(1)
        import subprocess

        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        proc = subprocess.run(
            [sys.executable, str(SKILL_DIR / "scripts" / "db.py"),
             "--db", args.db, "tracker", "update", "--id", args.id,
             "--json", json.dumps({"last_checked_at": now}),
             "--reason", "scheduler mark-checked"],
            capture_output=True, text=True, encoding="utf-8",
        )
        if proc.returncode != 0:
            emit(ok=False, error=proc.stdout + proc.stderr)
            sys.exit(1)
        emit(ok=True, tracker_id=args.id, last_checked_at=now)


if __name__ == "__main__":
    main()
