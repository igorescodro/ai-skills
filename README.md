# AI Skills

Custom agent skills I maintain and reuse across machines.

## Skills

- [`pair-programming`](pair-programming/SKILL.md) — Interactive pair-programming mode with explicit Driver and Co-pilot roles, small incremental feedback loops, and optional ping-pong TDD.
- [`split-commit`](split-commit/SKILL.md) — Splits multi-layer uncommitted changes into an ordered `gh-stack` of single-responsibility commits (`escodro/<description>`), verifies each commit in isolation, drafts messages via `write-commit-message`, and opens draft PRs only after approval.
- [`write-commit-message`](write-commit-message/SKILL.md) — Generates concise, pragmatic commit messages from git changes with a random emoji, imperative title, 72-character wrapped body (via [`scripts/format_commit.py`](write-commit-message/scripts/format_commit.py)), and no AI co-authorship.

## Setup

Clone this repo into `~/.gemini/config/skills/` and symlink the skills you want into `~/.gemini/antigravity-cli/skills/`:

```bash
ln -s ~/.gemini/config/skills/pair-programming ~/.gemini/antigravity-cli/skills/pair-programming
ln -s ~/.gemini/config/skills/split-commit ~/.gemini/antigravity-cli/skills/split-commit
ln -s ~/.gemini/config/skills/write-commit-message ~/.gemini/antigravity-cli/skills/write-commit-message
```
