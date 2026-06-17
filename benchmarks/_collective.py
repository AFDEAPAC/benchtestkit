"""Shared implementation for RCCL collective benchmarks.

``allreduce`` and ``alltoall`` differ only in the perf binary they
launch (``all_reduce_perf`` vs ``alltoall_perf``); everything else - the
``np`` x ``size`` sweep, the ``mpirun`` command, and the RCCL perf-table parser
- is shared here. The leading underscore keeps this module out of plugin
discovery.

Each sweep point is prefixed with a ``#BTK`` marker line so the parser can
recover ``np`` (which is not present in the RCCL table) from the combined log.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from typing import Any

from benchmarks._lib import CommandStep, run_steps
from benchtestkit.core.benchmark import Benchmark, RawOutput, RunContext
from benchtestkit.core.result import ResultRecord

_DEFAULT_NP = (2, 4, 8)
_DEFAULT_SIZES = (
    134217728,
    218103808,
    536870912,
    1073741824,
    2147483648,
    4294967296,
    8589934592,
)
# NCCL_DEBUG=WARN (not INFO): INFO logging interleaves with the perf table on
# stdout and fragments the data row, making it unparseable.
_DEFAULT_TEMPLATE = (
    "NCCL_DEBUG=WARN mpirun --bind-to numa -np {np} "
    "{binary} -b {size} -e {size} -f 2 -g 1 -d half"
)

_MARKER = re.compile(r"#BTK np=(\d+) size=(\d+)")
# The trailing out-of-place / in-place "#wrong" columns are an integer for
# all_reduce_perf but "N/A" for alltoall_perf, so both are accepted.
_DATA_ROW = re.compile(
    r"^\s*(\d+)\s+(\d+)\s+(\w+)\s+(\w+)\s+(-?\d+)\s+"
    r"(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(\d+|N/A)\s+"
    r"(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)\s+(\d+|N/A)"
)


def parse_collective(
    text: str,
    run_id: str,
    benchmark: str,
) -> list[ResultRecord]:
    """Parse RCCL perf output into busbw/algbw records keyed by ``(np, size)``.

    Args:
        text: Combined stdout with ``#BTK`` markers between sweep points.
        run_id: The current run id.
        benchmark: The benchmark name to stamp on each record.

    Returns:
        Out-of-place busbw/algbw and in-place busbw records per sweep point.
    """
    records: list[ResultRecord] = []
    current: dict[str, int] | None = None
    for line in text.splitlines():
        marker = _MARKER.search(line)
        if marker:
            current = {
                "np": int(marker.group(1)),
                "size": int(marker.group(2)),
            }
            continue
        row = _DATA_ROW.match(line)
        if row is None or current is None:
            continue
        oop_algbw = float(row.group(7))
        oop_busbw = float(row.group(8))
        in_busbw = float(row.group(12))
        for metric, value in (
            ("out_of_place_busbw", oop_busbw),
            ("out_of_place_algbw", oop_algbw),
            ("in_place_busbw", in_busbw),
        ):
            records.append(
                ResultRecord(
                    run_id=run_id,
                    benchmark=benchmark,
                    params=dict(current),
                    metric=metric,
                    value=value,
                    unit="GB/s",
                )
            )
    return records


class CollectiveBenchmark(Benchmark):
    """Base class for RCCL collective bandwidth benchmarks."""

    binary: str = ""

    required_tools = ("mpirun",)
    required_env = ()

    def build(self, context: RunContext) -> None:
        """No build step; the RCCL perf binaries ship with ROCm.

        Args:
            context: The current run context.
        """
        return None

    def run(self, context: RunContext) -> RawOutput:
        """Sweep ``np`` x ``size`` via ``mpirun``, one step per point.

        Args:
            context: The current run context.

        Returns:
            The captured raw output.
        """
        command = context.config.get("command", {})
        template = command.get("template", _DEFAULT_TEMPLATE)
        binary = command.get("binary", self.binary)
        np_values: Sequence[Any] = context.config.get("np_values", _DEFAULT_NP)
        sizes: Sequence[Any] = context.config.get("sizes", _DEFAULT_SIZES)
        steps: list[CommandStep] = []
        for np_value in np_values:
            for size in sizes:
                rendered = template.format(
                    np=np_value, size=size, binary=binary
                )
                marker = f"echo '#BTK np={np_value} size={size}'"
                steps.append(CommandStep(command=f"{marker}; {rendered}"))
        return run_steps(context, steps)

    def parse(
        self,
        raw: RawOutput,
        context: RunContext,
    ) -> list[ResultRecord]:
        """Parse the captured RCCL output.

        Args:
            raw: The captured output of ``run``.
            context: The current run context.

        Returns:
            The parsed collective bandwidth records.
        """
        text = raw.stdout_path.read_text(encoding="utf-8")
        return parse_collective(text, context.run_id, self.name)
