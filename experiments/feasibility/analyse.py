"""Summarise the quick look: reliability of mean duration, and what a clinical montage costs.

Reads measures.csv and agreement.csv written by run.py and writes summary.csv, one row for
each frequency band, fitting method and microstate class, and points.csv, one row for each
person and class in the condition closest to the published study.

Run:  python experiments/feasibility/analyse.py --out <folder>
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
import pandas as pd

PUBLISHED_D = 0.62  # Lozzi and colleagues 2026, duration of class G
Z = 1.959964 + 0.841621  # two-sided 5% test at 80% power
REPORT_BAND, REPORT_FIT = "2-20", "peaks"  # the condition closest to the published durations


def per_group(d: float) -> int:
    """People needed in each group to detect a standardised difference of d."""
    return math.ceil(2 * Z**2 / d**2)


def column(m: pd.DataFrame, **where) -> pd.Series:
    for key, value in where.items():
        m = m[m[key] == value]
    return m.set_index("subject")["duration_ms"]


def r(a: pd.Series, b: pd.Series) -> float:
    both = pd.concat([a, b], axis=1).dropna()
    return float(np.corrcoef(both.iloc[:, 0], both.iloc[:, 1])[0, 1])


def points(m: pd.DataFrame) -> pd.DataFrame:
    """One row for each person and class, for the charts on the results page."""
    g = m[(m.band == REPORT_BAND) & (m.fit == REPORT_FIT) & (m.sfreq == 250)]
    wide = g.pivot_table(
        index=["subject", "cls"], columns=["montage", "part"], values="duration_ms"
    )
    return (
        pd.DataFrame(
            {
                "full_61_ms": wide[("61", "full")],
                "full_19_ms": wide[("19", "full")],
                "half1_61_ms": wide[("61", "half1")],
                "half2_61_ms": wide[("61", "half2")],
            }
        )
        .round(2)
        .reset_index()
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    m = pd.read_csv(args.out / "measures.csv", dtype={"subject": str, "montage": str})
    agree = pd.read_csv(args.out / "agreement.csv", dtype={"subject": str})

    rows = []
    for (band, fit, cls), g in m.groupby(["band", "fit", "cls"]):
        full61 = column(g, sfreq=250, montage="61", part="full")
        full19 = column(g, sfreq=250, montage="19", part="full")
        slow61 = column(g, sfreq=125, montage="61", part="full")
        slow19 = column(g, sfreq=125, montage="19", part="full")
        half = {
            mont: r(
                column(g, sfreq=250, montage=mont, part="half1"),
                column(g, sfreq=250, montage=mont, part="half2"),
            )
            for mont in ("61", "19")
        }
        sd = float(full61.std())
        whole = 2 * half["61"] / (1 + half["61"])  # Spearman-Brown, both halves together
        r_montage = r(full61, full19)
        r_rate = r(full61, slow61)
        r_both = r(full61, slow19)
        a = agree[(agree.band == band) & (agree.fit == fit) & (agree.cls == cls)]
        rows.append(
            {
                "band": band,
                "fit": fit,
                "cls": cls,
                "n": int(full61.notna().sum()),
                "mean_ms": float(full61.mean()),
                "sd_between_ms": sd,
                "r_halves_61": half["61"],
                "r_halves_19": half["19"],
                "error_ms_4min": sd * math.sqrt(max(0.0, 1 - half["61"])),
                "error_ms_8min": sd * math.sqrt(max(0.0, 1 - whole)),
                "r_61_vs_19": r_montage,
                "bias_19_ms": float((full19 - full61).mean()),
                "r_250_vs_125": r_rate,
                "r_61at250_vs_19at125": r_both,
                "labels_kept_on_19": float(a["same_given_61"].mean()),
                "n_per_group_published": per_group(PUBLISHED_D),
                "n_per_group_on_19": per_group(PUBLISHED_D * r_montage),
                "n_per_group_on_19_at_125": per_group(PUBLISHED_D * r_both),
            }
        )
    summary = pd.DataFrame(rows)
    summary.to_csv(args.out / "summary.csv", index=False)
    points(m).to_csv(args.out / "points.csv", index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 30)
    print(summary.round(2).to_string(index=False))
    print("\nBy band and fit, median and worst class:")
    cols = ["r_halves_61", "r_halves_19", "r_61_vs_19", "r_250_vs_125", "r_61at250_vs_19at125"]
    print(summary.groupby(["band", "fit"])[cols].agg(["median", "min"]).round(2).to_string())
    overall = agree.groupby(["band", "fit"])["overall"].mean().round(3)
    print("\nShare of time points with the same label on 61 and 19 electrodes:")
    print(overall.to_string())


if __name__ == "__main__":
    main()
