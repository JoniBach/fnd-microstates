"""Build the public results page from the small results tables kept in the repository.

Reads experiments/feasibility/results/summary.csv and points.csv and writes one HTML file with
charts drawn as SVG. Uses the standard library only, so it runs anywhere Python does.

Only results from open data may be published. See docs/data-governance.md.

Run from the repository root:  python tools/build_report.py --out site
"""

from __future__ import annotations

import argparse
import csv
import html
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "experiments" / "feasibility" / "results"
REPO = "https://github.com/JoniBach/fnd-microstates"
BAND, FIT = "2-20", "peaks"  # the condition closest to the published durations
PUBLISHED_D = 0.62
PUBLISHED_MS = 2.0
Z = 1.959964 + 0.841621  # two-sided 5% test at 80% power
NOTICE = (
    "Research use only. These results come from open recordings of healthy adults. They are not "
    "a medical device and must not inform the diagnosis or care of any person."
)

W, H = 640, 400
LEFT, RIGHT, TOP, BOTTOM = 56, 20, 16, 48


def per_group(d: float) -> int:
    """People needed in each group to detect a standardised difference of d."""
    return math.ceil(2 * Z**2 / d**2)


def read(name: str) -> list[dict[str, str]]:
    with (RESULTS / name).open(newline="") as handle:
        return list(csv.DictReader(handle))


def correlation(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((xs[i] - mx) * (ys[i] - my) for i in range(n))
    sxx = sum((x - mx) ** 2 for x in xs)
    syy = sum((y - my) ** 2 for y in ys)
    return sxy / math.sqrt(sxx * syy)


class Scale:
    """Maps a data range onto a pixel range."""

    def __init__(self, lo: float, hi: float, start: float, end: float) -> None:
        self.lo, self.hi, self.start, self.end = lo, hi, start, end

    def __call__(self, value: float) -> float:
        return self.start + (value - self.lo) / (self.hi - self.lo) * (self.end - self.start)


def frame(x: Scale, y: Scale, xticks: list[float], yticks: list[float], xlabel: str, ylabel: str):
    """Gridlines, tick labels and axis titles shared by every chart."""
    parts = []
    for t in yticks:
        parts.append(
            f'<line class="grid" x1="{LEFT}" x2="{W - RIGHT}" y1="{y(t):.1f}" y2="{y(t):.1f}"/>'
        )
        parts.append(
            f'<text class="tick" x="{LEFT - 8}" y="{y(t) + 4:.1f}" text-anchor="end">{t:g}</text>'
        )
    for t in xticks:
        parts.append(
            f'<text class="tick" x="{x(t):.1f}" y="{H - BOTTOM + 18}" text-anchor="middle">{t:g}</text>'
        )
    parts.append(
        f'<line class="axis" x1="{LEFT}" x2="{W - RIGHT}" y1="{H - BOTTOM}" y2="{H - BOTTOM}"/>'
    )
    parts.append(
        f'<text class="label" x="{(LEFT + W - RIGHT) / 2}" y="{H - 8}" text-anchor="middle">'
        f"{html.escape(xlabel)}</text>"
    )
    parts.append(
        f'<text class="label" transform="translate(14 {(TOP + H - BOTTOM) / 2}) rotate(-90)" '
        f'text-anchor="middle">{html.escape(ylabel)}</text>'
    )
    return parts


def svg(parts: list[str], description: str) -> str:
    return (
        f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(description)}">'
        + "".join(parts)
        + "</svg>"
    )


def scatter(points, xkey, ykey, xlabel, ylabel, above, below, tip, description) -> str:
    """One dot for each person and class, with the line of perfect agreement."""
    lo, hi = 0, 160
    x = Scale(lo, hi, LEFT, W - RIGHT)
    y = Scale(lo, hi, H - BOTTOM, TOP)
    ticks = [0, 40, 80, 120, 160]
    parts = frame(x, y, ticks, ticks, xlabel, ylabel)
    parts.append(
        f'<line class="reference" x1="{x(lo):.1f}" y1="{y(lo):.1f}" x2="{x(hi):.1f}" y2="{y(hi):.1f}"/>'
    )
    parts.append(f'<text class="note" x="{x(6):.1f}" y="{y(150):.1f}">{html.escape(above)}</text>')
    parts.append(
        f'<text class="note" x="{x(156):.1f}" y="{y(8):.1f}" text-anchor="end">'
        f"{html.escape(below)}</text>"
    )
    for p in points:
        a, b = float(p[xkey]), float(p[ykey])
        text = tip.format(cls=int(p["cls"]) + 1, a=a, b=b, diff=b - a)
        parts.append(
            f'<circle class="dot" cx="{x(a):.1f}" cy="{y(b):.1f}" r="4" '
            f'data-tip="{html.escape(text)}" tabindex="-1"/>'
        )
    return svg(parts, description)


def error_bars(rows) -> str:
    """Measurement error for one person, by class, against the published group difference."""
    top = 4
    x = Scale(0, len(rows), LEFT, W - RIGHT)
    y = Scale(0, top, H - BOTTOM, TOP)
    parts = frame(x, y, [], [0, 1, 2, 3, 4], "Microstate class", "Error for one person (ms)")
    for i, row in enumerate(rows):
        value = float(row["error_ms_4min"])
        cx, width = x(i + 0.5), 24
        x0, y0, base = cx - width / 2, y(value), y(0)
        parts.append(
            f'<path class="bar" d="M{x0:.1f} {base:.1f} V{y0 + 4:.1f} q0 -4 4 -4 H{x0 + width - 4:.1f} '
            f'q4 0 4 4 V{base:.1f} Z" data-tip="Class {i + 1}: error {value:.1f} ms from four minutes, '
            f'{float(row["error_ms_8min"]):.1f} ms from eight" tabindex="-1"/>'
        )
        parts.append(
            f'<text class="tick" x="{cx:.1f}" y="{H - BOTTOM + 18}" text-anchor="middle">{i + 1}</text>'
        )
    parts.append(
        f'<line class="reference" x1="{LEFT}" x2="{W - RIGHT}" y1="{y(PUBLISHED_MS):.1f}" '
        f'y2="{y(PUBLISHED_MS):.1f}"/>'
    )
    parts.append(
        f'<text class="note" x="{W - RIGHT}" y="{y(PUBLISHED_MS) - 6:.1f}" text-anchor="end">'
        "Published group difference: 2 ms</text>"
    )
    return svg(parts, "Column chart of measurement error for one person in each of seven classes")


def study_size(lines: list[tuple[str, float]]) -> str:
    """People needed in each group against the true effect size, one line for each set-up."""
    ds = [round(0.25 + 0.025 * i, 3) for i in range(23)]  # 0.25 to 0.80
    x = Scale(0.25, 0.80, LEFT, W - RIGHT)
    y = Scale(0, 400, H - BOTTOM, TOP)
    parts = frame(
        x,
        y,
        [0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
        [0, 100, 200, 300, 400],
        "True effect size (d)",
        "People needed in each group",
    )
    px = x(PUBLISHED_D)
    parts.append(
        f'<line class="reference" x1="{px:.1f}" x2="{px:.1f}" y1="{TOP}" y2="{H - BOTTOM}"/>'
    )
    parts.append(
        f'<text class="note" x="{px + 6:.1f}" y="{TOP + 12}">Published effect: {PUBLISHED_D}</text>'
    )
    for i, (_, r) in enumerate(lines):
        path = " ".join(
            f"{'M' if j == 0 else 'L'}{x(d):.1f} {y(per_group(d * r)):.1f}"
            for j, d in enumerate(ds)
        )
        parts.append(f'<path class="line s{i + 1}" d="{path}"/>')
        parts.append(
            f'<circle class="end s{i + 1}" cx="{px:.1f}" cy="{y(per_group(PUBLISHED_D * r)):.1f}" r="4"/>'
        )
    step = x(ds[1]) - x(ds[0])
    for d in ds:
        text = f"Effect size {d:.2f}. " + ". ".join(
            f"{name}: {per_group(d * r)} in each group" for name, r in lines
        )
        parts.append(
            f'<rect class="hit" x="{x(d) - step / 2:.1f}" y="{TOP}" width="{step:.1f}" '
            f'height="{H - BOTTOM - TOP}" data-tip="{html.escape(text)}" data-x="{x(d):.1f}"/>'
        )
    parts.append(f'<line class="cross" x1="0" x2="0" y1="{TOP}" y2="{H - BOTTOM}"/>')
    return svg(parts, "Line chart of people needed in each group against true effect size")


def span(values: list[float], digits: int) -> str:
    return f"{min(values):.{digits}f} to {max(values):.{digits}f}"


def table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


CSS = """
:root{color-scheme:light;--plane:#f9f9f7;--surface:#fcfcfb;--ink:#0b0b0b;--ink2:#52514e;--muted:#898781;
--grid:#e1e0d9;--axis:#c3c2b7;--border:rgba(11,11,11,.10);--s1:#2a78d6;--s2:#eb6834;--s3:#1baf7a}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--plane:#0d0d0d;--surface:#1a1a19;--ink:#f0efec;
--ink2:#c3c2b7;--grid:#2c2c2a;--axis:#383835;--border:rgba(255,255,255,.10);--s1:#3987e5;--s2:#d95926;
--s3:#199e70}}
*{box-sizing:border-box}
body{margin:0;background:var(--plane);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",
sans-serif}
main{max-width:760px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:1.75rem;line-height:1.2;margin:0 0 8px}
h2{font-size:1.2rem;line-height:1.3;margin:0 0 4px}
h3{font-size:1.05rem;margin:32px 0 8px}
p{margin:0 0 12px}
a{color:inherit}
.lead{color:var(--ink2);font-size:1.05rem}
.glance{display:grid;grid-template-columns:max-content 1fr;gap:10px 20px;background:var(--surface);
border:1px solid var(--border);border-radius:8px;padding:16px 18px;margin:0 0 24px}
.glance dt{font-weight:600}
.glance dd{margin:0;color:var(--ink2)}
.glance dd strong{color:var(--ink)}
@media (max-width:560px){.glance{grid-template-columns:1fr;gap:2px 0}.glance dd{margin:0 0 10px}}
.crumb{color:var(--ink2);font-size:.9rem;margin:0 0 12px}
.notice{border:1px solid var(--border);border-left:4px solid var(--ink2);background:var(--surface);
padding:12px 16px;border-radius:6px;margin:16px 0 24px}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:0 0 24px}
.tile,.card{background:var(--surface);border:1px solid var(--border);border-radius:8px}
.tile{padding:14px 16px}
.tile .value{font-size:1.6rem;font-weight:600;line-height:1.2}
.tile .name{color:var(--ink2);font-size:.9rem}
.card{padding:18px 18px 12px;margin:0 0 20px}
.card p{color:var(--ink2);font-size:.95rem}
svg{display:block;width:100%;height:auto;margin:8px 0}
.grid{stroke:var(--grid);stroke-width:1}
.axis{stroke:var(--axis);stroke-width:1}
.reference{stroke:var(--muted);stroke-width:1}
.tick{fill:var(--muted);font-size:12px;font-variant-numeric:tabular-nums}
.label{fill:var(--ink2);font-size:12px}
.note{fill:var(--ink2);font-size:12px}
.dot{fill:var(--s1);stroke:var(--surface);stroke-width:2;outline:none}
.dot:hover,.bar:hover{filter:brightness(.8)}
.bar{fill:var(--s1);outline:none}
.line{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.end{stroke:var(--surface);stroke-width:2}
.line.s1{stroke:var(--s1)}.line.s2{stroke:var(--s2)}.line.s3{stroke:var(--s3)}
.end.s1{fill:var(--s1)}.end.s2{fill:var(--s2)}.end.s3{fill:var(--s3)}
.hit{fill:transparent}
.cross{stroke:var(--axis);stroke-width:1;visibility:hidden;pointer-events:none}
.legend{display:flex;flex-wrap:wrap;gap:6px 18px;font-size:.9rem;color:var(--ink2);margin:8px 0 0;padding:0;
list-style:none}
.legend i{display:inline-block;width:14px;height:3px;border-radius:2px;vertical-align:middle;margin-right:6px}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--plane);padding:6px 10px;
border-radius:6px;font-size:.85rem;max-width:280px;display:none;z-index:2}
details{margin:8px 0 0;font-size:.9rem}
summary{cursor:pointer;color:var(--ink2)}
.scroll{overflow-x:auto}
table{border-collapse:collapse;margin:8px 0;font-variant-numeric:tabular-nums}
th,td{padding:4px 10px;text-align:right;border-bottom:1px solid var(--grid);white-space:nowrap}
th{color:var(--ink2);font-weight:600}
li{margin:0 0 6px}
pre{background:var(--surface);border:1px solid var(--border);border-radius:6px;padding:12px 14px;
overflow-x:auto;font-size:.85rem}
footer{color:var(--ink2);font-size:.9rem;margin-top:32px;border-top:1px solid var(--grid);padding-top:16px}
"""

SCRIPT = """
const tip=document.getElementById('tip');
function show(e){const t=e.target.closest('[data-tip]');if(!t){hide();return}
tip.textContent=t.dataset.tip;tip.style.display='block';
const w=tip.offsetWidth,h=tip.offsetHeight;
tip.style.left=Math.max(8,Math.min(e.clientX+14,innerWidth-w-8))+'px';
tip.style.top=(e.clientY-h-12<8?e.clientY+18:e.clientY-h-12)+'px';
const c=t.closest('svg').querySelector('.cross');
if(c){if(t.dataset.x){c.setAttribute('x1',t.dataset.x);c.setAttribute('x2',t.dataset.x);
c.style.visibility='visible'}else{c.style.visibility='hidden'}}}
function hide(){tip.style.display='none';
document.querySelectorAll('.cross').forEach(c=>c.style.visibility='hidden')}
document.addEventListener('pointermove',show);
document.addEventListener('pointerdown',show);
document.addEventListener('pointerleave',hide);
"""


def page() -> str:
    points = read("points.csv")
    summary = [r for r in read("summary.csv") if r["band"] == BAND and r["fit"] == FIT]
    people = len({p["subject"] for p in points})
    classes = len(summary)

    r_montage = [float(r["r_61_vs_19"]) for r in summary]
    r_halves = [float(r["r_halves_61"]) for r in summary]
    r_slow = [float(r["r_61at250_vs_19at125"]) for r in summary]
    shift = [float(r["bias_19_ms"]) for r in summary]
    error = [float(r["error_ms_4min"]) for r in summary]
    lines = [
        ("Research EEG", 1.0),
        ("19 electrodes, 250 samples per second", min(r_montage)),
        ("19 electrodes, 125 samples per second", min(r_slow)),
    ]
    n_research = per_group(PUBLISHED_D)
    n_clinical = per_group(PUBLISHED_D * min(r_montage))
    pooled = correlation(
        [float(p["full_61_ms"]) for p in points], [float(p["full_19_ms"]) for p in points]
    )

    tiles = [
        (span(r_montage, 2), "agreement (r) between 61 and 19 electrodes, across classes"),
        (
            f"under {math.ceil(max(abs(s) for s in shift))} ms",
            "average shift in duration on 19 electrodes",
        ),
        (
            f"{n_clinical} against {n_research}",
            "people in each group: 19 electrodes against research EEG",
        ),
    ]
    tile_html = "".join(
        f'<div class="tile"><div class="value">{html.escape(v)}</div><div class="name">'
        f"{html.escape(n)}</div></div>"
        for v, n in tiles
    )

    class_table = table(
        [
            "Class",
            "Mean duration (ms)",
            "Spread between people, SD (ms)",
            "Halves agree (r)",
            "61 against 19 (r)",
            "Shift on 19 (ms)",
            "Error, 4 min (ms)",
            "Error, 8 min (ms)",
        ],
        [
            [
                str(int(r["cls"]) + 1),
                f"{float(r['mean_ms']):.1f}",
                f"{float(r['sd_between_ms']):.1f}",
                f"{float(r['r_halves_61']):.2f}",
                f"{float(r['r_61_vs_19']):.2f}",
                f"{float(r['bias_19_ms']):+.1f}",
                f"{float(r['error_ms_4min']):.1f}",
                f"{float(r['error_ms_8min']):.1f}",
            ]
            for r in summary
        ],
    )
    size_table = table(
        ["True effect size (d)"] + [name for name, _ in lines],
        [
            [f"{d:.2f}"] + [str(per_group(d * r)) for _, r in lines]
            for d in (0.3, 0.4, 0.5, PUBLISHED_D, 0.8)
        ],
    )
    legend = "".join(
        f'<li><i style="background:var(--s{i + 1})"></i>{html.escape(name)}</li>'
        for i, (name, _) in enumerate(lines)
    )

    montage_chart = scatter(
        points,
        "full_61_ms",
        "full_19_ms",
        "Mean duration on 61 electrodes (ms)",
        "Mean duration on 19 electrodes (ms)",
        "Above the line: longer on 19 electrodes",
        "Below the line: longer on 61 electrodes",
        "Class {cls}: {a:.1f} ms on 61 electrodes, {b:.1f} ms on 19 ({diff:+.1f} ms)",
        "Scatter chart of mean duration on 19 electrodes against 61 electrodes",
    )
    halves_chart = scatter(
        points,
        "half1_61_ms",
        "half2_61_ms",
        "Mean duration in the first half (ms)",
        "Mean duration in the second half (ms)",
        "Above the line: longer in the second half",
        "Below the line: longer in the first half",
        "Class {cls}: {a:.1f} ms in one half, {b:.1f} ms in the other ({diff:+.1f} ms)",
        "Scatter chart of mean duration in one half of a recording against the other half",
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Can routine EEG measure a 2 millisecond difference? | fnd-microstates</title>
<meta name="description" content="A first test on open recordings: microstate durations on 19 electrodes
 match those on 61.">
<style>{CSS}</style>
</head>
<body>
<main>
<p class="crumb">From the <a href="{REPO}">fnd-microstates project on GitHub</a>: open code,
method and plans.</p>
<h1>Routine EEG can measure the microstate difference between groups</h1>
<p class="lead">A first test on open recordings from {people} healthy adults. Cutting a recording from 61
electrodes to the 19 of routine clinical EEG barely changes how long each microstate lasts.</p>
<p class="notice"><strong>Research use only.</strong> {html.escape(NOTICE[len("Research use only. ") :])}</p>

<dl class="glance">
<dt>The question</dt>
<dd>Can routine clinical EEG, with 19 electrodes, measure microstate durations well enough to test the
published FND finding?</dd>
<dt>The worry</dt>
<dd>That a 2 millisecond difference, found with 64 electrodes on research equipment, would be lost on routine
equipment.</dd>
<dt>Outcome for groups</dt>
<dd><strong>Yes.</strong> Durations on 19 electrodes match those on 61 (r = {span(r_montage, 2)}). A study
would need {n_clinical} people in each group against {n_research} on research equipment.</dd>
<dt>Outcome for one person</dt>
<dd><strong>No.</strong> One person's measurement is uncertain by {span(error, 1)} milliseconds, as much as the
difference itself. On this evidence the measure cannot serve as a test for an individual.</dd>
<dt>Still unknown</dt>
<dd>Whether the difference in FND is real. Only healthy adults were measured here.</dd>
<dt>What it means</dt>
<dd>A study on routine NHS recordings is worth planning. It should plan for 100 to 190 people in each group,
because first reports tend to overstate effects.</dd>
</dl>

<div class="tiles">{tile_html}</div>

<h3>Why this was tested</h3>
<p>A 2026 study (Lozzi and colleagues) reported that one pattern of brain activity, microstate G, lasts 54
milliseconds on average in people with functional neurological disorder (FND) and 56 milliseconds in healthy
controls. That study used 64 electrodes and research equipment. Routine NHS recordings use about 19 electrodes.
If a 2 millisecond difference were lost on routine equipment, no study on routine recordings would be worth
proposing. Each recording here was split into {classes} microstate classes and measured on both sets of
electrodes.</p>

<section class="card">
<h2>19 electrodes give the same durations as 61</h2>
<p>Each dot is one microstate class in one person ({len(points)} dots). Dots on the line have the same mean
duration on both sets of electrodes. Agreement across all dots is r = {pooled:.2f}.</p>
{montage_chart}
</section>

<section class="card">
<h2>Durations are stable within a recording</h2>
<p>Each recording was split into two interleaved halves of about four minutes. Each dot compares the two
halves for one class in one person, on 61 electrodes. Agreement within a class is r = {span(r_halves, 2)}.</p>
{halves_chart}
</section>

<section class="card">
<h2>The error for one person is as large as the difference between groups</h2>
<p>From four minutes of recording, one person's mean duration is uncertain by {span(error, 1)} milliseconds,
depending on the class. The published difference between groups is 2 milliseconds. The measure can compare
groups of people. It cannot say anything about one person.</p>
{error_bars(summary)}
</section>

<section class="card">
<h2>The size of a study depends on the true effect far more than on the equipment</h2>
<p>People needed in each group for an 80% chance of detecting the difference. At the published effect size, 19
electrodes need {n_clinical} people in each group against {n_research} on research equipment. First reports
tend to overstate effects, and at a smaller true effect the study grows quickly. A lower sampling rate costs
more than fewer electrodes.</p>
<ul class="legend">{legend}</ul>
{study_size(lines)}
<details><summary>Show the numbers as a table</summary><div class="scroll">{size_table}</div></details>
</section>

<details><summary>Results for each class as a table</summary><div class="scroll">{class_table}</div></details>

<h3>Limits</h3>
<ul>
<li><strong>Healthy adults only.</strong> This shows that the measurement survives on 19 electrodes. It says
nothing about whether the difference between FND and other groups exists.</li>
<li><strong>Class G is not identified.</strong> The classes are numbered 1 to {classes} and were not matched to
the published maps. Every class passed, so the conclusion does not depend on which one is G.</li>
<li><strong>The halves come from one sitting.</strong> Stability across days is untested.</li>
<li><strong>The 19 electrodes are a subset of a research recording.</strong> A true clinical recording uses
different equipment and often has more artefact.</li>
<li><strong>The method sets the number.</strong> The same recordings give mean durations of 12 or 60
milliseconds depending on how time points are labelled. These charts use the settings that come closest to
the published durations.</li>
</ul>

<h3>How it was built</h3>
<p>Everything here was done in Python with free, open-source libraries, on an ordinary laptop. Python was
chosen because it costs nothing to license, is widely used by NHS data teams, and has mature libraries for EEG.
The published study used MATLAB tools, so this is also a first check that an open Python pipeline can produce
the same kind of measures.</p>
<ol>
<li><strong>Fetch.</strong> <a href="https://pycrostates.readthedocs.io">Pycrostates</a> downloads the
eyes-closed recordings from the LEMON open dataset, already cleaned by its authors: 61 electrodes, 250 samples
per second, about eight minutes each.</li>
<li><strong>Prepare.</strong> <a href="https://mne.tools">MNE-Python</a> reads each recording, filters it and
re-references it to the average of all electrodes.</li>
<li><strong>Find the maps.</strong> Pycrostates picks out the moments when the signal across the scalp is
strongest and clusters the scalp patterns at those moments into {classes} maps for each person (modified
k-means). A second round of clustering turns those into {classes} maps shared by the whole group.</li>
<li><strong>Label.</strong> NumPy assigns each moment of each recording to the shared map it most resembles.
This is repeated on all 61 electrodes and on the 19 clinical positions, at two sampling rates, and on each half
of the recording.</li>
<li><strong>Measure.</strong> pandas turns the labels into a mean duration for each class and person, then into
the agreement figures and study sizes shown above.</li>
<li><strong>Publish.</strong> A short script with no dependencies draws these charts as SVG and GitHub Actions
publishes the page on every change.</li>
</ol>
<p>Once the recordings were downloaded, the analysis took 42 minutes for {people} recordings on an eight-core laptop with 8 GB of memory, with no
graphics card. To repeat it:</p>
<pre><code>pip install mne pycrostates pandas joblib pymatreader
python experiments/feasibility/run.py --out results --n 48
python experiments/feasibility/analyse.py --out results</code></pre>
<p>The code for each step is in the
<a href="{REPO}/tree/main/experiments/feasibility">experiment folder</a>. This is a one-off experiment. The
reusable tool, with its own cleaning steps, named classes and a dashboard, is
<a href="{REPO}/blob/main/docs/requirements.md">planned</a> and not yet built.</p>

<h3>Words</h3>
<ul>
<li><strong>EEG.</strong> A recording of the brain's electrical activity from electrodes on the scalp.</li>
<li><strong>Microstate.</strong> A pattern of voltage across the whole scalp that holds steady for a few tens of
milliseconds. A small number of patterns account for most of a resting recording.</li>
<li><strong>Mean duration.</strong> The average time one microstate class lasts before another takes over.</li>
<li><strong>r (correlation).</strong> How closely two sets of measurements agree. 1 is perfect agreement and 0
is none.</li>
<li><strong>Effect size (d).</strong> The difference between two group averages divided by the spread within
the groups. 0.2 is small, 0.5 medium and 0.8 large.</li>
</ul>

<footer>
<p>Read the <a href="{REPO}/blob/main/docs/feasibility-quick-look.md">full write-up</a>, the
<a href="{REPO}/blob/main/docs/method-from-paper.md">summary of the published study</a>, or the
<a href="{REPO}">code</a> (MIT licence).</p>
<p>Sources: Lozzi and colleagues, Altered microstate dynamics in Functional Neurological Disorder, NeuroImage:
Clinical, 2026 (<a href="https://doi.org/10.1016/j.nicl.2026.103969">article</a>). Recordings: the LEMON open
dataset, Babayan and colleagues, Scientific Data, 2019.</p>
</footer>
</main>
<div id="tip" role="status"></div>
<script>{SCRIPT}</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=ROOT / "site")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    target = args.out / "index.html"
    target.write_text(page(), encoding="utf-8")
    print(f"Wrote {target}")


if __name__ == "__main__":
    main()
