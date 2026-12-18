---
name: add-cli-command
description: Add a command or option to the package's CLI (src/<package>/cli.py) with help text and tests. Use when changing what the command-line tool does.
argument-hint: '<command and what it does>'
---

# Add a CLI command

Task: $ARGUMENTS

The CLI is a thin layer over the library. Put the real logic in the library (use the `add-api`
skill if it doesn't exist yet), then call it from the CLI.

## Steps

1. **Logic in `run()` in `cli.py` only.** Add a `case "<command>":` branch to the `match`. It
   returns `(code, out)`; it must not `print`, read `sys.argv` or call `sys.exit`. `main()` stays
   as is.
2. **Options**: add them in `_parse()` with `parser.add_argument(...)`. The parser raises
   `_UsageError` instead of exiting, and `run` turns that into `(1, message + HELP)`.
3. **Bad input**: return `(1, "<what was wrong>.\n\n" + HELP)`.
4. **Help text**: add the command and any options to `HELP`, keeping the columns aligned.
5. **Async work**: keep `run` synchronous and call `asyncio.run(...)` inside the branch.
6. **Tests** in `tests/test_cli.py`: success output, exit code, and each error path.
7. **Docs**: add an example to the CLI section of `README.md`, and a line under **Unreleased** in
   `CHANGELOG.md`.

## Verify

Run `uv run scripts/check.py` (it also runs the installed console script with `--version`). Then
try the real command:

```bash
uv run <command-name> <command> <args>
uv run <command-name> --help
```

Show both outputs.
