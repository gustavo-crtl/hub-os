import os

import pytest

from hub_os.cli import main
from hub_os.init import create_workspace
from hub_os.layout import LANGUAGES, Config
from hub_os.notes import NoteError, Notes

PROJECT = "# Reforma\n\n## Estado atual\n\n- Situação: Ativo\n"


@pytest.fixture
def root(tmp_path):
    create_workspace(tmp_path, Config("pt", ("claude",)))
    (tmp_path / "01-projetos" / "reforma.md").write_bytes(PROJECT.encode())
    return tmp_path


def files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def project(root):
    return (root / "01-projetos" / "reforma.md").read_bytes().decode()


def test_adding_to_a_project_keeps_all_that_was_there(root):
    before = files(root)
    assert Notes(root).add("01-projetos/reforma", ["Usar rolo de lã"]) == (
        "01-projetos/reforma.md",
        False,
        ["- Usar rolo de lã"],
    )
    assert project(root) == PROJECT + "\n## Notas\n\n- Usar rolo de lã\n"
    Notes(root).add("01-projetos\\reforma.md", ["Tinta fosca"])
    assert project(root) == PROJECT + "\n## Notas\n\n- Usar rolo de lã\n- Tinta fosca\n"
    after = files(root)
    assert after.pop("01-projetos/reforma.md") and before.pop("01-projetos/reforma.md")
    assert after == before


@pytest.mark.parametrize("ending", ["", "\n", "\n\n"])
def test_the_end_of_the_file_does_not_matter(root, ending):
    path = root / "02-areas" / "casa.md"
    path.write_bytes(f"# Casa{ending}".encode())
    Notes(root).add("02-areas/casa.md", ["x"])
    assert path.read_bytes() == b"# Casa\n\n## Notas\n\n- x\n"


def test_a_notes_section_in_the_middle_with_bom_and_crlf(root):
    path = root / "02-areas" / "casa.md"
    path.write_bytes("\ufeff# Casa\r\n\r\n## Notas\r\n\r\n- a\r\n\r\n## Fim\r\n".encode())
    Notes(root).add("02-areas/casa.md", ["maçã"])
    assert path.read_bytes() == "\ufeff# Casa\r\n\r\n## Notas\r\n\r\n- a\r\n- maçã\r\n\r\n## Fim\r\n".encode()


def test_a_new_note_has_a_title_and_one_item_per_line(root):
    _, created, _ = Notes(root).add("03-referencias/receitas/sopa-de-abobora", ["1 abóbora", "- 2 cebolas\n* sal\n\n"])
    assert created
    text = (root / "03-referencias" / "receitas" / "sopa-de-abobora.md").read_bytes().decode()
    assert text == "# Sopa de abobora\n\n- 1 abóbora\n- 2 cebolas\n- sal\n"


def test_repeating_the_command_changes_nothing(root):
    Notes(root).add("01-projetos/reforma.md", ["Usar rolo de lã"])
    before = files(root)
    assert Notes(root).add("01-projetos/reforma.md", ["usar rolo de la"])[2] == []
    assert files(root) == before


@pytest.mark.parametrize(
    "path",
    [
        "",
        "tarefas.md",
        "AGENTS.md",
        "00-inbox/x.md",
        "03-referencias",
        "03-referencias/",
        "03-referencias/README.md",
        "03-referencias/../tarefas.md",
        "03-referencias/.x.md",
        "C:/x.md",
        "/tmp/x.md",
        "01-projetos/reforna.md",
        "01-projetos/reforma.md/x.md",
    ],
)
def test_refused_paths_touch_nothing(root, path):
    before = files(root)
    with pytest.raises(NoteError):
        Notes(root).add(path, ["x"])
    assert files(root) == before


@pytest.mark.parametrize("texts", [[""], ["  \n "], ["- "]])
def test_empty_text_is_refused(root, texts):
    with pytest.raises(NoteError):
        Notes(root).add("03-referencias/x.md", texts)
    assert not (root / "03-referencias" / "x.md").exists()


def test_a_file_in_another_encoding_is_refused(root):
    path = root / "02-areas" / "casa.md"
    path.write_bytes("maçã".encode("latin-1"))
    with pytest.raises(NoteError):
        Notes(root).add("02-areas/casa.md", ["x"])
    assert path.read_bytes() == "maçã".encode("latin-1")


@pytest.mark.parametrize("lang", sorted(LANGUAGES))
def test_command_in_each_language(tmp_path, capsys, lang):
    create_workspace(tmp_path, Config(lang, ("claude",)))
    note = f"{LANGUAGES[lang].folders[3]}/x.md"
    command = ["note", "add", note, "- um item", "dois", "--title", "Título", "--path", os.fspath(tmp_path)]
    assert main(command) == 0
    assert capsys.readouterr().out.splitlines()[1:] == ["- um item", "- dois"]
    assert (tmp_path / note).read_text(encoding="utf-8") == "# Título\n\n- um item\n- dois\n"
    assert main(command) == 0
    assert note in capsys.readouterr().out
    assert main(["note", "add", "x.md", "y", "--path", os.fspath(tmp_path)]) == 1
    assert "x.md" in capsys.readouterr().err
