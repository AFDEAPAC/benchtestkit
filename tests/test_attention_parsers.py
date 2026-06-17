from __future__ import annotations

from benchmarks.flash_attention.benchmark import parse_fa
from benchmarks.paged_attention.benchmark import parse_pa

_PA_SAMPLE = """\
#BTK bs=1 qh=16 kvh=16 cl=8192 hs=128 blk=16
Warming up...
Namespace(batch_size=1, context_len=8192, ...)
Kernel running time: 22.307 us
#BTK bs=64 qh=32 kvh=4 cl=8192 hs=128 blk=16
Namespace(batch_size=64, ...)
Kernel running time: 283.276 us
"""

_FA_SAMPLE = """\
Total test configurations: 2
================================================================================
### Flash2 fwd, b:1, h:16/1, s:1024/1024 d:128/128, causal:True, 0.512 ms, 75.20 TFLOPs/s,
### Flash2 fwd, b:8, h:16/16, s:8192/8192 d:128/128, causal:True, 3.084 ms, 89.12 TFLOPs/s,
"""


def test_parse_pa_latency_and_params() -> None:
    records = parse_pa(_PA_SAMPLE, "run1")
    assert len(records) == 2
    first = records[0]
    assert first.metric == "latency"
    assert first.unit == "us"
    assert first.value == 22.307
    assert first.params == {
        "block_size": 16,
        "batch_size": 1,
        "q_length": 1,
        "kv_length": 8192,
        "head_dim": 128,
        "q_head": 16,
        "kv_head": 16,
    }
    assert records[1].params["batch_size"] == 64
    assert records[1].value == 283.276


def test_parse_fa_two_metrics_per_config() -> None:
    records = parse_fa(_FA_SAMPLE, "run1")
    assert len(records) == 4
    metrics = {r.metric for r in records}
    assert metrics == {"runtime", "tflops"}
    tflops = next(
        r
        for r in records
        if r.metric == "tflops" and r.params["seq_len"] == 8192
    )
    assert tflops.value == 89.12
    assert tflops.unit == "TFLOP/s"
    assert tflops.params == {
        "batch_size": 8,
        "seq_len": 8192,
        "head_dim": 128,
        "q_head": 16,
        "kv_head": 16,
    }


def test_parse_fa_runtime_unit_is_ms() -> None:
    records = parse_fa(_FA_SAMPLE, "run1")
    runtime = next(r for r in records if r.metric == "runtime")
    assert runtime.unit == "ms"
    assert runtime.value == 0.512
