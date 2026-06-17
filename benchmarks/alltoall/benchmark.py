"""All-to-all collective bandwidth benchmark (RCCL ``alltoall_perf``)."""

from __future__ import annotations

from benchmarks._collective import CollectiveBenchmark

_NAME = "alltoall"


class AlltoallBenchmark(CollectiveBenchmark):
    """All-to-all bus/algorithm bandwidth across an ``np`` x size sweep."""

    name = _NAME
    description = "RCCL all-to-all bus/algorithm bandwidth (alltoall_perf)."
    binary = "alltoall_perf"
