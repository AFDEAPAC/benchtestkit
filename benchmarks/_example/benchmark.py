"""Reference implementation of the ``Benchmark`` contract.

This template shows the intended shape of each method. A real plugin keeps the
same structure: ``build`` prepares any native dependency, ``run`` executes the
workload via ``benchtestkit.core.process`` (writing raw stdout/stderr to log
files only), and ``parse`` turns that raw text into ``ResultRecord`` objects.
"""

from __future__ import annotations

from benchtestkit.core.benchmark import Benchmark, RawOutput, RunContext
from benchtestkit.core.result import ResultRecord


class ExampleBenchmark(Benchmark):
    """A no-op example used as a copy-from template."""

    name = "example"
    description = "Reference template; does not measure anything."
    required_tools = ()
    required_env = ()

    def build(self, context: RunContext) -> None:
        """Prepare dependencies.

        The example needs nothing built, so this is a no-op. A real plugin would
        build native sources or prepare a submodule/vendored binary here.

        Args:
            context: The current run context.
        """
        return None

    def run(self, context: RunContext) -> RawOutput:
        """Execute the workload, capturing raw stdout/stderr to log files.

        A real plugin renders its command template (from ``context.config`` or a
        thin ``.sh``) and calls ``benchtestkit.core.process.run_command``,
        returning the resulting ``RawOutput``.

        Args:
            context: The current run context.

        Returns:
            The captured raw output.
        """
        raise NotImplementedError("TODO(example): demonstrate run via process")

    def parse(
        self,
        raw: RawOutput,
        context: RunContext,
    ) -> list[ResultRecord]:
        """Convert captured raw output into tidy result records.

        A real plugin reads ``raw.stdout_path`` and produces one
        ``ResultRecord`` per ``(parameter point, metric)``.

        Args:
            raw: The captured output of ``run``.
            context: The current run context.

        Returns:
            The parsed result records.
        """
        raise NotImplementedError("TODO(example): demonstrate parse to records")
