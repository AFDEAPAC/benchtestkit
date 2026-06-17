"""Peak GEMM throughput benchmark (hipblaslt-bench).

Runs a single peak-shaped GEMM per data type (fp16/bf16/fp64/fp8/fp32/int8/tf32)
via a thin shell, and records achieved throughput (TFLOP/s) and latency (us) per
dtype variant.
"""

from __future__ import annotations

from benchmarks._gemm import parse_gemm_peak
from benchmarks._lib import CommandStep, run_steps
from benchtestkit.core.benchmark import Benchmark, RawOutput, RunContext
from benchtestkit.core.result import ResultRecord
from benchtestkit.io import config as config_io

_NAME = "peak_gemm"


class GemmPeakBenchmark(Benchmark):
    """Peak GEMM throughput per data type."""

    name = _NAME
    description = "Peak GEMM throughput/latency per dtype (hipblaslt-bench)."
    required_tools = ("hipblaslt-bench",)
    required_env = ()

    def build(self, context: RunContext) -> None:
        """No build step; hipblaslt-bench is a system tool.

        Args:
            context: The current run context.
        """
        return None

    def run(self, context: RunContext) -> RawOutput:
        """Run the thin peak-GEMM shell (one command per dtype).

        Args:
            context: The current run context.

        Returns:
            The captured raw output.
        """
        script = config_io.benchmark_root(_NAME) / "run_gemm_peak.sh"
        return run_steps(context, [CommandStep(command=f"bash {script}")])

    def parse(
        self,
        raw: RawOutput,
        context: RunContext,
    ) -> list[ResultRecord]:
        """Parse the captured hipblaslt-bench output.

        Args:
            raw: The captured output of ``run``.
            context: The current run context.

        Returns:
            The parsed throughput/latency records.
        """
        text = raw.stdout_path.read_text(encoding="utf-8")
        return parse_gemm_peak(text, context.run_id)
