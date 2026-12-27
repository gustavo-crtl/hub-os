"""Name of the hub, from the name of its owner: Ana Souza -> Hub OS(AS)."""

from __future__ import annotations

HUB_NAME = "Hub OS"
# Small words inside surnames are not part of the initials: Ana de Souza is AS.
PARTICLES = {"da", "das", "de", "do", "dos", "e", "del", "di", "la", "van", "von", "of"}


def clean_name(name: str) -> str:
    """Put the name on one line, since it goes into a list item of AGENTS.md."""
    return " ".join(name.split())


def initials(name: str) -> str:
    letters = []
    for word in name.split():
        if word.lower() in PARTICLES:
            continue
        # Only letters and digits, because the result becomes a folder name.
        letters.append(next((char for char in word if char.isalnum()), ""))
    return "".join(letters).upper()


def hub_name(name: str) -> str:
    letters = initials(name)
    return f"{HUB_NAME}({letters})" if letters else HUB_NAME
