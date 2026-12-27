"""Read-only checks of a workspace."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from hub_os.layout import CONFIG_NAME, COPILOT_FILE, Config, ConfigError, load_config

# Antigravity truncates a rules file above this size (docs read on 2026-12-23).
MAX_AGENTS_BYTES = 24_000
TREE_BLOCK = re.compile(r"<!-- hub-os:tree -->(.*?)<!-- /hub-os:tree -->", re.DOTALL)
TREE_FOLDER = re.compile(r"^([^\s/]+)/(?:\s|$)", re.MULTILINE)

MESSAGES = {
    "en": {
        "missing_folder": "folder is missing",
        "missing_file": "file is missing",
        "unreadable": "file cannot be read as UTF-8 text",
        "empty": "file is empty",
        "too_big": "has {size} bytes; Antigravity cuts it at {limit}",
        "no_import": "has no line with @AGENTS.md, so Claude Code ignores AGENTS.md",
        "bad_name": "the name in the header must be '{name}'",
        "no_description": "the header has no description",
        "copies_differ": "differs from {other}; keep both copies the same",
        "copilot_differs": "differs from AGENTS.md; copy AGENTS.md over it",
        "no_tree": "folder tree not found (hub-os:tree markers)",
        "tree_extra": "the tree lists {name}/, which does not exist",
        "tree_missing": "the tree does not list {name}/",
    },
    "pt": {
        "missing_folder": "a pasta não existe",
        "missing_file": "o arquivo não existe",
        "unreadable": "o arquivo não pode ser lido como texto UTF-8",
        "empty": "o arquivo está vazio",
        "too_big": "tem {size} bytes; o Antigravity corta em {limit}",
        "no_import": "não tem uma linha com @AGENTS.md, então o Claude Code ignora o AGENTS.md",
        "bad_name": "o nome no cabeçalho deve ser '{name}'",
        "no_description": "o cabeçalho não tem descrição",
        "copies_differ": "está diferente de {other}; mantenha as duas cópias iguais",
        "copilot_differs": "está diferente do AGENTS.md; copie o AGENTS.md por cima",
        "no_tree": "árvore de pastas não encontrada (marcadores hub-os:tree)",
        "tree_extra": "a árvore cita {name}/, que não existe",
        "tree_missing": "a árvore não cita {name}/",
    },
}


@dataclass(frozen=True)
class Problem:
    level: str  # "error" or "warning"
    path: str
    message: str


class Doctor:
    def __init__(self, root: Path, config: Config) -> None:
        self.root = root
        self.config = config
        self.problems: list[Problem] = []

    def add(self, level: str, path: str, key: str, **values: object) -> None:
        text = MESSAGES[self.config.lang][key].format(**values)
        self.problems.append(Problem(level, path, text))

    def read(self, name: str) -> str | None:
        path = self.root / name
        if not path.is_file():
            self.add("error", name, "missing_file")
            return None
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError):
            self.add("error", name, "unreadable")
            return None
        if not text.strip():
            self.add("error", name, "empty")
            return None
        return text

    def run(self) -> list[Problem]:
        for folder in self.config.language.folders:
            if not (self.root / folder).is_dir():
                self.add("error", folder, "missing_folder")
        self.read(self.config.language.tasks_file)
        self.check_instructions()
        self.check_skills()
        self.check_tree()
        return self.problems

    def check_instructions(self) -> None:
        agents = self.read("AGENTS.md")
        if agents is not None:
            size = (self.root / "AGENTS.md").stat().st_size
            if size > MAX_AGENTS_BYTES:
                self.add("warning", "AGENTS.md", "too_big", size=size, limit=MAX_AGENTS_BYTES)
        if "claude" in self.config.ai:
            claude = self.read("CLAUDE.md")
            if claude is not None and not re.search(r"^@(\./)?AGENTS\.md\s*$", claude, re.MULTILINE):
                self.add("error", "CLAUDE.md", "no_import")
        if self.config.copilot_ide:
            copilot = self.read(COPILOT_FILE)
            if copilot is not None and agents is not None and copilot != agents:
                self.add("warning", COPILOT_FILE, "copilot_differs")

    def check_skills(self) -> None:
        for skill in self.config.language.skills:
            first: tuple[str, str] | None = None
            for skill_dir in self.config.skill_dirs:
                name = f"{skill_dir}/{skill}/SKILL.md"
                text = self.read(name)
                if text is None:
                    continue
                self.check_header(name, skill, text)
                if first is None:
                    first = (name, text)
                elif text != first[1]:
                    self.add("warning", name, "copies_differ", other=first[0])

    def check_header(self, path: str, skill: str, text: str) -> None:
        match = re.match(r"---\n(.*?)\n---\n", text, re.DOTALL)
        header = match.group(1) if match else ""
        if not re.search(rf"^name:\s*['\"]?{re.escape(skill)}['\"]?\s*$", header, re.MULTILINE):
            self.add("error", path, "bad_name", name=skill)
        if not re.search(r"^description:[ \t]*\S", header, re.MULTILINE):
            self.add("error", path, "no_description")

    def check_tree(self) -> None:
        readme = self.read("README.md")
        if readme is None:
            return
        block = TREE_BLOCK.search(readme)
        if block is None:
            self.add("warning", "README.md", "no_tree")
            return
        listed = set(TREE_FOLDER.findall(block.group(1)))
        existing = {p.name for p in self.root.iterdir() if p.is_dir() and not p.name.startswith(".")}
        for name in sorted(listed - existing):
            self.add("warning", "README.md", "tree_extra", name=name)
        for name in sorted(existing - listed):
            self.add("warning", "README.md", "tree_missing", name=name)


def check_workspace(root: Path) -> tuple[Config | None, list[Problem]]:
    try:
        config = load_config(root)
    except ConfigError as error:
        return None, [Problem("error", CONFIG_NAME, str(error))]
    return config, Doctor(root, config).run()
