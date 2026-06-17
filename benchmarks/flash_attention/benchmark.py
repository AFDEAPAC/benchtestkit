"""Flash-attention v2 forward throughput benchmark (flash-attn).

Runs the vendored ``benchmark_flash_attention.py`` once; it prints one
``### Flash2 fwd, ...`` line per configuration with the forward runtime (ms) and
throughput (TFLOP/s). Emits a runtime and a tflops record per configuration.
"""

from __future__ import annotations

import re

from benchmarks._lib import CommandStep, run_steps
from benchtestkit.core.benchmark import Benchmark, RawOutput, RunContext
from benchtestkit.core.result import ResultRecord
from benchtestkit.io import config as config_io

_NAME = "flash_attention"
_LINE = re.compile(
    r"### Flash2 fwd, b:(\d+), h:(\d+)/(\d+), s:(\d+)/(\d+) "
    r"d:(\d+)/(\d+), causal:True, ([0-9.]+) ms, ([0-9.]+) TFLOPs/s,"
)


def parse_fa(text: str, run_id: str) -> list[ResultRecord]:
    """Parse flash-attention forward runtime/throughput records.

    Args:
        text: ``benchmark_flash_attention.py`` stdout.
        run_id: The current run id.

    Returns:
        A runtime (ms) and a tflops (TFLOP/s) record per configuration line.
    """
    records: list[ResultRecord] = []
    for match in _LINE.finditer(text):
        batch = int(match.group(1))
        q_head = int(match.group(2))
        kv_head = int(match.group(3))
        seq_len = int(match.group(4))
        head_dim = int(match.group(6))
        runtime_ms = float(match.group(8))
        tflops = float(match.group(9))
        params = {
            "batch_size": batch,
            "seq_len": seq_len,
            "head_dim": head_dim,
            "q_head": q_head,
            "kv_head": kv_head,
        }
        records.append(
            ResultRecord(
                run_id=run_id,
                benchmark=_NAME,
                params=params,
                metric="runtime",
                value=runtime_ms,
                unit="ms",
            )
        )
        records.append(
            ResultRecord(
                run_id=run_id,
                benchmark=_NAME,
                params=params,
                metric="tflops",
                value=tflops,
                unit="TFLOP/s",
            )
        )
    return records


class FlashAttentionBenchmark(Benchmark):
    """flash-attn v2 forward throughput."""

    name = _NAME
    description = "Flash-attention v2 forward runtime/throughput per config."
    required_tools = ("python3",)
    required_env = ()

    def build(self, context: RunContext) -> None:
        """No build step; the vendored flash-attn script is run directly.

        Args:
            context: The current run context.
        """
        return None

    def run(self, context: RunContext) -> RawOutput:
        """Run the flash-attention workload once (it sweeps internally).

        Args:
            context: The current run context.

        Returns:
            The captured raw output.
        """
        command = context.config.get("command", {})
        script = config_io.benchmark_root(_NAME) / command.get(
            "script", "benchmark_flash_attention.py"
        )
        return run_steps(context, [CommandStep(command=f"python3 {script}")])

    def parse(
        self,
        raw: RawOutput,
        context: RunContext,
    ) -> list[ResultRecord]:
        """Parse the captured flash-attention output.

        Args:
            raw: The captured output of ``run``.
            context: The current run context.

        Returns:
            The parsed runtime/throughput records.
        """
        text = raw.stdout_path.read_text(encoding="utf-8")
        return parse_fa(text, context.run_id)
