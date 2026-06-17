"""Regression backends.

The abstract ``RegressionBackend`` port lives in ``base``; concrete backends
(``local``, ``kish``) implement it. Backends are interchangeable: the runner
depends only on the port.
"""

from __future__ import annotations
