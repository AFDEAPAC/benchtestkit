"""Command-line entry point and composition root.

This is the only place where concrete adapters (registry discovery, regression
backends) are wired together and handed to the core use cases, keeping the
dependency rule intact everywhere else.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from datetime import datetime, timezone
from pathlib import Path

from benchtestkit import __version__
from benchtestkit.core import environment, registry
from benchtestkit.core.progress import Verbosity
from benchtestkit.core.result import RunMetadata
from benchtestkit.core.runner import RegressionResolver, Runner
from benchtestkit.io import config as config_io
from benchtestkit.io import paths
from benchtestkit.io.progress import make_reporter
from benchtestkit.io.writers import FileResultWriter
from benchtestkit.regression.base import RegressionBackend
from benchtestkit.regression.kish import KishRegressionBackend
from benchtestkit.regression.local import LocalRegressionBackend
from benchtestkit.regression.noop import NoRegressionBackend
from benchtestkit.reporting.report import render_summary

_REGRESSION_CHOICES = ("none", "local", "kish")
_RUNS_ROOT = Path("runs")


def _build_resolver(name: str) -> RegressionResolver:
    """Build a per-benchmark regression-backend resolver.

    Args:
        name: One of ``none`` / ``local`` / ``kish``.

    Returns:
        A callable mapping a benchmark name to its regression backend.

    Raises:
        ValueError: If ``name`` is not a known backend.
    """
    if name == "none":
        backend: RegressionBackend = NoRegressionBackend()
        return lambda _benchmark: backend
    if name == "kish":
        kish = KishRegressionBackend()
        return lambda _benchmark: kish
    if name == "local":

        def resolve_local(benchmark: str) -> RegressionBackend:
            cfg = config_io.load_config(benchmark)
            return LocalRegressionBackend(
                baseline_path=config_io.baseline_path(benchmark),
                tolerances=config_io.load_tolerances(cfg),
            )

        return resolve_local
    raise ValueError(f"unknown regression backend: {name!r}")


def _cmd_list(_: argparse.Namespace) -> int:
    """Print available benchmarks and their descriptions."""
    reg = registry.discover()
    for benchmark in reg.all():
        print(f"{benchmark.name}\t{benchmark.description}")
    return 0


def _cmd_check_env(args: argparse.Namespace) -> int:
    """Verify the requirements of the selected (or all) benchmarks."""
    reg = registry.discover()
    selected = (
        [reg.get(name) for name in args.benchmarks]
        if args.benchmarks
        else reg.all()
    )
    failed = False
    for check in environment.check_benchmarks(selected):
        status = "ok" if check.ok else "MISSING"
        print(f"[{status}] {check.requirement}: {check.detail}")
        failed = failed or not check.ok
    return 1 if failed else 0


def _cmd_run(args: argparse.Namespace) -> int:
    """Run the selected (or all) benchmarks."""
    reg = registry.discover()
    names = reg.names() if args.all else list(args.benchmarks)
    if not names:
        print("no benchmarks selected; pass names or --all")
        return 2

    run_id = paths.new_run_id()
    metadata = RunMetadata(
        run_id=run_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
        benchtestkit_version=__version__,
        benchmarks=list(names),
        regression_backend=args.regression,
    )
    configs = {name: config_io.load_config(name) for name in names}
    runner = Runner(
        registry=reg,
        writer=FileResultWriter(_RUNS_ROOT, run_id),
        regression=_build_resolver(args.regression),
        metadata=metadata,
        configs=configs,
        reporter=make_reporter(args.verbosity),
    )
    result = runner.run(names)
    print(render_summary(result))
    passed = all(
        b.regression is None or b.regression.passed for b in result.benchmarks
    )
    return 0 if passed else 1


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level argument parser.

    Returns:
        The configured parser.
    """
    parser = argparse.ArgumentParser(prog="benchtestkit")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    list_parser = sub.add_parser("list", help="List available benchmarks.")
    list_parser.set_defaults(func=_cmd_list)

    check_parser = sub.add_parser(
        "check-env",
        help="Verify required tools and environment.",
    )
    check_parser.add_argument("benchmarks", nargs="*")
    check_parser.set_defaults(func=_cmd_check_env)

    run_parser = sub.add_parser("run", help="Run benchmarks.")
    run_parser.add_argument("benchmarks", nargs="*")
    run_parser.add_argument("--all", action="store_true")
    run_parser.add_argument(
        "--regression",
        choices=_REGRESSION_CHOICES,
        default="none",
    )
    verbosity = run_parser.add_mutually_exclusive_group()
    verbosity.add_argument(
        "-v",
        "--verbose",
        dest="verbosity",
        action="store_const",
        const=Verbosity.VERBOSE,
        default=Verbosity.VERBOSE,
        help="Narrate each benchmark and step as it runs (default).",
    )
    verbosity.add_argument(
        "-q",
        "--quiet",
        dest="verbosity",
        action="store_const",
        const=Verbosity.SILENT,
        help="Suppress progress; print only the final summary.",
    )
    run_parser.set_defaults(func=_cmd_run)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Program entry point.

    Args:
        argv: Argument vector; defaults to ``sys.argv[1:]``.

    Returns:
        Process exit code.
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    func: object = args.func
    return func(args)  # type: ignore[operator, no-any-return]


if __name__ == "__main__":
    raise SystemExit(main())
