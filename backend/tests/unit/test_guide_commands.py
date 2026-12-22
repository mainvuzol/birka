"""The administrator's Ukrainian pages give the English runbooks' commands.

The English pages are the source, and the ones rehearsed. A command changed
there and not in the Ukrainian page would be typed on a bad day as it no
longer is; so every line of every block here must be one of theirs, comments
and the words in `<…>` aside. Links are followed too, to the heading.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

MEMORY = Path(__file__).resolve().parents[3] / ".ai/project-memory"
SOURCES = ("server-runbook.md", "backup-restore-runbook.md")
PAGES = ("server-setup-uk.md", "server-update-uk.md")
BLOCK = re.compile(r"^ *```[a-z]*\n(.*?)^ *```$", re.M | re.S)


def as_typed(line: str) -> str:
    line = re.split(r"\s+#(?= )", line.strip())[0]
    return " ".join(re.sub(r"<[^<>]+>", "<>", line).split())


def commands(text: str) -> list[str]:
    lines = [as_typed(line) for block in BLOCK.findall(text) for line in block.splitlines()]
    return [line for line in lines if line and not line.startswith("#")]


def anchors(text: str) -> set[str]:
    """As GitHub names a heading: its letters, digits and hyphens, in small."""
    return {
        re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")
        for heading in re.findall(r"^#+ (.+)$", text, re.M)
    }


@pytest.mark.parametrize("page", PAGES)
def test_every_command_is_the_english_runbooks_own(page: str) -> None:
    english = "\n".join((MEMORY / name).read_text() for name in SOURCES)
    known = set(commands(english))
    # Some are given there in the text, between backticks.
    prose = BLOCK.sub("", english)
    known |= {as_typed(" ".join(span.split())) for span in re.findall(r"`([^`]+)`", prose)}
    given = commands((MEMORY / page).read_text())

    assert len(given) > 20
    assert [line for line in given if line not in known] == []


def section(text: str, heading: str) -> str:
    """From the heading to the next one of any level."""
    start = text.index(f"\n{heading}\n") + 1
    after = re.search(r"^#+ ", text[start + len(heading) :], re.M)
    return text[start : start + len(heading) + after.start()] if after else text[start:]


@pytest.mark.parametrize(
    ("heading", "holds"),
    [
        ("## 1. Нова версія", "docker image prune -f"),
        ("### Код і схема", "alembic downgrade"),
        ("### 3б. На цьому самому сервері", "docker volume rm birka_db_data"),
    ],
)
def test_what_can_lose_the_shops_data_is_given_whole_and_in_order(heading: str, holds: str) -> None:
    """The runbook's block, though the page may stop between its parts."""
    english = (MEMORY / "server-runbook.md").read_text()
    [block] = [block for block in BLOCK.findall(english) if holds in block]
    whole = commands(f"```sh\n{block}```\n")
    given = commands(section((MEMORY / "server-update-uk.md").read_text(), heading))

    start = given.index(whole[0])
    assert given[start : start + len(whole)] == whole


@pytest.mark.parametrize("page", PAGES)
def test_every_link_leads_to_its_page_and_heading(page: str) -> None:
    text = (MEMORY / page).read_text()
    lost = []
    for link in re.findall(r"\]\(([^)\s]+)\)", text):
        if link.startswith("http"):
            continue
        name, _, heading = link.partition("#")
        target = (MEMORY / name) if name else MEMORY / page
        if not target.exists() or (heading and heading not in anchors(target.read_text())):
            lost.append(link)
    assert lost == []


def test_a_comment_and_a_placeholder_are_not_the_command() -> None:
    assert as_typed("  git checkout <коміт>   # не вдалося — зупиніться") == "git checkout <>"
    assert as_typed("docker compose pull db caddy") != as_typed("docker compose pull db")
