# Command inputs and outputs

Use `sirs-tau COMMAND --help` to list the options for one command. Replace `COMMAND` with a name from the table. [Installation and examples](../README.md)

| Command | Input | Main output |
| --- | --- | --- |
| `build-folds` | Image manifest with paths and checksums | CSV of acquisition-session assignments for cross-validation |
| `cross-validate` | One channel, original images, and a fold manifest | One prediction per reserved photo and metrics across folds |
| `train` | At least one image directory per strain | A checkpoint named `final.pth` |
| `predict` | A checkpoint and one directory of unlabeled images | `predictions.csv` |
| `evaluate` | A checkpoint and labeled image directories | `predictions.csv`, `metrics.json`, and `confusion-matrix.png` |
| `compare` | Two or more directories with compatible validation histories | A PNG with validation curves |

You can also run the same commands with `python -m sirs_tau` in the installed environment.

To rebuild session assignments, run `sirs-tau build-folds --manifest dataset/manifest.csv --out dataset/folds.csv`. These are the defaults when you run the command from the repository root. Use your own paths to process another copy of the manifest. The command replaces its destination after it builds the complete table. [Session rules](../dataset/groups.md)

## Options

| Option | Commands | Meaning |
| --- | --- | --- |
| `--channel` | `cross-validate` | Required. Select `gfp` or `mcherry`. |
| `--manifest`, `--data` | `cross-validate` | Defaults to `dataset/folds.csv` and `data/`, respectively. |
| `--class-0`, `--class-1` | `train`, `evaluate` | Required. Supply one or more directories for each strain. |
| `--images` | `predict` | Required. Supply one directory of unlabeled photos. |
| `--weights` | `evaluate`, `predict` | Required. Supply a checkpoint for the image channel. |
| `--epochs`, `--seed` | `train`, `cross-validate` | Defaults are 20 epochs and seed 42. Use a positive integer for epochs. |
| `--batch-size` | All except `compare` | Default is 8. Use a positive integer. |
| `--device` | All except `compare` | Select `cpu` or `cuda`. Automatic selection uses CUDA when available. |
| `--grad-cam` | `evaluate`, `predict` | Include an overlay per photo. This option is off by default. |
| `--split` | `evaluate` | Select validation rows from a historical split CSV. |
| `--out` | All commands | Required. Supply an output directory or, for `compare`, a PNG filename. |

## Image directories and settings

For `train`, `evaluate`, and `predict`, place the images directly inside each input directory. The loader reads PNG, JPEG, TIFF, and BMP files. For labeled data, use `--class-0` for BR5486 and `--class-1` for BR6563. Repeat a class option to include another directory for that strain.

Training uses Adam with a learning rate of 0.001. The defaults are 20 epochs, a batch size of 8, and seed 42. Use `--epochs`, `--batch-size`, and `--seed` to change these settings for `train` or `cross-validate`. Scoring also accepts `--batch-size`. [Image processing and training](architecture.md)

## Cross-validation runs

The fold manifest assigns each original to one group. A fold reserves all photos from one group in the selected channel. The published groups are acquisition sessions. For verified dish IDs or a separate image directory, supply `--manifest` and `--data`. [Manifest format and example](../dataset/groups.md#use-verified-dish-ids)

| Path inside the run directory | Contents |
| --- | --- |
| `run.json` | Channel, epoch count, batch size, seed, device, PyTorch version, and hashes of the code and manifest |
| `fold-01/training-history.csv` | Mean training loss for each epoch of the first fold |
| `fold-01/predictions.csv`, `fold-01/metrics.json` | Predictions and metrics for the first reserved group. Each subsequent fold has its own directory. |
| `summary/predictions.csv` | All reserved predictions, including the image path and group ID |
| `summary/folds.csv` | One row per group with image counts, loss, accuracy, and mean BR6563 probability |
| `summary/metrics.json`, `summary/confusion-matrix.png` | Combined results across folds |

To resume an interrupted evaluation, repeat the command with the same inputs, settings, and output directory. The command reuses completed folds and restarts an incomplete fold. A change to the manifest, model code, device, PyTorch version, or training settings requires a new output directory.

## Checkpoints and predictions

Use a new output directory for each `train`, `evaluate`, or `predict` command. The `train` command fits all supplied images. It writes the final weights, a list of training images in `training.csv`, training loss in `history.csv`, and settings in `run.json`. Cross-validation saves fold predictions and metrics. Use the `train` checkpoint for later scoring.

A prediction row identifies the source by `filename`. For directory-based commands, `folder_index` starts at zero within each class and follows the order of its directory arguments.

| Field | Meaning |
| --- | --- |
| `label` | Observed class. The field is empty for unlabeled images. |
| `predicted` | Class with the larger model score. A tie gives class 0. |
| `probability_1` | Model probability of BR6563, from 0 to 1 |
| `overlay` | Relative path to the heatmap PNG when scoring uses `--grad-cam` |
| `fraction_above_half` | Fraction of heatmap pixels above 0.5 after normalization within the image |

Rows of the confusion matrix represent actual classes. Columns represent predicted classes. Both axes use class 0 first and class 1 second.

Loss is mean cross-entropy per photo. ROC AUC is the area under the receiver operating characteristic curve. It measures how well the scores rank positive photos above negative photos. A fold containing one class has a null ROC AUC. The combined evaluation includes both classes. [Metric definitions and results](../reports/grouped/README.md)

## Historical validation files

Use `evaluate --split PATH` to score validation rows from an existing split CSV. The required columns are `split`, `label`, `folder_index`, and `filename`. The command selects rows with `split=validation`. Supply the class directories in their original order.

Use `compare` with directories that contain a `history.csv` file. Each file must contain `epoch`, `val_loss`, `val_accuracy`, and `val_roc_auc`. Use distinct directory names and a new output filename.

```sh
sirs-tau compare historical/GFP historical/mCherry --out results/validation-curves.png
```

The example paths refer to existing validation histories. Current `train` histories contain `epoch` and `train_loss` only. The published historical CSV includes the channel in its `run` column. To plot those records, save each channel’s rows in a separate directory as `history.csv`. [Historical measurements](../reports/historical-validation.csv)

## Run errors

| Condition | Action |
| --- | --- |
| An image directory is empty or missing. | Check the directory path and file extensions. Place images directly in the directory. |
| A selected path or checksum appears twice. | Keep one manifest row per original image. |
| A checksum differs from the manifest. | Check the image against the released original or the manifest for your own dataset. |
| A group has two strain labels. | Check the group IDs against the specimen records. |
| A strain has fewer than two groups in the selected channel. | Check the channel and group assignments. Each fold needs training photos from both strains. |
| A run’s settings, code hash, or manifest hash changed. | Select a new output directory. To resume the old run, restore its settings and inputs. |
| CUDA is unavailable. | Select `--device cpu` or use a PyTorch installation that supports the available GPU. |
| A checkpoint fails to load. | Check the model architecture and the path to the weight dictionary. |

[Input and output handling in the source code](implementation.md)
