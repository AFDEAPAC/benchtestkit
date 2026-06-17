"""BenchtestKit: a pluggable ROCm software-stack benchmarking harness.

This package is the shared pipeline. It knows nothing about any specific
benchmark; benchmarks live under the top-level ``benchmarks`` package and are
discovered through ``benchtestkit.core.registry``.
"""

from __future__ import annotations

__version__ = "0.1.0"
