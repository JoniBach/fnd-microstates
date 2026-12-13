# fnd-microstates

A lightweight Python research tool that measures EEG microstates in resting-state recordings and shows the results on a
small dashboard. Its first job is to test one published finding: that microstate G lasts for a shorter time in people
with functional neurological disorder (FND) than in healthy controls.

**Status:** planning, with one early result. A [quick look on open recordings](docs/feasibility-quick-look.md) found
that microstate durations survive the move from 61 electrodes to the 19 of routine clinical EEG. The tool itself is
not built yet.

**Research use only.** This is a tool for testing a hypothesis. It is not a medical device and must not be used to
inform the diagnosis or care of any person.

## Why this exists

FND is diagnosed on positive clinical signs, such as Hoover's sign or tremor entrainment. A measurable brain signal that
supports those signs would help clinicians and patients alike. A 2026 study (Lozzi and colleagues, NeuroImage:
Clinical) reported that, in resting EEG from 39 people with FND and 47 healthy controls, microstate G lasted about 2
milliseconds less in the FND group. The authors say the finding is too weak to diagnose anyone alone.

Three questions decide whether the finding could ever be useful in a clinic:

1. Does it replicate in another group of people?
2. Does it survive on routine clinical EEG, which uses 19 to 21 electrodes instead of the 64 used in the study, and a
   lower sampling rate?
3. Does it separate FND from other conditions seen in the same clinics, such as epilepsy, and not only from healthy
   people?

This tool is the instrument for answering them. Questions about the method can be answered with open data from healthy
adults before any patient data is involved.

## What it will do

1. Read a resting EEG recording in a common format.
2. Clean it and report its quality.
3. Assign every moment of the recording to one of seven microstate classes, A to G.
4. Report how long each class lasts, how much of the recording it covers, how often it occurs, and how the classes
   follow one another.
5. Compare groups of recordings and show the results on a local dashboard.

## Where to read next

- [Requirements](docs/requirements.md): scope, numbered requirements, milestones, glossary and sources.
- [Results page](https://jonibach.github.io/fnd-microstates/): the first results as charts.
- [Feasibility quick look](docs/feasibility-quick-look.md): whether a 2 millisecond difference can be measured on
  routine EEG.
- [The study method](docs/method-from-paper.md): how the published study was done, what it found, and its limits.
- [Data governance](docs/data-governance.md): the rules that keep patient data out of this repository.
- [Issues](../../issues): the planned work, grouped by milestone.

## Planned stack

Python 3.11 or later, [MNE-Python](https://mne.tools) for reading and cleaning EEG,
[Pycrostates](https://pycrostates.readthedocs.io) for microstate analysis, and Streamlit for the dashboard. All are open
source, so the tool carries no licence cost.

## Licence

MIT. See [LICENSE](LICENSE).
