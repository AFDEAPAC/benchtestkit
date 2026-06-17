"""HBM bandwidth benchmark (BabelStream HIP backend).

Measures sustained device-memory bandwidth via BabelStream's ``hip-stream``.
Each STREAM kernel (Copy/Mul/Add/Triad/Dot, plus Read/Write) reports its
bandwidth in MBytes/sec; one record per kernel.
"""

from __future__ import annotations

from benchmarks._lib import CommandStep, run_steps
from benchtestkit.core.benchmark import Benchmark, RawOutput, RunContext
from benchtestkit.core.result import ResultRecord

_NAME = "hbm_bandwidth"
_KERNELS = frozenset(
    {"Copy", "Mul", "Add", "Triad", "Dot", "Read", "Write"}
)
_DEFAULTS = {"device": 6, "iterations": 2000, "size": 671088640}


def parse_hbm(text: str, run_id: str) -> list[ResultRecord]:
    """Parse BabelStream output into per-kernel bandwidth records.

    Args:
        text: ``hip-stream`` stdout.
        run_id: The current run id.

    Returns:
        One bandwidth record per STREAM kernel found.
    """
    lines = text.splitlines()
    header_index: int | None = None
    for index, line in enumerate(lines):
        # BabelStream's bandwidth column is "MB/s" (newer) or "MBytes/sec".
        if "Function" in line and ("MB/s" in line or "MBytes/sec" in line):
            header_index = index
            break
    if header_index is None:
        return []

    records: list[ResultRecord] = []
    for line in lines[header_index + 1 :]:
        parts = line.split()
        if len(parts) < 2 or parts[0] not in _KERNELS:
            continue
        try:
            bandwidth = float(parts[1])
        except ValueError:
            continue
        records.append(
            ResultRecord(
                run_id=run_id,
                benchmark=_NAME,
                params={"function": parts[0]},
                metric="bandwidth",
                value=bandwidth,
                unit="MB/s",
            )
        )
    return records


class HbmBandwidthBenchmark(Benchmark):
    """HBM bandwidth via BabelStream's HIP backend."""

    name = _NAME
    description = "HBM sustained bandwidth per STREAM kernel (BabelStream HIP)."
    required_tools = ("hip-stream",)
    required_env = ()

    def build(self, context: RunContext) -> None:
        """No build step; ``hip-stream`` is provided as a built binary.

        Args:
            context: The current run context.
        """
        return None

    def run(self, context: RunContext) -> RawOutput:
        """Run ``hip-stream`` once with the configured array size/iterations.

        Args:
            context: The current run context.

        Returns:
            The captured raw output.
        """
        command = context.config.get("command", {})
        template = command.get(
            "template",
            "ROCR_VISIBLE_DEVICES={device} HIP_FORCE_DEV_KERNARG=1 "
            "hip-stream -n {iterations} -s {size} --float",
        )
        rendered = template.format(
            device=command.get("device", _DEFAULTS["device"]),
            iterations=command.get("iterations", _DEFAULTS["iterations"]),
            size=command.get("size", _DEFAULTS["size"]),
        )
        return run_steps(context, [CommandStep(command=rendered)])

    def parse(
        self,
        raw: RawOutput,
        context: RunContext,
    ) -> list[ResultRecord]:
        """Parse the captured BabelStream output.

        Args:
            raw: The captured output of ``run``.
            context: The current run context.

        Returns:
            The parsed bandwidth records.
        """
        text = raw.stdout_path.read_text(encoding="utf-8")
        return parse_hbm(text, context.run_id)
