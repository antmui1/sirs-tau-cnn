# Historical validation results

Training ran for 20 epochs. After each epoch, the training loop evaluated the validation loader and saved the weights whenever validation loss reached a new minimum.

| Channel | Epoch with lowest validation loss | Validation loss | Photo accuracy | ROC AUC |
| --- | ---: | ---: | ---: | ---: |
| GFP | 20 | 0.0762 | 95.00% | 1.000 |
| mCherry | 1 | 2.3018 | 55.56% | 0.242 |

![GFP and mCherry validation loss, accuracy and ROC AUC by epoch](historical-curves.png)

Each row in the CSV records one channel and epoch. Accuracy and ROC AUC range from 0 to 1. [Epoch measurements](historical-validation.csv)

## Data loading

The notebook’s preparation cell reads `NEW mCHERRY FLO BR5486` and `NEW mCHERRY FLO BR6563`. It shuffles each class separately and copies the split into `dataset/train/{0,1}` and `dataset/val/{0,1}`. Its output lists 59 training photos and 20 validation photos from the 79 May mCherry originals. Each training photo produces eight rotated or reflected views. [BR5486 mCherry folder](https://drive.google.com/drive/folders/1LJ2Z3N0bq6FwJX6ywqB9TpTAEVdQ7ycO) · [BR6563 mCherry folder](https://drive.google.com/drive/folders/1-kZSLdzRQSxkvq4KLx43OKShUfRNl2BZ)

A separate validation-augmentation cell reads `dataset/val/0` and `dataset/val/1`. Its output filenames match 21 BR5486 and 25 BR6563 originals from the GFP folders. Both training loops read the active data loaders and write aggregate metrics per epoch. [BR5486 GFP folder](https://drive.google.com/drive/folders/1PI7X8rqtg9_2uvMzoxejcm2QFQdw0n_n) · [BR6563 GFP folder](https://drive.google.com/drive/folders/156ByFOLXjG91Tl4QLTlfZHSrj1efHu00)

The packaged `cross-validate` command assigns originals to acquisition sessions before augmentation. Each fold trains on the other sessions and scores each held-out original once. [Session assignments](../dataset/groups.md)
