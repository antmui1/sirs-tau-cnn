# Historical validation results

The supplied research record contains two 20-epoch training logs. At the epoch with the lowest validation loss, the run saved as **POSTREGIONAL** reported 95.00% accuracy and ROC AUC 1.000. The run saved as **mCherry** reported 55.56% accuracy and ROC AUC 0.242 under the same checkpoint selection rule.

| Saved run name | Selected epoch | Validation loss | Accuracy | ROC AUC |
| --- | ---: | ---: | ---: | ---: |
| POSTREGIONAL | 20 | 0.0762 | 95.00% | 1.000 |
| mCherry | 1 | 2.3018 | 55.56% | 0.242 |

![Validation loss, accuracy and ROC AUC across the two historical runs](historical-curves.png)

The table and figure use the validation lines printed during training. The CSV contains all 40 rows at the precision printed by the original runs. Its accuracy values are fractions. [Epoch-by-epoch measurements](historical-validation.csv)

### Interpretation

The mCherry run ended at epoch 20 with loss 5.9503 and ROC AUC 0.322. Its highest ROC AUC was 0.841 at a different epoch from the loss-selected checkpoint. Selecting a model by AUC would answer a different question.

The source references GFP and mCherry plots, but the first training log identifies its checkpoint as POSTREGIONAL. The saved material does not establish which original files belonged to each run or whether the same specimens appeared in both training and validation. These observations describe the recorded validation splits. Comparing biological channels or estimating performance on new specimens requires traceable image assignments and an independent test cohort.

### Verification of the packaged implementation

The source file stored printed metrics separately from its images and checkpoints. The [image release](../dataset/README.md) records the supplied data. The package was exercised on generated grayscale fixtures through training, checkpoint reloading, validation and Grad-CAM rendering. The architecture accepted all 338 entries of an original-architecture state dictionary, and its logits matched on a nonconstant single-image input using identical weights.
