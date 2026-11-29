"""Release workflow guards: new runs must not inherit or alter published evidence."""
from pathlib import Path
import runpy

import pytest


helper = runpy.run_path(str(Path(__file__).resolve().parents[1]/"scripts/run_new_study.py"))
prepare_study = helper["prepare_study"]


def make_project(root):
    (root/"data/reference").mkdir(parents=True)
    (root/"config.yaml").write_text("test-only configuration")
    (root/"data/reference/published_targets.csv").write_text("test-only reference")
    (root/"results").mkdir()
    (root/"results/frozen_specification.json").write_text("preserve original freeze")


def test_new_run_does_not_inherit_published_freeze(tmp_path):
    source, output = tmp_path/"source", tmp_path/"new-run"
    make_project(source)
    prepare_study(source, output)
    assert not (output/"results").exists()
    assert not (output/"data/raw").exists()
    assert (output/"data/reference/published_targets.csv").is_file()
    assert (source/"results/frozen_specification.json").read_text() == "preserve original freeze"


def test_existing_run_cannot_be_overwritten(tmp_path):
    source, output = tmp_path/"source", tmp_path/"existing"
    make_project(source)
    output.mkdir()
    (output/"evidence").write_text("keep this")
    with pytest.raises(FileExistsError):
        prepare_study(source, output)
    assert (output/"evidence").read_text() == "keep this"


def test_repository_output_must_stay_in_ignored_run_directory(tmp_path):
    source = tmp_path/"source"
    make_project(source)
    with pytest.raises(ValueError, match=".study-runs"):
        prepare_study(source, source/"results/new-study")
    assert not (source/"results/new-study").exists()


def test_cache_mode_preserves_raw_bytes_and_provenance(tmp_path):
    source, output = tmp_path/"source", tmp_path/"cached-run"
    make_project(source)
    (source/"data/raw").mkdir()
    for name in helper["RAW_FILES"]:
        (source/"data/raw"/name).write_bytes(b"test-only original bytes\r\n")
    prepare_study(source, output, use_cache=True)
    for name in helper["RAW_FILES"]:
        assert (output/"data/raw"/name).read_bytes() == (source/"data/raw"/name).read_bytes()
    assert not (output/"data/processed").exists()
