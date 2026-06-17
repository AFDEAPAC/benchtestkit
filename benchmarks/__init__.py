"""Benchmark plugins.

Each subpackage is one benchmark implementing ``benchtestkit.core.benchmark``.
Plugins depend on the core's abstractions; the core never imports a plugin
directly (they are found via ``benchtestkit.core.registry.discover``).
"""

from __future__ import annotations
