"""Move items out of the inbox folder, one at a time and never over another file."""

from __future__ import annotations

import os
from pathlib import Path

from hub_os.files import fold, workspace_parts
from hub_os.layout import load_config

MESSAGES = {
    "en": {
        "bad_name": "'{name}' is not an item of {inbox}/; use only the file name",
        "readme": "README.md explains the folder and stays in {inbox}/",
        "not_found": "'{name}' is not in {inbox}/; run 'hub-os inbox list'",
        "already_moved": "'{name}' is no longer in {inbox}/; there is one with this name at: {found}",
        "bad_folder": "invalid destination '{folder}'; use a folder inside {options}",
        "loose_project": "a loose file in {folder}/ would count as a project; write its text in the project file and then "
        "move the original without --to",
        "exists": "{target} already exists; nothing was moved",
    },
    "pt": {
        "bad_name": "'{name}' não é um item de {inbox}/; use só o nome do arquivo",
        "readme": "o README.md explica a pasta e fica em {inbox}/",
        "not_found": "'{name}' não está em {inbox}/; rode 'hub-os inbox list'",
        "already_moved": "'{name}' não está mais em {inbox}/; existe um com esse nome em: {found}",
        "bad_folder": "destino inválido '{folder}'; use uma pasta dentro de {options}",
        "loose_project": "um arquivo solto em {folder}/ contaria como projeto; grave o texto no arquivo do projeto e "
        "depois mova o original sem --to",
        "exists": "{target} já existe; nada foi movido",
    },
}


class InboxError(Exception):
    """The move was refused and no file was touched."""


class Inbox:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.config = load_config(root)
        self.name, *self.destinations = self.config.language.folders
        self.path = root / self.name
        self.archive = f"{self.destinations[-1]}/inbox"

    def error(self, key: str, **values: object) -> InboxError:
        return InboxError(MESSAGES[self.config.lang][key].format(inbox=self.name, **values))

    def items(self) -> list[str]:
        names = (path.name for path in self.path.iterdir())
        return sorted(name for name in names if not name.startswith(".") and fold(name) != "readme.md")

    def move(self, name: str, folder: str | None = None) -> str:
        """Move one item to a folder; without one, to the archive of triaged originals."""
        source = self.find(name)
        target_folder = self.clean_folder(folder if folder is not None else self.archive)
        target = self.root / target_folder / source
        shown = f"{target_folder}/{source}"
        # os.rename replaces files silently outside Windows, so look first. lexists also sees broken links.
        if os.path.lexists(target):
            raise self.error("exists", target=shown)
        target.parent.mkdir(parents=True, exist_ok=True)
        os.rename(self.path / source, target)
        return shown

    def find(self, name: str) -> str:
        wanted = name.strip().replace("\\", "/").removeprefix("./").removeprefix(f"{self.name}/")
        if not wanted or "/" in wanted or ":" in wanted or wanted.startswith("."):
            raise self.error("bad_name", name=name)
        if fold(wanted) == "readme.md":
            raise self.error("readme")
        items = self.items()
        if wanted in items:
            return wanted
        matches = [item for item in items if fold(item) == fold(wanted)]
        if len(matches) == 1:
            return matches[0]
        found = [] if matches else self.elsewhere(wanted)
        if found:
            raise self.error("already_moved", name=wanted, found=", ".join(found))
        raise self.error("not_found", name=wanted)

    def elsewhere(self, name: str) -> list[str]:
        """AI tools sometimes repeat a move that worked; saying where the file is stops the retries."""
        return sorted(
            path.relative_to(self.root).as_posix()
            for folder in self.destinations
            for path in (self.root / folder).rglob("*")
            if fold(path.name) == fold(name)
        )

    def clean_folder(self, folder: str) -> str:
        parts = workspace_parts(self.root, folder, self.destinations)
        path = self.root.joinpath(*parts or ())
        if parts is None or parts[-1].lower().endswith(".md") or (path.exists() and not path.is_dir()):
            raise self.error("bad_folder", folder=folder, options=", ".join(f"{d}/" for d in self.destinations))
        if parts == (self.destinations[0],):
            raise self.error("loose_project", folder=parts[0])
        return "/".join(parts)
