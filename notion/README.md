# Use Notion for your tasks and projects

[Português](README.pt-BR.md)

With this setup, your AI reads and writes tasks and projects in Notion. The folders keep only files and long texts.

> Want a head start? Duplicate the [free Hub OS template](https://silent-numeric-5d1.notion.site/Hub-OS-4433b74b380981ea8331d08b4cd37b90): it already has the Tasks and Projects databases. Or create the two databases below.

## 1. Create the databases

Create a page with two databases, using these names and options.

**Projects**

| Property | Type | Options |
|---|---|---|
| Project | Title | |
| Status | Status | Active, Paused, Closed |
| Expected outcome | Text | |
| Last edited | Last edited time | |

**Tasks**

| Property | Type | Options |
|---|---|---|
| Task | Title | |
| Stage | Status | Inbox, Planned, Doing, Done |
| When | Date | |
| Fixed date | Checkbox | |
| Focus | Checkbox | |
| Project | Relation | Projects |
| Last edited | Last edited time | |

In Tasks, also create a table view with no filter called "All". On some plans, Notion limits the queries an AI can make; when the limit is reached, the AI can still read through that view.

The weekly review uses Last edited to find what was done and what has stalled. Notion fills in this field by itself.

## 2. Connect your AI

Notion's official MCP (Model Context Protocol) server is `https://mcp.notion.com/mcp`.

- **Claude Code:** run the command below, then `/mcp` inside Claude Code to sign in.

  ```bash
  claude mcp add --transport http notion https://mcp.notion.com/mcp
  ```

- **Codex:** add this to `~/.codex/config.toml`, then run `codex mcp login notion`.

  ```toml
  [mcp_servers.notion]
  url = "https://mcp.notion.com/mcp"
  ```

- **Other tools:** see [Notion's guide](https://developers.notion.com/guides/mcp/get-started-with-mcp).

The connection can read and change everything you can access in that Notion workspace. The rule that limits the AI to the databases you name is an instruction in `AGENTS.md`, not a technical lock.

## 3. Turn it on

In `AGENTS.md`, fill in the "Notion" section:

```markdown
- State: on
- Tasks database: <link to Tasks>
- Projects database: <link to Projects>
- Goals database (optional): <link to Goals>
- Transactions database (optional): <link to Transactions>
```

The last two are optional. With them, the weekly review also shows your active goals and the bills to pay.

If you already have tasks in `tasks.md` or projects in `01-projects/`, ask your AI to move them and to show the list first.

## 4. Test

1. Ask: "create a test task in Notion".
2. Open a new conversation and ask: "what is still open?".
3. Ask it to finish the test task and check the stage in Notion.
