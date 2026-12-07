# Acquisition sessions and folds

A session is a group of camera frames from one strain. One session can span channel changes and include several dishes. For each channel, cross-validation reserves one entire session per fold. The filenames contain camera numbers and local capture times to the minute. They omit physical dish IDs.

## Construct the session IDs

1. Select photos from the `original` and `new` directories.
2. Combine photos from both fluorescence channels on one timeline.
3. Sort the photos by capture time. Use the camera number to resolve equal times.
4. Start a new session when the strain changes, the date changes, or the pause reaches 30 minutes.
5. Assign each photo its session ID. The ID contains the strain, the date, and the first camera number in the session.

To regenerate the released assignments, run `sirs-tau build-folds` from the repository root. This command reads `dataset/manifest.csv` and writes `dataset/folds.csv`. [Grouping code](../sirs_tau/sessions.py) · [Per-image assignments](folds.csv)

## Capture times

There were 433 adjacent pairs of photos with the same strain and date. Of those pairs, 432 had a gap of ten minutes or less. The remaining gap was 70 minutes, from 10:07 to 11:17 on February 25. Any whole-minute cutoff from 11 through 70 gives the same sessions.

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

On February 24, 20 mCherry photos preceded 40 GFP photos. A five-minute gap separates GFP photos 32 and 33. The 40 GFP photos could come from two dishes of 20. The time records cannot identify the boundary. The fold therefore reserves all 40 GFP photos together.

On February 25, the first session contains three consecutive sets. It starts with 20 GFP photos, continues with 40 mCherry photos, and ends with 41 GFP photos. All three sets have the same session ID.

The February design included nine dishes. The combined February and May inventory contains eight sessions. Five sessions contain GFP images (181 originals). Eight contain mCherry images (259 originals). If a dish appeared in more than one session, photos from that dish could appear in both training and evaluation.

## Use verified dish IDs

The default manifest uses acquisition sessions. To evaluate one physical dish per fold, use a separate CSV with verified dish IDs.

| Column | Value |
| --- | --- |
| `channel` | `gfp` or `mcherry` |
| `label` | `0` for BR5486 or `1` for BR6563 |
| `group_id` | One shared ID for all photos of a physical dish, including photos from different dates |
| `path` | Path to the original image relative to the directory specified by `--data` |
| `sha256` | Lowercase SHA-256 checksum of the original image bytes |

1. Copy `dataset/folds.csv` to `dataset/dishes.csv`.
2. Replace the session IDs in the copy with verified dish IDs.
3. Check that each dish has one strain label.
4. Check that each class has at least two dishes in the selected channel.
5. Run cross-validation with the new manifest.

   ```sh
   sirs-tau cross-validate --channel gfp --data data --manifest dataset/dishes.csv --out runs/gfp-dishes
   ```

The loader checks the selected channel for duplicate paths, duplicate image bytes, and checksum mismatches. Each class needs at least two groups so that every training fold contains both classes.

## Historical Drive folders

Each of the 201 files below has a different Drive file ID from its released original. The checksums match exactly. The mapping records each copy’s original path. Cross-validation uses each original once. [File mapping](historical-folders.csv) · [Released images](https://github.com/antmui1/sirs-tau-cnn/releases/tag/data-v1)

| Folder | Copies |
| --- | ---: |
| [0 Test](https://drive.google.com/drive/folders/11vp1-4wOAGdMqW-N1XAIAjYuPRFSrbUc) | 40 |
| [0 Train](https://drive.google.com/drive/folders/1HAvceV5CR4bkjyjitqnNGAcw0SVnyAM8) | 121 |
| [1 Test](https://drive.google.com/drive/folders/1_GYGSXnz-KhlkYf3x0s4tNs3EK0s9oyT) | 8 |
| [1 Train](https://drive.google.com/drive/folders/1Pxk90bAOafjhOKDxoN8lVLfXBWK2Y5Bn) | 32 |
