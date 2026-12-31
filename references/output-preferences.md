# Output Preferences — China Game Tracker

Read this file before drafting any report or briefing. These are standing user preferences and output contracts.

## 1. Language routing (hard rule)

**Bilingual Chinese/English presentation is the default in every mode, including English-primary.** The command language decides which block comes first and which language new DB records use. See `SKILL.md` "Language policy".

- **English command → bilingual, English-primary.** Each English content block is immediately followed by its Chinese counterpart marked `ZH:` on a new line (nested `- ZH: ...` for list items). English-only output is non-compliant unless the user explicitly says `English only` / `纯英文`. Use official English proper nouns from `proper-nouns.md`; where none exists, use italics plus `no official English title` / `no official English name`. Headings and field labels use the parallel "English / 中文" form (`Top Stories / 要闻`).
- **Chinese command → bilingual, Chinese-primary.** Each Chinese content block is immediately followed by its English translation marked `EN:`. Headings and field labels use the "中文 / English" parallel form.
- **Explicit override wins**: `English only` / `纯英文` → no Chinese blocks; `中文 only` → no `EN:` blocks; `bilingual` / `中英对照` → bilingual with the command language first.
- Search queries are always Chinese + English regardless of output language.

## 2. Naming and accuracy

- **Proper nouns first, always**: check `references/proper-nouns.md` for every game, company, person, event, award, and mechanic before writing English. If absent, verify using the fixed search sequence in `references/english-style.md` and add the verified entry to the ledger. Never translate a Chinese title literally.
- Follow `references/english-style.md` for industry terminology, number attribution (official vs estimate, single platform vs all platforms), and its seven-point pre-flight checklist.
- Do not translate dates, times, URLs, figures, source links, or official entity names.
- Use official English entity names; on first mention optionally pair CN + EN, thereafter use the canonical name. The English block carries no Chinese parenthetical glosses; the Chinese counterpart lives in the paired `ZH:` block.
- The `ZH:` block is a faithful Chinese rendering of the English block: same facts, numbers, dates, and source links; no added facts or judgments; no machine-translated proper nouns — use the Chinese names as they appear in the database or primary sources.

## 3. Structure and evidence

- Every report item carries source links, credibility grade, and importance rating. Keep facts, analysis, and speculation distinct in wording.
- If nothing new was found, say so plainly; never pad with old news.
- Present Markdown directly in the reply, not inside a code fence.
- Importance (`critical` / `high` / `medium` / `low`) reflects event impact, not page views.
- Source links come exclusively from `scripts/db.py report-data` (`sources_expanded`). Never hand-assemble URLs from memory and never cite unlogged sources. See `references/report-templates.md`.

## 4. File delivery

- **No files by default (confirmed 2026-12-15)**: briefings, updates, and reports are written directly in the conversation. Do not create `.md` files and do not invoke any file-preview/presentation tool. Do not generate a file just because a previous run produced one.
- **When the user explicitly asks for a document** ("generate a document", "export an md", "save to file"), produce **two files** (confirmed 2026-12-14):
  1. **Bilingual interleaved version** (English-primary block + `ZH:` block when the command was English; Chinese block + `EN:` block when the command was Chinese).
  2. **English-only roundup version** (suffix `-en`): H1 = "domain + two or three highlights", each item opens with a **bold lead sentence** (subject + action + key number) followed by a fact paragraph with `[n][m]` citations, then `---` and **References** formatted `n. Outlet, Month/Day, Title — <URL>`.
  - Both versions carry identical facts, figures, and sources; the English version may tighten wording but must not drop facts or numbers. See `references/report-templates.md` "Document delivery: two files".
  - File naming: `<name>-<date>.md` and `<name>-<date>-en.md`.
- **No bare pipe in Markdown body (confirmed 2026-12-14)**: write `Xbox Series X/S`, never `Xbox Series X|S`. Scan the finished text for `|` and confirm pipes appear only in real tables.

## 5. Section order for weekly and summary reports (hard rule, confirmed 2026-12-27)

1. Priority trackers / 重点跟踪
2. New game information / 新游信息
3. Investment and key industry moves / 投资以及重要动态
4. AI content / AI 内容 (always last)

Omit an empty section rather than writing "no updates" placeholders in the body.

## 6. Delivery order and body discipline

- **Final message contains exactly two blocks**: ① the report body (intelligence content only; bilingual interleaved — English + `ZH:` for English commands, Chinese + `EN:` for Chinese commands; English-only only on explicit `English only` / `纯英文` override); ② an execution summary at the end, explicitly labelled "Execution summary (reference only, not part of the report)" / "执行摘要（仅供参考，非报告正文）", with every line followed by its counterpart block (`ZH:` or `EN:`), covering retrieval coverage, logged items, trigger mode, covered window, dedup count, data gaps, and candidate-game prompt. In Chinese-primary mode use "执行摘要（仅供参考，非报告正文）".
- **Never put narration about the working process** ("I will now read the file", "search hit X", "now verifying") in the delivery message. Tool calls already display progress. Put execution metadata at the end, never at the top.
- **Body = facts only; explanations go to the execution summary (confirmed 2026-12-14)**: each item states who, what, the numbers, the time, and source links, with one short status tag where needed (`(single source)`, `(unverified)`, `(third-party estimate)`). Move commentary such as "for scale only", "not citable as fact", "the gap is striking", "this suggests" to the execution summary.
- **Trackers with no new items do not occupy body space**; note them once in the execution summary.
- **Unchanged status is not news (hard rule, confirmed 2026-12-14)**: "still unannounced", "still unpriced", "specs still TBD", "dates still conflicting" are non-changes. Log them with `report_policy=baseline`; `report-data` excludes them and returns `excluded_baseline`. Only a genuine change (dated, priced, test opened, specs revealed) becomes a `normal` event. Test: "if we do not publish this today, does the reader miss anything?" If no, do not publish. See `references/event-schema.md`.
