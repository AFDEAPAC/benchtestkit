"""Paged-attention kernel latency benchmark (aiter default, vLLM opt-in).

Runs the vendored ``benchmark_paged_attention.py`` once per parameter point and
records the reported kernel latency (microseconds). A ``#BTK`` marker carries
the parameters for each point so parsing does not depend on the workload's
argparse repr ordering. The backend (``aiter`` or ``vllm``) is chosen via the
``backend`` config key; see this plugin's README.
"""

from __future__ import annotations

import re
from typing import Any

from benchmarks._lib import CommandStep, run_steps
from benchtestkit.core.benchmark import Benchmark, RawOutput, RunContext
from benchtestkit.core.result import ResultRecord
from benchtestkit.io import config as config_io

_NAME = "paged_attention"
_MARKER = re.compile(
    r"#BTK bs=(\d+) qh=(\d+) kvh=(\d+) cl=(\d+) hs=(\d+) blk=(\d+)"
)
_LATENCY = re.compile(r"Kernel running time:\s*([0-9.]+)\s*us")


def parse_pa(text: str, run_id: str) -> list[ResultRecord]:
    """Parse paged-attention latency records keyed by the marker parameters.

    Args:
        text: Combined stdout with ``#BTK`` markers between points.
        run_id: The current run id.

    Returns:
        One latency record per parameter point.
    """
    records: list[ResultRecord] = []
    current: dict[str, int] | None = None
    for line in text.splitlines():
        marker = _MARKER.search(line)
        if marker:
            batch, q_head, kv_head, context_len, head_size, block = (
                int(marker.group(index)) for index in range(1, 7)
            )
            current = {
                "block_size": block,
                "batch_size": batch,
                "q_length": 1,
                "kv_length": context_len,
                "head_dim": head_size,
                "q_head": q_head,
                "kv_head": kv_head,
            }
            continue
        latency = _LATENCY.search(line)
        if latency and current is not None:
            records.append(
                ResultRecord(
                    run_id=run_id,
                    benchmark=_NAME,
                    params=dict(current),
                    metric="latency",
                    value=float(latency.group(1)),
                    unit="us",
                )
            )
            current = None
    return records


class PagedAttentionBenchmark(Benchmark):
    """vLLM paged-attention kernel latency."""

    name = _NAME
    description = "Paged-attention kernel latency per config (us; aiter/vLLM)."
    required_tools = ("python3",)
    required_env = ()

    def build(self, context: RunContext) -> None:
        """No build step; the vendored workload script is run directly.

        Args:
            context: The current run context.
        """
        return None

    def run(self, context: RunContext) -> RawOutput:
        """Run the paged-attention workload once per parameter point.

        Args:
            context: The current run context.

        Returns:
            The captured raw output.
        """
        command = context.config.get("command", {})
        script = config_io.benchmark_root(_NAME) / command.get(
            "script", "benchmark_paged_attention.py"
        )
        block = context.config.get("block_size", 16)
        context_len = context.config.get("context_len", 8192)
        head_size = context.config.get("head_size", 128)
        backend = context.config.get("backend", "aiter")
        # The custom (ROCm) kernel is the aiter kernel by construction; the flag
        # is only meaningful for the vLLM backend.
        custom_flag = " --custom-paged-attn" if backend == "vllm" else ""
        points: list[dict[str, Any]] = list(
            context.config.get("parameters", [])
        )
        steps: list[CommandStep] = []
        for point in points:
            batch = point["batch_size"]
            q_head = point["q_head"]
            kv_head = point["kv_head"]
            marker = (
                f"echo '#BTK bs={batch} qh={q_head} kvh={kv_head} "
                f"cl={context_len} hs={head_size} blk={block}'"
            )
            workload = (
                f"python3 {script} --backend {backend} --block-size {block} "
                f"--batch-size {batch} --context-len {context_len} "
                f"--head-size {head_size} --num-query-heads {q_head} "
                f"--num-kv-heads {kv_head}{custom_flag}"
            )
            steps.append(CommandStep(command=f"{marker}; {workload}"))
        return run_steps(context, steps)

    def parse(
        self,
        raw: RawOutput,
        context: RunContext,
    ) -> list[ResultRecord]:
        """Parse the captured paged-attention output.

        Args:
            raw: The captured output of ``run``.
            context: The current run context.

        Returns:
            The parsed latency records.
        """
        text = raw.stdout_path.read_text(encoding="utf-8")
        return parse_pa(text, context.run_id)
