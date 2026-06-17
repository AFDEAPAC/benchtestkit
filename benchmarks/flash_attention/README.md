# flash_attention

## What this benchmark measures

It measures the forward-pass runtime and achieved throughput of FlashAttention v2
for causal attention. The workload sweeps its own 78-point matrix of
(batch, sequence length, head configuration) and, for each point, times the
forward kernel and converts the FLOPs into throughput; the plugin records the
runtime (ms) and the achieved TFLOP/s per configuration. This reflects attention
kernel performance for prefill-style (full-sequence) attention.

## Details

- **Tool:** `python3` running the vendored `benchmark_flash_attention.py`
  (requires `torch` and `flash_attn` in the environment). The script sweeps its
  own 78-point matrix internally.
- **Parameters:** `batch_size`, `seq_len`, `head_dim`, `q_head`, `kv_head`.
- **Metrics:** `runtime` (ms) and `tflops` (TFLOP/s).
- **Regression:** higher-is-better, tolerance 0.95 on `tflops`. No baseline
  ships yet - see `baseline/README.md`.

## Configuration (config.yaml)

`run()` invokes the workload once; the 78-point matrix is defined inside the
script, so there are no sweep keys to set in `config.yaml`.

- **`name`** — plugin identity (`flash_attention`). Do not change.
- **`command.script`** — the vendored workload, resolved next to this plugin.
  Default `benchmark_flash_attention.py`. To change the swept shapes, edit the
  script itself (the config does not parameterize them).
- **`regression.tolerances.tflops`** — the gated metric, default `0.95`
  (higher-is-better). `runtime` is recorded but not gated; add a `runtime`
  entry (factor > 1, lower-is-better) to gate it too. No baseline ships yet, so
  the gate is inactive until one is added.
