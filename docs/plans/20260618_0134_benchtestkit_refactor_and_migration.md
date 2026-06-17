# BenchtestKit Refactor and Migration — Consolidated Plan

## 1. Purpose

BenchtestKit benchmarks the performance of different ROCm builds (typically a
full container image: ROCm + OS + framework stack). For each build it runs a set
of micro-benchmarks and emits uniform, machine-readable results so builds can be
compared and tracked over time.

This document consolidates the project's planning manuscripts into one long-term
plan: the rewrite of the legacy harness into a maintainable, pluggable,
open-source-ready project; the migration of the legacy benchmarks into that
architecture; and the move of the paged-attention benchmark onto a stable aiter
backend.

## 2. Source Scope

Consolidated from three manuscripts under `docs/plans/manuscripts/`:

- `DESIGN.md` — the authoritative refactoring design (problem analysis, locked
  decisions, target architecture, result contract, staged migration).
- `20260617-migrate-old-benchtestkit.md` — the plan to migrate the entire legacy
  `old/benchtestkit` harness into the new architecture (per-plugin details,
  verification, no-GPU constraints).
- `20260617-paged-attention-aiter-backend.md` — the plan to add aiter/vLLM
  backends to the paged-attention benchmark (default aiter), rename
  `page_attention -> paged_attention`, and make vLLM optional in the image.

## 3. Consolidated Background

The previous harness (`old/benchtestkit`) grew organically and had concrete
problems the rewrite targets:

- The same `run_test.sh` + `gen_report.py` + `regression.py` pipeline was
  hand-coded ~9 times, with copy-pasted regression keyed on hard-coded column
  indices (e.g. `latency_idx = 7`).
- "Fake codegen": Python embedded in bash heredocs (`python3 - <<EOF`) with shell
  variables interpolated into Python — unlintable, untestable.
- stdout/stderr mixed with results (regex-scraped from mixed stdout).
- Throwaway artifacts and dead code committed; xlsx reports.
- Docs out of sync; no description of what each test measures.
- No selective execution and no skip-regression; no dependency/env checks.
- `accuracy_test` is an outlier (vLLM/lm_eval accuracy eval, not a perf
  micro-benchmark).

The rewrite replaces this with one shared pipeline plus a thin per-benchmark
plugin, preserving each measured workload (commands, parameter matrices, env)
verbatim while changing only the surrounding structure.

## 4. Confirmed Decisions

- Primary language: Python for orchestration (parsing, CSV, regression,
  reporting, CLI, env checks) + thin Bash only for command templates. Heavy
  compute stays in vendored C++/HIP binaries; not rewritten.
- Output format: CSV only (`xlsx` dropped). Tidy/long is the canonical schema;
  an optional human-facing wide CSV may be derived.
- Run metadata: JSON sidecars (`run.json` per run, `meta.json` per benchmark).
- Regression: `none` (default) + `local` baseline comparison; schema/interface
  kept ready for an external platform (`kish`) as a future adapter.
- Regression direction without hard-coded indices: per-metric tolerance factor;
  factor < 1 => measured must be `>= baseline * factor` (higher-is-better:
  tflops/bandwidth/busbw, e.g. 0.95); factor > 1 => measured must be
  `<= baseline * factor` (lower-is-better: latency, e.g. 1.05). Keyed on
  `(benchmark, variant, params_json, metric)`.
- Native code: submodule-first when a clean upstream exists (TransferBench,
  BabelStream); otherwise vendored under `vendor/` with `provenance.yaml`;
  system tools validated by `check-env`, not vendored.
- `accuracy_test`: deferred out of this rewrite.
- paged-attention backend: default to aiter (the kernel ROCm vLLM delegates to);
  vLLM is an opt-in backend requiring a manual install. The benchmark is renamed
  `page_attention -> paged_attention`.
- New project location: `tasks/benchtestkit-v2/` (sibling that replaces the old
  harness after migration).

## 5. Architecture and Design Principles

Clean Architecture; source dependencies point inward only (full rule in
`docs/standards/architecture.md`).

- `benchtestkit/` core (knows no specific benchmark): `cli.py`;
  `core/` (`benchmark.py` port, `registry.py` discovery, `runner.py` use case,
  `result.py` domain models, `process.py` subprocess wrapper with stdout/stderr
  to log files, `environment.py` checks); `io/` (`paths.py`, `writers.py`);
  `regression/` (`base.py` port, `local.py`, `kish.py` stub);
  `reporting/report.py`.
- `benchmarks/` one plugin per benchmark (plus an `_example` reference);
  `vendor/` native sources; `configs/`; `docs/standards/`; `tests/`; `runs/`
  (git-ignored).
- Benchmark contract (each plugin): identity (`name`, `description`),
  requirements (`required_tools`, `required_env`), `build()` (optional native
  prep), `run() -> RawOutput` (writes only logs), `parse(raw) -> ResultRecord[]`.
  Parameter matrices and per-metric tolerances come from config, not bash.
- Per-benchmark pipeline: `build() -> run()` (raw stdout/stderr via
  `process.run_command`) `-> parse()` (`ResultRecord[]`) `-> result.csv` (tidy)
  `-> RegressionBackend`, with `meta.json` / `run.json` sidecars.
- Ports: `Benchmark`, `RegressionBackend`, and a result-writer port; concrete
  adapters are injected at the CLI composition root so the core never imports a
  plugin, a concrete backend, or the I/O layer.
- Data crossing boundaries is always a `ResultRecord` — never a DataFrame, CSV
  row, or vendor structure.
- paged-attention dual backend: `config.yaml` `backend: aiter` (default) drives
  the workload via `--backend`; both aiter and vLLM paths print
  `Kernel running time: X us`, so the parser/output contract is backend-agnostic.

## 6. Functional Scope

Nine performance micro-benchmarks are migrated (the `accuracy_test` is deferred):

- pcie_bandwidth — TransferBench unidirectional peak config; per-device
  `h2d_bandwidth` / `d2h_bandwidth` (GB/s).
- hbm_bandwidth — vendored BabelStream-HIP `hip-stream`; per-STREAM-kernel
  sustained `bandwidth` (MB/s).
- p2p_bandwidth — vendored `p2pBandwidthLatencyTest` (run uni + `--bi`);
  per-`(from,to)` GB/s for uni/bi x disabled/enabled.
- allreduce / alltoall — RCCL `all_reduce_perf` / `alltoall_perf` via `mpirun`,
  swept over `np in {2,4,8}` x message sizes; `out_of_place_busbw` + companions
  (GB/s).
- paged_attention (was `pa`) — decode-phase paged-attention kernel latency (us)
  via aiter (default) or vLLM (opt-in); 14-point matrix.
- flash_attention (was `fa`) — flash-attn v2 forward `runtime` (ms) + `tflops`;
  78-point matrix swept inside the workload.
- peak GEMM / sustained GEMM — `hipblaslt-bench`; peak = fixed peak shape per
  dtype (exhaustive solution search), sustained = M/N/K sweep per dtype from
  `combination.csv`; `tflops` + `latency`, one tidy CSV per dtype variant.

The CLI exposes `list`, `run <names...>`, `run --all [--regression none|local]`,
and `check-env [<names...>]`.

## 7. Constraints and Rules

- Command-template boundary: bash only assembles a command and runs it, writing
  raw stdout/stderr to files; parsing, arithmetic, CSV, and comparison are always
  Python. Inline `python3 - <<EOF` is forbidden. Simple cases use declarative
  config; complex env/arg matrices may use a thin `.sh`.
- Logs are never mixed with results: `stdout.log` / `stderr.log` separate from
  the structured `result.csv`.
- Workload scripts (`benchmark_flash_attention.py`,
  `benchmark_paged_attention.py`, thin gemm `.sh`) are invoked via subprocess,
  never imported, so heavy GPU deps (torch / vllm / flash_attn / aiter) stay out
  of the harness's install dependencies.
- Project standards live self-contained under `docs/standards/` (architecture,
  Python style, Shell style + bash boundary, comment-content rule, conventional
  commits, result schema), surfaced as thin `.cursor/rules/*.mdc`.
- Measured workloads (commands, parameter matrices, env) are preserved verbatim.

## 8. Data Model and Format Notes

- Canonical result: tidy/long CSV, one row per (parameter point, metric), with a
  uniform column set; one file per `(benchmark, variant)` (e.g. one file per GEMM
  dtype). Optional wide CSV is a human view only and is never the regression
  input.
- Run layout: `runs/<run_id>/<benchmark>/` holds `stdout.log`, `stderr.log`,
  `meta.json`, and `result.csv`; `run.json` at the run root. `runs/` is
  git-ignored.
- `local` regression compares the tidy result against a stored baseline tidy CSV
  keyed by `(benchmark, variant, params_json, metric)` with the per-metric
  tolerance factor (never by hard-coded column index). Baselines and tolerances
  are resolved per benchmark from the plugin dir
  (`benchmarks/<name>/baseline/baseline.csv` + `config.yaml`).

## 9. CLI / API / Config Notes

- `benchtestkit list` — benchmarks + one-line descriptions.
- `benchtestkit run <names...>` — selective run.
- `benchtestkit run --all [--regression none|local]`.
- `benchtestkit check-env [<names...>]` — verify required tools / GPU / vendored
  binaries / submodules before running.
- Per-plugin `config.yaml` holds the parameter matrix and per-metric tolerances;
  for paged_attention it also holds `backend: aiter|vllm` (default aiter; vLLM
  requires a manual install and adds `--custom-paged-attn`).

## 10. Implementation Plan

Staged migration that preserves identical output:

1. Freeze a baseline: run each current test once and archive its output as the
   "must match after refactor" reference. (No-GPU environments cannot do this;
   verify instead via parser unit tests on captured sample outputs.)
2. Build the core skeleton: interfaces, tidy schema, run directory, stdout
   separation, CLI shell — no benchmark logic yet.
3. Migrate plugins one by one, validating each against step 1. Start simplest
   (pcie / hbm), finish most complex (gemm). Each plugin gets `__init__.py`,
   `benchmark.py`, `config.yaml`, tidy `baseline/baseline.csv`, README, and a
   parser unit test.
4. Converge regression (`none` / `local`; define the `kish` stub).
5. Clean up dead code and committed artifacts; fix READMEs; tighten
   `.gitignore`.
6. Document each plugin: what it measures, metrics, parameter matrix,
   dependencies.
7. paged_attention backend track: add the dual-backend workload (`--backend`,
   default aiter), rename `page_attention -> paged_attention`, make vLLM optional
   in the image, and re-test.

Verification: `ruff`, `mypy --strict`, `pytest` (parser tests on captured sample
outputs); CLI smoke (`list`, `check-env`, `run --all --regression none`); on real
hardware, a fresh container build and the benchmark suite (with a per-test time
cap; peak GEMM's exhaustive solution search may exceed it by design).

Artifacts NOT migrated: `*.xlsx`, inline heredocs (re-expressed as Python
parsers), large committed outputs (`gemm-perf.txt`, `test_hbm_bw.txt`, full
`BabelStream/` tree, `results/`, `workloads/`), runtime `*.log`, legacy duplicate
scripts, stale READMEs, and `accuracy_test`.

## 11. Non-goals

- Rewriting the native micro-benchmarks themselves (they are wrapped, not
  reimplemented).
- Implementing the external data-platform (`kish`) regression backend now
  (interface/stub only).
- Migrating `accuracy_test` (correctness eval; deferred to its own track).
- Switching the orchestration language to Go/Rust (the pain was discipline, not
  the language).
- Producing `xlsx` output.

## 12. Open Questions

- Whether to delete `old/benchtestkit/` after migration (currently untracked) —
  proposed as a final optional step.
- Benchmark naming normalization: the design tree used `gemm` / `gemm_peak` /
  `allreduce` / `alltoall`, while the migration plan used `_test`-suffixed names
  (`gemm_test`, `gemm_peak_test`, `allreduce_test`, `alltoall_test`) and `pa` /
  `fa`. `pa -> paged_attention` is confirmed; the final canonical names for the
  GEMM and collective plugins should be settled and applied consistently.
- `pyproject.toml`: drop `openpyxl` (CSV-only); decide whether GPU workload deps
  are optional extras (they are not core deps).
- flash-attn provenance vs the image: if removing the vLLM build also removes
  `flash_attn`, an explicit install must be added so `flash_attention` still
  runs.
- aiter API stability: `create_kv_caches_with_random` signature may differ across
  builds (fall back to an inlined builder); `paged_attention_rocm` expects
  `k_scale`/`v_scale` and a `partition_size` (256) set explicitly.
- The legacy `fa` baseline is stale/mismatched and was not shipped; a baseline
  needs regeneration on target hardware (and aiter-backend paged_attention
  results differ from the old vLLM baseline).

## 13. Future Work

- Implement the `kish` external-platform regression backend as a new adapter
  (no change to results or plugins).
- Promote vendored components to pinned git submodules once a clean upstream is
  available (e.g. wire TransferBench / BabelStream submodules; the
  `p2pBandwidthLatencyTest` and BabelStream-HIP sources are vendored with
  provenance for now).
- Optionally add an `accuracy_test` track with its own dedicated design.
- Regenerate baselines on representative hardware (especially `flash_attention`
  and the aiter-backend `paged_attention`).
