from app import analytics, ingest

def test_finds_spike(tmp_path):
    db = ingest.connect(str(tmp_path / "t.db"))
    rows = [",".join(ingest.MAPS["aws"].values())]
    rows += [f"2026-01-{d:02},demo,Network,n-1,{300 if d == 20 else 20},USD" for d in range(1, 21)]
    ingest.ingest(db, "aws", "\n".join(rows).encode())
    found = analytics.anomalies(db)
    assert [a["date"] for a in found] == ["2026-01-20"]
    assert found[0]["severity"] == "high"
    db.close()
