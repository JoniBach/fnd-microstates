import pytest

from fnd_microstates import RESEARCH_USE_NOTICE, __version__
from fnd_microstates.cli import main


def test_version_flag_prints_the_version(capsys):
    with pytest.raises(SystemExit) as exit_info:
        main(["--version"])
    assert exit_info.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_help_carries_the_research_use_notice(capsys):
    assert main([]) == 0
    out = " ".join(capsys.readouterr().out.split())
    assert RESEARCH_USE_NOTICE in out
