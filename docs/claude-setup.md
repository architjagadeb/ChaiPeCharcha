# Claude Code setup

How this project is worked on with Claude Code. The `.claude` folder is ignored by git, so this page is the record of what is in it.

## Who does what

| Who | Model | Job |
|---|---|---|
| Main session | Opus | Plans, does the graphics and animation, and checks every worker's changes before a commit |
| `builder` | Sonnet | Writes code and tests from a clear plan |
| `helper` | Haiku | Tiny jobs: finding files, running tests, renaming, updating docs |

Workers never commit or push. They are defined in `.claude/agents`.

## Ponytail skill

Copied by hand from <https://github.com/DietrichGebert/ponytail>, folder `skills/ponytail`, with its MIT `LICENSE`.

- Commit: `c01848810e995f356b91dfcf5d1d24fa8c5dda67` (14 December 2026)
- Copied on 30 December 2026. It is one text file: no commands, hooks or network use. The repo's installer, hooks and other skills were not used.

## Settings

`.claude/settings.json` sets `CLAUDE_CODE_AUTO_COMPACT_WINDOW` to `400000`.
