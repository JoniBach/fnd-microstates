# Contributing

## The rule that matters most

This repository is public. Patient data never enters it: no recordings, no identifiers, and no screenshots, logs or
example outputs made from patient data. This covers commits, issues, pull requests and comments. The full rules are in
[data governance](docs/data-governance.md).

Three safeguards back the rule up:

- `.gitignore` excludes the data folders and common EEG file types.
- `tools/check_no_data.py` runs on every push and pull request, and fails if a data file type or any file above 1 MB is
  tracked.
- The pull request template asks you to confirm that no patient data is included.

If patient data is ever committed, tell the repository owner at once. Deleting the file in a later commit does not
remove it from the history.

## Setting up

Python 3.11 or later is needed.

```
python -m pip install -e ".[dev]"
```

## Before opening a pull request

```
ruff check .
ruff format --check .
pytest
python tools/check_no_data.py
```

Keep each pull request to one issue, and target `main`.
