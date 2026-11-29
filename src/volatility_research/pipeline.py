"""Reproducible stages with pre-scoring freeze and independent saved-artifact audit."""
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
import sys

import numpy as np
import pandas as pd

from .common import code_hash, config_hash, sha256, write_json
from .data import load, prepare
from .evaluation import evaluate
from .forecasting import forecast
from .inference import suite
from .replication import replicate
from .reporting import write_report
from .visualization import extension_figures, replication_figures


def fingerprint(root, config):
    _, _, _, summary = load(root)
    return {"code_sha256": code_hash(), "config_sha256": config_hash(config),
            "data_files": summary["files"], "reference_sha256": sha256(Path(root)/"data/reference/published_targets.csv")}


def forecast_stage(root, config, stage):
    root = Path(root)
    _, returns, _, _ = load(root)
    s = config["splits"]
    start, end = (s["validation_start"], s["validation_end"]) if stage == "validation" else (s["test_start"], s["test_end"])
    for spec, window in (("expanding", None), ("rolling", config["models"]["rolling_window"])):
        folder = root/"results"/stage/spec
        folder.mkdir(parents=True, exist_ok=True)
        f, diagnostics = forecast(returns.loc[:end], start, end, config["models"], window)
        losses, performance, paired = evaluate(f)
        for name, frame, index in (("forecasts", f, False), ("daily_losses", losses, False),
                                    ("performance", performance, False), ("paired_differences", paired, True)):
            frame.to_csv(folder/f"{name}.csv", index=index, float_format="%.15g")
        write_json(folder/"fit_diagnostics.json", diagnostics)
        if stage == "test":
            suite(paired, config["bootstrap"]).to_csv(folder/"inference.csv", index=False, float_format="%.15g")
        write_json(folder/"stage.json", {"status": "passed", "stage": stage, "specification": spec,
            "n_dates": len(paired), "n_forecasts": len(f), "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "fingerprint": fingerprint(root, config),
            "artifacts": {p.name: sha256(p) for p in folder.iterdir() if p.is_file() and p.name != "stage.json"}})


def freeze(root, config):
    root = Path(root)
    current = fingerprint(root, config)
    validation = {}
    for spec in ("expanding", "rolling"):
        path = root/f"results/validation/{spec}/stage.json"
        stage = json.loads(path.read_text(encoding="utf-8"))
        if stage["status"] != "passed" or stage["fingerprint"] != current:
            raise ValueError("Run validation with current source, data and settings before freezing")
        for name, expected in stage["artifacts"].items():
            if sha256(path.parent/name) != expected:
                raise ValueError("Validation artifacts changed")
        validation[spec] = sha256(path)
    path = root/"results/frozen_specification.json"
    if path.exists():
        prior = json.loads(path.read_text(encoding="utf-8"))
        if prior["fingerprint"] != current:
            raise ValueError("Frozen source, settings or data differ. Preserve this run and use a separate project copy")
        return
    write_json(path, {"frozen_at_utc": datetime.now(timezone.utc).isoformat(), "fingerprint": current,
        "configuration": config, "validation_stage_hashes": validation,
        "status": "Retrospective exploratory design; a local freeze is not external preregistration"})


def require_frozen(root, config):
    root = Path(root)
    frozen = json.loads((root/"results/frozen_specification.json").read_text(encoding="utf-8"))
    if frozen["fingerprint"] != fingerprint(root, config):
        raise ValueError("Frozen source, configuration or data changed; scoring refused")
    return frozen


def read_outputs(root):
    root = Path(root)
    outputs = {}
    for spec in ("expanding", "rolling"):
        folder = root/f"results/test/{spec}"
        outputs[spec] = {"performance": pd.read_csv(folder/"performance.csv"),
                         "inference": pd.read_csv(folder/"inference.csv")}
    return outputs


def make_report(root, config):
    root = Path(root)
    require_frozen(root, config)
    prices, returns, author_returns, summary = load(root)
    replication = json.loads((root/"results/replication/summary.json").read_text(encoding="utf-8"))
    outputs = read_outputs(root)
    origin = json.loads((root/"data/raw/provenance.json").read_text(encoding="utf-8"))
    note = f"Source: Yahoo adjusted close via yfinance, extracted {origin['extracted_at_utc'][:10]} UTC; independent calculations."
    losses = pd.read_csv(root/"results/test/expanding/daily_losses.csv", parse_dates=["date"])
    extension_figures(prices, returns, losses, outputs["expanding"]["performance"],
                     {k:v["inference"] for k,v in outputs.items()}, config, root/"results/figures", note)
    write_report(root, config, replication, outputs, summary)


def audit(root, config):
    root = Path(root)
    frozen = require_frozen(root, config)
    _, returns, _, _ = load(root)
    expected_dates = returns.loc[config["splits"]["test_start"]:config["splits"]["test_end"]].index
    results, ewma = {}, {}
    for spec in ("expanding", "rolling"):
        folder = root/f"results/test/{spec}"
        stage = json.loads((folder/"stage.json").read_text(encoding="utf-8"))
        if stage["fingerprint"] != frozen["fingerprint"] or stage["status"] != "passed":
            raise ValueError("Scored stage does not match frozen design")
        if frozen["frozen_at_utc"] >= stage["completed_at_utc"]:
            raise ValueError("Freeze must precede test-stage completion")
        for name, expected in stage["artifacts"].items():
            if sha256(folder/name) != expected:
                raise ValueError(f"Saved artifact changed: {name}")
        f = pd.read_csv(folder/"forecasts.csv", parse_dates=["date", "information_end"])
        performance = pd.read_csv(folder/"performance.csv")
        inference = pd.read_csv(folder/"inference.csv")
        diag = json.loads((folder/"fit_diagnostics.json").read_text(encoding="utf-8"))
        if f.duplicated(["date", "ETF", "model"]).any() or not (f.information_end < f.date).all():
            raise ValueError("Duplicate or noncausal saved forecasts")
        if not np.isfinite(f.variance).all() or not (f.variance > 0).all():
            raise ValueError("Invalid saved variances")
        for (etf, model), part in f.groupby(["ETF", "model"]):
            pd.testing.assert_index_equal(pd.DatetimeIndex(part.date, name=returns.index.name), expected_dates)
            np.testing.assert_allclose(part.squared_return, returns.loc[part.date, etf].to_numpy()**2, rtol=1e-10)
            prior = [returns.index[returns.index.get_loc(date)-1] for date in part.date]
            np.testing.assert_array_equal(part.information_end.to_numpy(), np.array(prior, dtype='datetime64[ns]'))
            row = performance[(performance.ETF == etf) & (performance.model == model)].iloc[0]
            np.testing.assert_allclose(row.mean_qlike, np.mean(np.log(part.variance)+part.squared_return/part.variance), rtol=1e-10)
            np.testing.assert_allclose(row.rmse_pct2, np.sqrt(np.mean((part.variance-part.squared_return)**2)), rtol=1e-10)
            if model == "EWMA":
                continue
            fits = {pd.Timestamp(d["target_date"]):d for d in diag if d["ETF"] == etf and d["model"] == model}
            last_parameters = None
            previous = None
            for row_f in part.itertuples():
                if row_f.date in fits:
                    last_parameters = fits[row_f.date]
                    expected_n = returns.index.get_loc(row_f.date)
                    if spec == "rolling":
                        expected_n = config["models"]["rolling_window"]
                    if last_parameters["n_estimation"] != expected_n:
                        raise ValueError("Estimation window length differs from design")
                else:
                    r = returns.loc[row_f.information_end, etf]
                    independent_h = (last_parameters["omega"] +
                        (last_parameters["alpha"]+last_parameters["gamma"]*(r < 0))*r*r+
                        last_parameters["beta"]*previous)
                    np.testing.assert_allclose(row_f.variance, independent_h, rtol=1e-10, atol=1e-10)
                previous = row_f.variance
        # Rebuild paired losses directly, rather than trusting the stored differences.
        f["check_loss"] = np.log(f.variance)+f.squared_return/f.variance
        p = f.pivot(index="date", columns=["ETF", "model"], values="check_loss")
        differences = pd.DataFrame({etf:p[(etf,"GJR")]-p[(etf,"GARCH")] for etf in ("SPY","EEM")})
        differences["contrast"] = differences.EEM-differences.SPY
        saved = pd.read_csv(folder/"paired_differences.csv", index_col=0, parse_dates=True)
        pd.testing.assert_frame_equal(saved, differences, check_names=False, rtol=1e-10, atol=1e-10)
        for label in ("SPY", "EEM", "contrast"):
            np.testing.assert_allclose(inference.loc[inference.estimand == label, "estimate"], differences[label].mean(), rtol=1e-10, atol=1e-12)
        ewma[spec] = f[f.model == "EWMA"].variance.to_numpy()
        results[spec] = {"dates_per_etf": len(expected_dates), "forecast_rows": len(f), "successful_refits": len(diag),
            "refits_with_warnings": sum(bool(d["warnings"]) for d in diag),
            "floor_activations": int(f.variance_floor_active.sum())}
    np.testing.assert_array_equal(ewma["expanding"], ewma["rolling"])
    figures = list((root/"results/figures").glob("*.png"))
    if len(figures) != 9:
        raise ValueError("Expected nine generated figures")
    report = (root/"report/research_report.md").read_text(encoding="utf-8")
    if "{{" in report or "NOT YET COMPUTED" in report:
        raise ValueError("Report contains uncomputed placeholders")
    result = {"status": "passed", "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "specifications": results, "figures": len(figures), "report_words": len(report.split()),
              "checks": ["frozen source/config/data/reference", "file fingerprints", "complete dates", "actual targets",
                         "prior information dates", "variance positivity", "between-fit sign/state recursion",
                         "rolling/expanding training lengths", "QLIKE/RMSE recalculation", "paired differences",
                         "point estimates", "unchanged EWMA robustness path", "report completeness"]}
    write_json(root/"results/audit.json", result)
    return result


def execute(action, root, config):
    root = Path(root).resolve()
    results = root/"results"
    results.mkdir(parents=True, exist_ok=True)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    record = {"action": action, "command": sys.argv, "started_at_utc": datetime.now(timezone.utc).isoformat(),
              "status": "running", "python": platform.python_version(), "platform": platform.platform(),
              "source_sha256": code_hash(), "config_sha256": config_hash(config), "completed_stages": [],
              "versions": {p:version(p) for p in ("numpy","pandas","scipy","arch","statsmodels","matplotlib","yfinance","PyYAML")}}
    actions = ["prepare", "replicate", "validate", "freeze", "evaluate", "report", "audit"] if action == "all" else [action]
    try:
        for step in actions:
            print(f"Executing {step}", flush=True)
            if step in ("prepare", "download"):
                if step == "download" and (results/"frozen_specification.json").exists():
                    raise ValueError("Do not refresh a frozen vintage; use a separate project copy")
                prepare(root, config, refresh=step == "download")
            elif step == "replicate":
                _, _, author, _ = load(root)
                summary, paths = replicate(author, root/"data/reference/published_targets.csv", results/"replication")
                replication_figures(author, paths, summary, results/"figures")
            elif step == "validate":
                forecast_stage(root, config, "validation")
            elif step == "freeze":
                freeze(root, config)
            elif step == "evaluate":
                require_frozen(root, config)
                forecast_stage(root, config, "test")
            elif step == "report":
                make_report(root, config)
            elif step == "audit":
                result = audit(root, config)
                print(json.dumps(result, indent=2), flush=True)
            record["completed_stages"].append(step)
        record["status"] = "passed"
    except Exception as exc:
        record.update(status="failed", error=f"{type(exc).__name__}: {exc}")
        raise
    finally:
        record["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
        write_json(results/"runs"/f"{run_id}_{action}.json", record)
        write_json(results/"status.json", record)
        if record["status"] == "passed":
            lock = subprocess.check_output([sys.executable,"-m","pip","freeze","--exclude-editable"], text=True)
            (results/"environment.txt").write_text(lock, encoding="utf-8")
    return record
