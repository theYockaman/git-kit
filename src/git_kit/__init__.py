"""git-kit: clone, pull, push and reset GitHub repositories, and set up Git credentials."""

from .credentials import GitIdentity, configure_git
from .repos import (
    DEFAULT_HOST,
    clean_history,
    default_dest,
    install_repo,
    pull_repo,
    push_repo,
    repo_path,
)
from .runner import CommandError, Runner

__all__ = [
    "DEFAULT_HOST",
    "CommandError",
    "GitIdentity",
    "Runner",
    "clean_history",
    "configure_git",
    "default_dest",
    "install_repo",
    "pull_repo",
    "push_repo",
    "repo_path",
]
