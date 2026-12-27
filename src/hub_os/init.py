"""Create a workspace. Existing files are never changed."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from hub_os.layout import CONFIG_NAME, COPILOT_FILE, TEMPLATES, Config
from hub_os.owner import hub_name


class InitError(Exception):
    """The workspace cannot be created at this path."""


@dataclass
class InitResult:
    created: list[str] = field(default_factory=list)
    unchanged: list[str] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)


def _read_tree(base: Path) -> dict[str, str]:
    return {
        path.relative_to(base).as_posix(): path.read_text(encoding="utf-8")
        for path in sorted(base.rglob("*"))
        if path.is_file()
    }


def _add_owner(files: dict[str, str], field: str, owner: str) -> None:
    """Put the owner in "About me" and the name of the hub in the title of the README."""
    files["AGENTS.md"] = files["AGENTS.md"].replace(f"{field}\n", f"{field} {owner}\n", 1)
    _, rest = files["README.md"].split("\n", 1)
    files["README.md"] = f"# {hub_name(owner)}\n{rest}"


def build_files(config: Config, owner: str = "") -> dict[str, str]:
    """Return every file of the workspace, as relative path -> content."""
    files = _read_tree(TEMPLATES / config.lang)
    if owner:
        _add_owner(files, config.language.name_field, owner)
    skills = _read_tree(TEMPLATES / "skills" / config.lang)
    for skill_dir in config.skill_dirs:
        for name, content in skills.items():
            files[f"{skill_dir}/{name}"] = content
    if "claude" in config.ai:
        files["CLAUDE.md"] = "@AGENTS.md\n"
    if config.copilot_ide:
        files[COPILOT_FILE] = files["AGENTS.md"]
    files[CONFIG_NAME] = config.to_json()
    return files


def _check_paths(root: Path, files: dict[str, str]) -> None:
    """Refuse before the first write, so a bad path does not leave half a workspace."""
    if root.exists() and not root.is_dir():
        raise InitError(f"{root} is not a folder")
    real_root = root.resolve()
    for name in files:
        target = root / name
        if target.is_dir():
            raise InitError(f"{target} is a folder, but a file is needed there")
        if not target.resolve().is_relative_to(real_root):
            raise InitError(f"{target} points outside the workspace")
        for parent in target.relative_to(root).parents:
            folder = root / parent
            if folder.exists() and not folder.is_dir():
                raise InitError(f"{folder} is a file, but a folder is needed there")


def _same_content(path: Path, content: str) -> bool:
    try:
        return path.read_text(encoding="utf-8") == content
    except (OSError, UnicodeDecodeError):
        return False


def create_workspace(root: Path, config: Config, owner: str = "") -> InitResult:
    files = build_files(config, owner)
    _check_paths(root, files)
    result = InitResult()
    for name, content in files.items():
        target = root / name
        if target.exists():
            (result.unchanged if _same_content(target, content) else result.kept).append(name)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        # "x" fails instead of overwriting if the file appeared since the check.
        with target.open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        result.created.append(name)
    return result
