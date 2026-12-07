# Historical validation results

The first log most likely belongs to the **May mCherry acquisition**. `POSTREGIONAL` appears in its checkpoint and training CSV filenames. The notebook does not expand that label. The preceding preparation cell prints all 79 May mCherry filenames and assigns 59 photos to training and 20 to validation, ten per strain. Its eight augmented views per training photo and batch size of eight give 59 batches, exactly the number printed in the first log. The 95% validation accuracy corresponds to 19 of 20 if that saved split was used. The checkpoint contains no saved list of its training images.

The second log uses the checkpoint filename `best_model_mCherry.pth` and records 135 batches per epoch. Its exact source photos are unconfirmed. The table uses the epoch with lowest validation loss for each historical run.

| Saved run name | Selected epoch | Validation loss | Accuracy | ROC AUC |
| --- | ---: | ---: | ---: | ---: |
| May mCherry, inferred (`POSTREGIONAL`) | 20 | 0.0762 | 95.00% | 1.000 |
| mCherry | 1 | 2.3018 | 55.56% | 0.242 |

![Validation loss, accuracy and ROC AUC across the two historical runs](historical-curves.png)

The table and figure use the validation lines printed during training. The CSV contains all 40 rows at the precision printed by the original runs. Its accuracy values are fractions. [Epoch-by-epoch measurements](historical-validation.csv)

### Interpretation

The mCherry run ended at epoch 20 with loss 5.9503 and ROC AUC 0.322. Its highest ROC AUC was 0.841 at a different epoch from the loss-selected checkpoint. Selecting a model by AUC would answer a different question.

A later GFP plotting cell reads a different results filename. The plotted label cannot identify the POSTREGIONAL checkpoint. The historical preparation split individual photos at random, so photos from the same dish could occur in both training and validation. The current study holds out a whole acquisition session. [How the sessions were reconstructed](../dataset/groups.md)

### Verification of the packaged implementation

The source file stored printed metrics separately from its images and checkpoints. The [image release](../dataset/README.md) records the supplied data. The package was exercised on generated grayscale fixtures through training, checkpoint reloading, validation and Grad-CAM rendering. The architecture accepted all 338 entries of an original-architecture state dictionary, and its logits matched on a nonconstant single-image input using identical weights.
