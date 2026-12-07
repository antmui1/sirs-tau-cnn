"""Rebuild the published acquisition groups using capture times in the original filenames."""

import csv
from datetime import datetime, timedelta
from itertools import groupby
from pathlib import Path

BASE = Path(__file__).resolve().parent
MIN_PAUSE = timedelta(minutes=5)
LABELS = {"BR5486": 0, "BR6563": 1}


def capture(row):
    path = Path(row["path"])
    channel, strain, _ = path.parts[:-1]
    _, number, date, time = path.stem.split("_")
    # The camera encodes local wall time only.
    stamp = datetime.strptime(date + time, "%m%d%Y%H%M")  # noqa: DTZ007
    return channel, strain, stamp, int(number)


def build(rows):
    originals = [
        row for row in rows if Path(row["path"]).parent.name in {"original", "new"}
    ]
    records = []
    for _, cohort in groupby(
        sorted(originals, key=capture), key=lambda r: capture(r)[:2]
    ):
        previous = None
        for row in cohort:
            channel, strain, stamp, camera = capture(row)
            if (
                previous is None
                or stamp.date() != previous.date()
                or stamp - previous >= MIN_PAUSE
            ):
                group = f"{channel}-{strain}-{stamp:%Y%m%d}-{camera}"
            records.append(
                {
                    "channel": channel,
                    "label": LABELS[strain],
                    "group_id": group,
                    "path": row["path"],
                    "sha256": row["sha256"],
                }
            )
            previous = stamp
    return records


if __name__ == "__main__":
    with (BASE / "manifest.csv").open(encoding="utf-8", newline="") as source:
        records = build(csv.DictReader(source))
    with (BASE / "folds.csv").open("w", encoding="utf-8", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=records[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
