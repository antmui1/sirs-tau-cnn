"""Compatibility entry point for regenerating this checkout's released fold manifest."""

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(BASE.parent))

from sirs_tau.sessions import LABELS, MIN_PAUSE, build, capture, write_folds

__all__ = ["BASE", "LABELS", "MIN_PAUSE", "build", "capture", "write_folds"]


if __name__ == "__main__":
    write_folds(BASE / "manifest.csv", BASE / "folds.csv")
