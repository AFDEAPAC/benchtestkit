from __future__ import annotations

from benchmarks._gemm import parse_gemm, parse_gemm_peak

# hipblaslt-bench prints a header row then a data row; only the data row parses.
_PEAK_SAMPLE = """\
#BTK gemm_peak dtype=fp16
transA,transB,M,N,K,...,hipblaslt-Gflops,hipblaslt-GB/s,us
N,N,16384,16384,16384,...,203000.0,1234.5,1604.84
#BTK gemm_peak dtype=fp8 FAIL build
#BTK gemm_peak dtype=int8
transA,transB,M,N,K,...,hipblaslt-Gflops,hipblaslt-GB/s,us
T,N,16384,16384,16384,...,406000.0,2222.2,9209.47
"""

_GEMM_SAMPLE = """\
#BTK gemm dtype=fp16 m=8192 n=12288 k=4096
transA,transB,m,n,k,...,hipblaslt-Gflops,hipblaslt-GB/s,us
N,N,8192,12288,4096,...,79000.0,500.0,4365.4
#BTK gemm dtype=fp16 m=8192 n=4096 k=4096
transA,transB,m,n,k,...,hipblaslt-Gflops,hipblaslt-GB/s,us
N,N,8192,4096,4096,...,102000.0,510.0,1536.74
"""


def test_parse_gemm_peak_per_dtype() -> None:
    records = parse_gemm_peak(_PEAK_SAMPLE, "run1")
    # fp16 and int8 produce 2 records each; fp8 FAILed -> skipped.
    assert {r.variant for r in records} == {"fp16", "int8"}
    fp16_tflops = next(
        r for r in records if r.variant == "fp16" and r.metric == "tflops"
    )
    assert fp16_tflops.value == 203.0
    assert fp16_tflops.unit == "TFLOP/s"
    fp16_latency = next(
        r for r in records if r.variant == "fp16" and r.metric == "latency"
    )
    assert fp16_latency.value == 1604.84
    assert fp16_latency.unit == "us"


def test_parse_gemm_peak_skips_failed_dtype() -> None:
    records = parse_gemm_peak(_PEAK_SAMPLE, "run1")
    assert not any(r.variant == "fp8" for r in records)


def test_parse_gemm_sweep_variant_and_params() -> None:
    records = parse_gemm(_GEMM_SAMPLE, "run1")
    assert all(r.variant == "fp16" for r in records)
    tflops = [r for r in records if r.metric == "tflops"]
    assert {(r.params["m"], r.params["n"], r.params["k"]) for r in tflops} == {
        (8192, 12288, 4096),
        (8192, 4096, 4096),
    }
    first = next(
        r
        for r in records
        if r.metric == "tflops" and r.params["n"] == 12288
    )
    assert first.value == 79.0
    assert first.benchmark == "sustained_gemm"
