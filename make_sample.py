import csv, random
from datetime import date, timedelta
from app.ingest import MAPS
random.seed(7)
with open("synthetic_aws.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(MAPS["aws"].values())
    for i in range(90):
        for s, base in (("Compute", 100), ("Storage", 40), ("Network", 20)):
            cost = base + random.uniform(-5, 5) + (300 if (i, s) == (70, "Network") else 0)
            w.writerow([date(2026, 1, 1) + timedelta(i), "demo", s, f"{s}-1", f"{cost:.2f}", "USD"])
