"""Domain models for benchmark results and run metadata.

These are the only structures permitted to cross architectural boundaries
(see ``docs/standards/architecture.md``). They carry data, not I/O behaviour;
serialization to CSV/JSON belongs to the ``benchtestkit.io`` layer.

The field layout mirrors the canonical contract in
``docs/standards/result-schema.md``.
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class ResultRecord(BaseModel):
    """A single measurement: one parameter point for one metric.

    Maps directly to one row of the canonical tidy result CSV.

    Attributes:
        run_id: Identifier linking this record back to the run metadata.
        benchmark: Benchmark name, e.g. ``"gemm"``.
        variant: Sub-configuration such as a data type; empty when unused.
        params: Workload parameters; serialised to the ``params_json`` column.
        metric: Measured quantity, e.g. ``"latency"``.
        value: Numeric measurement.
        unit: Unit of ``value``, e.g. ``"us"``.
    """

    run_id: str
    benchmark: str
    variant: str = ""
    params: dict[str, Any] = Field(default_factory=dict)
    metric: str
    value: float
    unit: str


class RunMetadata(BaseModel):
    """Run-level context shared by every benchmark in one invocation.

    Serialised to ``runs/<run_id>/run.json``.

    Attributes:
        run_id: UTC-timestamp identifier of the run, e.g. ``20260617T021800Z``.
        timestamp: ISO-8601 UTC start time.
        benchtestkit_version: Version of this harness.
        image: ROCm container image under test, if known.
        rocm_version: Detected ROCm version, if known.
        gpu: GPU model/identifier, if known.
        host: Host identifier, if known.
        git_sha: Git revision of the harness, if available.
        benchmarks: Benchmark names selected for this run.
        regression_backend: Active backend (``none`` / ``local`` / ``kish``).
    """

    run_id: str
    timestamp: str
    benchtestkit_version: str
    image: str | None = None
    rocm_version: str | None = None
    gpu: str | None = None
    host: str | None = None
    git_sha: str | None = None
    benchmarks: list[str] = Field(default_factory=list)
    regression_backend: str = "none"


class BenchmarkMetadata(BaseModel):
    """Per-benchmark context for reproducibility.

    Serialised to ``runs/<run_id>/<benchmark>/meta.json``.

    Attributes:
        benchmark: Benchmark name.
        variants: Variants produced by this benchmark.
        command: The exact command executed.
        env: Relevant environment variables applied to the command.
        parameter_source: Config path / matrix used to drive the run.
        tool_versions: Versions of external tools used (e.g. hipblaslt-bench).
        status: ``ok`` or ``failed``.
        exit_code: Process exit code of the workload.
    """

    benchmark: str
    variants: list[str] = Field(default_factory=list)
    command: str = ""
    env: dict[str, str] = Field(default_factory=dict)
    parameter_source: str | None = None
    tool_versions: dict[str, str] = Field(default_factory=dict)
    status: str = "ok"
    exit_code: int = 0
