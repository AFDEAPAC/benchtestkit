"""Progress-reporting port for surfacing run activity to the user.

A run is otherwise silent between start and the final summary, which leaves a
user running a long workload sweep unable to tell "stuck" from "working". This
port lets the runner and plugins narrate progress without the core depending on
any terminal/I-O concretion: the composition root injects a concrete reporter
(architecture standard, §Ports).
"""

from __future__ import annotations

import abc
import enum


class Verbosity(enum.Enum):
    """How much run progress is surfaced to the user.

    Attributes:
        SILENT: Emit no progress; only the final summary is printed.
        VERBOSE: Narrate each benchmark and step as it runs.
    """

    SILENT = "silent"
    VERBOSE = "verbose"


class ProgressReporter(abc.ABC):
    """Sink for human-facing progress messages emitted during a run."""

    @abc.abstractmethod
    def emit(self, message: str) -> None:
        """Surface one progress message.

        Args:
            message: A single, already-formatted progress line.
        """


class NullProgressReporter(ProgressReporter):
    """Reporter that drops every message (silent mode and the safe default)."""

    def emit(self, message: str) -> None:
        """Discard the message.

        Args:
            message: Ignored.
        """
        return None
