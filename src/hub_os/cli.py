"""Command line: hub-os init, doctor, task, inbox and note."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from hub_os import __version__
from hub_os.doctor import check_workspace
from hub_os.inbox import Inbox, InboxError
from hub_os.init import InitError, create_workspace
from hub_os.layout import CONFIG_NAME, LANGUAGES, SKILL_DIRS, Config, ConfigError, load_config
from hub_os.notes import NoteError, Notes
from hub_os.owner import clean_name, hub_name
from hub_os.tasks import TaskError, TaskFile

TEXT = {
    "en": {
        "ask_name": "What is your first and last name? It names your hub, like Hub OS(AS) for Ana Souza. Enter skips: ",
        "need_path": "give a folder or your name, such as: hub-os init --name \"Ana Souza\"",
        "created": "Created {count} files in {root}",
        "unchanged": "{count} files were already there and up to date",
        "kept": "Kept as they were, because they already existed with other content:",
        "next": "Next: fill in 'About me' in AGENTS.md, open your AI in this folder and ask it to capture an idea.",
        "healthy": "All good: {root}",
        "summary": "{errors} errors, {warnings} warnings",
        "added": "Added to {result}",
        "planned": "Now in {result}",
        "discarded": "Removed: {result}",
        "no_tasks": "No open tasks",
        "moved": "Moved to {result}",
        "empty_inbox": "The inbox is empty",
        "note_created": "Created {path}:",
        "note_added": "Added to {path}:",
        "note_unchanged": "{path} already has this; nothing was changed",
        "error": "error",
        "warning": "warning",
    },
    "pt": {
        "ask_name": "Qual é o seu nome e sobrenome? Ele dá nome ao hub, como Hub OS(AS) para Ana Souza. Enter pula: ",
        "need_path": "informe uma pasta ou o seu nome, por exemplo: hub-os init --name \"Ana Souza\"",
        "created": "{count} arquivos criados em {root}",
        "unchanged": "{count} arquivos já existiam e estão em dia",
        "kept": "Mantidos como estavam, porque já existiam com outro conteúdo:",
        "next": "Agora preencha 'Sobre mim' no AGENTS.md, abra a sua IA nesta pasta e peça para capturar uma ideia.",
        "healthy": "Tudo certo: {root}",
        "summary": "{errors} erros, {warnings} avisos",
        "added": "Criada em {result}",
        "planned": "Agora em {result}",
        "discarded": "Removida: {result}",
        "no_tasks": "Nenhuma tarefa aberta",
        "moved": "Movido para {result}",
        "empty_inbox": "A inbox está vazia",
        "note_created": "Nota criada, {path}:",
        "note_added": "Acrescentado em {path}:",
        "note_unchanged": "{path} já tem isso; nada mudou",
        "error": "erro",
        "warning": "aviso",
    },
}

DEFAULT_LANG = "en"
# In both languages, because it is asked before the language is known.
ASK_LANG = "Language / Idioma (en/pt) [en]: "


def parse_ai(value: str) -> tuple[str, ...]:
    names = tuple(dict.fromkeys(part.strip().lower() for part in value.split(",") if part.strip()))
    unknown = [name for name in names if name not in SKILL_DIRS]
    if unknown or not names:
        raise argparse.ArgumentTypeError(
            f"unknown AI: {', '.join(unknown) or '(empty)'}. Options: {', '.join(SKILL_DIRS)}"
        )
    return names


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="hub-os", description="Your week, organized by AI, in plain folders and Notion.")
    parser.add_argument("--version", action="version", version=f"hub-os {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    init = commands.add_parser("init", help="create a workspace (never overwrites files)")
    init.add_argument(
        "path", type=Path, nargs="?", help="workspace folder (default: named after you, such as 'Hub OS(AS)')"
    )
    init.add_argument("--name", metavar="NAME", help="your first and last name (default: ask, in a terminal)")
    init.add_argument("--lang", choices=sorted(LANGUAGES), help="language of files and skills (default: ask, in a terminal; otherwise en)")
    init.add_argument(
        "--ai",
        type=parse_ai,
        default=tuple(SKILL_DIRS),
        metavar="LIST",
        help=f"comma-separated tools (default: all): {', '.join(SKILL_DIRS)}",
    )
    init.add_argument(
        "--copilot-ide",
        action="store_true",
        help="also write .github/copilot-instructions.md, for Copilot Chat in Visual Studio, JetBrains, Eclipse and Xcode",
    )

    doctor = commands.add_parser("doctor", help="check a workspace (read-only)")
    doctor.add_argument("path", type=Path, nargs="?", default=Path("."), help="workspace folder (default: current)")

    task = commands.add_parser("task", help="change single tasks in the tasks file")
    actions = task.add_subparsers(dest="action", required=True)
    listing = actions.add_parser("list", help="show the open tasks (read-only)")
    add = actions.add_parser("add", help="add a task: Planned with a date, Inbox without")
    plan = actions.add_parser("plan", help="set the day of a task and move it from Inbox to Planned")
    discard = actions.add_parser("discard", help="remove an open task")
    for action in (add, plan, discard):
        action.add_argument("title", help="task title; for plan and discard, the start of it is enough")
    for action in (add, plan):
        action.add_argument("--when", required=action is plan, metavar="YYYY-MM-DD", help="day to do it")
        action.add_argument("--project", metavar="NAME", help="project file name, without .md")
        action.add_argument("--fixed", action="store_true", help="the date cannot change")
    plan.add_argument("--rename", metavar="TITLE", help="new title")
    for action in (listing, add, plan, discard):
        action.add_argument("--path", type=Path, default=Path("."), help="workspace folder (default: current)")

    inbox = commands.add_parser("inbox", help="move files out of the inbox folder (never overwrites files)")
    inbox_actions = inbox.add_subparsers(dest="action", required=True)
    items = inbox_actions.add_parser("list", help="show the files in the inbox (read-only)")
    move = inbox_actions.add_parser("move", help="move one file to another folder")
    move.add_argument("file", help="file name, as shown by 'hub-os inbox list'")
    move.add_argument("--to", metavar="FOLDER", help="destination folder (default: the inbox folder in the archive)")
    for action in (items, move):
        action.add_argument("--path", type=Path, default=Path("."), help="workspace folder (default: current)")

    note = commands.add_parser("note", help="write in a note without changing what is already there")
    note_actions = note.add_subparsers(dest="action", required=True)
    write = note_actions.add_parser("add", help="add lines to a .md file, or create it")
    write.add_argument("file", help="path in the workspace, such as 03-resources/soup-recipe.md")
    write.add_argument("text", nargs="+", help="text to add; each argument becomes one list item")
    write.add_argument("--title", metavar="TITLE", help="title of a new note (default: from the file name)")
    write.add_argument("--path", type=Path, default=Path("."), help="workspace folder (default: current)")
    return parser


def ask(question: str) -> str:
    try:
        return input(question)
    except EOFError:
        # On Windows, an empty input (NUL) also passes as a terminal.
        print()
        return ""


def is_existing_hub(path: Path | None) -> bool:
    return path is not None and (path.expanduser() / CONFIG_NAME).exists()


def can_ask(path: Path | None) -> bool:
    """An AI or a script cannot answer, and the files of an existing hub would not change."""
    return sys.stdin.isatty() and not is_existing_hub(path)


def read_lang(args: argparse.Namespace) -> str:
    if args.lang:
        return args.lang
    if is_existing_hub(args.path):
        # A second run without --lang must not add English files to a hub in Portuguese.
        return load_config(args.path.expanduser()).lang
    if not can_ask(args.path):
        return DEFAULT_LANG
    while True:
        answer = ask(ASK_LANG).strip().lower()[:2] or DEFAULT_LANG
        if answer in LANGUAGES:
            return answer


def read_owner(args: argparse.Namespace, lang: str) -> str:
    if args.name is not None:
        return clean_name(args.name)
    return clean_name(ask(TEXT[lang]["ask_name"])) if can_ask(args.path) else ""


def run_init(args: argparse.Namespace) -> int:
    try:
        lang = read_lang(args)
    except ConfigError as error:
        print(f"hub-os: {error}", file=sys.stderr)
        return 1
    text = TEXT[lang]
    owner = read_owner(args, lang)
    if args.path is None and not owner:
        print(f"hub-os: {text['need_path']}", file=sys.stderr)
        return 1
    root = (args.path or Path(hub_name(owner))).expanduser().absolute()
    try:
        result = create_workspace(root, Config(lang, args.ai, args.copilot_ide), owner)
    except (InitError, OSError) as error:
        print(f"hub-os: {error}", file=sys.stderr)
        return 1
    print(text["created"].format(count=len(result.created), root=root))
    if result.unchanged:
        print(text["unchanged"].format(count=len(result.unchanged)))
    if result.kept:
        print(text["kept"])
        for name in result.kept:
            print(f"  {name}")
    print(text["next"])
    return 0


def run_doctor(args: argparse.Namespace) -> int:
    root = args.path.expanduser().absolute()
    config, problems = check_workspace(root)
    text = TEXT[config.lang if config else "en"]
    if not problems:
        print(text["healthy"].format(root=root))
        return 0
    for problem in problems:
        print(f"[{text[problem.level]}] {problem.path}: {problem.message}")
    errors = sum(problem.level == "error" for problem in problems)
    print(text["summary"].format(errors=errors, warnings=len(problems) - errors))
    return 1 if errors else 0


def run_task(args: argparse.Namespace) -> int:
    try:
        tasks = TaskFile(args.path.expanduser().absolute())
        text = TEXT[tasks.config.lang]
        if args.action == "list":
            open_tasks = tasks.open_tasks()
            for task in open_tasks:
                print(f"{task.stage}: {' | '.join([task.title, *task.fields])}")
            if not open_tasks:
                print(text["no_tasks"])
        elif args.action == "add":
            print(text["added"].format(result=tasks.add(args.title, args.when, args.project, args.fixed)))
        elif args.action == "plan":
            result = tasks.plan(args.title, args.when, args.project, args.fixed, args.rename)
            print(text["planned"].format(result=result))
        else:
            print(text["discarded"].format(result=tasks.discard(args.title)))
    except (ConfigError, TaskError, OSError) as error:
        print(f"hub-os: {error}", file=sys.stderr)
        return 1
    return 0


def run_inbox(args: argparse.Namespace) -> int:
    try:
        inbox = Inbox(args.path.expanduser().absolute())
        text = TEXT[inbox.config.lang]
        if args.action == "list":
            print("\n".join(inbox.items()) or text["empty_inbox"])
        else:
            print(text["moved"].format(result=inbox.move(args.file, args.to)))
    except (ConfigError, InboxError, OSError) as error:
        print(f"hub-os: {error}", file=sys.stderr)
        return 1
    return 0


def run_note(args: argparse.Namespace) -> int:
    try:
        notes = Notes(args.path.expanduser().absolute())
        text = TEXT[notes.config.lang]
        path, created, added = notes.add(args.file, args.text, args.title)
        key = "note_created" if created else "note_added" if added else "note_unchanged"
        print("\n".join([text[key].format(path=path), *added]))
    except (ConfigError, NoteError, OSError) as error:
        print(f"hub-os: {error}", file=sys.stderr)
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        # A Windows console with an old code page must not crash on accents. Through a pipe,
        # AI tools read UTF-8; the Windows default made them think the file was corrupted.
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding=None if stream.isatty() else "utf-8", errors="replace")
    args = build_parser().parse_args(argv)
    commands = {"init": run_init, "doctor": run_doctor, "task": run_task, "inbox": run_inbox, "note": run_note}
    return commands[args.command](args)


if __name__ == "__main__":
    raise SystemExit(main())
