from fastapi.testclient import TestClient
from app import ingest, main

def test_export_is_safe_csv(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", str(tmp_path / "t.db"))
    c = TestClient(main.app)
    header = ",".join(ingest.MAPS["aws"].values())
    data = f"{header}\n2026-01-01,demo,=SUM(A1),x,5,USD".encode()
    c.post("/api/v1/uploads/aws", files={"file": ("a.csv", data)})
    r = c.get("/api/v1/export/costs.csv")
    assert r.text.splitlines() == ["service,cost_usd", "'=SUM(A1),5.00"]
