"""The owner's retention (2026-09-30): every daily backup 7 days, the first
backup of each calendar month 3 months, and nothing else."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest
from scripts import nightly_backup
from scripts.backup_database import sha256
from scripts.nightly_backup import (
    Backup,
    backups_in,
    damage_of,
    months_before,
    prune,
    recipients_from,
    to_keep,
)

NIGHT = timedelta(days=1)


def at(text: str) -> datetime:
    return datetime.fromisoformat(text).replace(tzinfo=UTC)


def night(moment: datetime, *, verified: bool = True, sealed: bool = True) -> Backup:
    return Backup(taken_at=moment, files=(), verified=verified, sealed=sealed)


def write_night(directory: Path, moment: datetime, *, ok: bool = True) -> None:
    stem = f"birka-{moment:%Y%m%dT%H%M%SZ}"
    (directory / f"{stem}.dump.age").write_bytes(b"sealed")
    (directory / f"{stem}.json").write_text("{}")
    (directory / f"{stem}.drill.json").write_text(json.dumps({"ok": ok}))


def write_night_failed_at_encryption(directory: Path, moment: datetime) -> list[str]:
    """Made and drilled, then `age` refused the key: the plaintext is kept,
    readable by its owner only, with no encrypted archive beside it."""
    stem = f"birka-{moment:%Y%m%dT%H%M%SZ}"
    plaintext = directory / f"{stem}.dump"
    plaintext.write_bytes(b"the whole database")
    plaintext.chmod(0o600)
    (directory / f"{stem}.json").write_text("{}")
    (directory / f"{stem}.drill.json").write_text(json.dumps({"ok": True}))
    return sorted([f"{stem}.drill.json", f"{stem}.dump", f"{stem}.json"])


@pytest.mark.parametrize(
    ("moment", "expected"),
    [
        ("2026-09-30T03:00:00", "2026-06-30T03:00:00"),
        ("2026-05-31T03:00:00", "2026-02-28T03:00:00"),
        ("2028-05-31T03:00:00", "2028-02-29T03:00:00"),
        ("2026-02-15T03:00:00", "2025-11-15T03:00:00"),
        ("2026-01-01T00:00:00", "2025-10-01T00:00:00"),
    ],
)
def test_three_months_back_is_a_calendar_step(moment, expected):
    assert months_before(at(moment), 3) == at(expected)


def test_the_last_seven_days_are_all_kept():
    now = at("2026-09-30T03:30:00")
    nights = [night(now - NIGHT * days) for days in range(10, -1, -1)]
    kept = to_keep(nights, now)
    assert {now - NIGHT * days for days in range(7)} <= kept
    assert now - NIGHT * 8 not in kept


def test_the_first_of_each_month_is_kept_three_months():
    now = at("2026-09-30T03:30:00")
    nights = [
        night(at("2026-06-01T03:00:00")),  # older than 3 months on the 30th of September
        night(at("2026-07-01T03:00:00")),
        night(at("2026-07-02T03:00:00")),
        night(at("2026-08-01T03:00:00")),
        night(at("2026-09-01T03:00:00")),
        night(at("2026-09-15T03:00:00")),
        night(now),
    ]
    assert to_keep(nights, now) == {
        at("2026-07-01T03:00:00"),
        at("2026-08-01T03:00:00"),
        at("2026-09-01T03:00:00"),
        now,
    }


def test_a_month_keeps_its_first_proven_backup_over_its_first():
    now = at("2026-09-30T03:30:00")
    failed = night(at("2026-08-01T03:00:00"), verified=False)
    proven = night(at("2026-08-02T03:00:00"))
    assert to_keep([failed, proven, night(now)], now) == {proven.taken_at, now}
    # With nothing proven in the month, its first night is still better than none.
    assert failed.taken_at in to_keep([failed, night(now)], now)


def test_a_month_keeps_its_first_sealed_night_over_one_that_failed_at_encryption():
    """A night that failed at encryption has a drill that passed, but only
    its plaintext: the month keeps the first night the owner's computer has
    an archive of, and the failed one goes with the daily nights."""
    now = at("2026-09-30T03:30:00")
    plaintext = night(at("2026-08-01T03:00:00"), sealed=False)
    sealed = night(at("2026-08-02T03:00:00"))
    assert to_keep([plaintext, sealed, night(now)], now) == {sealed.taken_at, now}
    # A month with no sealed, proven night keeps its first proven one, as before.
    assert plaintext.taken_at in to_keep([plaintext, night(now)], now)


def test_the_newest_backup_is_never_deleted_however_old():
    now = at("2026-09-30T03:30:00")
    lone = night(at("2025-01-10T03:00:00"))
    assert to_keep([lone], now) == {lone.taken_at}
    assert to_keep([], now) == set()


def test_a_year_of_nights_keeps_at_most_ten_copies_and_every_promise():
    """Night after night for a year: at most 7 daily and 3 monthly copies;
    every night of the last week; each month's first night for 3 months."""
    now = at("2026-01-01T03:00:00")
    taken: list[datetime] = []
    history: list[Backup] = []
    for _ in range(366):
        taken.append(now)
        history.append(night(now))
        kept = to_keep(history, now)
        history = [b for b in history if b.taken_at in kept]
        held = {b.taken_at for b in history}

        assert len(history) <= 10
        assert {t for t in taken if t > now - 7 * NIGHT} <= held
        firsts: dict[tuple[int, int], datetime] = {}
        for moment in taken:
            firsts.setdefault((moment.year, moment.month), moment)
        assert {f for f in firsts.values() if f > months_before(now, 3)} <= held
        now += NIGHT


def test_prune_deletes_only_this_scripts_files(tmp_path):
    now = at("2026-09-30T03:30:00")
    write_night(tmp_path, at("2026-01-05T03:00:00"))
    write_night(tmp_path, now)
    foreign = [tmp_path / "notes.txt", tmp_path / "birka-latest.dump", tmp_path / "last-run.json"]
    for path in foreign:
        path.write_text("keep me")

    removed = prune(tmp_path, now)

    assert sorted(removed) == [
        "birka-20260105T030000Z.drill.json",
        "birka-20260105T030000Z.dump.age",
        "birka-20260105T030000Z.json",
    ]
    assert all(path.exists() for path in foreign)
    assert [b.taken_at for b in backups_in(tmp_path)] == [now]


def test_a_night_reads_as_proven_only_from_its_own_drill_report(tmp_path):
    write_night(tmp_path, at("2026-09-01T03:00:00"), ok=False)
    write_night(tmp_path, at("2026-09-02T03:00:00"))
    (tmp_path / "birka-20260903T030000Z.dump.age").write_bytes(b"no report")
    assert [b.verified for b in backups_in(tmp_path)] == [False, True, False]


def test_a_night_reads_as_sealed_only_with_its_archive_and_without_its_plaintext(tmp_path):
    write_night(tmp_path, at("2026-09-01T03:00:00"))
    write_night_failed_at_encryption(tmp_path, at("2026-09-02T03:00:00"))
    write_night(tmp_path, at("2026-09-03T03:00:00"))
    (tmp_path / "birka-20260903T030000Z.dump").write_bytes(b"left beside its archive")
    assert [(b.verified, b.sealed) for b in backups_in(tmp_path)] == [
        (True, True),
        (True, False),
        (True, False),
    ]


def test_prune_lets_a_night_failed_at_encryption_go_with_the_daily_nights(tmp_path):
    """The month's first night failed at encryption; the key was back the
    next night. Its plaintext, manifest and drill report stay its 7 days,
    then leave; the month keeps its first sealed night."""
    failed_at = at("2026-09-01T03:15:00")
    failed = write_night_failed_at_encryption(tmp_path, failed_at)

    removed_by_night = []
    for days in range(1, 9):
        write_night(tmp_path, failed_at + NIGHT * days)
        removed_by_night.append(prune(tmp_path, failed_at + NIGHT * days))

    assert removed_by_night[:6] == [[]] * 6, "kept its 7 days, as every night is"
    assert sorted(removed_by_night[6]) == failed
    assert removed_by_night[7] == [], "the month's first sealed night is kept"
    assert not (tmp_path / "birka-20260901T031500Z.dump").exists()
    left = backups_in(tmp_path)
    assert left[0].taken_at == at("2026-09-02T03:15:00")
    assert all(b.sealed for b in left)


def write_recorded_night(directory: Path, moment: datetime, *, sealed: bool = True) -> Path:
    """A night as the script leaves it: its archive, and its manifest with
    the archive's SHA-256 — the encrypted one's once it was encrypted."""
    stem = f"birka-{moment:%Y%m%dT%H%M%SZ}"
    manifest: dict[str, object] = {"archive": f"{stem}.dump", "archive_sha256": "0" * 64}
    if sealed:
        archive = directory / f"{stem}.dump.age"
        archive.write_bytes(b"sealed, as age wrote it")
        manifest |= {"encrypted_archive": archive.name, "encrypted_sha256": sha256(archive)}
    else:
        archive = directory / f"{stem}.dump"
        archive.write_bytes(b"the whole database")
        manifest["archive_sha256"] = sha256(archive)
    (directory / f"{stem}.json").write_text(json.dumps(manifest))
    (directory / f"{stem}.drill.json").write_text(json.dumps({"ok": True}))
    return archive


def only_night(directory: Path) -> Backup:
    [backup] = backups_in(directory)
    return backup


@pytest.mark.parametrize("sealed", [True, False])
def test_a_night_whose_archive_is_as_its_manifest_wrote_is_whole(tmp_path, sealed):
    write_recorded_night(tmp_path, at("2026-12-12T03:00:00"), sealed=sealed)
    assert damage_of(tmp_path, only_night(tmp_path)) is None


@pytest.mark.parametrize("sealed", [True, False])
def test_a_night_whose_archive_changed_after_its_night_is_damaged(tmp_path, sealed):
    """4 KiB zeroed on the server's disk, as the 2026-12-19 rehearsal did:
    the encrypted archive, or the plaintext a night not encrypted kept."""
    archive = write_recorded_night(tmp_path, at("2026-12-12T03:00:00"), sealed=sealed)
    archive.write_bytes(archive.read_bytes()[:4] + b"\0" * 8)
    assert damage_of(tmp_path, only_night(tmp_path)) == (
        f"{archive.name}: its SHA-256 is no longer the one its night wrote"
    )


def test_a_night_whose_archive_is_gone_is_damaged(tmp_path):
    archive = write_recorded_night(tmp_path, at("2026-12-12T03:00:00"))
    archive.unlink()
    (tmp_path / "birka-20261212T030000Z.dump").write_bytes(b"not the archive its manifest names")
    assert damage_of(tmp_path, only_night(tmp_path)) == f"{archive.name}: missing"


def test_a_night_whose_manifest_cannot_be_read_is_damaged(tmp_path):
    write_recorded_night(tmp_path, at("2026-12-12T03:00:00"))
    (tmp_path / "birka-20261212T030000Z.json").write_text('{"encrypted_sha256": ')
    assert damage_of(tmp_path, only_night(tmp_path)) == (
        "birka-20261212T030000Z.json: cannot be read"
    )


def test_a_night_whose_manifest_records_no_sum_is_not_checked(tmp_path):
    write_night(tmp_path, at("2026-12-12T03:00:00"))
    assert damage_of(tmp_path, only_night(tmp_path)) is None


def test_an_archive_is_only_ever_looked_for_beside_its_manifest(tmp_path):
    """A manifest's name is a name in this directory, never a path."""
    archive = write_recorded_night(tmp_path, at("2026-12-12T03:00:00"))
    manifest = tmp_path / "birka-20261212T030000Z.json"
    written = json.loads(manifest.read_text())
    written["encrypted_archive"] = f"../elsewhere/{archive.name}"
    manifest.write_text(json.dumps(written))
    assert damage_of(tmp_path, only_night(tmp_path)) is None


@pytest.mark.parametrize("stopped_at", range(1, 6))
async def test_a_night_stopped_while_it_is_encrypted_is_never_called_damaged(
    tmp_path, monkeypatch, stopped_at
):
    """The server gone at each write of the encrypting: what is left is a
    night whose manifest names an archive that is whole (review, 2026-12-25)."""
    archive = write_recorded_night(tmp_path, at("2026-12-25T03:00:00"), sealed=False)
    manifest = json.loads(archive.with_suffix(".json").read_text())
    done = 0

    def one_more() -> None:
        nonlocal done
        done += 1
        if done == stopped_at:
            raise KeyboardInterrupt

    async def age(*arguments: str, step: str) -> None:
        one_more()
        Path(arguments[arguments.index("--output") + 1]).write_bytes(b"sealed, as age wrote it")

    for name in ("rename", "unlink", "write_text"):
        real = getattr(Path, name)

        def told(path, *arguments, real=real, **options):
            one_more()
            return real(path, *arguments, **options)

        monkeypatch.setattr(Path, name, told)
    monkeypatch.setattr(nightly_backup, "run", age)
    monkeypatch.setattr(nightly_backup, "tool_age", lambda: "age")

    # Five writes: age's own, its name, the manifest, its name, the plaintext gone.
    with pytest.raises(KeyboardInterrupt):
        await nightly_backup.seal(archive, manifest, ["age1" + "q" * 58])

    assert damage_of(tmp_path, only_night(tmp_path)) is None


def test_only_age_public_keys_are_accepted_as_recipients():
    key = "age1" + "q" * 58
    assert recipients_from(f" {key},{key} ") == [key, key]
    assert recipients_from(None) == []
    for wrong in ["age1short", "ssh-ed25519 AAAA", "AGE1" + "Q" * 58, "age1" + "b" * 58]:
        with pytest.raises(ValueError, match="Not an age public key"):
            recipients_from(wrong)
