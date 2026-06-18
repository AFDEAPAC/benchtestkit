"""Shared helpers for benchmark plugins.

These utilities live in the (outer) plugin layer, not the core: they wrap the
core ``process`` port to run one or more workload steps and concatenate their
raw output into the single ``stdout.log`` / ``stderr.log`` pair that the
``Benchmark`` contract returns. The leading underscore keeps this module out of
plugin discovery.
"""

from __future__ import annotations

import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from benchtestkit.core import process
from benchtestkit.core.benchmark import RawOutput, RunContext

# A long shell command (e.g. an mpirun template with an inline #BTK marker)
# would wrap the terminal and bury the step count; truncate the echoed preview
# while the full command still lands verbatim in the metadata/logs.
_COMMAND_PREVIEW_LIMIT = 100


@dataclass(frozen=True)
class CommandStep:
    """One workload invocation.

    Attributes:
        command: The shell command to execute.
        env: Environment overlay applied to this command.
    """

    command: str
    env: Mapping[str, str] = field(default_factory=dict)


def run_steps(
    context: RunContext,
    steps: Sequence[CommandStep],
) -> RawOutput:
    """Run each step, concatenating raw output into the run's log files.

    Args:
        context: The current run context (provides ``output_dir``).
        steps: The workload invocations, in order.

    Returns:
        The combined raw output. ``exit_code`` is the last non-zero code seen
        (0 if all succeeded); ``command`` joins the executed commands.
    """
    stdout_path = context.output_dir / "stdout.log"
    stderr_path = context.output_dir / "stderr.log"
    out_chunks: list[str] = []
    err_chunks: list[str] = []
    commands: list[str] = []
    exit_code = 0
    total = len(steps)
    for index, step in enumerate(steps):
        position = index + 1
        context.reporter.emit(
            f"  step {position}/{total}: {_preview(step.command)}"
        )
        step_out = context.output_dir / f".step{index}.out"
        step_err = context.output_dir / f".step{index}.err"
        started = time.monotonic()
        code = process.run_command(
            step.command,
            step_out,
            step_err,
            env=dict(step.env) or None,
        )
        elapsed = time.monotonic() - started
        context.reporter.emit(
            f"  step {position}/{total}: done (exit {code}) in {elapsed:.1f}s"
        )
        out_chunks.append(step_out.read_text(encoding="utf-8"))
        err_chunks.append(step_err.read_text(encoding="utf-8"))
        step_out.unlink()
        step_err.unlink()
        commands.append(step.command)
        if code != 0:
            exit_code = code

    stdout_path.write_text("".join(out_chunks), encoding="utf-8")
    stderr_path.write_text("".join(err_chunks), encoding="utf-8")
    return RawOutput(
        stdout_path=stdout_path,
        stderr_path=stderr_path,
        exit_code=exit_code,
        command=" && ".join(commands),
    )


def _preview(command: str) -> str:
    """Shorten a command to a single, terminal-friendly progress line.

    Args:
        command: The full shell command.

    Returns:
        The command collapsed to one line and truncated with an ellipsis when
        it exceeds the preview limit.
    """
    single_line = " ".join(command.split())
    if len(single_line) <= _COMMAND_PREVIEW_LIMIT:
        return single_line
    return f"{single_line[:_COMMAND_PREVIEW_LIMIT]}..."
