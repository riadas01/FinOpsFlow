from decimal import Decimal
from app import analytics, ingest

def test_totals_and_unit_cost(tmp_path):
    db = ingest.connect(str(tmp_path / "t.db"))
    header = ",".join(ingest.MAPS["aws"].values())
    data = f"{header}\n2026-01-01,demo,Compute,c-1,10.50,USD\n2026-01-02,demo,Compute,c-1,4.50,USD".encode()
    ingest.ingest(db, "aws", data)
    assert analytics.totals(db, "service") == {"Compute": Decimal("15.00")}
    assert analytics.unit_cost(Decimal(15), 0) is None
    db.close()
