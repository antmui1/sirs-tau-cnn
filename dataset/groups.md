# Reconstructing acquisition sessions

The filenames give a camera number and local capture time to the minute. A dish usually contributed about 20 photos, but physical dish IDs were not recorded in the files. To keep a potentially shared dish on one side of a fold, pool both channels into a single camera timeline. Start a session on a strain change, a date change, or a pause of at least 30 minutes. A channel switch alone never starts a new session. A session can include multiple dishes.

This cutoff comes from the acquisition times. Across the 433 adjacent same-day, same-strain pairs in the combined timeline, 432 gaps were ten minutes or less. The remaining gap was 70 minutes, on February 25 between 10:07 and 11:17. Every cutoff from 11 through 70 whole minutes produces identical session memberships. The session assignments do not depend on how often the filters alternated or on model performance.

On February 24 the sequence contains 20 mCherry photos followed by 40 GFP photos. The five-minute pause after the 32nd GFP photo gives no reliable boundary for two 20-photo dishes. Keeping all 40 GFP photos in the same holdout also works if the true boundary fell after photo 20. On February 25 the first session contains 20 GFP, 40 mCherry and 41 GFP photos in that order. All three runs share a session ID.

| Session ID | Date | Capture times | Camera range | GFP | mCherry |
| --- | --- | --- | --- | ---: | ---: |
| BR6563-20250224-1592 | 2025-02-24 | 09:33–10:13 | 1592–1653 | 40 | 20 |
| BR5486-20250225-1654 | 2025-02-25 | 09:15–10:07 | 1654–1756 | 61 | 40 |
| BR5486-20250225-1758 | 2025-02-25 | 11:17–11:48 | 1758–1818 | 20 | 40 |
| BR6563-20250226-1820 | 2025-02-26 | 10:47–11:36 | 1820–1899 | 40 | 40 |
| BR6563-20250227-1900 | 2025-02-27 | 09:25–09:50 | 1900–1959 | 20 | 40 |
| BR5486-20250502-1967 | 2025-05-02 | 08:42–09:06 | 1967–2006 | 0 | 40 |
| BR6563-20250502-2007 | 2025-05-02 | 09:10–09:13 | 2007–2016 | 0 | 10 |
| BR6563-20250505-2017 | 2025-05-05 | 08:52–09:10 | 2017–2045 | 0 | 29 |

There are eight shared acquisition sessions. Five include GFP (181 originals) and eight include mCherry (259 originals). Each channel model holds out every photo from one session at a time. This is leave-one-session-out validation. Without physical IDs, a dish reused across sessions could still cross a fold boundary.

Run `python dataset/build_folds.py` to reproduce the manifest. Supply verified physical dish IDs in the `group_id` column to run leave-one-dish-out validation using the same command. [Per-image fold assignments](folds.csv)

## The additional Drive folders

All 201 files in the four folders below have exact SHA-256 matches among the originals in the public image release. The file IDs are different. The alias manifest maps each copy to its released path so the historical layout can be reconstructed. Each original enters cross-validation once. [File mapping](historical-folders.csv) · [Released images](https://github.com/antmui1/sirs-tau-cnn/releases/tag/data-v1)

| Folder | Copies |
| --- | ---: |
| [0 Test](https://drive.google.com/drive/folders/11vp1-4wOAGdMqW-N1XAIAjYuPRFSrbUc) | 40 |
| [0 Train](https://drive.google.com/drive/folders/1HAvceV5CR4bkjyjitqnNGAcw0SVnyAM8) | 121 |
| [1 Test](https://drive.google.com/drive/folders/1_GYGSXnz-KhlkYf3x0s4tNs3EK0s9oyT) | 8 |
| [1 Train](https://drive.google.com/drive/folders/1Pxk90bAOafjhOKDxoN8lVLfXBWK2Y5Bn) | 32 |
