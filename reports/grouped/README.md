# Leave-one-session-out results

Each of the 440 original photos received one prediction from a model that excluded its session during training. GFP classified **131 of 181 photos correctly (72.4%)**. mCherry classified **196 of 259 correctly (75.7%)**.

Each fold used a fresh model. The model trained for 20 epochs on the other sessions from the same fluorescence channel. The manifest assigns sessions by capture time across both channels. [Session assignments](../../dataset/groups.md)

| Channel | Correct photos | Image ROC AUC | Sensitivity | Specificity | Mean within-session accuracy | Correct sessions | Session ROC AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| GFP | 131/181 (72.4%) | 0.761 | 89.0% | 51.9% | 76.5% | 3/5 | 0.833 |
| mCherry | 196/259 (75.7%) | 0.835 | 71.2% | 80.8% | 70.8% | 6/8 | 0.867 |

## Read the metrics

| Metric | Meaning |
| --- | --- |
| Correct photos | Number and percentage of photos with a correct strain prediction. Each photo has equal weight. |
| Sensitivity | Fraction of BR6563 photos that the model classifies correctly |
| Specificity | Fraction of BR5486 photos that the model classifies correctly |
| Mean within-session accuracy | Average of the session accuracies. Each session has equal weight. |
| Correct sessions | Number of correct strain predictions after averaging the BR6563 probabilities within each session |
| ROC AUC | Ability of the scores to rank BR6563 above BR5486 across prediction thresholds |

A session prediction selects BR6563 when the mean probability exceeds 0.5. A tie selects BR5486. The image ROC AUC uses one score per reserved photo. The session ROC AUC uses one mean score per reserved session. Both calculations combine predictions from the two strains within one channel.

## Results by session

| Channel | Reserved session | True strain | Training photos | Correct photos | Mean BR6563 probability |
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

These results estimate performance on another acquisition session in this dataset. The images lack physical dish IDs. The same dish might appear in more than one session. Differences in imaging conditions and acquisition dates can affect the estimates.

All BR5486 GFP photos came from February 25. BR6563 GFP photos came from three other dates. Both strains have mCherry photos from May 2. The strain change on that date creates two sessions.

A 30-minute cutoff across both channels gives five GFP folds and eight mCherry folds. All whole-minute cutoffs from 11 through 70 give the same assignments. One fold can reserve several dishes together. [Per-session measurements](folds.csv) · [Per-image predictions](predictions.csv)

The run receipt records the code and manifest checksums, device, PyTorch version, fixed training settings, and metrics for each channel. [Run receipt](run-receipt.json)
