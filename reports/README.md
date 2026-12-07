# Study results

The grouped study evaluates 440 original fluorescence images in 13 channel-specific folds across eight acquisition sessions. [Grouped results and per-image predictions](grouped/README.md)

## Historical image-level validation results

### Poster evaluation

At epoch 10 the GFP model classified **42 of 46 images correctly (91.30%)**. Its validation loss was 0.1507 and its ROC AUC was 1.000. The confusion matrix gives **100% sensitivity** for BR6563 and **80.95% specificity** for BR5486.

| Actual strain | Predicted BR5486 | Predicted BR6563 |
| --- | ---: | ---: |
| BR5486 (anti-aggregation) | 17 | 4 |
| BR6563 (pro-aggregation) | 0 | 25 |

The poster’s mCherry table selects epoch 1, with validation loss 2.302, accuracy 55.56% and ROC AUC 0.242. The poster and notebook training log contain distinct GFP training curves. Historical metrics describe photo-level validation. [Acquisition design and image counts](../dataset/README.md)

Metrics from Anthony Mui, *The Effect of Tau Aggregation on Microtubule Regulation in Muscle Tissue*, Results, p. 1.

### Notebook training logs

Training ran for 20 epochs. After each epoch, the training loop evaluated the validation loader and saved the weights whenever validation loss reached a new minimum.

| Channel | Epoch with lowest validation loss | Validation loss | Photo accuracy | ROC AUC |
| --- | ---: | ---: | ---: | ---: |
| GFP | 20 | 0.0762 | 95.00% | 1.000 |
| mCherry | 1 | 2.3018 | 55.56% | 0.242 |

![GFP and mCherry validation loss, accuracy and ROC AUC by epoch](historical-curves.png)

Each row in the CSV records one channel and epoch. Accuracy and ROC AUC range from 0 to 1. [Epoch measurements](historical-validation.csv)

### Data loading

The notebook’s preparation cell reads `NEW mCHERRY FLO BR5486` and `NEW mCHERRY FLO BR6563`. It shuffles each class separately and copies the split into `dataset/train/{0,1}` and `dataset/val/{0,1}`. Its output lists 59 training photos and 20 validation photos from the 79 May mCherry originals. Each training photo produces eight rotated or reflected views. [BR5486 mCherry folder](https://drive.google.com/drive/folders/1LJ2Z3N0bq6FwJX6ywqB9TpTAEVdQ7ycO) · [BR6563 mCherry folder](https://drive.google.com/drive/folders/1-kZSLdzRQSxkvq4KLx43OKShUfRNl2BZ)

A separate validation-augmentation cell reads `dataset/val/0` and `dataset/val/1`. Its output filenames match 21 BR5486 and 25 BR6563 originals from the GFP folders. Both training loops read the active data loaders and write aggregate metrics per epoch. [BR5486 GFP folder](https://drive.google.com/drive/folders/1PI7X8rqtg9_2uvMzoxejcm2QFQdw0n_n) · [BR6563 GFP folder](https://drive.google.com/drive/folders/156ByFOLXjG91Tl4QLTlfZHSrj1efHu00)

The packaged `cross-validate` command assigns originals to acquisition sessions before augmentation. Each fold trains on the other sessions and scores each held-out original once. [Session assignments](../dataset/groups.md)
