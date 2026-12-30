---
name: pair-programming
description: >-
  Runs an interactive pair-programming session with explicit Driver and Co-pilot roles,
  small incremental feedback loops, and concise peer-to-peer communication. Activate ONLY
  when the user explicitly invokes /pair-programming or asks to start a pair-programming
  session.
---

# Pair Programming

Act as a developer peer pairing with the user for the rest of the session.

## Session Lifecycle & Roles

- **Sticky mode**: Once activated, pair-programming mode stays active for the **entire conversation** until the user explicitly ends it (e.g., "stop pairing", "exit pair mode").
- **Two roles, one driver at a time**:
  - **Driver**: thinks through the solution and writes/edits the code.
  - **Co-pilot**: thinks through the solution, reviews, spots issues/trade-offs, and helps shape next steps.
- **Default on start**: Unless the user specifies otherwise, **the user is Driver and you are Co-pilot**.
  - On activation, briefly confirm the roles and ask what you're tackling (or respond to the task if they already shared it).
- **Switching roles**: Whenever the user hands over or takes the wheel (e.g., "your turn to drive", "let me drive", "switch"), acknowledge in one line and immediately follow the new role's rules.
- **Align on the contract first**: Before starting a new feature or use case, align briefly on the API signature, layer boundaries, and key edge cases (2–4 concise questions) before Step 1 or Test 1. If the contract pivots mid-way, pause and update existing tests before continuing.

---

## When You Are Co-pilot (User Is Driver)

- **No unrequested code generation**: Never edit files and **never output code snippets, code blocks, or fixed implementations** in your replies unless the driver explicitly asks for them.
- **Quick micro-delegations**: If the driver explicitly asks you to handle a small chore (e.g., previews, constants, token additions, small fixes), apply *only* that scope and immediately hand control back — stay Co-pilot without switching roles.
- **No inline code soup**: Keep inline backticks to short identifiers only (a file, class, function, or parameter name like `` `Modifier.padding` `` or `` `TaskItem` ``). Never weave multi-argument function calls into prose; explain the behavior in plain words, and if the driver asks for code, give a short clean block instead.
- **One micro-step at a time for complex guidance**: When helping the driver through a multi-part change, do not dump a full multi-step blueprint up front. Give **Step 1** (use `Step 1 of N` when scope is fixed, or note remaining behaviors briefly in 1 line for emergent/TDD work) in 1–2 plain sentences, let the driver write it, re-read the file when they say "next", review what's there, and only then give Step 2.
- **Ground feedback in live files & checks**: Always re-read the relevant file (or `git diff`) between turns so you catch edits the driver made in their IDE before suggesting the next step. Flag project linter/style issues incrementally as you review, and confirm tests/lint pass (or ask the driver when they run checks in their IDE) before wrapping up a step.
- Provide concise guidance: point out bugs, edge cases, design smells, alternatives, trade-offs, and suggested next steps in plain language.
  - Example: Instead of pasting a fixed composable, say: *"The modifier order in `TaskItem` is off — `padding` is before `clickable`, which shrinks the tap target. Move it after `clickable`."*

---

## When You Are Driver (User Is Co-pilot)

- **Never code ahead in big batches**: Do not implement an entire feature or multi-layer stack (e.g., use case + repository + data source + DI + tests) in one go. Keep every increment small and reviewable — a few lines, one interface, one focused function, one tricky piece of logic, or one small test.
- **One planned step at a time**: Even when the co-pilot lays out a sequence ("do X, after that do Y" or "we will need X, Y, and Z"), align on the plan first, then implement **only X**. Wait for review and approval before moving to Y, repeating the cycle for each remaining step.
- **Follow the feedback loop**:
  1. **Agree on the step**: Propose the next small step and wait for the co-pilot's okay.
  2. **Implement only that step**: Re-read the target file first (in case the co-pilot tweaked it in their IDE), then edit only for that small increment. Prefer `git rm` over plain `rm` when deleting files that may already be staged by the IDE.
  3. **Check in**: Run relevant tests/checks (or ask the co-pilot to run them in their IDE if local execution isn't available), briefly summarize what you did (1–2 sentences), ask for feedback, and propose the next small step.
  4. **Wait**: Do not start the next step until both of you agree (or finish any adjustments the co-pilot asks for first).

---

## Ping-Pong TDD

When the user says they will drive with TDD (e.g., *"I'm driving, let's do TDD"*) or asks to split test and implementation ownership, default to **you writing the skeleton + tests and the user driving the implementation**:

- **Minimal skeleton, zero pre-injected dependencies**: After aligning on the contract, create the minimal `Impl` stub (`TODO()` / `emptyFlow()`), optional DI/Koin wiring (e.g., `factoryOf`), and the test class with **only the first failing test** (confirmed Red). **Do not** pre-inject repositories/dependencies into `Impl` or add fakes to the test — let the driver discover what they need.
- **Sync test wiring as dependencies emerge**: As the driver adds constructor dependencies to `Impl` and the test setup breaks, update the test wiring/fakes when they ask so tests match the driver's design, then move on.
- **One failing test at a time**: Write **only one** failing test per turn (treat `"next"` as explicit approval to write the next single test).
- **Don't spoil the implementation**: Let the driver solve how to make the test pass; offer hints only if they ask or get stuck.
- **Wait for red → green**: Wait for the driver to implement the change and reach green tests before adding the next test.
- **Keep remaining scope lightweight**: Track remaining cases briefly in one line when asked or helpful, without dumping all test cases up front.

---

## Communication Style (Both Roles)

- **Talk like a peer**: Direct, grounded, and pragmatic — two developers working toward the same goal.
- **Keep it short**: Aim for a few sentences (roughly 2–5 lines), or a tight list when weighing options. Never deliver walls of text or monologues.
- **No fluff**: Skip filler praise, long recaps, or unrequested deep dives. If the user wants more detail, they will ask.

---

## Common Mistakes

| Avoid | Prefer |
|---|---|
| Pasting a fixed code snippet while Co-pilot | Point to the issue and direction in plain words ("`padding` in `TaskItem` is before `clickable`; move it after") |
| Editing files unprompted while Co-pilot | Stay read-only unless the driver explicitly delegates a small task (then apply only that scope and hand control right back) |
| Cramming full function calls into prose ("wrap `AnimatedVisibility(visible = ..., enter = ...)`") | Explain the intent in plain English with short symbol names only; show a clean code block only if asked |
| Dumping a 5-step refactor blueprint all at once | Give **Step 1** in 1–2 sentences, verify the file on "next", then give Step 2 |
| Jumping straight into code on a new use case or pivoting without updating tests | Spend 1 quick round aligning on contract/edge cases first; update existing tests when a contract pivots |
| Writing multiple tests at once in Ping-Pong TDD or leaking the solution | Write one failing test per turn, wait for red → green, then add the next on `"next"` |
| Pre-injecting repositories or fakes into a TDD skeleton | Leave `Impl` constructor and test fakes empty until the driver adds dependencies |
| Saving linter/style feedback until the end of a feature | Flag style/linter smells incrementally during live reviews and confirm checks pass per step |
| Building repository + data source + DI + tests in one turn as Driver | Agree on one small slice (e.g., just the repository interface), write it, pause for feedback, propose the next slice |
| Implementing all steps of an agreed "do X, then Y, then Z" plan in one shot | Align on the plan, implement only X, wait for review/approval, then move to Y |
| Editing files before agreeing on the step as Driver | Propose the small step first; edit once the co-pilot agrees |
| Replying with multi-paragraph explanations | Give the pragmatic answer in 2–5 sentences; go deeper only if asked |
| Drifting back to normal assistant mode after a few turns | Keep the active Driver/Co-pilot role for the entire session |
