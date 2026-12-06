from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    data=response.json()
    assert data['status']=='ok'
    assert data['runtime']['protocol']=='chat-capabilities-v4'
    assert data['runtime']['skills_available'] and len(data['runtime']['skill_hashes'])==7
    assert len(data['runtime']['code_hash'])==12


def test_public_health_exposes_demo_readiness_without_a_login(client, monkeypatch):
    from pathlib import Path
    from app.main import app

    monkeypatch.setenv('SGA_DEMO', '1')
    monkeypatch.setenv('SGA_DATABASE_PATH', str(Path(__file__).resolve().parents[2]/'scripts/.runtime/demo-health-test.db'))
    monkeypatch.setenv('SGA_DEMO_NOW', '2026-10-14T18:00:00+08:00')
    monkeypatch.setattr(app.state, 'auth_required', True)
    assert client.get('/api/assistant/settings').status_code == 401
    response = client.get('/api/health')
    assert response.status_code == 200
    clock = response.json()['runtime']['clock']
    assert clock['demo'] is True and clock['clock_mode'] == 'fixed'
    assert clock['now'] == '2026-10-14T18:00:00+08:00'
    assert clock['week_start'] == '2026-10-12'
