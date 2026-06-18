"""The run orchestration use case.

Selects benchmarks, drives each through ``build -> run -> parse``, applies the
configured regression backend, and reports the outcome. It depends only on
abstractions (the registry and the ``RegressionBackend`` port); concrete I/O and
backends are injected at the composition root (the CLI), so the dependency rule
holds.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from benchtestkit.core.benchmark import RunContext
from benchtestkit.core.progress import (
    NullProgressReporter,
    ProgressReporter,
)
from benchtestkit.core.registry import BenchmarkRegistry
from benchtestkit.core.result import (
    BenchmarkMetadata,
    ResultRecord,
    RunMetadata,
)
from benchtestkit.core.writer import ResultWriter
from benchtestkit.regression.base import RegressionBackend, RegressionOutcome

RegressionResolver = Callable[[str], RegressionBackend]
"""Resolves the regression backend to apply for a given benchmark name.

A resolver is used (rather than a single backend) because the ``local`` backend
needs a per-benchmark baseline and tolerances, while ``none``/``kish`` ignore
the name. The composition root (CLI) builds it so config/baseline loading stays
out of this use-case layer.
"""


@dataclass(frozen=True)
class BenchmarkRunResult:
    """The outcome of a single benchmark within a run.

    Attributes:
        benchmark: The benchmark name.
        records: The tidy result records produced.
        metadata: The per-benchmark metadata.
        regression: The regression outcome, if a backend ran.
    """

    benchmark: str
    records: list[ResultRecord]
    metadata: BenchmarkMetadata
    regression: RegressionOutcome | None = None


@dataclass(frozen=True)
class RunResult:
    """The outcome of one ``run`` invocation across all selected benchmarks.

    Attributes:
        metadata: The run-level metadata.
        benchmarks: Per-benchmark results, in execution order.
    """

    metadata: RunMetadata
    benchmarks: list[BenchmarkRunResult] = field(default_factory=list)


class Runner:
    """Coordinates execution of a selected set of benchmarks."""

    def __init__(
        self,
        registry: BenchmarkRegistry,
        writer: ResultWriter,
        regression: RegressionResolver,
        metadata: RunMetadata,
        configs: Mapping[str, Mapping[str, Any]] | None = None,
        reporter: ProgressReporter | None = None,
    ) -> None:
        """Initialise the runner.

        Args:
            registry: The populated benchmark registry.
            writer: The result-writer port used to persist outputs.
            regression: Resolver for the regression backend per benchmark.
            metadata: Run-level metadata; its ``run_id`` ties everything
                together.
            configs: Resolved configuration per benchmark name.
            reporter: Sink for progress narration; defaults to a no-op reporter
                so a run stays silent unless a verbose reporter is injected.
        """
        self._registry = registry
        self._writer = writer
        self._regression = regression
        self._metadata = metadata
        self._configs = dict(configs or {})
        self._reporter = reporter or NullProgressReporter()

    def run(self, names: Sequence[str]) -> RunResult:
        """Run the named benchmarks and return the aggregated result.

        Each benchmark is driven through ``build -> run -> parse``; its outputs
        are persisted via the writer port and compared by the resolved
        regression backend. A failure in one benchmark is captured as a failed
        result so the rest of the run proceeds.

        Args:
            names: Benchmark names to run, in order.

        Returns:
            The aggregated run result.

        Raises:
            KeyError: If a requested benchmark is not registered.
        """
        self._metadata.benchmarks = list(names)
        total = len(names)
        self._reporter.emit(
            f"starting run {self._metadata.run_id}: "
            f"{total} benchmark(s): {', '.join(names)}"
        )
        results: list[BenchmarkRunResult] = []
        for position, name in enumerate(names, start=1):
            results.append(self._run_one(name, position, total))
        self._writer.write_run(self._metadata)
        return RunResult(metadata=self._metadata, benchmarks=results)

    def _run_one(
        self,
        name: str,
        position: int,
        total: int,
    ) -> BenchmarkRunResult:
        """Execute a single benchmark, capturing any failure.

        Args:
            name: The benchmark name (must be registered).
            position: 1-based index of this benchmark within the run.
            total: Total number of benchmarks in the run.

        Returns:
            The per-benchmark result.
        """
        benchmark = self._registry.get(name)
        self._reporter.emit(
            f"[{position}/{total}] {name}: {benchmark.description}"
        )
        output_dir = self._writer.prepare_benchmark_dir(name)
        context = RunContext(
            run_id=self._metadata.run_id,
            output_dir=output_dir,
            config=self._configs.get(name, {}),
            reporter=self._reporter,
        )
        records: list[ResultRecord] = []
        command = ""
        exit_code = 0
        status = "ok"
        started = time.monotonic()
        try:
            benchmark.build(context)
            raw = benchmark.run(context)
            command = raw.command
            exit_code = raw.exit_code
            records = benchmark.parse(raw, context)
            if exit_code != 0:
                status = "failed"
        except Exception as exc:  # noqa: BLE001
            status = "failed"
            command = command or f"<error: {exc}>"

        metadata = BenchmarkMetadata(
            benchmark=name,
            variants=sorted({r.variant for r in records if r.variant}),
            command=command,
            parameter_source=str(self._configs.get(name, {}).get("name", name)),
            status=status,
            exit_code=exit_code,
        )
        elapsed = time.monotonic() - started
        self._reporter.emit(
            f"[{position}/{total}] {name}: {status} "
            f"({len(records)} records) in {elapsed:.1f}s"
        )
        self._writer.write_benchmark(metadata, records)
        outcome = self._regression(name).compare(records)
        return BenchmarkRunResult(
            benchmark=name,
            records=records,
            metadata=metadata,
            regression=outcome,
        )
