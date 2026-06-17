"""Pre-run dependency and environment checks.

Drives ``benchtestkit check-env`` so missing tools, env vars, or GPUs are
reported before a run starts rather than failing mid-benchmark.
"""

from __future__ import annotations

import os
import shutil
from collections.abc import Sequence
from dataclasses import dataclass

from benchtestkit.core.benchmark import Benchmark


@dataclass(frozen=True)
class EnvCheck:
    """The outcome of a single requirement check.

    Attributes:
        requirement: The tool or environment variable checked.
        ok: Whether the requirement is satisfied.
        detail: Human-readable detail (resolved path or failure reason).
    """

    requirement: str
    ok: bool
    detail: str


def check_benchmarks(benchmarks: Sequence[Benchmark]) -> list[EnvCheck]:
    """Check the declared requirements of the given benchmarks.

    Each distinct ``required_tools`` entry is looked up on ``PATH`` and each
    distinct ``required_env`` entry is checked in the environment. Requirements
    are de-duplicated across benchmarks and reported in a stable order (tools
    first, then environment variables).

    Args:
        benchmarks: Benchmarks whose tool/env requirements to verify.

    Returns:
        One ``EnvCheck`` per distinct requirement.
    """
    tools: list[str] = []
    env_vars: list[str] = []
    for benchmark in benchmarks:
        for tool in benchmark.required_tools:
            if tool not in tools:
                tools.append(tool)
        for var in benchmark.required_env:
            if var not in env_vars:
                env_vars.append(var)

    checks: list[EnvCheck] = []
    for tool in tools:
        resolved = shutil.which(tool)
        checks.append(
            EnvCheck(
                requirement=tool,
                ok=resolved is not None,
                detail=resolved or "not found on PATH",
            )
        )
    for var in env_vars:
        value = os.environ.get(var)
        checks.append(
            EnvCheck(
                requirement=var,
                ok=value is not None,
                detail="set" if value is not None else "not set",
            )
        )
    return checks
