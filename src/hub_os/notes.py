"""Add lines to a note, or create it, without touching what is already written."""

from __future__ import annotations

import re
from pathlib import Path

from hub_os.files import TextFile, fold, workspace_parts
from hub_os.layout import load_config

MESSAGES = {
    "en": {
        "bad_path": "invalid note '{path}'; use a .md file inside {options}",
        "readme": "README.md explains the folder; write in another file",
        "no_project": "project file {path} not found; a new project needs a plan, not only a note",
        "unreadable": "{path} cannot be read as UTF-8 text",
        "empty": "write at least one line of text",
    },
    "pt": {
        "bad_path": "nota inválida '{path}'; use um arquivo .md dentro de {options}",
        "readme": "o README.md explica a pasta; grave em outro arquivo",
        "no_project": "arquivo de projeto {path} não encontrado; um projeto novo precisa de um plano, não só de nota",
        "unreadable": "{path} não pode ser lido como texto UTF-8",
        "empty": "escreva pelo menos uma linha de texto",
    },
}


class NoteError(Exception):
    """The note was refused and no file was touched."""


class Notes:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.config = load_config(root)
        self.folders = list(self.config.language.folders[1:])

    def error(self, key: str, **values: object) -> NoteError:
        return NoteError(MESSAGES[self.config.lang][key].format(**values))

    def add(self, path: str, texts: list[str], title: str | None = None) -> tuple[str, bool, list[str]]:
        """Return the note's path, whether it was created and the lines added (repeated ones are skipped)."""
        parts = self.clean_path(path)
        shown = "/".join(parts)
        items = self.clean_items(texts)
        target = self.root.joinpath(*parts)
        if target.exists():
            return shown, False, self.append(target, shown, items)
        if len(parts) == 2 and parts[0] == self.folders[0]:
            raise self.error("no_project", path=shown)
        heading = " ".join((title or "").split()) or target.stem.replace("-", " ").capitalize()
        target.parent.mkdir(parents=True, exist_ok=True)
        TextFile(target, "\n".join([f"# {heading}", "", *items, ""])).save()
        return shown, True, items

    def append(self, target: Path, shown: str, items: list[str]) -> list[str]:
        try:
            note = TextFile.read(target)
        except (OSError, UnicodeDecodeError):
            raise self.error("unreadable", path=shown) from None
        # AI tools sometimes repeat a command that worked.
        present = {fold(line) for line in note.lines}
        new = [item for item in items if fold(item) not in present]
        if not new:
            return []
        section = self.config.language.notes_section
        if not note.insert(section, new):
            if note.lines[-1].strip():
                note.lines.append("")
            if len(note.lines) > 1 and note.lines[-2].strip():
                note.lines.append("")
            note.lines[-1:] = [f"## {section}", ""]
            note.insert(section, new)
        note.save()
        return new

    def clean_path(self, path: str) -> tuple[str, ...]:
        name = path.strip()
        if not name.lower().endswith(".md") and not name.endswith(("/", "\\")):
            name += ".md"
        parts = workspace_parts(self.root, name, self.folders)
        if parts is None or len(parts) < 2 or not name.lower().endswith(".md") or self.root.joinpath(*parts).is_dir():
            raise self.error("bad_path", path=path, options=", ".join(f"{f}/" for f in self.folders))
        if fold(parts[-1]) == "readme.md":
            raise self.error("readme")
        return parts

    def clean_items(self, texts: list[str]) -> list[str]:
        lines = (line.strip() for text in texts for line in text.splitlines())
        plain = (re.sub(r"^[-*](\s+|$)", "", line) for line in lines)
        items = [f"- {line}" for line in dict.fromkeys(plain) if line]
        if not items:
            raise self.error("empty")
        return items
