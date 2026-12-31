# Workflow: Discover Entities (core of industry mode)

Triggered after each industry-mode collection, or on "what other companies/games/investors are related?" / "check for new Chinese games". This is the capability that distinguishes industry tracking from other modes.

## Discovery sources

Find entities relevant to the theme from these leads, **new games first**:
- **Newly announced or launched games** (primary discovery target, **no size limit**: AAA, mid-size, and indie titles have equal priority): new reveals, new Steam pages, show debuts, newly licensed titles. Never skip because "not indie" or "too big / too small".
- Companies, studios, games, people, publishers, and investors mentioned in news but not yet in the DB.
- Investors and targets in funding/investment events.
- Exhibitors and games at events and awards.
- Overseas publishers in publishing announcements.
- Repeatedly mentioned studios or projects on social platforms and communities (leads only, must be verified).

## Discovery flow

1. **Extract candidates**: list every entity name from this run's collection and compare with the DB (`entity find --name <name>`, matches CN and EN names/aliases).
2. **Judge relevance**: for each unlogged candidate, state its concrete relationship to the tracking theme — which piece of evidence, what connection. "Looks related" is not enough.
3. **Verify identity**: rule out same-name different entities; confirm official name and aliases.
4. **Log a candidate profile**: `entity add --json '<json>'` with `verification_status=unverified`, candidate relationship in `related_entities` (`candidate=true`).
5. **List for user confirmation**: "Found candidate X, reason Y. Add to formal tracking scope?"
6. **Include only after confirmation**: on approval, `tracker link-entity --id <tracker> --entity <entity>` and update `scope.entities`. On refusal, keep the candidate profile but do not link it.

## Steam candidate intake (added 2026-12-25)

Place this storefront scan before wave 1 of every "update":

1. Run `python scripts/steam_scan.py` (writes `steam_candidates.json` to the data directory; first run builds a baseline — use `--dry-run` or keep the snapshot only, never report the initial batch as today's news). Optionally pass `--whitelist <JSON>`, exported by the agent from `db.py entity list` and `references/proper-nouns.md`; the script never reads `tracker.db`.
2. Read `new_page` (newly visible page), `released` (`coming_soon` flipped true → false), and `review_needed` (weak signal: Simplified Chinese + CNY + Chinese name only). `review_needed` never enters the report body; the agent must check developer/publisher, website, and corporate registry first.
3. Verify country of origin and legal entity for each `strong` candidate. Simplified Chinese support does not prove Chinese origin; never add an unverified title to the Chinese list (lesson from *Sumigiri* / Japanese KENJIGAMES).
4. After verification, log via `scripts/db.py` only:
   - `source add`: `source_type=official`, `source_level=S`, `platform=steam`, `region=cn`, `independence_group=steam_app_<appid>` (only merchant self-reported fields count as S; see `source-reliability.md`)
   - `entity add`: official name in `canonical_name`, `Steam App ID` in description, `verification_status=unverified`
   - `event add`: new page → `event_type=game_announcement`, `event_date` = first seen date; release flip → `event_type=game_release`, `event_date` = `release_date`. State "newly visible store page today"; never present it as the store-page creation date or an official announcement date.
5. `tracker link-event` to the relevant tracker; for Chinese new games absent from the DB, follow the "Discovery flow" above and the "ask once" rule in `references/hard-rules.md`: ask at the end of the reply, note `Dedicated tracker: user declined (YYYY-MM-DD)` on refusal, never ask again.
6. Check English proper nouns against `references/proper-nouns.md`; if no official English name is found on the Steam page, use pinyin plus `no official English title`. Render the report in the language dictated by `references/output-preferences.md`; source links point to the Steam store page.

## Hard rules

- Do not write to `scope.entities` before user confirmation, and do not describe a candidate as "now tracked" in a report.
- Candidates may be listed in a "discovered candidates" section, but must be marked "pending confirmation".
- Never expand tracking scope indefinitely without confirmation.
- Be careful with same-name entities; when unsure, keep two separate entities.
- Keep each discovery batch small and highly relevant; do not import the whole industry.
- The Steam scanner produces candidate JSON only and must never write `tracker.db`; its first run builds a baseline and must not treat existing store pages as today's new pages.

## Example output format

```
Found 5 new candidates related to "Chinese indie games going global" (new games first, no size limit):
1. <Indie Title> — newly revealed Chinese indie game, Steam page live — recommend adding: newly surfaced Chinese game, core discovery target.
2. <AAA Title> — debut gameplay trailer for a high-budget Chinese title — recommend adding: different scale, same priority as an indie debut.
3. <Studio> — developer of the above, with overseas publishing experience — recommend adding: studio behind a new game, within scope.
4. <Overseas Publisher> — signed two Chinese games — recommend adding: overseas publisher within scope.
5. <Investor> — rumoured investment in an indie studio (C-grade source) — lead only, do not add yet, verify first.
Please confirm which to include.
```
