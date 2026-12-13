# Requirements

This document sets out what the first version of fnd-microstates must do, what it leaves out, and how the work is
ordered. A glossary and a list of sources are at the end.

## 1. Purpose

fnd-microstates is a research tool that measures EEG microstates in resting-state recordings. Version 1 exists to test
one hypothesis:

> In resting-state EEG, the mean duration of microstate G is shorter in people with functional neurological disorder
> (FND) than in comparison groups.

The hypothesis comes from Lozzi and colleagues (2026). Their study compared 39 people with FND with 47 matched healthy
controls and labelled seven microstate classes (A to G). Class G lasted about 2 milliseconds less in the FND group: 54
against 56 milliseconds, a moderate effect (Cohen's d of 0.62). No other class differed in duration. G duration
separated the groups with an area under the ROC curve of 0.65, without cross-validation. Its link with symptom severity
fell just short of significance. Transitions among classes A, B and C also differed. The authors state that the G
result is too weak to serve as a diagnostic test alone.

The study's method and results are set out in full in [the study method](method-from-paper.md).

## 2. The questions the tool must help answer

| # | Question | Data needed |
|---|---|---|
| Q1 | Can an open Python pipeline produce the seven-class microstate measures that the published MATLAB pipeline produces? | Open data from healthy adults |
| Q2 | Are the measures stable within one person: across halves of a recording, and across recording lengths? | Open data |
| Q3 | Do the measures, and class G above all, survive when a recording is reduced to the 19 electrodes and the lower sampling rate of routine clinical EEG? | Open data |
| Q4 | Does the shorter G duration replicate in a new FND group? | Patient data, with ethics approval |
| Q5 | Does G duration separate FND from other conditions seen in the same clinics, such as epilepsy? | Patient data, with ethics approval |

Q1 to Q3 need no patient data and come first. If Q3 fails, the finding cannot be tested on routine NHS recordings, and
that is worth knowing before any approval is sought. Q4 and Q5 are outside version 1, but version 1 must leave the tool
ready for them.

## 3. Users

- **The researcher** runs the pipeline on a folder of recordings and reads the group results.
- **The clinical collaborator** (a neurologist or clinical neurophysiologist) looks at the dashboard to judge whether
  the results are believable and worth a study.
- **The reviewer** (an ethics committee, a funder, another research group) reads the method and reruns it.

## 4. Scope

### In scope for version 1

- Resting-state scalp EEG, eyes closed or eyes open, recorded for at least two minutes.
- Seven microstate classes, A to G.
- One recording at a time, and groups of recordings.
- A command-line pipeline and a local dashboard.
- Open data from healthy adults for development and validation.

### Out of scope for version 1

- Diagnosis, or any output worded as a statement about one person's health.
- Live or bedside analysis.
- Seizure detection, sleep staging, or task-based EEG.
- Any hosted or cloud service. The tool runs on one computer and sends nothing anywhere.
- Patient data in this repository, in any form.

## 5. Functional requirements

Each requirement has an identifier that the tickets refer to.

### Input

- **R1 Read common formats.** Read EDF, BDF, BrainVision and EEGLAB files through MNE-Python.
- **R2 Standard electrode names.** Map channel names to the standard 10-20 and 10-10 positions, and report any channel
  that cannot be placed.
- **R3 Recording manifest.** Read a table (CSV) that lists each recording with a pseudonymous identifier, a group label
  and optional covariates such as age, sex and a severity score.
- **R4 No identity in outputs.** Never copy names, dates of birth or other header fields from a recording into any
  output. Outputs carry the pseudonymous identifier only.

### Cleaning and quality

- **R5 Documented cleaning.** Apply a fixed, documented sequence that follows the published study by default:
  band-pass filter from 0.3 to 40 Hz, bad-channel detection and interpolation, independent component analysis with
  automatic labelling of artefact components, and average reference. Where a recording marks eyes-open and eyes-closed
  periods, analyse the eyes-closed periods.
- **R6 Quality report.** For each recording, report its length, the amount of clean data kept, the channels
  interpolated and the share of data rejected.
- **R7 Minimum quality gate.** Flag recordings that fall below set thresholds, and leave them out of group statistics
  unless the user overrides the gate. The flag and the override are recorded in the outputs.

### Microstate analysis

- **R8 Fitting fixed maps.** Assign each time point to one of seven classes by fitting a fixed set of maps to the
  recording. The maps are either published templates or grand-mean maps saved from an earlier run. This is the mode for
  a single new recording, and it keeps class G the same from one dataset to the next.
- **R9 Data-driven clustering.** Find the maps by clustering the recordings themselves: modified k-means at peaks of
  global field power for each recording, then group maps and grand-mean maps. Label the grand-mean maps A to G by their
  match to the published templates, report how well each class matches, and fit them back to every recording. This is
  the method of the published study and the default for a group study.
- **R10 Measures.** For each class in each recording, report mean duration, coverage, occurrence rate, mean global
  field power and global explained variance.
- **R11 Transitions.** Report the observed transition probabilities between classes, and the same probabilities
  corrected for how common each class is.
- **R12 Reduced montage and sampling rate.** Rerun the analysis on a chosen subset of electrodes, with the standard
  19-electrode clinical montage built in, and at a lower sampling rate, to answer Q3.
- **R13 Reliability.** Report split-half agreement within a recording, and how each measure changes as the recording is
  shortened, to answer Q2.

### Group comparison

- **R14 Group statistics.** Compare any two groups on each measure, giving the group medians, an effect size with a
  confidence interval, and a p-value from a permutation test.
- **R15 Multiple comparisons.** Mark the G duration comparison as the single planned test. Correct every other
  comparison for multiple testing across all classes and measures, and label it exploratory.
- **R15a Fixed exclusions.** Apply exclusion rules that are set in the settings before the run, and record every
  recording excluded and the rule that excluded it. No recording is dropped by hand after the results are seen.
- **R16 Separation.** Report how well G duration separates two groups as an area under the ROC curve with a bootstrap
  confidence interval. Any model with more than one measure must be cross-validated.
- **R17 Covariates.** Report the association between G duration and a severity score, and allow adjustment for age and
  sex.

### Outputs

- **R18 Tables.** Write one tidy CSV of measures per recording and one of group results.
- **R19 Run record.** Write a file with every setting, the software versions and a hash of each input file, so that any
  run can be repeated exactly.
- **R20 Dashboard, single recording.** Show the quality report, the seven maps, the measures per class against a
  reference range from healthy adults, and the transition matrix.
- **R21 Dashboard, groups.** Show the distribution of each measure by group with G duration first, the effect sizes,
  the ROC curve and the planned-test result.
- **R22 Research-use notice.** Show a research-use-only notice on every dashboard page and in every exported file.

## 6. Non-functional requirements

- **N1 Lightweight.** Installs with one command on Windows, macOS and Linux. Needs no graphics card, no database and no
  network connection after the open data is downloaded.
- **N2 Speed.** A ten-minute, 64-channel recording is processed in under two minutes on an ordinary laptop.
- **N3 Reproducible.** The same input and settings give the same output, with random seeds fixed and recorded.
- **N4 Tested.** Unit tests run on synthetic data in continuous integration. No test needs real recordings.
- **N5 Open.** MIT licence, with open-source dependencies only.
- **N6 Private by design.** Processes data where it sits. Makes no network calls during analysis. See
  [data governance](data-governance.md).
- **N7 Plain outputs.** Every chart states its point in its title and is readable without colour alone.

## 7. Planned design

| Part | Choice | Reason |
|---|---|---|
| Language | Python 3.11 or later | Free, and common in NHS data teams |
| EEG reading and cleaning | MNE-Python | The standard open library, reads every format in R1 |
| Microstates | Pycrostates | Built on MNE, provides clustering, fitting, the measures in R10 and the transitions in R11 |
| Statistics | SciPy and scikit-learn | Permutation tests, bootstrap, ROC |
| Dashboard | Streamlit | Smallest amount of code for a local dashboard |
| Development data | LEMON | Resting EEG from more than 200 healthy adults, 62 channels, open |

The pipeline is a set of plain functions with a command-line entry point. The dashboard only reads the output tables,
so the analysis can be run and checked without it.

## 8. Milestones

| Milestone | Outcome | Questions |
|---|---|---|
| M0 Foundations | Method confirmed from the paper, repository scaffolded, open data in hand | |
| M1 Pipeline | One recording in, measures and a run record out | Q1 |
| M2 Validation on open data | Evidence on reliability and on the 19-electrode montage | Q1, Q2, Q3 |
| M3 Dashboard | Single-recording and group views | |
| M4 Study readiness | Group statistics, governance checks and a study outline, ready for Q4 and Q5 | |

M2 ends with a decision. If class G cannot be measured reliably on 19 electrodes, a study on routine clinical recordings
is not worth proposing, and the plan changes to research-grade recordings.

## 9. Risks

| Risk | Effect | Response |
|---|---|---|
| Class G cannot be recovered on 19 electrodes | Routine NHS recordings cannot be used | Tested early in M2 on open data |
| The published difference is about 2 milliseconds, less than one sample of a routine clinical recording | The tool cannot resolve the effect | Reliability and sampling-rate tests in M2, with a simulated effect of the published size |
| Published templates differ from the maps used in the study | Class G here is not class G there | Ticket 1 confirms the templates; R9 reports match quality |
| The effect is small or absent on replication | No product follows | The tool still gives a clear answer, which is its purpose |
| Short G is common to several conditions | The measure cannot support a positive FND diagnosis | Q5 needs clinical comparison groups |
| Medication or drowsiness changes microstates. In the study, 72% of the FND group took psychoactive medicines against 26% of controls | False group differences | Recorded as covariates in the manifest; comparison groups matched on medication in the study outline |
| The study group had motor, sensory and cognitive symptoms, with no functional seizures listed | A replication in people with functional seizures tests a different group | The study outline names the symptom types to recruit |
| Patient data reaches the repository | Harm to patients and a reportable breach | Rules in data governance, a guarded .gitignore and a check in continuous integration |

## 10. Glossary

- **Back-fitting.** Labelling each moment of a recording with the map it most resembles, from a fixed set of maps.
- **Coverage.** The share of a recording's time spent in one microstate class.
- **EEG (electroencephalography).** A recording of the brain's electrical activity from electrodes on the scalp,
  measured in microvolts.
- **FND (functional neurological disorder).** A condition in which a person has real neurological symptoms, such as
  weakness, tremor or seizures, caused by a change in how the nervous system functions and not by structural damage.
- **Global field power.** The spread of voltage across all electrodes at one instant. Microstate maps are most stable at
  its peaks.
- **Mean duration.** The average time, in milliseconds, that one microstate class lasts before another takes over.
- **Microstate.** A pattern of voltage across the whole scalp that holds steady for roughly 50 to 120 milliseconds. A
  small number of patterns account for most of a resting recording.
- **Microstate classes A to G.** The seven patterns described by Custo and colleagues (2017), each linked to a
  different large-scale brain network.
- **Montage.** The set of electrodes used and where they sit on the scalp.
- **Occurrence rate.** How many times per second a microstate class appears.
- **Pseudonymous identifier.** A code that stands in for a person's identity. Only the clinical team holds the key.
- **Resting state.** A recording made while the person sits quietly with no task to do.
- **ROC curve and area under it.** A measure of how well one number separates two groups. 0.5 is chance and 1.0 is
  perfect.
- **Grand-mean maps.** The average microstate maps across every recording in a study.
- **Template fitting.** Back-fitting with published maps.
- **Transition probability.** The chance that one microstate class is followed by another.

## 11. Sources

- Lozzi I, Concetti C, Stoffel N, and colleagues. Altered microstate dynamics in Functional Neurological Disorder.
  NeuroImage: Clinical, 2026. [doi.org/10.1016/j.nicl.2026.103969](https://doi.org/10.1016/j.nicl.2026.103969).
- Custo A, Van De Ville D, Wells WM, Tomescu MI, Brunet D, Michel CM. Electroencephalographic resting-state networks:
  source localization of microstates. Brain Connectivity, 2017.
  [doi.org/10.1089/brain.2016.0476](https://doi.org/10.1089/brain.2016.0476).
- Michel CM, Koenig T. EEG microstates as a tool for studying the temporal dynamics of whole-brain neuronal networks: a
  review. NeuroImage, 2018.
  [doi.org/10.1016/j.neuroimage.2017.11.062](https://doi.org/10.1016/j.neuroimage.2017.11.062).
- Babayan A, and colleagues. A mind-brain-body dataset of MRI, EEG, cognition, emotion, and peripheral physiology in
  young and old adults (the LEMON dataset). Scientific Data, 2019.
- [MNE-Python documentation](https://mne.tools).
- [Pycrostates documentation](https://pycrostates.readthedocs.io).
