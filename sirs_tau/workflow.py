"""Fit checkpoints, score images and write validation or held-out measurements."""

import csv
import json
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import torch
from matplotlib import colormaps
from matplotlib.figure import Figure
from PIL import Image
from sklearn.metrics import confusion_matrix, roc_auc_score
from torch.nn import functional as F
from torch.utils.data import DataLoader

from .data import FluorescenceImages, split_samples
from .model import CNN


@contextmanager
def new_output(path):
    path = Path(path).resolve()
    if path.exists():
        raise FileExistsError(f"Choose a new output directory: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as tmp:
        output = Path(tmp) / "result"
        output.mkdir()
        yield output
        output.rename(path)


def write_csv(path, records):
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)


def read_split(path, originals):
    with path.open(encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    keys = {
        (int(r["label"]), int(r["folder_index"]), r["filename"])
        for r in rows
        if r["split"] == "validation"
    }
    samples = [s for s in originals if s.key in keys]
    if not keys or len(samples) != len(keys):
        raise ValueError("Validation split does not match the class folders provided.")
    return samples


def gradcam(model, images):
    """Return logits and normalized last-layer maps for the predicted class."""
    features = model.features(images)
    logits = model.classify(features)
    best = logits.argmax(dim=1)
    (gradients,) = torch.autograd.grad(logits.gather(1, best[:, None]).sum(), features)
    maps = (
        (features * gradients.mean(dim=(2, 3), keepdim=True))
        .sum(1, keepdim=True)
        .relu()
    )
    maps = F.interpolate(
        maps, size=images.shape[-2:], mode="bilinear", align_corners=False
    )
    maps = maps - maps.amin(dim=(2, 3), keepdim=True)
    return logits.detach(), (
        maps / maps.amax(dim=(2, 3), keepdim=True).clamp_min(1e-12)
    ).detach()


def measure(model, samples, device, batch_size, overlay_dir=None):
    model.eval()
    loader = DataLoader(FluorescenceImages(samples), batch_size=batch_size)
    records = []
    total_loss = 0.0
    labeled = samples[0].label is not None
    if overlay_dir is not None:
        overlay_dir.mkdir()
    for images, labels in loader:
        images = images.to(device)
        if overlay_dir is None:
            with torch.inference_mode():
                logits = model(images)
        else:
            logits, maps = gradcam(model, images)
            maps = maps[:, 0].cpu().numpy()
        if labeled:
            total_loss += F.cross_entropy(
                logits, labels.to(device), reduction="sum"
            ).item()
        probabilities = logits.softmax(dim=1)[:, 1].cpu().tolist()
        predictions = logits.argmax(dim=1).cpu().tolist()
        for i, probability in enumerate(probabilities):
            index = len(records)
            sample = samples[index]
            record = {
                "folder_index": sample.folder_index,
                "filename": sample.path.name,
                "label": sample.label,
                "predicted": predictions[i],
                "probability_1": probability,
            }
            if overlay_dir is not None:
                heatmap = maps[i]
                gray = ((images[i, 0].cpu().numpy() + 1) / 2).clip(0, 1)
                colors = colormaps["jet"](heatmap)[:, :, :3]
                rgb = ((colors + gray[:, :, None]) * 127.5).astype(np.uint8)
                filename = f"{index:06d}.png"
                Image.fromarray(rgb).save(overlay_dir / filename)
                record.update(
                    overlay=f"{overlay_dir.name}/{filename}",
                    fraction_above_half=float((heatmap > 0.5).mean()),
                )
            records.append(record)
    if not labeled:
        return records, None
    actual = [r["label"] for r in records]
    predicted = [r["predicted"] for r in records]
    probabilities = [r["probability_1"] for r in records]
    metrics = {
        "images": len(records),
        "loss": total_loss / len(records),
        "accuracy": float(np.mean(np.equal(actual, predicted))),
        "roc_auc": float(roc_auc_score(actual, probabilities))
        if len(set(actual)) == 2
        else None,
        "confusion_matrix": confusion_matrix(actual, predicted, labels=[0, 1]).tolist(),
    }
    return records, metrics


def save_predictions(output, records, metrics):
    write_csv(output / "predictions.csv", records)
    if metrics is not None:
        (output / "metrics.json").write_text(
            json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
        )
        figure = Figure(figsize=(4, 4), layout="constrained")
        ax = figure.subplots()
        matrix = np.array(metrics["confusion_matrix"])
        ax.imshow(matrix, cmap="Blues")
        for (i, j), count in np.ndenumerate(matrix):
            ax.text(
                j,
                i,
                str(count),
                ha="center",
                va="center",
                color="white" if count > matrix.max() / 2 else "black",
            )
        ax.set(
            xlabel="Predicted class",
            ylabel="Observed class",
            xticks=[0, 1],
            yticks=[0, 1],
        )
        figure.savefig(output / "confusion-matrix.png", dpi=140)


def plot_histories(histories, output):
    figure = Figure(figsize=(11, 3.7), layout="constrained")
    axes = figure.subplots(1, 3)
    for label, history in histories.items():
        for ax, key, title in zip(
            axes,
            ("val_loss", "val_accuracy", "val_roc_auc"),
            ("Validation loss", "Accuracy", "ROC AUC"),
            strict=True,
        ):
            ax.plot(
                [int(r["epoch"]) for r in history],
                [float(r[key]) for r in history],
                label=label,
            )
            ax.set(xlabel="Epoch", ylabel=title)
    axes[0].legend(frameon=False)
    figure.savefig(output, dpi=140)


def train(samples, destination, device, *, epochs=20, batch_size=8, seed=42):
    training, validation = split_samples(samples, seed)
    torch.manual_seed(seed)
    with new_output(destination) as output:
        write_csv(
            output / "split.csv",
            [
                {
                    "split": name,
                    "label": s.label,
                    "folder_index": s.folder_index,
                    "filename": s.path.name,
                }
                for name, rows in [("train", training), ("validation", validation)]
                for s in rows
            ],
        )
        model = CNN().to(device)
        optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
        loader = DataLoader(
            FluorescenceImages(training, augment=True),
            batch_size=batch_size,
            shuffle=True,
            generator=torch.Generator().manual_seed(seed),
        )
        best_loss = float("inf")
        history = []
        for epoch in range(1, epochs + 1):
            model.train()
            total_loss = 0.0
            for images, labels in loader:
                optimizer.zero_grad()
                loss = F.cross_entropy(model(images.to(device)), labels.to(device))
                loss.backward()
                optimizer.step()
                total_loss += loss.item() * len(labels)
            _, stats = measure(model, validation, device, batch_size)
            if not np.isfinite(stats["loss"]):
                raise ValueError("Non-finite validation loss.")
            history.append(
                {
                    "epoch": epoch,
                    "train_loss": total_loss / len(loader.dataset),
                    "val_loss": stats["loss"],
                    "val_accuracy": stats["accuracy"],
                    "val_roc_auc": stats["roc_auc"],
                }
            )
            if stats["loss"] < best_loss:
                best_epoch, best_loss = epoch, stats["loss"]
                torch.save(model.state_dict(), output / "best.pth")
            print(
                f"Epoch {epoch}/{epochs} | validation loss {stats['loss']:.4f}",
                flush=True,
            )
        write_csv(output / "history.csv", history)
        plot_histories({"Validation": history}, output / "learning-curves.png")
        model.load_state_dict(
            torch.load(output / "best.pth", map_location=device, weights_only=True)
        )
        records, stats = measure(model, validation, device, batch_size)
        save_predictions(output, records, stats)
        config = {
            "best_epoch": best_epoch,
            "epochs": epochs,
            "batch_size": batch_size,
            "learning_rate": 0.001,
            "seed": seed,
            "train_originals": len(training),
            "validation_originals": len(validation),
            "train_views_per_image": 8,
            "device": str(device),
            "torch": str(torch.__version__),
        }
        (output / "run.json").write_text(
            json.dumps(config, indent=2) + "\n", encoding="utf-8"
        )


def score(samples, weights, destination, device, batch_size, overlays):
    model = CNN().to(device)
    model.load_state_dict(torch.load(weights, map_location=device, weights_only=True))
    with new_output(destination) as output:
        records, stats = measure(
            model, samples, device, batch_size, output / "gradcam" if overlays else None
        )
        save_predictions(output, records, stats)
