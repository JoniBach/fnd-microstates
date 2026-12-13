import importlib.util
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build_report", ROOT / "tools" / "build_report.py")
build_report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_report)


def test_page_builds_with_the_notice_and_four_charts():
    page = build_report.page()
    assert "Research use only." in page
    assert page.count("<svg") == 4
    assert not re.search(r"\bnan\b", page, flags=re.IGNORECASE)


def test_study_size_matches_the_published_power_calculation():
    assert build_report.per_group(0.62) == 41


def test_page_reads_only_the_tables_kept_for_publication():
    assert build_report.RESULTS == ROOT / "experiments" / "feasibility" / "results"
    assert sorted(p.name for p in build_report.RESULTS.iterdir()) == ["points.csv", "summary.csv"]
