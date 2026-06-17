"""Reference benchmark plugin.

A minimal, non-functional template showing how a real benchmark implements the
``Benchmark`` contract. Copy this package to start a new benchmark; the leading
underscore marks it as a non-runnable example excluded from real runs.
"""

from __future__ import annotations

from benchmarks._example.benchmark import ExampleBenchmark

__all__ = ["ExampleBenchmark"]
