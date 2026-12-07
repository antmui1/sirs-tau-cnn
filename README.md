# SIRS tau fluorescence classifier

Classify a grayscale fluorescence image into one of two labeled groups. The PyTorch model uses lightness attention and ShuffleNet-style blocks. It returns the probability of class 1 and can generate a Grad-CAM overlay for its predicted class.

The study compares BR5486 (class 0) and BR6563 (class 1) in GFP and mCherry fluorescence images. Download and extract the image release in the repository root to use the commands below. [Dataset and source folders](dataset/README.md) · [Study results](reports/README.md)

## Train

Install from the repository root in a Python 3.10+ environment. Supply a folder of original images for each class. To pool folders for one class, repeat its flag. The loader reads PNG, JPEG, TIFF and BMP files directly inside each folder.

```sh
python -m pip install .
sirs-tau train --class-0 data/mcherry/BR5486/original --class-1 data/mcherry/BR6563/original --out runs/mcherry-original
```

The default is 20 epochs, batch size 8, Adam with a learning rate of 0.001, and seed 42. CUDA is selected when available. Use `--device cpu` to run on the CPU. Each training or scoring command takes a new output directory.

Training splits originals within each class, assigning 75% (rounded down) to training and the remainder to validation. Each training original contributes eight rotations and reflections. Each validation original contributes one image. The loader converts images to 256 × 256 grayscale and scales intensities to [−1, 1]. Lightness attention rescales each image independently and assigns zero attention to constant images.

The run directory contains the split manifest, per-epoch losses and metrics, learning curves, and the weights with the lowest validation loss. Validation predictions, the confusion matrix and `metrics.json` use that saved checkpoint. Accuracy and ROC AUC are fractions from 0 to 1. Loss is mean cross-entropy per image.

## Evaluate, predict and compare

To reproduce validation, pass the same class folders in the same order along with the saved split. To evaluate a separately collected labeled cohort, supply its folders and omit `--split`.

```sh
sirs-tau evaluate --class-0 data/mcherry/BR5486/original --class-1 data/mcherry/BR6563/original --split runs/mcherry-original/split.csv --weights runs/mcherry-original/best.pth --grad-cam --out results/mcherry-validation
sirs-tau predict --images data/unlabeled --weights runs/mcherry-original/best.pth --grad-cam --out results/unlabeled
sirs-tau compare runs/gfp-original runs/mcherry-original --out results/channel-comparison.png
```

Predictions include the source filename, folder index, predicted class and class-1 probability. Grad-CAM uses the final convolutional features and predicted-class logit. Its CSV column `fraction_above_half` gives the fraction of pixels above 0.5 on the image’s normalized heatmap. Bright overlays describe model sensitivity in that image. They do not measure tau concentration.

The packaged model accepts plain weight dictionaries from the source ShuffleNet-style architecture. The original implementation computed the lightness range across an entire batch. This package computes it per image, so historical multi-image batch predictions can differ. An image-level split can also place images of the same specimen or acquisition on both sides. For a specimen-level test, reserve separate specimens before supplying the training and external evaluation folders.

## Tests

```sh
python -m pip install -e ".[test]"
python -m pytest
```
