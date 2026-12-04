"""The phones' driver before and after CodeQL's fix find the same elements.

After the runs of 2026-12-04, `phones.mjs` stopped taking a pattern
({"re": "^…"}) and takes words that a name starts with ({"starts": "…"}),
escaped; the two loose matches became Playwright's own text match. Its
error answer is now the error's message alone.

This starts the driver as committed with the runs (2db4c5c6) and the driver
as it is now, side by side in headless Chromium. Both draw one page: every
name and text the rehearsal scripts matched by a pattern, with near misses
beside each. Each locator is counted in both, then the error answers are
tried. No server, no app: only the matching.

Run: ~/.cache/birka-runtime/python/bin/python -I check_matchers.py
It writes matchers.md beside it.
"""

from __future__ import annotations

import json
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
HOME = Path.home()
BEFORE = "2db4c5c6"
NODE_PATH = "/usr/local/bin:/opt/homebrew/bin:/usr/bin"

# The page: what each pattern was for, and near misses beside it.
PAGE = """
<section role="group" aria-label="Лоран шоколад шоколад">
  <button>L · 3</button><button>XL · 1</button><button>Розмір L · 2</button>
  <button>M, вільно 2</button><button>XM, вільно 1</button><button>ML, вільно 0</button>
</section>
<button>Оформити повернення: Марсель чорний чорний · 48, 1 шт.</button>
<button>Оформити повернення: Марсель чорний чорний · 480, 1 шт.</button>
<button>Оформити повернення: Марсель чорний чорний · 50, 1 шт.</button>
<button>З паперу · Повернути покупцю 1 500,00 грн</button>
<button>Повернути покупцю</button>
<button>Відкрити борг: Ірина Винна, 900 грн</button>
<button>Відкрити борг: Ірина</button>
<p>Внесок 200,00 грн з паперу записано.</p>
<p>Внесок 2000,00 грн з паперу записано.</p>
<p>Внесок 200,00 грн з паперу записано вчора.</p>
<h2>Внесок ще не підтверджено</h2>
<h2>Внесок підтверджено</h2>
"""


def role(kind, name=None, exact=True):
    opts = {} if name is None else {"name": name, "exact": exact} if isinstance(name, str) else {"name": name}
    return ["role", kind, opts]


def text(t, exact=False):
    return ["text", t, {"exact": exact} if isinstance(t, str) else {}]


GROUP = role("group", "Лоран шоколад шоколад")
# (what, the locator as run, the locator now), as each script has it.
CASES = [
    ("old till's size L", [GROUP, role("button", {"re": "^L · "})], [GROUP, role("button", {"starts": "L · "})]),
    ("new till's size M", [GROUP, role("button", {"re": "^M, вільно"})], [GROUP, role("button", {"starts": "M, вільно"})]),
    ("a return's line",
     [role("button", {"re": "^Оформити повернення: Марсель чорний чорний · 48,"})],
     [role("button", {"starts": "Оформити повернення: Марсель чорний чорний · 48,"})]),
    ("paper return's button",
     [role("button", {"re": "^З паперу · Повернути покупцю"})],
     [role("button", {"starts": "З паперу · Повернути покупцю"})]),
    ("a debt", [role("button", {"re": "^Відкрити борг: Ірина Винна"})],
     [role("button", {"starts": "Відкрити борг: Ірина Винна"})]),
    ("payment recorded (no-break spaces)",
     [text({"re": r"Внесок 200,00\sгрн з паперу записано"})],
     [text("Внесок 200,00 грн з паперу записано")]),
    ("payment held", [role("heading", {"re": "ще не підтверджено"})],
     [role("heading", "ще не підтверджено", exact=False)]),
]


class Driver:
    def __init__(self, script: Path, port: int, err: Path) -> None:
        self.port = port
        node = shutil.which("node", path=NODE_PATH)
        self.proc = subprocess.Popen(
            [node, str(script)],
            env={"PATH": f"{NODE_PATH}:/bin", "HOME": str(HOME), "FRONTEND": str(REPO / "frontend"),
                 "BASE": "https://localhost:1", "BOT_TOKEN": "not-a-token", "PORT": str(port),
                 "PLAYWRIGHT_BROWSERS_PATH": str(HOME / ".cache/birka-runtime/browsers")},
            stdout=subprocess.DEVNULL, stderr=open(err, "w"))
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=1).close()
                break
            except OSError:
                time.sleep(0.2)
        else:
            raise RuntimeError(f"the driver on {port} never started")

    def raw(self, op: str, **command) -> dict:
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}/", method="POST",
                                         data=json.dumps({"op": op, **command}).encode())
        with urllib.request.urlopen(request, timeout=60) as answer:
            return json.loads(answer.read())

    def do(self, op: str, **command):
        said = self.raw(op, **command)
        if not said["ok"]:
            raise RuntimeError(f"{op}: {said['error'][:300]}")
        return said["value"]

    def quit(self) -> None:
        try:
            self.raw("quit")
        finally:
            self.proc.wait(timeout=10)


def names(driver: Driver, loc: list) -> list[str]:
    n = driver.do("count", phone="p", loc=loc)
    return [driver.do("text", phone="p", loc=[*loc, ["nth", i]]) for i in range(n)]


def main() -> int:
    lines = ["# The phones' driver before and after CodeQL's fix", "",
             f"Before: `phones.mjs` at `{BEFORE}`, as the runs used it. After: as it is now.", "",
             "| What | Before | After | Same |", "|---|---|---|---|"]
    same_all = True
    with tempfile.TemporaryDirectory() as tmp:
        before = Path(tmp) / "phones.mjs"
        before.write_text(subprocess.run(
            ["git", "show", f"{BEFORE}:output/verification/2026-12-04-phone-going-back/phones.mjs"],
            cwd=REPO, check=True, capture_output=True, text=True).stdout, encoding="utf-8")
        old = Driver(before, 58991, Path(tmp) / "before.err")
        new = Driver(HERE / "phones.mjs", 58992, Path(tmp) / "after.err")
        try:
            for d in (old, new):
                d.do("new", phone="p", tg=1, name="Перевірка")
                d.do("eval", phone="p", js=f"document.body.innerHTML = {json.dumps(PAGE)}")
            for what, was, now in CASES:
                a, b = names(old, was), names(new, now)
                same = a == b and len(a) >= 1
                same_all &= same
                lines.append(f"| {what} | {' / '.join(a) or '—'} | {' / '.join(b) or '—'} | {'yes' if same else 'NO'} |")
            # The words are matched as written now: a dot is a dot.
            dot = new.do("count", phone="p", loc=[role("button", {"starts": "L.·"})])
            lines += ["", f"After, `{{\"starts\": \"L.·\"}}` finds {dot} button(s): the dot is not a pattern."]
            same_all &= dot == 0
            # The error answers: the message alone.
            missing = new.raw("click", phone="p", loc=[role("button", "Немає такої")], timeout=300)
            unknown = new.raw("nope")
            first = missing["error"].splitlines()[0]
            lines += ["", "Errors after:",
                      f"- a button that is not there: ok={missing['ok']}, «{first}»;",
                      f"- an op that does not exist: ok={unknown['ok']}, «{unknown['error']}»."]
            same_all &= (not missing["ok"] and "Timeout 300ms exceeded" in missing["error"]
                         and "    at " not in missing["error"]
                         and unknown == {"ok": False, "error": "no such op: nope"})
        finally:
            old.quit()
            new.quit()
    lines += ["", f"**{'Every case the same.' if same_all else 'A case differs.'}**", ""]
    (HERE / "matchers.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0 if same_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
