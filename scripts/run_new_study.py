"""Run a separate study vintage without overwriting the published evidence.

After installing the project: python scripts/run_new_study.py
Use --use-cache only when the original private cache is available locally.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


RAW_FILES = ("SPY.csv", "EEM.csv", "provenance.json", "dowjones.txt", "author_provenance.json")


def prepare_study(project_root, output, use_cache=False):
    project_root, output = Path(project_root).resolve(), Path(output).resolve()
    if output.exists():
        raise FileExistsError(f"Output already exists; choose a new directory: {output}")
    if output.is_relative_to(project_root) and not output.is_relative_to(project_root/".study-runs"):
        raise ValueError("Inside the repository, choose an output under .study-runs/ so private run data stay ignored")
    inputs = [Path("config.yaml"), Path("data/reference/published_targets.csv")]
    if use_cache:
        inputs.extend(Path("data/raw")/name for name in RAW_FILES)
    missing = [str(p) for p in inputs if not (project_root/p).is_file()]
    if missing:
        raise FileNotFoundError("Missing required inputs: " + ", ".join(missing))
    output.mkdir(parents=True, exist_ok=False)
    for relative in inputs:
        destination = output/relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(project_root/relative, destination)
    record = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "input_mode": "copied private raw cache and original provenance" if use_cache else "download missing public inputs with new provenance",
        "published_evidence": "kept in the original project; never copied into this run",
        "status": "prepared",
    }
    (output/"study_origin.json").write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")
    return output


def main():
    parser = argparse.ArgumentParser(description="Run the complete research workflow in a new isolated output directory")
    parser.add_argument("--output", type=Path, help="A directory that does not exist; defaults to .study-runs/<UTC timestamp>")
    parser.add_argument("--use-cache", action="store_true", help="Copy the original private raw cache instead of downloading it again")
    args = parser.parse_args()
    project_root = Path(__file__).resolve().parents[1]
    output = args.output or project_root/".study-runs"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    try:
        output = prepare_study(project_root, output, args.use_cache)
    except (FileExistsError, FileNotFoundError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Separate study: {output}", flush=True)
    environment = os.environ.copy()
    environment["MPLCONFIGDIR"] = str(output/".cache/matplotlib")
    completed = subprocess.run([sys.executable, "-m", "volatility_research.cli", "all", "--root", str(output)],
                               cwd=project_root, env=environment, check=False)
    path = output/"study_origin.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    record.update(status="passed" if completed.returncode == 0 else "failed",
                  finished_at_utc=datetime.now(timezone.utc).isoformat(), exit_code=completed.returncode)
    path.write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")
    print(f"Run {'passed' if completed.returncode == 0 else 'failed'}. Evidence: {output/'results'}", flush=True)
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
