"""Do two PostgreSQL images sort a shop's names alike? Starts each with the
server's own `initdb` arguments, has it sort every character PostgreSQL holds
and 200 000 made-up names (Ukrainian, Latin, other Cyrillic, digits, the
signs people type), and says what moved.

Usage: compare_rules.py <old image> <new image>
"""

from __future__ import annotations

import bisect
import random
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

DOCKER = str(Path.home() / ".docker/bin/docker")
ARGS = "--encoding=UTF8 --locale-provider=icu --icu-locale=uk-UA --locale=C.UTF-8"
PIECES = ("абвгґдеєжзиіїйклмнопрстуфхцчшщьюя", "abcdefghijklmnopqrstuvwxyz",
          "ёыъэáéíóúàâäöüßçñłśżžčšřÿøåæœĞğışŞIİ", "0123456789")
SIGNS = " -'’ʼ«»\"“”()/.,+&№%:;!?*#@₴$€×°–—_=\\|<>[]{}~^`…·•©®™½¼"


def names(count: int = 200_000) -> list[str]:
    chance = random.Random(7)
    made: set[str] = set()
    while len(made) < count:
        words = []
        for _ in range(chance.randint(1, 4)):
            pool = PIECES[0] if chance.random() < 0.6 else "".join(PIECES)
            word = "".join(chance.choice(pool) for _ in range(chance.randint(1, 9)))
            words.append((word.capitalize() if chance.random() < 0.5 else word) + chance.choice(SIGNS if chance.random() < 0.5 else " "))
        made.add("".join(words).strip())
    return sorted(made)


def sorted_by(image: str, name: str, typed: list[str]) -> tuple[str, list[int], list[str]]:
    run = lambda *a, **k: subprocess.run([DOCKER, *a], capture_output=True, text=True, check=True, **k).stdout  # noqa: E731
    run("run", "-d", "--rm", "--name", name, "-e", "POSTGRES_PASSWORD=x", "-e", f"POSTGRES_INITDB_ARGS={ARGS}", image)
    try:
        psql = lambda sql, **k: run("exec", "-i", name, "psql", "-h", "127.0.0.1", "-U", "postgres", "-qAtc", sql, **k)  # noqa: E731
        for _ in range(60):
            if subprocess.run([DOCKER, "exec", name, "psql", "-h", "127.0.0.1", "-U", "postgres", "-c", "select 1"],
                              capture_output=True).returncode == 0:
                break
            time.sleep(1)
        rules = psql("SELECT datcollversion FROM pg_database WHERE datname = 'postgres'").strip()
        chars = psql("SELECT i FROM (SELECT i, chr(i) t FROM generate_series(32, 131071) i "
                     "WHERE i NOT BETWEEN 55296 AND 63743) c ORDER BY t")
        psql("CREATE TABLE n (t text)")
        psql("COPY n FROM STDIN", input="\n".join(t.replace("\\", "\\\\") for t in typed) + "\n")
        return rules, [int(i) for i in chars.split()], psql("SELECT t FROM n ORDER BY t").splitlines()
    finally:
        subprocess.run([DOCKER, "stop", "-t", "1", name], capture_output=True)


def moved(old: list[int], new: list[int]) -> list[int]:
    """The fewest characters that changed their place among the others."""
    known = [i for i in old if unicodedata.category(chr(i)) != "Cn"]
    place = {i: k for k, i in enumerate(new)}
    tails: list[int] = []
    ends: list[int] = []
    before = [-1] * len(known)
    for k, i in enumerate(known):
        j = bisect.bisect_left(tails, place[i])
        tails[j : j + 1] = [place[i]]
        ends[j : j + 1] = [k]
        before[k] = ends[j - 1] if j else -1
    kept, k = set(), ends[-1]
    while k != -1:
        kept.add(k)
        k = before[k]
    return [i for k, i in enumerate(known) if k not in kept]


typed = names()
old, new = (sorted_by(image, f"birka-compare-{n}", typed) for n, image in enumerate(sys.argv[1:3]))
print(f"rules: {old[0]} -> {new[0]}")
gone = moved(old[1], new[1])
print(f"characters that moved: {len(gone)}, of them below U+2500: {sum(i < 0x2500 for i in gone)}")
for i in [i for i in gone if i < 0x2500]:
    print(f"  U+{i:04X} {chr(i)} {unicodedata.name(chr(i), '?')}")
everyday = [c for c in gone if chr(c) in "".join(PIECES) + "".join(PIECES).upper() + SIGNS]
print(f"letters, digits and signs a shop types that moved: {[chr(c) for c in everyday] or 'none'}")
print(f"{len(typed)} made-up names: {'the same order' if old[2] == new[2] else 'ANOTHER ORDER'}")
