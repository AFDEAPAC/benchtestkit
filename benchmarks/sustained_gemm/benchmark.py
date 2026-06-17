"""GEMM shape-sweep benchmark (hipblaslt-bench).

For each data type (i8/fp8/fp16/bf16/fp32) the thin run_gemm.sh sweeps the
M/N/K shapes in combination.csv via hipblaslt-bench. Each (dtype, shape) yields
throughput (TFLOP/s) and latency (us); dtype is the variant, so each dtype is
written to its own tidy CSV.
"""

from __future__ import annotations

from benchmarks._gemm import parse_gemm
from benchmarks._lib import CommandStep, run_steps
from benchtestkit.core.benchmark import Benchmark, RawOutput, RunContext
from benchtestkit.core.result import ResultRecord
from benchtestkit.io import config as config_io

_NAME = "sustained_gemm"
_DEFAULT_DTYPES = ("i8", "fp8", "fp16", "bf16", "fp32")


class GemmBenchmark(Benchmark):
    """GEMM throughput/latency swept over shapes and data types."""

    name = _NAME
    description = "GEMM throughput/latency over M/N/K shapes per dtype."
    required_tools = ("hipblaslt-bench",)
    required_env = ()

    def build(self, context: RunContext) -> None:
        """No build step; hipblaslt-bench is a system tool.

        Args:
            context: The current run context.
        """
        return None

    def run(self, context: RunContext) -> RawOutput:
        """Run the thin GEMM shell once per data type.

        Args:
            context: The current run context.

        Returns:
            The captured raw output.
        """
        root = config_io.benchmark_root(_NAME)
        script = root / "run_gemm.sh"
        combination = root / context.config.get(
            "combination_file", "combination.csv"
        )
        flip = "1" if context.config.get("flip", False) else "0"
        dtypes = context.config.get("dtypes", _DEFAULT_DTYPES)
        steps = [
            CommandStep(command=f"bash {script} {dtype} {combination} {flip}")
            for dtype in dtypes
        ]
        return run_steps(context, steps)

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
        return parse_gemm(text, context.run_id)
