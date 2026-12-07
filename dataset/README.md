# Fluorescence image dataset

The release contains 500 images from eight source folders. The archive contains 440 originals, 60 grayscale derivatives, and a per-image manifest. The manifest lists the source folder, Drive file ID, relative path, dimensions, byte count, and SHA-256 checksum. [Image manifest](manifest.csv) · [GitHub release](https://github.com/antmui1/sirs-tau-cnn/releases/tag/data-v1)

## Download and extract the images

1. Download the ZIP file into the repository root. [Download the image archive](https://github.com/antmui1/sirs-tau-cnn/releases/download/data-v1/sirs-tau-images-v1.zip)
2. Check the archive size. The release file contains 631,389,853 bytes.
3. Check the SHA-256 checksum. In PowerShell, run `Get-FileHash -Algorithm SHA256 sirs-tau-images-v1.zip`. Compare the result with the value below. Letter case does not affect the comparison.

   ```text
   09e41efb0162dca41ff53c0c65981a499f9506b719138114e7ba65878dfb019e
   ```

4. Extract the archive from the repository root.

   ```sh
   python -m zipfile -e sirs-tau-images-v1.zip .
   ```

5. Check that `data/gfp/` and `data/mcherry/` contain the strain directories.

The archive also contains `dataset/manifest.csv`. The repository supplies `dataset/folds.csv` for cross-validation. When the command reads the fold manifest, it checks each selected image against its checksum. [Fold manifest](folds.csv)

## Image directories

| Local directory | Images | Drive source |
| --- | ---: | --- |
| `data/gfp/BR5486/original/` | 81 | [Original folder](https://drive.google.com/drive/folders/1PI7X8rqtg9_2uvMzoxejcm2QFQdw0n_n) |
| `data/gfp/BR6563/grayscale/` | 40 | [Original folder](https://drive.google.com/drive/folders/1OGDXZ7hjJwKFSL8wfUtZ1Itxpvgyo-3s) |
| `data/gfp/BR6563/original/` | 100 | [Original folder](https://drive.google.com/drive/folders/156ByFOLXjG91Tl4QLTlfZHSrj1efHu00) |
| `data/mcherry/BR5486/new/` | 40 | [Original folder](https://drive.google.com/drive/folders/1LJ2Z3N0bq6FwJX6ywqB9TpTAEVdQ7ycO) |
| `data/mcherry/BR5486/original/` | 80 | [Original folder](https://drive.google.com/drive/folders/1V-sVblwv9JgmmVj1mA0-P29cXlx5z8Xp) |
| `data/mcherry/BR6563/grayscale/` | 20 | [Original folder](https://drive.google.com/drive/folders/122_xgj3O1Bw0uVjWJ-TIdGPWnREG_OL0) |
| `data/mcherry/BR6563/new/` | 39 | [Original folder](https://drive.google.com/drive/folders/1-kZSLdzRQSxkvq4KLx43OKShUfRNl2BZ) |
| `data/mcherry/BR6563/original/` | 100 | [Original folder](https://drive.google.com/drive/folders/1xoRKBwRVvLXSBVTKUHGfyf9GiRLFlCMT) |

## Acquisition counts

The original study used four BR5486 dishes and five BR6563 dishes. Each dish contributed 20 photos per channel by design. The expected totals were 80 BR5486 photos and 100 BR6563 photos per channel. The inventory gives the following counts.

| Channel and acquisition | BR5486, class 0 | BR6563, class 1 | Originals |
| --- | ---: | ---: | ---: |
| GFP, February | 81 | 100 | 181 |
| mCherry, February | 80 | 100 | 180 |
| mCherry, May | 40 | 39 | 79 |

The February GFP folder contains one extra BR5486 original. All 81 BR5486 images have distinct checksums. The GFP analysis uses all 81. The mCherry analysis combines 180 February originals and 79 May originals.

Training reads the originals and converts them to grayscale in memory. The archive keeps the 60 grayscale derivatives in separate directories. Release preparation decoded and checked every image. [Session assignments](groups.md)

The four historical training and test folders contain 201 byte-identical copies of released originals. The mapping file identifies each Drive copy and its original path. [Historical folder mapping](historical-folders.csv)

Study design from Anthony Mui, *The Effect of Tau Aggregation on Microtubule Regulation in Muscle Tissue*, Results, p. 1.
