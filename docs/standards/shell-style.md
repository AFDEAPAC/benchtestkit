# Shell Style Standard

Bash is a **secondary** language in BenchtestKit, used only for command
templates and thin wrappers. This standard distills the **Google Shell Style
Guide** plus the project-specific boundary that keeps bash from regrowing into
the mess this rewrite removed.

> Source: <https://google.github.io/styleguide/shellguide.html>. Use
> [ShellCheck](https://www.shellcheck.net/) on every script.

## Project boundary rule (binding)

Bash is allowed to do exactly two things:

1. Build a **command template** (env vars + binary + arguments), and
2. Execute it, writing raw `stdout`/`stderr` to files.

The moment a task involves **parsing output, computing numbers, producing CSV,
or comparing against a baseline**, it MUST be done in Python.

- **Forbidden:** embedding Python in bash via `python3 - <<EOF ...`.
- **Forbidden:** parsing results with `awk`/`sed`/`tr` and emitting structured
  data from bash.
- Prefer a declarative config command template (rendered by Python) for simple
  cases; reserve bash for genuinely complex env/argument matrices.

## When to use shell at all

- Only for small utilities / simple wrappers that mostly call other tools.
- If a script exceeds **100 lines** or needs non-straightforward control flow,
  rewrite it in Python now.

## Basics

- Start executables with `#!/bin/bash`. Set options up front:
  `set -euo pipefail`.
- `.sh` extension (or none for `PATH` executables). Libraries are `.sh` and not
  executable. SUID/SGID forbidden.
- **Indent 2 spaces**, no tabs. Max line length **80**.
- All error messages go to `STDERR`.

## Quoting & variables

- Always quote variables, command substitutions, and strings with spaces/meta
  characters. Prefer `"${var}"` over `"$var"`.
- Use `"$@"` (not `$*`) to forward arguments.
- Use arrays for argument lists: `flags=(--foo --bar=baz); cmd "${flags[@]}"`.
- Use `$(command)`, never backticks.

## Constructs

- Prefer `[[ ... ]]` over `[ ... ]`/`test`. Use `(( ... ))` for arithmetic and
  numeric comparison. Avoid `eval`.
- Avoid piping to `while` (subshell); use process substitution
  `while read -r line; do ...; done < <(cmd)` or `readarray`.
- Check return values via `if ! cmd; then ... >&2; exit 1; fi`; use
  `PIPESTATUS` for pipelines.
- Prefer builtins / parameter expansion over `sed`/`expr` subprocesses.

## Naming & layout

- Functions and variables: `lower_with_under`. Constants/exports:
  `CAPS_WITH_UNDER`, declared at the top, marked `readonly`/`export`.
- Declare function-local vars with `local`; split declaration from a
  command-substitution assignment (so `$?` reflects the command, not `local`).
- A header comment per file; a header comment per non-trivial function
  (`Globals:`, `Arguments:`, `Outputs:`, `Returns:`).
- Use a `main "$@"` function for any script long enough to have other functions.
