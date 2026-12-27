import os

import pytest

from hub_os.cli import main
from hub_os.inbox import Inbox, InboxError
from hub_os.init import create_workspace
from hub_os.layout import LANGUAGES, Config


@pytest.fixture
def root(tmp_path):
    create_workspace(tmp_path, Config("pt", ("claude",)))
    (tmp_path / "00-inbox" / "ideia.md").write_bytes("Ideia: maçã\r\n".encode())
    return tmp_path


def files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_items_leaves_out_the_readme_and_hidden_files(root):
    (root / "00-inbox" / ".gitkeep").touch()
    assert Inbox(root).items() == ["ideia.md"]


@pytest.mark.parametrize(
    "name, folder, target",
    [
        ("ideia.md", None, "04-arquivo/inbox/ideia.md"),
        ("00-inbox/ideia.md", "03-referencias", "03-referencias/ideia.md"),
        (".\\00-inbox\\ideia.md", "02-areas\\casa\\", "02-areas/casa/ideia.md"),
        ("IDÉIA.md", "./01-projetos/reforma/", "01-projetos/reforma/ideia.md"),
    ],
)
def test_move_changes_only_the_place_of_the_file(root, name, folder, target):
    before = files(root)
    assert Inbox(root).move(name, folder) == target
    before[target] = before.pop("00-inbox/ideia.md")
    assert files(root) == before


@pytest.mark.parametrize(
    "name", ["README.md", "readme.md", "00-inbox/README.md", "", "..", "../tarefas.md", "sub/x.md", "C:x.md", "nada.md"]
)
def test_refused_names_touch_nothing(root, name):
    before = files(root)
    with pytest.raises(InboxError):
        Inbox(root).move(name)
    assert files(root) == before


@pytest.mark.parametrize(
    "folder",
    ["", ".", "00-inbox", "outra", "..", "03-referencias/../..", "03-referencias/nova.md", "/tmp", "C:/x", ".claude"],
)
def test_refused_folders_touch_nothing(root, folder):
    before = files(root)
    with pytest.raises(InboxError):
        Inbox(root).move("ideia.md", folder)
    assert files(root) == before


def test_a_file_in_the_way_of_the_folder_is_refused(root):
    (root / "03-referencias" / "nota").write_text("x", encoding="utf-8")
    with pytest.raises(InboxError):
        Inbox(root).move("ideia.md", "03-referencias/nota/sub")


def test_a_loose_file_among_the_projects_is_refused(root):
    before = files(root)
    with pytest.raises(InboxError, match="arquivo do projeto"):
        Inbox(root).move("ideia.md", "01-projetos/")
    assert files(root) == before


def test_move_never_overwrites(root):
    (root / "03-referencias" / "ideia.md").write_text("outra", encoding="utf-8")
    before = files(root)
    with pytest.raises(InboxError, match="já existe"):
        Inbox(root).move("ideia.md", "03-referencias")
    assert files(root) == before


def test_repeating_a_move_says_where_the_file_is(root):
    Inbox(root).move("ideia.md")
    with pytest.raises(InboxError, match="04-arquivo/inbox/ideia.md"):
        Inbox(root).move("ideia.md")


@pytest.mark.parametrize("lang", sorted(LANGUAGES))
def test_command_in_each_language(tmp_path, capsys, lang):
    create_workspace(tmp_path, Config(lang, ("claude",)))
    inbox, *_, archive = LANGUAGES[lang].folders
    (tmp_path / inbox / "x.md").touch()
    path = ["--path", os.fspath(tmp_path)]
    assert main(["inbox", "list", *path]) == 0
    assert capsys.readouterr().out == "x.md\n"
    assert main(["inbox", "move", "x.md", *path]) == 0
    assert f"{archive}/inbox/x.md" in capsys.readouterr().out
    assert main(["inbox", "move", "README.md", *path]) == 1
    assert "README.md" in capsys.readouterr().err
    assert main(["inbox", "list", *path]) == 0
    assert "x.md" not in capsys.readouterr().out


def test_folder_without_config(tmp_path, capsys):
    assert main(["inbox", "list", "--path", os.fspath(tmp_path)]) == 1
    assert ".hub-os.json" in capsys.readouterr().err
