import io

import pytest

from hub_os.cli import main
from hub_os.doctor import check_workspace
from hub_os.owner import hub_name


class Terminal(io.StringIO):
    def isatty(self):
        return True


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Ana Souza", "Hub OS(AS)"),
        ("ana de souza", "Hub OS(AS)"),
        ("Érica D'Ávila", "Hub OS(ÉD)"),
        ("Ana", "Hub OS(A)"),
        ("../ <Souza>", "Hub OS(S)"),
        ("", "Hub OS"),
    ],
)
def test_hub_name(name, expected):
    assert hub_name(name) == expected


@pytest.mark.parametrize(("lang", "line"), [("pt", "- Nome: Ana Souza"), ("en", "- Name: Ana Souza")])
def test_asks_the_name_and_uses_it(tmp_path, monkeypatch, lang, line):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.stdin", Terminal("  Ana   Souza \n"))
    assert main(["init", "--lang", lang, "--copilot-ide"]) == 0
    root = tmp_path / "Hub OS(AS)"
    assert line in (root / "AGENTS.md").read_text(encoding="utf-8").splitlines()
    assert (root / "README.md").read_text(encoding="utf-8").startswith("# Hub OS(AS)\n\n")
    assert check_workspace(root)[1] == []


def test_a_given_folder_keeps_its_name(tmp_path):
    root = tmp_path / "my-hub"
    assert main(["init", str(root), "--name", "Ana Souza"]) == 0
    assert (root / "README.md").read_text(encoding="utf-8").startswith("# Hub OS(AS)\n")


def test_the_name_can_be_skipped(tmp_path, monkeypatch):
    monkeypatch.setattr("sys.stdin", Terminal("\n\n"))
    assert main(["init", str(tmp_path / "hub")]) == 0
    assert "- Name:\n" in (tmp_path / "hub/AGENTS.md").read_text(encoding="utf-8")


def test_does_not_ask_without_a_terminal_or_in_an_existing_hub(tmp_path, monkeypatch):
    def fail(prompt):
        raise AssertionError("asked")

    monkeypatch.setattr("builtins.input", fail)
    monkeypatch.setattr("sys.stdin", io.StringIO())
    assert main(["init", str(tmp_path / "hub")]) == 0
    monkeypatch.setattr("sys.stdin", Terminal())
    assert main(["init", str(tmp_path / "hub")]) == 0


def test_no_folder_and_no_name_creates_nothing(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.stdin", Terminal())
    assert main(["init"]) == 1
    assert "--name" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    ("answers", "tasks_file"),
    [
        ("pt\nAna Souza\n", "tarefas.md"),
        ("PT-BR\nAna Souza\n", "tarefas.md"),
        ("\nAna Souza\n", "tasks.md"),
        ("fr\npt\nAna Souza\n", "tarefas.md"),
    ],
)
def test_asks_the_language_before_the_name(tmp_path, monkeypatch, answers, tasks_file):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.stdin", Terminal(answers))
    assert main(["init"]) == 0
    assert (tmp_path / "Hub OS(AS)" / tasks_file).is_file()


def test_a_second_run_keeps_the_language_of_the_hub(tmp_path):
    root = tmp_path / "hub"
    assert main(["init", str(root), "--lang", "pt"]) == 0
    before = sorted(root.rglob("*"))
    assert main(["init", str(root)]) == 0
    assert sorted(root.rglob("*")) == before


def test_a_broken_config_is_reported(tmp_path, capsys):
    (tmp_path / ".hub-os.json").write_text("{", encoding="utf-8")
    assert main(["init", str(tmp_path)]) == 1
    assert ".hub-os.json" in capsys.readouterr().err
