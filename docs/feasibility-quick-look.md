# Feasibility quick look: can a 2 millisecond difference be measured on routine EEG?

A first, cheap test on open recordings from 48 healthy adults, run on 13 December 2026. A glossary and sources are at
the end.

## The answer in short

**Yes, as a difference between groups. Only just, for one person.**

- Reducing a recording from 61 electrodes to the 19 of routine clinical EEG barely changes the mean duration of any
  microstate class. Across people, the two versions correlate at 0.97 to 0.99, and the average shift is under 2
  milliseconds for every class.
- Mean duration is a stable property of a person within one recording. Two interleaved four-minute halves correlate at
  0.90 to 0.98.
- A study on 19 electrodes would need 42 to 44 people in each group to detect the published effect, against 41 on
  research-grade equipment. The montage is a small cost.
- The error on one person's mean duration from four minutes of recording is 1.5 to 3.7 milliseconds. That is the same
  size as the published group difference of 2 milliseconds. The measure can compare groups. It cannot say anything
  about one person.

The question that decides a study is therefore the size of the true effect, and the equipment is a minor matter. If the
true effect is smaller than the one published, which is the usual pattern for a first report, the study grows quickly
(see the table under "What a study would need").

## Why this was the first thing to test

Lozzi and colleagues (2026) reported that microstate G lasts 54 milliseconds on average in people with functional
neurological disorder (FND) and 56 milliseconds in healthy controls. They recorded with 64 electrodes at 2,048 samples
per second. Routine NHS recordings use about 19 electrodes at about 250 samples per second, where one sample lasts 4
milliseconds. If a 2 millisecond difference were lost on that equipment, no study on routine recordings would be worth
proposing.

## What was done

1. Took the eyes-closed resting recordings of the first 48 people in the LEMON open dataset, in the cleaned form its
   authors publish: 61 electrodes, 250 samples per second, about eight minutes each.
2. Found seven maps for each person by clustering the maps at peaks of global field power, then clustered those into
   seven shared maps for the whole group.
3. Labelled every recording with the shared maps, under each combination of:
   - **electrodes:** all 61, or the 19 clinical positions (the same maps, cut down to those positions);
   - **sampling rate:** 250 or 125 samples per second;
   - **frequency band:** 1 to 40 Hz, or 2 to 20 Hz;
   - **labelling:** every time point by its best-matching map, or the peaks of global field power only, with each time
     point taking the label of its nearest peak;
   - **part:** the whole recording, or each half, built from alternate 30-second windows.
4. Compared mean duration for each class across those conditions.

The code is in [experiments/feasibility](../experiments/feasibility). `run.py` downloads the recordings and writes the
measures, and `analyse.py` writes the summary. No recording is kept in this repository. Two small summary tables are
kept in `experiments/feasibility/results`, and the [results page](https://jonibach.github.io/fnd-microstates/) shows
them as charts.

## Results

Each cell gives the range across the seven classes.

| Band and labelling | Mean duration (ms) | Spread between people, SD (ms) | Halves agree, r | 61 against 19 electrodes, r | Shift on 19 (ms) | Error for one person, 4 min (ms) | Same label on 19 |
|---|---|---|---|---|---|---|---|
| 1 to 40 Hz, every point | 11 to 14 | 1.4 to 3.0 | 0.96 to 0.98 | 0.97 to 0.99 | -0.3 to 0.1 | 0.2 to 0.4 | 91% |
| 1 to 40 Hz, peaks | 38 to 55 | 6 to 19 | 0.92 to 0.98 | 0.98 to 0.99 | -1.5 to 1.0 | 1.1 to 3.1 | 86% |
| 2 to 20 Hz, every point | 12 to 16 | 1.8 to 2.9 | 0.96 to 0.98 | 0.98 to 0.99 | -0.3 to 0.2 | 0.3 to 0.4 | 91% |
| 2 to 20 Hz, peaks | 51 to 71 | 7 to 20 | 0.90 to 0.97 | 0.97 to 0.99 | -1.8 to 1.5 | 1.5 to 3.7 | 87% |

The last row gives durations closest to those in the published study (54 to 64 milliseconds), so it is the one used in
the short answer above.

Three things stand out.

- **The montage costs little.** About one time point in eight gets a different label on 19 electrodes, yet the mean
  durations hardly move, because the changes average out within a person.
- **The sampling rate costs more than the montage.** Halving the rate from 250 to 125 samples per second lowers the
  correlation with the original to between 0.78 and 0.99, depending on the class and the method. This is an indirect test:
  it shows that durations are sensitive to sampling rate, and it cannot show what is lost between 2,048 and 250.
- **The method sets the number.** The same recordings give mean durations of 12 milliseconds or 60 milliseconds
  depending on how time points are labelled. A study must fix its labelling and smoothing settings in advance, and can
  compare durations only with studies that used the same ones.

## What a study would need

People needed in each group for an 80% chance of detecting the difference, at the usual 5% threshold, using the weakest
class in the "2 to 20 Hz, peaks" row.

| True effect size (d) | Research EEG | 19 electrodes, 250 samples per second | 19 electrodes, 125 samples per second |
|---|---|---|---|
| 0.62, as published | 41 | 44 | 61 |
| 0.4 | 99 | 104 | 146 |
| 0.3 | 175 | 184 | 259 |

First reports tend to overstate effects, so the second and third rows are the prudent ones to plan against.

## Limits

- **Healthy adults only.** The test shows that the measurement survives on 19 electrodes. It says nothing about whether
  the difference between FND and other groups exists.
- **Class G is not identified.** The seven classes here come from clustering and were not matched to the published
  templates, so the results are given as a range across all seven. Every class passed, so the conclusion does not
  depend on which one is G.
- **The halves are from one sitting.** Agreement between halves of one recording is higher than agreement between two
  visits would be. Stability across days is untested.
- **The 19-electrode version is a subset of a 61-electrode recording.** A true clinical recording uses different
  amplifiers and caps, and often has more artefact.
- **The published study's smoothing settings are unknown,** so the durations here are close to the published ones but
  not produced the same way.
- **The data arrived already cleaned** by the LEMON authors. Routine recordings would need the same care.

## What follows

1. Read the published study's supplement and its shared data and code, to fix the labelling settings and, if the data
   allow, repeat this test on the study's own recordings at reduced electrode count and sampling rate
   ([issue 24](https://github.com/JoniBach/fnd-microstates/issues/24)).
2. Match the classes to the published templates so that G is named
   ([issue 7](https://github.com/JoniBach/fnd-microstates/issues/7)).
3. Plan any study against an effect size of 0.3 to 0.4, with clinical comparison groups matched for medication.

## Glossary

- **Effect size (d).** The difference between two group averages divided by the spread within the groups. 0.2 is
  small, 0.5 medium and 0.8 large.
- **Global field power.** The spread of voltage across all electrodes at one instant. Microstate maps are most stable
  at its peaks.
- **Mean duration.** The average time, in milliseconds, that one microstate class lasts before another takes over.
- **Microstate.** A pattern of voltage across the whole scalp that holds steady for a few tens of milliseconds. A small
  number of patterns account for most of a resting recording.
- **Montage.** The set of electrodes used and where they sit on the scalp.
- **r (correlation).** How closely two sets of measurements on the same people agree in rank and spacing. 1 is perfect
  agreement and 0 is none.
- **SD (standard deviation).** The typical distance of one person's value from the group average.

More terms are in the [requirements glossary](requirements.md#10-glossary).

## Sources

- Lozzi I, Concetti C, Stoffel N, and colleagues. Altered microstate dynamics in Functional Neurological Disorder.
  NeuroImage: Clinical, 2026. [Article](https://doi.org/10.1016/j.nicl.2026.103969).
- Babayan A, and colleagues. A mind-brain-body dataset of MRI, EEG, cognition, emotion, and peripheral physiology in
  young and old adults (the LEMON dataset). Scientific Data, 2019.
- [Pycrostates documentation](https://pycrostates.readthedocs.io), used for clustering and for fetching LEMON.
- [MNE-Python documentation](https://mne.tools).
