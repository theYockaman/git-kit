"""Run shell commands, or only show them with ``dry_run``."""

from __future__ import annotations

import os
import shlex
import subprocess
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

__all__ = ["CommandError", "Runner"]


class CommandError(RuntimeError):
    """A command exited with a non-zero status."""

    def __init__(self, command: str, returncode: int) -> None:
        super().__init__(f"Command failed with exit code {returncode}: {command}")
        self.command = command
        self.returncode = returncode


def _stderr(line: str) -> None:
    print(line, file=sys.stderr, flush=True)


class Runner:
    """Runs commands one at a time, echoing each first as ``+ <command>``.

    Args:
        dry_run: Echo each command but don't run it. Read-only queries
            (:meth:`capture`) still run, so the plan matches the machine.
        sudo: Prefix commands that ask for it (``sudo=True``) with ``sudo``.
        echo: Where the ``+ <command>`` lines go. Defaults to stderr.

    Example:
        >>> lines = []
        >>> Runner(dry_run=True, echo=lines.append).run(["git", "status"])
        >>> lines
        ['+ git status']
    """

    __slots__ = ("_echo", "dry_run", "sudo")

    def __init__(
        self,
        *,
        dry_run: bool = False,
        sudo: bool = False,
        echo: Callable[[str], None] = _stderr,
    ) -> None:
        self.dry_run = dry_run
        self.sudo = sudo
        self._echo = echo

    def say(self, message: str) -> None:
        """Show a progress message the same way commands are echoed."""
        self._echo(message)

    def _full(self, command: Sequence[str | Path], sudo: bool) -> list[str]:
        args = [str(part) for part in command]
        return ["sudo", *args] if sudo and self.sudo else args

    def run(
        self,
        command: Sequence[str | Path],
        *,
        sudo: bool = False,
        stdin: str | None = None,
        secrets: Sequence[str] = (),
    ) -> None:
        """Run ``command``, raising :class:`CommandError` if it fails.

        Args:
            command: The program and its arguments.
            sudo: Prefix it with ``sudo`` when the runner was made with ``sudo=True``.
            stdin: Text to send to its standard input.
            secrets: Strings to mask as ``****`` in the echoed line.
        """
        args = self._full(command, sudo)
        shown = shlex.join(args)
        for secret in secrets:
            if secret:
                shown = shown.replace(secret, "****")
        self._echo(f"+ {shown}")
        if self.dry_run:
            return
        result = subprocess.run(args, input=stdin, text=True, check=False)
        if result.returncode != 0:
            raise CommandError(shown, result.returncode)

    def capture(self, command: Sequence[str | Path]) -> tuple[int, str]:
        """Run a read-only query and return ``(exit_code, stdout)``, even in a dry run."""
        result = subprocess.run(
            [str(part) for part in command], capture_output=True, text=True, check=False
        )
        return result.returncode, result.stdout.strip()

    def mkdir(self, path: Path) -> None:
        """Create ``path`` and its parents, with ``sudo mkdir -p`` when the runner uses sudo."""
        if self.sudo:
            self.run(["mkdir", "-p", path], sudo=True)
            user = os.environ.get("SUDO_USER") or os.environ.get("USER")
            if user:
                self.run(["chown", f"{user}:{user}", path], sudo=True)
            return
        self._echo(f"+ mkdir -p {shlex.quote(str(path))}")
        if not self.dry_run:
            path.mkdir(parents=True, exist_ok=True)
