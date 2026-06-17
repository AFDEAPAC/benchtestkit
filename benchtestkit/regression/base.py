"""The ``RegressionBackend`` port and its result type.

This module is abstract: it defines the contract the runner depends on, so that
``none`` / ``local`` / ``kish`` are swappable without touching the core or any
plugin.
"""

from __future__ import annotations

import abc
from collections.abc import Sequence
from dataclasses import dataclass, field

from benchtestkit.core.result import ResultRecord


@dataclass(frozen=True)
class RegressionOutcome:
    """The result of comparing one benchmark's records against a reference.

    Attributes:
        passed: Whether all compared metrics were within tolerance.
        failures: Human-readable descriptions of each regressed measurement.
    """

    passed: bool
    failures: list[str] = field(default_factory=list)


class RegressionBackend(abc.ABC):
    """Compares fresh results against a reference and reports regressions.

    Attributes:
        name: Backend identifier (``none`` / ``local`` / ``kish``).
    """

    name: str

    @abc.abstractmethod
    def compare(self, records: Sequence[ResultRecord]) -> RegressionOutcome:
        """Compare the given records against this backend's reference.

        Args:
            records: The tidy result records for a single benchmark/variant.

        Returns:
            The regression outcome.
        """
