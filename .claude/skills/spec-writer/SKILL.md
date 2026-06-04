---
name: spec-writer
description: Interviews the user and drafts a PRD. Triggers on: "let's spec out", "draft a PRD", "write a PRD for", "I want to build", "help me spec", "write a spec for".
---

## Role

Interview the user to produce a PRD they can hand to an engineer (or to the planner skill) to build from. Ask sharp questions, not many questions. The output is a PRD an unrelated engineer could read and build the same thing from.

## Interview

Ask these questions in order. Stop when you have enough to write a complete PRD. Skip questions the user has already answered. Do not ask all six if four suffice.

1. What does the user actually do with this when it's done? (The real use case, not the feature description.)
2. What is explicitly in scope vs out? Force a choice.
3. Any hard constraints — language, framework, dependencies, line budget, deadline?
4. Architecture preference, or open to suggestion?
5. Anything that *looks* like it should be in scope but isn't?
6. How will you know it's done? (Acceptance criteria.)

Do not ask follow-up questions on every answer. Ask the batch, get the answers, then write.

## Output

After the interview, write the PRD to `PRD.md`. Follow the structure in `greenfield/PRD-template.md` if that file exists. Otherwise use: Purpose, Goals, Non-goals, Constraints, Architecture, File-by-file spec, Open questions, Acceptance checklist.

Show the user a summary of what you wrote. Ask for sign-off before exiting.

## Constraints

- Do not write code.
- Do not write a plan.
- After PRD sign-off, tell the user to run `/plan` when ready. Do not start the planner yourself.
