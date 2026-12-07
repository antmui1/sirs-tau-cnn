# Study results

The current evaluation reserves complete acquisition sessions. It covers 440 original photos in 13 channel-specific folds across eight sessions. The session report contains the metrics and all per-image predictions. [Session results](grouped/README.md)

## Historical photo-level validation

### Poster evaluation

At epoch 10, the GFP model classified **42 of 46 photos correctly (91.30%)**. Its validation loss was 0.1507. Its ROC AUC was 1.000. The model identified all 25 BR6563 photos, which gives **100% sensitivity**. It identified 17 of 21 BR5486 photos, which gives **80.95% specificity**.

| Actual strain | Predicted BR5486 | Predicted BR6563 |
| --- | ---: | ---: |
| BR5486 (anti-aggregation) | 17 | 4 |
| BR6563 (pro-aggregation) | 0 | 25 |

The poster’s mCherry table selects epoch 1. It reports validation loss of 2.302, accuracy of 55.56%, and ROC AUC of 0.242. The poster and notebook show different GFP training curves. Both historical evaluations measure performance on individual photos. [Acquisition design and image counts](../dataset/README.md)

Metrics from Anthony Mui, *The Effect of Tau Aggregation on Microtubule Regulation in Muscle Tissue*, Results, p. 1.

### Notebook training logs

Training ran for 20 epochs. After each epoch, the training loop evaluated the validation photos. It saved the weights each time validation loss reached a new minimum.

| Channel | Epoch with lowest validation loss | Validation loss | Photo accuracy | ROC AUC |
| --- | ---: | ---: | ---: | ---: |
| GFP | 20 | 0.0762 | 95.00% | 1.000 |
| mCherry | 1 | 2.3018 | 55.56% | 0.242 |

![GFP and mCherry validation loss, accuracy and ROC AUC by epoch](historical-curves.png)

The CSV contains one row per channel and epoch. It records accuracy and ROC AUC on a scale from 0 to 1. [Epoch measurements](historical-validation.csv)

### Notebook image directories

The preparation cell reads `NEW mCHERRY FLO BR5486` and `NEW mCHERRY FLO BR6563`. It shuffles the photos within each class. It copies each split into `dataset/train/{0,1}` and `dataset/val/{0,1}`. Its output lists 59 training photos and 20 validation photos from the 79 May originals. Each training photo produces eight views through rotations and reflections. [BR5486 mCherry folder](https://drive.google.com/drive/folders/1LJ2Z3N0bq6FwJX6ywqB9TpTAEVdQ7ycO) · [BR6563 mCherry folder](https://drive.google.com/drive/folders/1-kZSLdzRQSxkvq4KLx43OKShUfRNl2BZ)

A separate cell creates additional views from photos in `dataset/val/0` and `dataset/val/1`. Its output filenames match 21 BR5486 originals and 25 BR6563 originals from the GFP folders. Both training loops read the active image loaders. Each loop writes summary metrics per epoch. [BR5486 GFP folder](https://drive.google.com/drive/folders/1PI7X8rqtg9_2uvMzoxejcm2QFQdw0n_n) · [BR6563 GFP folder](https://drive.google.com/drive/folders/156ByFOLXjG91Tl4QLTlfZHSrj1efHu00)

The packaged `cross-validate` command assigns originals to sessions before augmentation. Each fold trains on the other sessions. The model scores each reserved original once. [Session assignments](../dataset/groups.md)
