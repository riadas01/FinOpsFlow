from app import ingest

HEADER = ",".join(ingest.MAPS["aws"].values())
ROW = "2026-01-01,demo,Compute,c-1,10.50,USD"

def test_ingest_rejects_and_skips(tmp_path):
    db = ingest.connect(str(tmp_path / "t.db"))
    data = "\n".join([HEADER, ROW, ROW, "bad,demo,Compute,c-1,1,USD"]).encode()
    first = ingest.ingest(db, "aws", data)
    assert first["accepted"] == 1 and len(first["rejected"]) == 2
    assert ingest.ingest(db, "aws", data)["duplicate_file"]
    db.close()
