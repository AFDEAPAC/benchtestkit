# AGENTS.md

Guidance for AI agents (and human contributors) working in this repository.

## Before doing any development work

If you are going to write or modify code (or other project artifacts), you MUST
read and follow these project standards first:

- **Architecture** - [`docs/standards/architecture.md`](docs/standards/architecture.md):
  the Clean Architecture dependency rule. Dependencies point inward only; the
  core never imports a plugin, a concrete regression backend, or `benchtestkit.io`;
  data crossing boundaries is always a `ResultRecord`; plugins and regression
  backends sit behind abstract ports.
- **Python style** - [`docs/standards/python-style.md`](docs/standards/python-style.md):
  Google Python Style (Python 3.10+, 80-column lines, type hints, Google
  docstrings, specific exceptions, no mutable default values). Validate with
  `ruff` and `mypy --strict`.
- **Shell style** - [`docs/standards/shell-style.md`](docs/standards/shell-style.md):
  Google Shell Style plus the bash boundary - bash only assembles a command and
  runs it, writing raw stdout/stderr to files; parsing, arithmetic, CSV, and
  comparison are always done in Python. Inline `python3 - <<EOF` is forbidden.
- **Comment content** - [`docs/standards/comment-content-rule.md`](docs/standards/comment-content-rule.md):
  a comment must belong to exactly one semantic category (Intent / Rationale /
  Contract / Invariant / Constraint / Risk / Side Effect / Domain Mapping /
  Operational Context) and must not restate code, translate names, or narrate
  control flow. Conversely, *do* add a comment wherever a non-obvious decision,
  constraint, invariant, or risk needs to be recorded so it is not lost.

Read the relevant standard(s) before editing, and keep your changes compliant.

## Additional standards (read when relevant)

- **Result schema** - [`docs/standards/result-schema.md`](docs/standards/result-schema.md):
  the output/result contract (tidy CSV, run-directory layout, metadata). Read
  this when touching results, CSV writers, parsers, regression, or run metadata.
- **Commit messages** - [`docs/standards/conventional-commits.md`](docs/standards/conventional-commits.md):
  Conventional Commits 1.0.0. Commit messages MUST be written in English.

## Project plans

Save project plan manuscripts under `docs/plans/manuscripts/` as
`YYYYMMDD-<short-topic>.md` (see
[`docs/plans/manuscripts/README.md`](docs/plans/manuscripts/README.md)). Create
or update the relevant plan file before implementing.

### Historical plans — do not read by default

`docs/plans/` holds historical, consolidated plans kept only for long-term
reference. Reading them wastes context/tokens and is almost never needed for
development.

- You MUST NOT open, read, search (grep), or glob any file directly under
  `docs/plans/` unless the user's task explicitly asks you to consult a specific
  historical plan.
- This does NOT block the normal plan workflow: you may still create or update
  drafts under `docs/plans/manuscripts/`, and read
  `docs/plans/manuscripts/README.md` when running the plan-consolidation skill.
