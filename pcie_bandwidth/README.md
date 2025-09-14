# PCIE Bandwidth

## Install

```shell
git submodule update --init --recursive
mkdir -p TransferBench/build
cd TransferBench/build
CXX=/opt/rocm/bin/hipcc cmake -DGPU_TARGETS=gfx942 ..
make -j
```

## Execute

```shell
./transfer_bench.sh
```

> Report will saved to `pcie_bandwidth_report.xlsx`

## Manual commands

```shell
cd TransferBench/build
./TransferBench pcie_unidi_peak.cfg 
./TransferBench cmdline 2G "1 9 (N0->G0->C0)"
```

