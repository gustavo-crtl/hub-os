"""Change single tasks in the tasks file, leaving every other line as it was."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from hub_os.files import TextFile, fold
from hub_os.layout import Config, load_config

TASK = re.compile(r"^[-*] \[([ xX])\] +(.*\S)\s*$")

MESSAGES = {
    "en": {
        "unreadable": "{path} cannot be read as UTF-8 text",
        "no_section": "section '## {name}' not found in {path}",
        "not_found": "no open task called '{title}'; run 'hub-os task list'",
        "ambiguous": "more than one open task matches '{title}': {found}",
        "duplicate": "there is already an open task called '{title}'",
        "bad_title": "the title must be one line, not empty and without '|'",
        "bad_date": "invalid date '{value}'; use YYYY-MM-DD",
        "no_project": "project '{name}' not found in {folder}/",
    },
    "pt": {
        "unreadable": "{path} não pode ser lido como texto UTF-8",
        "no_section": "seção '## {name}' não encontrada em {path}",
        "not_found": "nenhuma tarefa aberta chamada '{title}'; rode 'hub-os task list'",
        "ambiguous": "mais de uma tarefa aberta combina com '{title}': {found}",
        "duplicate": "já existe uma tarefa aberta chamada '{title}'",
        "bad_title": "o título deve ter uma linha, não pode ser vazio nem ter '|'",
        "bad_date": "data inválida '{value}'; use AAAA-MM-DD",
        "no_project": "projeto '{name}' não encontrado em {folder}/",
    },
}


class TaskError(Exception):
    """The change was refused and the file was not touched."""


@dataclass
class Task:
    stage: str
    start: int  # first line of the task
    end: int  # line after the task and its indented notes
    title: str
    fields: list[str] = field(default_factory=list)


class TaskFile:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.config: Config = load_config(root)
        self.language = self.config.language
        self.path = root / self.language.tasks_file
        try:
            self.file = TextFile.read(self.path)
        except (OSError, UnicodeDecodeError):
            raise self.error("unreadable", path=self.path.name) from None
        self.lines = self.file.lines

    def error(self, key: str, **values: object) -> TaskError:
        return TaskError(MESSAGES[self.config.lang][key].format(**values))

    def tasks(self) -> list[Task]:
        found: list[Task] = []
        stage = ""
        for number, line in enumerate(self.lines):
            if line.startswith("## "):
                stage = line[3:].strip()
            match = TASK.match(line)
            if match and stage in self.language.stages:
                title, *fields = (part.strip() for part in match.group(2).split("|"))
                found.append(Task(stage, number, number + 1, title, fields))
            elif found and found[-1].end == number and line[:1] in (" ", "\t") and line.strip():
                found[-1].end = number + 1
        return found

    def open_tasks(self) -> list[Task]:
        return [task for task in self.tasks() if task.stage != self.language.stages[-1]]

    def find(self, title: str) -> Task:
        """An exact title wins; otherwise the start of a title, if only one task has it."""
        wanted = fold(self.clean_title(title))
        tasks = self.open_tasks()
        matches = [t for t in tasks if fold(t.title) == wanted] or [
            t for t in tasks if fold(t.title).startswith(wanted)
        ]
        if not matches:
            raise self.error("not_found", title=title)
        if len(matches) > 1:
            raise self.error("ambiguous", title=title, found="; ".join(t.title for t in matches))
        return matches[0]

    def clean_title(self, title: str) -> str:
        cleaned = title.strip()
        if not cleaned or "|" in cleaned or len(cleaned.splitlines()) > 1:
            raise self.error("bad_title")
        return cleaned

    def check_values(self, when: str | None, project: str | None) -> None:
        if when is not None:
            try:
                valid = date.fromisoformat(when).isoformat() == when
            except ValueError:
                valid = False
            if not valid:
                raise self.error("bad_date", value=when)
        if project is not None:
            folder = self.language.folders[1]
            names = {p.stem if p.is_file() else p.name for p in (self.root / folder).glob("*")} - {"README"}
            if project not in names:
                raise self.error("no_project", name=project, folder=folder)

    def set_fields(self, fields: list[str], when: str | None, project: str | None, fixed: bool) -> list[str]:
        project_key, when_key, fixed_text = self.language.task_fields
        old_project = [f for f in fields if f.startswith(f"{project_key}:")]
        old_when = [f for f in fields if f.startswith(f"{when_key}:")]
        rest = [f for f in fields if f not in (*old_project, *old_when, fixed_text)]
        return [
            *([f"{project_key}: {project}"] if project else old_project),
            *([f"{when_key}: {when}"] if when else old_when),
            *([fixed_text] if fixed or fixed_text in fields else []),
            *rest,
        ]

    def add(self, title: str, when: str | None = None, project: str | None = None, fixed: bool = False) -> str:
        title = self.clean_title(title)
        self.check_values(when, project)
        self.refuse_duplicate(title)
        line = " | ".join([f"- [ ] {title}", *self.set_fields([], when, project, fixed)])
        stage = self.language.stages[1 if when else 0]
        self.insert(stage, [line])
        self.file.save()
        return f"{stage}: {line}"

    def plan(
        self, title: str, when: str, project: str | None = None, fixed: bool = False, rename: str | None = None
    ) -> str:
        """Set the day. A task in the first stage moves to the second; the others stay in theirs."""
        self.check_values(when, project)
        task = self.find(title)
        new_title = self.clean_title(rename) if rename is not None else task.title
        self.refuse_duplicate(new_title, ignore=task)
        line = " | ".join([f"- [ ] {new_title}", *self.set_fields(task.fields, when, project, fixed)])
        inbox, planned = self.language.stages[:2]
        block = [line, *self.lines[task.start + 1 : task.end]]
        if task.stage == inbox:
            self.remove(task)
            self.insert(planned, block)
        else:
            self.lines[task.start : task.end] = block
        self.file.save()
        return f"{planned if task.stage == inbox else task.stage}: {line}"

    def discard(self, title: str) -> str:
        task = self.find(title)
        removed = "\n".join(self.lines[task.start : task.end])
        self.remove(task)
        self.file.save()
        return removed

    def refuse_duplicate(self, title: str, ignore: Task | None = None) -> None:
        for task in self.open_tasks():
            if fold(task.title) == fold(title) and (ignore is None or task.start != ignore.start):
                raise self.error("duplicate", title=task.title)

    def remove(self, task: Task) -> None:
        del self.lines[task.start : task.end]
        at = task.start
        # The last task of a section would leave two blank lines behind.
        if 0 < at < len(self.lines) and not self.lines[at - 1].strip() and not self.lines[at].strip():
            del self.lines[at]

    def insert(self, stage: str, block: list[str]) -> None:
        if not self.file.insert(stage, block):
            raise self.error("no_section", name=stage, path=self.path.name)
