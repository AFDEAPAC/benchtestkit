# hbm_bandwidth

## What this benchmark measures

It measures sustained HBM (device-memory) bandwidth via BabelStream's HIP
backend (`hip-stream`). BabelStream runs the classic STREAM kernels
(Copy/Mul/Add/Triad/Dot, plus Read/Write) over a large array many times and
reports the sustained bandwidth (MB/s) of each kernel; the plugin records one
bandwidth value per kernel. This reflects how fast a single GPU can stream data
to/from its own HBM, independent of any compute.

## Details

- **Tool:** `hip-stream` (built from `vendor/babelstream-hip`).
- **Parameters:** `function` (STREAM kernel: Copy/Mul/Add/Triad/Dot/Read/Write);
  the array size (640 MiB), iteration count, and device are fixed in
  `config.yaml`.
- **Metrics:** `bandwidth` (MB/s, i.e. MBytes/sec) per kernel.
- **Regression:** higher-is-better, tolerance 0.95.

## Configuration (config.yaml)

The plugin's `run()` reads these keys (each `command.*` value is substituted
into `command.template`):

- **`name`** — plugin identity (`hbm_bandwidth`). Do not change.
- **`command.template`** — the full `hip-stream` command line, with
  `{device}`, `{iterations}`, `{size}` placeholders. Edit it to add/remove
  flags (for example, drop `--float` to test double precision).
- **`command.device`** — GPU index exposed via `ROCR_VISIBLE_DEVICES`. Default
  `6`. Change to benchmark a different GPU.
- **`command.iterations`** — number of timed STREAM passes. Default `2000`.
  Increase for steadier averages, decrease for a quicker run.
- **`command.size`** — array size in **elements** (default `671088640`,
  i.e. 640 MiB of float). Keep it large enough to exceed cache so the result
  reflects true HBM bandwidth.
- **`regression.tolerances.bandwidth`** — pass/fail factor, default `0.95`
  (higher-is-better). Raise toward `1.0` to tighten, lower to loosen, or remove
  to record without gating.
