import json

import pandas as pd
import pytest

from volatility_research.common import write_json, sha256
from volatility_research.pipeline import fingerprint, freeze, require_frozen


def test_freeze_rejects_config_and_validation_changes(tmp_path, monkeypatch):
    (tmp_path/"data/reference").mkdir(parents=True)
    (tmp_path/"data/reference/published_targets.csv").write_text("test-only-reference")
    monkeypatch.setattr("volatility_research.pipeline.load", lambda root:(None,None,None,{"files":{}}))
    c = {"test_only":True}
    current = fingerprint(tmp_path,c)
    for spec in ("expanding","rolling"):
        folder = tmp_path/f"results/validation/{spec}"
        folder.mkdir(parents=True)
        (folder/"forecasts.csv").write_text("SYNTHETIC TEST ONLY")
        write_json(folder/"stage.json",{"status":"passed","fingerprint":current,
                   "artifacts":{"forecasts.csv":sha256(folder/"forecasts.csv")}})
    freeze(tmp_path,c)
    assert require_frozen(tmp_path,c)["configuration"] == c
    with pytest.raises(ValueError,match="changed"):
        require_frozen(tmp_path,{"test_only":False})
    (tmp_path/"results/validation/expanding/forecasts.csv").write_text("changed")
    with pytest.raises(ValueError,match="artifacts"):
        freeze(tmp_path,c)
