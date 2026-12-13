import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("check_no_data", ROOT / "tools" / "check_no_data.py")
check_no_data = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_no_data)


def test_ordinary_files_pass(tmp_path):
    (tmp_path / "notes.md").write_text("hello")
    assert check_no_data.problems([Path("notes.md")], tmp_path) == []


def test_eeg_file_types_fail_whatever_their_case(tmp_path):
    names = ["rec.edf", "REC.EDF", "sub/rec.vhdr", "rec.fif.gz", "table.xlsx"]
    found = check_no_data.problems([Path(n) for n in names], tmp_path)
    assert len(found) == len(names)


def test_large_files_fail(tmp_path):
    (tmp_path / "big.txt").write_bytes(b"0" * (check_no_data.MAX_BYTES + 1))
    found = check_no_data.problems([Path("big.txt")], tmp_path)
    assert len(found) == 1 and "larger" in found[0]


def test_this_repository_is_clean():
    assert check_no_data.problems(check_no_data.tracked_files(ROOT), ROOT) == []
