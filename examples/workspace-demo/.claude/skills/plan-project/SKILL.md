---
name: plan-project
description: Turns a goal into a Hub OS project with a definition of done, steps, dates and first tasks. Use when the person wants to plan something with several steps and an end. Don't use for a single task or for the weekly review.
---

# Plan project

1. Read `AGENTS.md`, including the "Notion" section, to know where projects and tasks live.
2. Check whether a similar project already exists in `01-projects/` or, while Notion is on, in the Projects database. If so, show it and ask whether it is the same one.
3. If any of these is missing, ask for all of them in a single message:
   - final or desired date;
   - time available per week;
   - limits: money, tools, people;
   - how to know it is finished.
4. Show the plan before writing it. Use 3 to 7 steps, each with a result that can be checked. If the date does not fit the available time, say so and propose a cut.
5. After confirmation, write the project in one place only:
   - **Notion off:** create `01-projects/project-name.md` with the template below. If the file already exists, do not overwrite it: say so and ask.
   - **Notion on:** create a page in the Projects database, with Status set to Active and the definition of done in Expected outcome. Inside the page, use the Notion template. Create `01-projects/project-name/` only if there are files to keep, and note the path in the page.

File template:

```markdown
# Project name

## Current state

- Updated on: YYYY-MM-DD
- Status: Active
- Done: plan created
- Open: nothing
- Next step: ...

## Goal

- Goal: ...
- Finished when: ...
- Final date: YYYY-MM-DD

## Steps

| # | Step | Due | Status |
|---|---|---|---|
| 1 | ... | YYYY-MM-DD | pending |

## Risks and questions

- ...
```

Notion template: the same sections, without the title, but with only these three lines in "Current state". Status and Next step are already database fields; do not repeat them in the text.

```markdown
## Current state

- Updated on: YYYY-MM-DD
- Done: plan created
- Open: nothing
```

6. Create tasks only for this week's next steps, 3 at most, linked to the project. With a date, the stage is Planned; without one, Inbox. The other steps stay in the project plan.

If a write fails, say what was created and what is missing. End with the project path or link and the next step.
