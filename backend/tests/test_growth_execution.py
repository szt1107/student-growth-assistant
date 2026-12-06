from fastapi.testclient import TestClient
import pytest


@pytest.mark.parametrize('paused', [False, True])
@pytest.mark.parametrize('terminal', ['feedback', 'done', 'cancelled'])
def test_terminal_task_releases_its_timer_without_inventing_effort(client, terminal, paused):
    first, second = _task(client), _task(client)
    timer = client.post('/api/work-sessions/start', json={'task_id': first, 'client_action_id': 'first'}).json()
    if paused:
        assert client.post(f"/api/work-sessions/{timer['id']}/pause").status_code == 200
    if terminal == 'feedback':
        response = client.post(f'/api/tasks/{first}/feedback', json={
            'client_action_id': 'explicit-completion', 'outcome': 'completed', 'actual_minutes': 12})
    else:
        response = client.patch(f'/api/tasks/{first}', json={'status': terminal})
    assert response.status_code < 300, response.text
    dashboard = client.get('/api/tasks/dashboard').json()
    assert dashboard['sessions'][str(first)]['status'] == 'stopped'
    entries = client.get(f'/api/tasks/{first}/feedback').json()['entries']
    assert [row['actual_minutes'] for row in entries] == ([12] if terminal == 'feedback' else [None] if terminal == 'done' else [])
    assert client.post('/api/work-sessions/start', json={
        'task_id': second, 'client_action_id': 'second'}).status_code == 201


def test_correcting_old_partial_and_its_replacement_preserves_later_completion(client):
    task = _task(client)
    def feedback(key, **fields):
        response = client.post(f'/api/tasks/{task}/feedback', json={'client_action_id': key, **fields})
        assert response.status_code == 201, response.text
        return response.json()
    old = feedback('partial', outcome='partial', actual_minutes=20, remaining_minutes=60)
    feedback('complete', outcome='completed', actual_minutes=30)
    replacement = feedback('correction', outcome='partial', actual_minutes=25,
                           remaining_minutes=45, corrects_feedback_id=old['id'])
    feedback('correct-again', outcome='partial', actual_minutes=28,
             remaining_minutes=40, corrects_feedback_id=replacement['id'])
    current = client.get('/api/tasks').json()[0]
    assert current['status'] == 'done'
    assert current['duration_minutes'] == 60
    active = [row for row in client.get(f'/api/tasks/{task}/feedback').json()['entries'] if not row['superseded']]
    assert sum(row['actual_minutes'] for row in active) == 58


def test_correcting_latest_completion_can_explicitly_reopen_task(client):
    task = _task(client)
    completed = client.post(f'/api/tasks/{task}/feedback', json={
        'client_action_id': 'done', 'outcome': 'completed', 'actual_minutes': 30}).json()
    response = client.post(f'/api/tasks/{task}/feedback', json={
        'client_action_id': 'reopen', 'outcome': 'partial', 'actual_minutes': 20,
        'remaining_minutes': 45, 'corrects_feedback_id': completed['id']})
    assert response.status_code == 201
    task = client.get('/api/tasks').json()[0]
    assert task['status'] == 'todo' and task['duration_minutes'] == 45


def test_legacy_terminal_task_timer_cannot_resume_but_can_be_finished(client, test_engine):
    from sqlalchemy.orm import Session
    from app.models import TaskWorkSession, Task, TaskStatus

    task = _task(client)
    timer = client.post('/api/work-sessions/start', json={'task_id': task, 'client_action_id': 'legacy'}).json()
    with Session(test_engine) as db:
        db.get(Task, task).status = TaskStatus.cancelled
        row = db.get(TaskWorkSession, timer['id'])
        row.status = 'paused'; row.segment_started_at = None
        db.commit()
    assert client.post(f"/api/work-sessions/{timer['id']}/resume").status_code == 409
    assert client.post(f"/api/work-sessions/{timer['id']}/finish").status_code == 200


@pytest.mark.parametrize('latest', ['completed', 'postponed'])
def test_historical_correction_keeps_event_date_and_all_progress_views_agree(client, test_engine, latest):
    from sqlalchemy.orm import Session
    from app.models import TaskFeedback

    parent = client.post('/api/tasks', json={'title': '父任务', 'duration_minutes': 90,
        'deadline': '2026-10-20T20:00:00+08:00', 'task_kind': 'container'}).json()
    child = client.post('/api/tasks', json={'title': '子任务', 'duration_minutes': 90,
        'deadline': '2026-10-20T20:00:00+08:00', 'parent_task_id': parent['id']}).json()
    url = f"/api/tasks/{child['id']}/feedback"
    early = client.post(url, json={'client_action_id': 'early', 'outcome': 'partial',
        'actual_minutes': 10, 'remaining_minutes': 60, 'occurred_at': '2026-10-01T10:00:00+08:00'}).json()
    assert client.post(url, json={'client_action_id': 'later', 'outcome': latest, 'actual_minutes': 30}).status_code == 201
    replacement = client.post(url, json={'client_action_id': 'correct-early', 'outcome': 'partial',
        'actual_minutes': 15, 'remaining_minutes': 45, 'corrects_feedback_id': early['id']}).json()
    dashboard = client.get('/api/tasks/dashboard').json()
    assert dashboard['execution'][str(child['id'])]['outcome'] == latest
    assert dashboard['tasks'][0]['progress']['partial_children'] == 0
    assert client.get('/api/tasks').json()[0]['progress']['partial_children'] == 0
    assert replacement['remaining_minutes'] == 45
    with Session(test_engine) as db:
        assert db.get(TaskFeedback, replacement['id']).occurred_at.isoformat() == '2026-10-01T02:00:00+00:00'


def test_paused_task_timer_requires_resume_instead_of_a_second_session(client):
    task = _task(client)
    payload = {'task_id': task, 'client_action_id': 'first-start'}
    first = client.post('/api/work-sessions/start', json=payload).json()
    assert client.post(f"/api/work-sessions/{first['id']}/pause").status_code == 200
    assert client.post('/api/work-sessions/start', json=payload).json()['id'] == first['id']
    assert client.post('/api/work-sessions/start', json={**payload, 'client_action_id': 'second-start'}).status_code == 409


def test_dashboard_exposes_active_legacy_timer_before_a_newer_stopped_record(client, test_engine):
    from sqlalchemy.orm import Session
    from app.models import TaskWorkSession
    task = _task(client)
    first = client.post('/api/work-sessions/start', json={'task_id': task, 'client_action_id': 'older-active'}).json()
    client.post(f"/api/work-sessions/{first['id']}/pause")
    with Session(test_engine) as db:
        db.add(TaskWorkSession(task_id=task, client_action_id='newer-stopped', status='stopped',
            accumulated_seconds=10, family_snapshot='', family_confirmed_snapshot=False))
        db.commit()
    shown = client.get('/api/tasks/dashboard').json()['sessions'][str(task)]
    assert shown['id'] == first['id'] and shown['status'] == 'paused'


def test_reopen_retracts_latest_completion_by_original_event_order(client):
    task = _task(client)
    url = f'/api/tasks/{task}/feedback'
    early = client.post(url, json={'client_action_id': 'early', 'outcome': 'partial',
        'actual_minutes': 10, 'remaining_minutes': 30}).json()
    later = client.post(url, json={'client_action_id': 'later', 'outcome': 'completed', 'actual_minutes': 20}).json()
    replacement = client.post(url, json={'client_action_id': 'correct-early', 'outcome': 'completed',
        'actual_minutes': 15, 'corrects_feedback_id': early['id']}).json()
    assert client.patch(f'/api/tasks/{task}', json={'status': 'todo'}).status_code == 200
    history = {row['id']: row for row in client.get(url).json()['entries']}
    assert history[later['id']]['superseded'] is True
    assert history[replacement['id']]['superseded'] is False


def _task(client: TestClient) -> int:
    response = client.post(
        "/api/tasks",
        json={
            "title": "短报告",
            "duration_minutes": 120,
            "deadline": "2026-10-11T20:00:00+08:00",
            "priority": "normal",
        },
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_completion_feedback_is_idempotent_and_records_actual_minutes(client: TestClient) -> None:
    task_id = _task(client)
    payload = {
        "client_action_id": "complete-report-1",
        "outcome": "completed",
        "actual_minutes": 86,
        "difficulty": "expected",
        "family": "短报告写作",
    }

    first = client.post(f"/api/tasks/{task_id}/feedback", json=payload)
    assert first.status_code == 201
    assert first.json()["task_status"] == "done"
    assert first.json()["actual_minutes"] == 86
    assert first.json()["initial_estimate_minutes"] == 120
    assert first.json()["eligible_for_learning"] is True

    duplicate = client.post(f"/api/tasks/{task_id}/feedback", json=payload)
    assert duplicate.status_code == 200
    assert duplicate.json()["id"] == first.json()["id"]
    history = client.get(f"/api/tasks/{task_id}/feedback")
    assert history.status_code == 200
    assert len(history.json()["entries"]) == 1
    assert client.get("/api/tasks").json()[0]["status"] == "done"


def test_partial_feedback_updates_remaining_time_without_completing(client: TestClient) -> None:
    task_id = _task(client)
    response = client.post(
        f"/api/tasks/{task_id}/feedback",
        json={
            "client_action_id": "partial-report-1",
            "outcome": "partial",
            "actual_minutes": 42,
            "remaining_minutes": 60,
            "family": "短报告写作",
        },
    )
    assert response.status_code == 201
    assert response.json()["cumulative_actual_minutes"] == 42
    assert response.json()["remaining_minutes"] == 60
    task = client.get("/api/tasks").json()[0]
    assert task["status"] == "todo"
    assert task["duration_minutes"] == 60


def test_task_status_patch_uses_one_unknown_effort_record(client: TestClient) -> None:
    task_id = _task(client)
    for _ in range(2):
        changed = client.patch(f"/api/tasks/{task_id}", json={"status": "done"})
        assert changed.status_code == 200
    history = client.get(f"/api/tasks/{task_id}/feedback")
    assert history.status_code == 200
    assert len(history.json()["entries"]) == 1
    assert history.json()["entries"][0]["actual_minutes"] is None
    assert history.json()["entries"][0]["eligible_for_learning"] is False


def test_work_timer_can_pause_resume_and_needs_explicit_feedback(client: TestClient) -> None:
    task_id = _task(client)
    start = client.post(
        "/api/work-sessions/start",
        json={"task_id": task_id, "client_action_id": "timer-start-1"},
    )
    assert start.status_code == 201
    assert start.json()["status"] == "running"

    pause = client.post(f"/api/work-sessions/{start.json()['id']}/pause")
    assert pause.status_code == 200
    assert pause.json()["status"] == "paused"

    resume = client.post(f"/api/work-sessions/{start.json()['id']}/resume")
    assert resume.status_code == 200
    assert resume.json()["status"] == "running"

    finish = client.post(f"/api/work-sessions/{start.json()['id']}/finish")
    assert finish.status_code == 200
    assert finish.json()["status"] == "stopped"
    assert finish.json()["confirmed_for_learning"] is False
    assert client.get(f"/api/tasks/{task_id}/feedback").json()["entries"] == []
