# How the program works

The package has two paths from images to predictions. Cross-validation fits one model per reserved session and collects predictions from all folds. Checkpoint scoring loads one trained model and predicts the strain for each input photo. [Command reference](commands.md)

## Source files

| File | Responsibility |
| --- | --- |
| [Package configuration](../pyproject.toml) | Declare dependencies and connect the `sirs-tau` command to `main()`. |
| [Command entry point](../sirs_tau/__main__.py) | Read command arguments, select the device, and start the requested workflow. |
| [Image data](../sirs_tau/data.py) | Discover image files, attach strain labels, and produce input tensors. |
| [CNN](../sirs_tau/model.py) | Apply brightness weights, extract features with ShuffleNet blocks, and compute two class scores. |
| [Model workflows](../sirs_tau/workflow.py) | Fit models, save weights, score images, calculate metrics, and draw plots and heatmaps. |
| [Cross-validation](../sirs_tau/cross_validation.py) | Check the manifest, construct folds, resume completed folds, and combine predictions. |
| [Session assignments](../sirs_tau/sessions.py) | Generate the fold manifest from camera numbers, timestamps, and strain labels for the follow-up evaluation. |

## Prepare an image

A `Sample` contains the image path, its strain label, and its source directory index. The unlabeled prediction path uses an empty label in the output CSV. The image loader sorts paths within each source directory. It rejects a path that appears twice in the labeled inputs.

The dataset returns one grayscale tensor and one label for each index. During training, each original has eight indices. Integer division by eight selects the original. The remainder selects the view.

| View index | Operation before resizing |
| --- | --- |
| 0 | Use the original orientation. |
| 1, 2, 3 | Rotate by 90°, 180°, or 270°, respectively. |
| 4, 5 | Flip horizontally or vertically, respectively. |
| 6, 7 | Apply the corresponding flip, then rotate by 90°. |

Pillow rotates within the original canvas. A quarter turn can crop edges and add empty areas on a rectangular image. The loader uses bilinear interpolation to resize each view to 256 × 256. It caches up to 2,048 resized training views as 8-bit tensors. The loader converts each selected view to floating point and scales it to [−1, 1]. Evaluation uses view 0 once per original. [Layer dimensions and scores](architecture.md)

## Fit and save a model

1. Set the PyTorch seed and initialize a new CNN.
2. Shuffle the training views with a seeded generator.
3. For each batch, compute the two logits and the cross-entropy loss.
4. Calculate gradients with backpropagation.
5. Apply one Adam update per batch.
6. Record the mean loss per training view after each epoch.

Training stops with an error if the mean loss becomes nonfinite. The `train` command saves the final parameter and buffer values in `final.pth`. Scoring constructs the same CNN, loads this state dictionary, and switches to evaluation mode. The checkpoint requires this model’s layer names and parameter shapes. [Training and scoring options](commands.md#checkpoints-and-predictions)

## Assign folds and resume a run

Cross-validation first filters the manifest by fluorescence channel. It checks each selected path and its file checksum. Every group must contain one strain label. Each strain needs at least two groups.

The command sorts group IDs and assigns fold numbers in that order. Each fold excludes every path from its reserved group before it selects training views. All eight views of each training original stay in that fold’s training set. The model scores only original photos from the reserved group after the final epoch.

The command writes the settings in `run.json`. It hashes the manifest bytes and the four modules for data, model, workflow, and cross-validation. To resume, the current settings and hashes must match that file. Each fold writes to a temporary directory. The command renames the directory after the fold finishes. It skips completed fold directories on the next run.

Before writing the summary, the command checks all prediction paths against the selected originals. It also checks the row count. Each original must have exactly one prediction. [Fold manifest](../dataset/folds.csv) · [Session definitions](../dataset/groups.md)

## Score and summarize

The scoring function applies softmax to the two logits. It records the BR6563 probability and the index of the larger logit. Labeled scoring also calculates loss, accuracy, ROC AUC, and a confusion matrix. Unlabeled scoring writes predictions. Both commands can generate Grad-CAM overlays.

The grouped summary combines fold losses in proportion to the number of reserved photos. Pooled accuracy gives each photo equal weight. Mean within-session accuracy gives each session equal weight. A separate decision uses the mean BR6563 probability for each session. A mean above 0.5 predicts BR6563. [Metric definitions](../reports/grouped/README.md#read-the-metrics)

For Grad-CAM, the code gives the heatmap and grayscale image equal weight in the PNG. It applies the `jet` color scale to the normalized heatmap. The `overlay` field links each prediction to its numbered PNG. For validation histories, `compare` reads saved metrics and plots loss, accuracy, and ROC AUC against epoch. [Grad-CAM calculation](architecture.md#grad-cam-heatmaps) · [Historical file formats](commands.md#historical-validation-files)

## Tests

| Test file | Checks |
| --- | --- |
| [CNN tests](../tests/test_model.py) | Per-image attention, constant images, layer dimensions, and two finite output scores |
| [Workflow test](../tests/test_workflow.py) | Fold separation, resume checks, prediction coverage, checkpoint scoring, Grad-CAM dimensions, and duplicate rejection |
| [Session tests](../tests/test_acquisition_sessions.py) | Rebuilt manifest, unique originals, known session boundaries, channel switches, and fold counts |

Run `python -m pytest` after installing the test dependencies. [Test setup](../README.md#run-the-tests)
