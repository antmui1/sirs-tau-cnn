"""Leave one complete acquisition group out, with fresh weights for every fold."""

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import confusion_matrix, roc_auc_score
from torch.utils.data import Subset

from .data import FluorescenceImages, Sample
from .workflow import fit_fixed, measure, new_output, save_predictions, write_csv


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def load_groups(manifest, root, channel):
    root = root.resolve()
    groups = defaultdict(list)
    paths, digests = set(), set()
    for row in read_rows(manifest):
        if row["channel"] != channel:
            continue
        group = row["group_id"].strip()
        path = (root / row["path"]).resolve()
        if not path.is_relative_to(root) or not group:
            raise ValueError(f"Invalid path or group: {row}")
        label = int(row["label"])
        if label not in (0, 1):
            raise ValueError(f"Invalid binary label for {path}.")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != row["sha256"] or path in paths or digest in digests:
            raise ValueError(f"Duplicate image or checksum mismatch: {path}")
        paths.add(path)
        digests.add(digest)
        groups[group].append(Sample(path, label, 0))
    labels = {}
    for group, samples in groups.items():
        observed = {s.label for s in samples}
        if len(observed) != 1:
            raise ValueError(f"Group {group} has conflicting strain labels.")
        labels[group] = observed.pop()
    if any(list(labels.values()).count(label) < 2 for label in (0, 1)):
        raise ValueError(
            "Each class needs at least two groups for leave-one-group-out evaluation."
        )
    return dict(sorted(groups.items()))


def training_views(dataset, indices):
    return Subset(
        dataset,
        [i * dataset.views + view for i in indices for view in range(dataset.views)],
    )


def summarize(records, folds):
    labels = [int(r["label"]) for r in records]
    predicted = [int(r["predicted"]) for r in records]
    probs = [float(r["probability_1"]) for r in records]
    group_labels = [f["label"] for f in folds]
    group_scores = [f["mean_probability_1"] for f in folds]
    return {
        "images": len(labels),
        "groups": len(folds),
        "accuracy": float(np.mean(np.equal(labels, predicted))),
        "loss": sum(f["loss"] * f["images"] for f in folds) / len(labels),
        "roc_auc": float(roc_auc_score(labels, probs)),
        "confusion_matrix": confusion_matrix(labels, predicted, labels=[0, 1]).tolist(),
        "mean_group_accuracy": float(np.mean([f["accuracy"] for f in folds])),
        "group_vote_accuracy": float(
            np.mean(np.equal(group_labels, np.array(group_scores) > 0.5))
        ),
        "group_roc_auc": float(roc_auc_score(group_labels, group_scores)),
    }


def cross_validate(
    manifest, root, channel, destination, device, *, epochs=20, batch_size=8, seed=42
):
    groups = load_groups(manifest, root, channel)
    samples = [s for group in groups.values() for s in group]
    dataset = FluorescenceImages(samples, augment=True)
    source_hash = hashlib.sha256()
    for name in ("cross_validation.py", "workflow.py", "model.py", "data.py"):
        source_hash.update(Path(__file__).with_name(name).read_bytes())
    config = {
        "channel": channel,
        "epochs": epochs,
        "batch_size": batch_size,
        "seed": seed,
        "device": str(device),
        "torch": str(torch.__version__),
        "source_sha256": source_hash.hexdigest(),
        "manifest_sha256": hashlib.sha256(manifest.read_bytes()).hexdigest(),
    }
    config_path = destination / "run.json"
    if destination.exists():
        if not config_path.is_file() or json.loads(config_path.read_text()) != config:
            raise ValueError(
                "Run settings, inputs or code changed. Choose a new output directory."
            )
    else:
        with new_output(destination) as output:
            (output / "run.json").write_text(json.dumps(config, indent=2) + "\n")
    all_records, folds = [], []
    for k, (group, test_samples) in enumerate(groups.items(), 1):
        fold = destination / f"fold-{k:02d}"
        if not fold.exists():
            held_paths = {s.path for s in test_samples}
            indices = [i for i, s in enumerate(samples) if s.path not in held_paths]
            print(
                f"{channel}: fold {k}/{len(groups)} | held out {group} ({len(held_paths)} images)",
                flush=True,
            )
            with new_output(fold) as output:
                model, history = fit_fixed(
                    training_views(dataset, indices), device, epochs, batch_size, seed
                )
                records, metrics = measure(model, test_samples, device, batch_size)
                for record, sample in zip(records, test_samples, strict=True):
                    record["path"] = sample.path.relative_to(root.resolve()).as_posix()
                    record["group_id"] = group
                write_csv(output / "predictions.csv", records)
                write_csv(output / "training-history.csv", history)
                metrics.update(
                    group_id=group,
                    label=test_samples[0].label,
                    train_originals=len(indices),
                    training_groups=len(groups) - 1,
                    mean_probability_1=float(
                        np.mean([r["probability_1"] for r in records])
                    ),
                )
                (output / "metrics.json").write_text(
                    json.dumps(metrics, indent=2) + "\n"
                )
                del model
        all_records.extend(read_rows(fold / "predictions.csv"))
        folds.append(json.loads((fold / "metrics.json").read_text()))
    if {r["path"] for r in all_records} != {
        s.path.relative_to(root.resolve()).as_posix() for s in samples
    } or len(all_records) != len(samples):
        raise ValueError(
            "Out-of-fold predictions do not cover each source image exactly once."
        )
    if not (destination / "summary").exists():
        with new_output(destination / "summary") as output:
            save_predictions(output, all_records, summarize(all_records, folds))
            write_csv(
                output / "folds.csv",
                [
                    {
                        k: v
                        for k, v in f.items()
                        if k not in ("roc_auc", "confusion_matrix")
                    }
                    for f in folds
                ],
            )
