"""Subprocess execution with stdout/stderr separated into files.

This is the single place workloads are launched. Keeping it here guarantees the
project-wide invariant that program logs never mix into structured results.
"""

from __future__ import annotations

import os
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path


def run_command(
    command: Sequence[str] | str,
    stdout_path: Path,
    stderr_path: Path,
    env: Mapping[str, str] | None = None,
    cwd: Path | None = None,
) -> int:
    """Run a command, streaming stdout and stderr to separate files.

    A string command runs through the shell (needed for inline env prefixes and
    pipelines in thin benchmark templates); an argv sequence runs directly.

    Args:
        command: The command to execute, as an argv sequence or a shell string.
        stdout_path: File to receive the command's stdout.
        stderr_path: File to receive the command's stderr.
        env: Environment overlay applied on top of the current environment.
        cwd: Working directory for the command.

    Returns:
        The command's exit code.
    """
    full_env = {**os.environ, **env} if env is not None else None
    use_shell = isinstance(command, str)
    with (
        open(stdout_path, "w", encoding="utf-8") as out,
        open(stderr_path, "w", encoding="utf-8") as err,
    ):
        completed = subprocess.run(  # noqa: S603
            command,
            stdout=out,
            stderr=err,
            env=full_env,
            cwd=cwd,
            shell=use_shell,  # noqa: S602
            check=False,
        )
    return completed.returncode
