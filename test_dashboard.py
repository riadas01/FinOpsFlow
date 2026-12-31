from fastapi.testclient import TestClient
from app import main

def test_dashboard_loads():
    r = TestClient(main.app).get("/")
    assert r.status_code == 200 and "FinOpsFlow" in r.text
