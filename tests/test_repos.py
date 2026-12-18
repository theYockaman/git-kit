import shlex
from collections.abc import Callable
from pathlib import Path

import pytest

from git_kit import (
    Runner,
    clean_history,
    default_dest,
    install_repo,
    pull_repo,
    push_repo,
    repo_path,
)

Git = Callable[..., str]


@pytest.mark.parametrize(
    ("repo", "name"),
    [("demo", "demo"), ("owner/demo", "demo"), ("owner/demo/", "demo"), ("a\\b", "b")],
)
def test_repo_path_uses_the_last_segment(repo: str, name: str) -> None:
    assert repo_path(repo, Path("dest")) == Path("dest") / name


@pytest.mark.parametrize("repo", ["", "/", "..", "a/.."])
def test_repo_path_rejects_non_names(repo: str) -> None:
    with pytest.raises(ValueError, match="Not a repository name"):
        repo_path(repo, Path("dest"))


def test_default_dest_reads_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_KIT_DEST", "/srv/repos")
    assert default_dest() == Path("/srv/repos")


def test_default_dest_without_environment() -> None:
    assert default_dest() in {Path("/opt/github"), Path.home() / "github"}


def quiet() -> Runner:
    return Runner(echo=lambda _line: None)


def test_install_pull_push_and_clean_history(
    remote: tuple[str, Path], tmp_path: Path, git: Git
) -> None:
    host, bare = remote
    dest = tmp_path / "repos"

    clone = install_repo("owner", "demo", dest=dest, runner=quiet(), host=host)
    assert clone == dest / "demo"
    assert (clone / "a.txt").exists()

    (clone / "c.txt").write_text("c", encoding="utf-8")
    git("add", "c.txt", cwd=clone)
    git("commit", "-m", "add c", cwd=clone)
    push_repo("demo", dest=dest, runner=quiet())
    assert git("--git-dir", bare, "log", "--oneline", "main").count("\n") == 2

    other = tmp_path / "other"
    install_repo("owner", "demo", dest=other, runner=quiet(), host=host)
    git("reset", "--hard", "HEAD~2", cwd=other / "demo")
    pull_repo("demo", dest=other, runner=quiet())
    assert (other / "demo" / "c.txt").exists()

    clean_history("demo", dest=dest, runner=quiet(), message="Fresh start")
    log = git("--git-dir", bare, "log", "--format=%s", "main")
    assert log == "Fresh start"
    assert git("ls-tree", "--name-only", "main", cwd=bare).split() == ["a.txt", "b.txt", "c.txt"]


def test_install_needs_owner_and_repo(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="owner"):
        install_repo("", "demo", dest=tmp_path, runner=quiet())


def test_commands_match_the_bash_tool() -> None:
    lines: list[str] = []
    runner = Runner(dry_run=True, echo=lines.append)
    dest = Path("repos")
    target = shlex.quote(str(dest / "demo"))
    install_repo("owner", "demo", dest=dest, runner=runner)
    pull_repo("demo", dest=dest, runner=runner)
    push_repo("demo", dest=dest, runner=runner, branch="dev")
    assert lines[1:] == [
        f"+ git clone https://github.com/owner/demo.git {target}",
        f"+ git -C {target} pull origin main",
        f"+ git -C {target} push origin dev",
    ]


def test_clean_history_steps_with_sudo() -> None:
    lines: list[str] = []
    runner = Runner(dry_run=True, sudo=True, echo=lines.append)
    target = Path("/opt/github") / "demo"
    clean_history("demo", dest=Path("/opt/github"), runner=runner, message="")
    shown = shlex.quote(str(target))
    assert lines == [
        f"+ sudo git config --global --add safe.directory {target.as_posix()}",
        f"+ sudo git -C {shown} checkout main",
        f"+ sudo git -C {shown} checkout --orphan latest_branch",
        f"+ sudo git -C {shown} add -A",
        f"+ sudo git -C {shown} commit -m 'Initial commit (history reset)'",
        f"+ sudo git -C {shown} branch -D main",
        f"+ sudo git -C {shown} branch -m main",
        f"+ sudo git -C {shown} push -f origin main",
    ]
