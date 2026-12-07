# Research and code history

Anthony Mui wrote the original fluorescence CNN notebook from January through March 2025. In December 2026 he used Codex to package the classifier and evaluate it on held-out acquisition sessions.

## Original research, 2025

The references below count cells from one, including empty cells, in `SIRS_CNN_Model_(TAU).ipynb`. The SHA-256 of the source notebook is `7d57e3ce990b8afdbc718816af69d36aeb97f10decec09fc6b4494714a42a8db`.

| Notebook cells | What Mui implemented | Where to find it |
| --- | --- | --- |
| 3 | The lightness-attention layer, ShuffleNet-style blocks, and two-class CNN | [Model](../sirs_tau/model.py) · [Architecture](architecture.md) |
| 4–11 | A photo-level split within each strain, rotations and flips, Adam training with cross-entropy, validation-loss checkpoint selection, and plots of training history | [Historical curves and metrics](../reports/README.md) · [Current data loader](../sirs_tau/data.py) |
| 12–23 | Additional validation-image views, checkpoint scoring, Grad-CAM overlays, and heatmap coverage measurements | [Historical evaluation procedure](../reports/README.md) · [Current scoring and Grad-CAM](../sirs_tau/workflow.py) |

The saved notebook also references a later set of 79 mCherry originals from May 2025. The poster reported **42/46 correct (91.30%)** on its GFP validation photos. The notebook log recorded **95.00%** for GFP and **55.56%** for mCherry at their respective minimum validation losses. The poster and notebook contain different GFP runs. [Historical evidence](../reports/README.md)

## Repository conversion, December 2026

The package exposes training, prediction, labeled evaluation, and overlays as commands. It loads image folders from arguments, generates training views on demand, and writes checkpoints, probabilities, metrics, and plots to a named run directory. [Command reference](commands.md) · [Initial packaged commands](https://github.com/antmui1/sirs-tau-cnn/tree/ea8ce72)

Two changes affect how to interpret results from the packaged classifier.

- Notebook cell 3 normalizes lightness across the batch. The packaged CNN normalizes each photo independently and handles constant-intensity images. It preserves the checkpoint layer names and shapes. [Attention implementation](../sirs_tau/model.py)
- The notebook saved the epoch with the lowest photo-level validation loss. The package's `train` command fits all supplied originals for a fixed number of epochs and saves the final weights. Evaluation uses one original view per photo. [Model workflow](../sirs_tau/workflow.py)

## Follow-up work, December 2026

Mui added a manifest with image checksums and reconstructed acquisition sessions from strain, camera frame numbers, and time gaps across both channels. The `build-folds` command generates the assignments. The `cross-validate` command reserves one whole session per fold and augments only the training originals. A session can include several physical dishes. [Session builder](../sirs_tau/sessions.py) · [Grouping evidence](../dataset/groups.md) · [Cross-validation](../sirs_tau/cross_validation.py)

The follow-up scored 440 original photos. GFP accuracy was **131/181 (72.4%)** and mCherry accuracy was **196/259 (75.7%)**. These values measure performance across held-out sessions. Use the historical report for the original photo-level results. [Session results and predictions](../reports/grouped/README.md)
