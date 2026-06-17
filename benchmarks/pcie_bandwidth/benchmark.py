"""PCIe host<->device bandwidth benchmark (TransferBench).

Measures unidirectional PCIe bandwidth for each GPU: 8 host-to-device and 8
device-to-host transfers, reported as ``GB/s (sum)`` by TransferBench. One
record per device per direction.
"""

from __future__ import annotations

import re

from benchmarks._lib import CommandStep, run_steps
from benchtestkit.core.benchmark import Benchmark, RawOutput, RunContext
from benchtestkit.core.result import ResultRecord
from benchtestkit.io import config as config_io

_NAME = "pcie_bandwidth"
# TransferBench prints one "<value> GB/s (sum)" per transfer inside a
# (Unicode box-drawing) results table, so the value is matched without assuming
# a leading column separator.
_SUM_BANDWIDTH = re.compile(r"([0-9.]+)\s+GB/s \(sum\)")
_DEVICES = 8


def parse_pcie(text: str, run_id: str) -> list[ResultRecord]:
    """Parse TransferBench output into per-device bandwidth records.

    Args:
        text: TransferBench stdout.
        run_id: The current run id.

    Returns:
        Two records (h2d, d2h) per device, in device order.
    """
    values = [float(match) for match in _SUM_BANDWIDTH.findall(text)]
    h2d = values[:_DEVICES]
    d2h = values[_DEVICES : _DEVICES * 2]
    records: list[ResultRecord] = []
    for device_id, (h2d_value, d2h_value) in enumerate(
        zip(h2d, d2h, strict=False)
    ):
        params = {"device_id": device_id}
        records.append(
            ResultRecord(
                run_id=run_id,
                benchmark=_NAME,
                params=params,
                metric="h2d_bandwidth",
                value=h2d_value,
                unit="GB/s",
            )
        )
        records.append(
            ResultRecord(
                run_id=run_id,
                benchmark=_NAME,
                params=params,
                metric="d2h_bandwidth",
                value=d2h_value,
                unit="GB/s",
            )
        )
    return records


class PcieBandwidthBenchmark(Benchmark):
    """PCIe host/device bandwidth via TransferBench."""

    name = _NAME
    description = "PCIe host<->device bandwidth per GPU (TransferBench)."
    required_tools = ("TransferBench",)
    required_env = ()

    def build(self, context: RunContext) -> None:
        """No build step; TransferBench is provided as a built binary.

        Args:
            context: The current run context.
        """
        return None

    def run(self, context: RunContext) -> RawOutput:
        """Run TransferBench with the unidirectional peak config.

        Prefers the binary built from the ``vendor/TransferBench`` submodule,
        falling back to ``TransferBench`` on ``PATH``.

        Args:
            context: The current run context.

        Returns:
            The captured raw output.
        """
        command = context.config.get("command", {})
        template = command.get("template", "{binary} {cfg}")
        root = config_io.benchmark_root(_NAME)
        cfg = root / command.get("cfg", "pcie_unidi_peak.cfg")
        repo_root = root.parent.parent
        built = repo_root / "vendor/TransferBench/build/TransferBench"
        binary = str(built) if built.exists() else command.get(
            "binary", "TransferBench"
        )
        return run_steps(
            context,
            [CommandStep(command=template.format(binary=binary, cfg=cfg))],
        )

    def parse(
        self,
        raw: RawOutput,
        context: RunContext,
    ) -> list[ResultRecord]:
        """Parse the captured TransferBench output.

        Args:
            raw: The captured output of ``run``.
            context: The current run context.

        Returns:
            The parsed bandwidth records.
        """
        text = raw.stdout_path.read_text(encoding="utf-8")
        return parse_pcie(text, context.run_id)
