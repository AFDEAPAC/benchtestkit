"""Run directory layout helpers.

Centralises the on-disk structure defined in ``docs/standards/result-schema.md``
so plugins and the runner agree on where logs, results, and metadata live.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path


def new_run_id(now: datetime | None = None) -> str:
    """Return a UTC-timestamp run id, e.g. ``20260617T021800Z``.

    Args:
        now: Override for the current time (testing); defaults to ``utcnow``.

    Returns:
        The run identifier.
    """
    moment = now or datetime.now(timezone.utc)
    return moment.strftime("%Y%m%dT%H%M%SZ")


def run_dir(runs_root: Path, run_id: str) -> Path:
    """Return the directory for a run.

    Args:
        runs_root: The root ``runs/`` directory.
        run_id: The run identifier.

    Returns:
        ``runs_root/run_id``.
    """
    return runs_root / run_id


def benchmark_dir(runs_root: Path, run_id: str, benchmark: str) -> Path:
    """Return the per-benchmark directory within a run.

    Args:
        runs_root: The root ``runs/`` directory.
        run_id: The run identifier.
        benchmark: The benchmark name.

    Returns:
        ``runs_root/run_id/benchmark``.
    """
    return run_dir(runs_root, run_id) / benchmark


def result_filename(variant: str = "") -> str:
    """Return the tidy result filename for an optional variant.

    Args:
        variant: Variant name; empty for benchmarks without variants.

    Returns:
        ``result.csv`` or ``result.<variant>.csv``.
    """
    return f"result.{variant}.csv" if variant else "result.csv"
