# Benchmark Verbose / Quiet Progress Output

## 1. Purpose

Give every benchmark a **verbose** and a **silent (quiet)** progress mode,
defaulting to verbose, so a user running `benchtestkit run ...` manually can
tell whether the harness is stuck or working while a long workload executes.

## 2. Source Scope

Consolidated from the AI plan manuscripts under `docs/plans/manuscripts/`:

- `20260618-benchmark-verbose-output.md` — benchmark verbose / quiet progress
  output.

This is the only source manuscript; the plan below is a synthesis of it, not a
concatenation, and introduces no design beyond what that manuscript supports.

## 3. Consolidated Background

A run is silent between its start and the final summary. A workload sweep (the
RCCL `np x size` sweep, the multi-dtype GEMM steps, etc.) can take a long time,
and workload stdout/stderr only land in log files — nothing is surfaced to the
terminal during execution. The user therefore cannot distinguish a hung run
from a working one.

## 4. Confirmed Decisions

- **Verbose is the default**; `quiet` suppresses progress.
- **Terminology**: use *verbose* for the progress narration and *quiet* to turn
  it off. *debug* is reserved for a possible future, deeper level and is
  intentionally not implemented now.
- **Progress goes to stderr** so stdout stays clean for the final summary and
  any piping.
- **Verbosity is a run-level flag** applied uniformly to every benchmark.
- The default reporter everywhere is a no-op, keeping existing callers and tests
  backward compatible.

## 5. Architecture and Design Principles

Respect the Clean Architecture dependency rule (core never imports io/plugins):

- **Core port** — `benchtestkit/core/progress.py`:
  - `Verbosity` enum: `SILENT`, `VERBOSE`.
  - `ProgressReporter` ABC with a single `emit(message: str)` method.
  - `NullProgressReporter`: no-op implementation (silent mode and the default).
- **io adapter** — `benchtestkit/io/progress.py`:
  - `StreamProgressReporter(ProgressReporter)`: writes each message + newline to
    a text stream (default `sys.stderr`) and flushes immediately, so the
    "about to run" line appears before a possibly slow step starts.
  - `make_reporter(verbosity)`: factory returning the right reporter.
- **`RunContext`** (core) gains a `reporter: ProgressReporter` field, defaulting
  to a `NullProgressReporter` (via `default_factory`), so plugins emit progress
  through `context.reporter` without the core importing io.
- **`Runner`** takes an injected `reporter` (default null), emits run- and
  benchmark-level events, and passes the reporter into each `RunContext`.
- **`benchmarks/_lib.run_steps()`** — the single chokepoint all nine plugins
  funnel through — times each step and emits a "before" and a "done" line per
  step.
- **CLI** is the composition root: it parses the flags and builds the concrete
  reporter.

## 6. Functional Scope

In verbose mode the harness narrates which benchmark is running, which
step/command is about to execute, and how long each step took. Example output:

```
starting run <run_id>: 1 benchmark(s): sustained_gemm
[1/1] sustained_gemm: Sustained GEMM throughput ...
  step 1/5: bash .../run_gemm.sh fp16 ...
  step 1/5: done (exit 0) in 12.3s
  ...
[1/1] sustained_gemm: ok — 30 records in 61.2s
```

In quiet mode none of these lines are emitted; only the final summary remains.

## 7. Constraints and Rules

- The core must not depend on the io layer or any plugin; progress is surfaced
  via the `ProgressReporter` port, with the concrete adapter injected at the
  composition root.
- Backward compatibility: the defaulted no-op reporter means existing callers
  and tests that build a `RunContext` or a `Runner` without a reporter stay
  silent and unaffected.
- Progress must be written to stderr, never mixed into stdout.

## 8. Data Model and Format Notes

- Progress is plain text lines (run header, per-benchmark header/footer, and a
  before/done line per step with timing).
- This change does **not** alter the result schema, the CSV output, or the
  `stdout.log` / `stderr.log` log-file behaviour.

## 9. CLI / API / Config Notes

On the `run` subcommand, a mutually exclusive group:

- `--verbose` / `-v` (default)
- `--quiet` / `-q`

Stored as `args.verbosity: Verbosity`. There is no per-benchmark config override
for verbosity.

## 10. Implementation Plan

1. Add `benchtestkit/core/progress.py` with `Verbosity`, `ProgressReporter`, and
   `NullProgressReporter`.
2. Add the `reporter` field (defaulting to `NullProgressReporter`) to
   `RunContext`.
3. Add `benchtestkit/io/progress.py` with `StreamProgressReporter` and
   `make_reporter`.
4. Thread the reporter through `Runner` (constructor injection, run- and
   benchmark-level events, pass into `RunContext`).
5. Emit per-step "before"/"done" lines with timing in
   `benchmarks/_lib.run_steps()`.
6. Add the `--verbose` / `--quiet` flags to the CLI and build the concrete
   reporter at the composition root.
7. Tests: CLI flag defaults/parsing; `run_steps` emits step lines when verbose
   and nothing when silent (captured via a recording reporter).

## 11. Non-goals

- No `debug` level (tee-ing raw workload stdout to the terminal) in this change.
- No per-benchmark verbosity override; the flag is run-level only.
- No change to the result schema, CSV, or log-file behaviour.

## 12. Open Questions

None outstanding from the source manuscript; the terminology, default, output
destination, and scope are all decided.

## 13. Future Work

- A deeper `debug` level that tees raw workload stdout/stderr to the terminal
  and prints the full environment.
- A per-benchmark verbosity override, should uniform run-level control prove
  insufficient.
