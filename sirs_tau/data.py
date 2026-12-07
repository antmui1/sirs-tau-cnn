"""Original-image splits, grayscale preprocessing and training-only augmentation."""

import random
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from PIL import Image
from torch.utils.data import Dataset


@dataclass(frozen=True)
class Sample:
    path: Path
    label: int | None
    folder_index: int

    @property
    def key(self):
        return self.label, self.folder_index, self.path.name


def discover(roots, label):
    samples = []
    for i, root in enumerate(roots):
        if not root.is_dir():
            raise ValueError(f"Image directory does not exist: {root}")
        paths = sorted(
            p.resolve()
            for p in root.iterdir()
            if p.is_file()
            and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}
        )
        if not paths:
            raise ValueError(f"No supported images in {root}")
        samples.extend(Sample(path, label, i) for path in paths)
    return samples


def labeled_samples(class0, class1):
    samples = discover(class0, 0) + discover(class1, 1)
    if len({s.path for s in samples}) != len(samples):
        raise ValueError(
            "An image was supplied more than once. Check the class directories."
        )
    return samples


def split_samples(samples, seed):
    rng = random.Random(seed)
    training, validation = [], []
    for label in (0, 1):
        cohort = [sample for sample in samples if sample.label == label]
        if len(cohort) < 2:
            raise ValueError(
                f"Class {label} requires at least two original images to split."
            )
        rng.shuffle(cohort)
        cut = int(0.75 * len(cohort))
        training.extend(cohort[:cut])
        validation.extend(cohort[cut:])
    return training, validation


def prepare_view(path, view):
    with Image.open(path) as source:
        image = source.convert("L")
    if 1 <= view <= 3:
        image = image.rotate(view * 90)
    elif view >= 4:
        flip = (
            Image.Transpose.FLIP_LEFT_RIGHT
            if view in (4, 6)
            else Image.Transpose.FLIP_TOP_BOTTOM
        )
        image = image.transpose(flip)
        if view >= 6:
            image = image.rotate(90)
    image = image.resize((256, 256), Image.Resampling.BILINEAR)
    return torch.from_numpy(np.array(image, dtype=np.uint8)).unsqueeze(0)


class FluorescenceImages(Dataset):
    def __init__(self, samples, augment=False):
        self.samples = samples
        self.views = 8 if augment else 1
        # Cache up to 128 MiB of resized training views for repeated epochs.
        self.read_view = (
            lru_cache(maxsize=2048)(prepare_view) if augment else prepare_view
        )

    def __len__(self):
        return len(self.samples) * self.views

    def __getitem__(self, index):
        row, view = divmod(index, self.views)
        sample = self.samples[row]
        tensor = self.read_view(sample.path, view).float() / 127.5 - 1
        return tensor, sample.label if sample.label is not None else -1
