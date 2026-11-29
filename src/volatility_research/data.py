"""Public original data and explicit Yahoo adjusted-close observations."""
from datetime import datetime, timezone
from pathlib import Path
import json
import os
import ssl
import urllib.request

import numpy as np
import pandas as pd

from .common import log_returns, sha256, validate_frame, write_json


def parse_author(path):
    frame = pd.read_csv(path, sep=r"\s+", parse_dates=["Date"]).set_index("Date")
    if list(frame.columns) != ["DJ_Ind", "3m_T-bill"]:
        raise ValueError("Unexpected author-file schema")
    validate_frame(frame)
    validate_frame(frame[["DJ_Ind"]], positive=True)
    if len(frame) != 3131 or frame.index.min() != pd.Timestamp("1988-08-23") or frame.index.max() != pd.Timestamp("2000-08-22"):
        raise ValueError("Author dataset coverage differs from the selected paper")
    return frame


def prepare(root, config, refresh=False):
    root = Path(root)
    raw, processed = root/"data/raw", root/"data/processed"
    raw.mkdir(parents=True, exist_ok=True)
    processed.mkdir(parents=True, exist_ok=True)
    author = raw/"dowjones.txt"
    if refresh or not author.exists():
        context = ssl.create_default_context(cafile=os.environ.get("CURL_CA_BUNDLE"))
        with urllib.request.urlopen(config["data"]["author_url"], context=context, timeout=45) as response:
            payload = response.read()
        temporary = raw/"dowjones.download"
        temporary.write_bytes(payload)
        parse_author(temporary)
        temporary.replace(author)
        write_json(raw/"author_provenance.json", {"url": config["data"]["author_url"],
            "extracted_at_utc": datetime.now(timezone.utc).isoformat(), "sha256": sha256(author),
            "convention": "Original supplied observations retained, including repeating prices"})
    author_origin = json.loads((raw/"author_provenance.json").read_text(encoding="utf-8"))
    if author_origin["sha256"] != sha256(author):
        raise ValueError("Cached author file differs from its acquisition provenance")
    provenance = raw/"provenance.json"
    if refresh or not all((raw/f"{ticker}.csv").exists() for ticker in config["data"]["tickers"]):
        import yfinance as yf
        from importlib.metadata import version
        acquisition = {"status": "started", "source": "Yahoo Finance via yfinance",
                       "yfinance_version": version("yfinance"), "auto_adjust": False, "repair": False,
                       "price_field": "Adj Close", "request": config["data"], "files": {},
                       "extracted_at_utc": datetime.now(timezone.utc).isoformat()}
        try:
            for ticker in config["data"]["tickers"]:
                frame = yf.Ticker(ticker).history(interval="1d", start=config["data"]["start"],
                    end=config["data"]["end_exclusive"], auto_adjust=False, back_adjust=False,
                    repair=False, actions=True, keepna=True, raise_errors=True)
                frame.index = pd.DatetimeIndex(frame.index).tz_localize(None).normalize()
                validate_frame(frame[["Close", "Adj Close"]], positive=True)
                path = raw/f"{ticker}.csv"
                frame.to_csv(path, index_label="date", float_format="%.15g")
                acquisition["files"][ticker] = {"sha256": sha256(path), "rows": len(frame)}
            acquisition["status"] = "passed"
        except Exception as exc:
            acquisition.update(status="failed", error=f"{type(exc).__name__}: {exc}")
            raise RuntimeError("Real-data acquisition failed; no synthetic fallback") from exc
        finally:
            write_json(provenance, acquisition)
    origin = json.loads(provenance.read_text(encoding="utf-8"))
    if origin["status"] != "passed" or origin.get("auto_adjust") is not False or origin.get("repair") is not False:
        raise ValueError("Cached Yahoo provenance is not a passed explicit-adjusted-close request")
    series = {}
    for ticker in config["data"]["tickers"]:
        path = raw/f"{ticker}.csv"
        if sha256(path) != origin["files"][ticker]["sha256"]:
            raise ValueError(f"Raw {ticker} fingerprint differs from provenance")
        frame = pd.read_csv(path, index_col=0, parse_dates=True)
        validate_frame(frame[["Close", "Adj Close"]], positive=True)
        series[ticker] = frame["Adj Close"].loc[config["data"]["start"]:]
        series[ticker] = series[ticker][series[ticker].index < pd.Timestamp(config["data"]["end_exclusive"])]
    calendars = [s.index for s in series.values()]
    if any(not calendars[0].equals(i) for i in calendars[1:]):
        raise ValueError("ETF calendars differ; do not silently fill, intersect or change horizons")
    prices = pd.DataFrame(series)
    prices.index.name = "date"
    validate_frame(prices, positive=True)
    if prices.index.min() > pd.Timestamp(config["data"]["start"])+pd.Timedelta(days=7):
        raise ValueError("ETF start coverage incomplete")
    if prices.index.max() < pd.Timestamp(config["data"]["end_exclusive"])-pd.Timedelta(days=7):
        raise ValueError("ETF end coverage incomplete")
    returns = log_returns(prices)
    supplied = parse_author(author)
    author_returns = log_returns(supplied[["DJ_Ind"]]).rename(columns={"DJ_Ind": "DJIA"})
    for name, frame in (("prices", prices), ("returns", returns), ("author_returns", author_returns)):
        frame.to_csv(processed/f"{name}.csv", float_format="%.15g")
    validation = {"status": "passed", "price_rows": len(prices), "return_rows": len(returns),
        "first": str(prices.index.min().date()), "last": str(prices.index.max().date()),
        "max_calendar_gap_days": int(prices.index.to_series().diff().dt.days.max()),
        "author_price_rows": len(supplied), "author_return_rows": len(author_returns),
        "author_zero_returns": int((author_returns.DJIA == 0).sum()),
        "source_label": "Real provider observations; no synthetic substitution",
        "calendar_limit": "Matching observed sessions cannot detect simultaneous provider omissions",
        "files": {str(p.relative_to(root)).replace('\\', '/'): sha256(p)
                  for p in [author, raw/"author_provenance.json", provenance,
                            *[raw/f"{t}.csv" for t in config["data"]["tickers"]],
                            *[processed/f"{n}.csv" for n in ("prices", "returns", "author_returns")]]}}
    write_json(processed/"validation.json", validation)
    return validation


def load(root):
    root = Path(root)
    summary = json.loads((root/"data/processed/validation.json").read_text(encoding="utf-8"))
    for name, expected in summary["files"].items():
        if sha256(root/name) != expected:
            raise ValueError(f"Data or provenance changed: {name}")
    frames = [pd.read_csv(root/f"data/processed/{name}.csv", index_col=0, parse_dates=True)
              for name in ("prices", "returns", "author_returns")]
    for frame in frames:
        validate_frame(frame)
    pd.testing.assert_frame_equal(frames[1], log_returns(frames[0]), rtol=1e-10, atol=1e-10, check_freq=False)
    return *frames, summary
