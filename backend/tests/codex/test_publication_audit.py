"""Run the publication audit on a disposable Git repository, without real keys."""
import json
from pathlib import Path
import runpy
import shutil
import subprocess
import sys

import pytest

pytestmark = pytest.mark.skipif(shutil.which('git') is None, reason='Publication history audit requires Git')


@pytest.fixture
def audit_repository(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[3]
    audit = runpy.run_path(str(root / 'scripts/publication_audit.py'))['main']
    monkeypatch.setitem(audit.__globals__, 'ROOT', tmp_path)
    output = tmp_path / 'scripts/.local/publication'
    monkeypatch.setitem(audit.__globals__, 'LOCAL', output)
    monkeypatch.setattr(sys, 'argv', ['publication_audit.py'])
    (tmp_path / 'backend').mkdir()
    (tmp_path / '.gitignore').write_text('backend/.env\nscripts/.local/\n', encoding='utf-8')
    subprocess.run(['git', 'init', '-q', str(tmp_path)], check=True, capture_output=True)

    def commit():
        subprocess.run(['git', 'add', '.'], cwd=tmp_path, check=True, capture_output=True)
        subprocess.run(['git', '-c', 'user.name=Audit Test', '-c', 'user.email=audit@example.invalid',
            'commit', '-qm', 'audit fixture'], cwd=tmp_path, check=True, capture_output=True)

    return tmp_path, audit, output, commit


@pytest.mark.parametrize('empty_value', ['', '   ', '""', "''"])
def test_empty_key_does_not_capture_next_public_setting(audit_repository, capsys, empty_value):
    root, audit, output, commit = audit_repository
    settings = f'CLAUDE_API_KEY={empty_value}\nCLAUDE_BASE_URL=https://api.example.invalid/v1\n'
    (root / 'backend/.env').write_text(settings, encoding='utf-8-sig')
    (root / 'backend/.env.example').write_text(settings, encoding='utf-8')
    commit()
    assert audit() == 0
    assert json.loads((output / 'audit.json').read_text())['findings'] == []
    capsys.readouterr()


@pytest.mark.parametrize('scope', ['working_tree', 'history'])
def test_real_local_secret_is_still_reported_without_printing_it(audit_repository, capsys, scope):
    root, audit, output, commit = audit_repository
    secret = 'synthetic-' + 'audit-credential-value-123456'
    (root / 'backend/.env').write_text(f'OPENAI_API_KEY="{secret}" # local only\n', encoding='utf-8')
    (root / 'README.md').write_text(secret, encoding='utf-8')
    commit()
    if scope == 'history':
        (root / 'README.md').write_text('Public instructions only.\n', encoding='utf-8')
        commit()
    assert audit() == 1
    report = (output / 'audit.json').read_text()
    findings = json.loads(report)['findings']
    assert any(row['scope'] == scope and row['path'] == 'README.md'
        and 'matches_local_secret' in row['reasons'] for row in findings)
    captured = capsys.readouterr()
    assert secret not in report + captured.out + captured.err
