import pytest

from hub_os.cli import main
from hub_os.init import InitError, create_workspace
from hub_os.layout import AGENTS_SKILLS, CLAUDE_SKILLS, LANGUAGES, SKILL_DIRS, Config

ALL = tuple(SKILL_DIRS)


@pytest.mark.parametrize("lang", ["pt", "en"])
def test_creates_everything_for_all_tools(tmp_path, lang):
    root = tmp_path / "hub"
    create_workspace(root, Config(lang, ALL))
    language = LANGUAGES[lang]
    for folder in language.folders:
        assert (root / folder / "README.md").is_file()
    assert (root / language.tasks_file).is_file()
    assert (root / "CLAUDE.md").read_text(encoding="utf-8") == "@AGENTS.md\n"
    for skill in language.skills:
        copies = [(root / d / skill / "SKILL.md").read_bytes() for d in (AGENTS_SKILLS, CLAUDE_SKILLS)]
        assert copies[0] == copies[1]
    assert not (root / ".github").exists()
    assert not (root / "GEMINI.md").exists()


def test_only_the_files_the_tool_needs(tmp_path):
    create_workspace(tmp_path, Config("en", ("codex",)))
    assert (tmp_path / AGENTS_SKILLS).is_dir()
    assert not (tmp_path / ".claude").exists()
    assert not (tmp_path / "CLAUDE.md").exists()


def test_never_overwrites(tmp_path):
    (tmp_path / "AGENTS.md").write_text("mine", encoding="utf-8")
    result = create_workspace(tmp_path, Config("en", ALL))
    assert result.kept == ["AGENTS.md"]
    assert (tmp_path / "AGENTS.md").read_text(encoding="utf-8") == "mine"


def test_second_run_creates_nothing(tmp_path):
    first = create_workspace(tmp_path, Config("pt", ALL))
    second = create_workspace(tmp_path, Config("pt", ALL))
    assert second.created == [] and second.kept == []
    assert len(second.unchanged) == len(first.created)


def test_conflicting_path_writes_nothing(tmp_path):
    (tmp_path / "02-areas").write_text("a file", encoding="utf-8")
    with pytest.raises(InitError):
        create_workspace(tmp_path, Config("en", ALL))
    assert [p.name for p in tmp_path.iterdir()] == ["02-areas"]


def test_copilot_file_is_optional(tmp_path):
    create_workspace(tmp_path, Config("en", ("copilot",), copilot_ide=True))
    copy = (tmp_path / ".github/copilot-instructions.md").read_bytes()
    assert copy == (tmp_path / "AGENTS.md").read_bytes()


def test_cli_rejects_unknown_ai(tmp_path, capsys):
    with pytest.raises(SystemExit) as error:
        main(["init", str(tmp_path / "x"), "--ai", "claude,foo"])
    assert error.value.code == 2
    assert "foo" in capsys.readouterr().err
    assert not (tmp_path / "x").exists()
