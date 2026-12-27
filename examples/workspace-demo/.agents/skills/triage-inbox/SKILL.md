---
name: triage-inbox
description: Decides where each Hub OS inbox item goes, in the 00-inbox folder and in the Inbox stage of the tasks (dated task, project, area, resource, archive or discard), and applies it after confirmation. Use when the person asks to organize, clean up or triage the inbox. Don't use to save a new idea.
---

# Triage inbox

1. Read `AGENTS.md`, including the "Notion" section, to know where tasks and projects live.
2. Read the items in both places: the files in `00-inbox/`, except `README.md`, and the tasks in the Inbox stage. If there are none, say so and stop.
3. Look at the projects and the other open tasks, to avoid duplicates.
4. Pick a destination for each item:

| Question | Destination |
|---|---|
| Is it a single action with a day to do it? | Planned task |
| Is it a single action with no date? | Task in Inbox |
| Does it need several steps and have an end? | New project (`plan-project` skill) |
| Is it part of an existing project? | That project |
| Is it an ongoing matter? | `02-areas/` |
| Is it only for reference? | `03-resources/` |
| Is it past or no longer relevant? | File: `04-archive/`. Task: discard |

5. Show the proposal in a table: item, destination, reason in a few words. For each task, include the date and the project. Suggest a date only from what the item says; if it says nothing, ask. Mark doubtful items with "?".
6. **Stop and wait for confirmation.** Do not move, change or delete anything before it.
7. Apply only what was confirmed, one item at a time, as described below.

## Apply: file in `00-inbox/`

1. If the destination is a folder, move the file itself there, with `hub-os inbox move FILE --to FOLDER`, without making a copy.
2. In the other cases, move the file first, then write the task (`hub-os task add`, while Notion is off) or the note (`hub-os note add`). If the item became a task or went into something that already exists, move the original to `04-archive/inbox/`, with `hub-os inbox move FILE`, so the text is not lost.
3. If the move fails or is denied, write nothing for that item: say so and stop. That way it is never duplicated.
4. If a file with the same name already exists at the destination, do not overwrite it: say so and ask.
5. Delete only if the person asks.

## Apply: task in Inbox

- **Planned:** in the same task, fill in `when` and the project and change the stage. Do not create another one. In `tasks.md`, use `hub-os task plan`, with `--rename` if the title repeats the date.
- **Area or resource:** write the text in the folder, with `hub-os note add`, read the answer, and only then discard the task.
- **Discard:** in Notion, move the task to the trash; in `tasks.md`, use `hub-os task discard`. If you cannot, say so and leave it as it is. Never mark as Done something that was not done.

## Check

Before answering, read `00-inbox/` (`hub-os inbox list`) and the tasks (`hub-os task list` or Notion) again. Each confirmed item must be only at its destination, and each original you moved must exist in `04-archive/inbox/`. Fix what is missing and count only what you saw.

End with the count: how many items left, where they went and how many stayed.
