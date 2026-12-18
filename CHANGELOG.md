# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
uses [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- Rebuilt as a Python package on [package-template](https://github.com/theYockaman/package-template)
  0.2.0, replacing the Bash `git-utility`. The command is now `git-kit`, with the same commands
  (`install-repo`, `pull-repo`, `push-repo`, `config-git`, `clean-history`, `delete`) and the
  same default folder (`/opt/github`). It runs on Linux, macOS and Windows.
- `--whiptail` (or `menu`) opens a plain terminal menu instead of a whiptail dialog.
- git runs as your user; pass `--sudo` for a root-owned `/opt/github`, as the Bash tool always did.
- `config-git` asks for the token without echoing it, and stores it with `git credential approve`
  instead of overwriting `~/.git-credentials`.
- `clean-history` asks before force-pushing; pass `--yes` in scripts.
- `delete` uninstalls the package instead of removing `/usr/local/bin/git-utility`.

### Added

- `--dry-run`, `--dest` (or `$GIT_KIT_DEST`) and `--branch`.
- A Python API: `install_repo`, `pull_repo`, `push_repo`, `clean_history`, `configure_git`,
  `Runner`.
- Tests that run real Git against local bare repositories.

### Removed

- The Bash scripts and the `curl | sudo bash` installer (`ubuntu/`). Install with
  `uv tool install git+https://github.com/theYockaman/git-kit`.
