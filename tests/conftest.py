"""Shared fixtures: an isolated Git home, and a local "GitHub" made of bare repositories."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest


def git(*args: str | Path, cwd: Path | None = None) -> str:
    """Run git and return its stdout."""
    result = subprocess.run(
        ["git", *map(str, args)], cwd=cwd, capture_output=True, text=True, check=True
    )
    return result.stdout.strip()


GitFn = Callable[..., str]


@pytest.fixture(name="git")
def git_fixture() -> GitFn:
    """The :func:`git` helper, for tests."""
    return git


@pytest.fixture(autouse=True)
def git_home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point HOME and Git's global config at a temporary folder, so tests never touch yours."""
    home = tmp_path / "home"
    home.mkdir()
    for var in ("HOME", "USERPROFILE"):
        monkeypatch.setenv(var, str(home))
    monkeypatch.setenv("XDG_CONFIG_HOME", str(home / ".config"))
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(home / ".gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.delenv("GIT_KIT_DEST", raising=False)
    for var in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
        monkeypatch.setenv(var, "Test")
    for var in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.setenv(var, "test@example.com")
    return home


@pytest.fixture
def remote(tmp_path: Path) -> tuple[str, Path]:
    """A bare repository at ``<host>/owner/demo.git`` with two commits on main.

    Returns the host URL to pass as ``host`` and the bare repository's path.
    """
    host = tmp_path / "host"
    bare = host / "owner" / "demo.git"
    bare.mkdir(parents=True)
    git("init", "--bare", "-b", "main", bare)
    seed = tmp_path / "seed"
    git("clone", bare, seed)
    for name in ("a.txt", "b.txt"):
        (seed / name).write_text(name, encoding="utf-8")
        git("add", name, cwd=seed)
        git("commit", "-m", f"add {name}", cwd=seed)
    git("push", "origin", "main", cwd=seed)
    return host.as_uri(), bare
