from fastapi.testclient import TestClient
from app import ingest, main

def test_upload_and_costs(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "t.db"))
    c = TestClient(main.app)
    header = ",".join(ingest.MAPS["aws"].values())
    data = f"{header}\n2026-01-01,demo,Compute,c-1,10,USD".encode()
    r = c.post("/api/v1/uploads/aws", files={"file": ("a.csv", data)})
    assert r.json()["accepted"] == 1
    assert c.get("/api/v1/costs").json() == {"Compute": "10.00"}
    assert c.get("/api/v1/costs?group=bad").status_code == 400
