from __future__ import annotations

from benchmarks.hbm_bandwidth.benchmark import parse_hbm
from benchmarks.p2p_bandwidth.benchmark import parse_p2p
from benchmarks.pcie_bandwidth.benchmark import parse_pcie

# TransferBench v1.67 prints results in a Unicode box-drawing table; the value
# of interest is "<x> GB/s (sum)" on each Executor row.
_PCIE_SAMPLE = "\n".join(
    [
        f"  Executor: GPU 0{i} \u2502 {50.0 + i:.3f} GB/s \u2502 "
        f"4.6 ms \u2502 268435456 bytes \u2502  {50.0 + i:.3f} GB/s (sum) "
        for i in range(8)
    ]
    + [
        f"  Executor: GPU 0{i} \u2502 {40.0 + i:.3f} GB/s \u2502 "
        f"4.7 ms \u2502 268435456 bytes \u2502  {40.0 + i:.3f} GB/s (sum) "
        for i in range(8)
    ]
)

# BabelStream 3.4: bandwidth column header is "MB/s".
_HBM_SAMPLE = """\
BabelStream
Running kernels 2000 times
Function    MB/s        Min (MB/s)  Max         Average
Read        3300000.0   600000.0    3300000.0   3100000.0
Write       2700000.0   500000.0    2700000.0   2600000.0
Copy        3500000.0   1100000.0   3500000.0   3400000.0
Mul         3400000.0   1000000.0   3400000.0   3300000.0
Add         3600000.0   1700000.0   3600000.0   3300000.0
Triad       3650000.0   1500000.0   3650000.0   3300000.0
Dot         3700000.0   900000.0    3700000.0   3300000.0
"""

# p2pBandwidthLatencyTest bracketed matrix format. Rows are
# [grp]\t[from]\t[v0]\t[v1]\t[v2]<<<<end>>>>. Only Disabled matrices are emitted.
_P2P_SAMPLE = """\
Unidirectional P2P=Disabled Bandwidth Matrix (GB/s)
   D\\D     0      1      2
[0]\t[0]\t[1400.00]\t[20.00]\t[21.00]<<<<end>>>>
[0]\t[1]\t[22.00]\t[1400.00]\t[23.00]<<<<end>>>>
[0]\t[2]\t[24.00]\t[25.00]\t[1400.00]<<<<end>>>>

Bidirectional P2P=Disabled Bandwidth Matrix (GB/s)
   D\\D     0      1      2
[0]\t[0]\t[1400.00]\t[40.00]\t[41.00]<<<<end>>>>
[0]\t[1]\t[42.00]\t[1400.00]\t[43.00]<<<<end>>>>
[0]\t[2]\t[44.00]\t[45.00]\t[1400.00]<<<<end>>>>
"""


def test_parse_pcie_emits_two_records_per_device() -> None:
    records = parse_pcie(_PCIE_SAMPLE, "run1")
    assert len(records) == 16
    first_h2d = next(r for r in records if r.metric == "h2d_bandwidth")
    assert first_h2d.params == {"device_id": 0}
    assert first_h2d.value == 50.0
    assert first_h2d.unit == "GB/s"
    d2h_dev7 = [r for r in records if r.metric == "d2h_bandwidth"][7]
    assert d2h_dev7.value == 47.0


def test_parse_hbm_one_record_per_kernel() -> None:
    records = parse_hbm(_HBM_SAMPLE, "run1")
    assert {r.params["function"] for r in records} == {
        "Read",
        "Write",
        "Copy",
        "Mul",
        "Add",
        "Triad",
        "Dot",
    }
    copy = next(r for r in records if r.params["function"] == "Copy")
    assert copy.metric == "bandwidth"
    assert copy.value == 3500000.0
    assert copy.unit == "MB/s"


def test_parse_hbm_empty_when_no_table() -> None:
    assert parse_hbm("no table here", "run1") == []


def test_parse_p2p_disabled_matrices_off_diagonal() -> None:
    records = parse_p2p(_P2P_SAMPLE, "run1")
    metrics = {r.metric for r in records}
    assert metrics == {
        "unidirectional_p2p_bw_disable",
        "bidirectional_p2p_bw_disable",
    }
    # 3x3 matrix minus diagonal = 6 pairs per matrix.
    bi_disable = [
        r for r in records if r.metric == "bidirectional_p2p_bw_disable"
    ]
    assert len(bi_disable) == 6
    pair = next(
        r
        for r in records
        if r.metric == "bidirectional_p2p_bw_disable"
        and r.params == {"from_device_id": 1, "to_device_id": 2}
    )
    assert pair.value == 43.0
    assert pair.unit == "GB/s"


def test_parse_p2p_excludes_diagonal() -> None:
    records = parse_p2p(_P2P_SAMPLE, "run1")
    assert not any(
        r.params["from_device_id"] == r.params["to_device_id"] for r in records
    )
