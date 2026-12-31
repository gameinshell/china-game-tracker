# Workflow: Detect Changes

The core capability of this skill. Triggered at the closing stage of every tracker run.

## Nine steps (strict order)

1. **Read history**: `entity get` + `event list` for the last known state.
2. **Collect new information**: run `collect-information.md`.
3. **Deduplicate**: `dedup-key`; merge reposts.
4. **Identify new events**: confirm they are absent from history.
5. **Compare with historical state**: team, projects, funding, partnerships, market, etc.
6. **Judge real change**: a difference from the prior state counts; initial registration is a baseline, not a change.
7. **Save new events**: `event add` (after dedup).
8. **Update entity profiles**: `entity update`, leaving a revision.
9. **Generate the change report**: list only new and changed items.

## Change types

| Type | Example |
|---|---|
| `new` | New game reveal, new studio appears |
| `update` | Release-date change, version update |
| `expansion` | Studio hiring with evidence of expansion |
| `partnership` | New publishing deal |
| `investment` | New investment event |
| `personnel` | Core staff change |
| `market` | Market performance shift |
| `risk` | Delay or cancellation |
| `closure` | Studio shutdown |

## Judgment discipline

- Repeated coverage of one event → do not create multiple events; link with `tracker link-event`.
- Duplicate criteria: subject + event type + occurrence date + content similarity.
- Correction of an old event → `event update` into `revisions`, not a new event.
- Never overwrite original facts with a correction: append via `update`, do not delete history.
- Never hard-delete historical events: `db.py` intentionally has no `event delete` command.

## Writing the change report

List only changes since the last run; record `prior state → current state` in `historical_comparison`, e.g.:

```
Release date: 2026-Q2 → 2026-Q4 (official 12-01 postponement notice, S-grade)
```

If nothing changed, state "no change detected relative to the last run"; do not recite historical events as filler.
