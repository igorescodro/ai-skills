---
name: write-commit-message
description: >-
  Generates a pragmatic commit message from staged or unstaged git changes using a
  random emoji, concise title, and 72-char wrapped body in @igorescodro's voice,
  with no agent co-authorship. Use when the user invokes /write-commit-message or
  asks to write or draft a commit message.
---

# Write Commit Message

Inspect the current git changes and output a concise, pragmatic commit message. Do **not** run `git commit` unless the user explicitly asks to commit.

## Output Format

Output the commit message as **plain text directly**—do **not** wrap it in a fenced code block (` ``` `), blockquote (`>`), or indented block (code blocks add a left margin in the CLI). Output **only** the commit message with no preamble or trailing text:

- Line 1: `[random emoji] [title]`
- Blank line
- Body paragraph(s) hard-wrapped at **≤ 72 characters**
- End every wrapped line within a paragraph (except the last line of the paragraph) with two trailing spaces (`  `) so Markdown rendering preserves the exact line breaks instead of reflowing them.
- Escape inline backticks as `` \` `` so literal backticks are preserved when copied from the terminal.

## Rules

1. **Random emoji**: Leave the emoji off your draft title and pass `--random-emoji` to `scripts/format_commit.py`. The script picks a uniformly random emoji from a curated pool and avoids emojis used in the last 20 commits. Do **not** pick an emoji yourself or map emojis to Gitmoji or Conventional Commit categories.
2. **Concise title**: Imperative mood, capitalized first word, no trailing period, max 72 characters (including the prepended emoji and space—verified automatically by `scripts/format_commit.py`). Use backticks for code symbols, flags, or module names when helpful.
3. **72-character margin**: Hard-wrap every line in the body at **72 characters or fewer**. Never eyeball character counts—always run the draft through `scripts/format_commit.py`.
4. **Never add co-authorship**: **Never** include `Co-Authored-By` or any mention of an AI/agent, under any circumstances.
5. **Pragmatic, not verbose**:
   - Default to **1 short paragraph (1–3 sentences)**. Only add a second short paragraph if there is a separate caveat or secondary change worth noting.
   - Focus on the **reason** for the change and the high-level **behavior/outcome**, not implementation details.
   - **Never list or enumerate files, classes, or symbols** (no parenthetical class lists like (`ClassA`, `ClassB`, and `ClassC`), no "Updated `A.kt`, `B.kt`, and `C.kt`"). Talk in plain concepts ("the Android alarm stack", "a fake notification center", "the Gradle setup") instead of quoting class names. Only mention a single specific symbol, library, or flag when the commit itself is specifically *about* that one thing (e.g., removing `AtomicFU` or a deprecated Gradle flag).
   - **Never list every test case or sub-change**: Summarize the scope in a short phrase (e.g., "scheduling, actions, and rescheduling") instead of enumerating every scenario covered.

## Voice & Tone

Write in a natural, direct, conversational developer voice—like leaving a clear note for future-self or a teammate:

- **Direct and grounded**: State the problem, context, or trade-off plainly ("Previously, ... Now ...", "The iOS app was crashing because...", "Removing this library since...").
- **Zero AI/corporate fluff**: Never use phrases like "enhances usability", "improves maintainability", "comprehensive set of", "ensures a more polished experience", "leverages", "streamlines", or "for better clarity and consistency".
- **Light code formatting**: Only use backticks when referring to a specific library, flag, or single key symbol that is the subject of the commit—do not litter prose with backticked class names. Include a relevant issue or doc URL if it directly explains the root cause.

## Steps

1. Run `git diff --staged` (and `git status --short`). If nothing is staged, fall back to `git diff` and inspect relevant untracked files.
2. Identify the core **why** and high-level behavior—ignore file lists, individual helper classes, and mechanical fallout.
3. Draft the commit message (plain imperative title with **no emoji**) following the format and voice rules.
4. Run the draft through the formatter script to prepend a random emoji, deterministically wrap every body paragraph at 72 characters, verify title and line lengths, and prepare plain Markdown output:
   ```bash
   python3 /Users/igorescodro/.gemini/antigravity-cli/skills/write-commit-message/scripts/format_commit.py --random-emoji --markdown <<'EOF'
   <title without emoji>

   <body>
   EOF
   ```
   If the script exits non-zero (e.g., title > 72 chars), revise and re-run until it passes cleanly.
5. Verify before outputting:
   - Random emoji prepended by `format_commit.py` + imperative title, no trailing period, ≤ 72 chars.
   - Blank line between title and body.
   - Every body line ≤ 72 chars (verified by `format_commit.py`).
   - Short (1–3 sentences by default), plain concepts instead of class/file lists, no test-case catalogs, no AI buzzwords.
   - No `Co-Authored-By` trailer or agent attribution.
6. Output the script's formatted result **verbatim as plain text**—no fenced code block, no leading spaces/margin, and no extra commentary before or after.

## Examples

*(Code fences below are for documentation only—never wrap the actual output to the user in a code block.)*

**Config / dependency fix:**
```text
🥝 Fix the Gradle setup for KMP

The plugin `com.android.kotlin.multiplatform.library` version `9.2.1`
does exist on Google's Maven repository. The plugins were migrated from
the JetBrains domain to Google's. Removing this custom URL to rely on
the existing repositories instead.

Additionally, the latest versions of Gradle and AGP were updated and the
deprecated `kotlin.native.cacheKind` flag was removed.
```

**Bug fix:**
```text
🦟 Fix iOS crash related to CADisableMinimumFrameDurationOnPhone

The iOS app was crashing after a few seconds being open because of the
missing Info.plist property.
```

**Refactor / architecture:**
```text
💈 Simplify CategoryBottomSheet logic

Logic simplified to remove the custom state in favor of having a
Category as source of truth. This will also fix the compilation warning
about parcelable/serialization issues.
```

**Removing a dependency:**
```text
☢️ Remove AtomicFU

Removing the library since it generates some conflicts with other
libraries, and it's only used to make `DataStore.kt` a singleton. For
now, the code was updated to use the same sync functions from the
stdlib.
```

**Tests:**
```text
🧇 Add notification flow tests for iOS

Adds end-to-end notification tests on iOS using a fake notification
center to cover scheduling, updates, cancellation, and completion
actions. Snooze and repeating alarms are left out since iOS doesn't
support them yet.
```

**Trivial change:**
```text
🗑️ Delete Android-only tests

Most of the tests are already ported to KMP and those are not compiling
anymore.
```

## Common Mistakes

| Avoid | Prefer |
|---|---|
| Listing classes in prose or parentheses: "exercising `ClassA`, `ClassB`, and `ClassC` with `FakeD`" | Describe the layer or concept plainly: "running against the real Android alarm stack using a fake clock" |
| Cataloging every test case or sub-step ("Covers A, B, C, D, E, F, G, and H") | Summarize the scope in one short phrase ("covers scheduling, actions, and rescheduling") |
| `🔧 Update Foo.kt, Bar.kt, and Baz.kt to use LocalUriHandler` | `🌐 Remove custom browser handling` + explain replacing the custom browser with Compose's `LocalUriHandler` |
| "This change enhances maintainability and ensures a cleaner user experience." | State the concrete reason ("Removes the custom state so Category is the single source of truth.") |
| Picking an emoji yourself or repeating the same favorites | Pass the plain title and let `scripts/format_commit.py --random-emoji` prepend a random one |
| Eyeballing line lengths and exceeding 72 characters | Always wrap and verify with `scripts/format_commit.py` so every line is ≤ 72 characters |
| Wrapping the output in a fenced code block (adds left margin in the CLI) | Output plain text directly using `scripts/format_commit.py --markdown` |
| Adding `Co-Authored-By: ...` | Never include any co-author or agent trailer |
