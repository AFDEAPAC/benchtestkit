# Python Style Standard

Python is the primary language of BenchtestKit. This standard is a distillation
of the **Google Python Style Guide**, keeping the rules that drive day-to-day
judgment. It is self-contained for open-source use.

> Source: <https://google.github.io/styleguide/pyguide.html>. Formatting is
> enforced by `ruff` (see `pyproject.toml`); this document covers the judgment
> calls a formatter cannot make.

## Baseline

- **Python 3.10+.** Use modern syntax (`X | None`, builtin generics
  `list[int]`, `tuple[int, ...]`).
- **Line length 80**, **indent 4 spaces**, never tabs. No backslash line
  continuation — rely on implicit joining inside `()`/`[]`/`{}`.
- One statement per line. No semicolons.
- Run `ruff` and `mypy` before committing.

## Imports

- Import **modules and packages**, not individual classes/functions — except
  `typing` and `collections.abc` symbols, which are imported directly.
- Always use the full package path; no relative imports.
- Group: `__future__`, stdlib, third-party, then first-party; sort
  lexicographically within a group.

## Types

- Annotate all public APIs and any non-obvious code. New code should type-check
  under `mypy --strict`.
- Prefer abstract containers in signatures (`collections.abc.Sequence`,
  `Mapping`) over concrete (`list`, `dict`); prefer builtins (`tuple`) over
  `typing.Tuple`.
- Use `X | None`, not `Optional`; never rely on implicit `a: str = None`.
- Add spaces around `=` only for a parameter that has both an annotation and a
  default: `def f(a: int = 0)`.

## Functions, exceptions, state

- Keep functions small and focused; reconsider any function over ~40 lines.
- Raise specific built-in exceptions for violated preconditions (`ValueError`,
  etc.). Do **not** use `assert` for runtime validation (it can be stripped);
  `assert` is fine in tests.
- Never use bare `except:` or catch `Exception` without re-raising or being a
  deliberate isolation point. Keep `try` blocks minimal; use `finally`/`with`
  for cleanup.
- No mutable default arguments. No mutable global state (module constants in
  `CAPS_WITH_UNDER` are encouraged).
- Explicitly close files/resources; prefer `with`.

## Naming

`module_name`, `package_name`, `ClassName`, `ExceptionName` (ends in `Error`),
`function_name`, `GLOBAL_CONSTANT_NAME`, `local_var_name`,
`function_parameter_name`. A single leading `_` marks module/class internals.
No dashes in module names; files end in `.py`.

## Docstrings (Google convention)

- Triple-double-quote `"""`. A summary line (<= 80 chars) ending in `.`, then a
  blank line, then details.
- Mandatory for any public, nontrivial, or non-obvious function/class/module.
  A reader should be able to call the function without reading its body.
- Sections: `Args:`, `Returns:` (or `Yields:`), `Raises:`. Document public
  class attributes under `Attributes:`.
- Test functions/modules do not require docstrings that add no information.

## Comments

Comments explain **intent**, not mechanics. Never narrate what the code does.
The full content rule is binding: see
[`comment-content-rule.md`](comment-content-rule.md).

`TODO` format: `# TODO: <link/ref> - <explanation>.`

## Strings & logging

- Use f-strings / `%` / `.format()`; do not build messages with `+`. Don't
  accumulate strings with `+=` in a loop — collect into a list and `''.join`.
- For `logging`, pass a literal pattern string plus args
  (`logging.info('x=%s', x)`), not a pre-rendered f-string.

## Program structure

- Put runnable logic in `main()` and guard with `if __name__ == '__main__':`.
- Use `#!/usr/bin/env python3` only on files meant to be executed directly.

## Parting rule

**Be consistent** with surrounding code; let consistency converge toward this
standard over time rather than freezing an older local style.
