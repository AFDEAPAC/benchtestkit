"""Human-readable summary of a completed run.

Summarises per-benchmark status and any regressions for terminal output. The
machine-readable artifacts remain the per-benchmark CSVs; this is a convenience
view only.
"""

from __future__ import annotations

from benchtestkit.core.runner import RunResult


def render_summary(result: RunResult) -> str:
    """Render a plain-text summary of a run.

    Args:
        result: The aggregated run result.

    Returns:
        A multi-line summary suitable for printing to a terminal.
    """
    lines = [
        f"run {result.metadata.run_id} "
        f"(regression: {result.metadata.regression_backend})",
    ]
    for benchmark in result.benchmarks:
        outcome = benchmark.regression
        if outcome is None:
            verdict = "-"
        elif outcome.passed:
            verdict = "pass"
        else:
            verdict = "FAIL"
        lines.append(
            f"  {benchmark.benchmark}: {benchmark.metadata.status} "
            f"({len(benchmark.records)} records) regression={verdict}"
        )
        if outcome is not None and not outcome.passed:
            lines.extend(f"      - {failure}" for failure in outcome.failures)
    return "\n".join(lines)
