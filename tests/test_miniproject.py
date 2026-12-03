import os
import subprocess
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(cwd, *args):
    env = dict(os.environ)
    env["PYTHONPATH"] = PROJECT_ROOT
    return subprocess.run(
        [sys.executable, "-m", "minigit.cli", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
    )


def head_hash(tmp_path):
    with open(tmp_path / ".minigit" / "refs" / "heads" / "master") as f:
        return f.read().strip()


def test_init_creates_structure(tmp_path):
    assert run(tmp_path, "init").returncode == 0
    assert (tmp_path / ".minigit" / "objects").is_dir()
    assert (tmp_path / ".minigit" / "refs" / "heads").is_dir()
    assert (tmp_path / ".minigit" / "HEAD").is_file()


def test_init_twice_fails(tmp_path):
    run(tmp_path, "init")
    assert run(tmp_path, "init").returncode == 1


def test_add_and_commit(tmp_path):
    run(tmp_path, "init")
    (tmp_path / "a.txt").write_text("hello")
    assert run(tmp_path, "add", "a.txt").returncode == 0
    assert run(tmp_path, "commit", "-m", "first").returncode == 0
    assert (tmp_path / ".minigit" / "refs" / "heads" / "master").exists()


def test_commit_without_add_fails(tmp_path):
    run(tmp_path, "init")
    assert run(tmp_path, "commit", "-m", "x").returncode == 1


def test_empty_commit_rejected(tmp_path):
    run(tmp_path, "init")
    (tmp_path / "a.txt").write_text("hello")
    run(tmp_path, "add", "a.txt")
    run(tmp_path, "commit", "-m", "first")
    assert run(tmp_path, "commit", "-m", "again").returncode == 1


def test_log_order(tmp_path):
    run(tmp_path, "init")
    (tmp_path / "a.txt").write_text("v1")
    run(tmp_path, "add", "a.txt")
    run(tmp_path, "commit", "-m", "first")
    (tmp_path / "a.txt").write_text("v2")
    run(tmp_path, "add", "a.txt")
    run(tmp_path, "commit", "-m", "second")
    out = run(tmp_path, "log").stdout
    assert out.index("second") < out.index("first")


def test_status_untracked(tmp_path):
    run(tmp_path, "init")
    (tmp_path / "new.txt").write_text("x")
    out = run(tmp_path, "status").stdout
    assert "new.txt" in out.split("untracked:")[1]


def test_checkout_restores_old_content(tmp_path):
    run(tmp_path, "init")
    (tmp_path / "a.txt").write_text("v1")
    run(tmp_path, "add", "a.txt")
    run(tmp_path, "commit", "-m", "first")
    first = head_hash(tmp_path)
    (tmp_path / "a.txt").write_text("v2")
    run(tmp_path, "add", "a.txt")
    run(tmp_path, "commit", "-m", "second")
    assert run(tmp_path, "checkout", first).returncode == 0
    assert (tmp_path / "a.txt").read_text() == "v1"