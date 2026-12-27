"""What a Hub OS workspace is made of, per language and per AI tool."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

TEMPLATES = Path(__file__).parent / "templates"
CONFIG_NAME = ".hub-os.json"
COPILOT_FILE = ".github/copilot-instructions.md"
AGENTS_SKILLS = ".agents/skills"
CLAUDE_SKILLS = ".claude/skills"


@dataclass(frozen=True)
class Language:
    folders: tuple[str, ...]
    tasks_file: str
    skills: tuple[str, ...]
    stages: tuple[str, ...]
    task_fields: tuple[str, str, str]  # project key, date key, fixed-date mark
    notes_section: str
    name_field: str  # line of AGENTS.md that takes the name of the owner


LANGUAGES = {
    "pt": Language(
        folders=("00-inbox", "01-projetos", "02-areas", "03-referencias", "04-arquivo"),
        tasks_file="tarefas.md",
        skills=("capturar-ideia", "triagem-inbox", "planejar-projeto", "revisao-semanal"),
        stages=("Entrada", "Planejada", "Fazendo", "Feita"),
        task_fields=("projeto", "quando", "prazo fixo"),
        notes_section="Notas",
        name_field="- Nome:",
    ),
    "en": Language(
        folders=("00-inbox", "01-projects", "02-areas", "03-resources", "04-archive"),
        tasks_file="tasks.md",
        skills=("capture-idea", "triage-inbox", "plan-project", "weekly-review"),
        stages=("Inbox", "Planned", "Doing", "Done"),
        task_fields=("project", "when", "fixed date"),
        notes_section="Notes",
        name_field="- Name:",
    ),
}

# One folder per tool, so tools that read both folders get a single copy when
# they are the only ones selected.
SKILL_DIRS = {
    "claude": CLAUDE_SKILLS,
    "codex": AGENTS_SKILLS,
    "antigravity": AGENTS_SKILLS,
    "copilot": AGENTS_SKILLS,
    # The Grok Build terminal reads Claude Code's folder, not the project's .agents/skills.
    "grok": CLAUDE_SKILLS,
}


class ConfigError(Exception):
    """The workspace config is missing or invalid."""


@dataclass(frozen=True)
class Config:
    lang: str
    ai: tuple[str, ...]
    copilot_ide: bool = False

    @property
    def language(self) -> Language:
        return LANGUAGES[self.lang]

    @property
    def skill_dirs(self) -> tuple[str, ...]:
        return tuple(sorted({SKILL_DIRS[name] for name in self.ai}))

    def to_json(self) -> str:
        data = {"version": 1, "lang": self.lang, "ai": list(self.ai), "copilot_ide": self.copilot_ide}
        return json.dumps(data, indent=2) + "\n"


def load_config(root: Path) -> Config:
    path = root / CONFIG_NAME
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ConfigError(f"{CONFIG_NAME} not found in {root}") from None
    except (OSError, ValueError) as error:
        raise ConfigError(f"{CONFIG_NAME} cannot be read: {error}") from None
    if not isinstance(data, dict):
        raise ConfigError(f"{CONFIG_NAME} must hold a JSON object")
    lang, ai = data.get("lang"), data.get("ai")
    if not isinstance(lang, str) or lang not in LANGUAGES:
        raise ConfigError(f"{CONFIG_NAME}: unknown lang {lang!r}")
    if not isinstance(ai, list) or not ai or any(not isinstance(a, str) or a not in SKILL_DIRS for a in ai):
        raise ConfigError(f"{CONFIG_NAME}: invalid ai list {ai!r}")
    return Config(lang=lang, ai=tuple(ai), copilot_ide=data.get("copilot_ide") is True)
