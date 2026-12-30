import pytest
from app import budget, ingest

def test_budget_status(tmp_path):
    db = ingest.connect(str(tmp_path / "t.db"))
    header = ",".join(ingest.MAPS["aws"].values())
    data = f"{header}\n2026-01-01,demo,Compute,c-1,10,USD\n2026-01-02,demo,Compute,c-1,10,USD"
    ingest.ingest(db, "aws", data.encode())
    r = budget.status(db, "2026-01", "100")
    assert (r["actual"], r["projected"], r["exhaustion_day"]) == ("20.00", "310.00", 10)
    with pytest.raises(ValueError):
        budget.status(db, "2026-01", "0")
    db.close()
