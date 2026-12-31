# Workflow: Track Studio (company/studio tracking)

Triggered when running a `mode=studio` tracker, e.g. "what changed at Game Science recently".

## Prerequisites

`python scripts/db.py tracker get --id <id>` to read scope and linked entities; confirm `mode=studio`. If `paused`, ask the user to resume first.

## Flow

### 1. Read the history
- `entity get --id <studio_entity>` for the profile.
- `event list --where '{"related_entities":["<id>"]}'` for past events. Note that `--where` exact-matching on array fields may be limited; if so, read the full `event list` and filter by `related_entities`.
- Note current known state: team size, core staff, project list, business relationships.

### 2. Collect new information
**Wide search first, registered sources second**, three paths in parallel per `references/research-methodology.md`: ① CN + EN dual path (company name + English name/aliases); ② dimension path (hiring / funding / investment / layoffs / new projects / publishing deals / personnel); ③ source-type path (official notices, authoritative media, key-person interviews, native overseas media, review scores/awards, commercial data, community discussion). Walk every category, read original pages.
**Cross-cutting close (2026-12-17)**: if you encounter a Chinese game absent from the DB while tracking this studio, log it as a candidate and ask — not limited to industry trackers (`collect-information.md`).

### 3. Judge each hit
- Identify the entity (this studio vs a subsidiary / affiliate).
- Grade the source (`references/source-reliability.md`).
- Use `dedup-key` to check for an existing event.
- Hiring ≠ expansion, departure ≠ layoffs. Without context, mark `unverified` and draw no conclusion.

### 4. Log
- New source: `source add --json '<json>'` with correct `source_level` and `independence_group`.
- New event: `event add --json '<json>'` (auto-dedup).
- Update profile: `entity update --id <id> --json '<partial>' --reason <reason>`.
- New relation: `rel add ...` (only `confirmed` with a source).
- Link: `tracker link-event --id <tracker> --event <event>`.
- Stamp check time: `tracker update --id <tracker> --json '{"last_checked_at":"<UTC ISO8601>"}'`. Get UTC with `python -c "from datetime import datetime,timezone;print(datetime.now(timezone.utc).isoformat())"`.

### 5. Report
Go to `generate-report.md` with the studio template, in the language dictated by `references/output-preferences.md`.

## Analysis checklist (report should answer)

Recent changes, new projects, core-team shifts, funding and investment, expansion or contraction, publisher/investor relationships, future watch items. Keep facts and analysis separate.
