import app as api


def test_status_reports_model_state(monkeypatch):
    monkeypatch.setattr(api.cv_attendance, "load_model", lambda: (None, []))
    r = api.app.test_client().get("/api/status").get_json()
    assert r["status"] == "Online" and r["model_trained"] is False


def test_start_attendance_runs_once(monkeypatch):
    import threading
    gate = threading.Event()
    monkeypatch.setattr(api.cv_attendance, "track_attendance", lambda: gate.wait(5))
    api.JOBS.clear()
    c = api.app.test_client()
    assert c.post("/api/start-attendance").status_code == 200
    assert c.post("/api/start-attendance").status_code == 409
    gate.set()


def test_attendance_log_endpoint(tmp_path, monkeypatch):
    log = tmp_path / "log.txt"
    log.write_text("[2026-01-01] Logged Attendance for: 21BCE1001\n")
    monkeypatch.setattr(api.cv_attendance, "LOG_PATH", str(log))
    r = api.app.test_client().get("/api/attendance").get_json()
    assert r["entries"] == ["[2026-01-01] Logged Attendance for: 21BCE1001"]


def test_cors_allows_dashboard_origin():
    r = api.app.test_client().get("/api/status", headers={"Origin": "http://localhost:3000"})
    assert r.headers.get("Access-Control-Allow-Origin") == "http://localhost:3000"
