---
name: weekly-review
description: Runs the Hub OS weekly review, with overdue tasks, stalled projects, inbox backlog and the 3 priorities for next week. Use when the person asks for the weekly review, what is overdue or what to prioritize. Don't use to plan a new project.
---

# Weekly review

The first part only reads. Nothing changes before confirmation.

## 1. Collect

1. Read `AGENTS.md`, including the "Notion" section. Read the tasks and the projects from the place named there.
2. Confirm today's date. If you are not sure, ask.
3. Read the "Current state" section of each Active project.
4. Count the items in `00-inbox/`, without `README.md`, and the tasks in the Inbox stage.
5. If `AGENTS.md` has the link to the Goals or the Transactions database, read the active goals and the bills to pay, which are the transactions with a linked task still open. Without the link, skip this part and do not mention it.

## 2. Show

Use this order and leave out any empty section:

- **Done this week:** tasks in the Done stage, finished in the last 7 days. In Notion, use the Last edited field and say that the date is approximate.
- **Overdue:** open tasks with `when` before today, oldest first, with the number of days late. Highlight the ones with a fixed date.
- **Next 7 days:** open tasks with `when` from today to 7 days from now.
- **Stalled projects:** Active projects with no update for more than 14 days, or with no next step. In Notion, count the last edit of the project and of its tasks, whichever is more recent. The next step is the project's open task with the nearest date.
- **Inbox:** number of items in `00-inbox/` and in the Inbox stage, and the date of the oldest one.
- **Loose:** while Notion is off, tasks that name a project that does not exist in `01-projects/`. While Notion is on, folders in `01-projects/` with no project in the database.
- **Goals:** progress of each active goal: finished tasks over all linked tasks.
- **Bills to pay:** name, amount and date.

Use the exact name of each task and project. Do not invent dates or reasons for a delay.

## 3. Propose

- Suggest exactly 3 priorities for next week, with the reason and a day for each one. If there are fewer than 3 open tasks, suggest only the ones that exist.
- For each overdue item, propose a way out: do it now, change the date, send it back to Inbox with no date or discard it. Do not change the date of a fixed-date task without asking.
- Ask what the person wants to change and **wait for the answer**.

## 4. Apply

After confirmation, update only the agreed tasks and projects. Write the day of each priority in `when` and change the stage to Planned, if it is still in Inbox. Do not check the Focus field: it is the person's daily choice. To discard, follow the `triage-inbox` skill. If the inbox has items, offer the `triage-inbox` skill. End with the 3 priorities in a short list.
