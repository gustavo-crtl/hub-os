"""Keeps the example and the two languages in step with the templates."""

import re
from pathlib import Path

from hub_os.doctor import check_workspace
from hub_os.init import build_files
from hub_os.layout import LANGUAGES, SKILL_DIRS, TEMPLATES, Config

DEMO = Path(__file__).parents[1] / "examples" / "workspace-demo"


def test_demo_is_healthy():
    assert check_workspace(DEMO)[1] == []


def test_demo_has_the_current_skills():
    for name, content in build_files(Config("en", tuple(SKILL_DIRS))).items():
        if "/skills/" in name:
            assert (DEMO / name).read_text(encoding="utf-8") == content, name


def test_agents_md_names_every_skill_and_folder():
    for lang, language in LANGUAGES.items():
        text = (TEMPLATES / lang / "AGENTS.md").read_text(encoding="utf-8")
        for name in (*language.skills, *language.folders, language.tasks_file):
            assert f"`{name}" in text, (lang, name)


def test_languages_have_the_same_structure():
    def headings(path):
        return re.findall(r"^#+", path.read_text(encoding="utf-8"), re.MULTILINE)

    pt, en = LANGUAGES["pt"], LANGUAGES["en"]
    pairs = [(f"pt/{f}", f"en/{f}") for f in ("AGENTS.md", "README.md")]
    pairs += [(f"pt/{pt.tasks_file}", f"en/{en.tasks_file}")]
    pairs += [(f"skills/pt/{a}/SKILL.md", f"skills/en/{b}/SKILL.md") for a, b in zip(pt.skills, en.skills, strict=True)]
    for a, b in pairs:
        assert headings(TEMPLATES / a) == headings(TEMPLATES / b), (a, b)


def test_tasks_file_uses_the_stages_of_agents_md():
    stages = {"pt": ["Entrada", "Planejada", "Fazendo", "Feita"], "en": ["Inbox", "Planned", "Doing", "Done"]}
    files = [(lang, TEMPLATES / lang / LANGUAGES[lang].tasks_file) for lang in stages] + [("en", DEMO / "tasks.md")]
    for lang, path in files:
        sections = re.findall(r"^## (.+)$", path.read_text(encoding="utf-8"), re.MULTILINE)
        assert sections == stages[lang], path
        agents = (TEMPLATES / lang / "AGENTS.md").read_text(encoding="utf-8")
        for stage in stages[lang]:
            assert f"| {stage} |" in agents, (lang, stage)
