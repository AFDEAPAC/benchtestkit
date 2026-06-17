# Result Schema & Output Standard

This is the canonical contract for what a benchmark produces. It is binding for
the core, every plugin, and any consumer (local regression or an external data
platform such as Kish). Output is **CSV only** — `xlsx` is not produced.

## Principles

- **Logs are not results.** A program's `stdout`/`stderr` go to log files;
  structured measurements go to CSV. They are never interleaved.
- **One run directory per invocation.** Everything from a single
  `benchtestkit run` lives under one timestamped directory.
- **Tidy/long is canonical.** The machine-readable result has one measurement
  per row with a uniform column set, so heterogeneous benchmarks share one
  ingestion path and new benchmarks need no schema change.
- **Flattened files.** Each `(benchmark, variant)` writes its own CSV file
  (e.g. one file per GEMM dtype), rather than many sheets/sections in one file.

## Tidy result CSV (canonical)

Columns, in order:

| Column | Type | Description |
| --- | --- | --- |
| `run_id` | str | Links the row back to `run.json`. |
| `benchmark` | str | Benchmark name, e.g. `gemm`. |
| `variant` | str | Sub-configuration, e.g. `fp8`; empty if none. |
| `params_json` | str | JSON object of the workload parameters (e.g. `{"m":4096,"n":4096,"k":4096}`). Uniform across benchmarks. |
| `metric` | str | Measured quantity, e.g. `latency`, `tflops`, `bandwidth`. |
| `value` | float | Numeric measurement. |
| `unit` | str | Unit of `value`, e.g. `us`, `TFLOP/s`, `GB/s`. |

One physical measurement (one parameter point × one metric) is one row. A GEMM
point reporting both TFLOP/s and latency is two rows.

## Wide result CSV (optional, human-facing)

Derived from the same `ResultRecord`s for readability: parameters explode into
columns and each metric becomes its own column. One file per
`(benchmark, variant)`. This is a convenience view only — never a second source
of truth, and never the regression/Kish input.

## Run metadata

`run.json` (run level) and `meta.json` (per benchmark) capture context as JSON
(nested data does not belong in CSV). Required fields:

`run.json`:

- `run_id`, `timestamp` (ISO-8601 UTC)
- `benchtestkit_version`
- environment: `image`, `rocm_version`, `gpu`, `host`
- `git_sha` (of the harness, when available)
- `benchmarks` (the list selected for this run)
- `regression_backend` (`none` / `local` / `kish`)

`meta.json` (per benchmark):

- `benchmark`, `variant`s
- `command` (the exact command executed, for reproducibility)
- `env` (the relevant environment variables applied)
- `parameter_source` (config path / matrix used)
- `tool_versions` (e.g. `hipblaslt-bench`, `TransferBench`)
- `status` (`ok` / `failed`) and `exit_code`

## Run directory layout

```
runs/<run_id>/
  run.json
  <benchmark>/
    stdout.log
    stderr.log
    meta.json
    result.csv               # tidy; or result.<variant>.csv per variant
    result_wide.csv          # optional; or result_wide.<variant>.csv per variant
```

`<run_id>` is a UTC timestamp, e.g. `20260617T021800Z`. The `runs/` directory
is git-ignored.

## Regression input

Both `local` and `kish` backends consume the **tidy result CSV** plus
`meta.json`; they never read the wide CSV. A `local` baseline is a stored tidy
CSV compared by `(benchmark, variant, params_json, metric)` keys with a
per-metric tolerance declared in the benchmark config — never by hard-coded
column index.
