# Example: Industry Tracking

> Illustrative example only. Event descriptions, numbers, and dates are placeholders for format demonstration, not real data.

## User request

`"I want to follow Chinese indie games going global."`

## Routing result

- Topic: Chinese indie games going global
- Mode: `industry`
- Observation topics: newly announced Chinese games (core, regardless of budget or scale), newly founded Chinese studios, overseas publishers, overseas showcase awards, investment and funding, overseas market performance
- Search strategy: **The topic label "going global" is a filtering lens, not a search term.** Retrieval centers on discovering new games, e.g. `国产新游戏 公布 2026`, `国产 3A 新作 首曝`, `国产独立游戏 新作 发售`, `new Chinese game announced 2026`, `新成立的中国游戏工作室`. Once a specific game or studio name surfaces, search its publishing, funding, awards, and market performance separately. **No budget cap**: an AAA reveal and an indie reveal have equal priority as newly appearing Chinese games.
- Output language: bilingual, English-primary (English command) — each English block followed by a `ZH:` Chinese block; no Chinese glosses inside the English block

## Registration (initial scope)

```
tracker add --json '{"name":"Chinese indie games going global","mode":"industry","description":"Discover newly announced Chinese games and their overseas expansion","scope":{"entities":[],"topics":["newly announced Chinese games","newly founded Chinese studios","overseas publishers","overseas showcase awards","investment and funding","overseas market performance"],"include":[],"exclude":[]},"monitoring":{"frequency":"weekly","priority":"normal"}}'
→ tracker_003
```

## Active discovery (core of this mode)

After one collection pass, candidates are found:

```
5 topic-relevant new candidates found (new games first, no budget cap):
1. *Example Indie Title* — newly announced Chinese indie game this week, Steam page live, developed by Studio X
   → Recommend inclusion. Reason: newly appearing Chinese game, core discovery target.
2. *Example AAA Title* — first gameplay trailer for a high-budget Chinese title, developed by Studio Y
   → Recommend inclusion. Reason: different scale, same core target; equal priority to indie reveals.
3. Studio X (developer of the indie title above, prior overseas publishing experience)
   → Recommend inclusion. Reason: studio behind a new game, inside the observation scope.
4. An overseas publisher that recently signed two Chinese games
   → Recommend inclusion. Reason: matches the "overseas publishers" topic.
5. An investment firm rumored to have backed an indie studio (C-level source)
   → Lead only, do not include until corroborated.

Confirm which candidates to add. (Up to 4 choices; declined candidates are never re-asked.)
```

Only after the user confirms 1 and 2 are those entities linked and added to `scope.entities`. Candidate 3 may be registered as `unverified` without entering the tracker.

## Report after one check (excerpt)

**Topic**: Chinese indie games going global · `tracker_003`
**Period**: 2026-12-07 — 2026-12-13

### Key Findings
- A Chinese indie game won an award at an overseas showcase (high · corroborated)
- A new overseas publishing deal was confirmed (medium · confirmed)

### New Candidates (Pending Confirmation)
- {new entities with reasons, awaiting user confirmation}

### Trends to Watch
- {N} independent events this week point to accelerating overseas publishing of Chinese indie games; evidence strength is moderate (mostly single-source, needs further observation).

### Hypotheses to Verify
- Rumor that an overseas publisher will expand its Chinese indie game slate (insufficient evidence, listed as a hypothesis).

### Execution Summary
One award win and one publishing deal cleared verification this cycle. Two new candidate entities are awaiting confirmation; the rumored investment stays in the lead pool pending an original-source traceback.

> For a Chinese command, the primary language flips to Chinese and output follows the paragraph-by-paragraph Chinese + `EN:` contract in `references/output-preferences.md`.
