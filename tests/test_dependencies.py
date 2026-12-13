"""The analysis libraries the pipeline is built on must import on every supported system."""

import importlib

import pytest


@pytest.mark.parametrize("name", ["mne", "pycrostates", "scipy", "sklearn", "pandas"])
def test_library_imports(name):
    importlib.import_module(name)
