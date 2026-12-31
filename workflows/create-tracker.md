# Workflow: Create Tracker

Triggered by "track X", "start tracking X", "follow X", "create a tracker for X", "追踪 X", "关注 X".

## Step 1 — Identify the target

Extract from natural language:
- Tracker `name`
- `mode`: `studio` / `game` / `industry` (see `references/tracking-modes.md`)
- Target `entities`
- The user's key questions (write into `description`)

If mode cannot be determined, ask **one** necessary question. Do not interrogate.

## Step 2 — Define scope

By mode:
- **studio**: log known related games, core staff, and affiliated companies into `scope.entities`; topics = projects, personnel, funding, publishing, business direction.
- **game**: log the game, developer, publisher, and platforms; topics = development progress, marketing, events, Demo, release, Steam, market, live ops.
- **industry**: start with initial topics (theme keywords and sub-directions) and known entities. An initial incomplete scope is expected — proactive new-entity discovery is the core of industry mode.

Before logging: `python scripts/db.py entity find --name <name>` (matches CN and EN names/aliases), then `entity add --json '<json>'`.

## Step 3 — Show configuration for confirmation

Present: target, dimensions (topics/questions), priority sources, suggested cadence, key watch items, exclusions.

Cadence guidance: game → `daily`; studio / industry → `weekly`; undecided → `manual`. The user may adjust scope; write final choices into `scope`.

## Step 4 — Build the historical baseline (first run)

Collect necessary background and log initial records, keeping these separate:
- Historical facts (`events`, each with `event_date`)
- Current state (entity profile fields)
- Unconfirmed information (`verification_status=unverified`)
- Future watch items (report "next to watch")

This is a baseline, not "change".

## Step 5 — Start tracking

```bash
python db.py tracker add --json '{
  "name": "...", "mode": "...", "description": "...",
  "scope": {"entities": [...], "topics": [...], "include": [...], "exclude": [...]},
  "monitoring": {"frequency": "...", "priority": "..."}
}'
```

Link every entity in `scope.entities`: `python db.py tracker link-entity --id <tracker> --entity <entity>`. Use the returned `tracker_id` for all later operations.

## Mandatory closing statement

Tell the user:
- `tracker_id` and scope.
- **Manual-trigger mode is active. If no external scheduler has been configured, state "no background monitoring is active; ask me to check whenever needed" — never claim background tracking is running.** See `SCHEDULING.md`.
