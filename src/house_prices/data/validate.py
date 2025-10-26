from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

@dataclass(frozen=True)
class FrameSummary:
    path: Path
    rows: int
    cols: int
    columns: list[str]
    dtypes: dict[str, str]
    missing_by_col: dict[str, int]


def quick_summary(csv_path: Path) -> FrameSummary:
    p = Path(csv_path)
    if not p.exists():
        raise FileNotFoundError(f"No such file exists: {p}")
    
    df = pd.read_csv(p)

    return FrameSummary(
        path=p,
        rows=df.shape[0],
        cols=df.shape[1],
        columns=[str(c) for c in df.columns],
        dtypes={str(c): str(t) for c, t in df.dtypes.items()},
        missing_by_col={str(c): int(df[c].isna().sum()) for c in df.columns},
    )