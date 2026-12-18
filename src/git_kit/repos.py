"""Clone, pull, push and reset the history of GitHub repositories kept in one folder."""

from __future__ import annotations

import os
from pathlib import Path, PurePosixPath

from .runner import Runner

__all__ = [
    "DEFAULT_HOST",
    "clean_history",
    "default_dest",
    "install_repo",
    "pull_repo",
    "push_repo",
    "repo_path",
]

DEFAULT_HOST = "https://github.com"


def default_dest() -> Path:
    """Return the folder repositories live in.

    ``$GIT_KIT_DEST`` if set, else ``/opt/github`` (as the old Bash tool used) on Linux and macOS,
    or ``~/github`` on Windows.
    """
    env = os.environ.get("GIT_KIT_DEST")
    if env:
        return Path(env)
    return Path.home() / "github" if os.name == "nt" else Path("/opt/github")


def repo_path(repo: str, dest: Path) -> Path:
    """Return where ``repo`` lives under ``dest``: its last path segment, like ``basename``.

    Example:
        >>> repo_path("theYockaman/git-kit", Path("repos")).as_posix()
        'repos/git-kit'
    """
    name = PurePosixPath(repo.replace("\\", "/").rstrip("/")).name
    if not name or name in {".", ".."}:
        raise ValueError(f"Not a repository name: {repo!r}")
    return dest / name


def _safe_directory(path: Path, runner: Runner) -> None:
    # Repositories made with sudo are owned by root; git refuses to work in them for other
    # users unless they are marked safe. The Bash tool did this before resetting history.
    if runner.sudo:
        runner.run(
            ["git", "config", "--global", "--add", "safe.directory", path.as_posix()], sudo=True
        )


def install_repo(
    owner: str,
    repo: str,
    *,
    dest: Path,
    runner: Runner,
    host: str = DEFAULT_HOST,
) -> Path:
    """Clone ``owner/repo`` over HTTPS into ``dest`` and return the clone's path.

    Git's credential helper supplies the token for private repositories (see
    :func:`git_kit.configure_git`).
    """
    if not owner or not repo:
        raise ValueError("install-repo needs an owner and a repository name")
    target = repo_path(repo, dest)
    runner.mkdir(dest)
    url = f"{host.rstrip('/')}/{owner}/{repo}.git"
    runner.run(["git", "clone", url, target], sudo=True)
    return target


def pull_repo(repo: str, *, dest: Path, runner: Runner, branch: str = "main") -> Path:
    """Pull ``branch`` from ``origin`` into the clone of ``repo`` and return its path."""
    target = repo_path(repo, dest)
    runner.run(["git", "-C", target, "pull", "origin", branch], sudo=True)
    return target


def push_repo(repo: str, *, dest: Path, runner: Runner, branch: str = "main") -> Path:
    """Push ``branch`` of the clone of ``repo`` to ``origin`` and return its path."""
    target = repo_path(repo, dest)
    runner.run(["git", "-C", target, "push", "origin", branch], sudo=True)
    return target


def clean_history(
    repo: str,
    *,
    dest: Path,
    runner: Runner,
    message: str = "Initial commit (history reset)",
    branch: str = "main",
) -> Path:
    """Replace ``branch``'s history with one commit of its current files, then force-push it.

    This rewrites the remote branch: every earlier commit is gone from it. Ask before calling.
    """
    target = repo_path(repo, dest)
    message = message or "Initial commit (history reset)"
    _safe_directory(target, runner)
    for command in (
        ["checkout", branch],
        ["checkout", "--orphan", "latest_branch"],
        ["add", "-A"],
        ["commit", "-m", message],
        ["branch", "-D", branch],
        ["branch", "-m", branch],
        ["push", "-f", "origin", branch],
    ):
        runner.run(["git", "-C", target, *command], sudo=True)
    return target
