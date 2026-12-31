# China Game Tracker

[English](README.md) | **简体中文**

一个可移植的 Agent Skill，用于追踪中国游戏工作室、游戏产品与产业动态，底层是一份可核验、可持续累积的 SQLite 情报库。支持 **WorkBuddy、Claude Code、Codex CLI** 以及其他遵循 Agent Skills 规范的客户端，中英文指令均可执行。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

与 `china-game-daily`（全行业每日新闻摘要）相互独立，不要互相调用或合并。

## 目录结构

```
china-game-tracker/
├── SKILL.md                  入口：路由、语言策略、必读顺序、能力边界
├── SCHEDULING.md             外部调度与 cron/RRULE 配置
├── README.md                 English README
├── README.zh-CN.md           本文件（中文说明）
├── LICENSE                   MIT 许可证
├── CONTRIBUTING.md           如何报告问题与提交改动
├── SECURITY.md               如何私下报告安全问题
├── CHANGELOG.md              版本记录
├── references/     (16)      硬规则、输出契约、指令词表、专名台账、官方渠道台账、领域规则
├── workflows/      (11)      创建 / 管理 / 发现 / 追踪 / 采集 / 核验 / 报告 / 研究
├── schemas/        (4)       JSON Schema：tracker / entity / event / source
├── templates/      (6)       报告模板
├── examples/       (3)       端到端示例（英文）
├── scripts/        (5)       db.py、scheduler.py、steam_scan.py、install.py、check_skill.py
├── .github/                  CI 自检与 Issue 模板
└── data/                     SQLite 数据库与 Steam 快照（通过环境变量共享；不纳入 git）
    └── tracker.db            唯一数据源
```

## 安装到多个客户端

单一源目录通过文件复制同步到各客户端的 skills 目录（部分客户端会跳过符号链接）。目标端的 `data/` 目录不会被修改。

```bash
python scripts/install.py --check                  # 查看目标路径与同步状态
python scripts/install.py --target all             # 安装到 WorkBuddy、Claude Code、Codex CLI
python scripts/install.py --target claude,codex    # 只安装到指定客户端
python scripts/install.py --dry-run                # 列出将会变更的文件
python scripts/install.py --data-dir ~/game-intel-data   # 打印环境变量配置命令
```

默认目标路径：

| 客户端 | 路径 | 调用方式 |
|---|---|---|
| WorkBuddy | `~/.workbuddy/skills/china-game-tracker` | 由 `description` 自动触发 |
| Claude Code | `~/.claude/skills/china-game-tracker` | `/china-game-tracker` 或自动触发 |
| Codex CLI | `~/.codex/skills/china-game-tracker` | `$china-game-tracker` 或 `/skills` |

同样支持项目级安装：在仓库内把同一目录放到 `.claude/skills/` 或 `.codex/skills/`（或 `.agents/skills/`）。

## 多客户端共享同一份数据库

在每个客户端的环境里设置 `CHINA_GAME_TRACKER_DATA_DIR`，让 `db.py`、`scheduler.py`、`steam_scan.py` 都指向同一目录。否则 `reported_at` 水位线、`last_checked_at` 与 Steam 快照会在客户端之间分叉。

```bash
# bash / zsh
export CHINA_GAME_TRACKER_DATA_DIR="$HOME/game-intel-data"
# Windows PowerShell
$env:CHINA_GAME_TRACKER_DATA_DIR = "$HOME\game-intel-data"
# Windows 持久化（用户级）
setx CHINA_GAME_TRACKER_DATA_DIR "%USERPROFILE%\game-intel-data"
```

SQLite 同一时间只允许一个写入者，请同一时间只用一个客户端执行更新。

## 快速开始

Skill 通过自然语言触发，例如：

- `追踪游戏科学` / `track Game Science` → 创建工作室追踪器
- `查一下影之刃零` / `check on Phantom Blade Zero` → 游戏追踪器 + 变化检测
- `列出追踪器` / `list trackers` → 追踪器列表
- `更新` / `update` / `daily briefing` → 对所有活跃追踪器做三波宽搜、核验与入库，然后输出经去重的简报
- `出周报` / `weekly roundup` → 自然周全量报告（`--include-reported`）
- `有没有新的国产游戏` / `check for new Chinese games` → 实体发现与 Steam 候选扫描

英文追踪名会先经 `references/command-vocabulary.md` 和 `db.py entity find --name` 解析到已有的中文追踪器。无论输出用哪种语言，检索词**始终中英文双路**，因为大多数中文产业一手来源以中文发布。

## 语言行为

所有模式默认中英对照（包括以英文为主的场景）。指令语言决定哪一块在前，以及新入库记录使用哪种语言。

| 指令语言 | 报告正文 | 执行摘要 | 新入库记录 |
|---|---|---|---|
| 英文（`update`、`weekly roundup`、`track Phantom Blade Zero`） | 英文为主：每个英文块后紧跟 `ZH:` 中文块 | 逐行英文 + `ZH:` | 英文 `title` / `description` |
| 中文（`更新`、`出周报`、`追踪影之刃零`） | 中文为主：每个中文块后紧跟 `EN:` 英文块 | 逐行中文 + `EN:` | 中文 `title` / `description` |
| 显式覆盖（`English only`、`纯英文`、`中文 only`、`bilingual`、`中英对照`） | 按覆盖指令执行（`English only` 去掉中文块） | 按覆盖指令执行 | 按指令语言 |

英文专名必须与 `references/proper-nouns.md` 一致，禁止把中文标题直译成英文。`ZH:` 块是对同一批事实与数字的忠实中文表述，不是评论。

默认情况下报告只在对话中输出，不写文件。用户明确要求导出时，产出两份文件：逐段对照的双语版（`<name>-<date>.md`，按指令语言采用英文主 `ZH:` 或中文主 `EN:`）与纯英文 roundup（`<name>-<date>-en.md`）。Markdown 正文不得出现裸 `|` 字符（写 `Xbox Series X/S`，不要写 `Xbox Series X|S`）。

## 数据层速查

```
python scripts/db.py init                                   # 初始化（幂等）
python scripts/db.py tracker add --json '<json>'            # 创建追踪器
python scripts/db.py tracker list                           # 追踪器列表
python scripts/db.py entity find --name <name>              # 实体去重查询
python scripts/db.py source add --json '<json>'             # 添加来源（含平台 / 地区）
python scripts/db.py source check-independence --ids <ids>  # 来源独立性检查
python scripts/db.py event add --json '<json>'              # 添加事件（自动去重）
python scripts/db.py event update --id <id> --json '<partial>' --reason <reason>
python scripts/db.py event audit-dates                      # 审计 event_date 归属
python scripts/db.py event mark-reported --ids <ids>        # 推进日报水位线
python scripts/db.py tracker link-entity --id <tracker> --entity <entity>
python scripts/db.py report-data --id <tracker_id> --window 24h
python scripts/db.py stats                                  # 数据库统计
python scripts/db.py export --out <path>                    # 导出备份
```

完整 CLI 说明见 `scripts/db.py` 顶部 docstring。所有数据操作都经 `db.py`，报告不回写数据库。`steam_scan.py` 只写候选与快照 JSON，不写 DB。

## 定时调度

默认手动触发，后台不运行任何任务。需要定时更新见 `SCHEDULING.md`：

```
python scripts/scheduler.py plan --frequency weekly
python scripts/scheduler.py due
python scripts/scheduler.py mark-checked --id <tracker>
```

只有实际配置了外部自动化或 cron 任务，才会周期性运行。没有配置时，不得声称后台监控已开启。

## 自检

```bash
python scripts/check_skill.py
```

校验 frontmatter、英文触发词、内部相对路径、schema JSON、Python 编译、平台绑定工具名残留，并跑一次 `db.py stats` 冒烟。

## 设计原则

- SQLite 数据库是唯一真源；报告只是渲染出来的快照。
- `event_date`、`published_at`、`discovered_at`、`reported_at` 四个时间字段分离。事件日期归属决定报告窗口；`reported_at` 是日报去重水位线；周报用 `--include-reported`。
- 三波检索：先官方与垂直媒体，再交叉核对，最后用泛媒体补漏。S/A 级来源可单源成立；B/C 级来源需至少两个独立的 `independence_group`。自媒体说法必须追溯到原始首曝。
- 修订（`revisions`）、去重键（`dedup_key`）、来源分组（`independence_group`）都要落库，而不是只记在对话里。
- 不编造新闻。客户端没有联网能力时，必须在执行摘要里明确说明。

## 仓库里的数据

本仓库只包含**规则、模板、工作流与脚本**。`data/` 除一个 `.gitkeep` 占位外已被 git 忽略，你的 `tracker.db`、Steam 快照与白名单都留在本机。备份请用 `python scripts/db.py export --out <path>`。

## 参与贡献

欢迎提 Issue 与 PR。基本约定（单一数据层、不绑定平台工具名、中英对照输出契约、专名核验）与本地检查见 `CONTRIBUTING.md`。开 PR 前先跑 `python scripts/check_skill.py`；CI 会在 Python 3.10、3.11、3.12 上执行同一套检查。

安全问题：私下报告方式见 `SECURITY.md`。

## 免责声明

- 本项目是独立的研究与记录工具，**不构成投资建议**，其输出也不构成任何买入、卖出或持有任何证券或资产的推荐。
- 事实、数字、日期与链接均来自写作时引用的公开来源，可能过期、后续被修订，或属于未经独立审计的公司口径。在依赖任何条目之前，请对照原始来源核实。
- 示例或输出中提及的游戏名称、公司名称与商标归各自权利人所有，引用仅用于识别与评论，不代表任何关联或背书。
- 由运行本 skill 的 AI 客户端产出的内容可能存在错误，在发布、转载或据此行动之前请先核对所引来源。
- 软件按「现状」提供，不附带任何形式的担保；详见 `LICENSE`。

## 许可证

以 **MIT 许可证**发布，全文见 `LICENSE`。
