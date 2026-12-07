# Leave-one-acquisition-group-out results

Each of the 440 original photos received one held-out prediction. For each channel, each model trained on all other groups for 20 epochs, starting from fresh weights. The fold manifest groups both channels by capture time before training. [Acquisition times and fold definitions](../../dataset/groups.md)

| Channel | Correct photos | Image ROC AUC | Sensitivity | Specificity | Mean within-group accuracy | Correct groups | Group ROC AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GFP | 131/181 (72.4%) | 0.761 | 89.0% | 51.9% | 76.5% | 3/5 | 0.833 |
| mCherry | 196/259 (75.7%) | 0.835 | 71.2% | 80.8% | 70.8% | 6/8 | 0.867 |

Image accuracy gives each photo equal weight. Sensitivity is the fraction of BR6563 photos classified correctly. Specificity is the corresponding fraction for BR5486. Mean within-group accuracy gives each inferred group equal weight. Group predictions average the class-1 probability over the photos in a held-out group and select BR6563 when the mean exceeds 0.5. The ROC AUC values pool out-of-fold predictions across the two strains.

## Results by held-out group

| Channel | Held-out group | True strain | Training originals | Correct photos | Mean BR6563 probability |
| --- | --- | --- | ---: | ---: | ---: |
| GFP | BR5486-20250225-1654 | BR5486 | 120 | 23/61 | 0.585 |
| GFP | BR5486-20250225-1758 | BR5486 | 161 | 19/20 | 0.044 |
| GFP | BR6563-20250224-1592 | BR6563 | 141 | 39/40 | 0.952 |
| GFP | BR6563-20250226-1820 | BR6563 | 141 | 39/40 | 0.949 |
| GFP | BR6563-20250227-1900 | BR6563 | 161 | 11/20 | 0.488 |
| mCherry | BR5486-20250225-1654 | BR5486 | 219 | 40/40 | 0.015 |
| mCherry | BR5486-20250225-1758 | BR5486 | 219 | 39/40 | 0.035 |
| mCherry | BR5486-20250502-1967 | BR5486 | 219 | 18/40 | 0.555 |
| mCherry | BR6563-20250224-1592 | BR6563 | 239 | 15/20 | 0.679 |
| mCherry | BR6563-20250226-1820 | BR6563 | 219 | 30/40 | 0.730 |
| mCherry | BR6563-20250227-1900 | BR6563 | 219 | 34/40 | 0.822 |
| mCherry | BR6563-20250502-2007 | BR6563 | 249 | 3/10 | 0.317 |
| mCherry | BR6563-20250505-2017 | BR6563 | 230 | 17/29 | 0.553 |

## Interpretation

The evaluation estimates performance on another acquisition group in this dataset. Physical dish IDs were unavailable. Reused dishes, imaging conditions and date can affect the estimates. For GFP, all BR5486 images were acquired on February 25, while BR6563 images came from three other dates. In mCherry the May 2 session includes both strains.

The 30-minute rule pools both channels on one camera timeline and yields five GFP folds and eight mCherry folds. Every whole-minute threshold from 11 through 70 gives identical assignments. This conservative grouping can hold out multiple physical dishes together.

The receipt records the exact code, manifest digests, device, software version and fixed training settings. [Per-image predictions](predictions.csv) · [Per-group measurements](folds.csv) · [Run receipt](run-receipt.json)
