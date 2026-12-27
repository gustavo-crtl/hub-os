import json
import shutil

import pytest

from hub_os.cli import main
from hub_os.doctor import check_workspace
from hub_os.init import create_workspace
from hub_os.layout import CONFIG_NAME, SKILL_DIRS, Config

SKILL = "weekly-review/SKILL.md"


@pytest.fixture
def hub(tmp_path):
    create_workspace(tmp_path, Config("en", tuple(SKILL_DIRS), copilot_ide=True))
    return tmp_path


def found(root):
    return [(p.level, p.path) for p in check_workspace(root)[1]]


@pytest.mark.parametrize("lang", ["pt", "en"])
@pytest.mark.parametrize("ai", [*SKILL_DIRS])
def test_new_workspace_is_healthy(tmp_path, lang, ai):
    assert main(["init", str(tmp_path / "hub"), "--lang", lang, "--ai", ai]) == 0
    assert main(["doctor", str(tmp_path / "hub")]) == 0
    assert found(tmp_path / "hub") == []


def test_not_a_workspace(tmp_path):
    assert found(tmp_path) == [("error", CONFIG_NAME)]
    assert main(["doctor", str(tmp_path)]) == 1


@pytest.mark.parametrize("data", ["not json", "[]", '{"lang": "fr", "ai": ["claude"]}', '{"lang": "en", "ai": []}', '{"lang": [], "ai": [{}]}'])
def test_invalid_config(hub, data):
    (hub / CONFIG_NAME).write_text(data, encoding="utf-8")
    assert found(hub) == [("error", CONFIG_NAME)]


def test_missing_folder(hub):
    shutil.rmtree(hub / "02-areas")
    assert found(hub) == [("error", "02-areas"), ("warning", "README.md")]


def test_new_folder_missing_from_tree(hub):
    (hub / "code").mkdir()
    assert found(hub) == [("warning", "README.md")]
    assert main(["doctor", str(hub)]) == 0


def test_claude_file_without_import(hub):
    (hub / "CLAUDE.md").write_text("Read AGENTS.md", encoding="utf-8")
    assert found(hub) == [("error", "CLAUDE.md")]


def test_skill_copies_differ(hub):
    path = hub / ".claude/skills" / SKILL
    path.write_text(path.read_text(encoding="utf-8") + "\nextra", encoding="utf-8")
    assert found(hub) == [("warning", f".claude/skills/{SKILL}")]


def test_windows_line_endings_are_not_a_difference(hub):
    path = hub / ".claude/skills" / SKILL
    path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
    assert found(hub) == []


def test_skill_header(hub):
    for folder in (".agents/skills", ".claude/skills"):
        (hub / folder / SKILL).write_text("---\nname: other\ndescription:\n---\ntext", encoding="utf-8")
    assert [level for level, _ in found(hub)] == ["error"] * 4


def test_agents_file_too_big_and_copilot_copy_outdated(hub):
    (hub / "AGENTS.md").write_text("x" * 24_001, encoding="utf-8")
    assert found(hub) == [("warning", "AGENTS.md"), ("warning", ".github/copilot-instructions.md")]


def test_unreadable_file(hub):
    (hub / "tasks.md").write_bytes(b"\xff\xfe\x00")
    assert found(hub) == [("error", "tasks.md")]


def test_config_round_trip(hub):
    data = json.loads((hub / CONFIG_NAME).read_text(encoding="utf-8"))
    assert data == {"version": 1, "lang": "en", "ai": list(SKILL_DIRS), "copilot_ide": True}
