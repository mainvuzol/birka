"""The nightly backup: back up, prove it, encrypt it, keep what the owner keeps.

    python -m scripts.nightly_backup --out /backups

The owner's decisions of 2026-09-30 (business-rules.md, "backups"):

- one backup a day;
- every daily backup kept 7 days, and the first backup of each calendar
  month kept 3 months;
- copies encrypted to the owner's age public key before the owner's own
  computer collects them, so the server can write a copy it can never read
  back.

In order: `scripts.backup_database`, then `scripts.restore_drill` on the
fresh archive, then `age` encrypts it and the plaintext is removed, then
retention. A failed night still keeps its backup — a drill that fails on a
ledger divergence has found a problem in the data, and the copy is still the
best one there is — but it deletes nothing, so a broken job can never eat the
good copies before it.

Without `BIRKA_BACKUP_AGE_RECIPIENTS` the night fails: the owner decided
copies leave the server encrypted, and an unencrypted night is not that.
`--allow-plaintext` exists for tests and first setup only. A key copied
wrong — a character short, a word that is no age public key — fails the
night the same way, whatever `--allow-plaintext` says: the copy is still
made and proven, kept unencrypted, and the owner hears of it that night,
not when the nights stop coming (key-mistakes rehearsal, 2026-12-19).

Each night also reads again every earlier night still kept here, against the
SHA-256 its manifest wrote. One that no longer matches, or is gone, fails the
night (`kept_damaged`), naming it: the owner hears of it that night, and, as
on any failed night, nothing is deleted until someone removes that night's
files. Before, a copy damaged on the server after its night was noticed by
nothing here, and every collection of it failed (server-copy-damaged
rehearsal, 2026-12-19).

Every night ends with `last-run.json` in the directory, and with one row in
the database's `backup_run` — the only thing it ever writes there — which is
how the owner's «Резервні копії» section and the Telegram warning learn of it
(`scripts.backup_watch`). Exit status 0 only if everything above held.

A night that goes wrong must still end, and say so:

- every tool runs under a time limit (`scripts.postgres_tools.run`): a hung
  `pg_dump`, `pg_restore` or `age` is stopped, and its step fails in words;
- two nights never overlap. Each holds a lock in the backup directory for
  its whole run; a night that finds the lock held starts nothing and is
  recorded as failed (`still_running`), so the owner hears that the night
  before has not finished instead of a day's silence;
- under that lock, before its drill, a night drops the scratch copies an
  earlier drill was stopped before dropping (`scripts.restore_drill`).
"""

from __future__ import annotations

import argparse
import asyncio
import calendar
import contextlib
import fcntl
import json
import os
import re
import secrets
import shutil
import sys
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.pool import NullPool

from app.modules.backups.service import record_night
from scripts.backup_database import back_up, sha256
from scripts.postgres_tools import Database, ToolError, run
from scripts.restore_drill import drill, drop_leftovers

DAILY_DAYS = 7
MONTHLY_MONTHS = 3
STAMP = re.compile(r"^birka-(\d{8}T\d{6}Z)\.")
# An age X25519 recipient: "age1" and 58 bech32 characters.
RECIPIENT = re.compile(r"^age1[02-9ac-hj-np-z]{58}$")
# Held by the night running, in the backup directory: the one place every
# night shares, whichever container runs it. Not a night's file, so neither
# retention nor the owner's collection ever touches it.
LOCK_NAME = ".nightly.lock"


@dataclass(frozen=True, slots=True)
class Backup:
    """One night's files, however many of them survive."""

    taken_at: datetime
    files: tuple[Path, ...]
    verified: bool
    # Its encrypted archive is there and its plaintext is gone: the night
    # ended as a good night ends. A night that failed at encryption has a
    # drill that passed, but only its plaintext — which the owner's computer
    # never collects.
    sealed: bool


def months_before(moment: datetime, months: int) -> datetime:
    month = moment.month - months
    year = moment.year + (month - 1) // 12
    month = (month - 1) % 12 + 1
    day = min(moment.day, calendar.monthrange(year, month)[1])
    return moment.replace(year=year, month=month, day=day)


def backups_in(directory: Path) -> list[Backup]:
    """Every night whose files are named as this script names them. Anything
    else in the directory is not ours, and retention never touches it."""
    nights: dict[str, list[Path]] = {}
    for path in directory.iterdir():
        found = STAMP.match(path.name)
        if found and path.is_file():
            nights.setdefault(found.group(1), []).append(path)
    backups = []
    for stamp, files in nights.items():
        report = directory / f"birka-{stamp}.drill.json"
        verified = False
        if report.exists():
            try:
                verified = bool(json.loads(report.read_text()).get("ok"))
            except (OSError, ValueError):
                verified = False
        backups.append(
            Backup(
                taken_at=datetime.strptime(stamp, "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC),
                files=tuple(sorted(files)),
                verified=verified,
                sealed=(directory / f"birka-{stamp}.dump.age").is_file()
                and not (directory / f"birka-{stamp}.dump").exists(),
            )
        )
    return sorted(backups, key=lambda backup: backup.taken_at)


def stem_of(backup: Backup) -> str:
    return f"birka-{backup.taken_at:%Y%m%dT%H%M%SZ}"


def damage_of(directory: Path, backup: Backup) -> str | None:
    """Why `backup`'s archive is no longer the one its night wrote, or None.

    The archive its manifest names — the encrypted one once there is one,
    else the plaintext a night that was not encrypted kept — is read again
    and its SHA-256 compared with the manifest's. A manifest that records
    no sum has nothing to compare: that night is not checked.
    """
    manifest_path = directory / f"{stem_of(backup)}.json"
    if not manifest_path.is_file():
        return None
    try:
        manifest = json.loads(manifest_path.read_text())
    except (OSError, ValueError):
        return f"{manifest_path.name}: cannot be read"
    if not isinstance(manifest, dict):
        return f"{manifest_path.name}: cannot be read"
    if manifest.get("encrypted_archive") and manifest.get("encrypted_sha256"):
        name, recorded = manifest["encrypted_archive"], manifest["encrypted_sha256"]
    elif manifest.get("archive") and manifest.get("archive_sha256"):
        name, recorded = manifest["archive"], manifest["archive_sha256"]
    else:
        return None
    # A name in this directory, whatever the manifest says.
    archive = directory / Path(str(name)).name
    if not archive.is_file():
        return f"{archive.name}: missing"
    try:
        found = sha256(archive)
    except OSError as error:
        return f"{archive.name}: cannot be read: {error}"
    if found != recorded:
        return f"{archive.name}: its SHA-256 is no longer the one its night wrote"
    return None


def to_keep(backups: list[Backup], now: datetime) -> set[datetime]:
    """The owner's retention, as a set of the nights it keeps.

    Every night of the last 7 days. For each calendar month, its first
    night that is *verified and sealed* — its drill passed and its encrypted
    archive is there — while that night is less than 3 months old. A night
    that failed at encryption is verified but not sealed: it is kept only
    with every night, 7 days, plaintext and all, and the month keeps the
    first night the owner's computer has an archive of. A month with no such
    night keeps, as before, its first verified night, or else its first. And
    always the newest night, whatever its age: retention must never leave
    the directory empty.
    """
    if not backups:
        return set()
    kept = {b.taken_at for b in backups if b.taken_at > now - timedelta(days=DAILY_DAYS)}
    months: dict[tuple[int, int], list[Backup]] = {}
    for backup in backups:
        months.setdefault((backup.taken_at.year, backup.taken_at.month), []).append(backup)
    cutoff = months_before(now, MONTHLY_MONTHS)
    for nights in months.values():
        first = next(
            (b for b in nights if b.verified and b.sealed),
            next((b for b in nights if b.verified), nights[0]),
        )
        if first.taken_at > cutoff:
            kept.add(first.taken_at)
    kept.add(backups[-1].taken_at)
    return kept


def prune(directory: Path, now: datetime) -> list[str]:
    backups = backups_in(directory)
    kept = to_keep(backups, now)
    removed = []
    for backup in backups:
        if backup.taken_at not in kept:
            for path in backup.files:
                path.unlink()
                removed.append(path.name)
    return removed


def recipients_from(value: str | None) -> list[str]:
    recipients = [part for part in re.split(r"[\s,]+", value or "") if part]
    for recipient in recipients:
        if not RECIPIENT.fullmatch(recipient):
            raise ValueError(f"Not an age public key: {recipient[:12]}…")
    return recipients


async def encrypt(archive: Path, recipients: list[str]) -> Path:
    """`archive.age`, readable only with a recipient's private key. Written
    beside it first, so a failure leaves only the plaintext."""
    sealed = archive.with_name(archive.name + ".age")
    partial = archive.with_name(f".{archive.name}.age.partial")
    arguments = [argument for recipient in recipients for argument in ("--recipient", recipient)]
    try:
        await run(
            tool_age(),
            "--encrypt",
            *arguments,
            "--output",
            str(partial),
            str(archive),
            step="age",
        )
    except BaseException:
        partial.unlink(missing_ok=True)
        raise
    if partial.stat().st_size == 0:
        partial.unlink()
        raise ToolError("age wrote an empty file")
    partial.rename(sealed)
    return sealed


async def seal(archive: Path, manifest: dict[str, Any], recipients: list[str]) -> Path:
    """The night's archive encrypted, its manifest naming the encrypted one,
    and only then the plaintext gone.

    A night may stop between any two of these, with its server. Whatever is
    there then, the manifest names an archive that is whole: were the
    plaintext to go first, the next nights would call this one damaged and
    tell the owner to delete it (review, 2026-12-25).
    """
    sealed = await encrypt(archive, recipients)
    manifest.update(
        encrypted_archive=sealed.name,
        encrypted_sha256=sha256(sealed),
        encrypted_bytes=sealed.stat().st_size,
        recipients=recipients,
    )
    path = archive.with_suffix(".json")
    written = path.with_name(f".{path.name}.partial")
    written.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True))
    written.rename(path)
    archive.unlink()
    return sealed


def tool_age() -> Path:
    """`BIRKA_AGE`, or `age` on PATH — never `BIRKA_PG_BIN`, which holds only
    PostgreSQL's tools."""
    configured = os.environ.get("BIRKA_AGE") or shutil.which("age")
    if not configured or not Path(configured).exists():
        raise ToolError("age not found; install it or set BIRKA_AGE")
    return Path(configured)


class StillRunningError(Exception):
    """The night before still holds the lock: it has not finished."""


@contextlib.contextmanager
def night_lock(out: Path, started: datetime) -> Iterator[None]:
    """Hold the backup directory's lock for one night, or raise `StillRunningError`.

    `flock`: the kernel lets go of it when the process ends, however it ends,
    so a night that was killed never blocks the next one. The holder writes
    when it started into the file, for the night it turns away to say.
    """
    out.mkdir(parents=True, exist_ok=True)
    path = out / LOCK_NAME
    # Opened for appending, so opening it never wipes what the holder wrote.
    with path.open("a+", encoding="utf-8") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            handle.seek(0)
            holder = handle.read().strip()[:64]
            raise StillRunningError(
                f"the night started at {holder or 'an unknown time'} has not finished "
                f"and still holds {path.name}; this night did not start"
            ) from None
        handle.seek(0)
        handle.truncate()
        handle.write(started.isoformat())
        handle.flush()
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


async def nightly(
    source: Database,
    scratch: Database,
    out: Path,
    *,
    recipients: list[str],
    allow_plaintext: bool = False,
    now: datetime | None = None,
    key_error: str | None = None,
) -> dict[str, Any]:
    """`key_error` is why `BIRKA_BACKUP_AGE_RECIPIENTS` was no key
    (`recipients_from`): the night then encrypts nothing and fails."""
    started = (now or datetime.now(UTC)).astimezone(UTC)
    result: dict[str, Any] = {"started_at": started.isoformat(), "ok": False, "problems": []}
    # One `{"step", "detail"}` for each step that failed, in the order they
    # ran: `still_running` when the night before had not finished,
    # `key_invalid` when the key set is not one, `backup`, `drill` (with the
    # failed `checks`), `encrypt`, `key`, `kept_damaged` (with the `nights`
    # whose archives no longer match), and `record` when the night could not
    # be written to the database.
    problems: list[dict[str, Any]] = result["problems"]
    # Every failure below is reported in last-run.json; none is hidden, and
    # none is raised past it, so the night always leaves its record.
    with contextlib.ExitStack() as held:
        try:
            held.enter_context(night_lock(out, started))
        except StillRunningError as running:
            # Nothing is started beside a night still running: two dumps and
            # two scratch copies at once could fill the disk, and the night
            # running is not disturbed. Recorded, so the owner hears of it.
            problems.append({"step": "still_running", "detail": str(running)})
            return await _record(source, out, result)
        except OSError as error:
            problems.append({"step": "backup", "detail": f"the night's lock: {error}"})
            return await _record(source, out, result)
        return await _night(
            source,
            scratch,
            out,
            result,
            started=started,
            recipients=recipients,
            allow_plaintext=allow_plaintext,
            key_error=key_error,
        )


async def _night(
    source: Database,
    scratch: Database,
    out: Path,
    result: dict[str, Any],
    *,
    started: datetime,
    recipients: list[str],
    allow_plaintext: bool,
    key_error: str | None = None,
) -> dict[str, Any]:
    """The night itself, run under its lock."""
    problems: list[dict[str, Any]] = result["problems"]
    if key_error is not None:
        # Said first, as it was found first: a night whose backup then fails
        # still names the key to fix.
        problems.append(
            {
                "step": "key_invalid",
                "detail": f"not encrypted, the plaintext is kept: {key_error} "
                "in BIRKA_BACKUP_AGE_RECIPIENTS",
            }
        )
    try:
        manifest = await back_up(source, out, now=started)
    except Exception as error:
        problems.append({"step": "backup", "detail": str(error)})
        return await _record(source, out, result)
    stem = manifest["archive"].removesuffix(".dump")
    archive = out / manifest["archive"]
    result["archive"] = manifest["archive"]
    result["bytes"] = manifest["archive_bytes"]
    result["rows"] = sum(manifest["tables"].values())

    dropped: list[str] = []
    try:
        # A drill stopped before it could drop its scratch copy — at its time
        # limit, or with its container — left a whole copy of the shop's data
        # on the server's disk. Dropped before this night makes another.
        dropped = await drop_leftovers(scratch)
        report = await drill(archive, scratch)
    except Exception as error:
        report = {"ok": False, "checks": [], "error": str(error)}
    if dropped:
        report["dropped_leftovers"] = dropped
    (out / f"{stem}.drill.json").write_text(json.dumps(report, ensure_ascii=False, indent=2))
    failed = [check for check in report.get("checks", []) if not check["ok"]]
    result["drill"] = {
        "ok": report["ok"],
        "restore_seconds": report.get("restore_seconds"),
        "failed": [check["name"] for check in failed],
        "dropped_leftovers": dropped,
    }
    if not report["ok"]:
        problems.append(
            {
                "step": "drill",
                "checks": [check["name"] for check in failed],
                "detail": report.get("error")
                or "; ".join(f"{check['name']}: {check['detail']}" for check in failed),
            }
        )

    # A key that is no key was said above: nothing is encrypted to it.
    if recipients and key_error is None:
        try:
            sealed = await seal(archive, manifest, recipients)
        except (ToolError, OSError) as error:
            problems.append(
                {"step": "encrypt", "detail": f"encryption failed, the plaintext is kept: {error}"}
            )
        else:
            result["archive"] = sealed.name
            result["bytes"] = manifest["encrypted_bytes"]
    elif not allow_plaintext and key_error is None:
        problems.append(
            {
                "step": "key",
                "detail": "not encrypted: BIRKA_BACKUP_AGE_RECIPIENTS is not set, and copies "
                "leave the server only encrypted (owner decision, 2026-09-30)",
            }
        )

    # The nights kept from before, each read again (server-copy-damaged
    # rehearsal, 2026-12-19). Tonight's was just proven by its drill.
    earlier = [backup for backup in backups_in(out) if stem_of(backup) != stem]
    damaged = [(backup, found) for backup in earlier if (found := damage_of(out, backup))]
    result["earlier_checked"] = len(earlier)
    if damaged:
        problems.append(
            {
                "step": "kept_damaged",
                "nights": [backup.taken_at.isoformat() for backup, _ in damaged],
                "detail": "; ".join(found for _, found in damaged),
            }
        )

    result["ok"] = not problems
    # Only after a good night: a failing job must never delete the copies
    # that came before it.
    result["pruned"] = prune(out, started) if result["ok"] else []
    return await _record(source, out, result)


async def remember(source: Database, result: dict[str, Any]) -> None:
    """The night's row in `backup_run`, for the owner's section and warning."""
    engine = create_async_engine(source.url, poolclass=NullPool)
    try:
        async with AsyncSession(engine) as session:
            await record_night(session, result)
    finally:
        await engine.dispose()


async def _record(source: Database, out: Path, result: dict[str, Any]) -> dict[str, Any]:
    result["finished_at"] = datetime.now(UTC).isoformat()
    try:
        await remember(source, result)
    except Exception as error:
        # The owner is not told of this night, so it has not held. The
        # watcher still notices: a night missing from the database is an
        # overdue one.
        result["problems"].append({"step": "record", "detail": str(error)})
        result["ok"] = False
    # A name of its own: a night turned away writes its record while the
    # night still running may be finishing its own.
    written = out / f".last-run.{secrets.token_hex(4)}.partial"
    written.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    written.rename(out / "last-run.json")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--out", type=Path, required=True, help="the backup directory")
    parser.add_argument(
        "--allow-plaintext",
        action="store_true",
        help="do not fail without an age recipient (tests and first setup only)",
    )
    arguments = parser.parse_args()
    url = os.environ.get("BIRKA_DATABASE_URL")
    scratch = os.environ.get("BIRKA_RESTORE_SCRATCH_URL")
    if not url or not scratch:
        print("BIRKA_DATABASE_URL and BIRKA_RESTORE_SCRATCH_URL are required", file=sys.stderr)
        return 2
    key_error: str | None = None
    try:
        recipients = recipients_from(os.environ.get("BIRKA_BACKUP_AGE_RECIPIENTS"))
    except ValueError as error:
        # Said at once to whoever runs it by hand, and the night still runs:
        # a night that stopped here wrote nothing, and the owner heard of it
        # only when the nights were overdue, 26 hours on, as a stopped
        # schedule (key-mistakes rehearsal, 2026-12-19).
        print(str(error), file=sys.stderr)
        recipients, key_error = [], str(error)
    arguments.out.mkdir(parents=True, exist_ok=True)
    result = asyncio.run(
        nightly(
            Database(url),
            Database(scratch),
            arguments.out,
            recipients=recipients,
            allow_plaintext=arguments.allow_plaintext,
            key_error=key_error,
        )
    )
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
