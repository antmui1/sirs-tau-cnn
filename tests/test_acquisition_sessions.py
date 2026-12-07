import csv
from collections import Counter
from pathlib import Path

import pytest

from sirs_tau.sessions import build, write_folds


def test_released_groups_follow_one_clock_across_channels():
    dataset = Path(__file__).resolve().parents[1] / "dataset"
    with (dataset / "manifest.csv").open(encoding="utf-8") as source:
        proposed = build(csv.DictReader(source))
    with (dataset / "folds.csv").open(encoding="utf-8") as source:
        assert proposed == [
            {**r, "label": int(r["label"])} for r in csv.DictReader(source)
        ]
    assert len(proposed) == len({r["sha256"] for r in proposed}) == 440
    assert len({r["group_id"] for r in proposed}) == 8
    by_camera = {
        int(Path(r["path"]).stem.split("_")[1]): r["group_id"] for r in proposed
    }
    assert by_camera[1592] == by_camera[1645] == by_camera[1646] == by_camera[1653]
    assert by_camera[1654] == by_camera[1676] == by_camera[1696] == by_camera[1756]
    assert by_camera[1756] != by_camera[1758]
    folds = {(r["channel"], r["group_id"]) for r in proposed}
    assert Counter(channel for channel, _ in folds) == {"gfp": 5, "mcherry": 8}


def test_write_folds_publishes_only_complete_assignments(tmp_path):
    dataset = Path(__file__).resolve().parents[1] / "dataset"
    output = tmp_path / "generated" / "folds.csv"
    write_folds(dataset / "manifest.csv", output)
    released = (dataset / "folds.csv").read_text(encoding="utf-8")
    assert output.read_text(encoding="utf-8") == released
    with pytest.raises(ValueError, match="distinct"):
        write_folds(output, output)
    empty = tmp_path / "empty.csv"
    empty.write_text("path,sha256\n", encoding="utf-8")
    with pytest.raises(ValueError, match="No original"):
        write_folds(empty, output)
    assert output.read_text(encoding="utf-8") == released
