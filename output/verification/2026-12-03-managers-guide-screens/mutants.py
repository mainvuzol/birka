"""Put the managers' guide back one stale word at a time: the check must fail each.

Each mutant restores a word the 2026-10-11 guide used and the redesigned
screens no longer show, or breaks the guide's one link; check_guides.py
must report it. Run from the repo root: python -I mutants.py <root>
(the guide is restored after each run, whatever happens).
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
GUIDE = ROOT / ".ai/project-memory/managers-stock-uk.md"
CHECK = [sys.executable, "-I", str(Path.cwd() / "output/verification/2026-10-11-launch-guide-uk/check_guides.py"), str(ROOT)]

M = [
    ("receiving's button as it was", "«Записати прихід · …»", "«Прийняти на склад»"),
    ("a correction's button as it was", "«Записати · …». Кожне", "«Записати коригування». Кожне"),
    ("a stocktake's list as it was", "«Не пораховані …»", "«Ще не пораховані»"),
    ("an open stocktake's button as it was", "«Продовжити»", "«Продовжити інвентаризацію»"),
    ("a store's price removed as it was", "«Прибрати ціну «…»»", "«Прибрати ціну магазину»"),
    ("a price saved as it was", "«Зберегти · …»", "«Зберегти ціну»"),
    ("«Брак»'s inspection as it was", "«Оглядає …»", "«На перевірці:»"),
    ("the link points nowhere", "(paper-when-the-server-is-down.md)", "(paper.md)"),
]
caught = 0
original = GUIDE.read_bytes()
try:
    for name, old, new in M:
        text = original.decode()
        if text.count(old) != 1:
            print(f"- {name}: NOT APPLIED ({text.count(old)} matches)")
            continue
        GUIDE.write_text(text.replace(old, new, 1))
        run = subprocess.run(CHECK, capture_output=True, text=True)
        ok = run.returncode != 0
        caught += ok
        why = next((l for l in run.stdout.splitlines() if l.startswith("MISS")), "")
        print(f"- {name}: {'caught' if ok else 'SURVIVED'} {why[:150]}")
finally:
    GUIDE.write_bytes(original)
print(f"{caught} of {len(M)} caught")
sys.exit(0 if caught == len(M) else 1)
