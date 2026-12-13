# The study method, from the full paper

This page records how Lozzi and colleagues (2026) carried out the study that this tool sets out to test, what they
found, and what that means for the tool. It is written from the full text of the paper. The supplement has not yet been
read (see the open questions at the end).

Words such as microstate, coverage and back-fitting are explained in the glossary of the
[requirements](requirements.md).

## The paper

Lozzi I, Concetti C, Stoffel N, Mouthon M, Braga M, Tinazzi M, Fiorio M, Aybek S. Altered microstate dynamics in
Functional Neurological Disorder. NeuroImage: Clinical 49 (2026) 103969.
[doi.org/10.1016/j.nicl.2026.103969](https://doi.org/10.1016/j.nicl.2026.103969). Open access under a CC BY-NC-ND
licence, so the paper itself is not copied into this repository.

## Who took part

| | People with FND | Healthy controls |
|---|---|---|
| Number analysed | 39 | 47 |
| Women / men | 29 / 10 | 34 / 13 |
| Age, mean (SD) | 38.5 (11.6) | 37.8 (13.1) |
| Taking antidepressants, benzodiazepines, antipsychotics or antiseizure medicines | 28 of 39 | 12 of 47 |

- **Recruitment.** Patients came from the Clinical Neurology Unit of the Cantonal Hospital Fribourg and the
  Psychosomatic Medicine Unit of the Inselspital Bern. Controls came through flyers, word of mouth and online adverts.
- **Diagnosis.** FND meeting DSM-5 and ICD-11 criteria (codes F44.4 to F44.7).
- **Symptom types.** Motor 15, weakness 23, sensory 16, cognitive 3, mixed 1. One person can have more than one type.
  Functional seizures are not listed as a type.
- **Exclusions.** A major psychiatric disorder alongside FND, brain surgery or implants, substance misuse, pregnancy.
- **Dropped from the 45 patients enrolled.** Two whose symptoms worsened during the session, two for poor recording
  quality, one for a technical fault, and one as a statistical outlier on the duration of microstate G (more than
  three standard deviations from the FND group mean).
- **Severity.** The Simplified Functional Movement Disorder Rating Scale (S-FMDRS), a scale of motor symptoms. Median 6.0.
- **Comparison groups.** Healthy controls only. No group with another neurological or psychiatric condition.

## How the recordings were made

| Setting | Value |
|---|---|
| System | Biosemi ActiveTwo, 64 electrodes |
| Sampling rate | 2048 Hz |
| Protocol | 6 minutes, alternating 20 seconds eyes open and 40 seconds eyes closed |
| Data analysed | The eyes-closed parts: 4 minutes |
| Drowsiness | Not measured. The alternation was meant to limit it |

## How the recordings were cleaned

Done in MATLAB with EEGpal, a toolbox built on EEGLAB 2023.1.

1. Band-pass filter, 0.3 to 40 Hz.
2. Bad and bridged channels found by eye.
3. Independent component analysis, with artefact components found and removed by ICLabel.
4. Bad channels interpolated.
5. Re-referenced to the average of all electrodes.
6. Cut into 2-second epochs.

## How the microstates were found

Done in MATLAB with MICROSTATELAB.

1. **Maps for each person.** The scalp maps at peaks of global field power were clustered with modified k-means.
2. **Number of classes.** Solutions with four to seven classes were computed. Seven was chosen on theoretical grounds,
   so that a sensorimotor class would be kept apart.
3. **Group maps.** Each person's maps were combined into a mean map for each group, and the group maps into grand-mean
   maps.
4. **Labels.** The grand-mean maps were sorted and labelled A to G by their similarity to published templates
   (Custo and colleagues 2017, as supplied with MICROSTATELAB). They explained 94.79% of global variance.
5. **Back-fitting.** The grand-mean maps were fitted to each person's continuous recording. Every time point took the
   class whose map correlated best with it.
6. **Measures.** For each class: mean duration, occurrence rate, coverage, mean global field power and explained
   variance. Also transition probabilities, both observed and adjusted for how common each class is.

Two things follow for the tool. The study labelled every time point, not only the peaks. And the maps fitted were the
study's own grand-mean maps, labelled by the published templates, not the published templates themselves.

## What was found

### Duration of each class

Mean duration in milliseconds, with the standard deviation in brackets.

| Class | FND | Controls | p, uncorrected | Cohen's d |
|---|---|---|---|---|
| A | 54 (6) | 56 (6) | 0.107 | 0.35 |
| B | 57 (8) | 59 (9) | 0.148 | 0.32 |
| C | 62 (16) | 64 (13) | 0.701 | 0.08 |
| D | 55 (11) | 56 (8) | 0.843 | 0.04 |
| E | 54 (5) | 57 (9) | 0.042 | 0.44 |
| F | 54 (8) | 55 (7) | 0.569 | 0.13 |
| G | 54 (5) | 56 (7) | 0.005 | 0.62 |

- **The headline result.** Class G lasted about 2 milliseconds less in the FND group: 54 against 56 milliseconds
  (Welch's t = 2.90, p = 0.005, d = 0.62).
- **Every class was a little shorter in the FND group.** G was the only one to pass the corrected threshold, and E came
  next.
- **Other measures.** Occurrence, coverage, mean global field power and explained variance did not differ for any class.

### Separation of the groups

A logistic regression on G duration gave an area under the ROC curve of 0.65 (95% interval 0.54 to 0.76). At the best
cut-off, sensitivity was 48.7% and specificity 70.2%. The model was fitted and scored on the same people, with no
cross-validation, so these figures are likely to be optimistic.

### Severity

G duration and the S-FMDRS score were negatively related, but the association did not reach significance (Pearson's
r = -0.337, p = 0.052). The paper calls this a trend. The abstract's wording is stronger than the result.

### Transitions

Adjusted transition probabilities differed between groups for three transitions, all involving class A:

- A to B: lower in the FND group (p = 0.007).
- A to C: different between groups (p = 0.030).
- B to A: different between groups (p = 0.006). The results section says lower in the FND group; the discussion
  describes the transition as easier in the FND group. The paper does not resolve this.

## How the statistics were done

- Independent t-tests for each measure and class.
- Bonferroni correction across the seven classes, separately for each of the five measures, giving a threshold of
  0.007. The authors note that correcting across all 35 tests would be stricter. The G result (p = 0.005) would not
  pass that stricter threshold of 0.0014.
- Fourteen repeated-measures analyses of variance for the transitions, with no correction across the fourteen.
- Software: JASP.

## Limits the authors state

- The FND group was mixed, so the result is an average over symptom types.
- Medication, arousal, anxiety, depression and fatigue were not accounted for.
- Drowsiness was not measured.
- The right number of classes is an open question.
- The result needs replication in larger, independent samples, with psychiatric and neurological comparison groups.
- G duration is "insufficient for a standalone diagnosis".

## Further cautions for this project

- **The difference is about 2 milliseconds.** The tool must measure mean duration far more precisely than that, in the
  same person measured twice and across montages, or it cannot test the finding.
- **Sampling rate.** The study recorded at 2048 Hz, about half a millisecond per sample. Routine clinical EEG is often
  recorded near 256 Hz, about 4 milliseconds per sample, which is twice the size of the effect. Whether the difference
  can still be seen at that rate has to be tested.
- **Medication differed sharply between the groups.** 72% of the FND group took psychoactive medicines against 26% of
  controls. Such medicines can change resting EEG, so medication alone might explain the result.
- **The outlier was removed on the measure being tested.** One patient was dropped for an extreme G duration. A
  replication should fix its exclusion rules before looking at the data.
- **Functional seizures were not part of this group.** A replication in people with functional seizures would test a
  different group from the one studied. Related work on functional seizures exists (Kučikienė and colleagues 2024;
  Catania and colleagues 2025) and found changes in other classes.
- **All classes were slightly shorter.** A general shortening, from medication or alertness, is a rival explanation to
  a change specific to class G.

## What the tool takes from this

| Setting | Default | Source |
|---|---|---|
| Filter | 0.3 to 40 Hz | The study |
| Artefacts | Independent component analysis with ICLabel | The study |
| Reference | Average | The study |
| Data used | Eyes closed, 4 minutes where available | The study |
| Classes | 7, labelled A to G by published templates | The study |
| Clustering | Modified k-means at peaks of global field power, for each recording, then group and grand-mean maps | The study |
| Back-fitting | Grand-mean maps, every time point, best spatial correlation | The study |
| Smoothing and minimum segment length | To be confirmed | Not stated in the paper |
| Second filter before clustering | To be confirmed | Not stated in the paper |
| Planned test | G duration, FND against comparison group | The study |
| Exclusion rules | Fixed before the data is seen | This project |

## Open questions

1. **The supplement.** It holds the analyses with four to seven classes. It has not been read.
2. **Shared data and code.** The paper says anonymised derived data and the analysis pipelines will be placed on the
   Open Science Framework. If they are there, they give the grand-mean maps and the exact settings, and a direct check
   of this tool against the study.
3. **Settings not stated.** Whether the data was resampled, whether a narrower filter was applied before clustering,
   the smoothing settings in back-fitting, and how the 2-second epochs and eyes-closed blocks were joined. These are
   questions for the authors if the shared pipeline does not answer them.
4. **Direction of the B to A result.** See the transitions section.

## Sources

- Lozzi and colleagues 2026, as above.
- Custo A, Van De Ville D, Wells WM, Tomescu MI, Brunet D, Michel CM. Electroencephalographic resting-state networks:
  source localization of microstates. Brain Connectivity 2017. [doi.org/10.1089/brain.2016.0476](https://doi.org/10.1089/brain.2016.0476).
- Nagabhushan Kalburgi S, Kleinert T, Aryan D, Nash K, Schiller B, Koenig T. MICROSTATELAB: the EEGLAB toolbox for
  resting-state microstate analysis. Brain Topography 2024. [doi.org/10.1007/s10548-023-01003-5](https://doi.org/10.1007/s10548-023-01003-5).
- Tarailis P, Koenig T, Michel CM, Griškova-Bulanova I. The functional aspects of resting EEG microstates: a systematic
  review. Brain Topography 2024. [doi.org/10.1007/s10548-023-00958-9](https://doi.org/10.1007/s10548-023-00958-9).
- Kleinert T, Koenig T, Nash K, Wascher E. On the reliability of the EEG microstate approach. Brain Topography 2024.
  [doi.org/10.1007/s10548-023-00982-9](https://doi.org/10.1007/s10548-023-00982-9).
- Kučikienė D, Rajkumar R, Timpte K, and colleagues. EEG microstates show different features in focal epilepsy and
  psychogenic nonepileptic seizures. Epilepsia 2024. [doi.org/10.1111/epi.17897](https://doi.org/10.1111/epi.17897).
- Catania C, Mancuso M, Mazzeo A, and colleagues. EEG microstates during resting-state and dissociative events in
  patients with psychogenic non-epileptic seizures. Clinical Neurophysiology 2025.
  [doi.org/10.1016/j.clinph.2025.03.002](https://doi.org/10.1016/j.clinph.2025.03.002).
- [EEGpal](https://github.com/DePrettoM/EEGpal), the cleaning toolbox used in the study.
