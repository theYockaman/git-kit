"""The ``git-kit`` command line tool.

All logic lives in :func:`run`, which returns ``(exit_code, output)`` and never prints or exits
itself (the git commands it starts write to the terminal as usual). :func:`main` is the
console-script entry point that wires it to the shell.
"""

from __future__ import annotations

import argparse
import getpass
import sys
from collections.abc import Callable, Sequence
from importlib.metadata import version
from pathlib import Path
from typing import NoReturn

from .credentials import GitIdentity, configure_git
from .repos import clean_history, default_dest, install_repo, pull_repo, push_repo
from .runner import CommandError, Runner

__all__ = ["Prompt", "main", "run"]

DIST_NAME = "git-kit"

#: Asks the user for a value: ``prompt(question, secret)`` returns the answer.
Prompt = Callable[[str, bool], str]

HELP = f"""{DIST_NAME} - clone, pull, push and reset GitHub repositories, and set up Git

Usage: {DIST_NAME} [options] <command> [args]

Commands:
  install-repo <owner> <repo>          Clone a GitHub repository into the repos folder
  pull-repo <repo>                     Pull the latest changes
  push-repo <repo>                     Push local commits
  config-git [username] [email] [pat]  Set Git's name and email and store a GitHub token
  clean-history <repo> [message]       Replace the history with one commit and force-push
  delete                               Uninstall git-kit
  menu                                 Pick a command from a menu

Missing arguments are asked for when run in a terminal.

Options:
  --dest DIR       Repos folder (default: $GIT_KIT_DEST, else /opt/github, or ~/github on Windows)
  --branch NAME    Branch for pull, push and clean-history (default: main)
  --sudo           Run git in the repos folder with sudo (for a root-owned /opt/github)
  -n, --dry-run    Show the commands without running them
  -y, --yes        Don't ask before clean-history
  --whiptail       Same as the menu command (the old Bash tool's flag)
  -h, --help       Show this help
  -v, --version    Show the version

Examples:
  {DIST_NAME} install-repo theYockaman git-kit
  {DIST_NAME} pull-repo git-kit
  {DIST_NAME} config-git "Ada Lovelace" ada@example.com
  {DIST_NAME} clean-history git-kit "Fresh start" --dry-run
"""

MENU = [
    ("install-repo", "Install a repository"),
    ("pull-repo", "Pull a repository"),
    ("push-repo", "Push a repository"),
    ("config-git", "Configure Git"),
    ("clean-history", "Clean a repository's history"),
    ("delete", "Uninstall git-kit"),
]


class _UsageError(Exception):
    pass


class _Parser(argparse.ArgumentParser):
    """An ArgumentParser that raises instead of printing and exiting."""

    def error(self, message: str) -> NoReturn:
        raise _UsageError(message)


def _parse(argv: Sequence[str]) -> argparse.Namespace:
    parser = _Parser(prog=DIST_NAME, add_help=False)
    parser.add_argument("-h", "--help", action="store_true")
    parser.add_argument("-v", "--version", action="store_true")
    parser.add_argument("-n", "--dry-run", action="store_true")
    parser.add_argument("-y", "--yes", action="store_true")
    parser.add_argument("--sudo", action="store_true")
    parser.add_argument("--whiptail", action="store_true")
    parser.add_argument("--dest", type=Path)
    parser.add_argument("--branch", default="main")
    parser.add_argument("command", nargs="?")
    parser.add_argument("args", nargs="*")
    return parser.parse_intermixed_args(argv)


def terminal_prompt(question: str, secret: bool) -> str:
    """Ask on the terminal; secret answers aren't echoed."""
    if secret:
        return getpass.getpass(f"{question}: ").strip()
    return input(f"{question}: ").strip()


def _default_prompt() -> Prompt | None:
    return terminal_prompt if sys.stdin.isatty() else None


class _MissingError(Exception):
    pass


def _arg(
    args: list[str], index: int, question: str, prompt: Prompt | None, *, secret: bool = False
) -> str:
    if index < len(args) and args[index]:
        return args[index]
    if prompt is None:
        raise _MissingError(question)
    answer = prompt(question, secret)
    if not answer:
        raise _MissingError(question)
    return answer


def uninstall_command() -> list[str]:
    """The command that removes this installation of git-kit (uv tool or pip)."""
    prefix = Path(sys.prefix)
    if prefix.parent.name == "tools" and prefix.name == DIST_NAME:
        return ["uv", "tool", "uninstall", DIST_NAME]
    return [sys.executable, "-m", "pip", "uninstall", "-y", DIST_NAME]


def _confirm(question: str, prompt: Prompt | None) -> bool:
    if prompt is None:
        return False
    return prompt(f"{question} [y/N]", False).lower() in {"y", "yes"}


def _command(
    command: str,
    args: list[str],
    opts: argparse.Namespace,
    runner: Runner,
    prompt: Prompt | None,
) -> tuple[int, str]:
    dest: Path = opts.dest or default_dest()
    branch: str = opts.branch
    match command:
        case "install-repo":
            owner = _arg(args, 0, "GitHub owner (user or org)", prompt)
            repo = _arg(args, 1, "Repository name", prompt)
            path = install_repo(owner, repo, dest=dest, runner=runner)
            return 0, f"Repository cloned to {path}"
        case "pull-repo":
            path = pull_repo(
                _arg(args, 0, "Repository name", prompt), dest=dest, runner=runner, branch=branch
            )
            return 0, f"Repository pulled at {path}"
        case "push-repo":
            path = push_repo(
                _arg(args, 0, "Repository name", prompt), dest=dest, runner=runner, branch=branch
            )
            return 0, f"Repository pushed at {path}"
        case "config-git":
            identity = GitIdentity(
                username=_arg(args, 0, "Git username", prompt),
                email=_arg(args, 1, "Git email", prompt),
                token=_arg(args, 2, "GitHub personal access token", prompt, secret=True),
            )
            helper = configure_git(identity, runner=runner)
            return 0, f"Git is set up for {identity.username} (credential helper: {helper})."
        case "clean-history":
            repo = _arg(args, 0, "Repository name", prompt)
            message = args[1] if len(args) > 1 else ""
            if not (opts.yes or opts.dry_run) and not _confirm(
                f"Replace the history of {repo} ({branch}) with one commit and force-push it?",
                prompt,
            ):
                return (
                    1,
                    "Not confirmed: clean-history rewrites the remote branch. "
                    "Pass --yes to skip the question.",
                )
            path = clean_history(repo, dest=dest, runner=runner, message=message, branch=branch)
            return 0, f"History of {path} reset to one commit and pushed."
        case "delete":
            runner.run(uninstall_command())
            return 0, f"{DIST_NAME} uninstalled."
        case _:
            return 1, f"Unknown command: {command}\n\n{HELP}"


def _menu(opts: argparse.Namespace, runner: Runner, prompt: Prompt | None) -> tuple[int, str]:
    if prompt is None:
        return 1, "The menu needs a terminal. Run a command instead.\n\n" + HELP
    lines = [f"  {number}. {label}" for number, (_, label) in enumerate(MENU, 1)]
    menu = "\n".join([f"{DIST_NAME}: choose an action", *lines, "  0. Exit"])
    while True:
        runner.say(menu)
        choice = prompt("Choice", False)
        if choice in {"", "0", "q", "exit"}:
            return 0, "Exiting."
        if not choice.isdigit() or not 1 <= int(choice) <= len(MENU):
            runner.say(f"Invalid option: {choice}")
            continue
        code, out = _guarded(MENU[int(choice) - 1][0], [], opts, runner, prompt)
        runner.say(out)
        if MENU[int(choice) - 1][0] == "delete" and code == 0:
            return 0, ""


def _guarded(
    command: str,
    args: list[str],
    opts: argparse.Namespace,
    runner: Runner,
    prompt: Prompt | None,
) -> tuple[int, str]:
    try:
        return _command(command, args, opts, runner, prompt)
    except _MissingError as missing:
        return 1, f"{command}: missing {missing.args[0].lower()}.\n\n{HELP}"
    except ValueError as error:
        return 1, f"{command}: {error}."
    except CommandError as error:
        return error.returncode or 1, str(error)


def run(
    argv: Sequence[str],
    *,
    runner: Runner | None = None,
    prompt: Prompt | None = None,
) -> tuple[int, str]:
    """Run the CLI with ``argv`` (without the program name). Returns ``(exit_code, output)``.

    Args:
        argv: The arguments.
        runner: Runs the git commands. Defaults to a real :class:`Runner` (honouring
            ``--dry-run`` and ``--sudo``).
        prompt: Asks for missing arguments and confirmations. Defaults to the terminal when
            stdin is one, else missing arguments are an error.
    """
    try:
        opts = _parse(argv)
    except _UsageError as error:
        return 1, f"{error}.\n\n{HELP}"

    if opts.version:
        return 0, version(DIST_NAME)
    if opts.help:
        return 0, HELP

    if runner is None:
        runner = Runner(dry_run=opts.dry_run, sudo=opts.sudo)
    if prompt is None:
        prompt = _default_prompt()

    if opts.whiptail or opts.command == "menu":
        return _menu(opts, runner, prompt)
    if opts.command is None:
        return 0, HELP
    return _guarded(opts.command, list(opts.args), opts, runner, prompt)


def main(argv: Sequence[str] | None = None) -> int:
    """Console-script entry point: run the CLI, print its output and return the exit code."""
    code, out = run(sys.argv[1:] if argv is None else argv)
    if out:
        print(out.rstrip(), file=sys.stdout if code == 0 else sys.stderr)
    return code
