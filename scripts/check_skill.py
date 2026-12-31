#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Self-check for china-game-tracker cross-client portability.

Checks frontmatter, description length, English trigger coverage, internal file
references, schema JSON validity, Python syntax, platform-binding leftovers,
and a read-only db.py stats smoke test. Prints one JSON object.

Usage
-----
  python scripts/check_skill.py
"""
from __future__ import annotations

import json
import py_compile
import re
import subprocess
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SKILL_DIR = Path(__file__).resolve().parent.parent
REF_RE = re.compile(r"(?:references|workflows|templates|scripts|schemas|examples)/[A-Za-z0-9_./-]+\.(?:md|py|json)")
FORBIDDEN = ["AskUserQuestion", "present_files", "workbuddy.local", "agent_created:", "freshness d"]


def parse_frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    out: dict[str, str] = {}
    for line in text[3:end].splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def main() -> None:
    errors: list[str] = []
    warnings: list[str] = []

    skill_md = SKILL_DIR / "SKILL.md"
    text = skill_md.read_text(encoding="utf-8")
    fm = parse_frontmatter(text)

    if fm.get("name") != SKILL_DIR.name:
        errors.append(f"frontmatter name '{fm.get('name')}' != directory '{SKILL_DIR.name}'")
    desc = fm.get("description", "")
    if not desc:
        errors.append("missing description in SKILL.md frontmatter")
    elif len(desc) > 500:
        warnings.append(f"description is {len(desc)} chars; Codex recommends <=500")
    if len(desc) > 1024:
        errors.append(f"description is {len(desc)} chars, over Agent Skills 1024-char limit")

    lower = text.lower()
    for trigger in ("update", "daily", "weekly", "track"):
        if trigger not in lower:
            errors.append(f"missing English trigger '{trigger}' in SKILL.md")
    if not ("Language policy" in text or "语言" in text):
        errors.append("missing language routing section")
    if "no Chinese glosses" not in text and "EN:" not in text:
        errors.append("missing explicit output-language contract")

    # Every referenced relative path must exist.
    missing: list[str] = []
    checked = 0
    for md in sorted(SKILL_DIR.rglob("*.md")):
        if "data" in md.relative_to(SKILL_DIR).parts:
            continue
        for ref in set(REF_RE.findall(md.read_text(encoding="utf-8"))):
            checked += 1
            if not (SKILL_DIR / ref).exists():
                missing.append(f"{md.relative_to(SKILL_DIR)} -> {ref}")
    if missing:
        errors.append(f"{len(missing)} broken file references: " + "; ".join(missing[:8]))

    # Schemas must be valid JSON.
    for schema in sorted((SKILL_DIR / "schemas").glob("*.json")):
        try:
            json.loads(schema.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"invalid JSON {schema.name}: {exc}")

    # Python scripts must compile.
    for script in sorted((SKILL_DIR / "scripts").glob("*.py")):
        try:
            py_compile.compile(str(script), doraise=True)
        except Exception as exc:
            errors.append(f"py_compile failed {script.name}: {exc}")

    # No platform-specific tool names or identifiers left in instruction docs.
    bindings: list[str] = []
    for f in sorted(SKILL_DIR.rglob("*.md")):
        if "data" in f.relative_to(SKILL_DIR).parts:
            continue
        for i, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            for token in FORBIDDEN:
                if token in line:
                    bindings.append(f"{f.relative_to(SKILL_DIR)}:{i} {token}")
    if bindings:
        warnings.append(f"platform-binding leftovers: " + "; ".join(bindings[:8]))

    # Read-only DB smoke test via db.py.
    db_ok = False
    stats: dict = {}
    proc = subprocess.run([sys.executable, str(SKILL_DIR / "scripts" / "db.py"), "stats"],
                          capture_output=True, text=True, encoding="utf-8")
    if proc.returncode == 0:
        try:
            stats = json.loads(proc.stdout)
            db_ok = bool(stats.get("ok"))
        except Exception:
            pass
    if not db_ok:
        errors.append("db.py stats smoke test failed: " + (proc.stdout + proc.stderr)[:300])

    print(json.dumps({
        "ok": not errors,
        "skill": fm.get("name"),
        "description_chars": len(desc),
        "checked_references": checked,
        "db_stats": stats,
        "errors": errors,
        "warnings": warnings,
    }, ensure_ascii=False, indent=2))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
