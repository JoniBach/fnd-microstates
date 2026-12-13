# Data governance

This repository is public. These rules keep patient data out of it and keep the tool within research use.

## Rules

1. **Code and open data only.** The repository holds code, documents and synthetic test data. Recordings from patients
   never enter it, including in issues, pull requests, screenshots and example outputs.
2. **Development uses open data.** Method questions are answered with published recordings from healthy adult
   volunteers, such as the LEMON dataset, downloaded to a local folder that Git ignores.
3. **Patient data needs approval first.** Any use on NHS patient recordings needs research ethics approval, Health
   Research Authority approval and the agreement of the trust's information governance team. The recordings stay on
   trust systems.
4. **Pseudonymous identifiers only.** The tool works from a manifest of pseudonymous identifiers. The key that links
   them to people stays with the clinical team.
5. **Recording headers are not trusted.** EEG files often carry a name and date of birth in their header. The tool
   never copies header fields to its outputs.
6. **Analysis is local.** The tool makes no network calls during analysis and has no telemetry.
7. **Research use only.** Outputs describe measurements and group statistics. They carry a research-use-only notice and
   make no statement about any person's diagnosis.
8. **Only results from open data are published.** The [results page](https://jonibach.github.io/fnd-microstates/) is
   built from small summary tables of open recordings, kept in `experiments/feasibility/results`. Nothing derived from
   patient recordings is ever published there or committed here, including summary tables, charts and counts.

## Safeguards in the repository

- `.gitignore` excludes the data folders and every common EEG file type.
- A continuous integration check fails if a file of an EEG type, or a file above a size limit, is added.
- The results page is built by a script that reads only the tables named in rule 8.
- Screenshots in documents are made from open or synthetic data.

## If the tool is ever used to inform care

Software that informs diagnosis is a medical device in UK law. That step would need a regulatory route through the
MHRA, a clinical safety case under the NHS standards DCB0129 and DCB0160, and an assessment against the Digital
Technology Assessment Criteria. None of that is planned for version 1.

## Words

- **Health Research Authority.** The body that approves health research in the NHS in England.
- **Information governance.** The NHS term for the rules and people that control how personal data is handled.
- **MHRA.** The Medicines and Healthcare products Regulatory Agency, which regulates medical devices in the UK.
- **Pseudonymous identifier.** A code that stands in for a person's identity.
