from app import analytics, ingest

def test_flags_concentration(tmp_path):
    db = ingest.connect(str(tmp_path / "t.db"))
    header = ",".join(ingest.MAPS["aws"].values())
    data = f"{header}\n2026-01-01,demo,Compute,c-1,90,USD\n2026-01-01,demo,Storage,s-1,10,USD"
    ingest.ingest(db, "aws", data.encode())
    recs = analytics.recommendations(db)
    assert [r["category"] for r in recs] == ["concentration"]
    assert recs[0]["estimated_savings"] is None
    db.close()
