---
name: split-commit
description: >-
  Splits uncommitted changes that span multiple layers, files, or responsibilities
  into an ordered stack of single-responsibility commits using gh-stack (one commit
  per escodro/<description> branch). Proposes the split with /write-commit-message
  drafts, verifies each commit compiles and passes CI checks in isolation, waits for
  approval before committing, and never pushes without permission. Use when the user
  invokes /split-commit or asks to split uncommitted work into multiple commits or
  stacked PRs.
---

# Split Commit

Split uncommitted changes across multiple layers or responsibilities into a clean, ordered GitHub stack where every branch has one single-responsibility commit that builds and passes CI checks on its own.

> Use `gh stack` directly in shell commands — non-interactive shells do not expand aliases like `gs`.

## Workflow Overview

This skill has **three gated phases**:

1. **Analyze & Propose** — read-only. Inspect changes, stack state, and CI checks; design the stack; draft commit messages; **wait for explicit approval**.
2. **Commit & Verify** — after approval. Create one `escodro/<small-description>` branch per commit using `gh stack`, commit each layer, and verify every commit **in isolation**.
3. **Submit** — only after explicit permission to push. Run `gh stack submit --auto` to push and open **draft** PRs.

---

## Phase 1: Analyze & Propose (Read-Only)

Do **not** create branches, stage/commit files, modify code, or push in this phase.

1. **Inspect git state**:
   - Run `git status --short`, `git diff`, and `git diff --staged`.
   - Read any untracked files that belong to the change set.
   - Check for pre-existing stashes (`git stash list`) so Phase 2 never touches them.
   - Check `git remote` and `git config --get remote.pushDefault` so later `gh stack` commands include `--remote <name>` whenever multiple remotes exist and no default push remote is configured.
2. **Check stack state**:
   - Run `gh stack view --json < /dev/null`.
   - Exit code `0`: already in a stack — record `currentBranch`, `trunk`, the top branch, whether the top branch is already an unpopulated branch (`head` absent), and whether lower branches have `"isMerged": true`.
   - Exit code `2`: not in a stack (`gh stack init` will be used for the first layer).
   - Note any other non-zero exit code and resolve/report before proceeding.
3. **Inspect repo CI checks**:
   - Check workflow files (e.g., `.github/workflows/*.yml`) and build configuration to identify the exact checks CI enforces — compilation, static analysis (e.g., `detekt`), formatting (e.g., `ktlintCheck`), and unit/integration tests.
4. **Design the layers (bottom to top)**:
   - Group changes by **single responsibility**, ordered from foundational layers at the bottom to dependent layers at the top (e.g., build/config → domain/data → UI/feature → tests/docs, or whatever fits the actual diff).
   - Keep tightly coupled changes together when splitting them would break compilation or tests.
   - Every layer must be independently valid: no layer may reference symbols, resources, or behavior introduced only in a higher layer.
   - Prefer file-level splits. If a single file mixes unrelated responsibilities, plan a hunk-level split using a non-interactive patch (`git apply --cached`) — never rely on interactive `git add -p`.
   - Separate any intentionally uncommitted WIP (partial splits) or temporary local debug toggles/flags so they are kept out of the stack or reset only after approval.
   - Name every branch `escodro/<small-description>` using concise lowercase kebab-case describing that layer's concern (e.g., `escodro/task-repository`, `escodro/task-list-ui`).
5. **Draft commit messages with `write-commit-message`**:
   - Read [write-commit-message](../write-commit-message/SKILL.md) and follow all of its voice, length, format, and no-attribution rules.
   - For each layer, run its draft (without an emoji) through the formatter script:
     ```bash
     python3 /Users/igorescodro/.gemini/antigravity-cli/skills/write-commit-message/scripts/format_commit.py --random-emoji <<'EOF'
     <title without emoji>

     <body>
     EOF
     ```
   - Omit `--markdown` when producing raw commit messages for `git commit` (so backticks stay unescaped and lines have no trailing spaces).
   - Because `git log` hasn't changed yet during Phase 1, ensure no two proposed commits in the same stack share the same emoji (re-run the script for any collision).
   - **Never** add `Co-Authored-By` or any AI/agent attribution.
6. **Present the proposal and stop for approval**:
   - Stack action: `gh stack init` (new stack) or `gh stack add` (extending the current stack from its top branch).
   - Ordered layers from bottom (merges first) to top (merges last), separated by horizontal rules (`---`). Format every layer cleanly as:
     ```markdown
     ### Layer N - `<escodro/small-description>`

     <emoji + title>

     <72-char wrapped body>

     **Files** (note if hunk-split):
     - <included files>

     ---
     ```
   - Omit any extra "why it belongs in its own layer" rationale — the commit message itself must make each layer's scope and purpose clear.
   - If any dirty files are **kept uncommitted** (partial split) or **discarded** (e.g., temporary local feature-gate/debug toggles), list them explicitly before asking for approval.
   - List the verification command(s) that will be run against each commit in isolation.
   - Ask for explicit approval to proceed with committing and verifying.

---

## Phase 2: Commit & Verify (After Approval)

Only start this phase once the user approves the split (including any edits they requested).

1. **Prepare stack position & index**:
   - **No current stack**: the first layer will run `gh stack init escodro/<first> < /dev/null`. (If `rerere.enabled` isn't set, `git config rerere.enabled true` avoids an interactive prompt.)
   - **Already in a stack**: make sure you are on the top branch first — `gh stack add` fails anywhere else with exit code `5`. Run `gh stack top < /dev/null` if not already on top.
     - If the top branch already exists with no commits (`head` absent in `gh stack view --json`), commit the first new layer directly to it instead of calling `gh stack add`.
     - If lower branches report `"isMerged": true`, run `gh stack sync --remote <name> < /dev/null` (or `--prune` if approved) before submitting so local `trunk` fast-forwards and unmerged layers rebase onto it cleanly.
   - **Pre-staged changes**: if `git diff --cached` is non-empty (e.g., `AM` files in `git status`), run `git reset` before isolating layers so stale staged files do not slip into the wrong commit.
2. **Process one layer at a time (bottom to top)**:
   - **Prefer standalone, prefix-matchable commands**: Run `git`, `gh stack`, and build/test commands as separate calls rather than chaining them with `&&` or using `$(...)` substitutions, so "always allow" approvals generalize cleanly by binary and subcommand.
   - **Create or reuse the branch**:
     - First layer with no existing stack: `gh stack init escodro/<small-description> < /dev/null`
     - Existing unpopulated top branch (`head` absent): stay on that branch.
     - Every subsequent layer (or any new layer above a populated top branch): `gh stack add escodro/<small-description> < /dev/null`
     - Do **not** pass `-Am` — uncommitted changes intentionally carry over so you can isolate only the current layer.
   - **Isolate and verify this layer before committing**:
     - Check whether remaining uncommitted changes belong to later layers (`git status --porcelain`).
     - For file-level splits, isolate later layers' files **without risking pre-existing user stashes** by stashing only those paths (`git stash push --include-untracked -m "split-commit-wip-<branch>" -- <later-paths>`) and recording `git rev-parse --verify refs/stash`.
     - Run the CI checks (compile, `detekt`, `ktlint`, tests, etc.) before committing so failing checks never require `--amend`.
     - (If a file was hunk-split and adjacent edits make `stash push/pop` risky, stage only this layer via `git apply --cached <patch>`, commit, and verify in a temporary detached `git worktree add --detach <tmp-path> HEAD`, then clean up with `git worktree remove <tmp-path>`.)
   - **If any check fails**:
     - **Stop immediately** — do not continue to later layers or silently edit code.
     - Ensure any stashed WIP changes are safely restored (or clearly report the exact stash name/ref if restoration conflicts).
     - Report the failing branch/commit, exact command, and error summary.
     - Propose either a minimal fix (wait for approval before editing code) or a split adjustment.
   - **Stage and commit with the exact approved message** (do not re-roll emojis after approval):
     - Re-check `git status --short` after checks complete; clean up or exclude any untracked files generated by tests/builds before staging.
     - Stage only this layer (`git add -- <path1> <path2> ...` / `git rm` / `git apply --cached <patch>`, or `git add -A` only once `git status --short` shows exclusively this layer's files).
     - Confirm with `git diff --cached --stat` that nothing from later layers or test artifacts slipped in.
     - Commit with `git commit -F <tmp-msg-file>` (or `git commit -m ...`), avoiding heredocs/chaining if prefix-based "always allow" matching is desired:
       ```bash
       git commit -F /tmp/commit_msg.txt
       ```
   - **Restore remaining changes**:
     - If you stashed later layers for this step, run `git stash pop` only after verifying `git stash list` top entry matches `split-commit-wip-<branch>`.
3. **Final local report (before pushing)**:
   - Confirm `git status --short` is clean.
   - Show the stack layout via `gh stack view --json` (summarize cleanly as `(trunk) <- escodro/... <- escodro/...`).
   - Show each branch, commit title, and the checks that passed on it.
   - **Stop before pushing.** Ask the user for permission to push and open draft PRs with `gh stack submit --auto`.

---

## Phase 3: Submit (Only After Explicit Permission)

Do **not** run `git push`, `gh stack push`, or `gh stack submit` until the user explicitly permits it.

1. **Multiple remotes & clean tree check**: If the repository has more than one remote and `remote.pushDefault` is unset, pass `--remote <name>`. If lower PRs were merged while setting up the stack, run `gh stack sync --remote <name> < /dev/null` first so branches rebase onto updated `trunk`. If out-of-scope WIP remains uncommitted from a partial split, stash it before submitting and restore it afterward.
2. **Submit as draft PRs**:
   ```bash
   gh stack submit --auto < /dev/null
   ```
   - Redirect `< /dev/null` on `gh stack` commands in agent shells so PTY detection never blocks on interactive prompts (such as `? Prune 1 merged branch?`).
   - `--auto` pushes every branch in the stack atomically, creates draft PRs using each branch's single commit title and body, and links them as a GitHub stack.
   - Never pass `--open` unless the user explicitly asks for ready-for-review PRs.
3. **Confirm and report**:
   - Run `gh stack view --json < /dev/null` and share the created draft PR URLs in bottom-to-top order.

---

## Common Mistakes

| Avoid | Prefer |
|---|---|
| Running `gs` in a shell command | Run `gh stack` directly (non-interactive shells don't load shell aliases) |
| Chaining `git`, `gh stack`, or build commands with `&&` / `$(...)` | Run each command standalone so prefix-based "always allow" rules stick |
| Sweeping test-generated untracked files via `git add -A` | Check `git status --short` after tests, clean generated artifacts, and stage exact layer paths |
| Committing temporary debug flags or submitting with dirty partial WIP | Call out discarded/uncommitted WIP in Phase 1 and stash remaining WIP before `gh stack submit` |
| Including "why separate" bullets in the proposal | Use `Layer N - <branch>`, commit message, files, and `---` separators |
| Running `gh stack submit -- auto` (space typo) | Run `gh stack submit --auto` |
| Running bare `gh stack` or letting a PTY prompt hang | Always pass explicit non-interactive arguments (`init <branch>`, `add <branch>`, `view --json`, `submit --auto`) and `< /dev/null` |
| Adding a new branch when the top branch has no commits yet | Commit directly to an empty top branch (`head` absent in `gh stack view --json`) |
| Putting multiple commits on one branch or mixing unrelated concerns | One single-responsibility commit per `escodro/<small-description>` branch |
| Running checks before isolating later layers (or committing before checks pass) | Isolate remaining changes first (`git reset` if pre-staged, stash later paths or use detached worktree) and verify checks pass before `git commit` |
| Blindly running `git stash pop` without checking if a stash was created | Track the exact stash created by this step so pre-existing user stashes are never popped |
| Using interactive `git add -p` for hunk splits | Apply a targeted patch with `git apply --cached` |
| Calling `gh stack add` from a middle branch | Run `gh stack top` first (otherwise `gh stack add` exits `5`) |
| Writing commit messages manually or re-rolling approved emojis | Follow `write-commit-message` and `format_commit.py --random-emoji` in Phase 1, then commit the exact approved message |
| Adding `Co-Authored-By` or AI attribution | Never include co-author trailers or agent attribution |
| Committing before split approval, or pushing before push approval | Stop at both gates and wait for explicit user approval |
| Passing `--open` to `gh stack submit` | Leave `--open` off so PRs are created as drafts |
