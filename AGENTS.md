# Agent notes

Guidance for any AI agent working in this repo: a typed Python package published as `git-kit`
(imported as `git_kit`): a CLI and library that clone, pull, push and reset GitHub repositories
kept in one folder, and set up Git credentials. Standard library only.

## Setup and verification

- [uv](https://docs.astral.sh/uv/) manages Python, the virtual environment and the lockfile.
  Python >= 3.11 (`.python-version` pins the development version). Install with `uv sync`.
- Verify every change with `uv run scripts/check.py` (format, lint, mypy, tests, build, then a
  smoke test of the built wheel in a fresh venv). Don't say a change works until it passes. Run
  `uv run ruff format .` first if only formatting fails.
- Faster loops while working: `uv run pytest`, `uv run mypy`, `uv run ruff check .`. Finish with
  `uv run scripts/check.py`.

## Layout

- `src/git_kit/repos.py`: `install_repo`, `pull_repo`, `push_repo`, `clean_history`. Each takes
  the repos folder (`dest`) and a `Runner`, and runs plain `git` commands through it.
- `src/git_kit/credentials.py`: `configure_git` sets the identity and hands the token to Git's
  credential helper on stdin.
- `src/git_kit/runner.py`: `Runner` echoes each command as `+ <command>`, then runs it, unless
  `dry_run`. `sudo=True` prefixes the commands that ask for it. Secrets are masked in the echo.
- `src/git_kit/cli.py`: all CLI logic in `run(argv, runner=, prompt=) -> (code, out)`. It never
  prints or exits itself (the git commands it starts write to the terminal). `main()` is the
  console script. `__main__.py` lets `python -m git_kit` work.
- `tests/test_<module>.py`: one pytest file per module. `tests/conftest.py` points `HOME` and
  Git's global config at a temp folder and builds bare "remote" repositories there.
- `scripts/check.py`: runs every check, then installs the built wheel as a user would and imports
  each public subpackage and runs each console script.

## Safety

- Every command goes through `Runner`, so `--dry-run` shows exactly what would run. Never call
  `subprocess` directly from the library.
- Tests must never touch the real `HOME`, Git config or network: use the `conftest.py` fixtures
  and local bare repositories.
- Commands that rewrite or delete (`clean-history`, `delete`) ask first unless `--yes`.
- Tokens never go on a command line or into output; pass them on stdin and list them in
  `secrets=` when echoing.

## Code conventions

- Type hints on everything; mypy runs in `--strict` mode over `src`, `tests` and `scripts`.
- Relative imports inside the package (`from .text import slugify`), so renaming the package
  doesn't break them.
- Every public module has an `__all__` listing its public names. A name not in `__all__`, or
  starting with `_`, is private.
- Every public function and class gets a docstring whose first line says what it does (Ruff
  enforces Google-style docstrings). Add an `Example:` section with a doctest for anything
  non-obvious; pytest runs doctests, so they must stay correct.
- Prefer small, pure functions. Use `__slots__` and `_private` attributes in classes. Raise
  `ValueError`/`TypeError` for bad arguments; use `Result` / `try_catch` from
  `utils/result.py` when callers should handle failure without `try`.
- Tests import from the public API (`from git_kit import ...`) unless they test a
  private module, and cover the happy path, edge cases, and error cases. Use
  `pytest.mark.parametrize` for tables of cases.
- Ruff formatting: double quotes, 100-column lines.

## Public API and subpackages

- Public API is what `__init__.py` and `utils/__init__.py` export in `__all__`.
- Adding a subpackage: create `src/git_kit/<name>/__init__.py` with a non-empty
  `__all__`. `scripts/check.py` imports every public subpackage of the built wheel and fails if
  one exports nothing.
- Removing or renaming an export is a breaking change: note it in `CHANGELOG.md` under
  **Unreleased** and plan a major version bump (minor while below 1.0).

## CLI

- Add commands as `case` branches in `run()` in `cli.py` and list them in `HELP`. Return
  `(1, message + HELP)` for bad input; never call `sys.exit` or `print` in `run`.
- `--version` reads the installed version with `importlib.metadata.version`, so it always
  matches `pyproject.toml`.
- The console script is declared in `[project.scripts]` in `pyproject.toml`.

## Dependencies

- Keep `dependencies` in `pyproject.toml` empty unless there is a real need; tools go in the
  `dev` dependency group (`uv add --dev <tool>`). Ask before adding a runtime dependency.
- Prefer the standard library (`argparse`, `pathlib`, `importlib.metadata`, etc.).
- Commit `uv.lock`, and run `uv lock` after editing dependencies (`uv sync --locked` fails
  otherwise).
- mypy is installed from source (`no-binary-package` in `pyproject.toml`) because Windows Smart
  App Control blocks its compiled wheels. Keep it that way.

## Changelog and releases

- User-visible changes get a line under **Unreleased** in `CHANGELOG.md` (Keep a Changelog
  sections: Added, Changed, Fixed, Removed).
- Releases are published locally (there is no release workflow): changelog, `uv version --bump
  <patch|minor|major>`, commit and tag, `uv run scripts/check.py`, `uv publish`,
  `git push --follow-tags`, GitHub release. The `release` skill has the steps. Never publish, tag
  or push without the owner's go-ahead.
