# PCIE Bandwidth

## Install

```shell
git submodule update --init --recursive
make
```

## Execute

```shell
./transfer_bench.sh
```

> Report will saved to `pcie_bandwidth_report.xlsx`

## Manual commands

```shell
./build/TransferBench pcie_unidi_peak.cfg
./build/TransferBench cmdline 2G "1 9 (N0->G0->C0)"
```

