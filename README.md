# fnd-microstates

A lightweight Python research tool that measures EEG microstates in resting-state recordings and shows the results on a
small dashboard. Its first job is to test one published finding: that microstate G lasts for a shorter time in people
with functional neurological disorder (FND) than in healthy controls.

**Status:** one question answered, tool not yet built. A first test on open recordings shows that routine clinical EEG
can measure microstate durations well enough to compare groups. See the
[results page](https://jonibach.github.io/fnd-microstates/). The reusable tool and its dashboard are planned and
ticketed.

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

## Results so far

A first test used open recordings from 48 healthy adults (the LEMON dataset), each measured on all 61 electrodes and
again on the 19 positions of routine clinical EEG. The full account is in the
[feasibility quick look](docs/feasibility-quick-look.md).

- **19 electrodes are enough.** Mean durations on 61 and 19 electrodes agree at r = 0.97 to 0.99 for every microstate
  class, with an average shift under 2 milliseconds.
- **Durations are stable within a recording.** Two four-minute halves of one recording agree at r = 0.90 to 0.98.
- **The measure compares groups, and says nothing about one person.** The error on one person's mean duration, from
  four minutes of recording, is 1.5 to 3.7 milliseconds. That is as large as the published difference between groups.
- **Sampling rate matters more than electrode count.** A study should record at 250 samples per second or more.

This answers the measurement half of question 2 above. It was done on healthy adults only, so it says nothing yet about
whether the difference in FND is real.

## What to expect

- **This is a research instrument.** It will never give a result for one person. The published effect is too small for
  that, and the measurement error for one person is as large as the effect.
- **The useful outcome is a well-planned study.** A study on routine EEG needs about 44 people in each group if the
  published effect is accurate. First reports tend to overstate effects, so 100 to 190 in each group is the prudent
  range to plan against.
- **A clear "no" is also a result.** If the finding does not replicate, or does not separate FND from other conditions,
  that is worth knowing and worth publishing.
- **The comparison groups matter most.** In the published study, far more of the FND group than the control group took
  psychoactive medicines, which can change microstates. A convincing study needs clinical comparison groups matched
  for medication.

## What comes next

1. Read the published study's supplement and shared data, and repeat the electrode test on its own recordings if they
   are open ([issue 24](https://github.com/JoniBach/fnd-microstates/issues/24)).
2. Match the seven classes to the published maps, so that class G is named
   ([issue 7](https://github.com/JoniBach/fnd-microstates/issues/7)).
3. Build the pipeline, the reliability checks and the dashboard described in the
   [requirements](docs/requirements.md).
4. Write a study outline for clinical and research partners.

## What the tool will do

1. Read a resting EEG recording in a common format.
2. Clean it and report its quality.
3. Assign every moment of the recording to one of seven microstate classes, A to G.
4. Report how long each class lasts, how much of the recording it covers, how often it occurs, and how the classes
   follow one another.
5. Compare groups of recordings and show the results on a local dashboard.

## Where to read next

- [Results page](https://jonibach.github.io/fnd-microstates/): the first results as charts, with how they were made.
- [Requirements](docs/requirements.md): scope, numbered requirements, milestones, glossary and sources.
- [Feasibility quick look](docs/feasibility-quick-look.md): whether a 2 millisecond difference can be measured on
  routine EEG.
- [The study method](docs/method-from-paper.md): how the published study was done, what it found, and its limits.
- [Data governance](docs/data-governance.md): the rules that keep patient data out of this repository.
- [Issues](../../issues): the planned work, grouped by milestone.
- [Project board](https://github.com/users/JoniBach/projects/5): the same work as a board.

## Planned stack

Python 3.11 or later, [MNE-Python](https://mne.tools) for reading and cleaning EEG,
[Pycrostates](https://pycrostates.readthedocs.io) for microstate analysis, and Streamlit for the dashboard. All are open
source, so the tool carries no licence cost.

## Licence

MIT. See [LICENSE](LICENSE).
