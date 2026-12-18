# git-kit

Clone, pull, push and reset the history of GitHub repositories kept in one folder, and set up Git's
name, email and GitHub token, from one command. Python, standard library only; runs on Linux,
macOS and Windows. It replaces the old Bash `git-utility`, with the same commands.

## Install

```bash
uv tool install git+https://github.com/theYockaman/git-kit
# or
pipx install git+https://github.com/theYockaman/git-kit
```

Needs Git on the `PATH` and Python 3.11 or later. `git-kit delete` uninstalls it again.

## Usage

```bash
git-kit --help
git-kit install-repo theYockaman git-kit     # clone into the repos folder
git-kit pull-repo git-kit                    # pull origin main
git-kit push-repo git-kit                    # push origin main
git-kit config-git "Ada Lovelace" ada@example.com   # asks for the token without echoing it
git-kit clean-history git-kit "Fresh start"  # one commit, force-pushed; asks first
git-kit menu                                 # pick a command from a menu
git-kit delete                               # uninstall git-kit
```

| Command                                | What it does                                                   |
| -------------------------------------- | -------------------------------------------------------------- |
| `install-repo <owner> <repo>`          | `git clone https://github.com/<owner>/<repo>.git` into the folder |
| `pull-repo <repo>`                     | `git pull origin <branch>`                                     |
| `push-repo <repo>`                     | `git push origin <branch>`                                     |
| `config-git [username] [email] [pat]`  | Set `user.name` / `user.email` and store the token for github.com |
| `clean-history <repo> [message]`       | Replace the branch's history with one commit and force-push it |
| `delete`                               | Uninstall git-kit (`uv tool uninstall` or `pip uninstall`)     |
| `menu` (or `--whiptail`)               | Interactive menu of the commands above                         |

Missing arguments are asked for when you run it in a terminal; in a script they are an error.

| Option           | Meaning                                                                   |
| ---------------- | ------------------------------------------------------------------------- |
| `--dest DIR`     | Repos folder. Default: `$GIT_KIT_DEST`, else `/opt/github`, or `~/github` on Windows |
| `--branch NAME`  | Branch for pull, push and clean-history (default `main`)                  |
| `--sudo`         | Run git in the repos folder with `sudo`, for a root-owned `/opt/github`   |
| `-n, --dry-run`  | Print the commands without running them                                   |
| `-y, --yes`      | Don't ask before `clean-history`                                          |

Every command is printed as `+ <command>` before it runs. Tokens never appear on a command line or
in that output: `config-git` hands the token to Git's credential helper on standard input. If no
helper is set it sets `store`, which keeps the token unencrypted in `~/.git-credentials`; set
`credential.helper` to `manager` or `osxkeychain` first to keep it in the system's secure store.

### As a library

```python
from pathlib import Path

from git_kit import Runner, install_repo, pull_repo

runner = Runner(dry_run=True)  # print the commands only
install_repo("theYockaman", "git-kit", dest=Path("~/github").expanduser(), runner=runner)
pull_repo("git-kit", dest=Path("~/github").expanduser(), runner=runner)
```

## Backup integration

On a server that uses the nas-utility backup system, repositories cloned into `/opt/github` can be
backed up like any other folder: add the path to `/etc/backup_dirs.list`.

```bash
echo "/opt/github/my-repo" | sudo tee -a /etc/backup_dirs.list
```

## Development

Needs [uv](https://docs.astral.sh/uv/). It installs the right Python (pinned in `.python-version`)
on first use.

```bash
uv sync                    # create .venv with the package and dev tools
uv run scripts/check.py    # format, lint, types, tests, build, then install the wheel and use it
```

| Command                   | What it does                                                        |
| ------------------------- | ------------------------------------------------------------------- |
| `uv run pytest`           | Run tests and doctests (`--cov` for a coverage report)              |
| `uv run mypy`             | Type-check (strict)                                                 |
| `uv run ruff check .`     | Lint (`--fix` to auto-fix)                                          |
| `uv run ruff format .`    | Format (`--check` to only check)                                    |
| `uv build`                | Build the wheel and sdist into `dist/`                              |
| `uv run scripts/check.py` | Everything above, then install the wheel in a fresh venv and use it |
| `uv run git-kit --help`   | Try the CLI from your checkout                                      |

The tests run real Git against bare repositories in a temporary folder, with `HOME` and Git's
global config pointed there, so they never touch your repositories or settings.

## Project layout

```
src/git_kit/
  __init__.py       main import: git_kit
  repos.py          install_repo, pull_repo, push_repo, clean_history
  credentials.py    configure_git: identity and GitHub token
  runner.py         Runner: echoes and runs commands, or only echoes them (dry run)
  cli.py            CLI: run() holds the logic, main() is the console script
  __main__.py       python -m git_kit
  py.typed          tells type checkers the package ships types
tests/              pytest tests, one file per module
scripts/check.py    runs every check and smoke-tests the built wheel
pyproject.toml      metadata, dependencies and tool settings (Ruff, mypy, pytest, coverage)
uv.lock             locked dev tool versions; commit it
.github/            Dependabot, PR template, issue templates
AGENTS.md           conventions for AI coding agents
CLAUDE.md           Claude Code entry point (imports AGENTS.md)
.claude/skills/     Claude Code skills: add-api, add-cli-command, release
TEMPLATE_VERSION    the package-template version this package started from
```

## Releasing

You publish releases from your own machine. There is no release workflow.

1. Once: make a PyPI API token and set it as `UV_PUBLISH_TOKEN` (or pass `--token` to
   `uv publish`).
2. Move the **Unreleased** entries in `CHANGELOG.md` under the new version and today's date.
3. `uv version --bump patch` (or `minor` / `major`), commit, then `git tag "v$(uv version --short)"`.
4. `uv run scripts/check.py`. It rebuilds `dist/` from the tagged version and tests the wheel.
5. `uv publish`. A PyPI version can never be uploaded twice.
6. `git push --follow-tags`, then `gh release create vX.Y.Z dist/* --notes "<the changelog section>"`.

In Claude Code, `/release patch` walks through this and asks before publishing.

## License

[MIT](LICENSE)
