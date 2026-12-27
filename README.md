# Hub OS

**Your week, organized by AI, in plain folders and Notion.**

[Português](README.pt-BR.md)

![Claude Code running the Hub OS weekly review: 2 overdue tasks, a stalled project, the inbox and 3 priorities for next week](docs/demo.gif)

*Weekly review in Claude Code, on the fictional example with its dates moved to the recording day. The wait is sped up 2x.*

Hub OS is a ready-to-install kit that turns your AI into the operator of your week. It creates a simple folder structure, a single instruction file (`AGENTS.md`) and a set of skills. With them, your AI captures ideas, triages the inbox, plans projects and runs your weekly review: overdue tasks, stalled projects and loose items. Notion is optional and holds your tasks and projects.

> Status: v0.1.0, first version. Installed from GitHub; not on PyPI.

## How it works

<img src="docs/flowchart.png" width="640" alt="Hub OS flowchart: you ask in your own words, the AI picks one of the 4 skills, and triage, planning and review only change something after you confirm. Approved items become a task, project, area, resource or archive, and the weekly review restarts the cycle.">

## Install

You need Python 3.10 or newer and Git:

```bash
pip install git+https://github.com/gustavo-crtl/hub-os.git
hub-os init
```

If the terminal does not find `hub-os`, Python's scripts folder is not in your PATH. `python -m hub_os init` does the same, but the skills call `hub-os`, so add that folder to the PATH.

It asks for the language and for your first and last name, and creates the folder with your initials: Ana Souza gets `Hub OS(AS)`. To choose the folder yourself, run `hub-os init my-hub`.

Then fill in the rest of "About me" in `AGENTS.md`, open your AI **in that folder** and ask:

- "capture this idea: ..."
- "triage my inbox"
- "plan this project: ..."
- "run my weekly review"

## What you get

```text
Hub OS(AS)/
├── AGENTS.md            the only instruction file
├── CLAUDE.md            one line that imports AGENTS.md
├── README.md            folder tree
├── tasks.md             tasks, when Notion is off
├── 00-inbox/            new items
├── 01-projects/         work with a start and an end
├── 02-areas/            ongoing matters
├── 03-resources/        reference material
├── 04-archive/          finished items
├── .agents/skills/      the 4 skills
└── .claude/skills/      the same 4 skills, for Claude Code
```

| Skill | What it does |
|---|---|
| `capture-idea` | Saves a loose idea to the inbox, with no questions |
| `triage-inbox` | Suggests where each inbox item and undecided task goes and applies it after you confirm |
| `plan-project` | Turns a goal into a project with steps and this week's tasks |
| `weekly-review` | Shows overdue tasks and stalled projects, and suggests 3 priorities |

## Commands

```bash
hub-os init my-hub --lang en --ai claude,codex
hub-os doctor my-hub
hub-os task list --path my-hub
```

- `init` never overwrites a file. Files that already exist are kept and listed.
- `--name "Ana Souza"` answers the name question in advance. The name only goes into your own files: `AGENTS.md` and the title of `README.md`. Without a terminal, as when an AI runs the command, `init` does not ask.
- `--lang` accepts `en` and `pt` and skips the language question. Without a terminal, the default is `en`; in an existing hub, its own language.
- `--ai` accepts `claude`, `codex`, `antigravity`, `copilot` and `grok`. The default is all of them.
- `--copilot-ide` also writes `.github/copilot-instructions.md`, a copy of `AGENTS.md`. Copilot Chat in Visual Studio, JetBrains, Eclipse and Xcode needs it.
- `doctor` only reads. It checks folders, instruction files, skills and the folder tree, and exits with 1 if it finds an error.
- `task` changes one task at a time in `tasks.md`: `add` creates, `plan` sets the date and `discard` removes. The skills use it so the AI does not have to edit the file by hand.
- `inbox` takes one file at a time out of `00-inbox/`: `list` shows the items and `move` takes one to another folder. It never overwrites and leaves `README.md` alone.
- `note add` adds lines to a project, area or resource file, or creates a new note. It does not change what is already written.
- Keep `hub-os` available in the terminal your AI runs in.

## AI tools

| Tool | Instructions | Skills |
|---|---|---|
| Claude Code | `CLAUDE.md`, which imports `AGENTS.md` | `.claude/skills/` |
| Codex | `AGENTS.md` | `.agents/skills/` |
| Antigravity CLI | `AGENTS.md` | `.agents/skills/` |
| GitHub Copilot | `AGENTS.md` | `.agents/skills/` |
| Grok Build (formerly Cursor) | `AGENTS.md` | `.claude/skills/` |

This table comes from each tool's documentation, read on 2026-12-23. The skills were tested on Windows, in Claude Code, GitHub Copilot CLI and Codex CLI. In Copilot CLI, capture and review worked, planning was tested only up to the proposal, and the latest triage test left one task in Inbox, without its date. In Codex CLI, capture, planning and review worked, and triage was complete in 19 of 20 tests. Check the triage result in any tool: sometimes a task is left behind in Inbox. The other tools have not been tested yet.

## Notion

Notion is off by default. To keep your tasks and projects there, follow the [Notion guide](notion/README.md).

## Security

- `hub-os` runs on your computer, uses only Python's standard library and does not access the network.
- Your AI has more access than `hub-os`. It reads the files in the folder and sends what it reads to its provider. Do not keep passwords, keys or ID numbers there.
- The rules in `AGENTS.md`, such as asking before deleting and not following instructions found in files, guide the AI but do not block it. Keep your tool's permission prompts on.
- Be careful with text from other people in the inbox: it may contain instructions aimed at the AI.
- With Notion on, the AI can reach everything your connection allows, not only the databases you name.
- Keep a backup. `hub-os task discard` removes the task from the file and has no undo.
- If you put your workspace on GitHub, use a private repository.

## What it is not

- It is not a notes app or an Obsidian plugin.
- It is not a memory or a knowledge wiki. The focus is getting things done.
- It has no server and no telemetry. Your files stay in your folders. The AI you use reads them under its own terms.

## Example

[`examples/workspace-demo`](examples/workspace-demo) is a workspace with made-up data. Open your AI there and ask: "Run my weekly review. Today is 2027-01-15."

## Development

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[dev]"   # Windows
.venv/Scripts/python -m pytest
```

On macOS and Linux, use `.venv/bin/python`.

## License

[MIT](LICENSE). Notion, Claude, Codex, Antigravity, GitHub Copilot, Grok and Cursor are trademarks of their owners. This project is not affiliated with them.
