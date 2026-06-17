# allreduce

## What this benchmark measures

It measures RCCL all-reduce collective bandwidth across a sweep of process counts
and message sizes. For each `(np, size)` point, `mpirun` launches RCCL's
`all_reduce_perf` (half precision) across `np` GPUs; the plugin records the
reported algorithm and bus bandwidths (GB/s). This reflects multi-GPU collective
communication performance for the all-reduce pattern used in distributed
training/inference.

## Details

- **Tools:** `mpirun` and `all_reduce_perf` (ships with ROCm/RCCL).
- **Parameters:** `np` (2/4/8) x `size` (128 MiB - 8 GiB), half precision; see
  `config.yaml`.
- **Metrics:** `out_of_place_busbw`, `out_of_place_algbw`, `in_place_busbw`
  (GB/s).
- **Regression:** higher-is-better, tolerance 0.95 on `out_of_place_busbw`.

## Configuration (config.yaml)

`run()` sweeps the cartesian product `np_values` x `sizes`, one `mpirun` per
point, rendering `command.template`.

- **`name`** — plugin identity (`allreduce`). Do not change.
- **`command.template`** — the per-point `mpirun` command line. Placeholders
  `{np}`, `{binary}`, `{size}` are filled automatically. Edit the flags to
  change binding (`--bind-to`), datatype (`-d half`), or the op factor (`-f`).
- **`command.binary`** — the RCCL perf binary. Default `all_reduce_perf`.
- **`np_values`** — list of process (GPU) counts to sweep. Default `[2, 4, 8]`.
  Add/remove entries to widen or shrink the sweep (e.g. `[8]` for one point).
- **`sizes`** — list of message sizes in **bytes**, swept against every `np`.
  Default 128 MiB → 8 GiB. Add/remove entries to change the size sweep.
- **`regression.tolerances.out_of_place_busbw`** — the gated metric, default
  `0.95` (higher-is-better). Add `out_of_place_algbw` / `in_place_busbw` entries
  to also gate those; remove a metric to record it without gating.
