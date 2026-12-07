# SIRS tau fluorescence classifier

A PyTorch CNN classifies pharyngeal fluorescence images from two *C. elegans* strains. BR5486 is the anti-aggregation strain (class 0) and BR6563 is the pro-aggregation strain (class 1). The inputs are GFP or mCherry images, and the output is the probability of class 1. Each channel has its own model. The study estimates how the classifier performs on a held-out acquisition group, using capture times from both channels to group photos that may share a dish. [CNN architecture](docs/architecture.md) · [Acquisition times and fold assignments](dataset/groups.md) · [Dataset download](dataset/README.md) · [Study reports](reports/README.md)

## Reproduce the grouped evaluation

Install the package and extract the image release in the repository root. The following commands run all folds for each channel.

```sh
python -m pip install .
sirs-tau cross-validate --channel gfp --out runs/session-gfp
sirs-tau cross-validate --channel mcherry --out runs/session-mcherry
```

Each fold withholds every original of the selected channel from one acquisition session and trains a fresh CNN on the other groups. Only training originals generate rotated and reflected views. The held-out photos are scored once at the end of 20 fixed epochs. The default batch size is 8, Adam learning rate is 0.001, and seed is 42. The image loader converts each photo to 256 × 256 grayscale and rescales its intensity to [−1, 1]. The CNN then applies lightness attention to each image. The 60 supplied grayscale derivatives and historical train/test copies are excluded.

The output contains each fold’s training loss, predictions and counts. The `summary/` directory contains all out-of-fold predictions, a confusion matrix, pooled image accuracy and ROC AUC, mean within-group accuracy, and group-level metrics obtained by averaging the class-1 probabilities within each held-out group. A tie at 0.5 predicts class 0. Each group contains one strain, so ROC AUC is defined only after pooling groups of both strains. Repeating the same command resumes completed folds. Supply `--manifest` to use a corrected image-to-dish mapping or `--device cpu` for CPU training.

## Fit a model and score new images

Use `train` to fit a deployment checkpoint on all originals supplied for one channel. Reserve separately collected dishes for external evaluation. Repeat a class flag to include another folder.

```sh
sirs-tau train --class-0 data/gfp/BR5486/original --class-1 data/gfp/BR6563/original --out runs/gfp-all
sirs-tau predict --images data/unlabeled --weights runs/gfp-all/final.pth --grad-cam --out results/unlabeled
sirs-tau evaluate --class-0 external/BR5486 --class-1 external/BR6563 --weights runs/gfp-all/final.pth --out results/external
```

Prediction CSVs contain the source filename, predicted class and class-1 probability. Optional Grad-CAM overlays show where the predicted class is sensitive to the last convolutional features. The model accepts state dictionaries from the source ShuffleNet-style architecture. Per-image attention can yield different predictions from the original batch-dependent implementation.

## Tests

```sh
python -m pip install -e ".[test]"
python -m pytest
```
