"""Benchmark plugin registration and discovery.

The registry is how the core finds plugins without importing them directly,
preserving the inward-only dependency rule.
"""

from __future__ import annotations

import importlib
import pkgutil

from benchtestkit.core.benchmark import Benchmark


class BenchmarkRegistry:
    """An in-memory collection of registered benchmarks keyed by name."""

    def __init__(self) -> None:
        """Initialise an empty registry."""
        self._benchmarks: dict[str, Benchmark] = {}

    def register(self, benchmark: Benchmark) -> None:
        """Register a benchmark instance.

        Args:
            benchmark: The plugin to register.

        Raises:
            ValueError: If a benchmark with the same name is already registered.
        """
        if benchmark.name in self._benchmarks:
            raise ValueError(
                f"benchmark {benchmark.name!r} is already registered"
            )
        self._benchmarks[benchmark.name] = benchmark

    def get(self, name: str) -> Benchmark:
        """Return the benchmark registered under ``name``.

        Args:
            name: The benchmark name.

        Returns:
            The registered benchmark.

        Raises:
            KeyError: If no benchmark is registered under ``name``.
        """
        return self._benchmarks[name]

    def names(self) -> list[str]:
        """Return the registered benchmark names, sorted."""
        return sorted(self._benchmarks)

    def all(self) -> list[Benchmark]:
        """Return all registered benchmarks, sorted by name."""
        return [self._benchmarks[name] for name in self.names()]


def discover() -> BenchmarkRegistry:
    """Discover and register all available benchmark plugins.

    Imports each non-underscore subpackage of the top-level ``benchmarks``
    package and registers every concrete ``Benchmark`` subclass it exposes. The
    core never names a specific plugin, preserving the inward-only dependency
    rule.

    Returns:
        A populated registry.
    """
    import benchmarks

    registry = BenchmarkRegistry()
    seen: set[type[Benchmark]] = set()
    for info in pkgutil.iter_modules(benchmarks.__path__):
        if info.name.startswith("_"):
            continue
        module = importlib.import_module(f"benchmarks.{info.name}")
        for value in vars(module).values():
            if (
                isinstance(value, type)
                and issubclass(value, Benchmark)
                and value is not Benchmark
                and value not in seen
            ):
                seen.add(value)
                registry.register(value())
    return registry
