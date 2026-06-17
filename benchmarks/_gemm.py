"""Shared hipblaslt-bench parsing for the GEMM benchmarks.

Both GEMM benchmarks drive ``hipblaslt-bench`` from a thin shell that emits a
``#BTK`` marker line per measurement followed by the tool's raw CSV output. The
parsers here turn that into tidy records: GFLOP/s is converted to TFLOP/s and
the latency (microseconds) is carried through. The leading underscore keeps this
module out of plugin discovery.
"""

from __future__ import annotations

import re

from benchtestkit.core.result import ResultRecord

_PEAK_MARKER = re.compile(r"#BTK gemm_peak dtype=(\w+)")
_SHAPE_MARKER = re.compile(r"#BTK gemm dtype=(\w+) m=(\d+) n=(\d+) k=(\d+)")


def _hipblaslt_fields(line: str) -> tuple[float, float] | None:
    """Extract ``(gflops, latency_us)`` from a hipblaslt-bench CSV data line.

    hipblaslt-bench prints a header row (non-numeric trailing fields) and a data
    row; only the latter parses. GFLOP/s is the third-from-last field and the
    latency the last, matching the legacy report logic.

    Args:
        line: A single output line.

    Returns:
        ``(gflops, latency_us)`` if the line is a data row, else ``None``.
    """
    parts = [part.strip() for part in line.split(",")]
    if len(parts) < 3:
        return None
    try:
        return float(parts[-3]), float(parts[-1])
    except ValueError:
        return None


def _records_for(
    run_id: str,
    benchmark: str,
    variant: str,
    params: dict[str, int],
    gflops: float,
    latency_us: float,
) -> list[ResultRecord]:
    """Build the tflops and latency records for one measurement.

    Args:
        run_id: The current run id.
        benchmark: The benchmark name.
        variant: The dtype variant.
        params: The shape parameters (empty for fixed-shape peak runs).
        gflops: Measured GFLOP/s.
        latency_us: Measured latency in microseconds.

    Returns:
        A tflops record and a latency record.
    """
    return [
        ResultRecord(
            run_id=run_id,
            benchmark=benchmark,
            variant=variant,
            params=params,
            metric="tflops",
            value=round(gflops / 1000, 3),
            unit="TFLOP/s",
        ),
        ResultRecord(
            run_id=run_id,
            benchmark=benchmark,
            variant=variant,
            params=params,
            metric="latency",
            value=latency_us,
            unit="us",
        ),
    ]


def parse_gemm_peak(text: str, run_id: str) -> list[ResultRecord]:
    """Parse peak-GEMM output into per-dtype tflops/latency records.

    Args:
        text: Combined stdout with ``#BTK gemm_peak`` markers.
        run_id: The current run id.

    Returns:
        Two records (tflops, latency) per dtype that produced a data row.
    """
    records: list[ResultRecord] = []
    pending: str | None = None
    for line in text.splitlines():
        marker = _PEAK_MARKER.match(line.strip())
        if marker:
            pending = None if "FAIL" in line else marker.group(1)
            continue
        if pending is None:
            continue
        fields = _hipblaslt_fields(line)
        if fields is None:
            continue
        records.extend(
            _records_for(run_id, "peak_gemm", pending, {}, *fields)
        )
        pending = None
    return records


def parse_gemm(text: str, run_id: str) -> list[ResultRecord]:
    """Parse GEMM sweep output into per-(dtype, shape) tflops/latency records.

    Args:
        text: Combined stdout with ``#BTK gemm`` markers.
        run_id: The current run id.

    Returns:
        Two records (tflops, latency) per measured shape, variant = dtype.
    """
    records: list[ResultRecord] = []
    pending: dict[str, int] | None = None
    variant = ""
    for line in text.splitlines():
        marker = _SHAPE_MARKER.match(line.strip())
        if marker:
            variant = marker.group(1)
            pending = {
                "m": int(marker.group(2)),
                "n": int(marker.group(3)),
                "k": int(marker.group(4)),
            }
            continue
        if pending is None:
            continue
        fields = _hipblaslt_fields(line)
        if fields is None:
            continue
        records.extend(
            _records_for(
                run_id, "sustained_gemm", variant, dict(pending), *fields
            )
        )
        pending = None
    return records
