import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False, default=str) + "\n", encoding="utf-8")


def code_hash():
    base = Path(__file__).parent
    return hashlib.sha256(b"".join(str(p.relative_to(base)).encode() + p.read_bytes()
        for p in sorted(base.rglob("*.py")))).hexdigest()


def config_hash(config):
    return hashlib.sha256(json.dumps(config, sort_keys=True).encode()).hexdigest()


def load_config(path):
    c = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    s, m, b = c["splits"], c["models"], c["bootstrap"]
    dates = [c["data"]["start"], s["train_end"], s["validation_start"], s["validation_end"],
             s["test_start"], s["test_end"], c["data"]["end_exclusive"]]
    if any(pd.Timestamp(a) >= pd.Timestamp(z) for a, z in zip(dates, dates[1:])):
        raise ValueError("Split dates must be strictly chronological")
    if c["data"]["tickers"] != ["SPY", "EEM"]:
        raise ValueError("This experiment requires SPY and EEM in that order")
    if not 0 < m["ewma_lambda"] < 1 or m["initialization"] < 2 or m["refit_every"] < 1:
        raise ValueError("Invalid model settings")
    if m["min_training"] < 30 or m["rolling_window"] < m["min_training"] or m["floor"] <= 0:
        raise ValueError("Invalid training window or floor")
    if not 0 < b["confidence"] < 1 or b["replications"] < 99 or min(b["block_lengths"]) < 1:
        raise ValueError("Invalid bootstrap settings")
    if b["primary_block"] not in b["block_lengths"]:
        raise ValueError("Primary block must be among reported lengths")
    return c


def validate_frame(frame, positive=False):
    if not isinstance(frame.index, pd.DatetimeIndex) or frame.empty or frame.index.hasnans:
        raise ValueError("A nonempty dated frame is required")
    if frame.index.has_duplicates or not frame.index.is_monotonic_increasing:
        raise ValueError("Duplicate or unordered dates")
    if not np.isfinite(frame.to_numpy(dtype=float)).all():
        raise ValueError("Missing or nonfinite observations")
    if positive and (frame <= 0).any().any():
        raise ValueError("Prices must be positive")
    if positive and not frame.index.equals(frame.index.normalize()):
        raise ValueError("Daily prices must have normalized session dates")


def log_returns(prices):
    validate_frame(prices, positive=True)
    return (100 * np.log(prices / prices.shift(1))).iloc[1:]
