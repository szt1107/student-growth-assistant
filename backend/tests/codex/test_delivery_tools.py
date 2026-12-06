"""Delivery tools must work with explicit data targets and source archives."""
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]


def test_timetable_apply_requires_explicit_database(tmp_path):
    source = tmp_path / 'courses.json'
    source.write_text(json.dumps({'semester_week_1_monday': '2026-08-31', 'course_entries': [
        {'course': 'Example', 'weekday': 3, 'weeks_raw': '1周', 'start_time': '10:00', 'end_time': '12:00'}],
        'practice_entries': []}), encoding='utf-8')
    target = tmp_path / 'account.db'
    result = subprocess.run([sys.executable, str(ROOT / 'scripts/import_timetable.py'),
        '--source', str(source), '--apply', '--database', str(target)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    from sqlalchemy import select
    from sqlalchemy.orm import Session
    from app.database import create_sqlite_engine
    from app.models import TimeRule
    engine = create_sqlite_engine('sqlite:///' + target.as_posix())
    with Session(engine) as db:
        assert db.scalar(select(TimeRule.title)) == 'Example'
    engine.dispose()
    refused = subprocess.run([sys.executable, str(ROOT / 'scripts/import_timetable.py'),
        '--source', str(source), '--apply'], capture_output=True, text=True)
    assert refused.returncode == 2
    assert '--database' in refused.stderr


def test_benchmark_archive_does_not_require_git(tmp_path, monkeypatch, capsys):
    main = runpy.run_path(str(ROOT / 'scripts/scheduling_benchmark.py'))['main']
    monkeypatch.setitem(main.__globals__, 'ROOT', tmp_path)
    monkeypatch.setattr(sys, 'argv', ['benchmark', '--cases', 'impossible', '--repeats', '1',
        '--output', str(tmp_path / 'result.json')])
    def missing_git(*args, **kwargs):
        raise FileNotFoundError('Git unavailable in source installation')
    monkeypatch.setattr(subprocess, 'check_output', missing_git)
    assert main() == 0
    report = json.loads((tmp_path / 'result.json').read_text(encoding='utf-8'))
    assert report['revision'] is None
    assert len(report['scheduler_sha256']) == 64
    capsys.readouterr()
