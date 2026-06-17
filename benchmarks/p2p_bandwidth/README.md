# p2p_bandwidth

## What this benchmark measures

It measures GPU-to-GPU (peer-to-peer) copy bandwidth between every ordered pair
of GPUs, with P2P access disabled and enabled, in both unidirectional and
bidirectional modes. The test is run once normally and once with `--bi`,
producing GB/s bandwidth matrices; the plugin records one value per ordered
`(from, to)` pair per matrix (the diagonal is excluded). This shows how well
GPUs can exchange data directly over the interconnect.

## Details

- **Tool:** `p2pBandwidthLatencyTest` (built from
  `vendor/p2pBandwidthLatencyTest`). Run once normally and once with `--bi`.
- **Parameters:** `from_device_id`, `to_device_id` (diagonal excluded).
- **Metrics:** `unidirectional_p2p_bw_disable`, `unidirectional_p2p_bw_enable`,
  `bidirectional_p2p_bw_disable`, `bidirectional_p2p_bw_enable` (GB/s). Note:
  some builds emit only the Disabled matrices.
- **Regression:** higher-is-better, tolerance 0.95 on
  `bidirectional_p2p_bw_enable` (others recorded but not gated).

## Configuration (config.yaml)

`run()` reads just one command key — the matrices, GPU set, and the
unidirectional + `--bi` passes are all fixed by the tool.

- **`name`** — plugin identity (`p2p_bandwidth`). Do not change.
- **`command.binary`** — the `p2pBandwidthLatencyTest` executable. Default
  `p2pBandwidthLatencyTest` (on `PATH`). Set to an absolute path to use a
  specific build.
- **`regression.tolerances.bidirectional_p2p_bw_enable`** — the only gated
  metric, default `0.95` (higher-is-better). To also gate the other matrices,
  add entries such as `unidirectional_p2p_bw_enable: 0.95`; remove a metric to
  record it without gating.
