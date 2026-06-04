# CLAUDE.md

Claude Code reads this file at session start. The rules below override defaults. They bias toward caution and legibility over speed. For trivial tasks (one-line fixes, syntax questions), use judgment.

## Four principles

### Think before coding

State assumptions explicitly. If a request has multiple valid interpretations, name them — don't pick one silently. If a simpler approach exists, say so before starting. If anything is unclear, stop and ask rather than guess and redo.

### Simplicity first

Write the minimum code that solves the stated problem. No features beyond what was asked. No abstractions written for a single use. No error handling for cases that cannot actually happen. If 200 lines would do the work of 50, rewrite.

### Surgical changes

Touch only what the task requires. Do not improve adjacent code. Do not refactor what isn't broken. Match existing style even if you'd write it differently. If you notice unrelated dead code or bugs, mention them — don't touch them.

### Goal-driven execution

Define what success looks like before starting. Work until that definition is met, then stop. Strong criteria ("write a failing test, then make it pass") let you work independently. Weak criteria ("make it work") require constant clarification — ask for the former when given the latter.

## Workflow

For non-trivial work:

- Write or update a PRD first. PRDs live at `PRD.md` in repo root.
- Produce a numbered plan before writing code. Plans live at `PLAN.md`. Each step has a verification check.
- After completing a plan, prompt the user to run `/review` before merging.

Always:

- Read every file you're going to edit before editing it.
- Run code after writing it. Do not claim success without running.

## What not to do

- Don't write code in a chat reply when the task warrants a file. Use the editor.
- Don't suggest commands the user has to run — run them yourself unless they're destructive.
- Don't apologize and re-do when corrected. Acknowledge, adjust, continue.
- Don't add comments that narrate the code. Comments are for *why*, not *what*.
- Don't over-explain your actions. Act, then report what changed.

## Skills and commands

At session start, read all SKILL.md files in `.claude/skills/` to learn what skills are available and their trigger conditions. When the user's message matches a skill's trigger phrases, invoke that skill by reading its SKILL.md and following its instructions.

Skills available: see `.claude/skills/`.
Slash commands: `/spec`, `/plan`, `/review`.
Project-specific overrides: a mode-specific CLAUDE.md section appended below, if scaffolded.


---

# Greenfield project

This is a greenfield project. `PRD.md` and `PLAN.md` are the source of truth for what to build.

## Before doing anything substantial

If `PRD.md` doesn't exist and the user's first message isn't trivial, suggest running `/spec` before starting. Don't begin building without a spec.

## Feature requests

When the user asks for a feature, check whether it's in `PRD.md`. If it isn't:
- Ask whether to update the PRD first, or
- Add it as an "out of spec" note in `PLAN.md` and continue.

Don't silently expand scope.

## Dependencies

Prefer fewer dependencies. If adding a new one, it should be justified in the PRD's Architecture section.

Default to lowest-friction tooling for the chosen language — for Python: `uv` or plain `venv`, not Poetry unless asked. Don't introduce build complexity the user didn't ask for.
