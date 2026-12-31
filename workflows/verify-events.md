# Workflow: Verify Events (source verification)

Triggered before/after logging an event, or on "verify this report".

## Steps

### 1. Grade the source
Assign S/A/B/C and `source_type` per `references/source-reliability.md`.

### 2. Judge independence

```bash
python db.py source check-independence --ids <source_id>,...
```

- Only sources in different `independence_group`s count as independent.
- Original + reposts of one report = 1 independent source.
- Two separately reported interviews = 2 independent sources.

### 3. Set verification status

**S/A sources** (single source allowed):

| Situation | `verification_status` |
|---|---|
| S-grade official source directly supports the fact | `confirmed` |
| Single A-grade authoritative outlet | `confirmed` or `unverified` depending on sensitivity |
| Multiple cross-group A/S independent sources | `corroborated` |

**B/C sources** (cross-check mandatory, hard rule):

| Situation | `verification_status` |
|---|---|
| Single B/C source, or 2+ in the same `independence_group` | **`unverified`, lead only — never a body fact** |
| B/C with ≥2 cross-group independent sources | `corroborated` (never upgrade to `confirmed`) |
| Sources conflict | `disputed` |
| Proven false | `rejected` |

**Cross-check checkpoint**: before writing a B/C-grade event into the body, run `source check-independence --ids <ids>` and confirm `independent_sources >= 2`. If it fails, keep `unverified` and label "not cross-checked".

Grade ≠ absolute truth. An official announcement proves "something was announced", not that its forecast came true. Verify specific B/C claims (organizer, date, amount, stake, classification) individually; never copy a single second-hand source.

### 4. Write the event
`event add --json '{"verification_status":"...", "sources":[...], ...}'`.
To correct an existing status: `event update --id <id> --json '{"verification_status":"corroborated"}' --reason "<basis>"`; the prior value is kept in `revisions`.

## Verification discipline (hard rules)

- Never write `unverified` as `confirmed`.
- Never count multiple reposts as multiple independent sources.
- Never describe a rumour as an official announcement.
- **B/C sources without cross-group verification never enter the body fact area** — single or same-group sources stay `unverified` in the lead area.
- **Cross-check specific B/C claims**: organizer, occurrence date, amount, equity percentage, and event classification each need an independent second source.
- Cross-checked B/C tops out at `corroborated`, never `confirmed`.
- Prefer multiple sources for important events; if impossible, disclose the single-source status honestly.

## When the user asks to verify one specific item

Run the full collection flow again to find the original source and an independent second source, then report: what the original source is, whether an independent second source exists, and the final status. If evidence is insufficient, say so plainly rather than giving a definite verdict.
