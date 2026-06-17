"""Kish regression backend (stub).

Planned: push tidy results to the Kish data platform and let it own regression
tracking across runs. Only the interface is reserved now; the standardized tidy
schema and run metadata mean enabling this later is a new adapter, not a change
to results or plugins.
"""

from __future__ import annotations

from collections.abc import Sequence

from benchtestkit.core.result import ResultRecord
from benchtestkit.regression.base import RegressionBackend, RegressionOutcome


class KishRegressionBackend(RegressionBackend):
    """Submits results to Kish and reports platform-side regression."""

    name = "kish"

    def compare(self, records: Sequence[ResultRecord]) -> RegressionOutcome:
        """Submit records to Kish and return its regression verdict.

        Args:
            records: The tidy result records for a single benchmark/variant.

        Returns:
            The regression outcome.
        """
        raise NotImplementedError("TODO(kish): integrate with Kish platform")
