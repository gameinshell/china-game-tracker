# Contributing to China Game Tracker

Thanks for considering a contribution. This repository is a documentation-plus-scripts Agent Skill; changes to rules, workflows, templates, and scripts are all welcome.

## Before you start

- Use **Python 3.10+** (3.12 recommended). Only the standard library is required.
- Keep the repository directory name `china-game-tracker`; `scripts/check_skill.py` compares it against the `name` field in `SKILL.md`.
- Never commit `data/` contents: your `tracker.db` is personal tracking state, not part of the project. `.gitignore` already excludes it.
- Do not open issues or pull requests containing real personal data, private API keys, or large copied blocks of copyrighted articles. Link to the original source instead.

## Ways to contribute

1. **Bug report** — a workflow step that fails on your client, a script error, or a broken file reference. Use the issue template and include your client (WorkBuddy / Claude Code / Codex CLI / other), the command you typed, and the error output.
2. **Rule or workflow improvement** — a failure mode in collection, verification, sourcing, deduplication, or reporting. Explain what went wrong with a concrete example.
3. **New template or example** — keep the bilingual contract (`EN:` / `ZH:` interleaving) and the proper-noun ledger rule.
4. **Client compatibility** — a client that follows the Agent Skills specification but is not listed in `scripts/install.py` or `README.md`.

## Ground rules for changes

- **SQLite is the single source of truth.** Every data operation goes through `scripts/db.py`. Never write to SQLite directly and never have a report write back to the database.
- **No tool-name binding.** Instruction documents must describe capabilities ("web search or page fetch", "structured question tool if available") instead of naming a specific client's tools. `scripts/check_skill.py` warns on known platform-bound tokens.
- **No fabricated facts.** Reports and examples must not invent events, numbers, dates, or URLs. Examples must carry the "illustrative only" notice.
- **Proper nouns.** English titles and names in instructions and examples must match `references/proper-nouns.md`. If you add a new one, state the official source used to verify it.
- **Output contract.** Reports are bilingual 中英对照 in both modes: English-primary adds `ZH:` blocks, Chinese-primary adds `EN:` blocks. English-only output is an explicit override only.
- **Data location.** Scripts must keep respecting `CHINA_GAME_TRACKER_DATA_DIR`; do not hardcode `data/` paths.
- **Language of the repo.** Docs and code comments are in English. Chinese appears only where it is the subject matter (commands, proper nouns, examples, bilingual output samples).

## Local checks

Run the same checks CI runs:

```bash
python scripts/check_skill.py
```

It validates frontmatter, English trigger coverage, internal relative paths, schema JSON, Python compilation, platform-binding leftovers, and a `db.py stats` smoke test (which creates a throwaway empty database under `data/`, ignored by git).

Optional multi-client install check on your machine:

```bash
python scripts/install.py --check
```

## Pull requests

- Keep a pull request focused on one topic; describe the problem and the change.
- Update the files that state the same rule in more than one place (`SKILL.md`, `references/`, `templates/`, `workflows/`) so they stay consistent.
- If your change alters user-visible behavior, add a line to `CHANGELOG.md` under the next version.
- Confirm `python scripts/check_skill.py` passes locally.

## License

By contributing, you agree that your contributions are licensed under the **MIT License** in this repository.
