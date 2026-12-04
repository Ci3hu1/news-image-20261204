import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_main(*args, cwd=None):
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cmd = [sys.executable, os.path.join(repo, "main.py")] + list(args)
    return subprocess.run(cmd, capture_output=True, text=True, cwd=cwd or repo)


def test_check_passes(tmp_path):
    result = run_main("--check")
    assert result.returncode == 0, result.stderr
    assert result.stdout.startswith("ok: entry.png 1024x1024")


def test_two_runs_byte_identical(tmp_path):
    first = tmp_path / "first.png"
    second = tmp_path / "second.png"
    r1 = run_main("--output", str(first))
    r2 = run_main("--output", str(second))
    assert r1.returncode == 0, r1.stderr
    assert r2.returncode == 0, r2.stderr
    assert first.read_bytes() == second.read_bytes()
    assert len(first.read_bytes()) <= 1024 * 1024


def test_output_is_whole_png(tmp_path):
    out = tmp_path / "out.png"
    result = run_main("--output", str(out))
    assert result.returncode == 0, result.stderr
    data = out.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n"
    # IEND chunk present: a whole PNG, not a truncation
    assert data[-12:] == b"\x00\x00\x00\x00IEND\xaeB`\x82"
