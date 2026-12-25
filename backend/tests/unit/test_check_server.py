"""`infra/check-server.sh`: is this server ready for Birka?

A pretend server: the tools it asks (`docker`, `timedatectl`, `getent`,
`curl`, `df`, …) are first on its PATH, the kernel's tables are files, and
`infra/` is a copy with an `.env` of its own. Each test breaks one thing and
reads what the script says of it.

The tools are made once and read what to answer from the test's own files:
macOS looks into every program it has not run before, a quarter of a second
each.
"""

from __future__ import annotations

import os
import shutil
import stat
import subprocess
from base64 import b64encode
from pathlib import Path

import pytest

INFRA = Path(__file__).resolve().parents[3] / "infra"
PASSWORD = "owner0owner0owner0owner0owner0owner0owner0="
APP_PASSWORD = "app0app0app0app0app0app0app0app0app0app0app0="
#: As `openssl rand -base64 48` gives it. Made here, not written: a session
#: secret the repository writes must be one a server refuses (test_config.py).
SECRET = b64encode(bytes(range(200, 248))).decode()
TOKEN = "1234567890:not-a-real-token-only-its-form-000"
KEY = "age1" + "q" * 58
SETTINGS = {
    "BIRKA_APP_ENV": "production",
    "BIRKA_DOMAIN": "shop.example.com",
    "POSTGRES_PASSWORD": PASSWORD,
    "BIRKA_APP_DB_PASSWORD": APP_PASSWORD,
    "BIRKA_TELEGRAM_BOT_TOKEN": TOKEN,
    "BIRKA_SESSION_SECRET": SECRET,
    "BIRKA_BACKUP_AGE_RECIPIENTS": KEY,
    "BIRKA_ADMIN_TELEGRAM_IDS": "123456789",
    "BIRKA_HEARTBEAT_URL": "https://hc.example.com/ping/abc",
    "BIRKA_SENTRY_DSN": "",
}
TOOLS = ("uname", "docker", "timedatectl", "hostname", "getent", "curl", "df")
NOBODY_LISTENS = "  sl  local_address rem_address   st\n"


class PretendServer:
    def __init__(self, root: Path, tools: Path) -> None:
        self.infra = root / "infra"
        self.bin = tools
        self.answers = root / "answers"
        self.proc = root / "proc"
        self.infra.mkdir()
        self.answers.mkdir()
        (self.proc / "net").mkdir(parents=True)
        shutil.copy(INFRA / "check-server.sh", self.infra)
        (self.infra / "Caddyfile").write_text("")
        (self.infra / "Caddyfile").chmod(0o644)
        self.settings(**SETTINGS)
        (self.proc / "cpuinfo").write_text("processor : 0\nprocessor : 1\n")
        (self.proc / "meminfo").write_text("MemTotal:        1992000 kB\n")
        for table in ("tcp", "tcp6", "udp", "udp6"):
            (self.proc / "net" / table).write_text(NOBODY_LISTENS)
        self.docker()
        self.tool("uname", "case $1 in -s) echo Linux ;; -m) echo x86_64 ;; esac")
        self.tool(
            "timedatectl", "case $3 in NTPSynchronized) echo yes ;; *) echo Europe/Kyiv ;; esac"
        )
        self.tool("hostname", "echo 203.0.113.7 172.17.0.1")
        self.dns("203.0.113.7")
        self.tool("curl", "exit 0")
        self.disk(size_gb=40, free_gb=30)

    def tool(self, name: str, body: str) -> None:
        assert name in TOOLS
        (self.answers / name).write_text(f"{body}\n")

    def docker(self, version: str = "28.0.1", caddy: str = "", config: int = 0) -> None:
        self.tool(
            "docker",
            'case "$1 $2" in\n'
            f'  "version --format") echo "{version}" ;;\n'
            f'  "info --format") echo "{self.infra}" ;;\n'
            f'  "ps -q") printf "%s" "{caddy}" ;;\n'
            f'  "compose config") exit {config} ;;\n'
            "esac",
        )

    def dns(self, *v4: str, v6: str = "::ffff:203.0.113.7") -> None:
        four = "\n".join(f"echo '{a} STREAM shop.example.com'" for a in v4) or "exit 2"
        six = f"echo '{v6} STREAM shop.example.com'" if v6 else "exit 2"
        self.tool("getent", f"case $1 in ahostsv4)\n{four} ;;\nahostsv6)\n{six} ;; esac")

    def disk(self, *, size_gb: float, free_gb: float) -> None:
        size, free = int(size_gb * 1048576), int(free_gb * 1048576)
        self.tool("df", f"echo header\necho '/dev/vda1 {size} {size - free} {free} 1% /'")

    def listens(self, table: str, port: str, state: str) -> None:
        line = f"   0: 00000000:{port} 00000000:0000 {state} 00000000:00000000\n"
        (self.proc / "net" / table).write_text(NOBODY_LISTENS + line)

    def settings(self, **values: str) -> None:
        env = self.infra / ".env"
        env.write_text("".join(f"{name}={value}\n" for name, value in values.items()))
        env.chmod(0o600)

    def change(self, **values: str) -> None:
        self.settings(**{**SETTINGS, **values})

    def check(self) -> tuple[int, str]:
        done = subprocess.run(  # noqa: S603
            ["/bin/sh", str(self.infra / "check-server.sh")],
            env={
                "PATH": f"{self.bin}:/usr/bin:/bin",
                "BIRKA_CHECK_PROC": str(self.proc),
                "ANSWERS": str(self.answers),
            },
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        assert done.stderr == ""
        return done.returncode, done.stdout


@pytest.fixture(scope="module")
def tools(tmp_path_factory: pytest.TempPathFactory) -> Path:
    where = tmp_path_factory.mktemp("bin")
    for name in TOOLS:
        (where / name).write_text('#!/bin/sh\n. "$ANSWERS/${0##*/}"\n')
        (where / name).chmod(0o755)
    return where


@pytest.fixture
def server(tmp_path: Path, tools: Path) -> PretendServer:
    return PretendServer(tmp_path, tools)


def fixes(said: str) -> list[str]:
    return [line for line in said.splitlines() if line.startswith("FIX")]


def test_a_ready_server_has_nothing_to_fix(server: PretendServer) -> None:
    code, said = server.check()

    assert fixes(said) == []
    assert code == 0
    assert said.endswith("Nothing to fix. Go on with step 3.\n")
    # What it cannot see it says, rather than calling it checked.
    assert [line for line in said.splitlines() if line.startswith("look")] == [
        "look  not seen from here: whether the hosting's own firewall lets 80 and 443 in "
        "(443 over UDP too)"
    ]


def test_before_the_settings_it_judges_the_machine_alone(server: PretendServer) -> None:
    (server.infra / ".env").unlink()

    code, said = server.check()

    assert code == 0
    assert "there is none yet: server-runbook.md, step 2" in said
    assert said.endswith("Nothing to fix. The settings are still to come.\n")


@pytest.mark.parametrize(
    ("version", "words"),
    [
        ("27.5.1", "Docker Engine 27.5.1: 28 or later is needed"),
        ("", "Docker's engine does not answer you"),
    ],
)
def test_docker_too_old_or_silent(server: PretendServer, version: str, words: str) -> None:
    server.docker(version)

    code, said = server.check()

    assert code == 1
    assert len(fixes(said)) == 1
    assert words in fixes(said)[0]


def test_a_small_server_is_told_not_refused(server: PretendServer) -> None:
    (server.proc / "cpuinfo").write_text("processor : 0\n")
    (server.proc / "meminfo").write_text("MemTotal:        1000000 kB\n")
    server.disk(size_gb=10, free_gb=8)

    code, said = server.check()

    assert code == 0
    assert "look  1 processor(s) seen" in said
    assert "look  976 MB of memory" in said
    assert "is 10 GB, 8 free: the runbook estimates 20" in said


@pytest.mark.parametrize(("size", "free"), [(40, 2), (100, 14)])
def test_a_disk_the_watcher_would_call_low(server: PretendServer, size: int, free: int) -> None:
    """The bot's own limit: under 3 GiB or 15 % (`incidents.is_low`)."""
    server.disk(size_gb=size, free_gb=free)

    code, said = server.check()

    assert code == 1
    assert f"has {free} GB free of {size}" in fixes(said)[0]


def test_the_clock_and_its_zone(server: PretendServer) -> None:
    server.tool("timedatectl", "case $3 in NTPSynchronized) echo no ;; *) echo Etc/UTC ;; esac")

    code, said = server.check()

    assert code == 1
    assert "the clock is not synchronized" in fixes(said)[0]
    assert "the time zone is Etc/UTC: sudo timedatectl set-timezone Europe/Kyiv" in fixes(said)[1]


@pytest.mark.parametrize(
    ("table", "port", "state", "named"),
    [
        ("tcp", "0050", "0A", "port 80."),
        ("tcp6", "01BB", "0A", "port 443."),
        ("udp", "01BB", "07", "port 443/udp."),
    ],
)
def test_a_port_another_program_holds(
    server: PretendServer, table: str, port: str, state: str, named: str
) -> None:
    server.listens(table, port, state)

    code, said = server.check()

    assert code == 1
    assert named in fixes(said)[0]
    # On an installed server the holder is Birka's own Caddy.
    server.docker(caddy="0123456789ab")
    assert server.check()[0] == 0


def test_a_visitor_on_the_port_does_not_hold_it(server: PretendServer) -> None:
    server.listens("tcp", "01BB", "01")  # an open connection, not a listener

    assert server.check()[0] == 0


def test_a_site_that_does_not_answer_is_named(server: PretendServer) -> None:
    server.tool("curl", 'case "$*" in *api.telegram.org*) exit 28 ;; esac')

    code, said = server.check()

    assert code == 1
    assert "no answer from: api.telegram.org." in fixes(said)[0]


@pytest.mark.parametrize(
    ("domain", "words"),
    [
        ("", "BIRKA_DOMAIN is not set"),
        ("localhost", "BIRKA_DOMAIN is not set"),
        ("https://shop.example.com", "the name alone"),
        ("shop.example.com/", "the name alone"),
        ("203.0.113.7", "an address, not a name"),
    ],
)
def test_a_domain_written_wrong(server: PretendServer, domain: str, words: str) -> None:
    server.change(BIRKA_DOMAIN=domain)

    code, said = server.check()

    assert code == 1
    assert len(fixes(said)) == 1
    assert words in fixes(said)[0]


def test_the_domains_records(server: PretendServer) -> None:
    server.dns()
    assert "the domain has no address yet" in fixes(server.check()[1])[0]

    server.dns("127.0.1.1")
    assert "remove its line from /etc/hosts" in fixes(server.check()[1])[0]

    server.dns("203.0.113.7", "198.51.100.1")
    assert "several addresses (198.51.100.1 203.0.113.7)" in fixes(server.check()[1])[0]

    server.dns("203.0.113.7", v6="2001:db8::7")
    assert "the domain has an AAAA record: remove it" in fixes(server.check()[1])[0]

    # A server behind its hosting's own translation does not know its address.
    server.dns("198.51.100.1")
    code, said = server.check()
    assert code == 0
    assert "look  the domain points at 198.51.100.1; this server calls itself 203.0.113.7" in said


@pytest.mark.parametrize(
    ("setting", "value", "words"),
    [
        ("BIRKA_APP_ENV", "local", "the API will not start"),
        ("POSTGRES_PASSWORD", "", "POSTGRES_PASSWORD is empty"),
        ("POSTGRES_PASSWORD", "short", "POSTGRES_PASSWORD is shorter than 32"),
        ("BIRKA_APP_DB_PASSWORD", "p@ss" * 10, "breaks the database's address"),
        ("BIRKA_APP_DB_PASSWORD", "pa$s" * 10, "breaks the database's address"),
        ("BIRKA_APP_DB_PASSWORD", PASSWORD, "are the same"),
        ("BIRKA_SESSION_SECRET", "", "BIRKA_SESSION_SECRET is empty"),
        ("BIRKA_SESSION_SECRET", "too-short", "the API will not start"),
        ("BIRKA_SESSION_SECRET", "short # made by openssl rand -base64 48", "only a part of it"),
        ("BIRKA_SESSION_SECRET", "ab$cd" * 10, "only a part of it"),
        ("BIRKA_TELEGRAM_BOT_TOKEN", "", "@BotFather gives it"),
        ("BIRKA_TELEGRAM_BOT_TOKEN", "@birka_bot", "is not a bot's token"),
        ("BIRKA_BACKUP_AGE_RECIPIENTS", "", "every nightly backup would fail"),
        ("BIRKA_BACKUP_AGE_RECIPIENTS", KEY[:-1], "not a public age key"),
        ("BIRKA_BACKUP_AGE_RECIPIENTS", f"{KEY},{KEY}x", "not a public age key"),
        ("BIRKA_ADMIN_TELEGRAM_IDS", "@admin", "digits separated by commas"),
        ("BIRKA_HEARTBEAT_URL", "hc.example.com/ping", "the whole address"),
    ],
)
def test_a_setting_left_or_filled_wrong(
    server: PretendServer, setting: str, value: str, words: str
) -> None:
    server.change(**{setting: value})

    code, said = server.check()

    assert code == 1
    assert len(fixes(said)) == 1
    assert words in fixes(said)[0]


def test_what_the_app_takes_is_not_refused(server: PretendServer) -> None:
    """Quotes, a Windows line end, two keys, ids apart as the app reads them;
    the last line of a name wins, as in compose."""
    server.change(
        BIRKA_DOMAIN='"shop.example.com"',
        POSTGRES_PASSWORD=f"{PASSWORD}\r",
        BIRKA_BACKUP_AGE_RECIPIENTS=f"{KEY}, {KEY}",
        BIRKA_ADMIN_TELEGRAM_IDS="123456789; 987654321",
    )
    env = server.infra / ".env"
    env.write_text(f"BIRKA_SESSION_SECRET=\n{env.read_text()}")

    code, said = server.check()

    assert fixes(said) == []
    assert code == 0


def test_the_owners_private_key_never_stays(server: PretendServer) -> None:
    server.change(BIRKA_BACKUP_AGE_RECIPIENTS=f"{KEY}\n# AGE-SECRET-KEY-1PRETEND")

    code, said = server.check()

    assert code == 1
    assert "the owner's PRIVATE key is in it" in fixes(said)[0]
    assert "AGE-SECRET-KEY-1PRETEND" not in said


def test_who_may_read_the_files(server: PretendServer) -> None:
    (server.infra / ".env").chmod(0o644)
    (server.infra / "Caddyfile").chmod(0o600)

    code, said = server.check()

    assert code == 1
    assert "infra/Caddyfile is not readable by everyone" in fixes(said)[0]
    assert "others on the server may read it: chmod 600" in fixes(said)[1]


def test_compose_refuses_the_file(server: PretendServer) -> None:
    server.docker(config=1)

    code, said = server.check()

    assert code == 1
    assert "compose does not take it" in fixes(said)[0]


def test_it_prints_no_value_and_writes_nothing(server: PretendServer) -> None:
    def everything() -> dict[str, tuple[int, bytes]]:
        return {
            str(path): (stat.S_IMODE(path.stat().st_mode), path.read_bytes())
            for path in sorted(server.infra.parent.rglob("*"))
            if path.is_file()
        }

    # Wrong ones too: a setting refused is named, never shown.
    before_and_after: list[object] = []
    for changed in (
        {},
        {"POSTGRES_PASSWORD": "pa$$word-half", "BIRKA_TELEGRAM_BOT_TOKEN": "12:zzz"},
    ):
        server.change(**changed)
        before = everything()
        said = server.check()[1]
        before_and_after.append(before == everything())
        for name, value in {**SETTINGS, **changed}.items():
            if name not in ("BIRKA_APP_ENV", "BIRKA_DOMAIN") and value:
                assert value not in said, name
    assert before_and_after == [True, True]


def test_every_setting_the_server_needs_is_checked() -> None:
    """A setting added to `.env.example` is judged here, or named as one that
    may stay as it is."""
    script = (INFRA / "check-server.sh").read_text()
    named = {
        line.split("=", 1)[0]
        for line in (INFRA / ".env.example").read_text().splitlines()
        if "=" in line and not line.startswith("#")
    }
    may_stay = {"BIRKA_EDGE_SUBNET", "POSTGRES_USER", "POSTGRES_DB"}

    assert {name for name in named - may_stay if name not in script} == set()
    assert may_stay <= named


def test_the_script_needs_only_a_plain_shell() -> None:
    for shell in ("/bin/sh", "/bin/dash"):
        if os.path.exists(shell):
            subprocess.run([shell, "-n", str(INFRA / "check-server.sh")], check=True)  # noqa: S603
