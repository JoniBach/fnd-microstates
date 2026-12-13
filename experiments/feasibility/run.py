"""Quick look: can microstate durations be measured on a routine clinical montage?

Uses open resting-state recordings from healthy adults (the LEMON dataset, preprocessed,
61 electrodes, 250 Hz, eyes closed). For each recording it finds seven microstate maps,
builds grand-mean maps across recordings, and fits them back under several conditions:

- montage: all 61 electrodes, or the 19 electrodes of the standard 10-20 clinical montage
- sampling rate: 250 Hz or 125 Hz
- frequency band: 1 to 40 Hz, or 2 to 20 Hz
- fitting: every time point, or peaks of global field power with labels spread between peaks
- part: the whole recording, or each half (alternate 30-second windows)

Writes one row per recording, condition and class to measures.csv, and the agreement of
labels between montages to agreement.csv.

Run:  python experiments/feasibility/run.py --out <folder> --n 40
"""

from __future__ import annotations

import argparse
import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

K = 7
WINDOW_S = 30.0
CLINICAL_19 = [
    "Fp1", "Fp2", "F7", "F3", "Fz", "F4", "F8", "T7", "C3", "Cz",
    "C4", "T8", "P7", "P3", "Pz", "P4", "P8", "O1", "O2",
]  # fmt: skip


def subject_ids(n: int) -> list[str]:
    from pycrostates.datasets import lemon

    folder = Path(lemon.__file__).parent / "data"
    registry = next(folder.glob("*registry*"))
    names = [line.split()[0] for line in registry.read_text().splitlines() if line.strip()]
    ids = sorted({name[4:10] for name in names if name.endswith("_EC.set")})
    step = max(1, len(ids) // n)
    return ids[::step][:n]


def load(subject: str):
    """Return the standardised recording: 61 electrodes, average reference, 1 to 40 Hz."""
    import mne
    from pycrostates.datasets import lemon

    path = lemon.data_path(subject_id=subject, condition="EC")
    raw = mne.io.read_raw_eeglab(path, preload=True, verbose="error")
    raw = lemon.standardize(raw)
    raw.pick("eeg")
    raw.filter(1.0, 40.0, verbose="error")
    raw.set_eeg_reference("average", verbose="error")
    return raw


def breaks(raw) -> np.ndarray:
    """Sample indices where the recording is not continuous."""
    marks = [
        int(a["onset"] * raw.info["sfreq"] + 0.5)
        for a in raw.annotations
        if a["description"] in ("boundary", "32766")
    ]
    return np.unique([0, *marks, raw.n_times])


def windows(cuts: np.ndarray, sfreq: float) -> list[tuple[int, int]]:
    """Continuous stretches, cut again into windows of WINDOW_S seconds."""
    size = int(WINDOW_S * sfreq)
    out = []
    for i in range(len(cuts) - 1):
        start, stop = int(cuts[i]), int(cuts[i + 1])
        for a in range(start, stop, size):
            b = min(a + size, stop)
            if b - a >= sfreq:  # at least one second
                out.append((a, b))
    return out


def unit_maps(maps: np.ndarray) -> np.ndarray:
    maps = maps - maps.mean(axis=1, keepdims=True)
    return maps / np.linalg.norm(maps, axis=1, keepdims=True)


def fit_labels(x: np.ndarray, maps: np.ndarray, peaks_only: bool) -> np.ndarray:
    """Label each time point with the best-correlated map, ignoring polarity."""
    x = x - x.mean(axis=0, keepdims=True)
    gfp = x.std(axis=0)
    corr = np.abs(unit_maps(maps) @ x) / (np.linalg.norm(x, axis=0) + 1e-12)
    labels = corr.argmax(axis=0)
    if not peaks_only:
        return labels
    peaks = np.flatnonzero((gfp[1:-1] > gfp[:-2]) & (gfp[1:-1] >= gfp[2:])) + 1
    if len(peaks) < 2:
        return labels
    nearest = np.searchsorted((peaks[:-1] + peaks[1:]) / 2.0, np.arange(x.shape[1]))
    return labels[peaks][nearest]


def measures(labels: np.ndarray, wins: list[tuple[int, int]], sfreq: float) -> pd.DataFrame:
    """Mean duration, occurrence and coverage for each class, from complete segments."""
    total = np.zeros(K)
    count = np.zeros(K)
    samples = 0
    for a, b in wins:
        seg = labels[a:b]
        change = np.flatnonzero(np.diff(seg)) + 1
        edges = np.concatenate([[0], change, [len(seg)]])
        runs = np.diff(edges)[1:-1]  # drop the cut-off first and last segments
        classes = seg[edges[:-1]][1:-1]
        np.add.at(total, classes, runs)
        np.add.at(count, classes, 1)
        samples += runs.sum()
    with np.errstate(invalid="ignore", divide="ignore"):
        return pd.DataFrame(
            {
                "cls": np.arange(K),
                "duration_ms": 1000.0 * total / count / sfreq,
                "occurrence_hz": count / (samples / sfreq),
                "coverage": total / samples,
            }
        )


def individual_maps(subject: str, out: Path) -> str:
    warnings.filterwarnings("ignore")
    target = out / "maps" / f"{subject}.npy"
    if target.exists():
        return subject
    from pycrostates.cluster import ModKMeans
    from pycrostates.preprocessing import extract_gfp_peaks

    raw = load(subject)
    peaks = extract_gfp_peaks(raw, min_peak_distance=2, verbose="error")
    model = ModKMeans(n_clusters=K, n_init=20, random_state=0)
    model.fit(peaks, verbose="error")
    np.save(target, model.cluster_centers_)
    return subject


def grand_maps(subjects: list[str], out: Path) -> np.ndarray:
    """Cluster every recording's maps into seven grand-mean maps."""
    import mne
    from pycrostates.cluster import ModKMeans
    from pycrostates.io import ChData

    stacked = np.concatenate([np.load(out / "maps" / f"{s}.npy") for s in subjects])
    info = load(subjects[0]).info
    info = mne.create_info(info["ch_names"], info["sfreq"], "eeg").set_montage(info.get_montage())
    model = ModKMeans(n_clusters=K, n_init=200, random_state=0)
    model.fit(ChData(stacked.T, info), verbose="error")
    return model.cluster_centers_


def fit_subject(subject: str, out: Path) -> str:
    warnings.filterwarnings("ignore")
    target = out / "fits" / f"{subject}.csv"
    if target.exists():
        return subject
    maps = np.load(out / "grand_maps.npy")
    raw = load(subject)
    idx19 = [raw.ch_names.index(ch) for ch in CLINICAL_19]
    rows, agree, kept = [], [], {}
    for band in ("1-40", "2-20"):
        banded = raw if band == "1-40" else raw.copy().filter(2.0, 20.0, verbose="error")
        for sfreq in (250, 125):
            rec = banded if sfreq == 250 else banded.copy().resample(sfreq, verbose="error")
            x = rec.get_data() * 1e6
            wins = windows(breaks(rec), sfreq)
            for montage, pick in (("61", slice(None)), ("19", idx19)):
                for fit in ("all", "peaks"):
                    labels = fit_labels(x[pick], maps[:, pick], fit == "peaks")
                    kept[(band, sfreq, montage, fit)] = labels
                    parts = {"full": wins}
                    if sfreq == 250:
                        parts["half1"], parts["half2"] = wins[0::2], wins[1::2]
                    for part, part_wins in parts.items():
                        m = measures(labels, part_wins, sfreq)
                        m.insert(0, "part", part)
                        m.insert(0, "fit", fit)
                        m.insert(0, "montage", montage)
                        m.insert(0, "sfreq", sfreq)
                        m.insert(0, "band", band)
                        m.insert(0, "subject", subject)
                        rows.append(m)
    for band in ("1-40", "2-20"):
        for fit in ("all", "peaks"):
            a, b = kept[(band, 250, "61", fit)], kept[(band, 250, "19", fit)]
            for cls in range(K):
                agree.append(
                    {
                        "subject": subject,
                        "band": band,
                        "fit": fit,
                        "cls": cls,
                        "same_given_61": float((b[a == cls] == cls).mean()),
                        "overall": float((a == b).mean()),
                    }
                )
    pd.DataFrame(agree).to_csv(out / "fits" / f"{subject}.agree.csv", index=False)
    pd.concat(rows).to_csv(target, index=False)
    return subject


def main() -> None:
    from joblib import Parallel, delayed

    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--n", type=int, default=40)
    parser.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    os.makedirs(args.out / "maps", exist_ok=True)
    os.makedirs(args.out / "fits", exist_ok=True)

    subjects = subject_ids(args.n)
    print(f"{len(subjects)} recordings", flush=True)
    done = Parallel(n_jobs=args.jobs, verbose=5)(
        delayed(individual_maps)(s, args.out) for s in subjects
    )
    maps = grand_maps(done, args.out)
    np.save(args.out / "grand_maps.npy", maps)
    pd.DataFrame(maps, columns=load(done[0]).ch_names).to_csv(
        args.out / "grand_maps.csv", index=False
    )
    print("grand maps done", flush=True)
    Parallel(n_jobs=args.jobs, verbose=5)(delayed(fit_subject)(s, args.out) for s in done)
    fits = sorted((args.out / "fits").glob("*.csv"))
    pd.concat(pd.read_csv(f) for f in fits if ".agree" not in f.name).to_csv(
        args.out / "measures.csv", index=False
    )
    pd.concat(pd.read_csv(f) for f in fits if ".agree" in f.name).to_csv(
        args.out / "agreement.csv", index=False
    )
    print("finished", flush=True)


if __name__ == "__main__":
    main()
