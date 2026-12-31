#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Install / sync china-game-tracker into multiple AI clients.

The skill has one source directory. This script copies rule files, workflows,
templates, schemas, examples and scripts into each target client's skills folder
without touching the target's data directory.

Usage
-----
  python scripts/install.py --check                 # show targets and sync status
  python scripts/install.py --target all            # install to all detected clients
  python scripts/install.py --target claude,codex    # install to selected clients
  python scripts/install.py --dry-run               # show what would be copied
  python scripts/install.py --data-dir ~/game-intel-data   # print env setup hints

Targets
-------
  workbuddy : ~/.workbuddy/skills/china-game-tracker
  claude    : ~/.claude/skills/china-game-tracker
  codex     : ~/.codex/skills/china-game-tracker
"""
from __future__ import annotations

import argparse
import filecmp
import json
import os
import shutil
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_NAME = "china-game-tracker"
SOURCE = Path(__file__).resolve().parent.parent
COPY_DIRS = ["references", "workflows", "scripts", "schemas", "templates", "examples"]
COPY_FILES = ["SKILL.md", "README.md", "README.zh-CN.md", "SCHEDULING.md"]
EXCLUDE_DIRS = {"__pycache__", ".git", ".pytest_cache"}
EXCLUDE_SUFFIX = {".pyc", ".pyo"}


def targets() -> dict[str, Path]:
    home = Path.home()
    return {
        "workbuddy": home / ".workbuddy" / "skills" / SKILL_NAME,
        "claude": home / ".claude" / "skills" / SKILL_NAME,
        "codex": home / ".codex" / "skills" / SKILL_NAME,
    }


def source_files(source: Path) -> list[Path]:
    files: list[Path] = [source / name for name in COPY_FILES if (source / name).is_file()]
    for d in COPY_DIRS:
        base = source / d
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            if any(part in EXCLUDE_DIRS for part in p.relative_to(base).parts):
                continue
            if p.suffix in EXCLUDE_SUFFIX:
                continue
            files.append(p)
    return files


def sync_one(dest: Path, files: list[Path], dry_run: bool) -> dict:
    planned: list[str] = []
    copied = 0
    for src in files:
        rel = src.relative_to(SOURCE)
        dst = dest / rel
        if dst.exists() and filecmp.cmp(src, dst, shallow=False):
            continue
        planned.append(str(rel))
        if not dry_run:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            copied += 1
    return {"path": str(dest), "changes": len(planned), "copied": copied,
            "files": planned[:30], "truncated": len(planned) > 30}


def env_hints(data_dir: Path) -> dict[str, str]:
    d = str(data_dir.expanduser())
    return {
        "bash": f'export CHINA_GAME_TRACKER_DATA_DIR="{d}"',
        "powershell": f'$env:CHINA_GAME_TRACKER_DATA_DIR = "{d}"',
        "windows_persistent": f'setx CHINA_GAME_TRACKER_DATA_DIR "{d}"',
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Install china-game-tracker into AI clients")
    p.add_argument("--target", default="all",
                   help="comma-separated subset of workbuddy,claude,codex, or 'all'")
    p.add_argument("--source", type=Path, default=SOURCE, help="source skill directory")
    p.add_argument("--data-dir", type=Path, default=None,
                   help="shared data directory; prints env setup commands")
    p.add_argument("--check", action="store_true", help="report status without writing")
    p.add_argument("--dry-run", action="store_true", help="list files that would change")
    args = p.parse_args()

    source = args.source.resolve()

    all_targets = targets()
    if args.target.strip().lower() == "all":
        chosen = list(all_targets.keys())
    else:
        chosen = [x.strip().lower() for x in args.target.split(",") if x.strip()]
        bad = [x for x in chosen if x not in all_targets]
        if bad:
            print(json.dumps({"ok": False, "error": f"unknown targets: {bad}"}, ensure_ascii=False))
            sys.exit(1)

    files = source_files(source)
    results = {}
    for name in chosen:
        results[name] = sync_one(all_targets[name], files, dry_run=args.check or args.dry_run)

    out = {
        "ok": True,
        "source": str(source),
        "source_file_count": len(files),
        "mode": "check" if args.check else ("dry-run" if args.dry_run else "install"),
        "results": results,
        "note": ("Copying avoids symlinks because some clients skip them. "
                 "Existing data/ folders in targets are never modified."),
    }
    if args.data_dir:
        out["shared_data_dir"] = str(args.data_dir.expanduser())
        out["env_setup"] = env_hints(args.data_dir)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
