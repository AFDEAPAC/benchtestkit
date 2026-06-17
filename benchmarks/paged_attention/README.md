# paged_attention

## What this benchmark measures

It times the **decode-phase paged-attention kernel latency** (microseconds) - it
does not run a full model. For each parameter point, a single query token per
sequence (`batch x num_query_heads x head_size`) attends over a paged KV cache
of length `context_len`, laid out in fixed-size blocks and indexed by a block
table. The kernel is run for a warmup phase then a timed phase, and the workload
prints `Kernel running time: X us`. It covers grouped/multi-query attention
(`num_query_heads` vs `num_kv_heads`) at fixed `block_size=16`,
`context_len=8192`, `head_size=128`, dtype `half`, query length 1.

## Why aiter is the default backend

The kernel under test is aiter's. ROCm vLLM's "custom paged attention" delegates
to aiter (`aiter.paged_attention_rocm`; aiter ships a vLLM-compatible wrapper in
`aiter/paged_attn.py`). Targeting aiter directly measures the same kernel while
avoiding ROCm vLLM's many branches and unstable internal API - the ROCm vLLM
fork even reports a placeholder `__version__` (e.g. `0.1.dev1`) that breaks the
workload's version-gated imports. aiter is a single AMD-owned library with a
coherent API, so it is far more stable to depend on.

vLLM remains available as an opt-in backend: set `backend: vllm` in
`config.yaml` (or pass `--backend vllm` to the workload) and install the ROCm
vLLM fork manually in the environment.

## Details

- **Backends:** `aiter` (default) or `vllm` (opt-in). Selected via `backend` in
  `config.yaml`.
- **Tool:** `python3` running the vendored `benchmark_paged_attention.py`
  (requires `torch` plus `aiter` for the default backend, or `vllm` for the vLLM
  backend).
- **Parameters:** 14 points varying `batch_size`, `q_head`, `kv_head`; fixed
  `block_size=16`, `context_len=8192`, `head_size=128`, query length 1 (see
  `config.yaml`).
- **Metric:** `latency` (us).
- **Regression:** lower-is-better, tolerance 1.05.

## Configuration (config.yaml)

`run()` runs the workload once per `parameters` entry, with the fixed
dimensions applied to every point.

- **`name`** — plugin identity (`paged_attention`). Do not change.
- **`backend`** — `aiter` (default) or `vllm`. Selecting `vllm` makes the
  plugin pass `--custom-paged-attn` and requires a manual ROCm vLLM install
  (see above). Switch by editing this key or passing `--backend` to the
  workload directly.
- **`command.script`** — the vendored workload, resolved next to this plugin.
  Default `benchmark_paged_attention.py`.
- **`block_size`** — paged KV-cache block size in tokens. Default `16`.
- **`context_len`** — KV-cache length (tokens) each query attends over. Default
  `8192`.
- **`head_size`** — per-head dimension. Default `128`. These three are fixed
  across every parameter point.
- **`parameters`** — the parameter matrix: a list of
  `{batch_size, q_head, kv_head}` points, one workload run (and one `latency`
  record) each. `q_head > kv_head` exercises grouped/multi-query attention. Add
  or remove entries to change the matrix.
- **`regression.tolerances.latency`** — pass/fail factor, default `1.05`
  (lower-is-better: a latency above `baseline * 1.05` fails). Lower toward
  `1.0` to tighten, raise to loosen.
