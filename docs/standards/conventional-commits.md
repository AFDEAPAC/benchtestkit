# Commit Message Standard

BenchtestKit uses **Conventional Commits 1.0.0**. This produces an explicit,
machine-readable history and maps cleanly onto SemVer.

> Source: <https://www.conventionalcommits.org/en/v1.0.0/>

## Structure

```
<type>[optional scope][!]: <description>

[optional body]

[optional footer(s)]
```

- **type**: a noun describing the change class (see below), followed by an
  optional scope and an optional `!`, then `:` and a space.
- **description**: a short summary in the imperative mood, on the same line.
- **body**: free-form, starting one blank line after the description; explains
  the *why* and context.
- **footers**: `Token: value` lines (e.g. `Refs: #123`), one per line.

## Types

- `feat`: a new feature (corresponds to SemVer MINOR).
- `fix`: a bug fix (corresponds to SemVer PATCH).
- Others (no SemVer bump by themselves): `build`, `chore`, `ci`, `docs`,
  `style`, `refactor`, `perf`, `test`.

## Scope

An optional noun in parentheses describing the affected area, e.g.
`feat(gemm):`, `refactor(core):`, `docs(standards):`. Use the benchmark name or
the core subsystem.

## Breaking changes (SemVer MAJOR)

Indicate either way (both may be used together):

- Append `!` after the type/scope: `feat(core)!: change result schema columns`.
- Add a footer: `BREAKING CHANGE: <what broke and the migration>`.

## Examples

```
feat(gemm): emit per-dtype tidy CSV instead of a single xlsx

refactor(core): move command templates out of run_test.sh into config

fix(regression): compare latency by column name, not hard-coded index

docs(standards): add result schema and run directory layout

feat(io)!: drop xlsx writer

BREAKING CHANGE: reports are now CSV only; consumers reading .xlsx must switch
to runs/<ts>/<benchmark>/result.csv.
```

## Rules

- Commit messages MUST be written in English (type, description, body, and
  footers), regardless of the language used in chat or code review.
- Type and description are required; everything else is optional.
- Keep the description concise and in the imperative ("add", not "added").
- One logical change per commit where practical.
