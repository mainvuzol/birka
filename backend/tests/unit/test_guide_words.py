"""The guides printed for the shops name the app's own buttons.

A seller holding the page looks for the words on it. When a screen's words
change, its guide is wrong the same day and nobody hears of it: here the
guide's «…» is looked for in the app's source, its comments aside.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[3]
MEMORY = ROOT / ".ai" / "project-memory"
SOURCE = ROOT / "frontend" / "src"
QUOTED = re.compile(r"«([^«»]+)»")

#: What a guide quotes that is no word of a screen: a section's name in
#: another case, what is written on the paper, or put together as it is shown
#: (`cash/Kept.tsx`: «Видачу» and «ще не підтверджено»).
NOT_ON_A_SCREEN = {
    "sellers-day-uk.md": set[str](),
    "managers-stock-uk.md": set[str](),
    "paper-when-the-server-is-down.md": {
        "Боргах",
        "Звіті",
        "у телефоні — <ваше ім’я>",
        "на полиці немає",
        "внесок не прийнято, гроші повернемо покупцю",
        "Видачу ще не підтверджено",
    },
}


def plain(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\\u00a0", " "))


def app_words() -> str:
    said = []
    for path in sorted(SOURCE.rglob("*.ts*")):
        text = re.sub(r"/\*.*?\*/", " ", path.read_text(), flags=re.DOTALL)
        said.append(re.sub(r"(?m)^\s*//.*$", " ", text))
    return plain("\n".join(said))


def named_in(guide: Path) -> set[str]:
    """What the page names, from the line it is printed from."""
    printed = guide.read_text().split("\n---\n", 1)[-1]
    return {plain(words).strip() for words in QUOTED.findall(printed)}


@pytest.mark.parametrize("guide", sorted(NOT_ON_A_SCREEN))
def test_every_button_a_guide_names_is_in_the_app(guide: str) -> None:
    app = app_words()
    named = named_in(MEMORY / guide)

    # «Повернути покупцю …»: the page's «…» stands for a sum or a name.
    missing = {
        words
        for words in named
        if not all(part.strip(" .·") in app for part in words.split("…") if part.strip(" .·"))
    }

    assert len(named) >= 10
    assert missing - NOT_ON_A_SCREEN[guide] == set()
    # A word the page no longer quotes leaves the list too.
    assert NOT_ON_A_SCREEN[guide] - missing == set()
