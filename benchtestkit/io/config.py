"""Benchmark configuration and baseline location helpers.

Resolves the on-disk ``config.yaml`` and ``baseline/baseline.csv`` that live
next to each plugin under the top-level ``benchmarks`` package, and loads the
config. This is an outer-layer adapter: plugins and the CLI may use it, the core
may not.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def benchmark_root(name: str) -> Path:
    """Return the plugin directory for ``name`` under ``benchmarks/``.

    Args:
        name: The benchmark name.

    Returns:
        The ``benchmarks/<name>`` directory path.
    """
    import benchmarks

    return Path(next(iter(benchmarks.__path__))) / name


def config_path(name: str) -> Path:
    """Return the ``config.yaml`` path for a benchmark.

    Args:
        name: The benchmark name.

    Returns:
        The ``benchmarks/<name>/config.yaml`` path.
    """
    return benchmark_root(name) / "config.yaml"


def baseline_path(name: str) -> Path:
    """Return the baseline tidy-CSV path for a benchmark.

    Args:
        name: The benchmark name.

    Returns:
        The ``benchmarks/<name>/baseline/baseline.csv`` path.
    """
    return benchmark_root(name) / "baseline" / "baseline.csv"


def load_config(name: str) -> dict[str, Any]:
    """Load a benchmark's ``config.yaml`` (empty dict if absent).

    Args:
        name: The benchmark name.

    Returns:
        The parsed configuration mapping.
    """
    path = config_path(name)
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data or {}


def load_tolerances(config: dict[str, Any]) -> dict[str, float]:
    """Extract per-metric regression tolerances from a config mapping.

    Args:
        config: A loaded benchmark config.

    Returns:
        Mapping of metric name to tolerance factor (empty if none declared).
    """
    regression = config.get("regression") or {}
    tolerances = regression.get("tolerances") or {}
    return {str(k): float(v) for k, v in tolerances.items()}
