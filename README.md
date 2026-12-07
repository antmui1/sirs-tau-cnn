# SIRS tau fluorescence classifier

This PyTorch convolutional neural network (CNN) predicts the *C. elegans* strain from one pharyngeal fluorescence photo. GFP and mCherry use separate models. Each model returns the probability of BR6563 (class 1). BR5486 (class 0) is the anti-aggregation strain. BR6563 is the pro-aggregation strain. [CNN architecture](docs/architecture.md)

## Project history

Anthony Mui wrote the original classifier in a Jupyter notebook. He later used Codex to convert the notebook into this repository and evaluate how well the classifier identifies strains in photos from a different imaging session.

| Period | Work |
| --- | --- |
| January–March 2025 | Mui developed the fluorescence CNN, photo-level validation, and Grad-CAM analysis. |
| December 2026 conversion | Mui used Codex to package the model, normalize attention per image, and make training and scoring available from the command line. |
| December 2026 follow-up | Mui reconstructed acquisition sessions and evaluated each fluorescence channel on complete held-out sessions. |

The provenance guide maps notebook cells to the current source files and explains the changes to attention, checkpoint selection, and validation. [Research and code history](docs/provenance.md)

## Original photo-level results

The historical GFP poster result was 42/46 correct (91.30%) at epoch 10. The GFP notebook log reached 95.00% at its minimum validation loss, at epoch 20. The mCherry log recorded 55.56% at epoch 1. [Poster and notebook results](reports/README.md)

## Follow-up results on reserved sessions

Each model trained on other sessions and scored each reserved photo once. The evaluation covers 440 original photos across eight acquisition sessions. Five sessions contain GFP photos. All eight contain mCherry photos.

| Channel | Correct photos | Photo accuracy | ROC AUC | BR6563 sensitivity | BR5486 specificity | Correct sessions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| GFP | 131/181 | 72.4% | 0.761 | 89.0% | 51.9% | 3/5 |
| mCherry | 196/259 | 75.7% | 0.835 | 71.2% | 80.8% | 6/8 |

Sensitivity measures how often the model identifies BR6563 correctly. Specificity measures how often it identifies BR5486 correctly. For the session result, each model averages the BR6563 probabilities across the reserved session. The filename timestamps identify acquisition sessions. One session can contain several physical dishes. [Fold results and predictions](reports/grouped/README.md) · [Session assignments](dataset/groups.md)

## Documentation

| Task | Guide |
| --- | --- |
| Download images and check acquisition counts | [Dataset](dataset/README.md) |
| Rebuild the sessions or supply verified dish IDs | [Session assignments](dataset/groups.md) |
| Understand the layers, training objective, and Grad-CAM | [CNN architecture](docs/architecture.md) |
| Select a command or interpret an output file | [Command reference](docs/commands.md) |
| Trace a photo through the source code | [Implementation and tests](docs/implementation.md) |

## Install the package

Use Git and Python 3.10 or later. Run project commands from the repository root.

1. Clone the repository.

   ```sh
   git clone https://github.com/antmui1/sirs-tau-cnn.git
   ```

2. Enter the repository directory.

   ```sh
   cd sirs-tau-cnn
   ```

3. Create a Python environment.

   ```sh
   python -m venv .venv
   ```

4. Activate the environment. In PowerShell, run `.\.venv\Scripts\Activate.ps1`. In Bash or Zsh, run `source .venv/bin/activate`.

5. Install the package and its dependencies.

   ```sh
   python -m pip install .
   ```

6. Check the installed command.

   ```sh
   sirs-tau --help
   ```

The package uses CUDA when PyTorch detects a compatible GPU. Use `--device cpu` to select the CPU. The published runs used PyTorch `2.6.0+cu126` with CUDA. [Run settings](reports/grouped/run-receipt.json)

## Reproduce the study

Download the image archive. Extract it in the repository root. The default paths are `data/` for the images and `dataset/folds.csv` for the session assignments. [Archive and extraction instructions](dataset/README.md)

Run each channel separately.

```sh
sirs-tau cross-validate --channel gfp --out runs/session-gfp
sirs-tau cross-validate --channel mcherry --out runs/session-mcherry
```

Each fold trains a fresh model for 20 epochs. Only training photos contribute augmented views. The model scores each reserved original once after the final epoch. The command writes one prediction per original to `summary/predictions.csv` inside the run directory. [Command inputs and outputs](docs/commands.md) · [Published predictions](reports/grouped/predictions.csv)

## Train a model for new photos

A checkpoint contains the trained model weights. Use `train` to create one checkpoint for each channel. Reserve independent dishes if you plan to measure accuracy on new photos.

```sh
sirs-tau train --class-0 data/gfp/BR5486/original --class-1 data/gfp/BR6563/original --out runs/gfp-all
sirs-tau train --class-0 data/mcherry/BR5486/original --class-0 data/mcherry/BR5486/new --class-1 data/mcherry/BR6563/original --class-1 data/mcherry/BR6563/new --out runs/mcherry-all
```

Each command writes `final.pth` in its output directory. Use the checkpoint from the same fluorescence channel as the new photos.

For **unlabeled GFP photos**, replace `data/unlabeled` with your image directory. The following command also writes a Grad-CAM heatmap for each prediction.

```sh
sirs-tau predict --images data/unlabeled --weights runs/gfp-all/final.pth --grad-cam --out results/gfp-unlabeled
```

For **labeled GFP photos**, replace the two `external/` paths with directories for the corresponding strains.

```sh
sirs-tau evaluate --class-0 external/BR5486 --class-1 external/BR6563 --weights runs/gfp-all/final.pth --out results/gfp-external
```

## Run the tests

Install the test dependencies. Run the tests from the repository root. The tests create their own image fixtures.

```sh
python -m pip install -e ".[test]"
python -m pytest
```
