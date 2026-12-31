# Workflow: Deep Research

Triggered by special investigations, e.g. "research a studio's business history", "analyze a game's overseas performance", "analyze Tencent's indie investment strategy", "study the publishing ecosystem for Chinese indie games going global".

## Difference from a standard report

Deep research widens the time and source range and produces traceable research conclusions rather than a news list.

## Three mandatory elements (never omit)

1. **Methodology**: which sources were searched, time range, cross-verification approach, limitations.
2. **Data limitations**: unavailable figures (exact wishlists, paid databases, blocked sites), estimates, single-source items.
3. **Conclusion confidence**: evidence strength per conclusion (multi-source confirmed / single source / inference / unverified).

## Flow

### 1. Define question boundaries
Break a broad question into concrete sub-questions. "A studio's business history" → founding and funding timeline, product-line evolution, publishing partnerships, equity/investment changes, current operating status.

### 2. Widen collection
- Time range: full lifecycle of the object.
- Sources: official notices, financial reports, years of authoritative coverage, developer interviews, industry reports, registry/regulator filings, overseas media.
- Cross-check Chinese and English.

### 3. Log and verify
- New entities/relations → `entity add` / `rel add`, `confirmed` only with a source, otherwise candidate.
- Events → `event add` with correct `event_date` and `verification_status`.
- Order timelines by `event_date`, not `published_at`.

### 4. Form conclusions
- Trace every conclusion to specific sources (`source_url`).
- Separate facts from inference: factual statement + inference basis.
- List insufficient-evidence points as "unverified"; do not force a conclusion.

### 5. Output
Long-form Markdown with timeline tables and relationship lists as useful. **Follow the language policy in `references/output-preferences.md`**: bilingual in every mode — English command → English-primary (`ZH:` after each English block); Chinese command → Chinese-primary (`EN:` after each Chinese block). Only an explicit `English only` / `纯英文` override drops the Chinese blocks. Keep an Overview / Key Takeaways summary. End with three sections — Methodology / Data Limitations / Conclusion Confidence — following the same bilingual rule.

## Discipline

- Never invent funding amounts, equity stakes, or dates.
- Never present estimates as actuals.
- Never describe rumours as official announcements.
- Match conclusion strength to evidence strength; do not overstate.
