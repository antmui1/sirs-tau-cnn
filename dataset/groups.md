# Reconstructing the sample groups

The filenames record the camera sequence and the capture time to the minute. The collection record describes roughly 20 photos per dish. A physical dish ID is unavailable. Each fold therefore holds out one inferred acquisition group within a strain and fluorescence channel. If a dish was re-imaged after a long pause, it could appear in more than one group. Short pauses can also merge two dishes into one group.

Within each strain and channel, sort the original photos by capture time and camera number. Start a new group on a new date or when adjacent photos are at least five minutes apart. In consecutive same-channel and same-strain acquisitions on the same day, 409 of 422 intervals were zero or one minute, seven were two minutes, three were three minutes, and the remaining three were five or eight minutes. Five minutes is the first interval above the observed two-to-three-minute pauses. Gaps measured within a channel can include time spent imaging the other channel. Each model trains on only one channel.

This rule keeps the continuous 41-image GFP sequence together. The 40-image GFP sequence on February 24 has a five-minute break between frames 1645 and 1646, producing groups of 32 and 8. The two class-1 Drive folders have exactly this same boundary. The May BR5486 sequence has a three-minute pause after 20 images and stays together under the five-minute rule. The 39 May BR6563 photos separate into 10, 10 and 19 across a three-day break and a five-minute pause.

| Channel | Strain | Date (2025) | Capture times | Camera range | Originals | Gap from preceding group in same channel and strain |
| --- | --- | --- | --- | --- | ---: | --- |
| gfp | BR5486 | Feb 25 | 09:15–09:25 | 1654–1675 | 20 | First |
| gfp | BR5486 | Feb 25 | 09:51–10:07 | 1716–1756 | 41 | 26 min |
| gfp | BR5486 | Feb 25 | 11:27–11:33 | 1779–1798 | 20 | 80 min |
| gfp | BR6563 | Feb 24 | 09:50–10:05 | 1613–1645 | 32 | First |
| gfp | BR6563 | Feb 24 | 10:10–10:13 | 1646–1653 | 8 | 5 min |
| gfp | BR6563 | Feb 26 | 11:00–11:07 | 1840–1859 | 20 | 2927 min |
| gfp | BR6563 | Feb 26 | 11:23–11:36 | 1880–1899 | 20 | 16 min |
| gfp | BR6563 | Feb 27 | 09:36–09:43 | 1920–1939 | 20 | 1320 min |
| mcherry | BR5486 | Feb 25 | 09:26–09:33 | 1676–1695 | 20 | First |
| mcherry | BR5486 | Feb 25 | 09:41–09:50 | 1696–1715 | 20 | 8 min |
| mcherry | BR5486 | Feb 25 | 11:17–11:26 | 1758–1778 | 20 | 87 min |
| mcherry | BR5486 | Feb 25 | 11:43–11:48 | 1799–1818 | 20 | 17 min |
| mcherry | BR5486 | May 02 | 08:42–09:06 | 1967–2006 | 40 | 94854 min |
| mcherry | BR6563 | Feb 24 | 09:33–09:41 | 1592–1611 | 20 | First |
| mcherry | BR6563 | Feb 26 | 10:47–10:58 | 1820–1839 | 20 | 2946 min |
| mcherry | BR6563 | Feb 26 | 11:07–11:14 | 1860–1879 | 20 | 9 min |
| mcherry | BR6563 | Feb 27 | 09:25–09:33 | 1900–1919 | 20 | 1331 min |
| mcherry | BR6563 | Feb 27 | 09:44–09:50 | 1940–1959 | 20 | 11 min |
| mcherry | BR6563 | May 02 | 09:10–09:13 | 2007–2016 | 10 | 92120 min |
| mcherry | BR6563 | May 05 | 08:52–08:56 | 2017–2026 | 10 | 4299 min |
| mcherry | BR6563 | May 05 | 09:01–09:10 | 2027–2045 | 19 | 5 min |

Run `python dataset/build_folds.py` to reproduce the fold manifest from the released inventory. To use verified plate IDs later, supply the same manifest format with its `group_id` column replaced by the verified IDs. All captures of a physical dish within a channel should have the same ID, including captures made on different dates. [Per-image fold assignments](folds.csv)

## The additional Drive folders

All 201 files in the four folders below have exact SHA-256 matches among the originals in the public image release. The file IDs are different. The alias manifest maps each copy to its released path so the historical layout can be reconstructed. Each original enters cross-validation once. [File mapping](historical-folders.csv) · [Released images](https://github.com/antmui1/sirs-tau-cnn/releases/tag/data-v1)

| Folder | Copies |
| --- | ---: |
| [0 Test](https://drive.google.com/drive/folders/11vp1-4wOAGdMqW-N1XAIAjYuPRFSrbUc) | 40 |
| [0 Train](https://drive.google.com/drive/folders/1HAvceV5CR4bkjyjitqnNGAcw0SVnyAM8) | 121 |
| [1 Test](https://drive.google.com/drive/folders/1_GYGSXnz-KhlkYf3x0s4tNs3EK0s9oyT) | 8 |
| [1 Train](https://drive.google.com/drive/folders/1Pxk90bAOafjhOKDxoN8lVLfXBWK2Y5Bn) | 32 |
