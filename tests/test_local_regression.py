from __future__ import annotations

from pathlib import Path

from benchtestkit.core.result import ResultRecord
from benchtestkit.io.writers import write_tidy_csv
from benchtestkit.regression.local import LocalRegressionBackend


def _baseline(tmp_path: Path) -> Path:
    records = [
        ResultRecord(
            run_id="baseline",
            benchmark="demo",
            params={"x": 1},
            metric="tflops",
            value=100.0,
            unit="TFLOP/s",
        ),
        ResultRecord(
            run_id="baseline",
            benchmark="demo",
            params={"x": 1},
            metric="latency",
            value=10.0,
            unit="us",
        ),
    ]
    path = tmp_path / "baseline.csv"
    write_tidy_csv(records, path)
    return path


def _record(metric: str, value: float) -> ResultRecord:
    return ResultRecord(
        run_id="r",
        benchmark="demo",
        params={"x": 1},
        metric=metric,
        value=value,
        unit="x",
    )


def test_higher_is_better_pass_and_fail(tmp_path: Path) -> None:
    backend = LocalRegressionBackend(_baseline(tmp_path), {"tflops": 0.95})
    assert backend.compare([_record("tflops", 96.0)]).passed
    assert not backend.compare([_record("tflops", 94.0)]).passed


def test_lower_is_better_pass_and_fail(tmp_path: Path) -> None:
    backend = LocalRegressionBackend(_baseline(tmp_path), {"latency": 1.05})
    assert backend.compare([_record("latency", 10.4)]).passed
    assert not backend.compare([_record("latency", 10.6)]).passed


def test_untoleranced_metric_is_ignored(tmp_path: Path) -> None:
    backend = LocalRegressionBackend(_baseline(tmp_path), {})
    assert backend.compare([_record("tflops", 1.0)]).passed


def test_missing_baseline_file_fails(tmp_path: Path) -> None:
    backend = LocalRegressionBackend(
        tmp_path / "absent.csv", {"tflops": 0.95}
    )
    outcome = backend.compare([_record("tflops", 100.0)])
    assert not outcome.passed
    assert "baseline not found" in outcome.failures[0]


def test_missing_key_reported(tmp_path: Path) -> None:
    backend = LocalRegressionBackend(_baseline(tmp_path), {"tflops": 0.95})
    record = ResultRecord(
        run_id="r",
        benchmark="demo",
        params={"x": 999},
        metric="tflops",
        value=100.0,
        unit="x",
    )
    outcome = backend.compare([record])
    assert not outcome.passed
    assert "missing baseline" in outcome.failures[0]
