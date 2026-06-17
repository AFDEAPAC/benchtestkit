"""The default ``none`` regression backend.

Performs no comparison; results are produced and stored but never gated. This is
the default because local baseline regression is being phased out in favour of
an external data platform.
"""

from __future__ import annotations

from collections.abc import Sequence

from benchtestkit.core.result import ResultRecord
from benchtestkit.regression.base import RegressionBackend, RegressionOutcome


class NoRegressionBackend(RegressionBackend):
    """A backend that always passes without comparing anything."""

    name = "none"

    def compare(self, records: Sequence[ResultRecord]) -> RegressionOutcome:
        """Return a passing outcome regardless of the records.

        Args:
            records: Ignored.

        Returns:
            A passing ``RegressionOutcome``.
        """
        return RegressionOutcome(passed=True)
