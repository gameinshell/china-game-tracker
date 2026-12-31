# Workflow: Manage Tracker

Triggered by requests to view, modify, pause, resume, delete, expand, narrow, or compare trackers.

## List trackers

`python db.py tracker list [--where '{"mode":"studio"}']`

Common filters: `{"status":"active"}`, `{"mode":"industry"}`. Nested-field filters are not generally supported by `--where`; for complex filters read `stats` and the full `tracker list`.

## Action table

| Intent | db.py command |
|---|---|
| View details | `tracker get --id <id>` |
| Update scope / cadence | `tracker update --id <id> --json '<partial>' --reason <reason>` |
| Pause | `tracker set-status --id <id> --status paused` |
| Resume | `tracker set-status --id <id> --status active` |
| Delete | `tracker set-status --id <id> --status deleted` (soft delete; history preserved) |
| Expand scope | `tracker update --id <id> --json '{"scope":{...}}'` then `link-entity` |
| Narrow scope | same, removing scope items |
| Generate report | go to `generate-report.md` |
| Compare two objects | `tracker get` for each + read both event histories, structured comparison |

## Discipline

- All edits go through `update`, which writes a `revisions` record. Inspect with `revision list --table trackers --id <id>`.
- Deletion is soft (`status=deleted`); historical events are never deleted. To restore: `set-status --status active`.
- Paused trackers are skipped by `scheduler.py due` (which filters `status=active`).
- Before expanding an industry tracker, new entities require user confirmation (`discover-entities.md`). Never expand indefinitely without it.
- Echo the before/after diff to the user after any change.

## Multiple trackers

A user may run many independent trackers, each with its own scope, entities, sources, history, cadence, importance, and report watermark. One event may link to several trackers via `tracker link-event` without duplicating the record.
