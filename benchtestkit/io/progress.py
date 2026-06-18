"""Terminal adapter for the ``ProgressReporter`` port.

Writes progress narration to a text stream (stderr by default), keeping stdout
free for the final machine-readable summary. The factory maps a ``Verbosity``
to the concrete reporter the composition root injects.
"""

from __future__ import annotations

import sys
from typing import TextIO

from benchtestkit.core.progress import (
    NullProgressReporter,
    ProgressReporter,
    Verbosity,
)


class StreamProgressReporter(ProgressReporter):
    """Reporter that writes each message to a text stream and flushes it.

    Flushing per message is deliberate: the "about to run" line must reach the
    terminal before a possibly long-running step begins, otherwise buffering
    would defeat the purpose of distinguishing "stuck" from "working".
    """

    def __init__(self, stream: TextIO | None = None) -> None:
        """Initialise the reporter.

        Args:
            stream: Destination text stream; defaults to ``sys.stderr``.
        """
        self._stream = stream if stream is not None else sys.stderr

    def emit(self, message: str) -> None:
        """Write the message as its own line and flush immediately.

        Args:
            message: A single, already-formatted progress line.
        """
        self._stream.write(f"{message}\n")
        self._stream.flush()


def make_reporter(
    verbosity: Verbosity,
    stream: TextIO | None = None,
) -> ProgressReporter:
    """Build the reporter for a verbosity level.

    Args:
        verbosity: The selected verbosity.
        stream: Stream for the verbose reporter; defaults to ``sys.stderr``.

    Returns:
        A no-op reporter for ``SILENT``; a stream reporter for ``VERBOSE``.
    """
    if verbosity is Verbosity.SILENT:
        return NullProgressReporter()
    return StreamProgressReporter(stream)
