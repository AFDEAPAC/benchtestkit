from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from benchtestkit.io import paths


def test_new_run_id_is_utc_timestamp() -> None:
    moment = datetime(2026, 6, 17, 2, 18, 0, tzinfo=timezone.utc)
    assert paths.new_run_id(moment) == "20260617T021800Z"


def test_result_filename_without_variant() -> None:
    assert paths.result_filename() == "result.csv"


def test_result_filename_with_variant() -> None:
    assert paths.result_filename("fp8") == "result.fp8.csv"


def test_benchmark_dir_layout() -> None:
    result = paths.benchmark_dir(Path("runs"), "20260617T021800Z", "gemm")
    assert result == Path("runs/20260617T021800Z/gemm")
