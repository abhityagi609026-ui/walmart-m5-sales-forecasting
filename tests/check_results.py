"""Check the published M5 outputs, optionally comparing them with a local rerun."""

import argparse
import csv
import json
import math
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STORES = {"CA_1", "CA_2", "CA_3", "CA_4", "TX_1", "TX_2", "TX_3", "WI_1", "WI_2", "WI_3"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def read_forecasts(path, expected):
    with path.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    keyed = {(row["store_id"], row["date"]): row for row in rows}
    check(len(rows) == len(keyed), f"Repeated store and date in {path.name}")
    check(set(keyed) == expected, f"Unexpected or missing store-days in {path.name}")
    check(all(math.isfinite(float(r["predicted_sales"])) for r in rows), "Invalid forecast")
    return keyed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true", help="Check the latest local notebook run.")
    args = parser.parse_args()
    metrics = json.loads((ROOT / "results/metrics.json").read_text())
    test = metrics["final_test"]
    start = date(2016, 4, 25)
    dates = [(start + timedelta(days=i)).isoformat() for i in range(28)]
    expected = {(store, day) for store in STORES for day in dates}
    check(test["start"] == dates[0] and test["end"] == dates[-1], "Unexpected test dates")
    check(len(expected) == test["predictions"] == 280, "Unexpected prediction count")
    published = read_forecasts(ROOT / "results/forecasts.csv", expected)
    check(len(metrics["initial_validation"]["models"]) == 7, "Expected seven methods")
    folds = metrics["validation_folds"]
    check(len(folds) == 12, "Expected three models in each of four periods")
    for i in range(1, 5):
        group = [r for r in folds if r["fold"] == i]
        check({r["model"] for r in group} == {"Random Forest", "XGBoost", "LightGBM"},
              f"Model missing in fold {i}")
        first = start - timedelta(days=28 * (5 - i))
        last = first + timedelta(days=27)
        check(all(r["start"] == str(first) and r["end"] == str(last) for r in group),
              f"Unexpected dates in fold {i}")
    for row in metrics["mean_validation"]:
        scores = [r["wape_pct"] for r in folds if r["model"] == row["model"]]
        check(abs(sum(scores) / 4 - row["wape_pct"]) <= 0.001, "Inconsistent mean WAPE")
    print("Verified 280 forecast rows, seven methods and four chronological validation periods.")
    if not args.run:
        return

    rerun = read_forecasts(ROOT / "outputs/final_predictions.csv", expected)
    actual = [float(r["sales"]) for r in rerun.values()]
    errors = [float(r["predicted_sales"]) - float(r["sales"]) for r in rerun.values()]
    check(all(math.isfinite(a) and a >= 0 for a in actual) and sum(actual) > 0, "Invalid actuals")
    absolute = sum(map(abs, errors))
    scores = {
        "mae_units": absolute / len(errors),
        "rmse_units": math.sqrt(sum(e * e for e in errors) / len(errors)),
        "wape_pct": 100 * absolute / sum(actual),
    }
    for name, value in scores.items():
        print(f"{name} = {value:.6f}")
        check(abs(value - test[name]) < 0.005, "Score changed. Check data and library versions.")
    drift = max(abs(float(rerun[k]["predicted_sales"]) - float(published[k]["predicted_sales"]))
                for k in expected)
    print(f"Largest per-forecast difference from the reference = {drift:.6f} units")
    check(drift < 0.01, "Prediction differences exceed 0.01 units. Check library versions.")


if __name__ == "__main__":
    main()
