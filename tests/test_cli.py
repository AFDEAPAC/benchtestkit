from __future__ import annotations

import pytest

from benchtestkit import cli
from benchtestkit.core.progress import Verbosity


def test_parser_run_all() -> None:
    parser = cli.build_parser()
    args = parser.parse_args(["run", "--all", "--regression", "none"])
    assert args.all is True
    assert args.regression == "none"


def test_parser_run_subset() -> None:
    parser = cli.build_parser()
    args = parser.parse_args(["run", "sustained_gemm", "flash_attention"])
    assert args.benchmarks == ["sustained_gemm", "flash_attention"]
    assert args.regression == "none"


def test_parser_run_defaults_to_verbose() -> None:
    parser = cli.build_parser()
    args = parser.parse_args(["run", "--all"])
    assert args.verbosity is Verbosity.VERBOSE


def test_parser_run_quiet() -> None:
    parser = cli.build_parser()
    args = parser.parse_args(["run", "--all", "--quiet"])
    assert args.verbosity is Verbosity.SILENT


def test_parser_run_verbose_and_quiet_are_exclusive() -> None:
    parser = cli.build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["run", "--all", "--verbose", "--quiet"])


def test_parser_list_has_handler() -> None:
    parser = cli.build_parser()
    args = parser.parse_args(["list"])
    assert hasattr(args, "func")
