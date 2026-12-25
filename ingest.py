import csv, hashlib, io, sqlite3
from datetime import date
from decimal import Decimal, InvalidOperation

KEYS = ("day", "account", "service", "resource", "cost", "currency")
MAPS = {k: dict(zip(KEYS, v.split("|"))) for k, v in {
 "aws": "lineItem/UsageStartDate|lineItem/UsageAccountId|product/ProductName|lineItem/ResourceId|lineItem/UnblendedCost|lineItem/CurrencyCode",
 "azure": "Date|SubscriptionId|ServiceName|ResourceId|CostInBillingCurrency|BillingCurrencyCode",
 "gcp": "usage_start_time|project.id|service.description|resource.name|cost|currency"}.items()}

def connect(path="finops.db"):
    db = sqlite3.connect(path)
    db.executescript("""
    CREATE TABLE IF NOT EXISTS jobs(hash TEXT PRIMARY KEY, provider TEXT, accepted INT, rejected INT, at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS billing(id INTEGER PRIMARY KEY, job TEXT REFERENCES jobs(hash), line INT, provider TEXT,
      day TEXT, account TEXT, service TEXT, resource TEXT, cost TEXT, currency TEXT);
    CREATE INDEX IF NOT EXISTS ix_day ON billing(day, service);""")
    return db

def ingest(db, provider, data: bytes):
    if provider not in MAPS: raise ValueError("Unknown provider")
    digest = hashlib.sha256(provider.encode() + data).hexdigest()
    if db.execute("SELECT 1 FROM jobs WHERE hash=?", (digest,)).fetchone():
        return {"duplicate_file": True, "accepted": 0, "rejected": []}
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    cols = MAPS[provider]
    missing = set(cols.values()) - set(reader.fieldnames or [])
    if missing: raise ValueError(f"Missing columns: {sorted(missing)}")
    good, bad, seen = [], [], set()
    for line, row in enumerate(reader, 2):
        try:
            r = {k: (row[c] or "").strip() for k, c in cols.items()}
            day = date.fromisoformat(r["day"][:10]).isoformat()
            cost = Decimal(r["cost"])
            if not cost.is_finite(): raise ValueError("non-finite cost")
            if r["currency"] != "USD": raise ValueError("only USD is supported")
            if not r["service"]: raise ValueError("missing service")
            key = tuple(row.values())
            if str(key) in seen: raise ValueError("duplicate row")
            seen.add(str(key))
            good.append((digest, line, provider, day, r["account"], r["service"], r["resource"], str(cost), "USD"))
        except (ValueError, InvalidOperation) as e:
            bad.append({"line": line, "reason": str(e) or "invalid number"})
    with db:
        db.execute("INSERT INTO jobs(hash,provider,accepted,rejected) VALUES(?,?,?,?)", (digest, provider, len(good), len(bad)))
        db.executemany("INSERT INTO billing(job,line,provider,day,account,service,resource,cost,currency) VALUES(?,?,?,?,?,?,?,?,?)", good)
    return {"duplicate_file": False, "accepted": len(good), "rejected": bad}
