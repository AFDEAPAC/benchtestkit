"""The ``Benchmark`` port and its run-time support structures.

A benchmark plugin implements ``Benchmark``; the runner depends only on this
abstraction, never on a concrete plugin (architecture standard, §Ports).
"""

from __future__ import annotations

import abc
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from benchtestkit.core.progress import (
    NullProgressReporter,
    ProgressReporter,
)
from benchtestkit.core.result import ResultRecord


@dataclass(frozen=True)
class RawOutput:
    """Captured output of a single workload execution.

    Attributes:
        stdout_path: File holding the workload's stdout.
        stderr_path: File holding the workload's stderr.
        exit_code: Process exit code.
        command: The exact command executed, for reproducibility.
    """

    stdout_path: Path
    stderr_path: Path
    exit_code: int
    command: str


@dataclass(frozen=True)
class RunContext:
    """Per-execution context handed to a benchmark.

    Attributes:
        run_id: Identifier of the current run.
        output_dir: Directory the benchmark writes its logs/results into.
        config: Resolved benchmark configuration (parameter matrix, tolerances).
        reporter: Sink for progress messages; defaults to a no-op reporter so
            callers (and tests) that do not care about progress stay silent.
    """

    run_id: str
    output_dir: Path
    config: Mapping[str, Any]
    reporter: ProgressReporter = field(default_factory=NullProgressReporter)


class Benchmark(abc.ABC):
    """Contract every benchmark plugin implements.

    The pipeline for one benchmark is ``build -> run -> parse``. Implementations
    must keep program logs out of results: ``run`` writes raw stdout/stderr to
    files (via ``benchtestkit.core.process``) and returns their paths, while
    ``parse`` turns that raw text into standardized ``ResultRecord`` objects.

    Attributes:
        name: Stable identifier, used on the CLI and in results.
        description: One line stating what this benchmark measures.
        required_tools: External executables that must be present to run.
        required_env: Environment variables that must be set to run.
    """

    name: str
    description: str
    required_tools: Sequence[str] = ()
    required_env: Sequence[str] = ()

    @abc.abstractmethod
    def build(self, context: RunContext) -> None:
        """Prepare native code / submodules / vendored binaries.

        Implement as a no-op when nothing needs building.

        Args:
            context: The current run context.
        """

    @abc.abstractmethod
    def run(self, context: RunContext) -> RawOutput:
        """Execute the workload, writing raw stdout/stderr to log files.

        Args:
            context: The current run context.

        Returns:
            The captured raw output (log paths, exit code, command).
        """

    @abc.abstractmethod
    def parse(
        self,
        raw: RawOutput,
        context: RunContext,
    ) -> list[ResultRecord]:
        """Convert captured raw output into standardized result records.

        Args:
            raw: The captured output of ``run``.
            context: The current run context.

        Returns:
            One record per measured (parameter point, metric).
        """
