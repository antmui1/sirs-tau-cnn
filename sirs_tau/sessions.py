"""Rebuild acquisition sessions using the camera clock across both fluorescence channels."""

import csv
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

MIN_PAUSE = timedelta(minutes=30)
LABELS = {"BR5486": 0, "BR6563": 1}


def capture(row):
    path = Path(row["path"])
    _, number, date, time = path.stem.split("_")
    # The camera records local wall time to the minute.
    stamp = datetime.strptime(date + time, "%m%d%Y%H%M")  # noqa: DTZ007
    return stamp, int(number)


def build(rows):
    originals = [
        row for row in rows if Path(row["path"]).parent.name in {"original", "new"}
    ]
    records = []
    previous_time, previous_strain = None, None
    for row in sorted(originals, key=capture):
        channel, strain, _, _ = Path(row["path"]).parts
        stamp, camera = capture(row)
        if (
            previous_time is None
            or strain != previous_strain
            or stamp.date() != previous_time.date()
            or stamp - previous_time >= MIN_PAUSE
        ):
            group = f"{strain}-{stamp:%Y%m%d}-{camera}"
        records.append(
            {
                "channel": channel,
                "label": LABELS[strain],
                "group_id": group,
                "path": row["path"],
                "sha256": row["sha256"],
            }
        )
        previous_time, previous_strain = stamp, strain
    return records


def write_folds(manifest, output):
    """Build the complete session table before publishing it to the requested path."""
    if manifest.resolve() == output.resolve():
        raise ValueError("Choose a fold output path distinct from the image manifest.")
    with manifest.open(encoding="utf-8", newline="") as source:
        records = build(csv.DictReader(source))
    if not records:
        raise ValueError("No original images in the supplied manifest.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as directory:
        staged = Path(directory) / "folds.csv"
        with staged.open("w", encoding="utf-8", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=records[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
        staged.replace(output)
