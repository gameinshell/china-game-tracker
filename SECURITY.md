# Security Policy

## Reporting a vulnerability

Please do not open a public issue for security problems. Use GitHub's private **Report a vulnerability** (Security Advisories) on this repository, or contact the maintainer at the email shown on the GitHub profile. Include the affected script, steps to reproduce, and the impact you expect.

This project is a local skill: it has no server component, no accounts, and no credentials of its own. The main things to watch for are:

- A script reading, writing, or deleting files outside the skill directory or `CHINA_GAME_TRACKER_DATA_DIR`.
- Unsafe handling of retrieved web content or search results (prompt injection in scraped text, command injection via shell arguments).
- Accidental exposure of local data (`data/tracker.db`, exported JSON) in logs, issues, or commits.

## Scope

Out of scope: vulnerabilities in the AI client that runs the skill, in third-party websites cited as sources, or in Steam's public endpoints. Report those to the relevant vendor.

## Supported versions

The latest commit on `main` is the supported version. There are no maintained release branches.
