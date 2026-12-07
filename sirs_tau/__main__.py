"""Command-line interface for the fluorescence classifier."""

import argparse
import csv
from pathlib import Path

import torch

from .cross_validation import cross_validate
from .data import discover, labeled_samples
from .sessions import write_folds
from .workflow import plot_histories, read_split, score, train


def positive(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("Expected a positive integer.")
    return number


def main():
    parser = argparse.ArgumentParser(
        description="Train and analyze a grayscale fluorescence classifier."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    folds = sub.add_parser(
        "build-folds",
        help="Generate acquisition-session assignments from an image manifest.",
    )
    folds.add_argument("--manifest", type=Path, default=Path("dataset/manifest.csv"))
    folds.add_argument("--out", type=Path, default=Path("dataset/folds.csv"))
    fit = sub.add_parser(
        "train", help="Fit a deployment checkpoint on all supplied originals."
    )
    cv = sub.add_parser(
        "cross-validate", help="Hold out one complete sample group per fold."
    )
    cv.add_argument("--manifest", type=Path, default=Path("dataset/folds.csv"))
    cv.add_argument("--data", type=Path, default=Path("data"))
    cv.add_argument("--channel", required=True, choices=("gfp", "mcherry"))
    cv.add_argument("--epochs", type=positive, default=20)
    cv.add_argument("--seed", type=int, default=42)
    fit.add_argument("--epochs", type=positive, default=20)
    fit.add_argument("--seed", type=int, default=42)
    evaluate = sub.add_parser(
        "evaluate", help="Measure a saved checkpoint on labeled originals."
    )
    evaluate.add_argument(
        "--split",
        type=Path,
        help="Evaluate only the validation rows in a saved split.csv.",
    )
    predict = sub.add_parser("predict", help="Classify unlabeled images.")
    predict.add_argument("--images", required=True, type=Path)
    for command in (fit, evaluate):
        for label in (0, 1):
            command.add_argument(
                f"--class-{label}",
                dest=f"class{label}",
                type=Path,
                required=True,
                action="append",
                help=f"Folder of original class {label} images. Repeat for additional folders.",
            )
    for command in (evaluate, predict):
        command.add_argument("--weights", required=True, type=Path)
        command.add_argument(
            "--grad-cam",
            action="store_true",
            help="Write predicted-class overlays and coverage.",
        )
    for command in (fit, cv, evaluate, predict):
        command.add_argument(
            "--out", required=True, type=Path, help="New run or results directory."
        )
        command.add_argument("--batch-size", type=positive, default=8)
        command.add_argument("--device", choices=("cpu", "cuda"), default=None)
    compare = sub.add_parser(
        "compare", help="Plot validation histories from two or more runs."
    )
    compare.add_argument("runs", nargs="+", type=Path)
    compare.add_argument("--out", required=True, type=Path, help="New PNG file.")
    args = parser.parse_args()
    if args.command == "build-folds":
        write_folds(args.manifest, args.out)
        return
    if args.command == "compare":
        if args.out.exists():
            parser.error("Choose a new plot filename.")
        if len(args.runs) < 2 or len({p.name for p in args.runs}) != len(args.runs):
            parser.error("Supply at least two run directories with distinct names.")
        histories = {}
        for path in args.runs:
            with (path / "history.csv").open(encoding="utf-8") as source:
                histories[path.name] = list(csv.DictReader(source))
        args.out.parent.mkdir(parents=True, exist_ok=True)
        plot_histories(histories, args.out)
        return
    if args.device == "cuda" and not torch.cuda.is_available():
        parser.error("CUDA was requested but is unavailable.")
    device = torch.device(
        args.device or ("cuda" if torch.cuda.is_available() else "cpu")
    )
    if args.command == "cross-validate":
        cross_validate(
            args.manifest,
            args.data,
            args.channel,
            args.out,
            device,
            epochs=args.epochs,
            batch_size=args.batch_size,
            seed=args.seed,
        )
        return
    if args.command == "predict":
        samples = discover([args.images], None)
    else:
        samples = labeled_samples(args.class0, args.class1)
    if args.command == "train":
        train(
            samples,
            args.out,
            device,
            epochs=args.epochs,
            batch_size=args.batch_size,
            seed=args.seed,
        )
    else:
        if args.command == "evaluate" and args.split:
            samples = read_split(args.split, samples)
        score(samples, args.weights, args.out, device, args.batch_size, args.grad_cam)


if __name__ == "__main__":
    main()
