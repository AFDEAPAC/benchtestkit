"""Local baseline regression backend.

Compares fresh tidy results against a stored baseline tidy CSV, keyed by
``(benchmark, variant, params_json, metric)``, with a per-metric tolerance from
configuration. This backend is retained for open-source users who have no
external data platform. The default backend is ``none``; this is opt-in.
"""

from __future__ import annotations

import csv
import json
from collections.abc import Mapping, Sequence
from pathlib import Path

from benchtestkit.core.result import ResultRecord
from benchtestkit.regression.base import RegressionBackend, RegressionOutcome

_BaselineKey = tuple[str, str, str, str]


def _params_json(params: Mapping[str, object]) -> str:
    """Canonicalise params the same way the tidy writer does.

    Args:
        params: The workload parameters.

    Returns:
        A compact, key-sorted JSON object string.
    """
    return json.dumps(dict(params), sort_keys=True, separators=(",", ":"))


class LocalRegressionBackend(RegressionBackend):
    """Baseline-CSV comparison with per-metric tolerances.

    The tolerance value encodes the direction of the comparison, which replaces
    the old hard-coded per-test column indices:

    - factor < 1 (e.g. ``0.95``): higher-is-better; a value below
      ``baseline * factor`` is a regression (tflops, bandwidth, busbw).
    - factor > 1 (e.g. ``1.05``): lower-is-better; a value above
      ``baseline * factor`` is a regression (latency).

    Metrics absent from ``tolerances`` are recorded but not gated.
    """

    name = "local"

    def __init__(
        self,
        baseline_path: Path,
        tolerances: Mapping[str, float],
    ) -> None:
        """Initialise the backend.

        Args:
            baseline_path: Path to the stored baseline tidy CSV.
            tolerances: Per-metric relative tolerance, e.g. ``latency: 1.05``.
        """
        self._baseline_path = baseline_path
        self._tolerances = dict(tolerances)

    def compare(self, records: Sequence[ResultRecord]) -> RegressionOutcome:
        """Compare records against the baseline keyed by params and metric.

        Args:
            records: The tidy result records for a single benchmark/variant.

        Returns:
            The regression outcome.
        """
        if not self._baseline_path.exists():
            return RegressionOutcome(
                passed=False,
                failures=[f"baseline not found: {self._baseline_path}"],
            )
        baseline = self._load_baseline()
        failures: list[str] = []
        for record in records:
            tolerance = self._tolerances.get(record.metric)
            if tolerance is None:
                continue
            key: _BaselineKey = (
                record.benchmark,
                record.variant,
                _params_json(record.params),
                record.metric,
            )
            if key not in baseline:
                failures.append(f"missing baseline for {key}")
                continue
            reference = baseline[key]
            if self._is_regression(record.value, reference, tolerance):
                failures.append(
                    f"{record.benchmark}/{record.variant} "
                    f"{record.metric}={record.value} vs "
                    f"baseline={reference} (tol={tolerance})"
                )
        return RegressionOutcome(passed=not failures, failures=failures)

    @staticmethod
    def _is_regression(value: float, baseline: float, tolerance: float) -> bool:
        """Return whether ``value`` regressed against ``baseline``.

        Args:
            value: The measured value.
            baseline: The stored baseline value.
            tolerance: The direction-encoding tolerance factor.

        Returns:
            ``True`` if the measurement is a regression.
        """
        if tolerance < 1.0:
            return value < baseline * tolerance
        return value > baseline * tolerance

    def _load_baseline(self) -> dict[_BaselineKey, float]:
        """Load the baseline tidy CSV into a keyed lookup.

        Returns:
            Mapping of ``(benchmark, variant, params_json, metric)`` to value.
        """
        table: dict[_BaselineKey, float] = {}
        with open(self._baseline_path, encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                key: _BaselineKey = (
                    row["benchmark"],
                    row["variant"],
                    row["params_json"],
                    row["metric"],
                )
                table[key] = float(row["value"])
        return table
