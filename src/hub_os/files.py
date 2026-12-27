"""Safe reading, editing and saving of the workspace's text files."""

from __future__ import annotations

import os
import unicodedata
from pathlib import Path, PurePosixPath

BOM = "\ufeff"


def fold(text: str) -> str:
    """Compare text without case, accents or extra spaces: consoles often garble them."""
    plain = unicodedata.normalize("NFKD", text)
    return " ".join("".join(c for c in plain if not unicodedata.combining(c)).casefold().split())


def workspace_parts(root: Path, value: str, folders: list[str]) -> tuple[str, ...] | None:
    """Split a relative path inside one of the folders; None if it leaves them or a file is in the way."""
    parts = PurePosixPath(value.strip().replace("\\", "/")).parts
    if not parts or parts[0] not in folders or any(part.startswith(".") or ":" in part for part in parts):
        return None
    if any(p.exists() and not p.is_dir() for p in root.joinpath(*parts).parents):
        return None
    return parts


class TextFile:
    """A UTF-8 file as lines, saved with the same BOM and line endings."""

    def __init__(self, path: Path, text: str) -> None:
        self.path = path
        self.bom = BOM if text.startswith(BOM) else ""
        self.newline = "\r\n" if "\r\n" in text else "\n"
        self.lines = [line.removesuffix("\r") for line in text[len(self.bom) :].split("\n")]

    @classmethod
    def read(cls, path: Path) -> TextFile:
        """Raises OSError or UnicodeDecodeError."""
        return cls(path, path.read_bytes().decode("utf-8"))

    def section(self, name: str) -> tuple[int, int] | None:
        """The heading line of a '## name' section and the line after its end."""
        headings = [i for i, line in enumerate(self.lines) if line.startswith("## ")]
        start = next((i for i in headings if self.lines[i][3:].strip() == name), None)
        if start is None:
            return None
        return start, next((i for i in headings if i > start), len(self.lines))

    def insert(self, name: str, block: list[str]) -> bool:
        """Put lines at the end of a section; False if the section does not exist."""
        found = self.section(name)
        if found is None:
            return False
        start, end = found
        last = max((i for i in range(start, end) if self.lines[i].strip()), default=start)
        before = [""] if last == start else []
        after = [""] if last + 1 == len(self.lines) or self.lines[last + 1].strip() else []
        self.lines[last + 1 : last + 1] = [*before, *block, *after]
        return True

    def save(self) -> None:
        data = (self.bom + self.newline.join(self.lines)).encode("utf-8")
        temporary = self.path.with_name(f".{self.path.name}.tmp")
        # Replacing in one step keeps the old file whole if writing fails.
        try:
            temporary.write_bytes(data)
            os.replace(temporary, self.path)
        finally:
            temporary.unlink(missing_ok=True)
