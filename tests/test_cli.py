from __future__ import annotations

from benchtestkit import cli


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


def test_parser_list_has_handler() -> None:
    parser = cli.build_parser()
    args = parser.parse_args(["list"])
    assert hasattr(args, "func")
