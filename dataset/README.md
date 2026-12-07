# Fluorescence image dataset

The dataset release contains 500 images from eight source folders. Download the ZIP and extract it in the repository root. It creates the `data/` paths used by the CLI and includes the per-image manifest. [Download the image archive](https://github.com/antmui1/sirs-tau-cnn/releases/download/data-v1/sirs-tau-images-v1.zip) · [Release details](https://github.com/antmui1/sirs-tau-cnn/releases/tag/data-v1)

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

The original study imaged four BR5486 dishes and five BR6563 dishes, with 20 photos per dish in each channel. That design gives 80 BR5486 and 100 BR6563 photos per channel. The image inventory and the evaluation cohort are as follows.

| Channel and acquisition | BR5486, class 0 | BR6563, class 1 | Originals |
| --- | ---: | ---: | ---: |
| GFP, February | 81 | 100 | 181 |
| mCherry, February | 80 | 100 | 180 |
| mCherry, May | 40 | 39 | 79 |

The February GFP folder has one more BR5486 original than the design count. All 81 files have distinct checksums and enter the GFP analysis. The mCherry analysis pools 180 February originals with 79 May originals. The 60 grayscale derivatives are archived separately. Training converts each original to grayscale in memory. [Per-file inventory](manifest.csv) · [Session assignments](groups.md)

Study design from Anthony Mui, *The Effect of Tau Aggregation on Microtubule Regulation in Muscle Tissue*, Results, p. 1.

Archive size: 631,389,853 bytes. SHA-256: `09e41efb0162dca41ff53c0c65981a499f9506b719138114e7ba65878dfb019e`. Every image file was decoded and verified before archiving. The manifest records its folder of origin, source ID, relative path, dimensions, byte count and SHA-256 digest. [Image manifest](manifest.csv)

The four historical train/test folders contain 201 byte-identical copies of released originals. Their file IDs and canonical paths are recorded alongside the time-based group assignments. [Folder mapping and inferred sample groups](groups.md)
