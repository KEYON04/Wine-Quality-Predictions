from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import requests


UCI_BASE = "https://archive.ics.uci.edu/ml/machine-learning-databases/wine-quality/"
UCI_RED = UCI_BASE + "winequality-red.csv"
UCI_WHITE = UCI_BASE + "winequality-white.csv"


@dataclass(frozen=True)
class DatasetPaths:
    data_dir: Path

    @property
    def red_csv(self) -> Path:
        return self.data_dir / "winequality-red.csv"

    @property
    def white_csv(self) -> Path:
        return self.data_dir / "winequality-white.csv"


def _download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    dest.write_bytes(r.content)


def ensure_datasets(data_dir: str | Path) -> DatasetPaths:
    data_dir = Path(data_dir)
    paths = DatasetPaths(data_dir=data_dir)

    if not paths.red_csv.exists():
        _download(UCI_RED, paths.red_csv)
    if not paths.white_csv.exists():
        _download(UCI_WHITE, paths.white_csv)

    return paths


def load_dataset(data_dir: str | Path, wine_type: str = "both") -> pd.DataFrame:
    """
    Returns a dataframe with features + 'quality' target + 'type' column.
    wine_type: 'red' | 'white' | 'both'
    """
    paths = ensure_datasets(data_dir)

    def _read(path: Path, t: str) -> pd.DataFrame:
        df = pd.read_csv(path, sep=";")
        df["type"] = t
        return df

    wine_type = wine_type.lower().strip()
    if wine_type == "red":
        return _read(paths.red_csv, "red")
    if wine_type == "white":
        return _read(paths.white_csv, "white")
    if wine_type == "both":
        return pd.concat([_read(paths.red_csv, "red"), _read(paths.white_csv, "white")], ignore_index=True)
    raise ValueError("wine_type must be one of: red, white, both")

