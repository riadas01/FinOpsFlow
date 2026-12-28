from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from statistics import median

def money(x): return Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)

def totals(db, group):
    if group not in {"service", "provider", "account", "month"}: raise ValueError("Invalid group")
    col = "substr(day,1,7)" if group == "month" else group
    out = defaultdict(Decimal)
    for k, c in db.execute(f"SELECT {col}, cost FROM billing"): out[k] += Decimal(c)
    return {k: money(v) for k, v in sorted(out.items())}

def daily(db, service=None):
    out = defaultdict(Decimal)
    for d, s, c in db.execute("SELECT day, service, cost FROM billing"):
        if service in (None, s): out[date.fromisoformat(d)] += Decimal(c)
    if not out: return []
    # Assumption: a date with no billing rows means zero spend.
    start, end = min(out), max(out)
    return [(start + timedelta(i), out.get(start + timedelta(i), Decimal(0))) for i in range((end - start).days + 1)]

def anomalies(db, window=14, threshold=3.5):
    found = []
    for service in totals(db, "service"):
        s = daily(db, service)
        for i in range(window, len(s)):
            past = [float(v) for _, v in s[i-window:i]]
            base = median(past)
            mad = median(abs(v - base) for v in past)
            scale = max(1.4826 * mad, 0.05 * abs(base), 1.0)  # floor avoids divide-by-zero noise
            score = (float(s[i][1]) - base) / scale
            if score > threshold:
                found.append({"date": s[i][0].isoformat(), "service": service, "score": round(score, 2),
                    "severity": "high" if score > 2 * threshold else "medium",
                    "baseline": money(str(base)), "impact": money(s[i][1] - Decimal(str(base))),
                    "method": f"rolling median/MAD, {window} days"})
    return found

def unit_cost(total, units):
    if units < 0: raise ValueError("units cannot be negative")
    return None if units == 0 else (Decimal(total) / Decimal(units)).quantize(Decimal("0.000001"))

def recommendations(db):
    recs = [{"category": "unexpected_spend", "finding": f"{a['service']} spiked on {a['date']}", "evidence": a,
             "action": "Review usage and recent changes for this service", "estimated_savings": None,
             "limitation": "Billing data alone cannot show the cause"} for a in anomalies(db)]
    by = totals(db, "service"); total = sum(by.values())
    for s, v in by.items():
        if total > 0 and v / total > Decimal("0.4"):
            recs.append({"category": "concentration", "finding": f"{s} is {v/total:.0%} of spend", "evidence": {"cost": v, "total": total},
                "action": "Check utilization before considering rightsizing", "estimated_savings": None,
                "limitation": "High cost does not mean waste"})
    return recs
