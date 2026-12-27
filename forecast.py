from statistics import mean

def naive(y, h): return [y[-1]] * h
def moving_average(y, h): return [mean(y[-7:])] * h
def trend(y, h):
    n = len(y); mx = (n - 1) / 2; my = mean(y)
    b = sum((i - mx) * (v - my) for i, v in enumerate(y)) / sum((i - mx) ** 2 for i in range(n))
    return [my + b * (n + k - mx) for k in range(h)]

MODELS = {"naive": naive, "moving_average": moving_average, "linear_trend": trend}

def forecast(y, h):
    y = [float(v) for v in y]
    if h < 1 or len(y) < 14 + 2 * h: raise ValueError(f"Need at least {14 + 2*h} days of history")
    results = {}
    for name, f in MODELS.items():
        errs = []
        for cut in range(14, len(y) - h + 1, h):  # chronological folds, past data only
            errs += [a - p for a, p in zip(y[cut:cut+h], f(y[:cut], h))]
        results[name] = {"mae": mean(map(abs, errs)), "rmse": mean(e*e for e in errs) ** 0.5, "errors": errs}
    best = min(results, key=lambda n: results[n]["mae"])
    band = sorted(map(abs, results[best]["errors"]))[int(0.95 * (len(results[best]["errors"]) - 1))]
    return {"model": best, "forecast": [{"value": p, "low": max(0, p - band), "high": p + band} for p in MODELS[best](y, h)],
            "backtest": {n: {"mae": r["mae"], "rmse": r["rmse"]} for n, r in results.items()},
            "limitations": "Band is an empirical estimate; its coverage is not validated. No seasonality model."}
