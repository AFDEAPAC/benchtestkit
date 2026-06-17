# pcie_bandwidth

## What this benchmark measures

It measures PCIe host-to-device and device-to-host bandwidth for each GPU, using
TransferBench driven by the unidirectional peak config (`pcie_unidi_peak.cfg`).
The config defines a fixed set of single-direction transfers (CPU<->GPU) per
GPU; TransferBench reports the achieved bandwidth (GB/s) for each, and the plugin
records one host-to-device and one device-to-host value per device.

## Details

- **Tool:** `TransferBench` (built from the ROCm/TransferBench submodule; see
  `vendor/README.md`).
- **Parameters:** `device_id` (0-7); the transfer set is fixed by the config.
- **Metrics:** `h2d_bandwidth`, `d2h_bandwidth` (GB/s).
- **Regression:** higher-is-better, tolerance 0.95 on both metrics.

## Configuration (config.yaml)

The plugin's `run()` reads the following keys; everything else (the actual
transfer set) is fixed by the TransferBench `.cfg`.

- **`name`** — plugin identity (`pcie_bandwidth`). Must match the benchmark
  class; do not change.
- **`command.template`** — command line assembled from `{binary}` and `{cfg}`.
  Default `"{binary} {cfg}"`. Rarely needs changing.
- **`command.binary`** — fallback TransferBench executable. Default
  `TransferBench`. Used only when the vendored build
  (`vendor/TransferBench/build/TransferBench`) is missing; when present, that
  build is used regardless of this value.
- **`command.cfg`** — TransferBench config file, resolved next to this plugin.
  Default `pcie_unidi_peak.cfg`. To change which transfers run (directions,
  sizes, GPU set), edit that `.cfg` or point this key at a different one.
- **`regression.tolerances.h2d_bandwidth` / `.d2h_bandwidth`** — pass/fail
  factors. Both default `0.95` (higher-is-better: a value below
  `baseline * 0.95` fails). Raise toward `1.0` to tighten, lower to loosen.
  Remove a metric to record it without gating.
