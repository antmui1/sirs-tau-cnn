import csv
import json

import numpy as np
import torch
from PIL import Image

from sirs_tau.data import FluorescenceImages, labeled_samples, split_samples
from sirs_tau.workflow import read_split, score, train


def test_split_training_checkpoint_and_gradcam(tmp_path):
    torch.set_num_threads(1)
    rng = np.random.default_rng(42)
    for label in (0, 1):
        root = tmp_path / str(label)
        root.mkdir()
        for i in range(4):
            image = rng.integers(0, 256, size=(28, 36), dtype=np.uint8)
            Image.fromarray(image).save(root / f"image-{i}.png")
    samples = labeled_samples([tmp_path / "0"], [tmp_path / "1"])
    training, validation = split_samples(samples, 42)
    assert not {s.path for s in training}.intersection(s.path for s in validation)
    assert len(FluorescenceImages(training, augment=True)) == 8 * len(training)
    run, results = tmp_path / "run", tmp_path / "results"
    train(samples, run, torch.device("cpu"), epochs=1, batch_size=8)
    held_out = read_split(run / "split.csv", samples)
    assert {s.key for s in held_out} == {s.key for s in validation}
    score(
        held_out,
        run / "best.pth",
        results,
        torch.device("cpu"),
        batch_size=2,
        overlays=True,
    )
    assert json.loads((results / "metrics.json").read_text()) == json.loads(
        (run / "metrics.json").read_text()
    )
    with (results / "predictions.csv").open() as source:
        predictions = list(csv.DictReader(source))
    assert len(predictions) == 2
    for row in predictions:
        assert 0 <= float(row["probability_1"]) <= 1
        assert 0 <= float(row["fraction_above_half"]) <= 1
        with Image.open(results / row["overlay"]) as overlay:
            assert overlay.size == (256, 256)
