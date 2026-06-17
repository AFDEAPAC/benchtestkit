from __future__ import annotations

from benchtestkit.regression.noop import NoRegressionBackend


def test_noop_always_passes() -> None:
    backend = NoRegressionBackend()
    outcome = backend.compare([])
    assert outcome.passed is True
    assert outcome.failures == []


def test_noop_name() -> None:
    assert NoRegressionBackend().name == "none"
