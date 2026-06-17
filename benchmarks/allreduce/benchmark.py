"""All-reduce collective bandwidth benchmark (RCCL ``all_reduce_perf``)."""

from __future__ import annotations

from benchmarks._collective import CollectiveBenchmark

_NAME = "allreduce"


class AllreduceBenchmark(CollectiveBenchmark):
    """All-reduce bus/algorithm bandwidth across an ``np`` x size sweep."""

    name = _NAME
    description = "RCCL all-reduce bus/algorithm bandwidth (all_reduce_perf)."
    binary = "all_reduce_perf"
