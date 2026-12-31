# Workflow: Track Game (single-title tracking)

Triggered when running a `mode=game` tracker, e.g. "check on Phantom Blade Zero", "看看影之刃零最近有什么进展".

## Prerequisites

Load the tracker and its linked game, developer, publisher entities. Confirm `mode=game`. Resolve English names via `db.py entity find --name` and `references/proper-nouns.md`.

## Flow

### 1. Read the history
- `entity get --id <game_entity>` for the profile.
- Read past events to determine lifecycle stage (teaser / reveal / development / build-up / Demo / launch / live ops / post-launch).

### 2. Collect new information
**Wide search first, registered sources second**, running three paths in parallel per `references/research-methodology.md`: ① CN + EN dual path (official name + English name/aliases); ② dimension path (official notices / Steam / Demo / release date / updates / reception / sales / events); ③ source-type path (official channels, authoritative media, producer interviews, native overseas media, review scores/awards, commercial data, player communities). Walk every category; do not watch only known event types. Read original pages.
**Cross-cutting close (2026-12-17)**: run new-game probes; any other Chinese game encountered while tracking this title is logged as a candidate and asked about at the end of the reply (`collect-information.md`).

### 3. Judge each hit
- Identify lifecycle-stage change.
- Grade the source and deduplicate.
- Distinguish trailer release, release-date announcement, and Demo update as separate events; do not merge them.

### 4. Data discipline (mode-specific)
- Wishlists: exact figures are usually unavailable; label third-party estimates as "estimate".
- Sales: distinguish official/certified actuals from third-party estimates; never blend.
- Steam data: store page, SteamDB, and third-party estimators are different sources; state which.
- Without a reliable source, give no number — "no reliable data available" is fine.

### 5. Log
`source add` → `event add` (auto-dedup) → `entity update` → `rel add` (new publishing/partnership relations) → `tracker link-event` → update `last_checked_at`. Same command sequence as `track-studio.md` step 4.

### 6. Report
Go to `generate-report.md` with the game template, in the language dictated by `references/output-preferences.md`.

## Analysis checklist (report should answer)

Lifecycle stage, recent development activity, publishing-plan changes, Steam and reception shifts, major media coverage, new business partnerships, noteworthy comparison with peer titles. Keep facts and analysis separate.
