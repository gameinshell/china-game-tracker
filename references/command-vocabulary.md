# Command Vocabulary (English / 中文)

This skill is triggered by natural language in either language. Match intent, not exact wording. When a request is ambiguous, ask one necessary question.

## Intent map

| Intent | English commands | 中文指令 | Workflow |
|---|---|---|---|
| Create tracker | `track <X>`, `start tracking <X>`, `create a tracker for <X>`, `add <X> to my watchlist` | `追踪 X`, `把 X 加入跟踪`, `建一个追踪任务` | `workflows/create-tracker.md` |
| Manage tracker | `list my trackers`, `show tracker status`, `pause <X>`, `resume <X>`, `extend scope of <X>`, `compare <X> with <Y>`, `delete <X>` | `查一下追踪任务`, `暂停 X`, `恢复 X`, `扩展范围`, `对比` | `workflows/manage-tracker.md` |
| Run a tracker | `check on <X>`, `run the <X> tracker`, `what's new with <X>` | `看看 X 最近的变化`, `执行 X 追踪` | `track-studio.md` / `track-game.md` / `track-industry.md` |
| Update / daily | `update`, `run update`, `daily briefing`, `what's new in the last 24 hours`, `catch me up` | `更新`, `跑日报`, `过去24小时有什么` | `workflows/generate-report.md` |
| Weekly / summary | `weekly roundup`, `weekly report`, `this week's developments`, `summarize the week`, `export the weekly report` | `本周汇总`, `周报`, `导出成 md` | `workflows/generate-report.md` |
| Deep research | `deep dive on <X>`, `research <X>'s history`, `write a profile of <X>` | `深度研究 X`, `出一份 X 的产业报告` | `workflows/deep-research.md` |
| New-game / Steam scan | `check for new Chinese games`, `scan Steam for new Chinese titles`, `any new domestic games` | `发现新游`, `扫一下 Steam 国产新游` | `workflows/discover-entities.md` |
| Verification | `verify these sources`, `trace the original report` | `核验来源`, `追溯首曝` | `workflows/verify-events.md` |
| Export | `export to markdown`, `generate two documents` | `导出成中英两份 MD`, `生成文档` | `references/output-preferences.md` §4 |

## Language overrides

Default in every mode is bilingual 中英对照: English command → English-primary with `ZH:` Chinese blocks; Chinese command → Chinese-primary with `EN:` English blocks. Overrides:

| Phrase | Effect |
|---|---|
| `English only`, `no Chinese`, `纯英文`, `只要英文` | English-only output, no Chinese blocks (explicit exception to the bilingual default) |
| `中文 only`, `只要中文` | Chinese-only output, no `EN:` blocks |
| `bilingual`, `中英对照`, `中英逐段` | Bilingual, keeping the command's primary language first |
| `中文`, `in Chinese` | Chinese-primary bilingual (Chinese + `EN:` blocks) |
| `in English`, `用英文` | English-primary bilingual (English + `ZH:` blocks) |

## Resolving English object names to trackers

Tracker names in the database are mostly Chinese. Resolve English user input through `db.py entity find --name <English name>` and `references/proper-nouns.md` before deciding which tracker applies.

| Active tracker | Official English name |
|---|---|
| `tracker_001` 影之刃零 | *Phantom Blade Zero* (S-Game) |
| `tracker_002` 古剑 | *Swords of Legends* |
| `tracker_003` 国产新游戏发现 | Chinese new-game discovery (industry scope) |
| `tracker_004` 不完全燃烧 | *Burn Nor Blaze* |
| `tracker_005` 猿公剑 | *Sword Sage: Awakening* |
| `tracker_006` 无限大 | *ANANTA* (Naked Rain Studio / NetEase Leihuo) |
| `tracker_007` 湮灭之潮 | *Tides of Annihilation* (Eclipse Glow Games) |
| `tracker_008` 古神:风里希 | *Genigods: Nezha* |
| `tracker_009` 雨之城 / Varsapura | *Varsapura* (miHoYo / HoYoverse) |

For any other English name, run `python scripts/db.py entity find --name "<name>"` and check `proper-nouns.md`. Never guess a Chinese-to-English equivalence.
