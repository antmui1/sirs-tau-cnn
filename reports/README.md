# Historical validation results

The researcher confirmed that the 95% run used **GFP** and the 55.56% run used **mCherry**. The original filenames were `best_model_POSTREGIONAL.pth` and `best_model_mCherry.pth`, respectively. The preceding notebook cell lists 79 May mCherry photos. The exact photos used for either saved checkpoint are unconfirmed.

| Historical run | Epoch with lowest validation loss | Validation loss | Photo accuracy | ROC AUC |
| --- | ---: | ---: | ---: | ---: |
| GFP | 20 | 0.0762 | 95.00% | 1.000 |
| mCherry | 1 | 2.3018 | 55.56% | 0.242 |

![Validation loss, accuracy and ROC AUC across the two historical runs](historical-curves.png)

The table and figure use the validation lines printed during training. The CSV contains all 40 rows at the precision printed by the original runs. Its accuracy values are fractions. [Epoch-by-epoch measurements](historical-validation.csv)

### Interpretation

The 135-batch run ended at epoch 20 with loss 5.9503 and ROC AUC 0.322. Its highest ROC AUC was 0.841 at a different epoch from the loss-selected checkpoint. Selecting a model by AUC would answer a different question.

A later GFP plotting cell loads a different CSV from the one written by the 95% run. The historical preparation split individual photos at random, so photos from the same dish could occur in both training and validation. The current study holds out a whole acquisition session. [How the sessions were reconstructed](../dataset/groups.md)

### Verification of the packaged implementation

The source file stored printed metrics separately from its images and checkpoints. The [image release](../dataset/README.md) records the supplied data. The package was exercised on generated grayscale fixtures through training, checkpoint reloading, validation and Grad-CAM rendering. The architecture accepted all 338 entries of an original-architecture state dictionary, and its logits matched on a nonconstant single-image input using identical weights.
