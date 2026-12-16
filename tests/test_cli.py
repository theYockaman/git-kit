import re
import sys
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from git_kit import Runner
from git_kit.cli import main, run, uninstall_command

Git = Callable[..., str]


def dry() -> tuple[Runner, list[str]]:
    lines: list[str] = []
    return Runner(dry_run=True, echo=lines.append), lines


def answers(*replies: str) -> Callable[[str, bool], str]:
    """A prompt that gives these replies in order and records the questions."""
    queue: Iterator[str] = iter(replies)

    def prompt(question: str, secret: bool) -> str:
        asked.append((question, secret))
        return next(queue)

    asked: list[tuple[str, bool]] = []
    prompt.asked = asked  # type: ignore[attr-defined]
    return prompt


@pytest.mark.parametrize("argv", [[], ["-h"], ["--help"], ["pull-repo", "--help"]])
def test_prints_help(argv: list[str]) -> None:
    code, out = run(argv, prompt=None)
    assert code == 0
    assert "Usage: git-kit" in out
    assert "install-repo <owner> <repo>" in out


def test_prints_the_version() -> None:
    code, out = run(["--version"])
    assert code == 0
    assert re.match(r"^\d+\.\d+\.\d+", out)


def test_fails_on_unknown_commands() -> None:
    code, out = run(["nope"], runner=dry()[0])
    assert code == 1
    assert out.startswith("Unknown command: nope")


def test_fails_on_unknown_flags() -> None:
    code, out = run(["--nope"])
    assert code == 1
    assert "--nope" in out


def test_install_repo(tmp_path: Path) -> None:
    runner, lines = dry()
    code, out = run(["install-repo", "owner", "demo", "--dest", str(tmp_path)], runner=runner)
    assert code == 0
    assert out == f"Repository cloned to {tmp_path / 'demo'}"
    assert lines[-1].startswith("+ git clone https://github.com/owner/demo.git ")


@pytest.mark.parametrize(("command", "verb"), [("pull-repo", "pull"), ("push-repo", "push")])
def test_pull_and_push(command: str, verb: str, tmp_path: Path) -> None:
    runner, lines = dry()
    code, _ = run([command, "demo", "--dest", str(tmp_path), "--branch", "dev"], runner=runner)
    assert code == 0
    assert lines[-1].endswith(f"{verb} origin dev")


def test_dest_comes_from_the_environment(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("GIT_KIT_DEST", str(tmp_path))
    code, out = run(["pull-repo", "demo"], runner=dry()[0])
    assert code == 0
    assert str(tmp_path / "demo") in out


def test_missing_arguments_without_a_terminal() -> None:
    code, out = run(["install-repo", "owner"], runner=dry()[0], prompt=None)
    assert code == 1
    assert out.startswith("install-repo: missing repository name.")


def test_missing_arguments_are_asked_for(tmp_path: Path) -> None:
    prompt = answers("demo")
    code, _ = run(["pull-repo", "--dest", str(tmp_path)], runner=dry()[0], prompt=prompt)
    assert code == 0
    assert prompt.asked == [("Repository name", False)]  # type: ignore[attr-defined]


def test_an_empty_answer_counts_as_missing() -> None:
    code, out = run(["pull-repo"], runner=dry()[0], prompt=answers(""))
    assert code == 1
    assert "missing repository name" in out


def test_config_git_asks_for_the_token_secretly(git: Git) -> None:
    prompt = answers("ghp_secret")
    lines: list[str] = []
    runner = Runner(echo=lines.append)
    code, out = run(["config-git", "Ada", "ada@example.com"], runner=runner, prompt=prompt)
    assert code == 0, out
    assert prompt.asked == [("GitHub personal access token", True)]  # type: ignore[attr-defined]
    assert git("config", "--global", "user.name") == "Ada"
    assert not any("ghp_secret" in line for line in lines)


def test_clean_history_needs_confirmation(tmp_path: Path) -> None:
    runner, lines = dry()
    runner.dry_run = False  # a refusal must stop before any command
    code, out = run(["clean-history", "demo", "--dest", str(tmp_path)], runner=runner, prompt=None)
    assert code == 1
    assert "--yes" in out
    assert lines == []


def test_clean_history_declined(tmp_path: Path) -> None:
    runner, lines = dry()
    runner.dry_run = False
    argv = ["clean-history", "demo", "--dest", str(tmp_path)]
    code, _ = run(argv, runner=runner, prompt=answers("n"))
    assert code == 1
    assert lines == []


@pytest.mark.parametrize("flags", [["--yes"], ["-n"]])
def test_clean_history_with_yes_or_dry_run(flags: list[str], tmp_path: Path) -> None:
    runner, lines = dry()
    argv = ["clean-history", "demo", "New start", "--dest", str(tmp_path), *flags]
    code, _ = run(argv, runner=runner, prompt=None)
    assert code == 0
    assert any("commit -m 'New start'" in line for line in lines)
    assert lines[-1].endswith("push -f origin main")


def test_clean_history_confirmed(tmp_path: Path) -> None:
    runner, lines = dry()
    argv = ["clean-history", "demo", "--dest", str(tmp_path)]
    code, _ = run(argv, runner=runner, prompt=answers("y"))
    assert code == 0
    assert len(lines) == 7


def test_failed_commands_return_their_exit_code(tmp_path: Path) -> None:
    code, out = run(["pull-repo", "missing", "--dest", str(tmp_path)], runner=Runner(echo=print))
    assert code != 0
    assert out.startswith("Command failed")


def test_delete_uninstalls() -> None:
    runner, lines = dry()
    code, out = run(["delete"], runner=runner)
    assert code == 0
    assert out == "git-kit uninstalled."
    assert "uninstall" in lines[0]


def test_uninstall_command_for_pip() -> None:
    assert uninstall_command()[:3] == [sys.executable, "-m", "pip"]


def test_uninstall_command_for_uv_tool(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(sys, "prefix", str(tmp_path / "tools" / "git-kit"))
    assert uninstall_command() == ["uv", "tool", "uninstall", "git-kit"]


@pytest.mark.parametrize("argv", [["menu"], ["--whiptail"]])
def test_menu(argv: list[str], tmp_path: Path) -> None:
    runner, lines = dry()
    prompt = answers("9", "2", "demo", "0")
    code, out = run([*argv, "--dest", str(tmp_path)], runner=runner, prompt=prompt)
    assert code == 0
    assert out == "Exiting."
    assert "Invalid option: 9" in lines
    assert any(line.endswith("pull origin main") for line in lines)


def test_menu_needs_a_terminal() -> None:
    code, out = run(["menu"], runner=dry()[0], prompt=None)
    assert code == 1
    assert "needs a terminal" in out


def test_menu_ends_after_delete() -> None:
    runner, _ = dry()
    assert run(["menu"], runner=runner, prompt=answers("6")) == (0, "")


def test_main_prints_to_stdout_or_stderr(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--help"]) == 0
    assert main(["--nope"]) == 1
    captured = capsys.readouterr()
    assert captured.out.startswith("git-kit - ")
    assert "--nope" in captured.err
