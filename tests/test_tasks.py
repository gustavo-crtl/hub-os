import os
import subprocess
import sys
from pathlib import Path

import pytest

from hub_os.cli import main
from hub_os.init import create_workspace
from hub_os.layout import LANGUAGES, Config
from hub_os.tasks import TaskError, TaskFile

TASKS = """# Tarefas

## Entrada

- [ ] Trocar o filtro de água no dia 2027-01-05
- [ ] Ver curso de cerâmica
  Nota: turma da manhã
- [ ] Receita da sopa: 1 abóbora

## Planejada

- [ ] Pagar o seguro | quando: 2026-12-22 | prazo fixo

## Fazendo

- [ ] Medir as paredes | projeto: reforma | quando: 2026-12-24 | nota: levar trena

## Feita

- [x] Escolher a cor | feita: 2026-12-23
"""


@pytest.fixture
def root(tmp_path):
    create_workspace(tmp_path, Config("pt", ("claude",)))
    (tmp_path / "01-projetos" / "reforma.md").write_text("# Reforma\n", encoding="utf-8")
    (tmp_path / "tarefas.md").write_bytes(TASKS.encode())
    return tmp_path


def read(root):
    return (root / "tarefas.md").read_bytes().decode()


def test_plan_moves_the_task_and_nothing_else(root):
    TaskFile(root).plan("trocar o filtro", "2027-01-05", rename="Trocar o filtro de água")
    line = "- [ ] Trocar o filtro de água no dia 2027-01-05\n"
    seguro = "- [ ] Pagar o seguro | quando: 2026-12-22 | prazo fixo\n"
    expected = TASKS.replace(line, "").replace(seguro, seguro + "- [ ] Trocar o filtro de água | quando: 2027-01-05\n")
    assert read(root) == expected


def test_plan_keeps_the_stage_and_the_other_fields_of_a_task_in_progress(root):
    TaskFile(root).plan("Medir as paredes", "2026-12-28")
    assert read(root) == TASKS.replace("quando: 2026-12-24", "quando: 2026-12-28")


def test_notes_follow_their_task(root):
    TaskFile(root).plan("Ver curso", "2027-02-01", project="reforma", fixed=True)
    moved = "- [ ] Ver curso de cerâmica | projeto: reforma | quando: 2027-02-01 | prazo fixo\n  Nota: turma da manhã\n"
    assert moved + "\n## Fazendo" in read(root)
    TaskFile(root).discard("Ver curso de cerâmica")
    assert "cerâmica" not in read(root) and "turma" not in read(root)


def test_emptying_and_refilling_a_section_keeps_the_layout(root):
    for title in ("Trocar", "Ver curso", "Receita"):
        TaskFile(root).discard(title)
    assert "## Entrada\n\n## Planejada\n" in read(root)
    TaskFile(root).add("Ligar")
    assert "## Entrada\n\n- [ ] Ligar\n\n## Planejada\n" in read(root)


@pytest.mark.parametrize("lang", sorted(LANGUAGES))
def test_add_to_a_new_workspace(tmp_path, lang):
    create_workspace(tmp_path, Config(lang, ("claude",)))
    language = LANGUAGES[lang]
    TaskFile(tmp_path).add("Água")
    TaskFile(tmp_path).add("Call", when="2027-01-02", fixed=True)
    _, when, fixed = language.task_fields
    assert [(t.stage, t.title, t.fields) for t in TaskFile(tmp_path).tasks()] == [
        (language.stages[0], "Água", []),
        (language.stages[1], "Call", [f"{when}: 2027-01-02", fixed]),
    ]


def test_bom_and_windows_newlines_are_kept(root):
    (root / "tarefas.md").write_bytes(b"\xef\xbb\xbf" + TASKS.replace("\n", "\r\n").encode())
    TaskFile(root).discard("Receita")
    expected = TASKS.replace("- [ ] Receita da sopa: 1 abóbora\n", "").replace("\n", "\r\n")
    assert (root / "tarefas.md").read_bytes() == b"\xef\xbb\xbf" + expected.encode()


@pytest.mark.parametrize(
    "change",
    [
        lambda t: t.discard("Não existe"),
        lambda t: t.discard("Escolher a cor"),
        lambda t: t.discard(""),
        lambda t: t.discard("P r"),
        lambda t: t.plan("Receita", "05/01/2027"),
        lambda t: t.plan("Receita", "20270105"),
        lambda t: t.plan("Receita", "2027-01-05", project="fantasma"),
        lambda t: t.plan("Receita", "2027-01-05", project="README"),
        lambda t: t.plan("Receita", "2027-01-05", rename="Pagar o seguro"),
        lambda t: t.add("pagar o SEGURO"),
        lambda t: t.add("a | b"),
        lambda t: t.add("a\nb"),
    ],
)
def test_refused_changes_leave_the_file_alone(root, change):
    with pytest.raises(TaskError):
        change(TaskFile(root))
    assert read(root) == TASKS
    assert not list(root.glob(".tarefas*"))


def test_ambiguous_start_is_refused_but_an_exact_title_wins(root):
    TaskFile(root).add("Pagar")
    TaskFile(root).add("Pagar o seguro da casa")
    with pytest.raises(TaskError, match="mais de uma"):
        TaskFile(root).discard("Pagar o")
    TaskFile(root).discard("Pagar")
    assert "- [ ] Pagar\n" not in read(root) and "Pagar o seguro da casa" in read(root)


def test_missing_section_is_refused(root):
    text = TASKS.replace("## Planejada", "## Outra")
    (root / "tarefas.md").write_bytes(text.encode())
    with pytest.raises(TaskError, match="Planejada"):
        TaskFile(root).plan("Receita", "2027-01-05")
    assert read(root) == text


def test_file_with_another_encoding_is_refused(root):
    (root / "tarefas.md").write_bytes(TASKS.encode("cp1252"))
    with pytest.raises(TaskError, match="UTF-8"):
        TaskFile(root)


def test_command_line(root, tmp_path, capsys):
    path = ["--path", str(root)]
    assert main(["task", "list", *path]) == 0
    listed = capsys.readouterr().out
    assert "Entrada: Ver curso de cerâmica" in listed and "Escolher a cor" not in listed
    assert main(["task", "add", "Ligar", "--when", "2026-12-30", *path]) == 0
    assert "Criada em Planejada: - [ ] Ligar | quando: 2026-12-30" in capsys.readouterr().out
    assert main(["task", "discard", "Nada", *path]) == 1
    assert "nenhuma tarefa aberta" in capsys.readouterr().err
    assert main(["task", "list", "--path", str(root / "02-areas")]) == 1


def test_piped_output_is_utf8(root):
    source = str(Path(__file__).parents[1] / "src")
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")} | {"PYTHONPATH": source}
    command = [sys.executable, "-m", "hub_os", "task", "list", "--path", str(root)]
    result = subprocess.run(command, capture_output=True, env=env, check=True)
    assert "Ver curso de cerâmica" in result.stdout.decode("utf-8")
