# sustained_gemm

## What this benchmark measures

It measures GEMM (matrix-multiply) throughput and latency over a sweep of M/N/K
shapes for each data type. For every dtype, `hipblaslt-bench` times each shape in
`combination.csv` (default-solution timing, not an exhaustive search); the plugin
records throughput (TFLOP/s) and latency (us) per shape, writing one tidy CSV per
dtype. This reflects realistic GEMM performance across the range of shapes seen
in practice, rather than a single peak point.

## Details

- **Tool:** `hipblaslt-bench` (system tool), driven by the thin `run_gemm.sh`
  (one invocation per dtype over `combination.csv`).
- **Parameters:** `variant` = dtype (i8/fp8/fp16/bf16/fp32); `m`, `n`, `k` per
  shape. Optional `flip` swaps M/N for small-batch (M==1) rows.
- **Metrics:** `tflops` (TFLOP/s) and `latency` (us). One tidy CSV per dtype.
- **Regression:** higher-is-better, tolerance 0.95 on `tflops`. The shipped
  baseline covers i8/fp8/fp16/bf16 (no fp32 baseline existed upstream).

## Configuration (config.yaml)

`run()` runs `run_gemm.sh` once per dtype, passing the dtype, the resolved
combination file, and the flip flag. Per-dtype hipblaslt flags, the device
(`HIP_VISIBLE_DEVICES=7`), and iteration counts live in the shell script.

- **`name`** — plugin identity (`sustained_gemm`). Do not change.
- **`dtypes`** — list of data types to sweep, one `run_gemm.sh` invocation and
  one result variant (tidy CSV) each. Default `[i8, fp8, fp16, bf16, fp32]`.
  Only those five values are understood by `run_gemm.sh`; add/remove to change
  the set.
- **`combination_file`** — CSV of `M,N,K` rows (with an `M,N,K` header)
  defining the shape sweep, resolved next to this plugin. Default
  `combination.csv`. Point at another CSV, or edit it, to change the shapes.
- **`flip`** — when `true`, swap M/N for small-batch (`M==1`) rows (legacy
  `-flip` behaviour). Default `false`.
- **`regression.tolerances.tflops`** — the gated metric, default `0.95`
  (higher-is-better). `latency` is recorded but not gated; add a `latency`
  entry (factor > 1) to gate it. The shipped baseline covers i8/fp8/fp16/bf16
  only.
