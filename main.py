import csv
import io
from contextlib import closing
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, Response
from app import analytics, budget, ingest
from app.forecast import forecast

app = FastAPI(title="FinOpsFlow X")
DB_PATH = "finops.db"
LIMIT = 5 * 1024 * 1024

def run(fn):
    try:
        with closing(ingest.connect(DB_PATH)) as db: return fn(db)
    except (ValueError, UnicodeDecodeError) as e: raise HTTPException(400, str(e))

@app.get("/api/v1/health")
def health(): return {"status": "ok"}

@app.post("/api/v1/uploads/{provider}")
def upload(provider: str, file: UploadFile):
    data = file.file.read(LIMIT + 1)
    if len(data) > LIMIT: raise HTTPException(413, "File too large")
    return run(lambda db: ingest.ingest(db, provider, data))

@app.get("/api/v1/costs")
def costs(group: str = "service"): return run(lambda db: {k: str(v) for k, v in analytics.totals(db, group).items()})

@app.get("/api/v1/anomalies")
def anomalies(): return run(analytics.anomalies)

@app.get("/api/v1/forecast")
def predict(days: int = Query(7, ge=1, le=90)): return run(lambda db: forecast([v for _, v in analytics.daily(db)], days))

@app.get("/api/v1/unit-cost")
def unit(units: int): return run(lambda db: {"cost_per_unit": analytics.unit_cost(sum(analytics.totals(db, "provider").values()), units)})

@app.get("/api/v1/recommendations")
def recs(): return run(analytics.recommendations)

@app.get("/api/v1/budget")
def budget_status(month: str, amount: str):
    def check(db):
        try: return budget.status(db, month, amount)
        except ArithmeticError: raise ValueError("Invalid amount")
    return run(check)

@app.get("/")
def dashboard(): return FileResponse(Path(__file__).parent / "static" / "index.html")

@app.get("/api/v1/export/costs.csv")
def export_costs(group: str = "service"):
    def build(db):
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow([group, "cost_usd"])
        for key, value in analytics.totals(db, group).items():
            # Stop spreadsheet apps from running uploaded text as a formula.
            safe = "'" + key if key.startswith(("=", "+", "-", "@")) else key
            writer.writerow([safe, value])
        return Response(out.getvalue(), media_type="text/csv",
                        headers={"Content-Disposition": "attachment; filename=costs.csv"})
    return run(build)
