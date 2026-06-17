# peak_gemm

## What this benchmark measures

It measures peak GEMM (matrix-multiply) throughput per data type, using a single
fixed peak-shaped problem per dtype. `hipblaslt-bench` exhaustively searches all
solutions for that shape and reports the best one; the plugin records the
achieved throughput (TFLOP/s) and latency (us) per dtype. This reflects the
upper bound of the GPU's matrix-multiply rate for each precision.

Note: the exhaustive solution search is intentional and can make a single dtype
run take a long time (it may exceed the harness's per-benchmark time cap).

## Details

- **Tool:** `hipblaslt-bench` (system tool), driven by the thin
  `run_gemm_peak.sh` (one command per dtype).
- **Parameters:** `variant` = dtype (fp16/bf16/fp64/fp8/fp32/int8/tf32); each
  dtype has a fixed M/N/K in the shell template.
- **Metrics:** `tflops` (TFLOP/s) and `latency` (us).
- **Regression:** higher-is-better, tolerance 0.95 on `tflops`.

## Configuration (config.yaml)

`run()` invokes `run_gemm_peak.sh` directly and reads **no** command keys from
`config.yaml`; the dtype set, per-dtype M/N/K shapes, device (`--device 7`),
and iteration counts all live in that shell script. So `config.yaml` only holds
identity and tolerances.

- **`name`** — plugin identity (`peak_gemm`). Do not change.
- **`regression.tolerances.tflops`** — the gated metric, default `0.95`
  (higher-is-better). `latency` is recorded but not gated; add a `latency`
  entry (factor > 1) to gate it too.

To change which dtypes run, their shapes, or the target device, edit
`run_gemm_peak.sh` (the `datatypes` array, the `build_cmd` cases, and
`base_args`) — not this file.
