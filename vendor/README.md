# Vendored native components

Native sources without a clean upstream submodule live here, each with a
`provenance.yaml` (see [`provenance.example.yaml`](provenance.example.yaml) and
DESIGN.md section 10). When a suitable upstream is found, promote the component
to a git submodule and drop the vendored copy.

## Vendored now

- `p2pBandwidthLatencyTest/` — HIP port of the CUDA p2p bandwidth/latency
  sample. Built by the `p2p_bandwidth` benchmark.
- `babelstream-hip/` — trimmed HIP backend of BabelStream. Built by the
  `hbm_bandwidth` benchmark (produces `hip-stream`).

## Submodules

- `TransferBench/` — `https://github.com/ROCm/TransferBench.git`, used by the
  `pcie_bandwidth` benchmark. Pinned as a git submodule. Initialise and build it
  on the target host:

  ```
  git submodule update --init vendor/TransferBench
  cmake -S vendor/TransferBench -B vendor/TransferBench/build
  cmake --build vendor/TransferBench/build
  ```

  The `pcie_bandwidth` plugin uses `vendor/TransferBench/build/TransferBench`
  when present, otherwise falls back to `TransferBench` on `PATH`.

## Submodule TODOs

- BabelStream — `https://github.com/UoB-HPC/BabelStream`; the trimmed
  `babelstream-hip/` copy can be promoted to a pinned submodule once the local
  build-flag tuning is upstreamed or captured as a patch.
