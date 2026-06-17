"""CSV and metadata writers.

Implements the output contract in ``docs/standards/result-schema.md``: a
canonical tidy CSV, an optional human-facing wide CSV, and JSON metadata
sidecars. No ``xlsx`` is produced.
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path

from benchtestkit.core.result import (
    BenchmarkMetadata,
    ResultRecord,
    RunMetadata,
)
from benchtestkit.core.writer import ResultWriter
from benchtestkit.io import paths

TIDY_COLUMNS: tuple[str, ...] = (
    "run_id",
    "benchmark",
    "variant",
    "params_json",
    "metric",
    "value",
    "unit",
)


def params_to_json(params: dict[str, object]) -> str:
    """Serialise workload parameters to the canonical ``params_json`` string.

    Keys are sorted so the same parameter point always yields the same string,
    which is what regression keying relies on.

    Args:
        params: The workload parameters.

    Returns:
        A compact, key-sorted JSON object string.
    """
    return json.dumps(params, sort_keys=True, separators=(",", ":"))


def write_tidy_csv(records: Sequence[ResultRecord], path: Path) -> None:
    """Write records as the canonical tidy/long CSV.

    ``params`` is serialised to the ``params_json`` column as a JSON object.

    Args:
        records: Records for a single benchmark/variant.
        path: Destination CSV path.
    """
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(TIDY_COLUMNS)
        for record in records:
            writer.writerow(
                [
                    record.run_id,
                    record.benchmark,
                    record.variant,
                    params_to_json(record.params),
                    record.metric,
                    record.value,
                    record.unit,
                ]
            )


def write_wide_csv(records: Sequence[ResultRecord], path: Path) -> None:
    """Write records as a human-facing wide CSV.

    Parameters explode into columns and each metric becomes its own column. This
    is a convenience view derived from the same records; it is never a second
    source of truth and is not consumed by regression.

    Args:
        records: Records for a single benchmark/variant.
        path: Destination CSV path.
    """
    param_keys: list[str] = []
    metric_keys: list[str] = []
    rows: dict[str, dict[str, object]] = {}
    for record in records:
        point = params_to_json(record.params)
        row = rows.setdefault(point, dict(record.params))
        for key in record.params:
            if key not in param_keys:
                param_keys.append(key)
        if record.metric not in metric_keys:
            metric_keys.append(record.metric)
        row[record.metric] = record.value

    columns = [*param_keys, *metric_keys]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        for row in rows.values():
            writer.writerow([row.get(column, "") for column in columns])


def write_run_metadata(metadata: RunMetadata, path: Path) -> None:
    """Write run-level metadata to ``run.json``.

    Args:
        metadata: The run metadata.
        path: Destination JSON path.
    """
    path.write_text(
        json.dumps(metadata.model_dump(), indent=2) + "\n",
        encoding="utf-8",
    )


def write_benchmark_metadata(
    metadata: BenchmarkMetadata,
    path: Path,
) -> None:
    """Write per-benchmark metadata to ``meta.json``.

    Args:
        metadata: The benchmark metadata.
        path: Destination JSON path.
    """
    path.write_text(
        json.dumps(metadata.model_dump(), indent=2) + "\n",
        encoding="utf-8",
    )


class FileResultWriter(ResultWriter):
    """Filesystem implementation of the ``ResultWriter`` port.

    Lays out ``runs/<run_id>/`` per ``docs/standards/result-schema.md``: one
    tidy ``result.csv`` (or ``result.<variant>.csv``) plus an optional wide CSV
    per variant, a per-benchmark ``meta.json``, and a run-level ``run.json``.
    """

    def __init__(self, runs_root: Path, run_id: str) -> None:
        """Initialise the writer for one run.

        Args:
            runs_root: The root ``runs/`` directory.
            run_id: The run identifier.
        """
        self._runs_root = runs_root
        self._run_id = run_id

    def prepare_benchmark_dir(self, benchmark: str) -> Path:
        """Create and return ``runs/<run_id>/<benchmark>/``.

        Args:
            benchmark: The benchmark name.

        Returns:
            The created per-benchmark directory.
        """
        directory = paths.benchmark_dir(
            self._runs_root, self._run_id, benchmark
        )
        directory.mkdir(parents=True, exist_ok=True)
        return directory

    def write_benchmark(
        self,
        metadata: BenchmarkMetadata,
        records: Sequence[ResultRecord],
    ) -> None:
        """Write tidy/wide CSVs (one set per variant) and ``meta.json``.

        Args:
            metadata: The per-benchmark metadata.
            records: The tidy result records produced by the benchmark.
        """
        directory = self.prepare_benchmark_dir(metadata.benchmark)
        by_variant: dict[str, list[ResultRecord]] = defaultdict(list)
        for record in records:
            by_variant[record.variant].append(record)
        for variant, variant_records in by_variant.items():
            write_tidy_csv(
                variant_records,
                directory / paths.result_filename(variant),
            )
            wide_name = (
                f"result_wide.{variant}.csv" if variant else "result_wide.csv"
            )
            write_wide_csv(variant_records, directory / wide_name)
        write_benchmark_metadata(metadata, directory / "meta.json")

    def write_run(self, metadata: RunMetadata) -> None:
        """Write run-level metadata to ``runs/<run_id>/run.json``.

        Args:
            metadata: The run metadata.
        """
        directory = paths.run_dir(self._runs_root, self._run_id)
        directory.mkdir(parents=True, exist_ok=True)
        write_run_metadata(metadata, directory / "run.json")
