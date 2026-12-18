import shlex
import sys
from pathlib import Path

import pytest

from git_kit import CommandError, Runner


def make(**kwargs: bool) -> tuple[Runner, list[str]]:
    lines: list[str] = []
    return Runner(echo=lines.append, **kwargs), lines


def test_dry_run_echoes_and_does_not_run(tmp_path: Path) -> None:
    runner, lines = make(dry_run=True)
    marker = tmp_path / "made"
    runner.run([sys.executable, "-c", f"open({str(marker)!r}, 'w')"])
    assert not marker.exists()
    assert lines[0].startswith("+ ")


def test_runs_commands(tmp_path: Path) -> None:
    runner, lines = make()
    marker = tmp_path / "made"
    runner.run([sys.executable, "-c", f"open({str(marker)!r}, 'w')"])
    assert marker.exists()
    assert len(lines) == 1


def test_raises_on_failure() -> None:
    runner, _ = make()
    with pytest.raises(CommandError, match="exit code 3") as info:
        runner.run([sys.executable, "-c", "raise SystemExit(3)"])
    assert info.value.returncode == 3


def test_sends_stdin(tmp_path: Path) -> None:
    runner, _ = make()
    out = tmp_path / "out"
    code = f"import sys; open({str(out)!r}, 'w').write(sys.stdin.read())"
    runner.run([sys.executable, "-c", code], stdin="hello")
    assert out.read_text() == "hello"


def test_masks_secrets() -> None:
    runner, lines = make(dry_run=True)
    runner.run(["tool", "--token", "s3cret"], secrets=["s3cret", ""])
    assert lines == ["+ tool --token ****"]


@pytest.mark.parametrize(
    ("sudo", "asked", "expected"),
    [
        (True, True, "+ sudo git status"),
        (True, False, "+ git status"),
        (False, True, "+ git status"),
    ],
)
def test_sudo_prefix(sudo: bool, asked: bool, expected: str) -> None:
    runner, lines = make(dry_run=True, sudo=sudo)
    runner.run(["git", "status"], sudo=asked)
    assert lines == [expected]


def test_capture_runs_even_in_dry_run() -> None:
    runner, lines = make(dry_run=True)
    assert runner.capture([sys.executable, "-c", "print('hi')"]) == (0, "hi")
    assert lines == []


def test_mkdir(tmp_path: Path) -> None:
    runner, lines = make()
    target = tmp_path / "a" / "b"
    runner.mkdir(target)
    assert target.is_dir()
    assert lines[0].startswith("+ mkdir -p")


def test_mkdir_dry_run(tmp_path: Path) -> None:
    runner, _ = make(dry_run=True)
    runner.mkdir(tmp_path / "x")
    assert not (tmp_path / "x").exists()


def test_mkdir_with_sudo(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SUDO_USER", raising=False)
    monkeypatch.setenv("USER", "ada")
    runner, lines = make(dry_run=True, sudo=True)
    target = Path("/opt/github")
    runner.mkdir(target)
    shown = shlex.quote(str(target))
    assert lines == [f"+ sudo mkdir -p {shown}", f"+ sudo chown ada:ada {shown}"]


def test_say() -> None:
    runner, lines = make()
    runner.say("hello")
    assert lines == ["hello"]
