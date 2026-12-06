from datetime import datetime, timezone
from pathlib import Path
import sqlite3
import shutil
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.database import Base, create_sqlite_engine
from app.models import GrowthProfileRevision, Task, TaskGrowthContext, TaskPriority, TaskStatus
from app.services.growth_data import create_daily_backup, create_sqlite_backup, list_sqlite_backups
from app.services.growth_migrations import apply_growth_migrations


@pytest.mark.skipif(__import__('os').name != 'nt', reason='Windows filesystem path boundary')
def test_forced_backup_remains_readable_with_a_long_windows_target(test_engine, tmp_path, monkeypatch):
    from app.services import growth_data

    Base.metadata.create_all(test_engine)
    # The directory and temporary name fit MAX_PATH; the old forced filename
    # crosses it. Check the real filesystem, not a mocked rename operation.
    folder = tmp_path / 'backups'
    while len(str(folder)) < 210:
        folder = folder / 'nested-backup'
    monkeypatch.setattr(growth_data, '_backup_dir', lambda engine: folder)
    result = create_sqlite_backup(test_engine, force=True)
    assert result.is_file()
    connection = sqlite3.connect(result)
    try:
        assert connection.execute('PRAGMA integrity_check').fetchone()[0] == 'ok'
    finally:
        connection.close()


def test_existing_task_database_gets_growth_context_without_losing_tasks() -> None:
    directory = Path(__file__).resolve().parents[2] / "scripts" / ".runtime" / f"migration-test-{uuid4().hex}"
    directory.mkdir(parents=True)
    database = directory / "legacy.db"
    engine = create_sqlite_engine(f"sqlite:///{database.as_posix()}")
    Task.__table__.create(engine)
    with Session(engine) as db:
        db.add(Task(
            title="旧课程作业", description=None, duration_minutes=90,
            deadline=datetime(2026, 10, 10, 12, tzinfo=timezone.utc),
            priority=TaskPriority.high, status=TaskStatus.todo,
        ))
        db.commit()

    # Simulate an application restart where create_all adds new tables but leaves old rows untouched.
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        apply_growth_migrations(db)
        task = db.query(Task).one()
        context = db.get(TaskGrowthContext, task.id)
        profile_revision = db.query(GrowthProfileRevision).one()
        assert task.title == "旧课程作业"
        assert context.initial_estimate_minutes == 90
        assert context.family_confirmed is False
        assert context.goal_id is None
        assert profile_revision.version == 1
    engine.dispose()
    shutil.rmtree(directory)


def test_daily_backup_is_idempotent_and_retains_five_integrity_checked_copies(test_engine, monkeypatch) -> None:
    from app.models import PlanningState

    Base.metadata.create_all(test_engine)
    with Session(test_engine) as db:
        db.add(PlanningState(id=1, revision=7))
        db.commit()
    directory = Path(__file__).resolve().parents[2] / "scripts" / ".runtime" / f"backup-test-{uuid4().hex}"
    directory.mkdir(parents=True)
    try:
        monkeypatch.setenv("SGA_BACKUP_DIR", str(directory))
        first = create_daily_backup(test_engine)
        second = create_daily_backup(test_engine)
        assert first == second
        db = sqlite3.connect(first)
        try:
            assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
            assert db.execute("SELECT revision FROM planning_state WHERE id=1").fetchone()[0] == 7
        finally:
            db.close()
        for _ in range(7):
            create_sqlite_backup(test_engine, force=True)

        backups = list_sqlite_backups(test_engine)
        assert len(backups) == 5
    finally:
        from app.services.growth_data import _filesystem_path
        runtime = Path(__file__).resolve().parents[2] / 'scripts' / '.runtime'
        assert directory.resolve().is_relative_to(runtime.resolve())
        shutil.rmtree(_filesystem_path(directory))


def test_forced_backups_do_not_overwrite_when_wall_clock_repeats(test_engine, tmp_path, monkeypatch):
    from app.services import growth_data
    Base.metadata.create_all(test_engine)
    monkeypatch.setenv("SGA_BACKUP_DIR", str(tmp_path / "backups"))

    class CoarseDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return datetime(2026, 10, 14, 10, tzinfo=timezone.utc)

    monkeypatch.setattr(growth_data, "datetime", CoarseDateTime)
    paths = [create_sqlite_backup(test_engine, force=True) for _ in range(7)]
    assert len(set(paths)) == 7
    assert paths[-1].exists()
    assert len(list_sqlite_backups(test_engine)) == 5


def test_backup_target_open_failure_releases_source_connection(test_engine, tmp_path, monkeypatch):
    from app.services import growth_data

    Base.metadata.create_all(test_engine)
    monkeypatch.setenv("SGA_BACKUP_DIR", str(tmp_path / "backups"))
    connect = sqlite3.connect
    sources = []

    def fail_target(database, *args, **kwargs):
        if str(database).endswith(".tmp"):
            raise sqlite3.OperationalError("target unavailable")
        connection = connect(database, *args, **kwargs)
        sources.append(connection)
        return connection

    monkeypatch.setattr(growth_data.sqlite3, "connect", fail_target)
    try:
        with pytest.raises(sqlite3.OperationalError, match="target unavailable"):
            create_sqlite_backup(test_engine, force=True)
        assert len(sources) == 1
        with pytest.raises(sqlite3.ProgrammingError, match="closed"):
            sources[0].execute("SELECT 1")
    finally:
        for connection in sources:
            connection.close()


def test_failed_backup_removes_temporary_database(test_engine, tmp_path, monkeypatch):
    from app.services import growth_data

    Base.metadata.create_all(test_engine)
    # Keep this failure-injection test independent of Windows path limits.
    backup_root = tmp_path.parent / "cleanup-backups"
    monkeypatch.setattr(growth_data, "_backup_dir", lambda engine: backup_root)
    connect = sqlite3.connect

    class FailedSource(sqlite3.Connection):
        def backup(self, target, **kwargs):
            raise sqlite3.OperationalError("backup interrupted")

    def fail_backup(database, *args, **kwargs):
        if kwargs.get("uri"):
            kwargs["factory"] = FailedSource
        return connect(database, *args, **kwargs)

    monkeypatch.setattr(growth_data.sqlite3, "connect", fail_backup)
    with pytest.raises(sqlite3.OperationalError, match="backup interrupted"):
        create_sqlite_backup(test_engine, force=True)
    assert list(backup_root.rglob("*.tmp")) == []
    assert list(backup_root.rglob("*.sqlite")) == []
