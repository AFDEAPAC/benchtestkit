"""GPU peer-to-peer bandwidth benchmark (p2pBandwidthLatencyTest).

Runs the test unidirectionally and with ``--bi``; both passes print GB/s
bandwidth matrices with P2P disabled and enabled. Emits one record per ordered
GPU pair (excluding the diagonal) for each of the four matrices.
"""

from __future__ import annotations

import re

from benchmarks._lib import CommandStep, run_steps
from benchtestkit.core.benchmark import Benchmark, RawOutput, RunContext
from benchtestkit.core.result import ResultRecord

_NAME = "p2p_bandwidth"

# Each spec: (metric, required substrings in the matrix title, lowercased).
_MATRIX_SPECS: tuple[tuple[str, tuple[str, str]], ...] = (
    ("unidirectional_p2p_bw_disable", ("unidirectional", "disabled")),
    ("unidirectional_p2p_bw_enable", ("unidirectional", "enabled")),
    ("bidirectional_p2p_bw_disable", ("bidirectional", "disabled")),
    ("bidirectional_p2p_bw_enable", ("bidirectional", "enabled")),
)


_BRACKET = re.compile(r"\[(-?\d+(?:\.\d+)?)\]")


def _parse_matrix(
    lines: list[str],
    title_index: int,
) -> dict[tuple[int, int], float]:
    r"""Parse the bandwidth matrix that follows a title line.

    The matrix rows look like
    ``[grp]\t[from]\t[v0]\t[v1]...[v7]<<<<end>>>>``: the first bracket is a
    group index, the second is the source device, and the rest are the
    bandwidth to each destination device.

    Args:
        lines: All output lines.
        title_index: Index of the matrix title line.

    Returns:
        Mapping of ``(from_device, to_device)`` to the matrix value.
    """
    cursor = title_index + 1
    while cursor < len(lines) and "D\\D" not in lines[cursor]:
        cursor += 1
    matrix: dict[tuple[int, int], float] = {}
    cursor += 1
    while cursor < len(lines):
        numbers = _BRACKET.findall(lines[cursor])
        if len(numbers) < 3:
            break
        from_device = int(float(numbers[1]))
        for to_device, value in enumerate(numbers[2:]):
            matrix[(from_device, to_device)] = float(value)
        cursor += 1
    return matrix


def parse_p2p(text: str, run_id: str) -> list[ResultRecord]:
    """Parse p2pBandwidthLatencyTest output into per-pair records.

    Args:
        text: Combined stdout of the unidirectional and ``--bi`` passes.
        run_id: The current run id.

    Returns:
        One record per ordered GPU pair per bandwidth matrix.
    """
    lines = text.splitlines()
    records: list[ResultRecord] = []
    for metric, needles in _MATRIX_SPECS:
        title_index: int | None = None
        for index, line in enumerate(lines):
            lowered = line.lower()
            if "bandwidth matrix" in lowered and all(
                needle in lowered for needle in needles
            ):
                title_index = index
                break
        if title_index is None:
            continue
        matrix = _parse_matrix(lines, title_index)
        for (from_device, to_device), value in matrix.items():
            if from_device == to_device:
                continue
            records.append(
                ResultRecord(
                    run_id=run_id,
                    benchmark=_NAME,
                    params={
                        "from_device_id": from_device,
                        "to_device_id": to_device,
                    },
                    metric=metric,
                    value=value,
                    unit="GB/s",
                )
            )
    return records


class P2pBandwidthBenchmark(Benchmark):
    """GPU peer-to-peer bandwidth via p2pBandwidthLatencyTest."""

    name = _NAME
    description = "GPU peer-to-peer bandwidth matrices (p2p test)."
    required_tools = ("p2pBandwidthLatencyTest",)
    required_env = ()

    def build(self, context: RunContext) -> None:
        """No build step; the binary is provided pre-built.

        Args:
            context: The current run context.
        """
        return None

    def run(self, context: RunContext) -> RawOutput:
        """Run the test unidirectionally and again with ``--bi``.

        Args:
            context: The current run context.

        Returns:
            The captured raw output.
        """
        binary = context.config.get("command", {}).get(
            "binary", "p2pBandwidthLatencyTest"
        )
        return run_steps(
            context,
            [
                CommandStep(command=binary),
                CommandStep(command=f"{binary} --bi"),
            ],
        )

    def parse(
        self,
        raw: RawOutput,
        context: RunContext,
    ) -> list[ResultRecord]:
        """Parse the captured matrices.

        Args:
            raw: The captured output of ``run``.
            context: The current run context.

        Returns:
            The parsed bandwidth records.
        """
        text = raw.stdout_path.read_text(encoding="utf-8")
        return parse_p2p(text, context.run_id)
