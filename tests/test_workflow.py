import csv
import hashlib
import json

import numpy as np
import pytest
import torch
from PIL import Image

from sirs_tau.cross_validation import cross_validate, load_groups, training_views
from sirs_tau.data import FluorescenceImages, labeled_samples
from sirs_tau.workflow import score, train


def test_group_folds_and_checkpoint(tmp_path):
    torch.set_num_threads(1)
    rng = np.random.default_rng(42)
    rows = []
    for label in (0, 1):
        root = tmp_path / str(label)
        root.mkdir()
        for i in range(3):
            path = root / f"image-{i}.png"
            im = rng.integers(0, 256, size=(28, 36), dtype=np.uint8)
            Image.fromarray(im).save(path)
            rows.append(
                {
                    "label": label,
                    "group_id": f"{label}-{i // 2}",
                    "channel": "gfp",
                    "path": path.relative_to(tmp_path).as_posix(),
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                }
            )
    manifest = tmp_path / "folds.csv"
    with manifest.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    groups = load_groups(manifest, tmp_path, "gfp")
    dataset = FluorescenceImages(
        [s for samples in groups.values() for s in samples], augment=True
    )
    for held in groups.values():
        indices = [i for i, s in enumerate(dataset.samples) if s not in held]
        views = training_views(dataset, indices)
        assert len(views) == 8 * (len(rows) - len(held))
        assert all(dataset.samples[i // 8] not in held for i in views.indices)
    device = torch.device("cpu")
    run = tmp_path / "group-run"
    for _ in range(2):
        cross_validate(manifest, tmp_path, "gfp", run, device, epochs=1, batch_size=8)
    with (run / "summary/predictions.csv").open() as file:
        predictions = list(csv.DictReader(file))
    assert sorted(r["path"] for r in predictions) == sorted(r["path"] for r in rows)
    assert json.loads((run / "summary/metrics.json").read_text())["groups"] == 4
    for fold in run.glob("fold-*"):
        metrics = json.loads((fold / "metrics.json").read_text())
        assert metrics["roc_auc"] is None
        assert metrics["train_originals"] + metrics["images"] == 6
    with pytest.raises(ValueError, match="settings"):
        cross_validate(manifest, tmp_path, "gfp", run, device, epochs=2, batch_size=8)
    samples = labeled_samples([tmp_path / "0"], [tmp_path / "1"])
    train(samples, tmp_path / "fit", device, epochs=1)
    score(samples[:1], tmp_path / "fit/final.pth", tmp_path / "scored", device, 1, True)
    with Image.open(tmp_path / "scored/gradcam/000000.png") as image:
        assert image.size == (256, 256)
    with manifest.open("a", newline="") as file:
        csv.DictWriter(file, fieldnames=rows[0]).writerow(rows[0])
    with pytest.raises(ValueError, match="Duplicate"):
        load_groups(manifest, tmp_path, "gfp")
