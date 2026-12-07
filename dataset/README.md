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

BR5486 maps to class 0 and BR6563 to class 1 in these runs. The original GFP acquisition contains 181 images. The original mCherry acquisition contains 180, and the later mCherry acquisition contains 79. The 60 grayscale derivatives are archived separately. Each derivative folder contains BR6563 images only. The training runs use original images and perform the grayscale conversion in memory.

Archive size: 631,389,853 bytes. SHA-256: `09e41efb0162dca41ff53c0c65981a499f9506b719138114e7ba65878dfb019e`. Every image file was decoded and verified before archiving. The manifest records its folder of origin, source ID, relative path, dimensions, byte count and SHA-256 digest. [Image manifest](manifest.csv)

The four historical train/test folders contain 201 byte-identical copies of released originals. Their file IDs and canonical paths are recorded alongside the time-based group assignments. [Folder mapping and inferred sample groups](groups.md)
