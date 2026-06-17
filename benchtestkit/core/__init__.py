"""Core domain and use-case layer of BenchtestKit.

Per the architecture standard, modules here must not import from
``benchtestkit.io``, concrete ``benchtestkit.regression`` backends, or any
plugin under ``benchmarks``.
"""

from __future__ import annotations
