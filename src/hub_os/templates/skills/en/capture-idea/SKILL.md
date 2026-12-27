---
name: capture-idea
description: Saves an idea, a reminder or a link to the Hub OS inbox without interrupting the work. Use when the person says "note this", "capture this", "remember this" or sends something loose to keep. Don't use to plan a project or to organize the inbox.
---

# Capture idea

Save it fast. Do not plan, research or triage now.

1. If the person did not say what to save, ask. Otherwise, ask nothing.
2. Check the Notion state in `AGENTS.md`.
3. Split the items: each idea is saved on its own.
4. Keep dates, names, amounts and links exactly as given. Do not fill in what the person did not say.
5. If the item has a password, a key or an ID number, leave that part out and say so.
6. Save it in the right place:

| Notion | Item | Where to save |
|---|---|---|
| Off | Any | File in `00-inbox/` |
| On | Idea, reminder or link | New task in the Tasks database |
| On | File or text longer than one paragraph | File in `00-inbox/` |

## File

Create `00-inbox/YYYY-MM-DD-subject.md`, with today's date and the subject in a few words. If the name already exists, append `-2`, `-3` and so on. Never overwrite.

```markdown
# Subject in one line

- Captured on: YYYY-MM-DD
- Source: conversation, link or file

The person's text, in their own words.
```

## Task in Notion

- Use the subject as the title and the Inbox stage, even if the item has a date.
- Fill in When only if the person named the day.
- Put the person's text inside the page, in their own words.
- If the connection fails, say so and offer to save it in `00-inbox/`.

Answer in one line, with the file path or the task link. If the item is due in the next 7 days, say so in the same answer.
