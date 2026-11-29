import argparse
from pathlib import Path

from .common import load_config
from .pipeline import execute


def main():
    parser = argparse.ArgumentParser(description="Original-data replication audit and exploratory GJR/GARCH forecasts")
    parser.add_argument("action", choices=["all","prepare","download","replicate","validate","freeze","evaluate","report","audit"])
    parser.add_argument("--root", default=".", help="Project containing config.yaml and data/")
    parser.add_argument("--config", help="Defaults to ROOT/config.yaml")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    config = load_config(args.config or root/"config.yaml")
    execute(args.action, root, config)


if __name__ == "__main__":
    main()
