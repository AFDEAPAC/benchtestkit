"""The ``ResultWriter`` port.

The runner (use case) must persist logs, results, and metadata, but persistence
is an outer-layer detail. It therefore depends on this abstract port; the
concrete filesystem implementation lives in ``benchtestkit.io`` and is injected
at the composition root (the CLI), preserving the inward-only dependency rule.
"""

from __future__ import annotations

import abc
from collections.abc import Sequence
from pathlib import Path

from benchtestkit.core.result import (
    BenchmarkMetadata,
    ResultRecord,
    RunMetadata,
)


class ResultWriter(abc.ABC):
    """Persists a run's directory layout, results, and metadata."""

    @abc.abstractmethod
    def prepare_benchmark_dir(self, benchmark: str) -> Path:
        """Create and return the output directory for one benchmark.

        The directory must exist on return so the benchmark can write its raw
        ``stdout``/``stderr`` logs into it during ``run``.

        Args:
            benchmark: The benchmark name.

        Returns:
            The per-benchmark output directory.
        """

    @abc.abstractmethod
    def write_benchmark(
        self,
        metadata: BenchmarkMetadata,
        records: Sequence[ResultRecord],
    ) -> None:
        """Persist one benchmark's tidy results and metadata.

        Records are grouped per variant into one tidy CSV each, alongside the
        per-benchmark ``meta.json``.

        Args:
            metadata: The per-benchmark metadata.
            records: The tidy result records produced by the benchmark.
        """

    @abc.abstractmethod
    def write_run(self, metadata: RunMetadata) -> None:
        """Persist run-level metadata (``run.json``).

        Args:
            metadata: The run metadata.
        """
